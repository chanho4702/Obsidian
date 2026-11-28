# 운영 계약 — 위키 리치 콘텐츠 B 묶음 (W9 HTML 샌드박스 임베드 중심)

> 작성 2026-11-08, 운영(ops-engineer). 입력: `00_brief.md`, `10_planner_spec.md`(§7·§8 결정 1·2·3·8). 설계 산출물 — compose·nginx·워크플로·env는 수정하지 않았다.
> **백엔드 계약(`30_backend_contract.md`)이 아직 없다.** 경로·헤더·env 이름은 브리프 권장안(`::html-embed`, 서명 단기 URL, CSP sandbox 응답 헤더, `WIKI_HTML_EMBED=off|static|scripts`)을 전제로 쓴다. 표기 **[백엔드 계약 확정 후 맞춤]** 이 붙은 값은 30번 문서가 나오면 이름을 맞춘다.
> 표기: `⚠️ 확인필요`(실측 필요) · `❓`(사용자 결정, 기획 §8 번호).
> **2026-11-08 갱신: 백엔드 계약(30)이 나왔다. 본문과 어긋나는 값은 §I "백엔드 계약 대조"가 이긴다.** 본문의 해당 자리에는 `→ §I` 표시를 달았다.
> W12 차트·W11 다이어그램은 운영 변경이 없다(첨부 + 지시자, 새 서빙 경로 없음). 단 W11 SVG 스냅샷을 `<img>`로만 쓰지 않고 별도 서빙하게 되면 이 문서 §C·§G 규칙을 그대로 적용한다.

## 전제로 둔 경로 (가칭)

| 용도 | 경로 | 인증 |
|---|---|---|
| 서명 URL 발급 | ~~`POST …/embed-url`~~ → 30 확정: `GET /api/wiki/attachments/{id}/embed` → `{mode, url, expiresAt}`(→ §I-b) | 일반 JWT/PAT(페이지 읽기 권한) |
| 샌드박스 서빙 | `GET /api/wiki/embed/{token}/{path…}` (`index.html` 및 번들 에셋) | **서명만**(쿠키·Bearer 불사용) |
| docs 인스턴스 | `GET /api/docs/embed/{token}/{path…}` → nginx가 docs-backend `/api/wiki/embed/…`로 rewrite | 서명만 |

토큰은 쿼리가 아니라 **경로 세그먼트**에 둔다(기획 ❓2). 그래야 번들 안의 상대 경로(`./assets/app.js`)가 같은 토큰 아래로 풀린다. [백엔드 계약 확정 후 맞춤]

---

## A. 스위치 배선 — `WIKI_HTML_EMBED`

`SEARCH_MODE`와 같은 모양으로 간다. **스위치는 값 하나, 소비자는 셋**(wiki-backend·docs-backend·gateway)이고 각자 같은 값에서 파생한다.

| 소비자 | 그 값으로 하는 일 | 모르는 값 |
|---|---|---|
| wiki-backend | 발급·서빙 허용 여부, CSP `sandbox`에 `allow-scripts`를 넣을지 | ~~off~~ **기동 거부**(→ §I-c) |
| docs-backend | 같음. 단 docs 프로필이 코드에서 `scripts`를 `static`으로 **클램프**한다(❓8 권장) | 기동 거부(→ §I-c) |
| gateway | ① `/api/platform/features`에 모드 노출 ② ~~`off`면 서빙 라우트 차단~~ 노출만(→ §I-c) | off(features만) |
| deploy.yml 프리플라이트 | `SEARCH_MODE`처럼 값 검증. 모르는 값이면 **배포 실패** | 실패 |

검색은 모르는 값을 `lite`로 접는다. 임베드의 통일안은 §I-c(백엔드 기동 거부 + 게이트웨이 off + 배포 프리플라이트 실패)다.

**compose 초안**(적용은 구현 단계, 다른 세션 작업과 겹침 — §H):
```yaml
  gateway:
    environment:
      # 설치 옵션 — 위키 HTML 임베드(2026-11-08 설계). 스위치는 이 값 하나. off|static|scripts, 기본 static.
      # 게이트웨이는 features 노출과 off일 때 서빙 라우트 차단만 한다. 실제 허용·CSP는 wiki-backend가 같은 값으로 정한다.
      WIKI_HTML_EMBED: ${WIKI_HTML_EMBED:-static}
  wiki-backend:
    environment:
      WIKI_HTML_EMBED: ${WIKI_HTML_EMBED:-static}
      # 서명 URL HMAC 키(≥32바이트, hex 64자). wiki-backend 노드 N개가 같은 값을 봐야 한다 — 비면 임베드 서빙 503.
      WIKI_EMBED_SIGNING_KEY: ${WIKI_EMBED_SIGNING_KEY:-}
  docs-backend:
    environment:
      # 공개 문서는 scripts를 켜도 static으로 클램프된다(코드). off로 끌 수만 있다.
      WIKI_HTML_EMBED: ${DOCS_HTML_EMBED:-static}
      # 단일 인스턴스라 비우면 기동 시 임시 키를 만든다(재시작 시 발급분만 무효).
      WIKI_EMBED_SIGNING_KEY: ${DOCS_EMBED_SIGNING_KEY:-}
```
compose profile은 쓰지 않는다. 새 컨테이너가 없기 때문이다(검색·메일과의 차이).

**features shape**(게이트웨이 `PlatformFeaturesController`, 프론트와의 계약):
```json
{ "search": {…}, "products": {…}, "wiki": { "htmlEmbed": "static" } }
```
프론트 어댑터는 `wiki`나 `htmlEmbed`가 없으면 **off**로 읽는다. 그래서 게이트웨이와 프론트의 배포 순서가 어긋나도 기능이 조용히 꺼질 뿐 깨지지 않는다. 컨트롤러 javadoc의 "계약 필드" 목록에 추가한다.

**렌더 정본은 백엔드다.** features는 슬래시 메뉴 노출에만 쓴다. iframe `sandbox` 속성은 발급 응답의 `mode`로 정한다. docs 빌드는 익명이라 `/api/platform/features`를 못 부르므로, 발급 응답 `mode`가 유일한 길이기도 하다. [백엔드 계약 확정 후 맞춤]

**dev 오프셋**: `application-dev.yml` 기본 `static`, 서명 키가 비면 dev에서만 임시 키. Vite 프록시(`VITE_API_PROXY=http://localhost:18000`)를 거치면 iframe `src`가 상대 경로로 그대로 동작한다. dev 프록시에는 아래 §C의 쿠키 제거가 없으니 dev는 보안 검증 환경이 아니다. 탈출 테스트는 nginx 경유(:80)에서 한다.

**`.env.example` 문구 초안**(설치 옵션 절, `SEARCH_MODE` 블록 다음):
```
# ═══ 설치 옵션 — 위키 HTML 임베드 (2026-11-08) ═══
# 첨부한 HTML 문서·번들(zip)을 페이지 안 샌드박스 iframe으로 보여 준다. 본문 raw HTML 금지는 그대로다.
#   off      지시자는 안내 상자로만 보이고 서빙 경로가 닫힌다
#   static   (기본) HTML·CSS·이미지만. 스크립트는 실행되지 않는다
#   scripts  스크립트 실행 허용(대시보드형 산출물). 폼·팝업·상위 창 이동·같은 오리진은 어떤 모드에서도 금지
# 모드를 바꾸면 wiki-backend와 gateway를 함께 재생성한다. 공개 문서(/docs/)는 항상 static 이하다.
WIKI_HTML_EMBED=static
# 서명 URL 키 — 32바이트 이상. 생성: openssl rand -hex 32. 잃어도 발급된 5분짜리 URL만 무효(복구 필수 아님).
# WIKI_EMBED_SIGNING_KEY=
# DOCS_HTML_EMBED=static
```

**INSTALL.md §4 표 한 줄 초안**:
| **위키 HTML 임베드** | `static` | 첨부 HTML·번들을 샌드박스 iframe으로 표시 | 외부 HTML을 신뢰하지 않으면 `off`, 대시보드형 산출물이 필요하면 `scripts` | `WIKI_HTML_EMBED` · `WIKI_EMBED_SIGNING_KEY` · `DOCS_HTML_EMBED` | `.env` 변경 뒤 `docker compose up -d wiki-backend gateway docs-backend` |

`installation-cases.md` D(폐쇄망) "기능 제한"에는 "HTML 임베드는 외부 요청을 CSP로 막으므로 폐쇄망에서도 동작이 같다"를 한 줄 넣는다.

## B. 서명 키 비밀값 — `WIKI_EMBED_SIGNING_KEY`

- **생성**: `openssl rand -hex 32` 또는 INSTALL §3 "시크릿 만들기"의 PowerShell 한 줄. 다른 토큰(`WIKI_INTERNAL_TOKEN`·`ORG_INTERNAL_TOKEN`)을 재사용하지 않는다. 유출 시 피해 범위가 겹치기 때문이다(기획 ❓2 근거).
- **노드 간 동일성이 필수다.** wiki-backend는 `scale 2`로 뜬다(`deploy.yml` scaleMap). 노드 A가 발급한 URL을 노드 B가 검증하므로, "비면 기동마다 임시 키"는 wiki에서 금지한다. docs-backend는 단일 인스턴스라 임시 키를 허용한다.
- **강도 검사 두 겹**:
  1. 앱(wiki-backend 기동 시): 모드가 `off`가 아닌데 키가 비었거나 32바이트 미만이면 ~~503~~ 실효 모드 off + ERROR 로그 한 줄(→ §I-d). `PLATFORM_DEFAULT_SECRETS_POLICY=enforce`면 기동 거부. 이 env는 지금 auth-server(`DefaultSecretsGuard.java`)만 읽는다. wiki-backend에도 같은 env를 넘겨 정책을 하나로 맞춘다. ⚠️ 확인필요: common-starter에 공용 가드를 두는 게 나은지는 백엔드 판단이다.
  2. 배포 가드: `scripts/lib/secret-guard.ps1` 키 목록에 조건부 항목으로 추가한다(`WIKI_HTML_EMBED`가 off가 아닐 때만 검사, 64 hex 미만이면 weak). `REQUIRE_STRONG_SECRETS=true`면 배포 실패. 값은 출력하지 않는다(기존 규칙).
- **백업 필수 비밀값 목록에는 넣지 않는다.** `infra/backup/inventory.json` `requiredSecretKeys`는 "잃으면 저장된 데이터를 못 읽는 키"의 목록이다. `ALM_SETTINGS_ENC_KEY`·`ORG_SETTINGS_ENC_KEY`·`AGENT_CREDENTIAL_MASTER_KEY`가 그렇다. 이 키는 아무것도 암호화해 저장하지 않는다. 잃으면 이미 발급된 최대 5분짜리 URL만 무효가 되고, 새 키로 다시 발급하면 끝난다. 값 자체는 `secretFiles`(`.env`·`platform.env`)에 들어 있어 번들에는 어차피 실린다. inventory에는 note로 "복구 필수 아님" 근거를 남겨 다음 사람이 다시 넣자고 하지 않게 한다.
- **회전 절차**(런북 `secret-rotation.md`에 절 추가):
  1. 새 값을 `.env`와 `C:\deploy\platform.env` 둘 다에 쓴다.
  2. wiki-backend 노드를 **동시에** 재생성한다. 롤링이면 최대 5분간 노드 간 키가 갈라져 iframe이 간헐 403이 된다.
  3. 프론트는 서빙 403·만료 시 발급을 1회 다시 받는다(프론트 계약에 요구). 그러면 사용자는 새로고침 한 번 수준의 깜빡임만 본다.
  - 무중단이 필요해지면 `WIKI_EMBED_SIGNING_KEY_PREVIOUS`(검증 전용, TTL 한 번 뒤 제거)를 둔다. Could로 둔다.

## C. nginx · 게이트웨이 경로

### 권장안: nginx → gateway → wiki-backend (기존 `/api/` 흐름)

이유는 셋이다. wiki-backend가 Eureka로 노드 N개에 분산되는데 nginx 직결은 그 로드밸런싱을 잃는다. 게이트웨이의 회로 차단기·메트릭·503 계약을 그대로 받는다. docs는 원래 nginx 직결이라 `^~ /api/docs/` 블록이 새 경로를 **추가 설정 없이** 받는다.

필요한 변경:

1. **게이트웨이 보안 체인**: `GET /api/wiki/embed/**`만 `permitAll`. 메서드를 GET으로 좁히고, 다른 `/api/wiki/**`가 섞이지 않게 고유 세그먼트(`embed`)를 쓴다. 인증은 wiki-backend가 서명으로 한다. `/api/agent/mcp` 선례처럼 별도 체인으로 떼어 `oauth2ResourceServer`가 걸리지 않게 한다. 쿠키나 엉뚱한 Bearer가 실려 와도 401로 튕기지 않게 하기 위해서다.
2. **게이트웨이 라우트**: 기존 `wiki` 라우트(`/api/wiki/**`, 10s, GET Retry)가 그대로 받는다. 새 라우트는 필요 없다. `off`일 때만 차단 라우트를 앞에 둔다(`SEARCH_MODE` 파생과 같은 `EnvironmentPostProcessor` 방식이나 보안 체인의 `denyAll`).
3. **nginx**: 일반 `/api/` 정규식보다 **앞에** 정규식 location을 하나 둔다(파일 순서 매칭).
```nginx
    # 위키 HTML 임베드 서빙(서명 URL, 2026-11-08). 세션 자격증명이 절대 실리지 않게 구조로 막는다.
    # iframe 문서 요청은 부모(localhost) 발이라 same-site → Lax 쿠키가 실린다. 여기서 지운다.
    location ~ ^/api/(wiki|docs)/embed/ {
        proxy_set_header Cookie "";
        proxy_set_header Authorization "";
        proxy_hide_header Set-Cookie;
        limit_req zone=embed_serve burst=100 nodelay;   # 무인증 GET이라 IP당 상한(Should)
        # /api/docs/embed/ 는 docs-backend로 보내야 한다 — 이 블록에서 분기하거나, docs는 아래 ^~ 블록에 맡기고
        # 이 정규식을 /api/wiki/embed/ 로만 좁힌다(권장: 좁힌다. ^~ /api/docs/ 블록에 Cookie·Authorization 제거 두 줄 추가).
        proxy_pass http://gateway:8000;
        # Host·X-Forwarded-* 네 줄은 기존 블록과 같다
    }
```
   `^~ /api/docs/`는 정규식보다 먼저 이기므로 docs 쪽 제거 두 줄은 그 블록에 넣는다. 이 블록에 `client_max_body_size`는 필요 없다(GET만).

### 응답 헤더 — 지워지거나 덮이지 않는지 확인할 지점

wiki-backend가 **모든** 임베드 응답(`index.html`뿐 아니라 에셋·오류 응답까지)에 아래를 단다. 새 탭으로 열린 SVG 에셋도 같은 헤더 덕에 불투명 오리진에서 돈다.

| 헤더 | static | scripts |
|---|---|---|
| `Content-Security-Policy` | `sandbox; default-src 'none'; style-src <self> 'unsafe-inline'; img-src <self> data: blob:; font-src <self> data:; media-src <self> data: blob:; script-src 'none'; connect-src 'none'; form-action 'none'; base-uri 'none'; frame-src 'none'; frame-ancestors 'self'` | 같음 + `sandbox allow-scripts`, `script-src <self> 'unsafe-inline'` |
| `X-Content-Type-Options` | `nosniff` | 같음 |
| `Cross-Origin-Resource-Policy` | ~~`same-origin`~~ `cross-origin`(→ §I-a) | 같음 |
| `Access-Control-Allow-Origin` | `*`(에셋만, credentials 없음, → §I-a) | 같음 |
| `X-Frame-Options` | ~~`SAMEORIGIN`~~ 보내지 않고 두 보안 체인에서 기본 writer를 끈다(→ §I-a) | 같음 |
| `Referrer-Policy` | `no-referrer` | 같음 |
| `Permissions-Policy` | `camera=(), microphone=(), geolocation=(), payment=(), usb=()` | 같음 |
| `Cache-Control` | `private, max-age=<남은 TTL, 최대 300>` | 같음 |

`<self>`는 브리프의 "번들 에셋은 self 경로만"이다. ⚠️ 확인필요: 샌드박스 문서(불투명 오리진)에서 `'self'`가 URL 오리진과 매칭되는지는 브라우저마다 다를 수 있다. 실브라우저 실측 후 안 되면 경로 한정 소스(`http://<host>/api/wiki/embed/<token>/`)로 바꾼다. 이 방식은 범위가 더 좁아 오히려 낫다. 다만 `X-Forwarded-Host`로 호스트를 조립해야 하는 부담이 있다.

통과 지점별 위험(1·2의 "빈 칸" 판단은 §I-a에서 정정):
1. **wiki-backend Spring Security 기본 헤더**: 기본값은 `X-Frame-Options: DENY`와 `Cache-Control: no-store`다. 임베드 경로에서는 프레임 옵션을 `SAMEORIGIN`으로 바꾸고, 캐시 헤더는 직접 쓴 값이 이기게 해야 한다. 안 하면 iframe이 **빈 칸**이 된다.
2. **게이트웨이 Spring Security(WebFlux) 기본 헤더**: `SecurityConfig.java`에 `headers()` 설정이 없어 기본값이 켜져 있다. WebFlux 기본 writer는 다운스트림이 **같은 헤더를 이미 보냈으면 덧쓰지 않고, 없으면 붙인다**. 그래서 wiki-backend가 `X-Frame-Options`를 빠뜨리면 게이트웨이가 `DENY`를 붙여 iframe이 막힌다. 위 표의 `X-Frame-Options: SAMEORIGIN`을 백엔드가 **명시**해야 하는 이유다. ⚠️ 확인필요: 실스택에서 `curl -sI`로 최종 헤더를 실측한다(§F).
3. **nginx**: 이 server에는 상위 `add_header`가 없고(`default.conf` 주석 281), API location은 헤더를 건드리지 않는다. 새 location에서도 `add_header`를 쓰지 않는다. 쓰면 나중에 상위 보안 헤더가 생겼을 때 상속이 끊긴다. `proxy_hide_header`는 `Set-Cookie`만 쓴다.

### 캐시 정책
서명 URL은 발급마다 경로가 바뀌므로 공유 캐시 이득이 없다. `private` + 남은 TTL 이하로 둔다. `immutable`·`public`은 금지다. nginx는 API 응답을 캐시하지 않고(proxy_cache 없음) gzip도 SPA location에서만 켜므로 손댈 것이 없다.

### 업로드 경로와 상한
- (30 확정: 재저장까지 기존 엔드포인트 `POST /api/wiki/pages/{pageId}/attachments?replace=<id>&expectedVersion=<n>`로 처리 — nginx·`wiki-long` 무변경, §I-g)
- **번들 zip 업로드는 기존 첨부 업로드 `POST /api/wiki/pages/{id}/attachments`를 재사용하라고 백엔드에 요청한다.** 그러면 nginx 21m 블록과 게이트웨이 `wiki-long`(60s) 편입이 이미 되어 있어 운영 변경이 0이다. 별도 업로드 엔드포인트를 만들면 nginx `client_max_body_size` 블록과 `wiki-long` predicate 두 곳에 같이 추가해야 한다. 하나만 넣으면 1MB 넘는 zip이 413이 되거나 큰 zip이 10초에서 504가 된다(O-05·P-10 전례).
- `confirm`(본문 저장 시 확정)에서 zip을 풀어 검증·전개한다면 그 시간도 `wiki-long` 60s 안이어야 한다. 이미 `confirm`이 그 라우트에 있다.
- **상한 정합**: `WIKI_MAX_ATTACHMENT_MB`(기본 20)는 zip 파일 자체 크기다. nginx 21m은 여기에 multipart 여유 1MB를 더한 값이다. 이 값을 올리면 nginx 블록도 같이 올린다(기존 주석 규칙). **풀린 크기**는 nginx가 막을 수 없다. 압축 폭탄 방어는 백엔드가 실제로 풀면서 센다(`markdown-import.zip` 선례). env 초안: `WIKI_HTML_BUNDLE_MAX_ENTRIES=200`, `WIKI_HTML_BUNDLE_MAX_TOTAL_SIZE=50MB`, `WIKI_HTML_BUNDLE_MAX_ENTRY_SIZE=20MB`. [백엔드 계약 확정 후 맞춤]
- 메모리: wiki-backend `mem_limit` 768m이다. zip을 메모리에 통째로 풀지 말고 스트림으로 전개하라고 요구한다. ⚠️ 확인필요: 서빙 때 S3(s3mock)에서 zip 엔트리를 매번 읽을지, 확정 시 개별 객체로 전개할지. 후자면 버킷 용량과 백업 크기가 늘어난다. 전자면 에셋 요청마다 zip 탐색 지연이 생긴다.

## D. 별도 호스트 옵션 `WIKI_FILES_HOST` (Could)

CSP sandbox 헤더가 빠지는 사고(프록시 교체, 설정 실수)가 나도 세션과 분리되게 하는 두 번째 벽이다.

- **nginx**: `server_name files.<도메인>` server 블록을 하나 더 둔다. 이 블록은 `/api/wiki/embed/`와 `/api/docs/embed/`**만** 프록시하고 나머지는 `return 404`다. 쿠키 제거·`Set-Cookie` 숨김은 같게 둔다. 지금의 `default_server` 301 정규화 블록이 새 이름을 삼키지 않게 server_name을 명시한다.
- **백엔드**: 발급 URL의 오리진을 `WIKI_FILES_HOST`로 만든다. `frame-ancestors`는 `'self'`가 아니라 **위키 오리진을 명시**한다. 비면 지금처럼 같은 오리진 경로다.
- **TLS**: 인증서가 두 번째 이름을 덮어야 한다(SAN 추가 또는 와일드카드). 사설 CA를 쓰는 온프렘이면 클라이언트 배포 인증서도 갱신해야 한다.
- **DNS가 없는 온프렘**: 포트 분리(`listen 8081`, compose에 `NGINX_FILES_PORT` 발행)로 다른 **오리진**은 만들 수 있다. 하지만 **쿠키는 포트를 구분하지 않는다**. `localhost` 쿠키가 `localhost:8081`에도 실리므로, 쿠키 제거 줄이 여전히 필수다. 방화벽 규칙 하나가 늘고, Windows 동적 포트 범위 충돌(게이트웨이 8000 전례)을 피할 포트를 고른다.
- 이 옵션이 있어도 `allow-same-origin`은 주지 않는다.

## E. 헬스 · 관측

- **헬스 프로브는 추가하지 않는다.** 서빙은 wiki-backend 프로세스 안의 경로라 기존 `wiki-backend` 행(`/actuator/health`)과 TCP 헬스체크가 생사를 이미 대표한다. 서빙 경로를 프로브하려면 유효 토큰이 필요한데, 프로브용 서명 토큰을 만드는 것 자체가 공격 표면이다. 키 누락처럼 "떠 있는데 기능만 죽은" 상태는 아래 메트릭과 기동 ERROR 로그로 잡는다. 선택지로 actuator health에 `embed` 컴포넌트(키 유무·모드, 값 비노출)를 넣을 수 있다. 다만 그러면 키 누락이 wiki 전체 DOWN으로 보이니, 넣는다면 상태는 UP으로 두고 details에만 싣는다.
- **메트릭**(Micrometer, 라벨은 저카디널리티만):
  - `wiki_embed_serve_total{result="ok|expired|bad_signature|forbidden|off|not_found|key_missing", mode}`
  - `wiki_embed_issue_total{result}`
  - `wiki_embed_upload_rejected_total{reason="missing_index|too_many_entries|too_large|path_traversal|nested_zip|bad_extension"}`
  - **카디널리티 함정**: 토큰이 경로에 있다. `http_server_requests`의 `uri` 태그가 템플릿(`/api/wiki/embed/{token}/**`)이 아니라 원 경로로 잡히면 시계열이 폭발한다. 필터나 리소스 핸들러로 구현하면 그렇게 되기 쉽다. 컨트롤러 매핑으로 템플릿 태그가 나오는지 확인한다. ⚠️ 확인필요.
- **로그**(stdout JSON, Alloy→Loki): 거부마다 `event=wiki.embed.denied`, `reason`, `attachmentId`, `mode`를 남긴다. **토큰 원문은 남기지 않는다.** nginx 액세스 로그는 URI에 토큰을 담아 Loki로 간다. TTL 5분이라 잔여 위험은 작지만, Should로 이 location만 `map`으로 토큰 세그먼트를 가린 `log_format`을 쓴다.
- **Grafana 패널 후보**(`platform-jvm-http.json`에 행 추가 또는 새 대시보드): 결과별 서빙률, 거부율(`result!="ok"` 비율 — 급증은 만료 TTL이 너무 짧거나 노드 간 키 불일치 신호), 임베드 uri p95 지연, 업로드 거부 사유 분포, Loki `event=wiki.embed.denied` 최근 목록.

## F. 스모크 · 배포

### 스모크 추가(`scripts/smoke-stack.ps1`, 모드 인지 — 8c·8d 선례)
정적 검사:
1. gateway·wiki-backend·docs-backend 셋 다 `WIKI_HTML_EMBED`를 받는다(docs는 `DOCS_HTML_EMBED`). 값이 `off|static|scripts` 중 하나다.
2. wiki-backend `WIKI_EMBED_SIGNING_KEY`가 compose 기본값으로 채워져 있지 않다(빈 기본만 허용).
3. nginx에 임베드 location이 있고 그 안에 `Cookie ""`·`Authorization ""`가 있다. `^~ /api/docs/` 블록에도 같은 두 줄이 있다.

라이브 검사:
4. 익명 `GET /api/wiki/embed/bogus/index.html`이 **401이 아니다**(permitAll 동작). ~~403/404~~ 정확히 403(→ §I-e)과 `{"error"}` JSON이고, 오류 응답에도 CSP·nosniff 헤더가 있다.
5. `GET /api/platform/features`(로그인 필요 — 스모크에 토큰이 없으면 SKIP, `-RequireLive`면 FAIL)의 `wiki.htmlEmbed`가 env 모드와 같다.
6. `off` 모드면 4번이 404다.

전체 흐름(업로드→발급→서빙 헤더→탈출 시도)은 로그인과 브라우저가 필요하다. 스모크가 아니라 `scripts/e2e/`에 Playwright 스크립트로 둔다(`wiki-collab-two-tabs.js` 선례). 헤더 부분은 curl로도 확인한다.
```
curl -sI "http://localhost/api/wiki/embed/<token>/index.html"
# 기대: Content-Security-Policy: sandbox ... / X-Frame-Options: SAMEORIGIN / nosniff / CORP same-origin / Cache-Control: private / Set-Cookie 없음
curl -sI -H "Cookie: RT=x" ...   # 백엔드 로그에 쿠키가 도착하지 않는지(디버그 로그로 1회 실측)
```

### 배포 순서
새 에디터 노드가 들어가므로 프론트는 동시 배포가 필요하다(기획 §7 collaboration 행). 구·신 프론트가 같은 문서를 공동 편집하면 모르는 노드가 깨진다. 공동 편집 플래그는 지금 꺼져 있어(49 N1) 실제 위험은 낮지만 순서는 지킨다.

1. **wiki-backend** 디스패치. 새 경로·검증이 생기지만 프론트가 아직 안 부르므로 무영향.
2. **docs-backend** 별도 디스패치. wiki-backend 배포가 docs를 올리지 않는다(`deploy.yml` 주석 145행).
3. **gateway-server**: permitAll·features·off 차단. features가 생겨도 구 프론트는 무시한다.
4. **wiki** 프론트와 **docs** 프론트. wiki-front CI가 `dist`와 `dist-docs`를 한 run에 올리지만 배포 서비스는 `wiki`·`docs` 둘이다. ⚠️ 확인필요: CI가 둘 다 디스패치하는지, 하나는 수동인지.
5. infra-settings(compose·nginx·.env.example·스모크): 1~3보다 **먼저** 머지해도 무해하다. env를 받아도 구 이미지는 무시하고, nginx location은 새 경로가 없으면 404를 프록시할 뿐이다. nginx 설정 반영은 `docker compose up -d nginx`(재생성)가 필요하다.

### 롤백 시나리오
| 상황 | 조치 | 본문 영향 |
|---|---|---|
| 서빙 결함·보안 의심 | **킬 스위치**: `WIKI_HTML_EMBED=off` 후 wiki-backend·gateway·docs-backend 재생성 | 없음 — 지시자는 텍스트로 남고 안내 상자로 보인다 |
| 백엔드 회귀 | `WIKI_TAG`를 직전 `sha-*`로(자동 롤백 경로 그대로). 임베드 경로 404 | 프론트는 404를 "사용할 수 없음" 카드로 보여야 한다(프론트 계약 요구) |
| 프론트 회귀 | `dist` 직전본 재배포 | 구 프론트는 `::html-embed`를 모르는 지시자로 열화 표시 |
| 키 문제 | §B 회전 절차 | 없음 |

마이그레이션이 있다면 롤백 시 스키마는 남는다(Flyway 전진 전용). 새 컬럼은 nullable로 두라고 백엔드에 요구한다.

## G. 보안 점검표 — 샌드박스 탈출 시도

검증 환경은 nginx 경유 실스택(:80)이다. "실브라우저"는 Playwright로 Chromium·Firefox를 띄워 탈출 HTML을 `scripts` 모드로 올리고, 결과를 iframe 밖에서 관찰한다(서버 수신 로그, 부모 DOM 변화, 콘솔 CSP 위반).

| # | 시도 | 막는 것 | 검증 |
|---|---|---|---|
| 1 | `document.cookie`, `localStorage` 읽기 | sandbox(불투명 오리진) | 실브라우저: SecurityError. curl: 응답에 `Set-Cookie` 없음 |
| 2 | 쿠키 전송(iframe 문서 요청에 Lax 쿠키) | nginx `Cookie ""` | 백엔드 디버그 로그로 Cookie 헤더 미도착 확인 |
| 3 | `fetch('/api/wiki/spaces')`·XHR·WebSocket·EventSource | `connect-src 'none'` + 불투명 오리진 | 콘솔 CSP 위반, 게이트웨이 로그 요청 0건 |
| 4 | `parent.document`, `top.location` 읽기 | sandbox | SecurityError |
| 5 | 외부 `<img src=https://…>`, `<script src=외부>`, CSS `url()`, 폰트 | `default-src 'none'` + 소스 한정 | 외부 수신 서버(테스트용 로컬 리스너) 요청 0건 |
| 6 | `<form>` 제출 | sandbox에 `allow-forms` 없음 + `form-action 'none'` | 수신 0건 |
| 7 | `window.open`, `target=_blank` | `allow-popups` 없음 | 새 페이지 이벤트 0 |
| 8 | `top.location = …` | `allow-top-navigation` 없음 | 부모 URL 불변 |
| 9 | 다운로드(`<a download>`, blob 다운로드) | `allow-downloads` 없음 | 다운로드 이벤트 0 |
| 10 | `alert()`·`confirm()`·`print()` | `allow-modals` 없음 | 대화상자 이벤트 0 |
| 11 | `<meta http-equiv="Content-Security-Policy">`로 완화 | 정책은 교집합만 가능하고 meta의 `sandbox`는 무시된다 | 1~10을 meta 완화 시도와 함께 반복 |
| 12 | **srcdoc 우회** — 부모가 HTML을 받아 `srcdoc`이나 `blob:` URL로 넣는 구현 | 프론트 규칙: iframe은 **서명 URL `src`만**. 기존 인라인 이미지의 "fetch→Blob" 패턴(`store/api/attachments.ts`)을 HTML에 재사용 금지. blob·srcdoc 문서는 부모 오리진·부모 CSP를 물려받고 서버 CSP 헤더를 못 받는다 | 코드 리뷰 + 정적 검사(`srcdoc` grep) |
| 13 | `<meta http-equiv="refresh">`·링크 클릭으로 **iframe 자신을** 외부 피싱 페이지로 이동 | CSP로 자기 탐색은 못 막는다(`navigate-to` 폐기) | ⚠️ 잔여 위험. 완화: 업로드 시 refresh meta 거부, 프론트가 iframe `load` 2회째에 "외부로 이동함" 카드로 교체 |
| 14 | 새 탭으로 임베드 URL·SVG 에셋 직접 열기 | 모든 응답의 CSP `sandbox` 헤더(최상위 문서에도 적용) | 실브라우저: 최상위에서도 `document.cookie` SecurityError |
| 15 | 다른 사이트가 임베드 URL을 프레임 | `frame-ancestors 'self'` + `X-Frame-Options` | 다른 오리진 테스트 페이지에서 차단 |
| 16 | postMessage 위조(높이 무한·다른 창의 메시지) | 부모가 `event.source === iframe.contentWindow`와 `origin === "null"`을 확인하고 높이를 클램프 | 단위 테스트(프론트) |
| 17 | 내부 UI 흉내(가짜 로그인 폼) | 기술로 못 막는다 | 디자이너: iframe 테두리에 "격리된 HTML" 라벨. 6번으로 전송은 막힌다 |
| 18 | `<link rel=dns-prefetch>`·prefetch 누출 | 브라우저별로 CSP 적용이 불완전 | ⚠️ 잔여(저대역 신호). 실측만 하고 기록 |
| 19 | 서명 변조·만료 후 재사용·다른 첨부 id로 바꾸기 | HMAC(id·버전·만료 묶음) | curl: 403, 메트릭 `bad_signature`/`expired` 증가 |
| 20 | 권한 회수 후 재사용 | TTL 5분이 상한 | 회수 후 5분 내 접근은 허용되는 것이 계약임을 문서화 |

**`scripts` 모드를 켠 설치에 대한 운영 권고**
- 기본은 `static`이다. `scripts`는 관리자가 "이 설치의 작성자를 신뢰한다"고 판단할 때만 켠다. 스크립트는 격리되지만 13·17·18의 잔여 위험(피싱 화면, 저대역 누출)은 남는다.
- 켜기 전에 위 표의 1~16을 그 설치의 브라우저 정책(사내 표준 브라우저)으로 1회 돌린다. Playwright 스크립트를 설치 인수 체크리스트에 넣는다.
- 공개 docs는 항상 `static`이다(코드 클램프, ❓8).
- 거부율 패널을 보고, `wiki.embed.denied` 급증에 Grafana 알림 1개를 둔다(Could).
- 탈출 시도가 의심되면 §F 킬 스위치를 쓴다. 본문은 보존된다.

## H. 구현 순서 · 파일 목록

착수 전 각 리포에서 `git status -sb`와 `git log -5`를 확인한다. 2026-11-08 현재 infra-settings 작업 트리에 **다른 세션의 미커밋 변경**이 있다. 대상은 `docker-compose.yml`·`infra/README.md`·`inventory.json`·`compose-hardening.test.ps1`·`runbooks/index.md` 등(pg_stat_statements 작업)이다. Redis AUTH 커밋(`9ba4227`)도 compose·`.env.example`을 막 고쳤다. 파일 지정 스테이징만 쓴다.

| 순서 | 리포 | 파일 | 내용 | 겹침 |
|---|---|---|---|---|
| 1 | wiki-backend | 설정·보안 체인·서빙 컨트롤러·`application.yml`·`application-docs.yml`·`application-dev.yml` | 모드·키·헤더·클램프·메트릭(백엔드 계약 몫, 운영 요구는 §B·§C·§E) | — |
| 2 | gateway-server | `SecurityConfig.java`(임베드 GET 체인), `PlatformFeaturesController.java`(`wiki.htmlEmbed`), 모드 파생(`search/` 선례 옆 `wiki/HtmlEmbedMode`), `application.yml`(off 차단), 테스트 | §A·§C | — |
| 3 | infra-settings | `infra/keycloak/docker-compose.yml` — gateway·wiki-backend·docs-backend env 3곳 | §A | **겹침**(Redis AUTH·pg_stat_statements 세션) |
| 3 | infra-settings | `infra/keycloak/.env.example` — 설치 옵션 블록 | §A | **겹침**(Redis AUTH) |
| 3 | infra-settings | `infra/nginx/default.conf` — 임베드 location, docs 블록 두 줄, `limit_req_zone embed_serve`, (Should) 마스킹 `log_format` | §C | 낮음 |
| 3 | infra-settings | `.github/workflows/deploy.yml` — `WIKI_HTML_EMBED` 값 검증(SEARCH_MODE 블록 옆) | §A | 낮음 |
| 3 | infra-settings | `scripts/lib/secret-guard.ps1`(+테스트) — 조건부 키 | §B | 낮음 |
| 3 | infra-settings | `scripts/smoke-stack.ps1` — 8g절 신설 | §F | 중간(다른 세션도 절 추가) |
| 3 | infra-settings | `scripts/tests/compose-hardening.test.ps1` — env 존재·기본값 비어 있음 검사 | §B | **겹침**(미커밋 수정 중) |
| 3 | infra-settings | `infra/backup/inventory.json` — "복구 필수 아님" note만(필수 키에는 넣지 않음) | §B | **겹침**(미커밋 수정 중) |
| 4 | infra-settings | `scripts/e2e/wiki-html-embed-escape.js` — §G 1~16 Playwright | §G | — |
| 5 | infra-settings 문서 | `INSTALL.md` §4 표·§3 시크릿, `infra/README.md` 설치 옵션 절, `infra/runbooks/installation-cases.md` D, `infra/runbooks/secret-rotation.md` 절 추가, Grafana 대시보드 JSON 행 | §A·§B·§E | **겹침**(`infra/README.md` 미커밋 수정 중, 대시보드 JSON 미커밋 수정 중) |
| 6 | wiki-front | iframe 렌더·features 소비·403 재발급·404 카드·load 2회 감지·postMessage 검증 | 프론트 계약 몫(§G 12·13·16 요구) | — |
| 7 | 배포 | §F 순서 1→5, 이후 스모크 + e2e 탈출 스크립트 | — | 배포 겹침 금지(10-18 교훈) |

규약 변경(설치 옵션 하나 추가)이 생기므로 루트 `CLAUDE.md` 확정 결정 "설치 옵션은 모드 스위치 하나로" 줄에 `WIKI_HTML_EMBED`를 덧붙이고, `AGENTS.md`도 함께 갱신한다. 이 갱신은 사용자 결정(❓1) 뒤에 한다.

---

## I. 백엔드 계약 대조 (2026-11-08, `30_backend_contract.md` 반영)

30번이 정한 값을 운영 쪽 설계에 맞춘다. 이 절이 본문(§A~§H)보다 우선한다.

| 항목 | 32 초판 | 30 확정 | 운영 결론 |
|---|---|---|---|
| a. 서빙 CORP·CORS | CORP `same-origin`, XFO `SAMEORIGIN` | CORP `cross-origin`, 에셋 `ACAO: *`, XFO 미설정 | **30을 따른다.** 게이트웨이 별도 체인(CORS 끔, 기본 헤더 writer 정리)이 필수다 |
| b. 발급 API | `POST …/embed-url` | `GET /api/wiki/attachments/{id}/embed`, off면 200 `mode:"off"` | 따른다. 운영 영향 없음 |
| c. 모르는 값 | 셋 다 off | wiki-backend 기동 거부, 게이트웨이는 노출만 | **층별 통일안**(I-c) |
| d. 키 비었을 때 | 503, enforce면 기동 거부 | 실효 off + ERROR(결정 대기) | 기본은 실효 off. `PLATFORM_DEFAULT_SECRETS_POLICY=enforce`일 때만 기동 거부 |
| e. 실패 코드 | 403/404 | 위조 403, 만료 410, off 서빙 404 | 따른다. 스모크·메트릭 라벨을 맞춘다 |
| f. 다이어그램 렌디션 | 언급 없음 | `GET …/attachments/{id}/renditions/{png|svg}` | 임베드 정책을 **적용하지 않는다**. 기존 `/inline` 정책을 쓴다 |
| g. 재저장 업로드 경로 | — | ~~`POST …/attachments/{id}/content`~~ → 30 갱신: 기존 `POST …/pages/{pageId}/attachments?replace=&expectedVersion=` | **해소(30 갱신)**. nginx 21m 블록·`wiki-long` 추가 불필요 |

### I-a. CORP `cross-origin` + `ACAO: *` — nginx·게이트웨이 영향

30의 근거를 받아들인다. iframe 문서는 불투명 오리진이라 자기 에셋 요청도 교차 오리진이 된다. 모듈 스크립트와 폰트는 CORS 모드라서 `Origin: null`을 싣는다.

**게이트웨이 — 별도 체인이 선택이 아니라 필수다.** 지금 메인 체인은 `cors(corsConfigurationSource)`를 쓰고, 허용 오리진은 구체 값 목록이다(`SecurityConfig.java` 135행, credentials 때문에 `*` 금지). Spring의 CORS 처리기는 `Origin`이 있는데 목록에 없으면 요청을 **403으로 거절**한다. 그래서 `Origin: null`인 모듈 스크립트·폰트 요청은 메인 체인에서 백엔드에 닿기도 전에 막힌다. 30의 `embedSecurityWebFilterChain`에 필요한 것은 아래와 같다.
- `securityMatcher`는 `/api/wiki/embed/**`, `@Order`는 메인 체인보다 앞(MCP 체인 옆)이다.
- `cors(disable)`. 백엔드가 단 `ACAO: *`가 그대로 통과한다.
- 리소스 서버를 두지 않는다. GET만 permitAll, 나머지는 denyAll이다.
- **기본 헤더 writer 정리**: WebFlux 기본값은 헤더가 없을 때만 `X-Frame-Options: DENY`와 `Cache-Control: no-cache…`를 붙인다. 30이 XFO를 보내지 않으므로 게이트웨이가 DENY를 붙이게 된다. 체인에 `headers(h -> h.frameOptions(disable))`를 둔다. 현대 브라우저는 CSP `frame-ancestors`가 있으면 XFO를 무시하므로 iframe이 빈 칸이 되지는 않는다. 초판 §C의 "빈 칸" 판단을 이렇게 정정한다. 그래도 서로 모순된 헤더 두 개는 오래된 브라우저 동작과 디버깅을 흐리므로 끈다. wiki-backend(Spring MVC)의 임베드 경로도 같은 이유로 프레임 옵션을 끈다.
- ⚠️ 확인필요(30도 표시): yml `globalcors`는 없고, 주석상 이 빈이 CORS 단일 소스다. 다른 전역 `CorsWebFilter` 빈은 grep에서 찾지 못했다. 실스택에서 `curl -H "Origin: null"`이 200이고 `ACAO: *`가 한 번만 붙는지 확인한다. ACAO가 중복되면 브라우저가 거부한다.

**nginx — 변경 없음.** nginx는 CORS·CORP 헤더를 만들지도 지우지도 않는다. 임베드 location에서 `add_header`를 쓰지 않는다는 초판 규칙이 이 헤더들을 그대로 보존한다. `proxy_hide_header`는 `Set-Cookie`만 둔다.

**wiki-backend**: 자체 CORS 설정이 없다(grep 결과 0). 컨트롤러가 직접 `ACAO: *`를 다는 30의 구현과 충돌하지 않는다.

**보안 영향**: CORP가 `cross-origin`이면 토큰을 아는 아무 사이트나 `<img>`·`<script>`로 에셋을 끌어 쓸 수 있다. 토큰은 5분짜리 비밀이고 credentials가 없어 세션이 실리지 않으므로 받아들인다. §G에 "다른 오리진에서 만료 토큰으로 에셋 요청 시 410" 항목을 더한다.

### I-b. 발급 API가 GET

- `/api/wiki/attachments/{id}/embed`는 일반 `wiki` 라우트(인증 필요)로 간다. 게이트웨이 GET Retry 대상이지만 부수효과 없는 서명 계산이라 안전하다.
- nginx 임베드 location 정규식(`^/api/wiki/embed/`)은 발급 경로와 겹치지 않는다. 발급 요청의 **Authorization은 지워지면 안 된다.** 그래서 정규식을 `/api/wiki/embed/`로 앵커링한 초판 설계를 유지하고, 리뷰 포인트로 남긴다.
- PAT: GET이라 위키 읽기 스코프로 통과한다. agent-service 도구에는 영향이 없다.
- 응답의 `Cache-Control: no-store`가 게이트웨이 기본 writer보다 우선한다. 기본 writer는 헤더가 이미 있으면 덧쓰지 않는다.

### I-c. 모르는 값 — 통일 권장안 (층별)

| 층 | 모르는 값 | 이유 |
|---|---|---|
| deploy.yml 프리플라이트 | **배포 실패**(교체 전) | 교체 전에 멈추면 아무것도 내려가지 않는다. `SEARCH_MODE` 선례다 |
| wiki-backend·docs-backend(정본) | **기동 거부** | 30 권장을 따른다. 보안 스위치가 오타로 조용히 다른 값이 되면 안 된다. 거부는 배포 헬스 게이트가 잡아 직전 이미지로 자동 롤백한다 |
| gateway(노출만) | **기동은 정상, features `htmlEmbed: "off"`** + 경고 한 줄 | 게이트웨이는 단일 진입점이다. 위키 옵션 오타로 포털·ALM·로그인까지 내려가면 안 된다. compose가 제품 서비스를 게이트웨이 `depends_on`에서 뺀 원칙과 같다. 집행은 백엔드가 하므로 off 표시는 메뉴만 숨길 뿐 보안 구멍이 아니다 |

실제 배포 경로에서는 프리플라이트가 먼저 막으므로 기동 거부까지 갈 일이 거의 없다. 프리플라이트를 거치지 않는 수동 `docker compose up`에서만 백엔드가 최후 방어선이 된다.

초판 §A·§C의 "게이트웨이가 off일 때 라우트 차단"은 철회한다. 집행 위치를 둘로 나누면 반쪽 상태가 생긴다. 백엔드가 off면 서빙이 404이므로 차단은 중복이다. compose 주석에는 "검색은 lite로 접고, 임베드는 백엔드가 기동 거부한다"를 적는다.

### I-d. 서명 키가 비었을 때 — 기본 비밀값 가드와의 관계

권장안은 30의 "실효 off + ERROR"를 기본으로 두고, 기존 가드에 엄격 단계를 잇는 것이다.

| 설정 | wiki-backend 동작 | 배포 가드(`check-secrets.ps1`) |
|---|---|---|
| 기본(`PLATFORM_DEFAULT_SECRETS_POLICY` 없음 또는 `warn`) | 실효 모드 off, ERROR 로그 한 줄, 발급 200 `mode:"off"` | `::warning::` |
| `PLATFORM_DEFAULT_SECRETS_POLICY=enforce` | 모드가 off가 아닌데 키가 비었거나 짧으면 **기동 거부** | — |
| `REQUIRE_STRONG_SECRETS=true` | — | 배포 실패 |

- 이렇게 하면 기본값 `static`인 기존 설치가 업그레이드만으로 멈추지 않는다(30의 우려). 비밀값 교체를 끝낸 설치는 auth-server와 같은 스위치 하나로 잠근다. 새 env는 만들지 않고, wiki-backend compose에 `PLATFORM_DEFAULT_SECRETS_POLICY`를 넘기는 한 줄만 는다.
- **부작용**: 키 없는 새 설치는 기본값이 static이어도 사실상 off다. features는 설정값(`static`)을 노출하므로 슬래시 메뉴는 보이는데, 삽입하면 안내 상자가 뜬다. 대응은 둘이다. ① INSTALL §3 "시크릿 만들기" 목록에 이 키를 넣는다. ② 스모크 8g절에 "모드가 off가 아닌데 키 비었음 = WARN" 검사를 넣는다. 게이트웨이가 키 유무를 알게 하는 것은 비밀 경계를 넓히므로 하지 않는다.
- **백업 인벤토리**: 30은 "시크릿·백업 인벤토리 등록"을 요청했다. 운영 권장은 초판 §B 그대로다. `requiredSecretKeys`(잃으면 저장 데이터를 못 읽는 키)에는 넣지 않고 note만 남긴다. 잃어도 5분짜리 URL만 무효이고, 값은 `.env`가 `secretFiles`로 이미 번들에 실린다. 시크릿 가드(`secret-guard.ps1`)에는 등록한다. 이 차이는 리뷰어가 판정하도록 열어 둔다.

### I-e. 만료 410 / 위조 403 / off 404

- **스모크 8g 라이브**: 위조 토큰은 정확히 403이어야 한다. 401이면 permitAll 실패, 404면 라우트 문제다. `off` 모드에서는 서빙 404, 발급 200 `mode:"off"`다.
- **E2E**: TTL을 짧게 둔 dev 설정(`WIKI_EMBED_URL_TTL=PT10S`)으로 410, 프론트 재발급, 재렌더를 확인한다. `PT30M` 초과는 기동 거부(30)이므로 운영 env 문서에 상한을 적는다.
- **게이트웨이 통과**: CircuitBreaker는 4xx를 실패로 세지 않고, Retry는 `IOException`만 재시도한다. 410·403이 회로를 열거나 재시도를 부르지 않는다. nginx에는 `proxy_intercept_errors`가 없어 `{"error"}` 본문이 그대로 간다.
- **메트릭 라벨**: `wiki_embed_serve_total{result}`를 응답 코드와 1:1로 맞춘다. `ok`=200, `bad_signature`=403, `expired`=410, `off`·`not_found`=404다. 410 급증은 TTL이 너무 짧거나 노드 간 키가 어긋났다는 신호다. 403 급증은 변조 시도이거나 회전 직후 PREVIOUS 키가 빠졌다는 신호다.
- **키 회전**: 30이 `WIKI_EMBED_SIGNING_KEY_PREVIOUS`와 `kid`를 S1에 넣었으므로 초판 §B의 "Could"를 철회한다. 회전 절차는 이렇게 바꾼다. ① 현재 키를 PREVIOUS로 옮기고 새 키를 넣는다. ② 노드를 롤링 교체한다. PREVIOUS 덕에 노드 간 불일치가 403이 되지 않는다. ③ TTL(5분) 뒤 PREVIOUS를 비우고 다시 롤링한다. compose에는 `WIKI_EMBED_SIGNING_KEY_PREVIOUS: ${WIKI_EMBED_SIGNING_KEY_PREVIOUS:-}`를 더한다.

### I-f. 다이어그램 렌디션 `/renditions/{png|svg}` — 임베드 정책을 적용하지 않는다

렌디션은 서명 URL이 아니라 **일반 인증 경로**다. 프론트가 JWT로 fetch해 Blob으로 `<img>`에 넣는 기존 인라인 이미지 방식을 쓴다. 그래서 정책은 `/inline`과 같다. 30의 값(`inline`, nosniff, CORP `same-origin`, `private, max-age=60`, SVG에는 CSP sandbox)을 그대로 받는다.
- nginx·게이트웨이 변경은 없다. 일반 `wiki` 라우트(10s)와 nginx 일반 블록을 탄다. docs는 `^~ /api/docs/`가 받는다.
- 임베드 location의 쿠키·Authorization 제거가 이 경로에 **걸리면 안 된다**(인증이 필요하다). 경로가 `/api/wiki/attachments/…`라 정규식과 겹치지 않는다.
- CORP `same-origin` 유지가 맞다. `<img>`를 요청하는 쪽은 부모(위키) 문서라 같은 오리진이다.
- PDF·Word 내보내기는 서버 안에서 PNG를 읽는다(30 F-2). 게이트웨이를 타지 않으므로 운영 영향이 없다.
- **프론트 주의(§G 12와 같은 계열)**: SVG를 blob URL로 만든 뒤 "새 탭에서 열기"를 주면 안 된다. blob 문서는 응답의 CSP 헤더를 잃고 위키 오리진을 물려받는다. 그러면 서버 sanitize(`SvgSnapshotValidator`)가 유일한 방어가 된다. 확대 보기는 PNG를 쓰거나 내려받기로 둔다. SVG는 `<img>` 말고 `<object>`·`<iframe>`·`innerHTML`로 넣지 않는다.

### I-g. 재저장 업로드 경로 — 해소(30 갱신)

초판 §I에서 지적한 문제가 있었다. 별도 `POST /api/wiki/attachments/{id}/content`에 nginx 21m 블록이 없어 1MB를 넘으면 413이 난다는 것이었다. 백엔드가 30을 갱신해 재저장을 기존 업로드 경로 `POST /api/wiki/pages/{pageId}/attachments?replace=<id>&expectedVersion=<n>`로 옮기면서 이 문제는 사라졌다(30 대조 절 3번 행).
- nginx 기존 블록 `^/api/wiki/pages/[^/]+/attachments$`은 경로만 보고 쿼리 문자열은 보지 않으므로 그대로 잡힌다. 21m 상한이 적용된다.
- 게이트웨이 `wiki-long`의 `/api/wiki/pages/*/attachments` 술어도 경로만 매칭하므로 60s가 그대로 적용된다.
- 따라서 nginx·게이트웨이 변경도, 스모크 짝 검사도 필요 없다.
- 남는 확인 하나: 다이어그램은 PNG·SVG(라이트·다크)를 한 요청에 싣는다. ⚠️ 확인필요: 파트 합계가 `WIKI_MAX_ATTACHMENT_MB`(`max-request-size`)와 nginx 21m 안에 드는지 백엔드가 확인한다. 넘을 수 있으면 두 값을 함께 올린다(기존 주석 규칙).

### I-h. 토큰 마스킹 — 두 곳

30 C-6이 넘긴 대로 두 곳에서 가린다.
- **게이트웨이 `RequestLoggingFilter`**: INFO로 `path`를 남긴다(41~49행). `/api/wiki/embed/{token}/`의 토큰 세그먼트를 `***`로 바꾼 뒤 기록한다. 게이트웨이 리포 변경이다.
- **nginx 액세스 로그**: 임베드 location과 `^~ /api/docs/`(docs 임베드)에서만 `map $request_uri`로 토큰 세그먼트를 가린 `log_format`을 쓴다. 초판에서 Should였던 것을 Must로 올린다. 게이트웨이만 가리면 nginx 로그를 통해 같은 토큰이 Loki에 들어가기 때문이다.

### I-i. §H 파일 목록 증분

| 리포 | 파일 | 추가 내용 |
|---|---|---|
| gateway-server | `SecurityConfig.java` | 임베드 체인에서 CORS 끔, frameOptions 끔. 메인 체인은 바꾸지 않는다 |
| gateway-server | `RequestLoggingFilter.java` | 토큰 마스킹 |
| gateway-server | `application.yml` | 변경 없음. 재저장은 기존 `wiki-long` 경로를 탄다(I-g). off 차단 라우트는 **넣지 않는다**(I-c) |
| infra-settings | `infra/nginx/default.conf` | 마스킹 `log_format` Must(I-h). `/content` 블록은 불필요(I-g 해소) |
| infra-settings | `infra/keycloak/docker-compose.yml` | wiki-backend에 `WIKI_EMBED_SIGNING_KEY_PREVIOUS`·`PLATFORM_DEFAULT_SECRETS_POLICY` 두 줄 추가 (**겹침**) |
| infra-settings | `scripts/smoke-stack.ps1` | 8g에 키 비었음 WARN, 403·404 코드 정확 일치 |
| infra-settings | `INSTALL.md` §3 | 시크릿 목록에 `WIKI_EMBED_SIGNING_KEY` |
