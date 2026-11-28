# 백엔드 계약 — 위키 리치 콘텐츠 B 묶음 (W9 HTML 샌드박스 · W11 다이어그램 · W12 차트)

> 작성 2026-11-08, 백엔드(backend-rich-content). 입력: `00_brief.md`, `10_planner_spec.md`. **설계만** — 코드·마이그레이션·설정은 바꾸지 않았다.
> 표기: `결정 대기(권장: …)` = 사용자 결정, `⚠️ 확인필요` = 코드로 확인하지 못한 동작. 근거 줄 번호는 2026-11-08 main 기준.
> 착수 전: 각 리포 `git status -sb`·`git log` 확인(동시 세션이 `wiki-front/src/features/wiki/store/platformApi.ts`를 만지는 중).

## 0. 코드 실측에서 나온 제약 (기획 권장안을 바꾸는 사실)

| # | 사실 | 근거 | 계약에 미치는 영향 |
|---|---|---|---|
| K1 | 확정·정리 판정은 본문에 `/api/wiki/attachments/{id}/inline` **문자열이 있는지**만 본다 | `AttachmentService.confirm` 323행, `AttachmentReconciliationService` 40행 | `::html-embed{attachment=12}`만 쓰면 confirm이 400을 내고, 24시간 뒤 정리 스케줄러가 **첨부를 지운다**. 참조 판정을 일반화해야 한다(§B-4) |
| K2 | 같은 이름 CONFIRMED 첨부 재업로드는 그 행을 새 버전으로 갈아끼운다(W23) | `AttachmentService.upload` 83행 | 다이어그램 재저장을 파일명에 기대면 같은 페이지의 다이어그램 두 개가 서로 덮는다 → id로 갈아끼우는 전용 API 필요(§B-1) |
| K3 | docs 프로필은 `GET /api/wiki/**`만 익명 허용, 쓰기는 임포터만 | `DocsSecurityConfig` 108행 | 서명 URL 발급 API는 **GET**이어야 docs에서 별도 예외 없이 돈다 |
| K4 | docs 인스턴스는 게이트웨이를 거치지 않는다(nginx `/api/docs/` → `/api/wiki/` 직접) | `application-docs.yml` eureka 주석 | docs 프론트는 `/api/platform/features`를 못 읽는다 → 모드의 정본은 wiki-backend이고, 발급 응답에 `mode`를 싣는다(§D) |
| K5 | 게이트웨이 기본 체인은 `anyExchange().authenticated()` + 전역 CORS | 게이트웨이 `SecurityConfig` 104·113행 | iframe은 AT를 못 싣는다 → 서빙 경로 permitAll. opaque origin의 모듈 스크립트·폰트 요청은 `Origin: null`이라 CORS 처리기가 거부할 수 있다 → **MCP 체인처럼 CORS 없는 별도 체인**(§C-6) |
| K6 | 계정 상태 인터셉터가 `/api/wiki/**` 전체에 걸린다 | `WebMvcConfig` | 서빙 경로는 `excludePathPatterns`로 뺀다(주체가 없다) |
| K7 | jsoup 1.18.3·commons-compress 1.27.1이 **이미** 의존성에 있다 | `wiki-backend/build.gradle` 68·76행 | 텍스트 추출·SVG 검사·zip 해제에 새 의존성 없음 |
| K8 | PDF는 지시자 줄을 **통째로 지운다**. Word는 지시자 처리가 없다 | `MarkdownPdfRenderer` 35·142행, `MarkdownDocxRenderer` | 임베드·다이어그램이 PDF에서 조용히 사라지고 Word에 원문이 찍힌다 → 내보내기 전처리 필요(§F-2) |
| K9 | 내보내기는 png·jpeg·gif만 심는다. SVG·webp는 대체 텍스트 | `ExportDocuments.EMBEDDABLE` 49행 | 다이어그램은 **PNG 스냅샷이 필수**다(SVG만으로는 내보내기 불가) |
| K10 | 첨부 색인 문서는 gRPC `AttachmentMeta`로 채운다(파일명 메타뿐) | `wiki.proto` 65행, `AttachmentDoc`, `wiki-attachment.json`(`dynamic: strict`) | 추출 텍스트 색인은 **common-proto 변경 → 새 발행본(0.18.0)** + 매핑 변경. 확정 결정 "공유 아티팩트 버전은 하나"를 따른다 |
| K11 | agent-service는 게이트웨이를 거치지 않고 wiki-backend를 직접 부른다(페르소나 서비스 JWT) | `ClientsConfig` 51행, `WikiTools` | 게이트웨이 PAT 스코프 필터는 이 경로에 해당 없음. 스코프 판정은 agent-service 쪽 |

## A. 데이터 모델

### A-1. 첨부 종류
`attachment.kind` 열을 추가한다. 값은 `FILE`(기존 전부), `HTML`(단일 HTML), `HTML_BUNDLE`(zip 번들), `DIAGRAM`이다. **차트는 첨부가 아니다.** W12는 본문 GFM 표를 감싸는 컨테이너 지시자라 백엔드 변경이 없다(기획 ❓4 권장안 기준).

종류는 업로드 요청의 `kind` 파라미터로만 정한다. 확장자로 자동 승격하지 않는다. 기존 `.html`·`.zip` 첨부의 동작(내려받기 전용)을 바꾸지 않고, 종류 판정을 사용자의 명시 의도에 묶기 위해서다. 한 첨부의 종류는 버전이 바뀌어도 고정이다.

### A-2. 테이블 (마이그레이션 초안)
번호는 **착수 직전 `ls wiki-backend/src/main/resources/db/migration` 확인, V45 이후**. 슬라이스마다 하나씩 둔다.

```sql
-- V46(가칭) S1 — 첨부 종류와 진입 파일
ALTER TABLE attachment
    ADD COLUMN kind VARCHAR(16) NOT NULL DEFAULT 'FILE',
    ADD COLUMN entry_path VARCHAR(255),          -- HTML·HTML_BUNDLE: 'index.html'
    ADD COLUMN bundle_file_count INT,            -- HTML_BUNDLE만
    ADD COLUMN has_scripts BOOLEAN;              -- HTML 계열만: script 태그·on* 속성·javascript: URL 존재
ALTER TABLE attachment
    ADD CONSTRAINT chk_attachment_kind CHECK (kind IN ('FILE','HTML','HTML_BUNDLE','DIAGRAM')),
    ADD CONSTRAINT chk_attachment_entry CHECK (kind NOT IN ('HTML','HTML_BUNDLE') OR entry_path IS NOT NULL);
ALTER TABLE attachment_version
    ADD COLUMN entry_path VARCHAR(255),
    ADD COLUMN bundle_file_count INT,
    ADD COLUMN has_scripts BOOLEAN;

-- V47(가칭) S3 — 파생물(다이어그램 스냅샷). 버전별로 둔다.
CREATE TABLE attachment_rendition (
    id              BIGSERIAL PRIMARY KEY,
    attachment_id   BIGINT       NOT NULL REFERENCES attachment (id) ON DELETE CASCADE,
    version         INT          NOT NULL,
    role            VARCHAR(16)  NOT NULL,       -- 'SVG_LIGHT' | 'SVG_DARK' | 'PNG'
    content_type    VARCHAR(100) NOT NULL,
    size_bytes      BIGINT       NOT NULL,
    width           INT          NOT NULL,       -- 스냅샷 픽셀 크기(비율 예약용)
    height          INT          NOT NULL,
    storage_backend VARCHAR(16)  NOT NULL,
    storage_bucket  VARCHAR(255),
    storage_key     VARCHAR(64)  NOT NULL,
    storage_version VARCHAR(255),
    checksum_sha256 VARCHAR(64),
    CONSTRAINT uq_attachment_rendition UNIQUE (attachment_id, version, role),
    CONSTRAINT chk_attachment_rendition_role CHECK (role IN ('SVG_LIGHT','SVG_DARK','PNG'))
);

-- V48(가칭) S4 — 번들 항목과 추출 텍스트
CREATE TABLE attachment_bundle_entry (
    id              BIGSERIAL PRIMARY KEY,
    attachment_id   BIGINT       NOT NULL REFERENCES attachment (id) ON DELETE CASCADE,
    version         INT          NOT NULL,
    path            VARCHAR(255) NOT NULL,       -- 정규화된 상대 경로, 대소문자 구분
    content_type    VARCHAR(100) NOT NULL,       -- 확장자 표에서 정한 값(스니핑 안 함)
    size_bytes      BIGINT       NOT NULL,
    storage_backend VARCHAR(16)  NOT NULL,
    storage_bucket  VARCHAR(255),
    storage_key     VARCHAR(64)  NOT NULL,
    storage_version VARCHAR(255),
    CONSTRAINT uq_attachment_bundle_entry UNIQUE (attachment_id, version, path)
);
CREATE TABLE attachment_text (
    attachment_id BIGINT PRIMARY KEY REFERENCES attachment (id) ON DELETE CASCADE,
    version       INT         NOT NULL,          -- 현재 버전의 텍스트만 둔다
    body          TEXT        NOT NULL,
    truncated     BOOLEAN     NOT NULL DEFAULT FALSE,
    extracted_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

- 시드 데이터 없음. 기존 행은 `kind='FILE'` 기본값으로 채워진다. 전부 추가 변경이라 되돌리기 쉽다.
- `attachment_text`를 `attachment`에서 떼는 이유는 목록·색인 조회가 큰 TEXT를 끌고 다니지 않게 하기 위해서다.
- **거부 사유는 저장하지 않는다.** 거부된 업로드는 행을 만들지 않고 응답(`{"error"}`)으로만 알린다. 기획의 "거부 사유 필드" 요청과 다르다.
- 엔티티는 `Attachment`에 `kind`·`entryPath`·`bundleFileCount`를 더하고, 새 엔티티 `AttachmentRendition`·`AttachmentBundleEntry`·`AttachmentText`를 둔다. JPA 관계 없이 열만 든다(기존 `AttachmentVersion` 관례).

### A-3. 버전과의 관계
파생물·번들 항목은 `(attachment_id, version)`으로 묶는다. 현재 버전은 `attachment.version`이다.
- **갈아끼우기**: 지금 내용을 `attachment_version`으로 뜬 뒤 새 번호로 새 행들을 쓴다. 옛 번호의 파생물·항목은 남아서 지난 버전 내려받기와 버전 고정 서빙(§C-2)이 계속 된다.
- **복원**(`restoreVersion`): 대상 버전의 파생물·항목 행을 새 번호로 **복사**한다. 저장 객체는 복사하지 않는다(기존 복원 관례).
- **삭제**: 모든 버전의 저장 좌표를 모아 **중복을 제거한 뒤** 지운다. 복원 뒤에는 같은 키를 두 행이 가리킬 수 있다. ⚠️ 확인필요: 지금 `delete`가 복원 뒤 같은 키를 두 번 지울 때 저장소 어댑터가 무해한지.

### A-4. 다이어그램 JSON + 스냅샷 — 권장: 한 첨부, 버전 쌍
권장안은 **첨부 하나**(`kind=DIAGRAM`, 본 객체 = 중립 스키마 JSON)에 같은 버전 번호의 파생물 세 장을 붙이는 것이다. 디자인 요구(20 §D-8)에 따라 `SVG_LIGHT`·`SVG_DARK` 두 장이 필수이고, 내보내기용 `PNG`(라이트)도 필수다.

| 안 | 장점 | 단점 |
|---|---|---|
| **한 첨부 + 파생물(권장)** | JSON과 스냅샷이 한 버전에 원자적으로 묶인다. 본문 지시자는 id 하나. 첨부 목록에 한 줄로 보인다 | 파생물 테이블 하나 추가 |
| 두 첨부(json·svg) | 스키마 변경 없음 | 버전이 따로 놀아 어긋날 수 있다. 지시자에 id 두 개. 목록에 부산물이 보인다 |
| JSON 안에 SVG 문자열 | 스키마 변경 없음 | 내보내기·검색이 JSON을 파싱해야 하고, PNG가 없어 내보내기가 안 된다(K9) |

PNG를 필수로 두는 이유는 K9다. 프론트가 저장 시 라이트 SVG를 캔버스에 그려 PNG를 만든다. 보기 화면은 `data-theme`에 따라 라이트·다크 SVG를 고른다. docs와 내보내기는 라이트를 쓴다. `<img>` 안 SVG는 페이지 CSS 변수를 읽지 못하므로 두 장이 필요하다.

**이미지 노드의 data URI**: 허용한다. `<img>` 문맥의 SVG는 외부 자원을 불러오지 않기 때문에, 스냅샷 SVG 안의 이미지는 data URI여야 보인다. 상한은 아래와 같다.
- 형식은 `data:image/(png|jpeg|gif|webp);base64,`만 허용한다. `image/svg+xml` data URI는 거부한다(중첩 SVG 검사 회피 방지).
- 이미지 하나는 디코딩 후 1MB 이하, 다이어그램 JSON 전체는 5MB 이하, 스냅샷 SVG는 장당 5MB 이하다.
- 업로드 전체(JSON + 파생물 세 장)는 기존 `WIKI_MAX_ATTACHMENT_MB`(20) 안이어야 한다. 한 요청의 상한표는 아래와 같다.

| 파트 | 상한 | 검사 위치 |
|---|---|---|
| 다이어그램 JSON(`file`) | 5MB | 서비스 |
| `svgLight` | 5MB | 서비스 |
| `svgDark` | 5MB | 서비스 |
| `png` | 4MB | 서비스 |
| 파트 합계 최악값 | 19MB | — |
| multipart 요청 전체 | 20MB(`spring.servlet.multipart.max-request-size` = `WIKI_MAX_ATTACHMENT_MB`) | Spring, 넘으면 413 `{"error"}` |
| nginx `client_max_body_size` | 21m | nginx |

파트 상한 합계가 19MB라 경계(multipart 헤더) 여유를 두고 20MB 안에 든다. nginx 21m이 Spring 20MB보다 크므로 초과 요청은 Spring이 먼저 계약 형태(`{"error"}` 413)로 거부한다. 운영이 `WIKI_MAX_ATTACHMENT_MB`를 바꾸면 nginx 값도 "그 값 + 1m"으로 같이 바꿔야 한다. 파트 상한은 `WIKI_MAX_ATTACHMENT_MB`를 넘지 않게 기동 시 검사한다(넘으면 기동 거부). 같은 data URI 이미지가 JSON·SVG 두 장에 세 번 실리므로, 이미지가 많은 다이어그램은 파트 상한에 먼저 닿는다. 그때 문구는 "다이어그램이 너무 큽니다. 이미지 수나 크기를 줄여 주세요."(413)다.
- JSON 쪽 이미지 노드도 같은 data URI를 쓴다. 페이지 첨부 id 참조로 바꾸는 것은 후속이다(크기 절감용). 중립 스키마 v1의 정본은 프론트 계약(31)이다. 백엔드는 최상위 `version` 필드와 크기만 검사하고, 라벨 추출(§E)에 필요한 필드 경로에만 의존한다.

## B. 업로드·검증

### B-1. API
기존 엔드포인트를 확장한다. 게이트웨이 `wiki-long`(60초)에 이미 묶여 있다.

```
POST /api/wiki/pages/{pageId}/attachments?pending=true&kind=html|diagram   (기본 kind=file — 기존 동작)
  multipart: file (필수)
             svgLight, svgDark, png (kind=diagram일 때 셋 다 필수)
             파생물 크기는 파라미터 svgWidth, svgHeight (라이트·다크 같은 크기, PNG도 같은 비율)
→ 201 AttachmentResponse
```

id로 갈아끼우기(K2)도 **같은 경로**의 파라미터로 받는다. 운영 요구 3(nginx 본문 상한·`wiki-long` 라우트 무변경)을 지키기 위해서다.

```
POST /api/wiki/pages/{pageId}/attachments?replace={attachmentId}&expectedVersion=3     multipart는 위와 같다
→ 200 AttachmentResponse
→ 409 {"error":"다른 사용자가 먼저 저장했습니다. 새로 고친 뒤 다시 저장해 주세요."}
```
`replace`가 있으면 `pending`은 무시한다. 대상 첨부가 그 페이지 소속이어야 하고(아니면 400), EDIT 권한·`PageWriteGuard` 통과·종류 일치(다르면 400)를 요구한다. 낙관적 락은 wiki-backend 관례인 명시적 버전 비교다. 기획 D2의 "같은 첨부의 새 버전"을 W23 같은 이름 규칙 대신 이 방식으로 구현한다. 경로가 기존 `wiki-long` 술어에 그대로 맞으므로 게이트웨이 변경이 없다.

`AttachmentResponse` 필드 추가(프론트 `store/mapping.ts`·첨부 어댑터 동시 동기화 대상):

| 필드 | 타입 | 값 |
|---|---|---|
| `kind` | string | `file`·`html`·`html-bundle`·`diagram`(소문자, 기존 첨부는 `file`) |
| `entryPath` | string \| null | HTML 계열은 `index.html` |
| `fileCount` | number \| null | 번들 파일 수 |
| `hasText` | boolean | 추출 텍스트가 있으면 true |
| `hasScripts` | boolean \| null | HTML 계열만. `<script>`, `on*` 속성, `javascript:` URL 중 하나라도 있으면 true. 번들은 `.html` 항목 전부를 본다. static 모드의 "스크립트 차단" 안내 근거(디자인 20 상태 4) |
| `renditions` | object[] | 다이어그램만. `[{ "role": "svg-light" \| "svg-dark" \| "png", "url": "/api/wiki/attachments/12/renditions/svg-light", "width": 960, "height": 540 }]` |

`hasScripts`는 업로드 때 jsoup으로 한 번 계산해 `attachment.has_scripts`에 저장한다. 텍스트 추출(§E)과 같은 파싱을 공유한다. 표시용 힌트일 뿐 보안 판단에는 쓰지 않는다(차단은 CSP·sandbox가 한다). 렌디션 `url`은 인증 fetch → Blob으로 받는다. docs에서는 `resolveApiPath`로 접두를 바꾼다.

### B-2. 판별 규칙 (kind=html)
| 입력 | 판정 |
|---|---|
| 첫 바이트 `PK\x03\x04` + 확장자 `.zip` | `HTML_BUNDLE` |
| 확장자 `.html`/`.htm` + UTF-8 디코딩 성공 + BOM·공백 뒤 첫 비공백 문자가 `<` | `HTML`, content_type `text/html` |
| 확장자와 내용이 어긋남(예: `.html`인데 zip 바이트) | 400 |
| 그 밖 | 400 |

**현재 버전 노출(프론트 `loadDiagram`의 `expectedVersion`용)**: `AttachmentResponse.version`은 지금도 있다(목록·업로드 응답). 여기에 내려받기 `GET /api/wiki/attachments/{id}` 응답 헤더 `X-Attachment-Version: {현재 버전}`을 더한다. 본문과 버전을 **같은 응답**에서 읽게 해서, 메타를 따로 조회하는 사이에 다른 저장이 끼어드는 경쟁을 없앤다. 지난 버전 내려받기(`/versions/{n}`)에는 `X-Attachment-Version: {n}`을 준다. 파생물 응답(`/renditions/*`)에도 같은 헤더를 준다. 같은 오리진 프록시 경로에서는 그대로 읽힌다. 교차 오리진(`VITE_API_BASE`)을 쓰는 개발 구성이면 게이트웨이 CORS `exposedHeaders`에 이 헤더를 추가해야 한다(운영 동기화 항목). 테스트 `AttachmentControllerTest.downloadCarriesVersionHeader`.

HTML에는 매직 바이트가 없어서 "확장자 + 디코딩 + 첫 문자"로 판별한다. 저장 content_type은 `text/html`·`application/zip`이다. 내려받기 경로는 지금처럼 `attachment` 처분 + nosniff라 안전하다. `/inline`은 SAFE_INLINE에 없으므로 계속 415다.

kind=diagram이면 본 파일은 JSON(파싱 가능, 최상위 `version` 숫자, data URI 상한 §A-4)이어야 한다. png는 PNG 매직 바이트, svgLight·svgDark는 §F-1 검사를 통과해야 한다. 상한은 본 파일과 파생물 합계에 기존 `WIKI_MAX_ATTACHMENT_MB`를 쓴다.

### B-3. zip 번들 제한 — 결정 대기(권장: 아래)
기획 §8-3 권장안을 기본으로 하고, mdimport의 "선언값이 아니라 풀면서 센다" 방식을 재사용한다.

| 규칙 | 값 | 설정 키(가칭) |
|---|---|---|
| zip 파일 크기 | `WIKI_MAX_ATTACHMENT_MB`(20) | 기존 |
| 파일 수(디렉터리 제외) | 200 | `WIKI_EMBED_ZIP_MAX_ENTRIES` |
| 풀린 합계 | 100MB | `WIKI_EMBED_ZIP_MAX_TOTAL_SIZE` |
| 항목 하나 | 20MB, 실제 압축률 100:1 초과 거부 | `WIKI_EMBED_ZIP_MAX_ENTRY_SIZE` |
| 진입 파일 | 루트 `index.html`. **최상위 폴더가 하나뿐이고 그 안에 `index.html`이 있으면 접두를 벗긴다** | — |
| 확장자 | html·htm·css·js·mjs·json·png·jpg·jpeg·gif·webp·svg·ico·woff·woff2·ttf·csv·txt | — |
| 즉시 거부 | 중첩 압축(zip·tar·gz·7z·rar), 심볼릭 링크(유닉스 모드 비트), 절대 경로·드라이브 문자·역슬래시·`..`·NUL, 암호화 항목, 대소문자만 다른 중복 경로, 경로 255자 초과 | — |
| 조용히 건너뜀 | `__MACOSX/`, `.DS_Store`, `Thumbs.db` | — |
| 예약 접두 거부 | `__wiki/`(높이 보고 스크립트 자리, §C-7) | — |

"최상위 폴더 하나 허용"과 "macOS 부산물 건너뜀"은 기획에 없던 완화다. 압축 프로그램 대부분이 폴더째 묶기 때문이다.

해제는 **업로드 요청 안에서 동기로** 하되 메모리에 통째로 풀지 않는다. 업로드를 임시 파일로 받아 commons-compress `ZipFile`로 항목을 하나씩 스트림 전개한다(운영: wiki-backend 메모리 상한 768m). 상한이 작아(20MB·200개) 수 초 안에 끝나고, 거부 사유를 바로 돌려줄 수 있다. 비동기로 두면 "올렸는데 나중에 깨짐" 상태와 재시도 큐가 생긴다. 성능은 제약이 아니다(49 §1-2). 원본 zip은 본 객체로 보관하고(내려받기·복원용), 항목은 하나씩 저장소에 넣어 `attachment_bundle_entry`에 기록한다. DB가 롤백되면 기존 `deleteAfterRollback`으로 항목 객체도 지운다.

거부 문구(`{"error"}`, 400. 크기 초과는 413):
- "HTML 번들에 index.html이 없습니다. 압축 파일 맨 위에 index.html을 넣어 주세요."
- "HTML 번들의 파일이 너무 많습니다(최대 200개)."
- "압축을 푼 크기가 상한을 넘습니다."
- "허용하지 않는 파일 형식이 들어 있습니다: {경로}"
- "압축 파일 안에 다른 압축 파일을 넣을 수 없습니다."
- "허용하지 않는 경로가 들어 있습니다: {경로}"
- "확장자와 파일 내용이 맞지 않습니다."
- "HTML 파일을 읽을 수 없습니다. UTF-8로 저장했는지 확인해 주세요."

거부 사유 코드 필드는 두지 않는다. 플랫폼 오류 계약이 `{"error": 메시지}`이고(common-starter), 프론트는 문장을 그대로 보여 준다.

### B-4. confirm 흐름과의 결합 — 필수 수정
`AttachmentReferences`에 `isReferencedBy(String content, long id)`를 두고 confirm과 정리 스케줄러가 **둘 다** 이것을 쓴다.
- 참이 되는 경우는 둘이다. 기존 `inlineUrl(id)` 문자열이 있거나, 줄 단위 정규식 `^\s*::(html-embed|diagram)\{[^}\n]*\battachment="?(\d+)"?`의 id가 일치하는 경우다.
- 기존과 같은 느슨함(코드 블록 안 글자도 참조로 본다)을 유지한다. 엄격하게 바꾸면 확정이 누락되어 첨부가 지워진다.
- 이 수정 없이 S1을 내면 **24시간 뒤 HTML 첨부가 조용히 삭제된다**(K1). S1 테스트의 첫 항목이다.

## C. 샌드박스 서빙 경로

### C-1. 경로
```
GET /api/wiki/embed/{token}/{path...}      path를 생략하거나 '/'로 끝나면 entry_path
```
토큰을 경로 세그먼트에 넣어 번들 안 상대 경로(`./app.js`, `img/a.png`)가 같은 토큰 아래로 풀리게 한다. 경로는 퍼센트 디코딩을 한 번만 하고 정규화한다. `..`·역슬래시·NUL이 있으면 404를 낸다. 항목 테이블에서 대소문자를 구분해 정확히 일치하는 행을 찾는다. 단일 HTML은 `path == entry_path`일 때만 본 객체를 낸다.

### C-2. 서명 URL 발급 API
```
GET /api/wiki/attachments/{id}/embed
→ 200 {
  "mode": "off" | "static" | "scripts",                  // 이 인스턴스의 실효 값(정본)
  "url": "/api/wiki/embed/{token}/index.html" | null,     // mode=off면 null
  "expiresAt": "2026-11-08T03:05:00Z" | null,
  "version": 3,
  "kind": "html" | "html-bundle"
}
```
- 권한은 내려받기와 같다(스페이스 VIEW + `EffectivePermissionService.requireView`). 볼 수 없으면 403, 없으면 404, 종류가 HTML 계열이 아니면 400.
- **GET인 이유**: docs 프로필 정책에 맞는다(K3). 부수효과가 없는 서명 계산이기도 하다. 응답에 `Cache-Control: no-store`를 건다.
- **off일 때 200 + `mode:"off"`**: 권한 판정 뒤에 돌려주므로 정보가 새지 않는다. 오류 문자열로 off와 권한 거부를 가르는 깨지기 쉬운 계약을 피한다. 프론트는 이 값으로 안내 상자를 그린다.
- `url`은 `/api/wiki/` 기준 경로다. 프론트가 `resolveApiPath`로 docs 접두(`/api/docs`)를 붙인다(`store/api/attachments.ts` 79행 관례). `WIKI_FILES_HOST`가 있으면 절대 URL을 준다(§C-6).
- 버전 고정: 토큰에 발급 시점 버전을 묶는다. 서빙은 그 버전의 항목을 낸다. 지난 버전 항목도 남아 있으므로 한 화면 안에서 에셋이 섞이지 않는다.

### C-3. 서명
- 페이로드는 `v1.{attachmentId}.{version}.{expEpochSec}.{mode}.{kid}`다. 토큰은 `base64url(페이로드) + "." + base64url(HMAC-SHA256(키, 페이로드))`이고, 비교는 상수 시간으로 한다.
- 키는 전용 `WIKI_EMBED_SIGNING_KEY`(32바이트 이상)다. 회전용 `WIKI_EMBED_SIGNING_KEY_PREVIOUS`는 검증에만 쓴다. `kid`는 키 지문 앞 8자다. 내부 import 토큰·gRPC 토큰은 재사용하지 않는다. 유출 시 피해 범위를 나누기 위해서이며 기획 권장과 같다.
- **키가 비었을 때 — 결정 대기(권장: 실효 모드를 off로 낮추고 ERROR 로그)**. 기동 거부로 두면 기본값 static인 기존 설치가 업그레이드만으로 뜨지 않는다. 노드마다 임의 키를 만들면 lb 뒤 다중 노드에서 검증이 엇갈린다. docs 프로필은 단일 노드라 키가 비면 기동 시 임의 키를 허용한다.
- 만료 — 결정 대기(권장: 5분, `WIKI_EMBED_URL_TTL=PT5M`, PT30M 초과는 기동 거부). 만료 시각을 5분 경계로 올림하면 같은 창 안의 재발급이 같은 URL이 되어 브라우저 캐시가 먹는다(선택).
- 서빙 시 실효 모드는 min(토큰 모드, 현재 설정 모드)이다. 관리자가 scripts를 static으로 낮추면 이미 나간 토큰도 즉시 static으로 나간다.
- 권한 회수 지연은 TTL만큼이다. 토큰에 사용자가 없기 때문이다. 기존 권한 캐시(30초)와 같은 종류의 트레이드오프로 코드 주석에 남긴다.

### C-4. 실패 응답 (본문 `{"error"}`, 오류 응답에도 아래 CSP를 건다)
| 상황 | 코드 | 문구 |
|---|---|---|
| 형식 오류·서명 불일치·모르는 kid | 403 | "잘못된 임베드 주소입니다." |
| 서명은 맞고 만료 | 410 | "임베드 주소가 만료되었습니다. 페이지를 새로 고쳐 주세요." |
| 실효 모드 off | 404 | "관리자가 HTML 임베드를 껐습니다." |
| 첨부·버전·경로 없음 | 404 | "임베드 파일을 찾을 수 없습니다." |

403과 410을 나누는 이유가 있다. 410이면 프론트가 재발급한 뒤 iframe을 다시 그릴 수 있다. 위조는 재시도할 이유가 없다.

### C-5. 응답 헤더
**scripts 모드**
```
Content-Security-Policy: sandbox allow-scripts; default-src 'none'; script-src 'self' 'unsafe-inline';
  style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self' data:; media-src 'self' data: blob:;
  connect-src 'none'; form-action 'none'; frame-src 'none'; worker-src 'none'; base-uri 'none';
  frame-ancestors 'self'
```
**static 모드**
```
Content-Security-Policy: sandbox; default-src 'none'; style-src 'self' 'unsafe-inline'; img-src 'self' data:;
  font-src 'self' data:; form-action 'none'; base-uri 'none'; frame-ancestors 'self'
```
static은 script-src가 없고 sandbox에 allow-scripts도 없어 스크립트가 이중으로 막힌다. `allow-same-origin`·`allow-forms`·`allow-popups`·`allow-top-navigation`·`allow-modals`·`allow-downloads`는 어떤 모드에서도 주지 않는다(기획 ❓1 권장).

공통 헤더는 정상 응답과 오류 응답(403·404·410) **모두**에 붙인다. CSP·nosniff·CORP·XFO가 하나라도 빠진 응답이 없어야 한다(운영 요구 2).
| 헤더 | 값 | 이유 |
|---|---|---|
| `Content-Type` | 확장자 표 값(`text/html; charset=utf-8`, `text/javascript`, `text/css` …) | 스니핑하지 않는다 |
| `X-Content-Type-Options` | `nosniff` | |
| `Cross-Origin-Resource-Policy` | **`cross-origin`** | iframe 문서가 opaque origin이라 `same-origin`이면 자기 에셋이 막힌다. 기존 `/inline`의 same-origin과 다르다 |
| `Access-Control-Allow-Origin` | `*`(에셋만, credentials 없음) | opaque origin의 `type=module` 스크립트·폰트는 CORS 요청이다. ⚠️ 확인필요: 실브라우저 |
| `Referrer-Policy` | `no-referrer` | 토큰이 경로에 있다 |
| `Cache-Control` | `private, max-age={남은 TTL}` | URL이 버전·만료에 고정이라 내용이 바뀌지 않는다 |
| `Permissions-Policy` | `camera=(), microphone=(), geolocation=(), payment=(), usb=()` | 심층 방어 |
| `X-Frame-Options` | **`SAMEORIGIN` 명시** | 빠뜨리면 wiki-backend Spring Security 기본값 `DENY`가 붙거나, 게이트웨이 WebFlux 기본 writer가 `DENY`를 붙여 iframe이 빈 칸이 된다(운영 32 §C). `frame-ancestors`를 아는 브라우저는 그쪽을 따르고 XFO는 구형 대비다. `WIKI_FILES_HOST`를 쓰면 다른 오리진이라 XFO를 빼고 `frame-ancestors`만 둔다 |
| `Set-Cookie` | 없음 | 무상태 체인. nginx·게이트웨이도 붙이지 않는지 운영과 확인 |

⚠️ 확인필요(S1 실브라우저 탈출 테스트로 확정): opaque origin 문서에서 CSP `'self'`가 응답 URL의 오리진으로 해석되는지, `frame-ancestors 'self'`가 sandbox 문서에서 기대대로 도는지. 강화안은 `'self'` 대신 `https://{호스트}/api/wiki/embed/{token}/` 경로 소스를 쓰는 것이다. 그러면 다른 `/api/**` 경로로 가는 GET 하위 요청까지 막힌다. 전달 호스트 헤더를 믿어야 하는 문제가 있어 후속으로 둔다.

### C-6. 인증 예외와 라우트
- **wiki-backend**: `/api/wiki/embed/**` 전용 `SecurityFilterChain`을 기존 체인보다 앞(`@Order`, `securityMatcher`)에 둔다. GET만 permitAll, 나머지 denyAll, 리소스 서버 없음이다. 같은 체인에서 `headers(h -> h.frameOptions(sameOrigin).cacheControl(disable))`로 기본 헤더를 바꾼다. 기본값 `X-Frame-Options: DENY`·`Cache-Control: no-store`가 컨트롤러 값을 이기지 못하게 하기 위해서다. 컨트롤러는 `@AuthenticationPrincipal`을 받지 않는다. `WebMvcConfig`에서 `/api/wiki/embed/**`를 계정 상태 인터셉터 대상에서 뺀다. docs 프로필은 `DocsSecurityConfig`에 같은 헤더 설정을 가진 경로 규칙을 더한다(GET 허용은 이미 덮지만 기본 헤더는 그대로라서). 서명 발급 API(`/attachments/{id}/embed`)는 기존 체인에 남는다(JWT 필요).
- **gateway** `SecurityConfig`에 MCP 체인처럼 `@Order`가 앞서는 별도 체인 `embedSecurityWebFilterChain`을 둔다. 경로는 `/api/wiki/embed/**`, GET만 permitAll, 나머지 denyAll, **CORS 비활성**, 리소스 서버 없음이다. 헤더는 다운스트림 값을 그대로 통과시킨다. 운영 32 §C에 따르면 WebFlux 기본 writer는 다운스트림이 보낸 헤더를 덧쓰지 않으므로, wiki-backend가 XFO를 명시하면 충분하다. ⚠️ 확인필요: 실스택 `curl -sI`로 최종 헤더 실측. 라우트는 기존 `wiki` 포괄 라우트로 충분하다(10초, GET 재시도). ⚠️ 확인필요: 보안 체인 밖에 전역 `CorsWebFilter`가 따로 있는지.
- **nginx**: 임베드 경로에서 요청의 `Cookie`·`Authorization`을 지운다(운영 32 §C 전제). 백엔드는 이 경로에서 둘 다 읽지 않으므로 지워도 동작이 같다.
- **메트릭 카디널리티**: 서빙은 반드시 컨트롤러 매핑 `@GetMapping("/api/wiki/embed/{token}/**")`로 구현한다. 그래야 `http.server.requests`의 `uri` 태그가 템플릿 `/api/wiki/embed/{token}/**`로 잡힌다. 서블릿 필터나 `ResourceHttpRequestHandler`로 구현하지 않는다. 시큐리티 단계에서 거부된 요청은 매핑 전이라 `uri` 태그가 고정값(`UNKNOWN` 류)이 되어 폭발하지 않는다. 테스트 `HtmlEmbedMetricsTest.uriTagIsTemplated`로 고정한다. 하위 경로·토큰은 로그 필드로도 남기지 않는다(마스킹은 아래 줄).
- 게이트웨이 `RequestLoggingFilter`와 nginx 접근 로그가 토큰이 든 경로를 남긴다. 5분짜리 비밀이지만 마스킹(`/api/wiki/embed/***/…`)을 운영 계약(32)에 넘긴다.
- **별도 호스트 `WIKI_FILES_HOST`(Could)**: 설정하면 발급 API가 `https://{host}/api/wiki/embed/…` 절대 URL을 준다. 영향 범위는 넷이다. 운영은 nginx server 블록·인증서·DNS를 준비한다. 백엔드는 `frame-ancestors`에 위키 오리진을 명시한다(`WIKI_EMBED_FRAME_ANCESTORS`). 프론트는 절대 URL에 `resolveApiPath`를 적용하지 않는다. 진짜 오리진 격리라 CSP 해석에 대한 의존이 사라진다. S1에는 넣지 않는다.

### C-7. scripts 모드 높이 보고 — 서버 주입 (S4)
부모 화면은 opaque origin iframe의 DOM을 읽을 수 없다. srcdoc·blob도 금지다(운영 요구 6). 그래서 iframe 안에서 높이를 보내는 코드는 **서빙 응답에 wiki-backend가 넣는 것 외에는 방법이 없다**. 작성자에게 스크립트를 넣으라고 요구하는 안은 AI 산출물에서 지켜지지 않아 기각한다.

- **주입 대상**: 실효 모드가 `scripts`이고, 요청 경로가 `entry_path`(진입 HTML)일 때만 넣는다. 번들 안 다른 `.html`과 static 모드(docs 포함)에는 넣지 않는다. static은 스크립트가 어차피 돌지 않으므로 높이는 지시자 `height`와 사용자 조절로 정한다(기획 ❓9).
- **주입 방식**: 외부 스크립트 한 줄 `<script src="__wiki/embed-height.js" defer></script>`를 넣는다. 위치는 마지막 `</body>` 바로 앞이고, 없으면 문서 끝이다. 상대 경로라 같은 토큰 아래로 풀리고, CSP `script-src 'self'`에 맞는다. 인라인 대신 외부 파일을 쓰는 이유는 둘이다. 나중에 `'unsafe-inline'`을 빼는 강화가 가능하고, 주입 바이트가 고정 길이 한 줄이라 검토가 쉽다.
- **예약 경로**: `__wiki/` 접두는 서버가 클래스패스의 고정 파일로 응답한다. 번들 업로드 때 이 접두의 항목은 400 "허용하지 않는 경로가 들어 있습니다: __wiki/…"로 거부한다(§B-3 즉시 거부 목록에 추가).
- **스크립트 동작**: `ResizeObserver`로 `document.documentElement.scrollHeight`를 관찰한다. 바뀔 때마다 requestAnimationFrame으로 묶어 보낸다.
  ```js
  parent.postMessage({ type: "wiki-embed:height", height: <정수 px> }, "*");
  ```
- **targetOrigin이 `*`인 이유**: sandbox 문서는 부모 오리진을 알 수 없다. 위키·docs·dev 오프셋마다 오리진이 달라 서버가 값을 박아 넣기도 어렵다. 실리는 값은 높이 숫자 하나라 새는 정보가 없다.
- **부모 쪽 검증(프론트 31 계약)**: `event.source === iframe.contentWindow`로 보낸 쪽을 확인한다. opaque origin이라 `event.origin`은 `"null"`이므로 오리진으로는 가를 수 없다. `type`이 일치하고 `height`가 유한한 정수일 때만 받는다. 높이는 120~10000px로 자르고 초당 10회 이하로 반영한다. 악성 문서가 가짜 높이를 보내도 자기 iframe 크기만 바뀐다.
- **작성자 CSP와의 관계**: 작성자 HTML에 `<meta http-equiv="Content-Security-Policy">`가 있으면 정책이 교집합으로 좁아져 주입 스크립트가 막힐 수 있다. 그때는 지시자 `height`로 물러난다. 오류로 보지 않는다.
- **응답 처리**: 주입하면 바이트가 바뀌므로 `Content-Length`를 다시 계산한다. 진입 HTML이 5MB를 넘으면 주입하지 않고 원본을 그대로 낸다(메모리 상한 보호). 캐시 키는 URL(토큰에 모드 포함)이라 static·scripts 응답이 섞이지 않는다.
- **테스트**: `HtmlEmbedServingTest.injectsHeightScriptOnlyInScriptsEntry`·`noInjectionInStatic`·`noInjectionForNonEntryHtml`·`reservedWikiPathServesFixedScript`, `HtmlBundleValidatorTest.rejectsReservedWikiPrefix`. 실브라우저 E2E에서 높이 메시지 수신을 확인한다.

## D. 스위치 `WIKI_HTML_EMBED`

- **정본은 wiki-backend** 설정 `platform.wiki.html-embed.mode`(env `WIKI_HTML_EMBED`)다. 값은 `off|static|scripts`이고 대소문자·공백은 무시한다. **모르는 값은 기동 거부**한다. 기획 F2의 두 선택지 중 이쪽을 권한다. 보안 스위치가 오타 하나로 조용히 다른 값이 되면 안 된다. 기본값은 결정 대기(권장: `static`).
- **게이트웨이 features는 노출만 한다.** `SEARCH_MODE` 선례처럼 compose가 같은 `.env` 키를 게이트웨이에도 넘기고, 게이트웨이가 응답에 `"wiki": {"htmlEmbed": "static"}`을 더한다. 집행 위치는 다르다. 검색은 게이트웨이가 라우팅으로 집행하지만, 임베드는 wiki-backend가 발급·서빙에서 집행한다. 두 값이 어긋나도 보안 구멍은 없다(백엔드가 이긴다). 프론트는 features로 슬래시 메뉴 노출만 정하고, 렌더는 발급 응답의 `mode`를 따른다. features에 `wiki` 키가 없으면 프론트는 `off`로 읽는다("모르면 끈다" 관례). `PlatformFeaturesController` 계약 확장이므로 wiki-front `platformApi.ts` 어댑터와 함께 나가야 한다(동시 세션 주의).
- **off일 때**: 업로드 `kind=html`은 400 "관리자가 HTML 임베드를 껐습니다."를 낸다(새로 넣지 못하게). 발급은 200 `mode:"off"`, 서빙은 404다. 기존 HTML 첨부는 내려받기로 남는다.
- **docs 인스턴스는 static 상한**: `application-docs.yml`에 `platform.wiki.html-embed.max-mode: static`을 둔다. 실효 모드는 min(mode, max-mode)다. docs에 `off`를 주면 off다. 기획 ❓8 권장안을 프로필로 고정한다.
- 차트·다이어그램은 이 스위치와 무관하다.

## E. 텍스트 추출·색인

- **추출**은 업로드 요청 안에서 동기로 한다. jsoup으로 진입 HTML(번들은 `.html` 항목 전부, 합계 상한까지)을 파싱한다. `script`·`style`·`noscript`·`template`·`svg`를 지운 뒤 `body().text()`를 쓴다. 상한은 100,000자(`WIKI_EMBED_TEXT_MAX_CHARS`)이고, 넘으면 자르고 `truncated=true`로 둔다. 다이어그램은 서버가 JSON v1의 노드·간선 라벨 필드를 모은다. 클라이언트가 보낸 텍스트는 믿지 않는다.
- **OpenSearch**: `AttachmentMeta`에 `string kind = 11; string extracted_text = 12;`를 추가한다. 뒤 번호 추가라 하위 호환이다. **common-proto 0.18.0**을 main에서 먼저 발행하고 wiki·alm·board·search가 같은 판을 본다(확정 결정). search-service는 `AttachmentDoc`에 `kind`·`extractedText`를 더하고, 매핑에 `extractedText`(`wiki_korean`)·`kind`(keyword)를 추가하며, 검색 질의 필드와 하이라이트에 넣는다. `dynamic: strict`는 명시적 매핑 추가를 허용하지만 기존 문서는 백필해야 한다. 권장 절차는 `wiki-attachment-v2` 생성, 기존 관리자 재색인, 별칭 전환 순서다. ⚠️ 확인필요: search-service가 기동 시 v1 매핑 변경을 어떻게 다루는지(`IndexNames.ATTACHMENT_INDEX_V1`).
- **lite**: `LITE_ATTACHMENT_WHERE`에 `attachment_text` 왼쪽 조인과 `lower(t.body) like :q`를 더하는 것을 권한다. 기획 ❓10은 "lite는 파일명만"을 권했다. DB가 12MB 규모라 비용이 작고, 기본 설치가 lite라서 모드 간 기능 차이를 줄인다. 결정 대기(권장: lite도 본문 포함). 필요하면 pg_trgm GIN 인덱스(V18 선례)를 같은 마이그레이션에 둔다.
- **초안 제외**: lite 첨부 검색은 `hiddenPageIds`(남의 초안 포함)로 거른다. OpenSearch 쪽은 pageId 기준 `FilterVisiblePages`로 거르는 것으로 보인다. ⚠️ 확인필요: 첨부 결과가 초안 필터를 타는지 F4 AC 테스트로 고정한다.

## F. SVG 스냅샷·내보내기

### F-1. SVG
- `/inline`의 415 정책은 **그대로 둔다.** 파생물 전용 경로를 새로 연다.
  `GET /api/wiki/attachments/{id}/renditions/{svg-light|svg-dark|png}` — 권한은 내려받기와 같다. 현재 버전의 파생물을 낸다. 응답은 `Content-Disposition: inline`, `nosniff`, CORP `same-origin`, `Cache-Control: private, max-age=60`이다. SVG에는 `Content-Security-Policy: sandbox; default-src 'none'; style-src 'unsafe-inline'; img-src data:`를 더한다.
- 프론트는 인증 fetch → Blob → `<img>`로만 쓴다. 이미지 문맥은 스크립트를 실행하지 않는다. 주소를 직접 열어도 CSP sandbox가 막는다.
- 서버는 업로드 때 **정화하지 않고 거부**한다. jsoup XML 파서로 `script`·`foreignObject`·`on*` 속성·`javascript:`를 찾거나, `href`/`xlink:href`가 `data:image/(png|jpeg|gif|webp);base64,`(§A-4 상한 이내) 또는 문서 안 `#조각`이 아니면 400 "다이어그램 스냅샷에 허용하지 않는 요소가 있습니다."를 낸다. 스냅샷은 우리 프론트가 만든 것이라 위반은 변조 신호다.

### F-2. 내보내기 (K8·K9)
`export/`에 공용 전처리 `ExportDirectives.rewrite(markdown)`을 두고 PDF·Word 둘 다 먼저 태운다.
- `::html-embed{attachment=N …}`는 자리 표시 문단 "HTML 임베드: {파일명} — 원본은 위키 첨부에서 볼 수 있습니다"로 바꾼다. 내보내기 결과물에 iframe을 심지 않는다(기획 ❓12 권장안).
- `::diagram{attachment=N}`은 `![{title}](/api/wiki/attachments/N/renditions/png)`로 바꾼다(라이트 기준). `MarkdownDocxRenderer.WIKI_ATTACHMENT` 패턴과 `ExportDocuments.image`가 rendition PNG까지 받게 넓힌다. 권한 판정은 기존의 값 판정을 그대로 쓴다.
- `:::chart` 컨테이너는 PDF에서 마커만 지워져 표가 남는다(바람직한 열화). Word는 지시자 처리가 없어 마커가 글자로 찍힐 수 있다. ⚠️ 확인필요 — 같은 전처리에서 컨테이너 마커를 지운다.
- 이 전처리가 없으면 PDF에서 임베드가 **흔적 없이 사라진다.**

## G. agent-service 도구 계약 — `attach_html_report`(가칭)

입력:
| 파라미터 | 필수 | 설명 |
|---|---|---|
| `pageId` | 예 | 붙일 문서 |
| `html` | 예 | 단일 HTML 문자열. UTF-8 기준 5MB 이하(`ToolInputGuard`). 번들(zip)은 v1 범위 밖 |
| `filename` | 아니오 | 기본 `report-{yyyyMMdd-HHmmss}.html`. 같은 이름 확정 첨부와 겹치지 않게 시각 접미를 강제한다(K2) |
| `title`·`height` | 아니오 | 지시자 속성(`height` 기본 480) |
| `changeNote` | 아니오 | 리비전 메모 |

호출 순서. `WikiClient`에 `uploadAttachment`·`confirmAttachments`·`deleteAttachment`를 추가하고 전부 페르소나 서비스 토큰을 싣는다.
1. `GET /api/wiki/pages/{id}` — 볼 수 있는지와 현재 버전을 확인한다.
2. `POST /api/wiki/pages/{id}/attachments?kind=html&pending=true` — multipart로 올린다.
3. 본문 끝에 `::html-embed{attachment=<id> title="…" height=480}` 한 줄을 덧붙인다. 기존 `updateWithRetry`(409 시 재조회 1회)를 재사용한다.
4. `POST …/attachments/confirm` `[id]` — §B-4 덕분에 지시자만으로 통과한다.

실패 처리:
- 2단계 실패는 오류를 그대로 돌려준다. 400 문구를 전달하고, off면 "관리자가 HTML 임베드를 껐습니다"가 간다.
- 3단계 실패는 첨부를 최선으로 DELETE한다. 실패해도 PENDING이라 24시간 뒤 정리된다.
- 4단계 실패는 본문이 이미 참조하므로 정리 스케줄러가 확정한다. 도구는 성공을 돌려주고 경고를 덧붙인다.

출력: `{"attachmentId":…, "pageId":…, "pageVersion":…, "directive":"::html-embed{…}"}`.

권한: 페르소나가 그 문서에 EDIT 권한을 가져야 한다(wiki-backend가 판정). AI 직원 PAT 스코프는 `append_to_page`와 같은 위키 쓰기 스코프를 요구한다. ⚠️ 확인필요: agent-service가 도구별 스코프를 어디서 거는지. 감사는 `Audited.run("attach_html_report", "pageId=… bytes=…")`로 남기고 HTML 본문은 감사에 넣지 않는다. 리비전은 사람 편집과 같은 `PUT /pages/{id}` 경로로 남는다(A1 AC).

## H. 테스트 계획

| AC | 테스트(초안 이름) | 종류 |
|---|---|---|
| K1 회귀 | `AttachmentReferencesTest.directiveCountsAsReference`, `AttachmentReconciliationServiceTest.keepsPendingHtmlReferencedByDirective` | 단위 |
| H1 | `AttachmentControllerTest.uploadHtmlKindReturnsHtmlMetadata`, `…confirmWithHtmlEmbedDirective` | 슬라이스 |
| H1·MIME 스푸핑 | `AttachmentMediaTypesTest.htmlRequiresExtensionAndDecodableText`, `…rejectsZipBytesWithHtmlExtension` | 단위 |
| S2 | `HtmlEmbedControllerTest.issueRequiresPageView`, `…issueReturnsOffWithoutUrl`, `EmbedTokenSignerTest.rejectsTamperedPayload`·`rejectsOtherAttachmentId`·`rejectsOtherVersion`·`expiredReturns410`·`acceptsPreviousKey` | 슬라이스·단위 |
| S1 | `HtmlEmbedServingTest.scriptsModeHeaders`·`staticModeHasNoScriptSrc`·`noSetCookie`·`corpCrossOrigin`·`effectiveModeIsMinOfTokenAndConfig` | 슬라이스 |
| S1 | 실브라우저 `scripts/e2e/wiki-html-embed-escape.js` — 쿠키 읽기·`/api/wiki` fetch·`parent.document`·외부 요청·폼·팝업·top navigation이 전부 실패해야 한다. CSP `'self'`·`frame-ancestors`·모듈 스크립트의 ⚠️ 항목을 여기서 확정한다 | E2E |
| S3 | `HtmlEmbedServingTest.offModeReturns404`, `AttachmentControllerTest.uploadHtmlRejectedWhenOff` | 슬라이스 |
| F5 | `DocsHtmlEmbedTest.issueIsGetAndCappedToStatic`, `DocsSecurityConfigTest.embedPathPublic` | 슬라이스(docs 프로필) |
| F2 | `HtmlEmbedPropertiesTest.unknownValueFailsStartup`, 게이트웨이 `PlatformFeaturesControllerTest.exposesWikiHtmlEmbed`, `EmbedSecurityChainTest.permitsGetWithoutJwtAndNoCors` | 단위·슬라이스 |
| H2·경로 탈출·zip 폭탄 | `HtmlBundleValidatorTest` — `rejectsMissingIndex`·`stripsSingleTopFolder`·`rejectsTraversal`·`rejectsAbsoluteAndBackslash`·`rejectsSymlink`·`rejectsNestedZip`·`rejectsBombByActualBytes`·`rejectsTooManyEntries`·`rejectsCaseDuplicate`·`skipsMacosxArtifacts` | 단위 |
| H2 | `HtmlEmbedServingTest.servesBundleRelativeAsset`·`pathTraversalReturns404`·`pinnedVersionServedAfterReplace` | 슬라이스 |
| D2 | `AttachmentReplaceTest`(업로드 `?replace=&expectedVersion=`) — `replaceKeepsIdAndBumpsVersion`·`staleExpectedVersionReturns409`·`kindMismatchReturns400`·`replaceTargetOnOtherPageReturns400`·`restoreCopiesRenditions` | 슬라이스 |
| D2 | `AttachmentControllerTest.downloadCarriesVersionHeader`, `DiagramUploadTest.partOverLimitReturns413` | 슬라이스 |
| D1 | `DiagramUploadTest.requiresLightDarkSvgAndPng`·`rejectsSvgWithScript`·`rejectsForeignObject`·`rejectsSvgDataUri`·`rejectsOversizedImageDataUri`·`returnsRenditionSizes` | 슬라이스 |
| 디자인 상태 4 | `HtmlScriptDetectorTest.detectsScriptTagHandlerAndJavascriptUrl`·`plainHtmlIsFalse` | 단위 |
| 운영 헤더·메트릭 | `HtmlEmbedServingTest.errorResponsesCarryAllHeaders`·`xFrameOptionsSameOrigin`, `HtmlEmbedMetricsTest.uriTagIsTemplated` | 슬라이스 |
| F4 | `HtmlTextExtractorTest.stripsScriptAndStyle`·`truncatesAtLimit`, `LiteSearchServiceTest.findsAttachmentByExtractedText`·`excludesOthersDraftAttachment`, search-service `AttachmentIndexingTest.indexesExtractedText` | 단위·통합 |
| F1·내보내기 | `ExportDirectivesTest.htmlEmbedBecomesPlaceholder`·`diagramBecomesPngImage`, `PdfExportServiceTest.diagramPngEmbedded` | 단위 |
| A1 | agent-service `WikiToolsTest.attachHtmlReportUploadsAppendsConfirms`·`deletesAttachmentWhenAppendFails`·`succeedsWhenConfirmFails` | 단위(WikiClient 목) |

`@SpringBootTest`에 `@Transactional`을 붙이지 않는다. 기존 테스트 DB 경로로 V46~V48이 실제로 적용되는지도 확인한다.

## I. 구현 순서·파일

**S1 (보안 기반 — 되돌리기 어려운 계약을 먼저 고정)**
- 새 클래스: `attachment/AttachmentKind`, `embed/HtmlEmbedMode`, `embed/HtmlEmbedProperties`, `embed/EmbedTokenSigner`, `embed/HtmlEmbedService`, `embed/HtmlEmbedController`(발급·서빙), `embed/EmbedResponseHeaders`, `export/ExportDirectives`.
- 수정: `Attachment`·`AttachmentVersion`(열), `AttachmentService.upload`(kind 분기), `AttachmentMediaTypes`(HTML 판별), `AttachmentReferences`(isReferencedBy), `AttachmentReconciliationService`, `AttachmentResponse`, `SecurityConfig`·`WebMvcConfig`, `application.yml`·`application-docs.yml`, `MarkdownPdfRenderer`·`MarkdownDocxRenderer`. 게이트웨이는 `SecurityConfig`(새 체인)와 `PlatformFeaturesController`(+속성 클래스). 마이그레이션 V46.
- 리스크: CSP·CORP·CORS가 실브라우저에서 기대와 다를 수 있다. 그래서 E2E 탈출 스크립트를 S1 완료 조건으로 둔다. features 계약 확장은 프론트와 동시에 배포해야 한다.

**S2 (차트)**: 백엔드 변경 없음. Word 내보내기의 `:::chart` 마커 처리만 `ExportDirectives`에 더한다.

**S3 (다이어그램)**
- 새 클래스: `AttachmentRendition`(+리포지토리), `attachment/SvgSnapshotValidator`(data URI 상한 포함), `/renditions/*` 핸들러.
- 수정: `AttachmentController.upload`(`replace`·`expectedVersion`·파생물 파트), `AttachmentService`(파생물 저장·갈아끼우기·복원 복사·삭제 중복 제거), `ExportDocuments.image`. 게이트웨이 변경 없음. 마이그레이션 V47.
- 리스크: 복원·삭제가 파생물을 빠뜨리면 지난 버전이 반쪽이 된다. `restoreCopiesRenditions` 테스트로 막는다.

**S4 (번들·scripts·색인·에이전트)**
- 새 클래스: `embed/HtmlBundleValidator`, `embed/HtmlBundleExtractor`, `embed/HeightScriptInjector`(+클래스패스 `embed-height.js`, §C-7), `AttachmentBundleEntry`·`AttachmentText`(+리포지토리), `embed/HtmlTextExtractor`, `embed/DiagramTextExtractor`.
- 수정: `WikiContentGrpcService.toProto`, `AttachmentRepository`(색인 조회에 텍스트 조인), `PageSearchRepository.LITE_ATTACHMENT_WHERE`. common-proto `wiki.proto`(0.18.0 발행 선행), search-service `AttachmentDoc`·`WikiDocuments`·매핑 v2·검색 질의, agent-service `WikiTools`·`WikiClient`. 마이그레이션 V48.
- 리스크: proto 발행과 소비 서비스 버전 정렬(wiki·alm·board 동시), OpenSearch 별칭 전환 중 첨부 검색 공백, scripts 모드에서 모듈 스크립트·폰트의 CORS 동작.

## 프론트·운영에 넘기는 동기화 항목
- **프론트(31)**: `AttachmentResponse` 새 필드 6개(`kind`·`entryPath`·`fileCount`·`hasText`·`hasScripts`·`renditions`), 발급 응답 shape, 410 시 재발급, off 렌더, `resolveApiPath` 적용(절대 URL은 예외), 업로드 `kind`·multipart 파트(`svgLight`·`svgDark`·`png`·크기), `replace`+`expectedVersion` 409 문구, features `wiki.htmlEmbed`(없으면 off). iframe은 서명 URL `src`만 쓰고 srcdoc·blob은 금지한다(운영 요구 6).
- **운영(32)**: `WIKI_HTML_EMBED`를 wiki-backend·docs-backend·게이트웨이에 같은 `.env` 키로 넘긴다. `WIKI_EMBED_SIGNING_KEY`(+PREVIOUS)는 노드 간 동일해야 하지만 백업 필수 키는 아니다(운영 32 §B에 동의 — 잃으면 발급된 URL만 무효). nginx가 서빙 응답에 헤더를 덧붙이지 않는지 확인한다. 접근 로그의 토큰을 마스킹한다. `WIKI_FILES_HOST`를 고르면 server 블록을 준비한다. nginx `client_max_body_size`는 `WIKI_MAX_ATTACHMENT_MB` + 1m을 유지한다(§A-4 상한표). 교차 오리진 개발 구성이면 게이트웨이 CORS `exposedHeaders`에 `X-Attachment-Version`을 더한다.

## § 운영·디자인 요구 대조 (2026-11-08 팀 리드 전달 10건)

| # | 요구(출처) | 판정 | 반영 위치·내용 |
|---|---|---|---|
| 1 | 임베드 응답에 `X-Frame-Options: SAMEORIGIN` 명시(운영) | 반영 | §C-5 헤더 표, §C-6 wiki-backend 전용 체인의 `frameOptions(sameOrigin)`. 별도 호스트를 쓸 때만 XFO를 빼고 `frame-ancestors`로 대신한다 |
| 2 | 모든 임베드 응답에 CSP·nosniff·CORP·XFO, GET permitAll, nginx가 Cookie·Authorization 제거(운영) | 반영 | §C-5에서 오류 응답 포함 전부에 붙인다. §C-6에 permitAll 체인과 nginx 전제를 적었다. CORP 값은 아래 근거대로 `cross-origin`이다 |
| 3 | 업로드는 기존 첨부 POST 재사용, nginx 상한·`wiki-long` 무변경(운영) | 반영 | §B-1. 다이어그램 재저장도 같은 경로의 `?replace=&expectedVersion=`로 옮겨 게이트웨이 변경을 없앴다 |
| 4 | 서빙 매핑 템플릿화로 메트릭 `uri` 카디널리티 방지(운영) | 반영 | §C-6. 컨트롤러 `@GetMapping("/api/wiki/embed/{token}/**")`만 쓰고 필터·리소스 핸들러는 금지한다. `HtmlEmbedMetricsTest.uriTagIsTemplated`로 고정한다 |
| 5 | 발급 응답에 `mode` 포함(운영) | 반영 | §C-2. 처음 계약부터 있었다(off면 `url: null`) |
| 6 | 서명 키 노드 간 동일, 백업 필수 아님, srcdoc·blob 서빙 금지(운영) | 반영 | §C-3에서 노드 간 동일 키를 전제한다. 백업 인벤토리 등록 문구는 "필수 아님"으로 고쳤다. srcdoc·blob 금지는 프론트 동기화 항목에 넣었다. 백엔드는 HTML 본문을 JSON으로 내주는 API를 만들지 않는다 |
| 7 | 첨부 응답 `hasScripts`(디자인) | 반영 | §A-2 `has_scripts` 열, §B-1 응답 필드. 업로드 때 jsoup으로 script 태그·`on*` 속성·`javascript:` URL을 검사한다. 표시용 힌트이고 보안 판단에는 쓰지 않는다 |
| 8 | 다이어그램 스냅샷 라이트·다크 두 장(SVG, 크기) + JSON(디자인) | 반영 | §A-4. 한 첨부의 파생물로 `SVG_LIGHT`·`SVG_DARK`·`PNG`가 모두 필수다. PNG는 내보내기 때문에 추가로 필요하다(K9). 응답 `renditions[{role,url,width,height}]` |
| 9 | 이미지 노드 data URI 허용 여부·상한(디자인) | 반영 | §A-4·§F-1. png·jpeg·gif·webp data URI만 허용하고 svg data URI는 거부한다. 이미지 하나 1MB, JSON 5MB, 스냅샷 장당 5MB, 업로드 합계 20MB가 상한이다 |
| 10 | 차트는 백엔드 변경 없음 확인(디자인) | 반영 | §A-1·§I-S2. API·스키마 변경은 없다. 숫자 해석은 프론트 몫이다. Word 내보내기의 `:::chart` 마커 제거만 전처리에 들어간다 |

**CORP를 `same-origin`이 아니라 `cross-origin` + ACAO `*`로 둔 근거(운영 32 §C 표와 다른 점):**
- 응답 헤더 `sandbox`(allow-same-origin 없음) 때문에 iframe 문서의 오리진은 opaque(`null`)다. 그 문서가 같은 토큰 경로의 CSS·JS·이미지를 요청하면 요청자 오리진이 위키 오리진과 달라서, CORP `same-origin`이면 브라우저가 번들 에셋을 전부 막는다.
- `type=module` 스크립트와 웹폰트는 CORS 모드 요청(`Origin: null`)이라 `Access-Control-Allow-Origin: *`(credentials 없음)가 필요하다. 토큰이 이미 bearer 비밀이고 `connect-src 'none'`·쿠키 없음이라 새로 열리는 범위는 없다. 최종값은 S1 실브라우저 탈출 테스트(⚠️)로 확정한다. 다이어그램 파생물(`/renditions/*`)은 부모 화면이 인증 fetch로 받으므로 기존처럼 `same-origin`을 유지한다.
