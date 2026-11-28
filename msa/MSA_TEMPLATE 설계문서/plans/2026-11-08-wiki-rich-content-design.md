---
tags: [msa-template, plan, wiki, design]
date: 2026-11-08
상태: 설계 완료·리뷰 반영 — 사용자 결정 대기(blocker 2건 착수 조건), 구현 미착수
---

# 위키 리치 콘텐츠 B 묶음 — 설계·구현 계획 통합 (W9 HTML 샌드박스 임베드 · W12 차트 · W11 다이어그램)

| 날짜 | 변경 |
|---|---|
| 2026-11-08 | 초판 — 원본 6종(00·10·20·30·31·32) 병합 |
| 2026-11-08 | 리뷰(40: blocker 2·major 10·minor 17, 확정 결정 위반 0) 반영 — blocker 2건을 S1 착수 조건으로, 서명 페이로드 인스턴스 구분·에셋 유예·모드 변조 테스트·XFO 확정, 결정 질문지 22건으로 통합, §11 리뷰 반영 현황 신설. 수정 지점마다 `(리뷰 B1)` 식 꼬리표 |

## 0. 한 줄 요약과 이 문서의 위치

**한 줄:** 받은 HTML(단일·zip 번들)을 첨부로 올려 서명 단기 URL로 서빙되는 샌드박스 iframe에 보여 주고, 표를 감싼 `:::chart`로 차트를 그리고, 전체 화면 편집기로 그린 다이어그램을 첨부(JSON + 스냅샷)로 저장한다. 본문 저장 포맷은 마크다운 그대로이고 새 블록은 지시자 한 줄이다.

**위치:** 산출물 정본은 우리 위키 '개발' 스페이스여야 한다(확정 결정 "작업기록 문서"). 플랫폼 MCP 토큰이 401이라 Obsidian에 먼저 기록한다. 토큰을 재발급하면 위키로 옮기고 이 파일은 사본으로 둔다.

**정본 규칙:** API·데이터·헤더는 [[2026-11-08-wiki-rich-content/30_backend_contract|30 백엔드]], 화면은 [[2026-11-08-wiki-rich-content/20_designer_spec|20 디자인]]이다. [[2026-11-08-wiki-rich-content/32_ops_contract|32 운영]]은 §I가 본문보다 우선하되, §I-a의 XFO 판단은 폐기한다(리뷰 M1). 그 밖에 [[2026-11-08-wiki-rich-content/31_frontend_contract|31 프론트]], [[2026-11-08-wiki-rich-content/10_planner_spec|10 기획]], [[2026-11-08-wiki-rich-content/00_brief|00 브리프]], [[2026-11-08-wiki-rich-content/40_review|40 리뷰]]가 있다. 원본은 고치지 않았다. 리뷰로 설계가 바뀐 곳은 이 문서에 **"원본 30/31과 다름"**으로 표시했고, 이 문서가 이긴다.

**관련 문서:** [[49 작업 목록 — 경쟁 분석 반영·플러그인 모델·잔여 (2026-11-08)]] §2-1·§2-2, [[48 리니어·아틀라시안·노션·어파인 강점 분석과 적용 포인트 (2026-11-07)]].

## 1. 문제·목표·범위

**문제.** AI 산출물이 HTML로 오는데 위키는 내려받기 첨부로만 둔다(`/inline`은 415). 그림은 Mermaid 텍스트뿐이고 표를 차트로 볼 방법이 없다.

**왜 지금.** Confluence Cloud는 HTML 매크로를 없앴고 Notion은 URL 임베드뿐이다. "AI 산출물을 그대로 받아 안전하게 보여 주는 위키"는 에이전트 서비스와 합쳐지는 차별점이다(48 A7, 49 §2-1).

**성공 기준.** 핵심 흐름이 실스택 dev에서 끝까지 돈다. 목업은 흐름과 iframe 속성만 확인하고 HTML 내용은 실스택에서만 본다(리뷰 M6). 탈출 시도가 static·scripts 두 모드에서 전부 막힌다. 지시자마다 왕복 테스트가 있다. off에서는 안내 상자만 보이고 **임베드** 서빙은 404다. 내려받기는 남는다(리뷰 M6).

**포함.** 공통 블록 틀·스위치·서명 URL, W9 단일·번들 HTML과 색인·docs 렌더·에이전트 도구 계약, W12 막대·선·원형, W11 편집기와 스냅샷.

**제외.** W13 화이트보드, 본문 raw HTML, W11-b draw.io 가져오기·W11-c Yjs(스키마는 막지 않게), 집계·외부 소스 차트, W8(결정 전), 어떤 모드든 `connect-src` 허용. W10 붙여넣기 변환은 어느 원본에도 계약이 없어 S5로 미룬다(리뷰 m15).

**저장 포맷 게이트 통과 근거.** 세 항목 모두 editor-parity-gap §5의 A안(확장 문법)이다. 본문에는 remark-directive 지시자 한 줄만 남고, 무거운 내용(HTML 번들, 다이어그램 JSON·스냅샷)은 첨부에 둔다. 차트는 데이터가 본문 GFM 표 그대로라 지시자를 모르는 렌더러에서도 표로 열화된다. 보기 렌더의 raw HTML 미렌더와 에디터 `html:false`는 바꾸지 않는다. HTML은 서버 CSP sandbox가 걸린 격리 iframe 안에서만 돈다. C안(구조화 정본 전환)은 열지 않는다.

## 2. 아키텍처 한 장

```
 [업로드]                       [본문(마크다운)]                    [보기]
 POST /pages/{p}/attachments    ::html-embed{attachment=12 ...}    MarkdownView → remarkRichBlocks
   ?kind=html|diagram           :::chart{type=bar ...} + GFM 표       │
   ?replace={id}&expectedVersion=n  ::diagram{attachment=31 ...}      ├─ :::chart → ChartRenderer(recharts, lazy)
   (공동 편집: pending=false)                                         │        (서버 의존 없음)
        │                                                             ├─ ::diagram → GET /attachments/31/renditions/
        ▼                                                             │     svg-light|svg-dark|png  (JWT fetch → Blob → <img>)
 attachment.kind = FILE|HTML|HTML_BUNDLE|DIAGRAM                      │
   ├─ HTML_BUNDLE → attachment_bundle_entry (풀어서 항목별 저장)       └─ ::html-embed
   ├─ DIAGRAM     → attachment_rendition (SVG_LIGHT·SVG_DARK·PNG)          │ ① GET /attachments/12/embed  (JWT, 페이지 VIEW)
   └─ HTML 계열   → attachment_text (S4, 색인용)                            │    → {mode, url, expiresAt, version, kind}
 confirm·정리 스케줄러: isReferencedBy = inline URL 또는 지시자 정규식      │ ② <iframe src=url sandbox=""|"allow-scripts">
                                                                           ▼
 nginx  ─(Cookie·Authorization 제거, 토큰 마스킹, burst≥200)→ gateway embed 체인(permitAll GET, CORS 끔)
        → wiki-backend embed 체인(무상태) → GET /api/wiki/embed/{token}/{path}
            토큰 = HMAC(v1.aud.id.version.exp.mode.kid), aud = wiki|docs, 실효 모드 = min(토큰, 설정, docs 상한)
            진입 문서는 exp 엄격, 하위 에셋은 exp + 유예(D5)
            응답 헤더: CSP sandbox(+allow-scripts) · nosniff · CORP cross-origin · XFO SAMEORIGIN
                       · Referrer no-referrer · Cache private · Set-Cookie 없음
 docs: nginx /api/docs/ → docs-backend 직접(게이트웨이 없음, 실효 모드 static 상한, 첨부 유입 경로는 D19)
```

iframe은 액세스 토큰을 실을 수 없으므로 인증된 발급 GET이 서명 URL을 주고, 서빙 경로는 서명만 본다. 렌더 모드의 정본은 발급 응답의 `mode`다. docs 빌드는 게이트웨이 features를 못 읽기 때문이다(30 K4).

## 3. 계약 요약

### (a) 지시자 문법과 왕복 규칙 (31 §A)

| 지시자 | 꼴 | 속성 | 비고 |
|---|---|---|---|
| HTML 임베드(리프) | `::html-embed{attachment=12 height=480 title="분기 리포트"}` | `attachment` 숫자, `height` 160~1600(480이면 생략), `title` | 노드 `htmlEmbed`, atom·draggable |
| 차트(컨테이너) | `:::chart{type=bar x="월" y="신규,완료" title="…" legend=bottom}` + GFM 표 + `:::` | `type` bar·line·pie, `x`, `y`, `title`, `colors`, `legend`, `xLabel`·`yLabel`, `values` | 노드 `chartBlock`, `content: "block+"`, 첫 표만 읽음 |
| 다이어그램(리프) | `::diagram{attachment=31 title="배포 흐름" alt="다이어그램: …"}` | `attachment`, `title`, `alt`(300자) | `w`·`h`는 두지 않고 렌디션 메타에서 받음(리뷰 m11) |

왕복 규칙은 한 줄 전체 매칭, 모르는 속성 `extra` 보존, 고정 직렬화 순서, 이스케이프된 꼴 승격이다. 참조 판정 정규식은 프론트·백엔드가 같다: `^\s*::(html-embed|diagram)\{[^}\n]*\battachment="?(\d+)"?`.

### (b) REST API (30 §B·§C·§F)

| 메서드·경로 | 요청 | 응답 | 오류 |
|---|---|---|---|
| `POST /api/wiki/pages/{pageId}/attachments?pending=true&kind=html` | multipart `file`(.html·.htm·.zip) | 201 `AttachmentResponse` + `kind`·`entryPath`·`fileCount`·`hasText`·`hasScripts` | 400 판별·번들 규칙 위반, 413 크기, **실효** 모드 off면 400 "관리자가 HTML 임베드를 껐습니다."(리뷰 m14) |
| 같은 경로 `?pending=false&kind=html\|diagram` | 위와 같음 | 201, 즉시 CONFIRMED | 공동 편집 세션 전용. confirm을 부르지 않는다(리뷰 B1, **원본 31 §D-3과 다름**) |
| 같은 경로 `?kind=diagram` | `file`(JSON v1) + `svgLight`·`svgDark`·`png`, 쿼리 `svgWidth`·`svgHeight` | 201 + `renditions[{role,url,width,height}]` | 400 SVG 검사 실패, 413 파트 상한 |
| 같은 경로 `?replace={id}&expectedVersion={n}` | 위와 같은 multipart | 200(같은 id, 버전 +1, 즉시 확정). HTML이면 `entry_path`·`has_scripts`·번들 항목을 다시 계산한다(리뷰 M8) | 409 "다른 사용자가 먼저 저장했습니다…", 400 종류 불일치·다른 페이지 |
| `GET /api/wiki/attachments/{id}/embed` | JWT, 페이지 VIEW | 200 `{mode, url\|null, expiresAt\|null, version, kind}`, `no-store` | 403 권한, 404 없음, 400 HTML 계열 아님. off는 200 `mode:"off"` |
| `GET /api/wiki/embed/{token}/{path…}` | 서명만 | 200 파일(경로 생략 시 진입 파일) | 403 위조·모르는 kid·**다른 인스턴스 aud**(리뷰 M3), 410 만료, 404 off·없음·경로 탈출 |
| `GET /api/wiki/attachments/{id}/renditions/{svg-light\|svg-dark\|png}` | JWT. `?v=`는 캐시 무효화용이고 서버는 무시하며 현재 버전을 낸다(리뷰 m7) | inline, CORP same-origin, private 60s, SVG엔 CSP sandbox | 403·404 |
| `GET /api/wiki/attachments/{id}` | 기존 | 응답 헤더 `X-Attachment-Version` 추가 | 기존 |

**같은 이름 갈아끼우기(W23) 규칙(리뷰 M8·B1, 원본 30과 다름).** 같은 이름 갈아끼우기는 `kind=file`에서만 돈다. `kind≠file`이면 같은 이름 확정 첨부가 있어도 새 첨부를 만든다. 다른 kind의 행을 덮지 않는다. 프론트는 HTML·다이어그램 파일명에 고유 접미를 붙여 이중으로 막는다.

### (c) 서빙 응답 헤더 (30 §C-5 정본)

| 헤더 | static | scripts |
|---|---|---|
| CSP | `sandbox; default-src 'none'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self' data:; form-action 'none'; base-uri 'none'; frame-ancestors 'self'` | `sandbox allow-scripts; default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self' data:; media-src 'self' data: blob:; connect-src 'none'; form-action 'none'; frame-src 'none'; worker-src 'none'; base-uri 'none'; frame-ancestors 'self'` |
| `X-Content-Type-Options` | `nosniff` | 같음 |
| CORP | `cross-origin`(불투명 오리진의 자기 에셋 허용) | 같음 |
| ACAO | `*`(에셋, credentials 없음) | 같음 |
| `X-Frame-Options` | **`SAMEORIGIN` 명시로 확정**(별도 호스트면 생략). wiki-backend 임베드 체인은 `frameOptions(sameOrigin)`, 게이트웨이 임베드 체인은 다운스트림 값을 통과시킨다. 32 §C 표·§I-a·§I-i·§F curl의 "끈다"는 30 이전 판을 읽은 것이라 **폐기**한다(리뷰 M1) | 같음 |
| `Referrer-Policy` | `no-referrer` | 같음 |
| `Cache-Control` | `private, max-age={남은 TTL}` | 같음 |
| `Permissions-Policy` | camera·microphone·geolocation·payment·usb 전부 `()` | 같음 |
| `Set-Cookie` | 없음 | 없음 |

CSP 문자열은 30 값 하나로 통일하고 32 §C의 변형은 쓰지 않는다(리뷰 m6). 오류 응답(403·404·410)에도 전부 붙인다. 어떤 모드에서도 `allow-same-origin`·`allow-forms`·`allow-popups`·`allow-top-navigation`·`allow-modals`·`allow-downloads`는 없다. `'self'`는 위키 오리진 전체를 덮지만 RT 쿠키가 `SameSite=Lax`라 불투명 오리진 하위 요청에 실리지 않는다. E2E로 확인하고 경로 한정 소스는 후속으로 둔다(리뷰 m13).

### (d) 스위치 `WIKI_HTML_EMBED` 층별 처리 (30 §D, 32 §I-c)

| 층 | 하는 일 | 모르는 값 |
|---|---|---|
| wiki-backend(정본) | 업로드 허용, 발급 `mode`, 서빙 헤더. 모두 **실효** 모드 기준(키 비었음 반영, 리뷰 m14) | 기동 거부 |
| docs-backend | 같음, `max-mode: static` 프로필 상한(env `DOCS_HTML_EMBED`) | 기동 거부 |
| gateway | features `wiki.htmlEmbed` 노출만(off 차단 라우트는 철회) | 기동 정상, `off` 노출 + 경고 |
| deploy.yml 프리플라이트 | 값 검증(`SEARCH_MODE` 선례) | 배포 실패 |
| wiki-front | features는 슬래시 노출만, 렌더는 발급 `mode` | 키 없음·모르는 값은 `off` |

off일 때: 업로드 400, 발급 200 `mode:"off"`, 서빙 404, 기존 첨부는 첨부 패널 내려받기로 남는다. 차트·다이어그램은 스위치와 무관하다. compose profile은 쓰지 않는다(새 컨테이너 없음).

### (e) 서명 토큰과 키 운영 (30 §C-3, 32 §B·§I-d·§I-e)

- **페이로드(리뷰 M3, 원본 30과 다름):** `v1.{aud}.{attachmentId}.{version}.{expEpochSec}.{mode}.{kid}`. `aud`는 `wiki`·`docs` 중 하나이고 프로필에서 고정한다. 서빙 때 자기 인스턴스 값과 다르면 403이다. wiki와 docs는 DB가 달라 첨부 id가 겹치기 때문이다. 키를 복사해도 docs 토큰으로 팀 위키 첨부가 열리지 않는다.
- **에셋 만료(리뷰 M2, 원본 30과 다름, D5):** 진입 문서 경로는 `exp`를 엄격히 본다. 같은 토큰의 하위 에셋은 `exp + 유예`까지 허용한다(권장 유예 30분, `WIKI_EMBED_ASSET_GRACE=PT30M`). 이미 열린 iframe에서 늦게 받는 이미지·폰트·동적 import가 5분 뒤 410으로 깨지는 문제를 막는다. 유예 밖은 410이다. 진입 문서가 엄격하므로 새로 여는 화면은 여전히 5분 창을 따른다.
- **생성:** `openssl rand -hex 32`(32바이트 이상). 다른 내부 토큰은 재사용하지 않는다. `.env.example`에 "docs 키는 wiki 키와 달라야 한다"를 적는다(리뷰 M3).
- **노드 동일:** wiki-backend는 scale 2라 노드별 임시 키를 금지한다. 단일 노드인 docs만 비면 임시 키를 허용한다.
- **회전:** 현재 키를 `WIKI_EMBED_SIGNING_KEY_PREVIOUS`(검증 전용)로 옮기고 새 키로 롤링한 뒤, TTL과 유예가 지나면 PREVIOUS를 비운다. S1에 포함된다. 32 §B 본문의 "동시 재생성"은 쓰지 않는다.
- **비었을 때:** 실효 off + ERROR 로그, `PLATFORM_DEFAULT_SECRETS_POLICY=enforce`면 기동 거부(D2). `secret-guard.ps1`에는 조건부로 등록한다.
- **백업:** 잃어도 발급된 URL만 무효라 `requiredSecretKeys`에 넣지 않고 note만 남긴다(리뷰 판정 "필수 아님이 맞다").
- **TTL:** `WIKI_EMBED_URL_TTL=PT5M`, PT30M 초과는 기동 거부. 권한 회수 지연은 진입 문서 기준 TTL만큼이다.

### (f) 첨부 상한

| 대상 | 상한 | 키·검사 위치 |
|---|---|---|
| 업로드 요청 전체 | `WIKI_MAX_ATTACHMENT_MB`(20) | Spring multipart, 413 |
| nginx `client_max_body_size` | 21m(= 위 값 + 1m) | nginx |
| nginx 임베드 `limit_req burst` | **200 이상**(번들 파일 상한 이상) 또는 토큰 단위 키(리뷰 M9) | nginx |
| zip 파일 수 | 200 | `WIKI_EMBED_ZIP_MAX_ENTRIES` |
| zip 풀린 합계 | **값 하나로 확정, D3**(리뷰 권장 50MB, 30은 100MB) | `WIKI_EMBED_ZIP_MAX_TOTAL_SIZE`(env 이름은 30 쪽으로 통일, 리뷰 m3) |
| zip 항목 하나 | 20MB, 압축률 100:1 초과 거부 | `WIKI_EMBED_ZIP_MAX_ENTRY_SIZE` |
| 추출 텍스트 | 100,000자(초과 시 자르고 `truncated`) | `WIKI_EMBED_TEXT_MAX_CHARS` |
| 다이어그램 JSON / SVG 장당 / PNG | 5MB / 5MB / 4MB(합계 최악 19MB) | 서비스 |
| 이미지 노드 data URI | png·jpeg·gif·webp만, 디코딩 후 1MB | 서비스(svg data URI 거부) |

zip 즉시 거부 목록과 허용 확장자는 30 §B-3이다. 여기에 셋을 더한다(리뷰 m9). 정확히 같은 이름의 중복 항목, NFC/NFD 정규화 후 같은 경로, 번들 안 `.html` 항목의 UTF-8 검사 실패다. 저장 키는 항목 경로에서 만들지 않는다(local 저장소 디스크 경로 보호).

### (g) 스토어 함수 5개 (31 §B-2)

```ts
uploadAttachment(pageId, file, { kind: "html", pending, signal, onProgress }): Promise<Attachment>  // 기존 확장
issueEmbedUrl(attachmentId): Promise<EmbedTicket>          // 403·404 → AttachmentAccessError, 캐시 안 함
saveDiagram(input: SaveDiagramInput): Promise<Attachment>  // 409 → DiagramConflictError
loadDiagram(attachmentId): Promise<{ doc: DiagramDocV1; version: number }>  // 버전은 X-Attachment-Version
fetchRendition(attachmentId, role: RenditionRole, version): Promise<Blob>
```

api·mock 양쪽에 같은 의미론으로 넣는다. `EmbedTicket.url`은 어댑터가 docs 접두를 끝낸 값이다. `DiagramDocV1` 정본은 31 §D-5이고 백엔드는 `version`과 라벨 필드에만 의존한다. 공동 편집 세션에서는 `uploadAttachment`·`saveDiagram`이 `pending:false`로 올리고 `confirmAttachments`를 부르지 않는다(리뷰 B1, 원본 31 §D-3과 다름).

### (h) DS 선행 3건 (20 §F-2, 31 §I-18) — 슬라이스별로 묶음(리뷰 M10)

| # | 항목 | 발행본(가칭) | 필요 슬라이스 |
|---|---|---|---|
| 1 | 토큰 `color.chart.categorical.1~8` 라이트·다크(값은 `@atlaskit/tokens` 20.7.0 같은 이름 실측) | `@chanho/tokens` 0.8.0 | S2 |
| 2 | `Modal size="fullscreen"` + `hideHeader` | `@chanho/react` 0.18.0 | S3 |
| 3 | `Modal` Esc 가로채기(`onEscapeKeyDown` 또는 `closeOnEscape`) | `@chanho/react` 0.18.0 | S3 |

S1은 DS 선행이 없다. 31 §H의 "프론트 착수 전 DS 발행"은 S2·S3에만 적용한다. `useTokenColors` 이전은 선택이다. 노드 전용 토큰과 임시 `className` 전체 화면 모달은 만들지 않는다.

### (i) 문서 간 어긋남 처리표 — 31 §I 17건 + 그 밖의 차이

| # | 어긋남 | 따른 문서 | 처리 |
|---|---|---|---|
| 31-2 | "410이면 1회 재발급"은 부모가 iframe 상태를 못 봐 불가 | 31(리뷰 M2) | 만료 60초 전 사전 재발급 + 재마운트 재발급 + "다시 불러오기". 20 A-3·30 동기화 항목·32 §B 회전 3·§I-e E2E의 410 재발급 문구는 이 뜻으로 대체한다. 열린 iframe의 늦은 에셋은 §3(e) 유예 |
| 31-3 | scripts 높이 보고를 보내는 쪽 없음 | 30 §C-7(리뷰 해소) | 외부 파일 `__wiki/embed-height.js` 주입(S4). 31의 "`'unsafe-inline'` 안" 문구는 30으로 대체 |
| 31-4 | `html-to-image`는 `foreignObject`를 만들어 검사에 걸림 | 31 | 스키마에서 SVG를 직접 그린다. 의존성 추가 없음 |
| 31-5 | `loadDiagram` 버전 출처 없음 | 30(리뷰 해소) | 내려받기 응답 `X-Attachment-Version` |
| 31-6 | 새 다이어그램이 같은 이름 갈아끼우기(K2)를 타는지 | 리뷰 M8 | `kind≠file`이면 갈아끼우기를 끄고 프론트도 고유 파일명. §3(b) |
| 31-7 | D2 "지시자 불변" vs `title`·`alt` 갱신, replace 즉시 확정 | 31 | id 불변·`title`·`alt` 갱신 허용(리뷰 동의). 즉시 확정은 D10 |
| 31-8 | "본문에 넣기"는 편집 화면에 패널이 없어 불가 | 리뷰 2-1 | S1 범위 밖. 넣는다면 `…/edit?insertAttachment={id}`(D17) |
| 31-9 | "새 엔진 의존성 없음"은 wiki-front 기준 틀림 | 31 | recharts·@xyflow/react·@dagrejs/dagre를 ALM과 같은 버전으로 추가 |
| 31-10 | 공동 편집 플래그 "꺼짐" 전제 틀림 | 31 + 리뷰 B1·M7 | 프론트 동시 배포 필수(위험 높음). 공동 편집 확정은 confirm이 아니라 `pending=false` 업로드 |
| 31-11 | 구 프론트는 리프 지시자를 안 보이게 그림 | 31(리뷰 M6) | 모르는 리프 지시자 원문 폴백을 S1에 포함 |
| 31-12 | 다이어그램 `w`·`h` 위치 | 31(리뷰 m11) | 지시자에 두지 않음. 20 G-1 속성 목록의 `w h`는 지운 것으로 읽는다 |
| 31-13 | 확대 보기 "편집" vs "편집 화면에서만" | 31 | 편집 경로로 이동만 |
| 31-14 | `load` 2회째 "카드로 교체"는 오탐 | 31 | 안내 띠 + 되돌리기. refresh 처리는 D14 |
| 31-15 | off 상태 다운로드 버튼 | 20(S3 AC) | 블록에서 숨김, 첨부 패널 내려받기는 남김(D9) |
| 31-16 | 리프 `::chart{source=…}` vs 컨테이너 | 10·20·30·31 | 컨테이너(D4) |
| 31-17 | 목업 첨부 미지원에서 동등 구현 요구 | 31(리뷰 동의) | S1에 메모리 목업 최소판 |
| 31-18 | DS 목록에 Esc 가로채기 누락 | 31(리뷰 동의) | DS 선행 3번, S3 선행(D21) |
| M1 | XFO: 30 `SAMEORIGIN` vs 32 §I-a "끈다" | 30 | §3(c). 32 §I-a는 폐기 |
| m4 | 렌디션 경로 `{png\|svg}` vs `{svg-light\|svg-dark\|png}` | 30 | 30 |
| m2 | 높이 클램프 120~10000(30) vs 160~1600(20·31) | 20(화면) | 160~1600 |
| M5 | scripts 서빙은 기획상 S4, 30·31은 S1에 구현·시험 | 30·31(리뷰 M5) | §5 S1 참조 |
| m5·m6 | 32 본문의 compose 주석("off면 라우트 차단", "키 비면 503")·curl 기대("CORP same-origin")·static CSP 변형 | 32 §I·30 | 이 문서에는 정본 값 하나만 둔다 |
| m1 | 30 K5 "MCP 체인처럼 CORS 없는 체인" — MCP 체인도 CORS를 쓴다 | 리뷰 | 요구(임베드 체인 CORS 끔)는 유지, 근거 문장만 틀림 |

## 4. 화면 요약 (20 정본)

**공통 첨부 블록 셸.** `md-attach-block` + `is-html|is-diagram|is-chart`, 그림자 없는 카드에 40px 헤더(아이콘·제목·메타·툴바)를 둔다. 툴바는 hover 전용이 아니라 상시 노출한다(Notion과의 편차, 키보드 근거). 편집기 NodeView는 같은 DOM이고, iframe 위 투명 덮개로 노드 선택을 지킨다. "새 탭에서 열기"는 새로 발급한 URL을 `rel="noopener noreferrer"`로 연다. 다이어그램 SVG는 blob URL 새 탭을 쓰지 않는다(리뷰 m17, 32 §I-f). 상세는 [[2026-11-08-wiki-rich-content/20_designer_spec|20]] §A.

**상태 7종 문구.**

| 상태 | 표현 | 문구 |
|---|---|---|
| 로딩 | 예약 높이 Skeleton(HTML `height`, 차트 320, 다이어그램 비율) | 스크린리더 "HTML 문서 불러오는 중" 등 |
| 오류 | `md-alert-caution` + 다시 시도. 자동 재발급은 렌더 전 사전 판정만(리뷰 M2) | "이 HTML 문서를 불러오지 못했습니다. 첨부가 지워졌거나 잠시 연결이 끊겼습니다." |
| off | `md-alert-note`, 파일명만 | "관리자가 HTML 임베드를 껐습니다. 첨부 파일: report.html" |
| 스크립트 차단 | static + `hasScripts`, 닫기 가능 띠 | "이 문서의 스크립트는 실행되지 않습니다(관리자 설정). 스크립트로 그리는 차트·버튼은 비어 보일 수 있습니다." |
| 권한 없음 | `Lock`, 파일명·크기 숨김 | "이 내용을 볼 권한이 없습니다." |
| docs 읽기 | 편집·설정·드래그 없음, HTML은 static | 없음 |
| 다크 | 시맨틱 토큰 자동 전환, iframe 배경은 칠하지 않음 | 없음 |

**HTML.** 높이는 지시자 `height`(기본 480, 160~1600)이고, 아래 높이 핸들(`role="separator"`, ↑↓ 16px)은 편집 화면에서만 저장한다. S1 진입은 슬래시와 드롭(`.zip`은 "HTML 번들로 넣기/첨부만 하기" 팝오버) 둘이다. 첨부 패널 "본문에 넣기"는 S1 밖이다(리뷰 M10, D17). scripts 문서의 Lozenge "스크립트 실행 · 격리됨"은 S4다(D15).

**차트.** `figure` + `aria-describedby`가 표를 가리키고, SVG는 `aria-hidden`, 애니메이션은 끈다. 설정 대화상자는 720px 2열이고 종류·제목·범주 열·값 열·색·범례·축 라벨·값 표시를 둔다. 숫자 해석·상한(행 500, 계열 8, 원형 조각 8)은 31 §C-3이다.

**다이어그램.** 전체 화면 모달에 상단 도구, 팔레트 216px, 캔버스, 속성 패널 280px을 둔다. 도형 6종, 색 7종(기존 시맨틱 토큰 조합), 간선 직선·직각·곡선이다. 보기는 라이트·다크 스냅샷 `<img>`이고 클릭하면 확대 보기다.

**키보드·접근성.** 화살표 16px 이동, Enter·F2 라벨 편집, Ctrl+Z/Y·D·A·S, `?` 도움말을 둔다. Esc는 라벨 해제, 선택 해제, 닫기 확인 순으로 한 단계씩 처리한다. 마우스 없는 연결은 속성 패널의 "연결" 버튼이다. iframe `title`과 다이어그램 자동 대체 문장 규칙, 대비 검증 10건은 20 §D-5·§E다.

## 5. 슬라이스와 구현 계획

**공통 선행.**
- 착수 직전 `git status -sb`·`git log -5`를 보고 파일 지정 스테이징만 쓴다.
- 마이그레이션 번호(V45 다음)와 통합 테스트 번호(w41)를 착수 직전 확인한다.
- 공동 편집이 켜져 있어(6ed1c15) 롤링 중 구·신 프론트가 같은 문서를 편집하면 새 블록이 사라진다. **위험 높음**이다. wiki·docs 프론트를 백엔드 직후 같은 창에 배포하는 절차를 32 §F 배포 순서에 넣는다(리뷰 M7).
- docs-backend는 별도 디스패치다. 배포를 겹치지 않는다(10-18 교훈).

**크기(리뷰 M10, 기획 §6과 다름).** S1 L, S2 M, S3 XL, S4 L.

**다른 세션과 겹치는 파일.** 2026-11-08 현재 infra-settings 작업 트리에 pg_stat_statements 세션의 미커밋 변경이 있다. Redis AUTH 커밋(9ba4227)도 compose·`.env.example`을 막 고쳤다. 겹치는 파일은 다음과 같고, **그 세션 커밋이 들어간 뒤 착수**한다.

| 파일 | 이 묶음에서 바꿀 내용 |
|---|---|
| `infra/keycloak/docker-compose.yml` | 세 서비스 env, PREVIOUS 키, 비밀값 정책 |
| `infra/keycloak/.env.example` | 설치 옵션 블록, docs 키 분리 문구 |
| `scripts/smoke-stack.ps1` | 8g절 |
| `scripts/tests/compose-hardening.test.ps1` | env 검사 |
| `infra/backup/inventory.json` | "복구 필수 아님" note |
| `infra/README.md`, `runbooks/index.md` | 설치 옵션 절 |
| Grafana `platform-jvm-http.json` | 임베드 패널 행(S1 밖, S4 이후 — 리뷰 M10) |

wiki-front도 다른 세션의 미커밋 `App.tsx`(`EDITOR_BUNDLED` 이동과 겹침)와 `platformApi.ts`(`products`) 작업이 있다.

### S1 — HTML 임베드 MVP와 보안 기반 (F1·F2·S1·S2·S3·H1, F5는 D19에 따름)

**착수 조건 — blocker 2건.** 둘 다 풀려야 S1 구현을 시작한다.

| # | 문제 | 리뷰어 권장 수정 | 이 문서의 처리 |
|---|---|---|---|
| **B1** | 31 §D-3은 공동 편집 세션에서 삽입 전에 `confirmAttachments`를 부른다. 백엔드 confirm은 **DB에 저장된 본문**의 참조를 본다(`AttachmentService.java:323-324`). 공동 편집 중에는 본문이 아직 저장되지 않아 confirm이 400을 내고 첨부가 지워진다. 기존 이미지 경로도 같은 구조라 이미 깨져 있을 수 있다. **코드 판독 추론이다** | 실스택 두 탭에서 이미지 드롭으로 **먼저 재현**한다. 공동 편집 경로는 confirm 대신 `pending=false` 업로드(즉시 CONFIRMED)로 바꾼다. `kind≠file`이면 같은 이름 갈아끼우기를 끄거나 고유 접미를 강제한다 | 재현을 S1 0단계로 둔다. 재현되면 §3(b)·(g)의 `pending=false` 계약과 `kind≠file` 갈아끼우기 끔을 적용한다(**원본 30·31과 다름**). 재현되지 않으면 원인을 기록하고 31 §D-3을 유지한다. 기존 이미지 경로 결함이면 이 묶음과 별도로 고친다. 결정 D20. S1 테스트 첫 줄 `AttachmentUploadTest.collabUploadIsConfirmedWithoutSavedBody` |
| **B2** | docs는 별도 `docsdb`·local 저장소이고 정리 스케줄러가 꺼져 있다. docs의 쓰기는 임포터뿐인데 `myFront/scripts/sync-docs.mjs`는 첨부를 다루지 않는다. HTML·다이어그램 첨부와 렌디션을 docs로 들여오는 계약이 어디에도 없어 F5를 실스택에서 확인할 수 없다 | 사용자 결정으로 올린다. ① S1의 F5를 "docs 빌드가 렌더할 수 있다(목업·프록시 확인)"로 낮추고 임포터 첨부 지원은 후속. ② 임포터에 첨부 업로드(`kind`·렌디션 포함) 계약을 30에 더해 선행 | 결정 D19. 답이 오기 전까지 F5는 S1 Must에서 빼고 "F5 문구 보류"로 둔다. ②를 고르면 S1 앞에 "S0 임포터 첨부 지원"(myFront `sync-docs.mjs`, docs 임포터 업로드 경로)을 넣는다 |

**범위(리뷰 M5·M10).** scripts 모드 **서빙**(두 CSP, sandbox `allow-scripts`, 탈출 E2E 두 모드)은 S1에 둔다. static만으로 내면 fetch·parent 접근·외부 요청 시험이 "스크립트가 안 돌아서 통과"가 되어 보안 계약을 먼저 고정한다는 S1의 목적이 무너진다. 운영 기본값은 static 그대로다. scripts 모드의 **사용자 기능**(높이 주입·보고, 보안 Lozenge)은 S4로 옮긴다. S1에서 빼는 범위 크립은 `PageAttachments`를 메타 훅으로 옮기는 리팩터링, 첨부 패널 "본문에 넣기", 높이 postMessage 테스트, Grafana 패널, Lozenge다.

| 리포 | 새 파일 | 수정 파일 |
|---|---|---|
| wiki-backend | `attachment/AttachmentKind`, `embed/{HtmlEmbedMode,HtmlEmbedProperties,EmbedTokenSigner,HtmlEmbedService,HtmlEmbedController,EmbedResponseHeaders}`, `export/ExportDirectives`, `HtmlScriptDetector`, 마이그레이션 V46 | `Attachment`·`AttachmentVersion`, `AttachmentService.upload`(kind 분기, `kind≠file` 갈아끼우기 끔, B1 결과에 따른 `pending=false` 경로), `AttachmentMediaTypes`, `AttachmentReferences`, `AttachmentReconciliationService`, `AttachmentResponse`, `SecurityConfig`·`DocsSecurityConfig`·`WebMvcConfig`, `application{,-docs,-dev}.yml`(aud·유예), `MarkdownPdfRenderer`·`MarkdownDocxRenderer` |
| gateway-server | 모드 속성 클래스(`search/` 선례 옆) | `SecurityConfig`(embed 체인: GET permitAll, CORS 끔, 리소스 서버 없음, XFO는 다운스트림 통과), `PlatformFeaturesController`(`wiki.htmlEmbed`), `RequestLoggingFilter`(토큰 마스킹) |
| infra-settings | `scripts/e2e/wiki-html-embed-escape.js` | 겹침 표(Grafana 제외), `infra/nginx/default.conf`(임베드 location, `^~ /api/docs/`에 Cookie·Authorization 제거 두 줄, `limit_req_zone embed_serve` burst ≥200, 마스킹 `log_format`), `deploy.yml` 프리플라이트, `scripts/lib/secret-guard.ps1`(+테스트), `INSTALL.md` §3·§4, `installation-cases.md` D, `secret-rotation.md` |
| wiki-front | `lib/{remarkRichBlocks,attachmentReferences,usePageAttachmentMeta}.ts`, `editor/extensions/{htmlEmbed,directiveAttrs}.ts`, `components/rich/{AttachmentBlockFrame,BlockStateNotice,BlockResizeHandle,HtmlEmbedFrame,HtmlEmbedBlock}.tsx`, `editor/components/HtmlEmbedNodeView.tsx`, `public/mock-embed.html` | `base.ts`, `slashMenu.ts`, `InsertMenu.tsx`, `WikiEditor.tsx`(참조 판정·드롭·공동 편집 업로드), `MarkdownView.tsx`(모르는 리프 폴백 포함), `PageViewPage.tsx`, `store/{model,api,mock}/attachments.ts`, 배럴 셋, `wikiStore.ts`, `platformApi.ts`, `app/testUtils.tsx`, `lib/readOnly.tsx`, `lib/exportContent.tsx`, `app.css` |

**완료 기준.**
- B1 재현 결과 기록과 `collabUploadIsConfirmedWithoutSavedBody`(리뷰 B1).
- K1 회귀(`AttachmentReferencesTest.directiveCountsAsReference`, `keepsPendingHtmlReferencedByDirective`)가 녹색이고, 프론트 판정 함수와 공용 픽스처로 묶인다.
- 백엔드 `HtmlEmbedServingTest`·`EmbedTokenSignerTest`·`HtmlEmbedControllerTest`·`DocsHtmlEmbedTest`·`HtmlEmbedPropertiesTest`·`HtmlEmbedMetricsTest`. `EmbedTokenSignerTest`에 `rejectsModeTampering`·`rejectsUnknownKid`(리뷰 M4)·`rejectsOtherInstanceAudience`(리뷰 M3)·`assetWithinGraceAfterExpiry`·`entryRejectedAfterExpiry`(리뷰 M2)를 더한다. `AttachmentUploadTest.sameNameDoesNotReplaceAcrossKinds`(리뷰 M8).
- 게이트웨이 `EmbedSecurityChainTest`·`PlatformFeaturesControllerTest`.
- 프론트 `App.w41-html-embed.test.tsx`, 소스 grep 정적 검사, `WikiEditor.htmlEmbed.test.tsx`, 왕복 테스트, `BlockResizeHandle.test.tsx`(↑↓·Shift·Home/End, 리뷰 m16).
- 스모크 8g(위조 403, off 404, 키 비었음 WARN).
- nginx 경유 실브라우저 탈출 스크립트 **§6 1~16(16은 S4) + I-a 항목 + m13 항목, static·scripts 두 모드**가 전부 막힌다(리뷰 M4). static 모드 스크립트 미실행(F2 AC 2)도 실브라우저로 본다.
- F5는 D19 결과로 다시 쓴다.

### S2 — 차트 (C1·C2), 프론트 단독, S1과 병렬 가능

| 리포 | 새 파일 | 수정 파일 |
|---|---|---|
| design-system | — | 토큰 `chart.categorical.1~8`(+필요 원시색) → `@chanho/tokens` 0.8.0 |
| wiki-front | `editor/extensions/chartBlock.ts`, `lib/chartData.ts`, `components/rich/{ChartBlock,ChartRenderer,ChartSettingsDialog}.tsx`, `editor/components/ChartBlockView.tsx`, `lib/useTokenColors.ts`(복제 시) | `containerMarker.ts`, `slashMenu.ts`, `remarkRichBlocks.ts`, `package.json`(+recharts, overrides 두 곳) |
| wiki-backend | — | `ExportDirectives`에 Word용 `:::chart` 마커 제거 |

**완료 기준.** `chartData.test.ts`, `App.w41-chart.test.tsx`(C1·C2 AC), 왕복 테스트(토글 안 마커 길이), 범주색 대비 3:1 라이트·다크 계산.

### S3 — 다이어그램 (D1·D2·D3), 백엔드 S3와 동시 배포, DS Modal 선행

| 리포 | 새 파일 | 수정 파일 |
|---|---|---|
| design-system | — | `Modal size="fullscreen"`·`hideHeader`·Esc 가로채기 → `@chanho/react` 0.18.0 |
| wiki-backend | `AttachmentRendition`(+리포지토리), `attachment/SvgSnapshotValidator`, `/renditions/*` 핸들러, 마이그레이션 V47 | `AttachmentController.upload`(`replace`·`expectedVersion`·파생물 파트), `AttachmentService`(파생물 저장·갈아끼우기·복원 복사·삭제 중복 제거), 내려받기 `X-Attachment-Version`, `ExportDocuments.image` |
| wiki-front | `store/model/diagram.ts`, `editor/extensions/diagramBlock.ts`, `components/rich/{DiagramSnapshotCard,DiagramZoomDialog}.tsx`, `components/rich/diagram/{DiagramEditorModal,DiagramToolbar,ShapePalette,DiagramCanvas,DiagramPropertiesPanel}.tsx`, `diagram/shapes/*Node.tsx`, `diagram/{diagramReducer,flowAdapter,layout,renderSvg,renderPng,altText}.ts`, `lib/diagramDrafts.ts`, `editor/components/DiagramNodeView.tsx` | `store/api·mock/attachments.ts`, `PageEditPage.tsx`(`?diagram=`), `lib/exportContent.tsx`, `package.json`(+@xyflow/react, +@dagrejs/dagre) |

게이트웨이·infra 변경은 없다. 교차 오리진 개발 구성을 쓰면 게이트웨이 CORS `exposedHeaders`에 `X-Attachment-Version`을 더한다.

**완료 기준.** 백엔드 `AttachmentReplaceTest`(`restoreCopiesRenditions` 포함), `DiagramUploadTest`, `PdfExportServiceTest.diagramPngEmbedded`. 프론트 `App.w41-diagram.test.tsx`(키보드만으로 그려 저장, 409 선택지 셋, 스냅 그리드 단언 — 리뷰 m16), `diagramReducer.test.ts`, 스키마 왕복, `renderSvg`에 foreignObject 없음. `dist-docs`에 `react-flow__`·`dagre` 문자열이 없다. 실스택에서 다크 전환 시 스냅샷 교체를 본다.

### S4 — 번들·scripts 사용자 기능·색인·에이전트 (H2·F4·A1, scripts 높이 보고)

| 리포 | 새 파일 | 수정 파일 |
|---|---|---|
| platform-backend | — | common-proto `wiki.proto` `AttachmentMeta`에 `kind = 11`·`extracted_text = 12` → **0.18.0을 main에서 먼저 태그 발행**, wiki·alm·board·search가 같은 판으로 올림 |
| wiki-backend | `embed/{HtmlBundleValidator,HtmlBundleExtractor,HeightScriptInjector,HtmlTextExtractor,DiagramTextExtractor}`, 클래스패스 `embed-height.js`, `AttachmentBundleEntry`·`AttachmentText`(+리포지토리), 마이그레이션 V48 | `WikiContentGrpcService.toProto`, `AttachmentRepository`, `PageSearchRepository.LITE_ATTACHMENT_WHERE`, HTML 갈아끼우기 때 번들 항목·텍스트 재계산(리뷰 M8) |
| search-service | 매핑 `wiki-attachment-v2` | `AttachmentDoc`·`WikiDocuments`·검색 질의·하이라이트, 재색인 후 별칭 전환 |
| agent-service | — | `WikiTools`(`attach_html_report`), `WikiClient`(upload·confirm·delete) |
| wiki-front | — | 높이 보고 수신(source·origin `"null"`·type·정수 검사, 160~1600, 핸들 조작 뒤 무시), 번들 메타 표시, scripts Lozenge(D15), 첨부 패널 메타 훅 이전(리뷰 M10) |
| infra-settings | — | Grafana 임베드 패널 행 |

**완료 기준.** `HtmlBundleValidatorTest` 10건 + 중복·NFC·UTF-8 3건(리뷰 m9), 번들 서빙·높이 주입 테스트, `HtmlTextExtractorTest`, `LiteSearchServiceTest.excludesOthersDraftAttachment`, `AttachmentIndexingTest`, `WikiToolsTest` 3건 + 리비전 이력 단언(리뷰 m16), 탈출 점검표 16번. 스모크에 "파일 200개 번들 첫 로드에서 503 없음"(리뷰 M9). 실브라우저에서 높이 메시지와 번들 상대 경로 로드, 5분 뒤 늦은 에셋 로드(유예)를 확인한다.

### S5 이후
W10 붙여넣기 변환(계약 신규 필요, 리뷰 m15), D8이 승인되면 W8. W11-b·W11-c·W13은 별도 결정이다.

## 6. 보안 점검표 (32 §G)

검증은 nginx 경유 실스택(:80)에서 Playwright(Chromium·Firefox)로 한다. dev 프록시는 보안 검증 환경이 아니다. **E2E 범위는 아래 1~16 + 추가 2항, static·scripts 두 모드다**(리뷰 M4). 30 §H의 E2E 목록에 9·10·11·14·15와 추가 항목이 빠져 있던 것을 여기서 채운다.

| # | 시도 | 막는 것 | 검증 방법 | 슬라이스 |
|---|---|---|---|---|
| 1 | `document.cookie`·`localStorage` | sandbox 불투명 오리진 | 실브라우저 SecurityError, curl `Set-Cookie` 없음 | S1 |
| 2 | iframe 요청에 Lax 쿠키 실림 | nginx `Cookie ""` | 백엔드 디버그 로그 1회 + 스모크 정적 검사 | S1 |
| 3 | `fetch('/api/wiki/…')`·XHR·WebSocket·EventSource | `connect-src 'none'` + 불투명 오리진 | 콘솔 CSP 위반, 게이트웨이 요청 0건 | S1 |
| 4 | `parent.document`·`top.location` 읽기 | sandbox | SecurityError | S1 |
| 5 | 외부 img·script·CSS url·폰트 | `default-src 'none'` | 로컬 리스너 수신 0건 | S1 |
| 6 | 폼 제출 | `allow-forms` 없음 + `form-action 'none'` | 수신 0건 | S1 |
| 7 | `window.open`·`target=_blank` | `allow-popups` 없음 | 새 페이지 0 | S1 |
| 8 | `top.location = …` | `allow-top-navigation` 없음 | 부모 URL 불변 | S1 |
| 9 | 다운로드 | `allow-downloads` 없음 | E2E 다운로드 이벤트 0(리뷰 M4 추가) | S1 |
| 10 | `alert`·`confirm`·`print` | `allow-modals` 없음 | E2E 대화상자 0(리뷰 M4 추가) | S1 |
| 11 | meta CSP로 완화 | 교집합만 가능, meta sandbox 무시 | E2E에서 1~10을 meta 완화와 함께 반복(리뷰 M4 추가) | S1 |
| 12 | 부모가 srcdoc·blob으로 넣는 구현 | 서명 URL `src`만 | 소스 grep 정적 테스트 + 코드 리뷰 | S1 |
| 13 | iframe 자신을 피싱 페이지로 이동 | 잔여 위험 | `load` 2회째 안내 띠 단위 테스트, 업로드 거부 여부는 D14 | S1 |
| 14 | 임베드 URL·SVG를 새 탭 최상위로 열기 | 모든 응답의 CSP sandbox | E2E 최상위 `document.cookie` SecurityError(리뷰 M4 추가) | S1 |
| 15 | 다른 사이트가 임베드 URL을 프레임 | `frame-ancestors 'self'` + XFO `SAMEORIGIN` | E2E 다른 오리진 테스트 페이지에서 차단(리뷰 M4 추가) | S1 |
| 16 | postMessage 위조 | source·origin 확인 + 높이 클램프 | `HtmlEmbedFrame.test.tsx` | S4 |
| 17 | 가짜 로그인 폼 | 6번이 전송 차단 | 디자인 검토(격리 표시는 D15) | S1 |
| 18 | dns-prefetch·prefetch 누출 | 브라우저별 불완전(잔여) | 실측만 하고 기록 | S1 |
| 19 | 서명 변조·만료 재사용·id 바꾸기·**모드 승격·kid 변조·다른 인스턴스 토큰** | HMAC(aud·id·버전·만료·모드·kid) | 단위 `rejectsModeTampering`·`rejectsUnknownKid`·`rejectsOtherInstanceAudience`, curl 403·410, 메트릭 `bad_signature`·`expired`(리뷰 M3·M4) | S1 |
| 20 | 권한 회수 후 재사용 | 진입 문서 TTL 5분 상한 | 계약으로 문서화(회수 후 5분 허용, 열린 화면의 에셋은 유예까지) | S1 |
| 추가 I-a | 다른 오리진에서 만료 토큰으로 에셋 요청 | 서명 만료(유예 밖) | E2E 410(리뷰 M4 추가) | S1 |
| 추가 m13 | iframe 안 `<img src=/api/...>`로 위키 API GET | RT 쿠키 `SameSite=Lax` | E2E 요청에 쿠키 미도착(리뷰 m13) | S1 |

`scripts`를 켜는 설치는 1~16을 표준 브라우저로 한 번 돌린다. 의심 시 킬 스위치는 `WIKI_HTML_EMBED=off` 후 세 서비스 재생성이고 본문은 보존된다.

## 7. 열린 결정 — 사용자 질문지 (40 §6의 22건과 통합초판 23건을 합침)

| # | 질문 | 권장안 | 낸 문서 |
|---|---|---|---|
| D1 | `WIKI_HTML_EMBED` 기본값, scripts 허용 범위, 모르는 값 처리는? | 기본 static. scripts는 `allow-scripts`만. 모르는 값은 §3(d) 층별안 | 00, 10 ❓1·F2, 30 §D, 32 §I-c |
| D2 | 서명 키를 전용으로 둘지, 키가 비면 어떻게 할지? | 전용 키 + PREVIOUS. 비면 실효 off + ERROR, enforce 정책이면 기동 거부 | 00, 10 ❓2, 30 §C-3, 32 §I-d |
| D3 | 번들 zip 제한, 특히 풀린 합계 값은? | 루트 index.html(단일 최상위 폴더 허용), 20MB, 200개, 풀린 합계 **50MB 하나로 확정**(30은 100MB) | 00, 10 ❓3, 30 §B-3, 32 §C, 리뷰 m3 |
| D4 | 차트 데이터 소스는? | `:::chart` 컨테이너가 GFM 표를 감싼다. 브리프의 리프 꼴은 버린다 | 00, 10 ❓4 |
| D5 | 서명 URL 만료와 에셋 유예는? | 5분(상한 30분). 진입 문서만 엄격, 하위 에셋은 유예 30분 | 10 ❓2, 30 §C-3, 리뷰 M2 |
| D6 | 다이어그램 편집기 위치는? | wiki-front 내부 순수 props 컴포넌트, DS 이전은 수요가 생기면 | 00, 10 ❓5 |
| D7 | 다이어그램 저장 포맷은? | 중립 스키마 `DiagramDocV1`(31 §D-5) | 00, 10 ❓6 |
| D8 | W8 외부 URL 임베드를 도입하나? | 이번 묶음에서는 보류(폐쇄망) | 00, 10 ❓7 |
| D9 | off 상태 블록의 다운로드 버튼은? | 블록에서는 숨기고 첨부 패널 내려받기는 남긴다 | 20 A-3, 31 §I-15 |
| D10 | 다이어그램 다시 저장의 즉시 확정을 받아들이나? | 받아들이고 Toast로 알린다. 버전 이력으로 복원한다 | 31 §I-7, 10 D2 |
| D11 | docs 인스턴스에서 scripts를 허용하나? | 항상 static(프로필 상한) | 00, 10 ❓8 |
| D12 | 라이트 검색에 HTML 본문을 넣나? | 넣는다(DB가 작고 기본 설치가 lite). 기획은 "파일명만"을 권했다 | 10 ❓10, 30 §E |
| D13 | static 모드 높이는? | 지시자 `height` 기본 480 + 핸들 + 새 탭, 보기 조절은 세션 한정 | 10 ❓9 |
| D14 | `meta refresh` 든 HTML을 업로드 때 거부하나? | 거부하지 않고 안내 띠로 대응, 거부는 후속(리뷰 권장. 통합 초판은 거부를 권했다) | 32 §G-13, 31 §I-14 |
| D15 | 격리 표시는? | scripts 문서에만 Lozenge(S4). static 라벨은 넣지 않는다 | 20 B-5, 32 §G-17 |
| D16 | 별도 호스트 `WIKI_FILES_HOST`는? | Could로 두고 S1에 넣지 않는다 | 00, 30 §C-6, 32 §D |
| D17 | 첨부 패널 "본문에 넣기"는? | S1 밖. 넣는다면 보기 화면에서 `…/edit?insertAttachment=`로 이동 | 20 B-3, 31 §I-8 |
| D18 | 768px 미만 다이어그램 편집은? | 안내만 하고 편집은 막는다 | 20 D-1 |
| D19 | docs에 HTML·다이어그램 첨부를 어떻게 들여오나? F5를 S1 Must에 두나? | **① 권장:** S1의 F5를 "docs 빌드가 렌더할 수 있다(목업·프록시)"로 낮추고 임포터 첨부 지원은 후속. **②:** 임포터에 첨부 업로드(`kind`·렌디션) 계약을 30에 더하고 S0 선행 작업으로 넣어 F5를 S1 Must로 유지 | 리뷰 B2 |
| D20 | 공동 편집 세션의 첨부 확정 방식은? | B1 재현 뒤 `pending=false` 업로드 + 고유 파일명, `kind≠file` 같은 이름 갈아끼우기 끔 | 리뷰 B1·M8 |
| D21 | DS 확장을 승인하나? | 차트 토큰 8색(S2), Modal `size="fullscreen"`·`hideHeader`·Esc 제어(S3). `useTokenColors` 이전은 선택 | 20 §F-2, 31 §I-18 |
| D22 | 내보내기에서 HTML 임베드를 어떻게 표현하나? | 파일명과 원본 링크가 있는 자리 표시 문단, 다이어그램은 PNG | 10 ❓12, 30 §F-2 |

**최종 22건.** 통합 초판의 23건 중 19건은 위 항목에 합쳤다. "모르는 값"은 D1에, "키 비었을 때"는 D2에 들어갔다. "D2 AC 해석"은 즉시 확정 부분만 D10으로 남았다. 4건은 리뷰 판정으로 해소됐다. 높이 서버 주입, 구 프론트 폴백 S1 포함, 메모리 목업, 서명 키 백업이다. 새로 든 것은 D5·D19·D20이다. D22는 초판에서 해소로 분류했던 것을 리뷰 목록대로 질문으로 되돌렸다.

### 해소된 것

- **다이어그램 재저장 경로:** 기존 업로드 경로 `?replace=&expectedVersion=`(30 갱신, 31 §I-1, 32 §I-g).
- **SVG 스냅샷 서빙(10 ❓11):** `/inline` 415 유지, 전용 `/renditions/*` + 업로드 시 정화하지 않고 거부, PNG 필수(30 §F-1).
- **다이어그램 첨부 구성:** 한 첨부 + 같은 버전의 파생물 세 장(30 §A-4).
- **발급 API:** GET, off는 200 `mode:"off"`(30 §C-2, 32 §I-b).
- **410 재발급:** 사전 판정 방식으로 대체, 늦은 에셋은 D5(31 §I-2, 리뷰 M2).
- **scripts 높이 보고:** 서버가 외부 파일을 주입(30 §C-7, 리뷰 2-1 #3).
- **XFO:** `SAMEORIGIN` 명시, 32 §I-a 폐기(리뷰 M1).
- **CORP:** 임베드 `cross-origin` + ACAO `*`, 렌디션 `same-origin`(리뷰 2-2).
- **게이트웨이 off 차단 라우트:** 철회, 집행은 백엔드만(32 §I-c).
- **키 회전 PREVIOUS:** S1 포함(32 §I-e).
- **서명 키 백업:** 필수 아님, note만, secret-guard에는 등록(리뷰 2-2).
- **구 프론트 원문 폴백:** S1 포함(리뷰 M6).
- **메모리 목업 첨부:** S1에 최소판(리뷰 2-1 #17).
- **D2 AC의 지시자 불변:** 첨부 id 불변, `title`·`alt` 갱신 허용(리뷰 2-1 #7).
- **zip 서빙 방식:** 확정 시 항목별 객체로 전개(30 §B-3).
- **블록 이동 단축키:** 편집기에 없음, 만들지 않음(31 §D-1).
- **lite 검색의 첨부 처리 여부:** `LITE_ATTACHMENT_WHERE`가 첨부를 다룬다(30 §E).

## 8. ⚠️ 확인필요 통합 목록

**실브라우저·실스택 E2E로 확정할 것**
1. **B1 재현:** 공동 편집 두 탭에서 이미지 드롭이 confirm 400으로 끝나는지(S1 0단계, 리뷰 B1).
2. 불투명 오리진에서 CSP `'self'` 해석. 안 되면 경로 한정 소스로 강화한다.
3. sandbox 문서에서 `frame-ancestors 'self'` 동작.
4. `Origin: null` 모듈 스크립트·폰트에 ACAO `*`가 한 번만 붙는지.
5. 게이트웨이 통과 뒤 최종 헤더(`curl -sI`, XFO는 `SAMEORIGIN` 하나).
6. nginx 쿠키·Authorization 제거의 실제 효과, iframe 안 `/api/**` 하위 요청의 쿠키 미도착(리뷰 m13).
7. docs 임베드 경로 실동작과 static 클램프(D19 ②일 때).
8. 다크 부모에서 iframe 불투명 캔버스.
9. iframe `credentialless` 효과(Chromium 전용).
10. dns-prefetch 누출(기록만).
11. data URI 이미지가 든 SVG의 캔버스 오염(PNG 생성).
12. `<img>` 안 SVG의 한글 폰트 폭.
13. 높이 메시지 수신, 짧은 TTL(`PT10S`) 410 경로, 유예 안 늦은 에셋 로드(리뷰 M2).
14. 파일 200개 번들 첫 로드에서 nginx 503 없음(리뷰 M9).
15. 공동 편집 두 탭에서 새 블록 전파.
16. Confluence·draw.io·Notion 화면 Chrome 대조(디자인은 공개 지식으로 구성).

**코드를 읽어 확정할 것**
1. 복원 뒤 같은 저장 키 이중 삭제가 무해한지(30 §A-3).
2. search-service의 v1 매핑 변경 처리(`IndexNames.ATTACHMENT_INDEX_V1`).
3. OpenSearch 첨부 결과의 초안 필터 적용.
4. Word 내보내기의 `:::chart` 마커 처리.
5. agent-service 도구별 PAT 스코프 위치.
6. 게이트웨이 전역 `CorsWebFilter` 존재 여부.
7. wiki-front CI의 wiki·docs 디스패치 여부.
8. common-starter 공용 비밀값 가드 여부.
9. `@atlaskit/tokens` 20.7.0 차트 팔레트 값(npm pack 정적 분석).
10. 착수 직전 마이그레이션 번호와 w41.
11. docs 임포터(`sync-docs.mjs`)와 docs 업로드 경로의 첨부 확장 비용(D19 판단 근거).

## 9. 실측으로 바뀐 전제와 기획 AC 수정

**실측으로 바뀐 전제**

| 전제(원래) | 실측 | 근거 |
|---|---|---|
| 공동 편집 플래그 꺼짐(00·10 §7·32 §F) | 팀 위키 빌드에서 켜짐. 배포 위험 높음 | 커밋 6ed1c15, 리뷰 M7 |
| 공동 편집 중 삽입 전 confirm(31 §D-3) | confirm은 저장된 본문을 본다. 공동 편집 중엔 거절될 가능성 | `AttachmentService.java:323-324`, 리뷰 B1 |
| docs에서 같은 블록을 본다(F5) | docs 임포터가 첨부를 다루지 않는다 | `sync-docs.mjs`, 리뷰 B2 |
| 모르는 렌더러에서 지시자가 한 줄 텍스트로 보인다 | 구 프론트는 리프 지시자를 안 보이게 그린다 | 31 R4 |
| 만료·403이면 프론트가 1회 재발급 | 부모는 iframe 응답 상태를 볼 수 없다 | 31 §I-2 |
| 목업에서 끝까지 동작 | 목업은 첨부를 지원하지 않는다 | 31 R2 |
| 기존 confirm 흐름으로 확정 | confirm·정리 스케줄러·프론트 판정이 `/inline` 문자열만 본다. 그대로면 24시간 뒤 첨부가 지워진다 | 30 K1, 31 R3 |
| 같은 이름 갈아끼우기는 언제나 돈다 | `pending=false`에서만 돌고 `kind`를 보지 않는다 | `AttachmentService.java:83`, 리뷰 M8 |
| 내보내기는 자리 표시 카드면 된다 | PDF는 지시자 줄을 지우고 Word는 원문을 찍는다 | 30 K8 |
| SVG 스냅샷으로 내보내기 | 내보내기는 png·jpeg·gif만 심는다 | 30 K9 |
| 새 엔진 의존성 없음 | wiki-front에는 세 라이브러리가 없다 | 31 R1 |
| 첨부 색인은 매핑만 바꾸면 된다 | 색인 문서는 gRPC `AttachmentMeta`로 채운다 | 30 K10 |
| docs도 features로 모드를 안다 | docs는 features를 못 읽는다 | 30 K4 |
| 첨부 패널에서 본문에 넣는다 | 첨부 패널은 보기 화면에만 있다 | 31 R6 |
| 거부 사유 필드 | 오류 계약은 `{"error": 메시지}`다 | 30 §B-3 |

**기획 AC 수정 목록(리뷰 M6, 40 §4-2 10건 + 통합 초판 제안)**
1. 성공지표 1: 목업은 흐름과 iframe 속성만 확인한다. HTML 내용은 실스택에서만 본다.
2. 성공지표 4: "첨부 서빙 경로"를 "임베드 서빙 경로"로 바꾼다. 내려받기는 남는다.
3. F1 AC 2: 구 wiki-front에서는 S1의 원문 폴백 배포 뒤에만 한 줄로 보인다. 내보내기 AC를 더한다("PDF·Word에서 HTML은 자리 표시 문단, 다이어그램은 PNG").
4. F2 AC 1: "기동 거부 또는 static"을 §3(d) 층별안으로, "화면이 features 값대로"를 "노출은 features, 렌더는 발급 `mode`"로 바꾼다(D1 결정 뒤).
5. 보안 AC S1: 슬라이스 S1에 scripts 서빙을 넣는다. scripts 사용자 기능은 S4다(리뷰 M5).
6. S2 AC: "이미 열린 iframe은 만료 뒤에도 유지되고 재마운트 때 새로 발급한다. 늦은 에셋은 유예 안에서 열린다"를 더한다(리뷰 M2, D5).
7. H1 AC 2: scripts 높이는 서버 주입 스크립트로 보고된다(S4). H1에 "지시자만 있는 첨부도 확정된다", "공동 편집 중 업로드도 확정된다(B1)"를 더한다.
8. D2 AC: "지시자의 첨부 id는 바뀌지 않는다"로 고치고 "다시 저장은 페이지 편집을 취소해도 남는다"를 더한다. D1 AC는 "라이트·다크 SVG + PNG 저장"으로 고친다.
9. §1 "새 의존성 없음"은 "ALM과 같은 버전으로 추가"로, §7·§10 "공동 편집 꺼짐"은 "켜짐, 동시 배포 필수"로 고친다. ❓11은 해소로, F4 선행에 proto 0.18.0 발행을 적는다. 크기는 S1 L·S2 M·S3 XL·S4 L로 고친다(리뷰 M10).
10. F5: D19 결과로 다시 쓴다. 기획 핸드오프의 "거부 사유 코드" 요청은 뺀다.

## 10. 핸드오프

**구현 세션이 읽을 순서.**
1. 이 문서 §7의 사용자 답, §5 S1 착수 조건, §11.
2. 30 §0·§B-4·§C·§D(이 문서 §3이 바꾼 값 우선), 32 §I(§I-a XFO 제외) 다음 §A·§C·§F·§G.
3. 31 §0·§A·§B·§C·§I(§D-3은 이 문서 §3(g)가 우선), 20 §A·§B(S1)·§C(S2)·§D(S3), 40 전체.
4. 각 리포 `CLAUDE.md`(wiki-front는 `editor/CLAUDE.md`까지).

**S1 첫 PR 범위(되돌리기 쉽고 단독으로 무해한 단위).**
- **0단계 — B1 재현:** 공동 편집 켠 실스택 두 탭에서 이미지 드롭이 confirm 400인지 확인하고 결과를 이 문서와 ALM 이슈에 남긴다. D19·D20 답과 함께 S1 착수 조건이다.
- **커밋 1 — wiki-backend:** V46 마이그레이션, `AttachmentKind`, `AttachmentReferences.isReferencedBy` + confirm·정리 스케줄러 적용, `kind=html` 업로드 판별(`AttachmentMediaTypes`)과 `hasScripts`, `AttachmentResponse` 새 필드, `kind≠file` 같은 이름 갈아끼우기 끔(리뷰 M8), B1 재현 시 `pending=false` 경로. 테스트는 K1 회귀 두 건, `collabUploadIsConfirmedWithoutSavedBody`, `sameNameDoesNotReplaceAcrossKinds`, `uploadHtmlKindReturnsHtmlMetadata`, MIME 스푸핑, `HtmlScriptDetectorTest`. 서빙 경로가 없어 프론트가 안 불러도 무영향이다.
- **커밋 2 — wiki-front:** 모르는 리프 지시자 원문 폴백(`remarkRichBlocks`의 폴백 부분)과 `isAttachmentReferenced` + 공용 픽스처. 이 묶음과 무관하게 먼저 나가도 안전한 보험이다.
- 그다음: wiki-backend 서명(aud·유예 포함)·서빙·보안 체인, gateway, infra-settings(겹침 해소 뒤), wiki-front 렌더·편집·목업. 배포는 32 §F 순서(wiki-backend → docs-backend → gateway → wiki·docs 프론트 같은 창)이고 겹치지 않는다.

**커밋 이슈 키.** 위키 쪽 커밋 제목 끝에 `[WIKI-n]`, 게이트웨이·infra·proto는 `[PLAT-n]`, DS는 `[DS-n]`, agent-service는 `[AGT-n]`을 단다. 이슈는 MCP 토큰 재발급 뒤 ALM에 만들고, 그 전 커밋에는 키를 붙이지 않는다. push 뒤 `scripts/sync-commits.ps1`이 개발 패널로 보낸다.

**규약 갱신.** D1이 확정되면 루트 `CLAUDE.md` 확정 결정 "설치 옵션은 모드 스위치 하나로" 줄에 `WIKI_HTML_EMBED`를 덧붙이고 `AGENTS.md`도 함께 고친다.

## 11. 리뷰 반영 현황

**blocker·major**

| # | 내용 | 처리 | 반영 위치 |
|---|---|---|---|
| B1 | 공동 편집 즉시 확정이 confirm에서 거절 | 반영(재현 선행, 설계 변경은 조건부) | §3(b)·(g), §5 S1 착수 조건, §7 D20, §10 0단계 |
| B2 | docs 첨부 유입 경로 없음, F5 불성립 | 반영(결정 질문) | §5 S1 착수 조건, §7 D19 |
| M1 | XFO 지시 정반대 | 반영(30 확정, 32 §I-a 폐기) | §0, §3(c)·(i) |
| M2 | 410 재발급 불가, 늦은 에셋 410 | 반영(사전 판정 통일 + 에셋 유예) | §3(e)·(i), §4, §7 D5 |
| M3 | 서명에 인스턴스 구분 없음 | 반영(aud) | §2, §3(e), §5 S1 테스트, §6 #19 |
| M4 | 모드·kid 변조 테스트와 E2E 누락 | 반영 | §5 S1 완료 기준, §6 |
| M5 | scripts 모드 AC가 S1과 S4에 엇갈림 | 반영 — scripts **서빙**은 S1, scripts **사용자 기능**(높이·Lozenge)은 S4 | §5 S1 범위, §9 AC 5 |
| M6 | 기획 전제 4건 오류 | 반영 | §1, §9 |
| M7 | 배포 위험 "낮음" 오판 | 반영(높음) | §5 공통 선행 |
| M8 | 같은 이름 갈아끼우기가 kind를 안 봄, 메타 재계산 없음 | 반영 | §3(b), §5 S1·S4 |
| M9 | nginx burst 100 < 번들 200 | 반영 | §3(f), §5 S4, §8 |
| M10 | 크기·DS 선후 불일치, S1 범위 크립 | 반영 | §3(h), §4, §5 |

**minor**

| # | 내용 | 처리 |
|---|---|---|
| m1 | 30 K5 "MCP 체인은 CORS 없음" 사실 오류 | 반영 — §3(i)에 근거 정정, 요구는 유지 |
| m2 | 높이 클램프 범위 불일치 | 반영 — 160~1600 |
| m3 | 번들 합계 100MB vs 50MB, env 이름 | 반영 — D3, env는 `WIKI_EMBED_ZIP_*` |
| m4 | 32 렌디션 경로 표기 | 반영 — 30 경로 |
| m5 | 32 본문 낡은 값 | 반영 — 통합본은 정본 값만 |
| m6 | static CSP 문자열 불일치 | 반영 — 30 문자열 |
| m7 | `?v=` 쿼리 미정의 | 반영 — 서버는 무시, 현재 버전 |
| m8 | refresh meta 처리 3자 불일치 | 반영 — D14 |
| m9 | zip 중복·NFC·UTF-8 검사, 저장 키 경로 | 반영 — §3(f), S4 테스트 |
| m10 | 격리 표시 디자인 vs 운영 | 반영 — D15 |
| m11 | 20 G-1 `w h` 잔존 | 반영 — §3(a)·(i) |
| m12 | 31 §C-2의 "32 §B-3" 잘못된 참조 | 해당 없음 — 원본 수정 금지, 통합본은 "§B 회전·§I-e"로만 참조 |
| m13 | `'self'`의 하위 요청 범위 | 반영 — §3(c), §6 추가 항목, §8 |
| m14 | 키 비었을 때 업로드 기준 | 반영 — 실효 모드 기준 |
| m15 | W10 계약 없음 | 반영 — S5로 미룸 |
| m16 | 핸들 키보드·A1 리비전·스냅 그리드 테스트 누락 | 반영 — S1·S3·S4 완료 기준 |
| m17 | 새 탭 `noopener`, SVG blob 새 탭 금지 | 반영 — §4 |
