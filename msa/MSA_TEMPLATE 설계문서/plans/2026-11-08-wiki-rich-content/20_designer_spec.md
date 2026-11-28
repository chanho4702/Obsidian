# 디자인 — 위키 리치 콘텐츠 B 묶음 화면 구성 명세 (W9 HTML 임베드 · W12 차트 · W11 다이어그램)

> 작성 2026-11-08, 디자이너. 입력: `00_brief.md`, `10_planner_spec.md`(§4 AC·§8 열린 결정·§9 핸드오프). 기획 범위·AC는 바꾸지 않는다.
> 규약: `product-design` 스킬. UI는 `@chanho/react` 0.17.0 + `@chanho/tokens`, 아이콘 `lucide-react`, 캔버스 엔진 예외는 `@xyflow/react`·`recharts`(ALM 선례).
> 표기: `⚠️ 확인필요`(실측·계약 필요), `❓`(기획 §8 결정 번호), **[DS+]** DS 확장 필요.

## 0. 근거와 레퍼런스

| 출처 | 가져온 것 | 접근 방식 |
|---|---|---|
| 우리 선례 — `MarkdownView.tsx` `::bookmark` 카드(`.bookmark-card`), `MermaidDiagram.tsx`(로딩·오류 폴백), `PageAttachments.tsx`(크기·`v2` 표기·버전 이력), `SidebarResizer.tsx`(`role="separator"` 키보드 조절), `WikiSkeleton.tsx`(`SkeletonRegion`), `slashMenu.ts`(항목 = 아이콘+라벨+설명, `action` 마커) | 블록 카드 틀·상태 폴백·리사이즈 패턴·슬래시 항목 형식 | 코드 실측 |
| ALM `WorkflowCanvas.tsx` + `app.css` `.workflow-flow` | 노드 = surface 채움·1px border-default·`radius-medium`·`shadow-100`, 선택/hover = `border-brand`, 간선 = `text-subtle` 1.5px·`ArrowClosed`, 핸들 10px, dagre 배치, 캔버스 옆 텍스트 목록(전이 목록) | 코드 실측 |
| ALM `ReportCharts.tsx` + `useTokenColors.ts` | SVG 속성은 `var()`를 못 읽음 → 계산된 토큰 값 전달, `data-theme` 변경 재계산, 그리기 애니메이션 끔, 차트마다 표 동반 | 코드 실측 |
| draw.io(diagrams.net) 편집기 | 좌 도형 팔레트 · 중앙 캔버스 · 우 속성 패널(선택 대상별 탭) · 상단 도구(실행 취소·확대·배치) | ⚠️ 공개 제품 지식, 화면 실측 안 함 |
| Notion 임베드 블록 | 블록 툴바(새 탭·높이 조절), 하단 높이 핸들, 로딩 자리 | ⚠️ 공개 제품 지식 |
| Confluence 차트 매크로(DC) · 첨부 미리보기 | 차트 매크로 본문이 **표를 감싼다**(❓4 권장안과 같은 모델), 매개변수 유형·제목·범례·축 라벨·색 | ⚠️ 공개 문서 지식. 참고 사이트(tom-chkim-dev) Rovo MCP·Chrome 실측은 이번에 수행하지 않았다 — 구현 전 실측 권장 |

레퍼런스와 다르게 정한 곳은 각 절에 "편차"로 적는다. 가장 큰 편차는 **툴바를 hover 전용으로 두지 않는 것**이다(Notion은 hover에만 보임). WCAG 키보드 원칙상 블록 헤더에 상시 노출한다.

## A. 공통 첨부 블록 셸 (`AttachmentBlockFrame`)

HTML·다이어그램·차트가 같은 틀을 쓴다. 클래스는 `md-attach-block` 하나에 `is-html`·`is-diagram`·`is-chart` 수식어를 붙인다. 편집 NodeView와 보기 렌더가 같은 클래스를 쓴다(`.bookmark-card` 선례).

### A-1. 보기 모드 카드 구조
```
┌ md-attach-block ───────────────────────────────────────────────┐
│ [아이콘] 제목(또는 파일명)   메타(크기 · v2 · 번들 37개)   [⧉][⤓][✎] │ ← 헤더 40px
├────────────────────────────────────────────────────────────────┤
│ 본문 슬롯 (iframe / 차트 / SVG 스냅샷 / 상태 상자)                │
├──────────────── ═══ (높이 핸들, HTML만) ═══ ────────────────────┤
└────────────────────────────────────────────────────────────────┘
```
| 요소 | 명세 |
|---|---|
| 틀 | `border: 1px solid var(--chanho-color-border-default)`, `border-radius: var(--chanho-radius-large)`, `background: var(--chanho-color-background-surface)`, 바깥 여백 `0 0 var(--chanho-space-200)`(bookmark와 같음). 그림자 없음(문서 안 블록) |
| 헤더 | 높이 40px, 패딩 `var(--chanho-space-100) var(--chanho-space-150)`, 아래 `1px solid var(--chanho-color-border-default)`, 배경 `var(--chanho-color-background-subtle)` |
| 아이콘 | lucide 16px, `color: var(--chanho-color-text-subtle)`, `aria-hidden`. HTML=`FileCode2`, 차트=`BarChart3`/`LineChart`/`PieChart`(유형별), 다이어그램=`Shapes` |
| 제목 | `font-size-100`/`line-height-100`, `font-weight-semibold`, `text-default`, 한 줄 말줄임(`TruncatedText` 재사용) |
| 메타 | `font-size-75`, `text-subtlest`. 형식은 `PageAttachments`의 `formatSize` + `· v{n}`(n>1일 때만). 번들이면 `· 번들 · index.html · 파일 37개` |
| 툴바 | DS `Button variant="subtle" size="small" iconOnly` + `Tooltip`. 순서 고정: 새 탭에서 열기(`ExternalLink`) · 다운로드(`Download`) · 편집(`Pencil`). 각 `aria-label`은 "{제목} 새 탭에서 열기" 형식 |
| 포커스 | 툴바 버튼은 DS 포커스 링. 본문이 iframe이면 틀에 `:focus-within` 시 `outline: 2px solid var(--chanho-color-border-focused)` |

툴바 노출 규칙:
| 블록 | 새 탭 | 다운로드 | 편집 |
|---|---|---|---|
| HTML | 보기·편집 화면 | 보기·편집 화면 | 없음(파일 교체는 ⚠️ 후속) |
| 다이어그램 | 없음 → "확대 보기"(`Maximize2`)로 대체 | SVG 다운로드 | 편집 권한 + 편집 화면에서만 |
| 차트 | 없음 | 없음 | 편집 화면에서만("차트 설정") |

### A-2. 편집기 안 NodeView
- 노드는 `atom: true`, `draggable: true`(차트는 컨테이너라 아래 C-3 참조). 렌더 DOM은 보기 카드와 같다.
- **선택 상태**: 기존 규칙 그대로 `.ProseMirror-selectednode` → `outline: 2px solid var(--chanho-color-border-brand)`(bookmark 선례, `app.css:5323`).
- **드래그 핸들**: 헤더 왼쪽 끝에 `GripVertical` 16px(`data-drag-handle`, `text-subtlest`, hover 시 `text-subtle`). 키보드 이동은 기존 블록 이동 단축키를 따른다(⚠️ 편집기에 블록 이동 단축키가 있는지 `editor/CLAUDE.md` 확인).
- **속성 팝오버**: 편집 화면 헤더에 `Settings2` 버튼 추가 → DS `Popover side="bottom" align="end" label="블록 설정"`. 내용: 제목 `TextField`, (HTML) 기본 높이 `TextField type=number`(px), 삭제 `Button variant="danger"`. 팝오버 닫힘 시 포커스는 설정 버튼으로 돌아간다(DS 기본).
- **iframe 상호작용 차단**: 편집기에서 iframe 위에 투명 덮개를 둔다. 클릭은 노드 선택이 된다. 덮개 위 가운데에 hover·포커스 시 `Button size="small" variant="secondary"` "미리보기 조작"을 띄운다. 누르면 덮개를 걷고, 노드 선택이 풀리면 다시 덮는다. 이유: iframe이 클릭을 삼키면 노드를 선택·삭제할 수 없다.

### A-3. 상태 7종과 문구 초안
블록 안 안내 상자는 페이지 상단용 DS `Banner`가 아니라 위키 패널 스타일(`md-alert md-alert-note|warning|caution`, 아이콘 Info/TriangleAlert/OctagonAlert)을 재사용한다. 본문 슬롯 안에 들어가며 높이는 예약 높이를 넘지 않는다.

| # | 상태 | 표현 | 문구 초안 |
|---|---|---|---|
| 1 | 로딩 | `SkeletonRegion label` 안에 DS `Skeleton variant="rect" width="100%" height={예약 높이}`. 예약 높이 = HTML은 `height` 속성(기본 480), 다이어그램은 스냅샷 비율, 차트는 320 고정 — 레이아웃 이동(CLS) 없음 | 스크린리더 라벨: "HTML 문서 불러오는 중" / "다이어그램 불러오는 중" / "차트 그리는 중" |
| 2 | 오류 | `md-alert-caution` + 버튼 `다시 시도`(secondary small). 서명 URL 만료로 실패하면 화면 표시 전에 1회 자동 재발급한다 | "이 HTML 문서를 불러오지 못했습니다. 첨부가 지워졌거나 잠시 연결이 끊겼습니다." / "다이어그램 그림을 불러오지 못했습니다." / (차트) "차트를 그리지 못했습니다. 아래 표는 그대로 볼 수 있습니다." + 표 펼침 |
| 3 | `off` | `md-alert-note`. 헤더는 유지하되 툴바의 새 탭 버튼을 숨긴다. 첨부 파일명만 노출(S3 AC) | "관리자가 HTML 임베드를 껐습니다. 첨부 파일: report.html" — ⚠️ 다운로드 버튼 노출 여부는 S3 AC가 "파일명만"이라 숨김으로 둔다. 기획 확인 |
| 4 | 스크립트 차단 | `static` 모드 + 업로드 응답의 스크립트 포함 표시가 참일 때. iframe 위에 한 줄 `md-alert-note`(닫기 가능, 세션 동안 기억) | "이 문서의 스크립트는 실행되지 않습니다(관리자 설정). 스크립트로 그리는 차트·버튼은 비어 보일 수 있습니다." — ⚠️ 백엔드 업로드 응답에 `hasScripts` 류 필드 필요(31/30 계약) |
| 5 | 권한 없음 | `md-alert-note`, 아이콘 `Lock`. 파일명·크기를 노출하지 않는다 | "이 내용을 볼 권한이 없습니다." |
| 6 | docs 읽기 전용 | 편집·설정·드래그 핸들 없음. 높이 핸들은 남지만 저장하지 않는다. HTML은 항상 `static`(❓8 권장안) | 별도 문구 없음. 스크립트 HTML이면 4번 문구 |
| 7 | 다크 | 틀·헤더·안내 상자는 시맨틱 토큰이라 자동 전환. iframe 배경은 칠하지 않는다 — 부모(다크)와 자식(기본 라이트)의 color-scheme이 다르면 브라우저가 iframe에 불투명 캔버스를 깐다(CSS Color Adjust 규격). HTML 내용 색은 작성자 것 그대로 두고 주입하지 않는다 | ⚠️ 크롬·파이어폭스 실측 필요. 투명이 나오면 iframe에 `color-scheme: light`를 명시 |

업로드 중 자리(편집기만): 본문 슬롯에 DS `ProgressBar`(진행률을 알면 값, 모르면 무한) + "report.html 올리는 중… 45%". 실패하면 `md-alert-caution` "올리지 못했습니다: {서버 사유}" + `다시 시도` · `블록 삭제`.

## B. W9 HTML 임베드

### B-1. iframe 영역
| 항목 | 명세 |
|---|---|
| 크기 | 너비 100%(문서 폭 760px 안), 높이 = 지시자 `height`(기본 480, 범위 160~1600) |
| 속성 | `title="{제목} — 임베드된 HTML 문서"`, `sandbox`는 모드별(static = 빈 값, scripts = `allow-scripts`), `referrerpolicy="no-referrer"`, `loading="lazy"`. `allow-same-origin` 등은 어떤 모드에서도 넣지 않는다(❓1) |
| 스크롤 | iframe 내부 스크롤만. 문서 스크롤과 겹치지 않게 틀에 `overscroll-behavior: contain` |
| `scripts` 높이 보고 | 내용 높이 postMessage를 받으면 160~1600 범위로 맞춘다. 사용자가 핸들을 움직이면 보고를 무시한다(사용자 우선). S4 슬라이스 |

### B-2. 높이 핸들 (`BlockResizeHandle`)
- 위치: 틀 아래 가장자리, 높이 8px의 띠. 가운데에 32×4px 막대(`background: var(--chanho-color-border-bold)`, `radius-full`). hover·포커스 시 막대 색 `border-brand`, 커서 `ns-resize`.
- 접근성: `SidebarResizer` 패턴 그대로 `role="separator"`, `aria-orientation="horizontal"`, `aria-label="{제목} 높이 조절"`, `aria-valuenow/min/max`, `tabIndex=0`. ↑↓ 16px, Shift+↑↓ 64px, Home/End = 최소/최대.
- 저장: 편집 화면에서는 놓는 순간 지시자 `height`를 갱신한다(본문 변경). 보기 화면과 docs에서는 그 세션에만 적용하고 저장하지 않는다(❓9 권장안).

### B-3. 업로드 진입 3곳
| 진입 | 동작 |
|---|---|
| 슬래시 "HTML 임베드" | 아이콘 `FileCode2`, 설명 "HTML 파일이나 번들(zip)을 격리된 창으로 넣습니다". `action: "uploadHtml"`(`uploadImage` 선례) → 파일 선택 `accept=".html,.htm,.zip"`. `WIKI_HTML_EMBED=off`면 항목을 숨긴다(`requires` 선례처럼) |
| 첨부 패널 "본문에 넣기" | HTML·zip 첨부 행에 `Button variant="subtle" size="small"` "본문에 넣기". ⚠️ 첨부 패널은 보기 화면에 있다 — 편집 화면이 열려 있을 때만 노출하고 커서 위치(없으면 문서 끝)에 넣는 안을 권장. 기획 확인 |
| 드롭·붙여넣기 | `.html`·`.htm`은 바로 임베드 블록. `.zip`은 의도가 갈리므로 드롭 지점에 작은 `Popover` 선택지: "HTML 번들로 넣기" / "첨부만 하기". 첫 항목에 초기 포커스 |

### B-4. 번들 결과 표시
업로드 응답의 진입 파일·파일 수를 헤더 메타에 쓴다: `2.4MB · 번들 · index.html · 파일 37개`. 거부되면 업로드 실패 자리에 사유 문구(❓3 권장안 기준):

| 사유 | 문구 |
|---|---|
| index.html 없음 | "zip 맨 위에 index.html이 있어야 합니다." |
| 크기 초과 | "파일이 너무 큽니다(최대 {N}MB)." |
| 파일 수 초과 | "zip 안 파일이 너무 많습니다(최대 {N}개)." |
| 금지 확장자 | "넣을 수 없는 파일 형식이 있습니다: {확장자}" |
| 경로 탈출·중첩 zip | "zip 구조가 올바르지 않습니다(상위 경로나 zip 안의 zip은 넣을 수 없습니다)." |

### B-5. 보안 배지 판단
- `static`: 배지를 달지 않는다. 사용자에게 의미 있는 정보가 없고 잡음만 늘린다(휴리스틱 8).
- `scripts`이고 실제로 스크립트가 있는 문서: 헤더 메타 뒤에 DS `Lozenge appearance="default"` "스크립트 실행 · 격리됨" + `Tooltip` "이 문서는 플랫폼 로그인 정보와 다른 화면에 접근할 수 없는 격리된 창에서 실행됩니다."
- ⚠️ 레퍼런스 없음 — 디자이너 제안이다. 보안 관리자(P4) 관점 확인을 받는다.

## C. W12 차트

### C-1. 보기 렌더 (`:::chart` 컨테이너, ❓4 권장안)
```
┌ 헤더: [BarChart3] 월별 처리 건수 ───────────────────────────┐
│  차트 영역 (높이 320 고정)                                      │
│  ⓘ 숫자가 아닌 값 3개는 비워 두었습니다.   (있을 때만)           │
│  [▸ 데이터 표 보기]                                            │
│  (펼치면 원래 GFM 표 — 기존 md-table-scroll 스타일)            │
└──────────────────────────────────────────────────────────────┘
```
- 차트 영역은 `role="img"`가 아니라 `figure` + `aria-describedby`로 아래 표를 가리킨다(표가 대체 수단). recharts SVG에는 `aria-hidden="true"`를 주고, 요약 한 줄을 시각적으로 숨긴 텍스트로 둔다: "막대 차트, 범주 3개, 계열 2개. 자세한 값은 데이터 표에 있습니다."
- "데이터 표 보기"는 DS `Button variant="subtle" size="small"` + `aria-expanded` + `aria-controls`, 아이콘 `ChevronRight`(펼침 시 90도 회전, `transition` 토큰). 기본은 접힘.
- 툴팁·범례 스타일은 ALM `TOOLTIP_STYLE`·`LEGEND_STYLE` 그대로. `isAnimationActive={false}` 고정.
- 축: `CartesianGrid stroke=border-default`(세로선 없음), 축 선·눈금 `text-subtle`, 글자 12px. 원형은 축 없음.

### C-2. 데이터 예외 처리
| 경우 | 보기 | 편집 |
|---|---|---|
| 숫자 아닌 셀 | 해당 값은 비움 + `Info` 아이콘 한 줄 "숫자가 아닌 값 {N}개는 비워 두었습니다."(`text-subtle`, `font-size-75`) | 같음 + 해당 셀 위치는 표에서 그대로 편집 |
| 데이터 행 0개 | 차트 영역 대신 안내 "차트로 그릴 데이터가 없습니다." 표 펼침 | "표에 행을 추가하면 차트가 그려집니다." |
| 숫자 열 없음 | "숫자 열이 없어 차트를 그릴 수 없습니다." + 표 자동 펼침 | 설정 대화상자의 값 열 선택이 비고 적용 버튼 비활성 |
| 원형인데 음수 | 음수 조각 제외 + "원형 차트는 음수를 그리지 않습니다(1개 제외)." | 같음 |
| 천 단위 쉼표·%·통화 기호 | 숫자로 해석(`1,200`·`35%`·`₩3,000`) | ⚠️ 해석 규칙은 프론트 계약(31)에서 확정 |

### C-3. 편집기 안 표현
- 컨테이너 노드. 위에서부터: 헤더(`BarChart3` + "차트 · 막대" + `Button size="small" variant="subtle"` "차트 설정" + 미리보기 접기 토글) → 미리보기(편집 불가 영역, `contenteditable=false`) → **안쪽 표는 평소처럼 편집 가능**. 표를 고치면 미리보기가 바로 바뀐다. 패널·컬럼 컨테이너와 같은 방식이다.
- 슬래시 "차트": 아이콘 `BarChart3`, 설명 "표 데이터로 막대·선·원형 차트를 그립니다". 넣으면 예시 표(`항목|값` / `1월|10` / `2월|20` / `3월|15`)를 감싼 컨테이너를 넣고 설정 대화상자를 연다(Mermaid 예시 선례 — 빈 블록은 사용자가 막힌다).

### C-4. 편집 대화상자 (`ChartSettingsDialog`)
DS `Modal title="차트 설정"`, 너비는 `className`으로 720px(ALM `status-editor-modal` 선례). 2열: 왼쪽 폼 280px, 오른쪽 미리보기(높이 240). 좁은 화면(≤ 640px)에서는 미리보기가 아래로.

| 필드 | 컴포넌트 | 기본값 |
|---|---|---|
| 종류 | `RadioGroup` 3개, 각 항목 아이콘+텍스트(값은 아이콘+텍스트 규칙): 막대·선·원형 | 막대 |
| 제목 | `TextField` | 비움(헤더에 "차트") |
| 범주 열 | `Select`(표 머리글 목록) | 첫 열 |
| 값 열 | 막대·선 = `MultiSelect`, 원형 = `Select` | 숫자 열 전부 / 첫 숫자 열 |
| 색 | 계열마다 `Select`, 옵션은 색 칩+이름("색 1 청록" 형식) | 팔레트 순서대로 |
| 범례 | `Switch` + 위치 `Select`(아래/오른쪽) | 켬, 아래(계열 1개면 끔) |
| 축 라벨 | `TextField` 2개(가로축·세로축). 원형이면 숨김 | 비움 |
| 값 표시 | `Switch` "막대·조각에 값 표시" | 끔(원형은 켬) |

버튼: `취소`(secondary) · `적용`(primary). 미리보기는 입력마다 즉시 갱신(C2 AC). 오류 시 적용 비활성 + 필드 아래 DS 오류 문구.

### C-5. 팔레트와 색 외 구분
- 계열 색은 새 DS 토큰 `--chanho-color-chart-categorical-1`~`8` **[DS+]**에서 온다(F절). `useTokenColors`로 풀어 recharts에 넘긴다.
- 색만으로 구분하지 않는다(WCAG 1.4.1):
  - 선: 계열마다 점 모양(원·사각·삼각·마름모 순)과 선 모양(실선·`6 4` 점선·`2 3` 점선 순)을 함께 바꾼다.
  - 막대: 범례 순서 = 막대 순서, 계열 2개 이상이면 툴팁에 계열 이름. 무늬 채우기는 넣지 않는다(잡음 대비 이득이 작고 표가 대체 수단).
  - 원형: 조각마다 바깥 라벨 "이름 35%"를 상시 표시(6개 초과분은 "기타"로 묶지 않고 표에 맡김 — ⚠️ 조각 수 상한은 31 계약에서 확정).
- 다크: 토큰의 다크 값으로 자동 전환. 대비 기준은 F-2.

## D. W11 다이어그램 편집기

### D-1. 전체 화면 모달 레이아웃
DS `Modal` 전체 화면 크기 **[DS+]**(F절. 확장 전 임시는 `className` 덮어쓰기). `title="다이어그램 편집"`(접근 이름), 모달 기본 머리글 대신 아래 상단 도구가 머리글 역할을 한다.
```
┌ 상단 도구 48px ─────────────────────────────────────────────────────────────┐
│ [제목 InlineEdit]  │ ↶ ↷ │ 자동 배치 │ − 100% + ⤢ │ 격자 ▢ │      [취소] [저장] │
├ 팔레트 216px ┬──────────── 캔버스 (나머지) ───────────────┬ 속성 패널 280px ─┤
│ 도형          │  점 격자 16px · 스냅                         │ (선택 대상별)     │
│ □ 상자        │                                             │                  │
│ ○ 타원        │                                             │                  │
│ ◇ 마름모      │                                             │                  │
│ T 텍스트      │                                             │                  │
│ 🖼 이미지     │                                             │                  │
│ ▤ 그룹·레인   │                                     [미니 확대 도구] │       │
└───────────────┴─────────────────────────────────────────────┴──────────────────┘
```
- 배경: 상단 도구·팔레트·속성 패널 `background-surface`, 캔버스 `background-subtle`, 구획선 `border-default`.
- 상단 도구 버튼은 `Button variant="subtle" size="small"`(아이콘 버튼은 `iconOnly` + `Tooltip`에 단축키 병기). 아이콘: `Undo2`·`Redo2`·`Network`(자동 배치)·`ZoomOut`·`ZoomIn`·`Maximize`(화면 맞춤)·`Grid3x3`(격자 토글, `aria-pressed`). 배율은 `Select`(50·75·100·150·200%, 화면 맞춤).
- `저장`은 primary, 도형 0개면 비활성 + Tooltip "도형을 하나 이상 넣으세요". `취소`는 secondary.
- 팔레트 항목은 버튼 목록(`role="list"` 안 `button`). **클릭·Enter = 캔버스 가운데에 추가**, 드래그 = 놓은 자리에 추가. 아이콘 `Square`·`Circle`·`Diamond`·`Type`·`Image`·`Rows3`, 라벨 텍스트 병기.
- 화면 폭 1024px 미만: 속성 패널을 오른쪽 오버레이(토글 버튼 `PanelRight`)로 접는다. ⚠️ 모바일 편집은 범위 밖으로 보고 768px 미만은 "큰 화면에서 편집하세요" 안내만(기획 확인).

### D-2. 노드 도형 스타일 (기존 시맨틱 토큰만으로 구성 — 새 토큰 없음)
공통: 글자 `font-size-75`(보통)/`100`(크게)/`50`(작게), `font-weight-medium`, `text-default`, 가운데 정렬, 패딩 `space-100`, 테두리 1.5px. 기본 크기 상자 160×64, 타원 140×72, 마름모 120×120.

| 색 이름(속성 패널) | 채움 | 테두리 |
|---|---|---|
| 기본 | `background-surface` | `border-bold` |
| 파랑 | `background-info-subtle` | `border-brand` |
| 초록 | `background-success-subtle` | `background-success` |
| 노랑 | `background-warning-subtle` | `text-warning` (warning 채움색은 흰 바탕 대비 부족 ⚠️) |
| 빨강 | `background-danger-subtle` | `border-danger` |
| 청록 | `background-accent-teal-subtlest` | `text-accent-teal` |
| 회색 | `background-neutral` | `border-bold` |

테두리 색을 `background-*`·`text-*`에서 빌리는 것은 ALM 노드 왼쪽 띠(`border-left-color: var(--chanho-color-background-info)`) 선례를 따른다.

| 도형 | 형태 |
|---|---|
| 상자 | `radius-medium` 사각 |
| 타원 | `radius-full` |
| 마름모 | SVG 다각형(채움·테두리 동일 토큰), 라벨은 안쪽 70% 영역 |
| 텍스트 | 채움·테두리 없음, 선택 시에만 점선 테두리 `border-default` |
| 이미지 | 이미지 + 아래 캡션 라벨. ⚠️ 이미지 원본은 페이지 첨부를 쓰고 스냅샷 SVG에는 data URI로 넣어야 `<img>` 안에서 보인다 — 30 계약 |
| 그룹·레인 | `background-subtle` 채움, `border-default` 1px 점선(`6 4`), 왼쪽(가로 레인) 또는 위(세로 레인) 머리띠 32px에 라벨 `font-weight-semibold`·`text-subtle`. 자식 노드는 함께 움직인다(React Flow `parentId`). 방향은 속성 패널에서 전환 |

상호작용 상태:
| 상태 | 표현 |
|---|---|
| hover | 테두리 `border-brand`(ALM 선례), 연결 핸들 4개 표시 |
| 선택 | `outline: 2px solid var(--chanho-color-border-selected)` + `outline-offset: 2px`, 크기 핸들 8개(8px 사각, `background-surface` 채움·`border-brand` 테두리) |
| 키보드 포커스 | DS `focus.ring`(`box-shadow: var(--chanho-focus-ring)`) — 선택과 별개로 보인다 |
| 연결 대상 후보 | 드래그 중 놓을 수 있는 노드에 `background-selected` 채움 |
| 핸들 | 10px 원, `border-brand` 채움, 2px `background-surface` 테두리(ALM 선례 그대로) |

### D-3. 간선
| 속성 | 선택지 | 기본 |
|---|---|---|
| 선 모양 | 직선(`straight`) · 직각(`smoothstep`) · 곡선(`bezier`) | 직각(ALM 선례) |
| 끝 화살표 | 없음 · 열린 화살표(`Arrow`) · 채운 화살표(`ArrowClosed`) | 채운 화살표 |
| 시작 화살표 | 같은 선택지 | 없음 |
| 선 스타일 | 실선 · 점선(`6 4`) | 실선 |
| 라벨 | 텍스트, 선 가운데. 배경 `background-surface` + 패딩 `space-25 space-75` + `radius-small`, 글자 `font-size-75`·`text-subtle` | 없음 |

색: 평소 `text-subtle` 1.5px, hover·선택 `border-brand` 2px(ALM 선례). 화살촉도 같은 토큰.

### D-4. 속성 패널 (선택 대상별)
| 선택 | 내용 |
|---|---|
| 없음 | "다이어그램" 제목, 대체 텍스트 `TextArea`(비우면 E-2 자동 문장, 자리 표시에 자동 문장 미리 보기), 격자 표시 `Switch`, 격자에 맞추기 `Switch` |
| 노드 1개 | 라벨 `TextField`, 도형 `Select`(아이콘+텍스트), 색 `RadioGroup`(색 칩 + 이름, 7개), 테두리 실선/점선, 글자 크기 `Select`, 너비·높이 `TextField type=number`, **연결 추가**: 대상 `Select` + `Button` "연결" (마우스 없이 연결하는 경로 — D3 AC), 복제·삭제 버튼 |
| 간선 1개 | 라벨, 선 모양, 시작·끝 화살표, 선 스타일, 방향 뒤집기 `Button`, 삭제 |
| 여러 개 | "{N}개 선택됨", 색(노드만), 정렬(왼쪽·가운데·위 맞춤 — `AlignStartVertical` 등), 삭제 |

### D-5. 키보드 조작 (D3 AC 범위 확정)
| 키 | 동작 |
|---|---|
| Tab / Shift+Tab | 상단 도구 → 팔레트 → 캔버스(노드는 만든 순서, 이어서 간선) → 속성 패널. 캔버스 안 노드 순회도 Tab |
| 화살표 | 선택 노드를 격자 한 칸(16px) 이동. Alt+화살표는 1px |
| Enter / F2 | 노드·간선 라벨 바로 편집. Enter로 확정, Esc로 취소 |
| Delete / Backspace | 선택 삭제(라벨 편집 중 제외) |
| Ctrl+Z / Ctrl+Y(Ctrl+Shift+Z) | 실행 취소 / 다시. 자동 배치도 한 단계로 기록 |
| Ctrl+D | 선택 복제(16px 오른쪽 아래로) |
| Ctrl+A | 전체 선택 |
| Ctrl+S | 저장 |
| + / − / Ctrl+0 | 확대 / 축소 / 화면 맞춤 |
| ? | 단축키 도움말(`ShortcutHelpModal` 형식 재사용) |
| Esc | 라벨 편집 해제 → 선택 해제 → 닫기(변경 있으면 `ConfirmDialog`) 순으로 한 단계씩 |

변경 알림: 캔버스 옆 `aria-live="polite"` 영역에 "상자 ‘시작’을 추가했습니다", "자동 배치했습니다", "실행 취소했습니다".

### D-6. 닫기·저장
- 변경 있는 닫기(취소·Esc·블랭킷): DS `ConfirmDialog` 제목 "저장하지 않고 닫을까요?", 본문 "변경한 내용이 사라집니다.", 버튼 `닫기`(danger) · `계속 편집`. 포커스는 `계속 편집`에 먼저(에러 예방).
- 저장 중: `저장` 버튼 `loading`, 캔버스 조작 잠금. 실패 시 Toast(danger) "다이어그램을 저장하지 못했습니다: {사유}" — 편집기는 닫지 않는다.
- 다시 저장은 같은 첨부의 새 버전(D2 AC). 헤더 메타의 `v{n}`이 오른다.

### D-7. 빈 상태
캔버스 가운데 DS `EmptyState` title "빈 캔버스입니다", description "왼쪽 도형을 누르거나 끌어 놓으세요. 단축키는 ?로 볼 수 있습니다." 일러스트 없음(`media`에 `Shapes` 48px, `text-subtlest`).

### D-8. 보기 모드 스냅샷 카드 (`DiagramSnapshotCard`)
- 본문 슬롯에 `<img>`(스크립트 미실행, ❓11 권장안과 같은 선). `width`/`height` 속성으로 비율을 예약한다 → ⚠️ 지시자에 `w`·`h`를 저장할지, 첨부 메타로 줄지 31 계약에서 결정.
- **다크 대응**: `<img>` 안 SVG는 페이지 CSS 변수를 못 읽는다. 저장 시 라이트·다크 두 장을 만들어 함께 저장하고 `data-theme`에 따라 고르는 안을 권장한다(docs·내보내기는 라이트). ⚠️ 첨부 구성(한 첨부에 JSON+SVG 2장인지)은 기획 §9 백엔드 결정과 함께 정한다. 두 장이 불가하면 라이트 한 장을 `background-surface` 위에 두되 다크에서 눈부심이 생긴다는 한계를 문서화한다.
- 클릭: 보기 화면 = **확대 보기**(DS `Modal`, 이미지 원래 크기 + 스크롤, 머리글에 권한 있으면 `편집` 버튼). 편집 화면 = 노드 선택, 더블클릭·`편집` 버튼 = 편집기 열기.
- 카드 아래 접힘 "도형·연결 목록 보기"(ALM 전이 목록 선례) — 노드 라벨과 "A → B (라벨)" 목록. 스크린리더 대체의 보강이며 Should.

## E. 접근성

| 대상 | 요구 |
|---|---|
| iframe | `title="{제목} — 임베드된 HTML 문서"` 필수. 제목이 없으면 파일명 |
| 다이어그램 이미지 | `<img alt>` = 사용자 대체 텍스트, 비었으면 자동 문장. 확대 보기도 같은 alt |
| 자동 대체 문장 규칙 | `다이어그램: {제목}. 도형 {N}개, 연결 {M}개. 도형: {라벨1}, {라벨2}, … 연결: {A}에서 {B}로({간선 라벨}), …` — 도형·연결 각각 10개까지 쓰고 넘치면 "외 {K}개". 라벨 없는 도형은 "{도형 이름} {순번}". 그룹은 "‘{그룹 라벨}’ 안에 {N}개" 형식으로 앞에 쓴다 |
| 차트 | SVG `aria-hidden`, 숨긴 요약 한 줄 + "데이터 표 보기"가 대체. 표는 시맨틱 `table`(GFM 렌더 그대로) |
| 포커스 순서 | 블록 헤더 툴바 → 본문(iframe/차트 표 토글/이미지 확대 버튼) → 높이 핸들. 편집기는 D-5 |
| 모달 포커스 | 열릴 때 편집기는 캔버스 첫 노드(없으면 팔레트 첫 항목), 차트 설정은 종류 라디오. 닫히면 트리거(편집·설정 버튼)로 복귀 — DS Modal 기본 동작 확인 |
| 움직임 줄이기 | 차트 애니메이션은 항상 끔. 캔버스 화면 맞춤·확대 전환, 표 펼침 화살표 회전은 `--chanho-motion-duration-*`만 쓴다(움직임 줄이기에서 1ms로 덮임). 자동 배치는 노드 위치를 애니메이션하지 않는다 |
| 색 외 구분 | C-5, 노드 색 이름은 속성 패널에 텍스트로, 선택 상태는 외곽선+크기 핸들 |

**대비 검증 대상 목록**(라이트·다크 둘 다 계산, 눈대중 금지):
1. 차트 범주색 1~8 vs `background-surface` — 그래픽 3:1(1.4.11)
2. 축 눈금·범례 `text-subtle` vs `background-surface` — 4.5:1
3. 노드 글자 `text-default` vs 7가지 채움 — 4.5:1
4. 노드 테두리 7가지 vs 캔버스 `background-subtle` — 3:1 (특히 노랑 `text-warning`, 청록)
5. 간선 `text-subtle`, 선택 `border-brand`/`border-selected` vs 캔버스 — 3:1
6. 간선 라벨 `text-subtle` vs `background-surface` — 4.5:1
7. 블록 헤더 메타 `text-subtlest` vs `background-subtle` — 4.5:1 ⚠️ 라이트에서 근접 가능, 미달이면 `text-subtle`로
8. 높이 핸들 막대 `border-bold` vs `background-surface` — 3:1
9. 안내 상자 글자 vs `md-alert-*` 배경 — 기존 패널 검증값 재확인
10. 보안 Lozenge 글자 vs 배경 — DS 검증값

## F. DS 확장 판단

### F-1. 기존 컴포넌트로 되는 것
`Button`·`Tooltip`·`Popover`·`Modal`(차트 설정·확대 보기)·`ConfirmDialog`·`Select`·`MultiSelect`·`RadioGroup`·`Switch`·`TextField`·`TextArea`·`InlineEdit`(편집기 제목)·`Skeleton`·`ProgressBar`·`EmptyState`·`Lozenge`·`Toast`. 노드·간선 색은 기존 시맨틱 토큰 조합(D-2)으로 충분하다 — **다이어그램 노드 전용 토큰은 만들지 않는다**. 리사이즈 핸들은 위키 `SidebarResizer` 패턴의 위키 내부 컴포넌트로 시작한다(ALM 수요가 생기면 DS로, ❓5와 같은 YAGNI 판단).

### F-2. DS에 추가해야 하는 것
| # | 항목 | 필요 이유 | 초안 |
|---|---|---|---|
| 1 | **차트 범주 팔레트 토큰** (필수) | 현재 팔레트는 blue·gray·red·green·orange·teal 6계열뿐이고 시맨틱에 차트용이 없다. 위키 `--wiki-txt-*`는 글자용 hex라 차트 채움에 맞지 않는다. ALM 리포트도 같은 토큰을 쓰게 된다 | `semantic.ts` 라이트·다크 동시 추가: `color.chart.categorical.1`~`8` → `--chanho-color-chart-categorical-1`~`8`. 값은 Atlassian `@atlaskit/tokens` 20.7.0의 같은 이름(`color.chart.categorical.*`)을 따른다(10-24 방식 — npm pack 정적 분석). ⚠️ 값 실측 필요, 필요한 원시색(보라·마젠타 계열)은 `palette.ts`에 함께 추가. 보조로 `color.chart.neutral`(축·기준선)은 기존 `text-subtle`로 대체 가능해 추가하지 않는다 |
| 2 | **Modal 전체 화면 크기** (필수) | 다이어그램 편집기는 뷰포트 전체가 필요하다. 지금 `Modal`은 너비 480 고정이고 ALM은 이중 클래스 덮어쓰기로 넓힌다 — 전체 화면은 반경·여백·머리글 배치까지 바뀌어 덮어쓰기로 유지하기 어렵다 | `ModalProps.size?: "default" \| "large" \| "fullscreen"`. fullscreen = `inset: var(--chanho-space-200)`, `radius-xlarge`, 내부 스크롤 없음, 머리글 슬롯 숨김 옵션(`hideHeader`, 접근 이름은 `title` 유지). 라이트·다크 동일 토큰 |
| 3 | `useTokenColors` 훅 이전 (선택) | ALM과 위키가 같은 훅을 복제하게 된다 | `@chanho/react`에서 내보내기. 미이전 시 위키에 복제하고 주석으로 출처 표기 |

확장 절차는 `platform-frontend` §3(DS 먼저 → 버전 태그 → 소비 리포 갱신). 토큰은 **추가만** 하고 기존 `--chanho-*` 이름은 바꾸지 않는다.

## G. 프론트 핸드오프

### G-1. 컴포넌트 트리 (전부 wiki-front 내부, ❓5 권장안 — 순수 props, 스토어 import 없음)
위치 초안 `src/features/wiki/components/rich/`. 데이터는 `MarkdownView`·NodeView 쪽 컨테이너가 `wikiStore`로 받아 props로 내린다.

| 컴포넌트 | 책임 | props(한 줄) |
|---|---|---|
| `AttachmentBlockFrame` | A절 틀·헤더·툴바·상태 상자 | `kind, title, meta, actions[], state: BlockState, readOnly, children` |
| `BlockStateNotice` | 상태 7종 문구 상자 | `state, filename?, onRetry?` |
| `BlockResizeHandle` | 높이 핸들 | `label, value, min, max, onChange, onCommit` |
| `HtmlEmbedFrame` | iframe 자체·덮개·높이 보고 수신 | `src, title, mode: "static"\|"scripts", height, interactive, onHeightReport?` |
| `HtmlEmbedBlock` | 서명 URL 상태 + 프레임 + 핸들 조합 | `attachment, mode: "off"\|"static"\|"scripts", height, readOnly, resolveUrl(): Promise<string>, onHeightCommit?` |
| `ChartBlock` | 표 파싱 결과로 C절 렌더 | `table: {headers, rows}, config: ChartConfig, readOnly, onOpenSettings?` |
| `ChartRenderer` | recharts(지연 로드) | `type, data, series[], colors, legend, axisLabels, showValues` |
| `ChartSettingsDialog` | C-4 | `open, table, config, onApply, onOpenChange` |
| `DiagramSnapshotCard` | D-8 | `title, alt, srcLight, srcDark, width, height, canEdit, onEdit, onZoom` |
| `DiagramZoomDialog` | 확대 보기 | `open, src, alt, canEdit, onEdit, onOpenChange` |
| `DiagramEditorModal` | D절 전체(지연 로드 청크, docs 빌드에서 제외) | `open, initial: DiagramDocV1 \| null, title, onSave(doc, svgLight, svgDark), onCancel` |
| ㄴ `DiagramToolbar` · `ShapePalette` · `DiagramCanvas` · `DiagramPropertiesPanel` · `shapes/*Node` | 영역별 | 편집기 내부 상태(reducer + 실행 취소 스택)만 받는다 |

NodeView(스키마는 `editor/extensions/base.ts`에만 등록): `htmlEmbedNode`(리프 `::html-embed{attachment height title}`), `chartContainerNode`(`:::chart{…}` + 안쪽 표), `diagramNode`(리프 `::diagram{attachment title w h}`). 속성 이름은 31 계약에서 확정.

DS 쪽: F-2의 토큰·`Modal size`만. 편집기·차트 컴포넌트는 DS로 올리지 않는다.

### G-2. 상태 머신
**HTML 업로드 → 확정 → 렌더**
```
idle ─(파일 선택/드롭)→ validating(클라이언트 확장자·크기 1차)
  ├─ 실패 → rejected(사유 문구) ─(블록 삭제)→ idle
  └→ uploading(진행률) ─ 실패 → uploadFailed ─(다시 시도)→ uploading
        └→ uploaded(임시 첨부 id, 메타: 번들·진입 파일·파일 수·스크립트 여부)
              └→ inserted(본문에 지시자, 미저장) ─(페이지 저장 → confirm)→ confirmed
                                                 └(저장 없이 이탈)→ 임시 첨부는 서버 정리 대상
렌더: mode=off → offNotice
      else → resolvingUrl ─ 403 → noPermission / 기타 실패 → error
              └→ loading(iframe onload 대기) ─ 시간 초과 15s ⚠️ → error
                   └→ ready ─(재마운트·새로고침 시 URL 만료)→ resolvingUrl(1회 자동)
```
**다이어그램**: `closed → editing(clean) ⇄ editing(dirty) → saving → saved(첨부 새 버전, 지시자 삽입 또는 유지) → closed`, `editing(dirty) ─(닫기)→ confirmDiscard → closed | editing`, `saving ─ 실패 → editing(dirty) + Toast`.
**차트**: 저장 상태 없음(본문 표가 정본). `parsing → ok | noData | noNumeric` → `ChartBlock` 분기.

### G-3. 레퍼런스 없음 / 확인필요 목록 (무음 누락 금지)
1. 참고 사이트 Confluence 차트 매크로·첨부 미리보기, draw.io, Notion은 **실측하지 않고 공개 지식으로 구성**했다 — 구현 착수 전 Chrome 실측으로 대조.
2. 툴바 상시 노출(Notion hover와 편차) — 접근성 근거.
3. 보안 배지(B-5)는 디자이너 제안.
4. off 상태 다운로드 버튼 숨김, 첨부 패널 "본문에 넣기"의 편집 화면 한정 — 기획 확인.
5. 다크에서 iframe 불투명 캔버스 동작 — 브라우저 실측.
6. 다이어그램 스냅샷 라이트·다크 두 장, 이미지 노드 data URI, 스냅샷 크기(`w`·`h`) — 30·31 계약.
7. 스크립트 포함 여부 필드(`hasScripts` 류) — 30 계약.
8. 차트 숫자 해석 규칙·원형 조각 수 상한 — 31 계약.
9. 차트 범주 팔레트 값 — `@atlaskit/tokens` 20.7.0 실측 후 DS 반영.
10. 768px 미만 편집기 처리, 블록 이동 단축키 존재 여부 — 기획·`editor/CLAUDE.md` 확인.
11. iframe 로딩 시간 초과 값(15초 제안).
