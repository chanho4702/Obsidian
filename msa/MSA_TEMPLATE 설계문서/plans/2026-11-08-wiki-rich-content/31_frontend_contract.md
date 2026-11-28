# 프론트 계약 — 위키 리치 콘텐츠 B 묶음 (W9 HTML 임베드 · W12 차트 · W11 다이어그램)

> 작성 2026-11-08, 프론트엔드(frontend-rich-content). 입력: `00`·`10`·`20`·`30`(16:03판, 이후 "운영·디자인 요구 대조" 갱신분 반영)·`32`. **설계만** — 코드·테스트·설정은 바꾸지 않았다.
> 정본 규칙: API는 `30`, 화면은 `20`. 어긋난 곳은 §I. 표기 `⚠️ 확인필요`(실측·계약 필요), `❓`(기획 §8 번호).
> 실측 기준: wiki-front main `0e09f20`. 다른 세션의 미커밋 변경이 있다(`App.tsx`·`theme.ts`·`WikiTopBar.tsx`·`GeneralSettingsPage.tsx`). 착수 직전 `git status -sb`·`git log -5`를 다시 본다.

## 0. 실측에서 나온 제약

| # | 사실 | 근거 | 영향 |
|---|---|---|---|
| R1 | wiki-front에는 `recharts`·`@xyflow/react`·`@dagrejs/dagre`가 **없다** | `wiki-front/package.json` | 플랫폼에는 있지만 wiki-front에는 새 의존성이다(§H) |
| R2 | 목업 모드는 첨부를 전혀 지원하지 않는다(업로드가 throw, 목록은 빈 배열) | `store/mock/attachments.ts` | 목업 동등 구현은 새 작업이다(§B-4) |
| R3 | 편집기의 pending 확정은 `markdown.includes(inlineUrl)`로 판정한다 | `WikiEditor.tsx` `finalizePendingUploads` | 지시자 참조를 인식하는 판정 함수가 프론트에도 필요하다(§D-3) |
| R4 | 현재 보기 렌더는 모르는 **리프** 지시자를 빈 div로 그린다(내용이 안 보임). 컨테이너만 div로 통과시킨다 | `lib/remarkColumns.ts` | 구 프론트에서 `::html-embed`·`::diagram`은 보이지 않는다(§A-4, §I-11) |
| R5 | 팀 위키 빌드에서 공동 편집 플래그가 **켜졌다** | 커밋 `6ed1c15` | 브리프의 "꺼짐"과 다르다. 프론트 동시 배포가 필수다 |
| R6 | 첨부 패널은 보기 화면에만 있다 | `pages/PageViewPage.tsx` | 디자이너 B-3의 "본문에 넣기"를 그대로 둘 수 없다(§I-8) |
| R7 | DS 0.17.0 `Modal`은 `size` prop과 Esc 가로채기 prop이 없다. 토큰에 차트 팔레트가 없다. 다크 토큰은 `[data-theme="dark"]` 선택자다 | `@chanho/react` d.ts, `tokens.css` | DS 선행이 필요하다. 다크 값은 숨은 탐침 요소로 읽을 수 있다(§D-5) |
| R8 | 편집기 청크 제외는 빌드 상수 `EDITOR_BUNDLED`로 한다 | `App.tsx` 48행 | 새 편집기 청크도 같은 상수로 접는다(§E) |

## A. 지시자 문법 (마크다운 정본)

### A-1. 공통 규칙
- **한 줄 전체만 매칭한다**(`bookmarkCard.ts` 선례). 문단 중간의 같은 글자는 텍스트로 남는다.
- 속성 파서는 `name="값"`과 `name=값`을 모두 읽는다. 정규식은 `/([\w-]+)=(?:"([^"]*)"|([^\s"}]+))/g`이다.
- **모르는 속성은 보존한다.** 노드에 `extra`(원문 문자열) 속성을 두고 직렬화 때 아는 속성 뒤에 그대로 붙인다. remark-directive의 `#id`·`.class` 꼴도 원문 그대로 둔다.
- 직렬화 순서는 고정한다. 문자열 값에서는 `"`·`{`·`}`·개행을 지운다(`sanitizeBookmarkAttr` 재사용).
- 구 편집기가 텍스트 문단으로 저장해 이스케이프된 꼴(`\:\:html-embed{…}`)도 읽는다. 보기 경로와 편집 경로 둘 다다(`remarkContentMacros` 선례).
- `base.ts`에 노드 3개를 등록하고 `containerMarker.ts`의 `CONTAINER_NODE_NAMES`에 `chartBlock`을 더한다.

### A-2. HTML 임베드 (리프)
```
::html-embed{attachment=12 height=480 title="분기 리포트"}
```
| 속성 | 규칙 |
|---|---|
| `attachment` | 숫자 문자열. 따옴표 없이 쓴다. 백엔드 정규식 `attachment="?(\d+)"?`와 맞다 |
| `height` | 정수, 160~1600으로 자른다. 기본값 480이면 생략한다 |
| `title` | 비면 생략한다. 화면은 파일명으로 대체한다 |

TipTap 노드 `htmlEmbed`: `group: block`, `atom`, `draggable`. 속성은 `attachment`·`height`(null=기본)·`title`·`extra`다. `attachment`가 없거나 숫자가 아니어도 노드를 만들고 원문을 보존한다. NodeView는 "첨부가 지정되지 않았습니다"를 보인다.

### A-3. 차트 (컨테이너, ❓4 권장안)
```
:::chart{type=bar x="월" y="신규,완료" title="월별 처리" legend=bottom}
| 월 | 신규 | 완료 |
|---|---|---|
| 1월 | 1,200 | 980 |
:::
```
| 속성 | 값 | 기본 |
|---|---|---|
| `type` | `bar`·`line`·`pie` | `bar` |
| `x` | 범주 열 머리글 | 첫 열 |
| `y` | 값 열 머리글을 쉼표로 묶음. 원형은 하나 | 숫자 열 전부 |
| `title` | 문자열 | 없음 |
| `colors` | 팔레트 번호 목록(`1,3`) | 계열 순서대로 |
| `legend` | `bottom`·`right`·`none` | `bottom`(계열 1개면 `none`) |
| `xLabel`·`yLabel` | 문자열 | 없음 |
| `values` | `true` | 막대·선 없음, 원형 `true` |

- 머리글에 `,`·`"`가 있으면 이름 대신 1부터 센 열 번호 `@3`으로 쓴다.
- 이름이 가리키는 열이 사라지면 기본값으로 그린다. 편집 화면에만 "지정한 열 ‘신규’를 찾지 못했습니다"를 보인다.
- 노드 `chartBlock`: `content: "block+"`, `isolating`. **`content: "table"`로 좁히지 않는다.** 손으로 쓴 마크다운에 표가 아닌 블록이 섞이면 스키마가 내용을 버리기 때문이다. 차트는 안쪽 **첫 표**만 읽는다. 표가 없으면 "차트 안에 표가 없습니다"를 보인다.
- 마커 길이는 `containerMarker`를 따른다. 컬럼 안 차트, 토글 안 차트가 깨지지 않는다.

### A-4. 다이어그램 (리프)
```
::diagram{attachment=31 title="배포 흐름" alt="다이어그램: 배포 흐름. 도형 5개, 연결 4개. …"}
```
- `w`·`h`는 지시자에 **두지 않는다.** 크기는 첨부 응답의 `renditions[].width/height`에서 온다(§I-12). 그래야 다시 저장해 크기가 바뀌어도 본문이 바뀌지 않는다.
- `alt`는 편집기 저장 때 채운다. 사용자 대체 텍스트가 비어 있으면 디자이너 E절의 자동 문장을 만들어 300자에서 자른다. 보기 화면이 JSON을 받지 않고도 `<img alt>`를 채우기 위해서다.
- 노드 `diagramBlock`: 리프, `atom`, `draggable`. 속성은 `attachment`·`title`·`alt`·`extra`다.

### A-5. 구 프론트에서 열었을 때
| 블록 | 구 보기 | 구 편집기 |
|---|---|---|
| `::html-embed`·`::diagram` | **보이지 않음**(R4) | 텍스트 문단. 저장하면 이스케이프될 수 있다(A-1에서 흡수) |
| `:::chart` | 평범한 div로 표가 보인다 | 마커가 텍스트 문단, 표는 표로 남는다 |

권장: S1에 **모르는 리프 지시자를 흐린 원문 한 줄로 보이는 폴백**을 함께 낸다(`md-directive-unknown`, `text-subtlest`). 이번 묶음의 롤백 창과 앞으로 올 지시자 모두에 대한 보험이다.

## B. 스토어 계약 (wikiStore 파사드, 듀얼모드)

### B-1. 도메인 타입 (`model/attachments.ts` 확장, `model/diagram.ts` 신설)
```ts
export type AttachmentKind = "file" | "html" | "html-bundle" | "diagram";
export type RenditionRole = "svg-light" | "svg-dark" | "png";
export interface AttachmentRendition { role: RenditionRole; url: string; width: number; height: number }  // url은 30 응답 그대로(/api/wiki 기준)

export interface Attachment {            // 기존 필드 유지 + 추가(전부 선택 — 구버전 서버 호환)
  kind: AttachmentKind;                  // 매퍼가 없으면 "file"
  entryPath: string | null;
  fileCount: number | null;
  hasText: boolean;
  hasScripts: boolean | null;
  renditions: AttachmentRendition[];     // 다이어그램만, 나머지는 빈 배열
}

export type HtmlEmbedMode = "off" | "static" | "scripts";
export interface EmbedTicket {
  mode: HtmlEmbedMode;
  url: string | null;          // 이미 실행 가능한 주소(docs 접두·VITE_API_BASE 적용). 절대 URL은 그대로
  expiresAt: string | null;    // ISO
  version: number;
  kind: "html" | "html-bundle";
}

export class AttachmentAccessError extends Error {   // 403·404를 오류 상태와 가르기 위함
  constructor(message: string, readonly kind: "forbidden" | "not-found") { super(message); }
}
export class DiagramConflictError extends Error {     // 409. 화면이 §D-6 대화상자를 연다
  constructor(readonly latestVersion: number | null) {
    super("다른 사용자가 먼저 저장했습니다. 새로 고친 뒤 다시 저장해 주세요.");
  }
}
```
`AttachmentUploadOptions`에 `kind?: "file" | "html"`을 더한다. 다이어그램은 아래 전용 함수로만 올린다.

### B-2. 새 함수 (api·mock 양쪽, 배럴 `wikiApi`·`wikiMock`·`types` 한 줄, `wikiStore` 한 줄)
| 함수 | 백엔드 | 의미론 |
|---|---|---|
| `uploadAttachment(pageId, file, {kind:"html", pending, signal, onProgress})` | `POST …/attachments?pending=true&kind=html` | 기존 함수 확장. 400·413 문구를 그대로 던진다 |
| `issueEmbedUrl(attachmentId): Promise<EmbedTicket>` | `GET /api/wiki/attachments/{id}/embed` | 403→`AttachmentAccessError("forbidden")`, 404→`not-found`. `mode:"off"`면 `url:null`로 정상 반환. **캐시하지 않는다** |
| `saveDiagram(input): Promise<Attachment>` | 새로: `POST …/attachments?pending=true&kind=diagram`. 다시: `?replace={id}&expectedVersion={n}` | 409→`DiagramConflictError`. 아래 입력 참조 |
| `loadDiagram(attachmentId): Promise<{doc: DiagramDocV1; version: number}>` | `GET /api/wiki/attachments/{id}` | JSON 파싱, `version !== 1`이면 "이 다이어그램은 더 새 편집기로 저장되었습니다" |
| `fetchRendition(attachmentId, role, version): Promise<Blob>` | `GET /api/wiki/attachments/{id}/renditions/{svg-light\|svg-dark\|png}?v={version}` | 인증 fetch → Blob(30 §F-1, CORP same-origin). 경로는 응답 `renditions[].url`을 우선하고 `resolveApiPath`로 docs 접두를 붙인다. `?v=`는 private 60초 캐시가 옛 그림을 내지 않게 한다 ⚠️ 백엔드가 쿼리를 무시하는지 확인 |

```ts
interface SaveDiagramInput {
  pageId: string;
  attachmentId: string | null;     // null = 새 다이어그램
  expectedVersion: number | null;  // 다시 저장일 때 필수
  doc: DiagramDocV1;
  renditions: { svgLight: Blob; svgDark: Blob; png: Blob; width: number; height: number };
  pending: boolean;                // 공동 편집 세션이면 false
}
```
- multipart 파트 이름은 30 §B-1 그대로다. 본 파일 `file`(JSON), 파생물 `svgLight`·`svgDark`·`png`, 크기는 쿼리 `svgWidth`·`svgHeight`다. 다시 저장은 같은 경로에 `?replace={id}&expectedVersion={n}`이고 이때 `pending`은 보내지 않는다.
- 업로드 전에 30 §A-4 상한을 1차로 검사한다. 이미지 노드 하나 1MB(디코딩 후), JSON 5MB, 스냅샷 장당 5MB, 합계 `WIKI_MAX_ATTACHMENT_MB`(20)다. 넘으면 서버를 부르지 않고 같은 취지의 한국어 문구를 보인다. 최종 판정은 서버다.
- 새 다이어그램 파일명은 `diagram-{yyyyMMdd-HHmmss}-{4자 난수}.json`이다. 같은 이름의 확정 첨부를 갈아끼우는 W23 규칙(K2)에 걸리지 않게 하기 위해서다.
- 첨부 목록은 기존 `listAttachments(pageId)`를 그대로 쓴다. 새 필드는 `mapping.ts`가 아니라 `api/attachments.ts`의 `mapAtt`에서 매핑한다(현행 위치). kind는 소문자 그대로 들고 다닌다.
- `issueEmbedUrl`의 `url` 처리는 어댑터가 끝낸다. `/api/wiki/`로 시작하면 `VITE_API_BASE + resolveApiPath(url)`, `http`로 시작하면 그대로다. 화면은 받은 값을 `src`에 넣기만 한다.

### B-3. 설치 옵션 (`platformApi.ts`)
- `PlatformFeatures.wiki: { htmlEmbed: HtmlEmbedMode }`를 더한다. `wiki`나 `htmlEmbed`가 없거나 모르는 값이면 `off`다(32 §A, "모르면 끈다").
- `LITE_FEATURES`는 `off`, 목업 기본값은 `static`이다. 테스트는 `testUtils`에 `seedHtmlEmbedMode(mode)`를 더해 features와 목업 발급을 함께 바꾼다.
- **features는 슬래시 메뉴 노출에만 쓴다.** 렌더는 언제나 발급 응답의 `mode`를 따른다. docs 빌드는 features를 못 읽기 때문이다(30 K4).
- 동시 세션이 `platformApi.ts`(`products`)를 만지는 중이다. 같은 파일이라 착수 전 병합 상태를 확인한다.

### B-4. 목업 구현 (`mock/attachments.ts` 재작성)
- 메모리 `Map`에 첨부를 둔다. 본체가 Blob이라 localStorage에 넣지 않는다. 새로고침하면 사라진다는 점을 파일 머리 주석에 적는다.
- `kind=html`은 확장자만 본다. `.zip`은 `html-bundle`·`fileCount: null`로 만든다. 번들 검증은 백엔드 몫이고 목업은 흉내 내지 않는다.
- `hasScripts`는 `/<script\b|\son\w+=|javascript:/i` 한 줄로 근사한다.
- `issueEmbedUrl`은 `{mode, url: \`${BASE_URL}mock-embed.html?attachment={id}&v={version}\`, expiresAt: 지금+5분}`을 준다. `mock-embed.html`은 `public/`의 고정 안내 문서("목업 임베드 — 내용은 백엔드 모드에서 보입니다")다. **사용자 HTML을 담지 않는다.** blob·srcdoc·data URL을 쓰지 않는 규칙(32 §G-12)은 목업에도 똑같이 적용한다.
- `saveDiagram`·`loadDiagram`·`fetchRendition`은 메모리에서 같은 의미론으로 동작한다. 버전 증가, `expectedVersion` 불일치 시 `DiagramConflictError`까지 같다.

## C. 렌더 계약 (MarkdownView)

### C-1. 공통 배선
- remark 플러그인 `lib/remarkRichBlocks.ts` 하나가 세 지시자를 자리표시 div로 바꾼다. `md-attach-block is-html|is-diagram|is-chart`에 `data-*` 속성을 단다. 반드시 `remarkColumns` **앞**에 둔다(모르는 컨테이너 폴백보다 먼저).
- 스토어 접근은 플러그인이 아니라 `MarkdownDiv` 분기의 컴포넌트가 한다(`remarkContentMacros` 선례).
- `MarkdownView`에 `pageId?: string` prop을 더한다. 없으면(발췌 포함 depth>0, 미리보기) 세 블록 모두 흐린 원문 한 줄로 그린다.
- **메타 조회는 페이지당 한 번이다.** 훅 `lib/usePageAttachmentMeta(pageId)`가 `listAttachments`를 한 번 부르고, 진행 중 요청을 합친다. HTML 헤더 메타(크기·`v{n}`·번들 파일 수·`hasScripts`)와 다이어그램 크기가 모두 여기서 온다. 첨부 패널(`PageAttachments`)도 같은 훅으로 옮겨 요청을 하나로 줄인다. 업로드·저장 뒤에는 `invalidatePageAttachmentMeta(pageId)`를 부른다.

### C-2. `::html-embed` 상태 흐름
```
meta 대기(Skeleton, 예약 높이 = height)
 → 블록이 뷰포트 600px 안에 들어오면 issueEmbedUrl  (IntersectionObserver)
     mode=off            → BlockStateNotice off (파일명만, 새 탭·다운로드 숨김 ❓ 기획 확인 중)
     forbidden           → 권한 없음(파일명·크기 숨김)
     not-found·기타 오류 → 오류 + "다시 시도"
     static|scripts      → HtmlEmbedFrame
```
**iframe 속성 (정확히 이 값, 테스트가 문자열로 고정)**
| 속성 | static | scripts |
|---|---|---|
| `src` | 발급 `url`만. `srcdoc`·`blob:`·`data:`는 금지 | 같음 |
| `sandbox` | `""`(빈 값 — 전부 제한) | `"allow-scripts"` |
| `referrerpolicy` | `no-referrer` | 같음 |
| `loading` | `lazy` | 같음 |
| `title` | `"{제목 또는 파일명} — 임베드된 HTML 문서"` | 같음 |
| `allow` | 넣지 않는다(불투명 오리진이라 권한 기능이 기본 차단) | 같음 |
| `credentialless` | Should. Chromium 전용이라 심층 방어로만 단다 ⚠️ 확인필요 | 같음 |

`allow-same-origin`·`allow-forms`·`allow-popups`·`allow-top-navigation`·`allow-modals`·`allow-downloads`는 어떤 경로에서도 문자열로 나타나지 않는다. 정적 검사로 고정한다(§G).

서빙 응답 헤더는 서버 몫이다(30 §C-5: CSP sandbox, `X-Frame-Options: SAMEORIGIN`, CORP `cross-origin`, 에셋 ACAO `*`, 쿠키 없음). 프론트는 이 헤더가 실리도록 **iframe `src`에 서명 URL만** 넣는다. HTML 본문을 fetch해 `srcdoc`·`blob:`·`data:`로 넣으면 서버 헤더를 받지 못하고 부모 오리진을 물려받는다(32 §G-12). 이미지용 "fetch → Blob" 패턴(`useResolvedWikiImage`)을 HTML에 재사용하지 않는다. 백엔드도 HTML 본문을 JSON으로 내주는 API를 만들지 않는다(30 대조 표 6).

- **스크립트 차단 안내**: `mode === "static" && meta.hasScripts === true`일 때만 보인다. 닫으면 `sessionStorage`에 첨부 id를 기억한다.
- **만료 처리**: 부모는 iframe 응답의 상태 코드를 볼 수 없다(§I-2). 그래서 사후 재시도가 아니라 **사전 판정**을 한다.
  1. `src`를 넣기 직전에 `expiresAt - now < 60초`이면 다시 발급한다.
  2. 다시 마운트될 때(뒤로 가기, 탭 전환 후 재렌더) 만료된 표는 버리고 새로 받는다.
  3. 이미 그려진 iframe은 만료돼도 다시 싣지 않는다. 사용자 상태를 잃기 때문이다.
  4. 헤더에 "다시 불러오기"(`RotateCw`)를 둔다. 발급과 `key` 교체로 다시 그린다. 403 키 회전(32 §B-3)도 이 경로로 회복된다.
- **이탈 감지(32 §G-13)**: 같은 `src`에서 `load`가 두 번째로 오면 iframe 위에 `md-alert-warning` "이 문서가 다른 페이지로 이동했습니다"와 "처음으로 되돌리기"를 띄운다. 운영 안의 "카드로 교체" 대신 안내 띠로 둔다. 여러 쪽짜리 번들의 정상 이동을 오탐하기 때문이다(§I-14).
- **높이**: 보기·docs에서 핸들로 바꾼 높이는 그 세션에만 쓴다. 편집 화면에서는 놓는 순간 `height` 속성을 갱신한다(❓9).
- **높이 보고(S4)**: `message` 이벤트는 `event.source === iframe.contentWindow`, `event.origin === "null"`, `data.type === "wiki-embed:height"`, 숫자 높이를 모두 만족할 때만 받는다. 160~1600으로 자르고 rAF로 묶는다. 사용자가 핸들을 만지면 그 뒤로는 무시한다. 보고를 누가 보내는지는 §I-3이다.
- 로딩 시간 초과는 15초다(디자이너 제안). `load`가 오지 않으면 오류 상태로 바꾼다.

### C-3. `:::chart`
- `remarkRichBlocks`가 첫 표의 셀 텍스트(인라인 서식 제거)를 `data-table` JSON으로 싣는다. 자식은 그대로 렌더해 "데이터 표 보기" 펼침 안에 둔다. 표 병합 마커 `<<`·`^^` 셀은 빈 칸으로 본다.
- 해석은 순수 함수 `lib/chartData.ts`의 `parseChartTable(headers, rows, config)`가 한다. 편집기 NodeView도 같은 함수를 쓴다.

**숫자 해석 규칙(디자이너 C-2 ⚠️ 확정 제안)**
| 입력 | 결과 |
|---|---|
| 앞뒤 공백 제거 뒤 빈 칸·`-`·`—` | 값 없음(빈틈). "숫자가 아닌 값"으로 세지 않는다 |
| `1200`, `-3.5`, `+7`, 유니코드 빼기 `−3` | 숫자 |
| `1,200`, `12,345.6` | 쉼표가 정확히 세 자리마다 있을 때만 숫자. `1,2`는 숫자 아님 |
| 끝의 `%` | 값은 그대로(35% → 35). 열 전체가 %면 축·툴팁에 % 표시 |
| 앞의 `₩ $ € ¥ £`, 끝의 `원` | 기호를 떼고 숫자. 열 단위로 툴팁에 붙인다 |
| `(1,200)`, `1.2만`, `1e3`, 전각 숫자 | 숫자 아님 |

- **숫자 열 판정**: 비지 않은 셀의 절반 이상이 숫자이면 숫자 열이다. 나머지 셀은 비우고 "숫자가 아닌 값 N개는 비워 두었습니다"를 보인다.
- **상한**: 행 500개(넘으면 앞 500개 + 안내), 계열 8개(팔레트 크기). 원형은 조각 8개까지다. 넘으면 **그리지 않고** "원형 차트는 조각 8개까지 그립니다. 막대 차트를 권합니다"를 보이고 표를 펼친다. 잘린 원형은 비율을 속이기 때문이다(디자이너 C-5 ⚠️ 확정 제안).
- 원형은 음수와 0을 뺀다. 음수만 안내한다.
- `ChartRenderer`는 `lazy(() => import("./rich/ChartRenderer"))`로 받는다. 대기 중에는 320px Skeleton이다. 색은 `useTokenColors`로 `chart-categorical-1~8`을 푼다. `isAnimationActive={false}`, SVG `aria-hidden`, 숨긴 요약 한 줄을 둔다(디자이너 C-1).
- 컨테이너는 `figure`이고 `aria-describedby`가 표를 가리킨다.

### C-4. `::diagram`
- 메타에서 렌디션 크기를 받아 `<img width height>`로 비율을 예약한다(CLS 없음). 메타가 없으면 4:3 Skeleton을 둔다.
- 테마는 `document.documentElement`의 `data-theme`를 `MutationObserver`로 본다. 다크면 `svg-dark`, 아니면 `svg-light`를 `fetchRendition`으로 받아 Blob URL로 쓴다. 언마운트·교체 때 revoke한다. docs와 인쇄는 라이트다.
- `<img alt={alt || "다이어그램: {title}"}>`. 클릭과 Enter는 확대 보기 `DiagramZoomDialog`다.
- 확대 보기의 "편집"은 편집 권한(`Page.canEdit !== false`)이 있고 읽기 전용이 아닐 때만 보인다. 누르면 편집 경로 `…/edit?diagram={id}`로 이동하고 편집기가 열린다(§I-13). 보기 청크가 편집기를 import하지 않게 하기 위해서다.
- 실패는 상태 2 "다이어그램 그림을 불러오지 못했습니다"와 다시 시도다.

## D. 편집기 계약

### D-1. NodeView
| 노드 | 구현 | 비고 |
|---|---|---|
| `htmlEmbed` | `ReactNodeViewRenderer(HtmlEmbedNodeView)` | 보기와 같은 `HtmlEmbedBlock`에 `readOnly=false`. iframe 위 투명 덮개와 "미리보기 조작"(디자이너 A-2). 덮개는 노드 선택이 풀리면 다시 덮인다 |
| `chartBlock` | `ReactNodeViewRenderer(ChartBlockView)` + `NodeViewContent` | 헤더·미리보기는 `contentEditable=false`, 안쪽 표는 편집 가능. 미리보기는 노드 내용 변경마다 `parseChartTable`로 다시 계산한다(rAF 디바운스) |
| `diagramBlock` | `ReactNodeViewRenderer(DiagramNodeView)` | 스냅샷 카드. 더블클릭·편집 버튼으로 편집기 모달 |

- 속성 팝오버는 DS `Popover`다. 제목, HTML 기본 높이, 삭제를 둔다. 삭제는 `deleteNode()`이고 첨부는 지우지 않는다. pending이면 저장 때 `finalizePendingUploads`가 정리한다.
- 드래그 핸들은 기존 `GlobalDragHandle`을 그대로 쓴다. 블록 이동 단축키는 `blockShortcuts.ts`에 없다. 디자이너 A-2 ⚠️은 "없음"으로 답하고 이번 범위에서 만들지 않는다.

### D-2. 슬래시 메뉴 (`slashMenu.ts`, "Mermaid 다이어그램" 바로 뒤)
| id | 라벨 | 아이콘 | 동작 |
|---|---|---|---|
| `htmlEmbed` | HTML 임베드 | `FileCode2` | `action: "uploadHtml"`, `requires: "htmlEmbed"` |
| `chart` | 차트 | `BarChart3` | `chartBlock` + 예시 표(`항목|값`/`1월|10`/`2월|20`/`3월|15`) 삽입 뒤 설정 대화상자 열기 |
| `diagram` | 다이어그램 | `Shapes` | `action: "openDiagram"` → 빈 편집기 |

`SlashItem.action`에 `"uploadHtml" | "openDiagram"`, `requires`에 `"htmlEmbed"`를 더한다. `isSlashItemAvailable`은 `peekPlatformFeatures()?.wiki.htmlEmbed`가 `static`·`scripts`일 때만 참이다. 모르면 숨긴다. `InsertMenu.tsx`의 select도 같은 action 분기를 받는다.

### D-3. 업로드 진입과 확정
| 진입 | 동작 |
|---|---|
| 슬래시 "HTML 임베드" | 숨은 파일 선택기 `accept=".html,.htm,.zip"` |
| 드롭·붙여넣기 | `.html`·`.htm`은 바로 임베드. `.zip`은 드롭 지점 `Popover`("HTML 번들로 넣기"/"첨부만 하기") |
| 첨부에서 고르기 | 첨부 패널이 보기 화면에만 있어서(R6) 대체안을 둔다. 보기 화면 패널의 "본문에 넣기"는 `…/edit?insertAttachment={id}`로 이동해 커서 없음 → 문서 끝에 넣는다 ⚠️ 디자이너·기획 확인 |

- 업로드 자리 표시는 기존 `UploadRail`·`ImageUploadTask` 흐름을 일반화한다(`kind` 필드 추가). 디자이너 G-2 상태 머신 그대로다.
- **참조 판정 일반화**: `lib/attachmentReferences.ts`에 `isAttachmentReferenced(markdown, id)`를 둔다. 기존 인라인 URL 포함 여부와 줄 정규식 `^\s*::(html-embed|diagram)\{[^}\n]*\battachment="?(\d+)"?`를 함께 본다. 백엔드 `isReferencedBy`(30 §B-4)와 **같은 정규식**이다. `finalizePendingUploads`의 `markdown.includes(url)`를 이 함수로 바꾼다. `attachment=12`가 `attachment=123`에 부분 일치하는 오판도 막는다. 두 구현은 공용 픽스처 표(같은 입력·같은 기대)로 고정한다.
- **공동 편집 세션**: 이미지와 같이 삽입 전에 `confirmAttachments`를 바로 부른다. 다른 사용자가 보고 있는 블록을 pending 정리가 지우는 경합을 막기 위해서다(현행 주석의 근거). `saveDiagram`에는 `pending:false`를 넘긴다.
- `kind=html` 업로드의 400 문구(30 §B-3)는 업로드 실패 자리에 그대로 보인다. 프론트는 확장자와 상한만 1차로 거른다(서버 문구와 같은 문장).

### D-4. 다이어그램 편집기 모달
- 위치: `components/rich/diagram/`. 진입점 `DiagramEditorModal`은 편집 청크 안에서 다시 `lazy`로 받는다. `@xyflow/react`·dagre·`@xyflow/react/dist/style.css`는 이 청크에만 들어간다.
- 모달은 DS `Modal size="fullscreen"`이 나오기 전까지 만들지 않는다. 임시 `className` 덮어쓰기는 쓰지 않는다(디자이너 F-2-2가 필수로 지정).
- **ALM 코드 재사용 범위 — 복제, 추출 안 함(❓5 권장안과 같음)**
  | 가져올 것 | 방식 |
  |---|---|
  | `ReactFlowProvider`·`Background`·`Controls`·`MarkerType.ArrowClosed` 구성, 핸들·간선 CSS 토큰 | 패턴만 따른다. `WorkflowCanvas`는 상태·전이 도메인에 묶여 있어 그대로 못 쓴다 |
  | `computeAutoLayout`의 dagre 호출 | `diagram/layout.ts`로 일반화한 사본(노드 크기 반영, 그룹 자식은 그룹 안에서만 배치). 출처 주석 |
  | `useTokenColors` | DS 이전(디자이너 F-2-3)이 없으면 `lib/useTokenColors.ts`로 복제하고 출처 주석 |
- **상태 모델**: 정본은 `DiagramDocV1`이다. React Flow는 매 렌더 `toFlow(doc)`로 만든 제어 컴포넌트다. 변경은 `diagramReducer`로 들어가고 실행 취소 스택(문서 스냅샷, 상한 100)에 쌓인다. 드래그는 놓을 때 한 단계, 자동 배치도 한 단계다.
- **키보드**: 디자이너 D-5 표를 그대로 구현한다. React Flow 기본 키보드 접근성(`nodesFocusable`, 화살표 이동)을 켜고, 이동량은 격자 16px로 덮어쓴다. "연결 추가"는 속성 패널의 대상 `Select` + "연결" 버튼이다(마우스 없는 경로).
- **단계별 Esc**(라벨 편집 해제 → 선택 해제 → 닫기 확인)는 DS `Modal`이 Esc를 먼저 받아 닫아 버리면 구현할 수 없다. `onEscapeKeyDown` 또는 `closeOnEscape={false}` prop을 DS 확장 목록에 더한다(§I-18).

### D-5. 중립 스키마 v1 (`model/diagram.ts`, 정본은 이 문서)
```ts
export interface DiagramDocV1 {
  version: 1;
  title: string;
  alt: string;                                   // 사용자 입력(비면 저장 때 자동 문장)
  grid: { size: 16; visible: boolean; snap: boolean };
  nodes: DiagramNode[];                          // 배열 순서 = 그리는 순서, 부모가 자식보다 앞
  edges: DiagramEdge[];
  extensions?: Record<string, unknown>;          // 모르는 상위 필드 보존(앞 버전 호환)
}
export interface DiagramNode {
  id: string;
  shape: "box" | "ellipse" | "diamond" | "text" | "image" | "group";
  x: number; y: number; w: number; h: number;    // parentId가 있으면 부모 기준 좌표(mxGraph·React Flow 공통)
  parentId?: string;
  label: string;
  style: {
    color: "default" | "blue" | "green" | "yellow" | "red" | "teal" | "gray";  // 디자이너 D-2 색 이름(토큰 아님)
    border: "solid" | "dashed";
    fontSize: "s" | "m" | "l";
  };
  image?: { src: string };                       // data:image/(png|jpeg|gif|webp);base64 만, 1MB 이하
  lane?: { orientation: "horizontal" | "vertical" };
}
export interface DiagramEdge {
  id: string; source: string; target: string;
  label: string;
  path: "straight" | "orthogonal" | "curved";
  startArrow: "none" | "open" | "filled";
  endArrow: "none" | "open" | "filled";
  line: "solid" | "dashed";
}
```
- 백엔드 라벨 추출(30 §E)은 `nodes[].label`·`edges[].label`만 쓴다. 이 두 경로를 바꾸면 v2다.
- 변환 함수: `toFlow(doc)`, `fromFlow(nodes, edges, meta)`. 둘 다 순수 함수이고 왕복 테스트로 고정한다.

### D-6. 렌디션 생성 · 저장 · 충돌
- **SVG는 스키마에서 직접 그린다**(`diagram/renderSvg.ts`). React Flow DOM을 캡처하지 않는다. React Flow 공식 예제의 `html-to-image`는 `foreignObject`로 SVG를 만들어 백엔드 검사(30 §F-1)가 400으로 거절한다. 그래서 **의존성을 추가하지 않는다**.
- 색은 탐침 요소 두 개(하나는 `data-theme="dark"`)에서 `getComputedStyle`로 라이트·다크 값을 풀어 SVG 속성에 hex로 넣는다. CSS 변수는 `<img>` 안에서 읽히지 않기 때문이다.
- 글자는 캔버스 `measureText`로 줄을 나눠 `<tspan>`으로 쓴다. 폰트는 토큰의 시스템 폰트 스택이다. `<img>` 안 SVG는 웹폰트를 못 받는다. ⚠️ 확인필요: 한글 폴백 폭 차이.
- PNG는 라이트 SVG를 `Image`로 불러 캔버스에 2배로 그린 뒤 `toBlob`한다. 긴 변은 4096px로 자른다. ⚠️ 확인필요: data URI 이미지 노드가 든 SVG를 캔버스에 그릴 때 브라우저별 오염(tainted) 여부. 오염되면 PNG에서 이미지 노드를 자리 표시로 바꾼다.
- 저장 버튼 → 렌디션 생성 → `saveDiagram` → 성공 시 지시자 삽입 또는 `title`·`alt` 갱신 → `invalidatePageAttachmentMeta`.
- **다시 저장은 즉시 확정이다.** `replace`는 pending을 무시하므로(30 §B-1) 페이지 편집을 취소해도 다이어그램 새 버전은 남는다. 첨부 버전 이력으로 되돌린다. 저장 직후 Toast "다이어그램을 저장했습니다. 페이지 편집을 취소해도 그림은 유지됩니다"로 알린다(§I-7).
- **409**: `DiagramConflictError`를 받으면 편집기를 닫지 않고 `ConfirmDialog`류 선택지 셋을 보인다. "최신본으로 다시 열기(내 변경 버림)", "내 그림으로 덮어쓰기(최신 버전 번호로 다시 저장)", "새 다이어그램으로 저장(새 첨부, 지시자 id 교체)"이다. 페이지 `EditConflictPanel`과 같은 원칙으로 내 편집은 잃지 않는다.
- **초안 보존**: `lib/diagramDrafts.ts`가 변경 2초 뒤 `localStorage`에 문서를 쓴다. 키는 `pageId:attachmentId|new`이다. 클라이언트 임시 상태라 `lib/*` 예외에 해당한다. 용량 초과는 이미지 노드를 빼고 다시 시도하고, 그래도 안 되면 조용히 건너뛴다. 저장에 성공하면 지운다. 다시 열 때 초안이 있으면 "저장하지 않은 그림이 있습니다 — 이어서 그리기 / 버리기"를 묻는다.
- `loadDiagram`이 돌려주는 `version`의 출처는 §I-5다.

## E. docs 인스턴스
- 편집 전용 모듈(`DiagramEditorModal`·`ChartSettingsDialog`·세 NodeView)은 `PageEditPage` 청크 안에서만 import한다. 보기 쪽은 `EDITOR_BUNDLED`를 `lib/readOnly.tsx`로 옮겨 export하고, 확대 보기의 "편집" 버튼도 이 상수로 접는다.
- 확인: `pnpm build --mode docs --outDir dist-docs` 뒤 산출물에 `react-flow__`와 `dagre` 문자열이 없어야 한다. 스크립트로 만들어 PR 확인 목록에 넣는다.
- 발급 경로는 `resolveApiPath`로 `/api/docs/attachments/{id}/embed`가 된다. 반환 `url`도 `/api/docs/embed/…`로 바뀐다. 30 K3(GET 허용)와 32 §A(nginx rewrite)에 기대며 ⚠️ 실스택에서 확인한다.
- docs의 모드 상한은 서버 클램프다. 프론트는 `mode`를 그대로 따르고 docs라고 따로 분기하지 않는다. 확인 지점은 발급 응답이 `static`인지다.
- 렌디션(`/api/docs/attachments/{id}/renditions/…`)과 `listAttachments`도 GET이라 docs에서 돈다. 차트는 서버 의존이 없다.

## F. 성능·번들
- 지연 청크 셋: `ChartRenderer`(recharts, 보기에서 차트가 있을 때만), `DiagramEditorModal`(xyflow+dagre, 편집기를 열 때만), 편집 화면의 기존 청크. 보기 화면의 첫 로드에는 아무것도 더하지 않는다.
- 요청 폭포 없애기(`react-performance`): 메타는 페이지당 `listAttachments` 한 번이다. 발급은 HTML 블록마다 뷰포트 접근 시 한 번이다. 묶음 발급 API는 HTML 블록이 페이지당 한두 개라 지금은 만들지 않는다.
- `iframe loading="lazy"`에 더해 발급 자체를 지연한다. 5분 표를 화면 밖에서 낭비하지 않기 위해서다.
- 차트 미리보기는 편집 중 rAF로 묶어 다시 계산한다. `useMemo`는 프로파일링 뒤에만 더한다.
- 예약 높이로 CLS를 막는다. HTML은 `height`, 차트는 320, 다이어그램은 렌디션 비율이다.

## G. 테스트 계획
통합 테스트 번호는 최신 `w40` 다음인 **w41**이다. 동시 세션이 41을 먼저 쓰면 다음 번호로 옮긴다. 파일 셋이다: `App.w41-html-embed.test.tsx`, `App.w41-chart.test.tsx`, `App.w41-diagram.test.tsx`.

| AC | 테스트 이름(초안) | 종류 |
|---|---|---|
| F1 | `슬래시 HTML 임베드·차트·다이어그램이 삽입되고 저장 후 같은 자리에 보인다` | w41 목업 |
| F1 열화 | `remarkRichBlocks — 모르는 리프 지시자는 원문 한 줄로 보인다` | 유닛 |
| F2 | `features htmlEmbed가 off면 슬래시 HTML 임베드가 없다`, `wiki 키 없는 응답은 off로 읽는다` | w41·`platformApi.test.ts` |
| S1 | `static iframe의 sandbox는 빈 문자열이다`, `scripts iframe의 sandbox는 정확히 allow-scripts다`, `어떤 모드에도 allow-same-origin이 없다`, `iframe에 srcdoc 속성이 없고 src가 발급 url과 같다`, `referrerpolicy=no-referrer·loading=lazy·title 형식` | w41 |
| S1 정적 | `src 아래에 srcdoc·allow-same-origin·createObjectURL(+html) 조합이 없다`(소스 grep 테스트) | 유닛 |
| S1 높이 | `다른 source·origin의 postMessage는 무시한다`, `높이는 160~1600으로 자른다`, `핸들 조작 뒤 보고를 무시한다` | `HtmlEmbedFrame.test.tsx` |
| S2 | `발급 403이면 권한 없음 상자에 파일명이 없다`, `만료 60초 전 표는 다시 발급한다`, `다시 불러오기는 새로 발급하고 다시 그린다` | w41·유닛 |
| S2 어댑터 | `issueEmbedUrl은 docs 접두를 붙이고 절대 URL은 그대로 둔다`, `403·404를 AttachmentAccessError로 가른다` | `wikiApi.attachments.test.ts`(fetch 스텁) |
| S3 | `발급 mode=off면 안내 상자와 파일명만 보이고 iframe이 없다` | w41 |
| H1 | `.html 드롭이 kind=html pending 업로드 후 지시자를 넣는다`, `저장 시 지시자만 있는 첨부도 확정한다`(R3 회귀) | `WikiEditor.htmlEmbed.test.tsx` |
| H1 참조 | `isAttachmentReferenced — 공용 픽스처 표`(백엔드와 같은 입력·기대, `attachment=12` vs `123` 포함) | 유닛 |
| H2 | `번들 메타가 헤더에 파일 수로 보인다`, `서버 400 문구를 업로드 실패 자리에 그대로 보인다` | w41 |
| C1 | `parseChartTable — 쉼표·%·통화·빈 칸·숫자 아닌 값·숫자 열 판정·상한` | `chartData.test.ts` |
| C1 | `숫자 아닌 값 N개 안내`, `숫자 열 없음이면 표를 펼친다`, `원형 9조각은 그리지 않고 막대를 권한다` | w41 |
| C2 | `설정 대화상자의 유형·제목 변경이 미리보기에 즉시 보이고 저장 후 유지된다` | w41 |
| D1 | `빈 편집기에서 팔레트 Enter로 상자 둘을 넣고 연결 버튼으로 이어 저장하면 블록이 생긴다` | w41(ResizeObserver 스텁) |
| D2 | `다시 편집은 마지막 문서를 연다`, `다시 저장은 replace+expectedVersion을 보낸다`, `409면 편집기가 닫히지 않고 선택지 셋이 보인다`, `변경 있는 닫기는 확인을 묻는다` | w41 |
| D3 | `자동 배치 후 실행 취소 한 번으로 위치가 돌아온다`, `화살표 키로 16px 이동` | `diagramReducer.test.ts`·w41 |
| D 스키마 | `toFlow↔fromFlow 왕복`, `renderSvg 결과에 foreignObject·script·외부 href가 없다` | 유닛 |
| 왕복 | `::html-embed·::diagram·:::chart 왕복`, `모르는 속성 보존`, `이스케이프된 텍스트 꼴 승격`, `토글 안 차트 마커 길이` | `markdown.test.ts` 계열 |
| F5 | `ReadOnlyProvider에서 다이어그램 확대 보기에 편집 버튼이 없다` | w41 |

**목업으로만 확인하는 것**: 위 표 전부. iframe은 jsdom에서 싣지 않으므로 속성과 `src`만 단언한다.

**실스택 수동 확인(프론트 몫)**: dev `:18000` 프록시에서 업로드→저장→다시 열기→보기, 다크 전환 시 다이어그램 교체, docs `/docs/`에서 static 렌더와 편집 진입점 부재, 공동 편집 두 탭에서 블록 삽입이 상대 탭에 보이는지(`scripts/e2e/wiki-collab-two-tabs.js` 확장). **탈출 시도 스크립트**(32 §G 1~20)는 리뷰·운영 몫이다.

## H. 구현 순서와 파일

**선행(DS, design-system 리포)** — 프론트 착수 전 발행이 필요하다.
1. 토큰 `color.chart.categorical.1~8` 라이트·다크(디자이너 F-2-1) → `@chanho/tokens` 0.8.0(가칭).
2. `Modal` `size="fullscreen"`·`hideHeader`·Esc 가로채기(F-2-2 + §I-18) → `@chanho/react` 0.18.0(가칭). 선택: `useTokenColors` 이전.
3. 소비 리포의 `package.json`과 `pnpm-workspace.yaml` overrides 두 곳을 함께 갱신한다.

**S1 HTML 임베드(백엔드 S1·게이트웨이·nginx와 동시 배포)**
- 새 파일: `lib/remarkRichBlocks.ts`, `lib/attachmentReferences.ts`, `lib/usePageAttachmentMeta.ts`, `editor/extensions/htmlEmbed.ts`, `editor/extensions/directiveAttrs.ts`(공용 속성 파서), `components/rich/AttachmentBlockFrame.tsx`, `BlockStateNotice.tsx`, `BlockResizeHandle.tsx`, `HtmlEmbedFrame.tsx`, `HtmlEmbedBlock.tsx`, `editor/components/HtmlEmbedNodeView.tsx`, `public/mock-embed.html`.
- 수정: `base.ts`, `slashMenu.ts`, `InsertMenu.tsx`, `WikiEditor.tsx`(pending 판정·드롭·업로드 작업 일반화), `MarkdownView.tsx`(pageId·분기·모르는 리프 폴백), `PageViewPage.tsx`, `PageAttachments.tsx`(메타 훅·"본문에 넣기"), `store/model/attachments.ts`, `store/api/attachments.ts`, `store/mock/attachments.ts`, 배럴 셋, `wikiStore.ts`, `platformApi.ts`, `app/testUtils.tsx`, `lib/readOnly.tsx`, `lib/exportContent.tsx`(HTML 내보내기에서 `::html-embed`를 자리 표시 문단으로 — 백엔드 `ExportDirectives`와 같은 문구), `app.css`.

**S2 차트(프론트 단독, S1과 병렬 가능. 단 DS 토큰 선행)**
- 새 파일: `editor/extensions/chartBlock.ts`, `lib/chartData.ts`, `components/rich/ChartBlock.tsx`, `ChartRenderer.tsx`(lazy), `ChartSettingsDialog.tsx`, `editor/components/ChartBlockView.tsx`, `lib/useTokenColors.ts`(복제 시).
- 수정: `containerMarker.ts`, `slashMenu.ts`, `remarkRichBlocks.ts`, `package.json`(+recharts).

**S3 다이어그램(백엔드 S3와 동시 배포, DS Modal 선행)**
- 새 파일: `store/model/diagram.ts`, `editor/extensions/diagramBlock.ts`, `components/rich/DiagramSnapshotCard.tsx`, `DiagramZoomDialog.tsx`, `components/rich/diagram/{DiagramEditorModal,DiagramToolbar,ShapePalette,DiagramCanvas,DiagramPropertiesPanel}.tsx`, `diagram/shapes/*Node.tsx`, `diagram/{diagramReducer,flowAdapter,layout,renderSvg,renderPng,altText}.ts`, `lib/diagramDrafts.ts`, `editor/components/DiagramNodeView.tsx`.
- 수정: `store/api/attachments.ts`·`mock/attachments.ts`(saveDiagram·loadDiagram·fetchRendition), `PageEditPage.tsx`(`?diagram=`·`?insertAttachment=` 처리), `lib/exportContent.tsx`(다이어그램 PNG를 data URI로), `package.json`(+@xyflow/react, +@dagrejs/dagre).

**S4**: 높이 보고 수신, 번들 메타 표시 다듬기. 검색 결과에 "HTML 첨부 본문 일치" 표시는 search 계약이 확정된 뒤 정한다.

**충돌·배포 메모**
- wiki-front에 다른 세션의 미커밋 파일 다섯 개가 있다. `App.tsx`가 겹칠 수 있다(`EDITOR_BUNDLED` 이동). 착수 전 확인한다.
- 공동 편집이 켜져 있어(R5) 새 노드를 모르는 구 클라이언트와 같은 문서를 열면 노드가 깨진다. **wiki·docs 프론트를 백엔드 S1·S3 직후 같은 창에 배포한다.**
- features 계약(`wiki.htmlEmbed`)은 게이트웨이와 함께 나가야 하지만, "없으면 off"라 순서가 어긋나도 깨지지 않는다.

## I. ⚠️ 정합 필요 목록 (18건 — 1번 해소, 미해결 17건)

| # | 어긋남 | 출처 | 권장 |
|---|---|---|---|
| 1 | ~~다시 저장 경로 불일치~~ **해소**(30 갱신): 기존 업로드 경로 `?replace={id}&expectedVersion={n}`, 409 충돌. `/content` 경로는 없다. 남은 것은 테스트 이름 `AttachmentContentReplaceTest`(이름만, 영향 없음) | 30 | 프론트는 B-1 그대로(§B-2) |
| 2 | "만료(410)·403이면 1회 재발급"은 부모가 iframe 응답 상태를 볼 수 없어 구현할 수 없다. 30 갱신본의 프론트 동기화 항목에도 "410 시 재발급"이 남아 있다 | 20 A-3 #2, 30 C-4·동기화 항목, 32 §B-3 | 사전 만료 판정(60초) + 재마운트 재발급 + "다시 불러오기" 버튼(C-2). 410은 서버 측 계약으로만 남는다 |
| 3 | scripts 모드 높이 postMessage를 **보내는 쪽**이 없다. AI가 만든 HTML에는 보고 코드가 없다 | 20 B-1, 10 H1 | 백엔드가 scripts 모드 진입 HTML에 짧은 보고 스크립트를 주입(CSP `'unsafe-inline'` 안). 아니면 높이 보고를 기능에서 뺀다 |
| 4 | React Flow 표준 내보내기(`html-to-image`)는 `foreignObject`를 만들어 백엔드 SVG 검사에 걸린다 | 30 §F-1 | 스키마에서 SVG를 직접 그린다. 의존성 추가 없음(D-6) |
| 5 | `loadDiagram`이 쓸 버전 번호를 내려받기 응답이 주지 않는다. 목록 조회와 본문 조회 사이에 버전이 바뀔 수 있다 | 30 §B | 내려받기 응답에 `X-Attachment-Version` 헤더를 요청 |
| 6 | 새 다이어그램 업로드도 같은 이름 갈아끼우기(K2)를 타는지 불명확 | 30 K2 | 프론트가 고유 파일명을 만든다. 백엔드는 kind=diagram에서 K2를 끌지 결정 |
| 7 | D2 AC "본문 지시자는 바뀌지 않는다" vs 지시자에 든 `title`·`alt`. 그리고 replace는 즉시 확정이라 페이지 취소로 되돌릴 수 없다 | 10 D2, 30 B-1 | id는 불변, `title`·`alt`는 갱신 허용으로 AC 해석. 즉시 확정은 Toast로 알림. 기획 확인 |
| 8 | 첨부 패널 "본문에 넣기"는 편집 화면에 패널이 없어 불가 | 20 B-3, R6 | 보기 화면 버튼 → `…/edit?insertAttachment=` 이동. 디자이너 확인 |
| 9 | "새 엔진 의존성 없음" — wiki-front 기준으로는 셋 다 새 의존성 | 10 §1, 00 | ALM과 같은 버전으로 추가(§보고) |
| 10 | 공동 편집 플래그 "꺼짐"이라는 전제가 틀렸다(팀 위키 빌드에서 켬) | 00, 10 §7, 32 §E | 프론트 동시 배포 필수로 격상, 공동 편집 경로는 즉시 confirm |
| 11 | F1 AC "모르는 렌더러에서 한 줄 텍스트" — 우리 구 프론트는 리프 지시자를 **안 보이게** 그린다 | 10 F1, R4 | S1에 모르는 리프 지시자 원문 폴백을 함께 배포 |
| 12 | 다이어그램 `w`·`h`를 지시자에 둘지 | 20 D-8·G-1 | 지시자에 두지 않고 렌디션 메타의 크기를 쓴다 |
| 13 | 확대 보기의 "편집" 버튼(보기 화면) vs "편집 화면에서만" | 20 D-8 vs A-1 | 보기에서는 편집 경로로 이동만 한다 |
| 14 | `load` 2회째 "카드로 교체"는 여러 쪽 번들의 정상 이동을 오탐 | 32 §G-13 | 교체 대신 안내 띠 + "처음으로 되돌리기" |
| 15 | off 상태 다운로드 버튼 노출 여부 | 20 A-3 #3 | S3 AC대로 숨김. 기획 답 대기 |
| 16 | 브리프의 리프 `::chart{source=…}` vs 컨테이너 `:::chart` | 00 vs 10 ❓4·30 | 컨테이너를 따른다(기획·백엔드 일치) |
| 17 | 목업 첨부 미지원 상태에서 "목업 동등 구현" 요구 | 리드, R2 | 메모리 목업 첨부를 새로 만든다. 범위 증가로 기록 |
| 18 | DS 확장 목록에 Modal Esc 가로채기가 빠졌다. 단계별 Esc·변경 확인에 필요 | 20 D-5·F-2 | `Modal`에 `onEscapeKeyDown`(또는 `closeOnEscape`) 추가를 DS+에 포함 |
