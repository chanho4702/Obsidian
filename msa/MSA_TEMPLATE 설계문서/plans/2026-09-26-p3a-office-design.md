# P3a T0 — AI 사무실 픽셀 디자인 스펙 (구성 명세)

2026-09-26 · 디자이너 산출물 · 상위 플랜 [[2026-09-26-agent-service-p3a-office]] (D-P3a-1~5) · 스펙 §8 [[2026-09-05-agent-service-design]]

**용도:** T2(사무실 캔버스·개인 오피스·팀 카드) 구현자가 이 문서만 보고 되묻지 않고 구현한다. T3(Run 목록·게이트 인박스)은 §1.2의 탭 구성과 §6의 상태 글리프만 공유한다.

**원칙 한 줄:** 도트는 전부 **오리지널**(이 문서의 매트릭스가 원본). 포켓몬·스타듀밸리 등 실제 게임의 에셋·캐릭터·팔레트를 참조·추출·모사하지 않는다 — 차용한 것은 "GBA 시대 탑다운 3/4 시점, 16px 도트, 1px 외곽선, 제한 팔레트"라는 장르 문법뿐이다.

미리보기(이 문서의 매트릭스로 렌더한 것, 말풍선·명패 자리는 빈 상자로 표시):

![[assets/2026-09-26-p3a-office/layout_light_0.png]]
![[assets/2026-09-26-p3a-office/layout_dark_1.png]]
![[assets/2026-09-26-p3a-office/roles.png]]

재렌더 스크립트: `assets/2026-09-26-p3a-office/sprites.py`(매트릭스 원본) + `layout.py`(배치 확인, Python+Pillow). 매트릭스를 고치면 이 문서 부록 A와 스크립트를 함께 고친다.

---

## 0. 핵심 결정 요약

| 항목 | 결정 |
|---|---|
| 렌더 방식 | **인라인 SVG**(매트릭스 → 색별 `<path>`) + 위에 겹친 **HTML 레이어**(명패·말풍선·클릭 버튼). `<canvas>` 안 씀 — 접근성·테스트(jsdom)·다크 전환이 CSS로 끝난다 |
| 그리드 | 도트 1개 = 아트 픽셀(ap). 타일 16×16ap. 방 기본 22×12 타일 = **352×192ap**. 화면 배율 k = 정수 2~4 → k=2일 때 타일 32×32 CSS px(플랜 D-P3a-3의 "32×32") |
| 팔레트 | 캔버스 전용 확장 패밀리 **`--office-*`**(라이트/다크 두 벌, `.ai-office` 스코프). 캔버스 밖 UI(요약 바·패널 본문·카드 본문)는 **DS 토큰만** |
| 캐릭터 | 6롤 = 공통 몸 + 롤별 **셔츠색 + 액세서리**(연필/베레모/헤드폰/비니/안전모/안경). 피부 3·머리 4 톤은 slug 해시로 고정 배정 |
| 폰트 | **갈무리11(Galmuri11, SIL OFL 1.1)** woff2 원본을 리포에 로컬 번들(CDN 금지), 캔버스 명패·말풍선에만. 패널·카드 본문은 DS sans |
| 상태 | 작업 중=책상 타이핑 / 대기열=책상 옆 서기+모래시계 / 승인 대기=앉아서 ❗ / 차단=엎드림+Zz+빨간 표식 / 유휴=휴게 구역 / 리뷰 run=책상 돋보기 |
| 텍스트 대안 | **팀 카드 뷰가 캔버스의 동등 대안**. 캔버스의 모든 클릭 대상도 상태를 담은 접근 이름을 가진다 |
| DS 확장 | **필수 없음**(근거 §9). 로컬 컴포넌트만 신설 |

---

## 1. 화면 레이아웃

### 1.1 진입점과 라우트

- **실측 차이(플랜 보정):** 플랜 D-P3a-2는 "프로젝트 사이드바 메뉴"라 적었지만 alm-front의 프로젝트 뷰 전환은 사이드바가 아니라 `ProjectLayout.tsx`의 **가로 뷰 탭(`VIEW_TABS`)**이다. 따라서 진입점은 **뷰 탭 맨 끝에 "AI 사무실" 탭**을 `useAiTeamActive()`가 true일 때만 붙인다(다른 탭처럼 텍스트 라벨만 — 탭은 값이 아니라 내비게이션이므로 아이콘+텍스트 규약 대상 아님). 사이드바 프로젝트 행의 ⋯ 메뉴에는 넣지 않는다.
- 라우트 파라미터도 실측 기준 `:key`가 아니라 **`/projects/:projectId/ai-office`**(기존 라우트가 전부 `:projectId`). 탭 활성 판정은 `pathname.split("/")[3] === "ai-office"`.
- 비활성 플랫폼에서 URL을 직접 치면: 탭 없음 + 페이지는 `EmptyState`("AI 팀이 아직 없습니다", 설명 "agent-service가 연결된 플랫폼에서만 쓸 수 있습니다", 액션 없음).

### 1.2 페이지 구조 (위→아래)

```
┌ ProjectLayout (브레드크럼 · 프로젝트 헤더 · 뷰 탭[… 보관함 | AI 사무실*]) ───────────────┐
│ .jira-content                                                                           │
│ ┌ .ai-office-head ───────────────────────────────────────────────────────────────────┐ │
│ │ [Tabs: 🏢 사무실 | ▦ 팀 카드]                      [실행 기록 →] [승인 인박스 (N) →] │ │
│ └────────────────────────────────────────────────────────────────────────────────────┘ │
│ ┌ .ai-office-summary (요약 바) ──────────────────────────────────────────────────────┐ │
│ │ 🪙 오늘 $1.24 │ 👛 이달 $18.40 / $50 │ ⌨ 작업 중 2 │ ⚠ 승인 대기 1 │ ⏻ 가동 중 │ 🕒 12초 전 [↻] │ │
│ └────────────────────────────────────────────────────────────────────────────────────┘ │
│ [Banner — 킬 스위치 ON / 갱신 실패 시에만]                                              │
│ ┌ .ai-office-body (grid) ─────────────────────────────┬ .ai-office-panel (380px) ──┐  │
│ │ .ai-office-stage (캔버스 프레임, 가로 스크롤 허용)   │ 개인 오피스 / 게시판        │  │
│ │   .ai-office-room (352k × Hk)                        │ (열렸을 때만)              │  │
│ └──────────────────────────────────────────────────────┴────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────────────────┘
```

**머리(.ai-office-head)** — `display:flex; justify-content:space-between; align-items:center; gap: var(--chanho-space-200)`.
- 좌: DS `Tabs`, 항목 2개. 라벨은 노드(아이콘 14px + 텍스트)이므로 `ariaLabel` 고정.
  - `{ value:"office", label:<><Building2 size={14} aria-hidden/> 사무실</>, ariaLabel:"사무실" }`
  - `{ value:"team", label:<><LayoutGrid size={14} aria-hidden/> 팀 카드</>, ariaLabel:"팀 카드" }`
  - 선택값은 URL 쿼리 `?view=team`(기본 office — 쿼리 없음). 새로고침·공유 유지.
  - 개인 오피스 패널은 두 탭 **공통**(탭 바깥 `.ai-office-body`에 둔다) — 팀 카드에서 연 패널이 탭 전환 후에도 유지된다.
- 우: T3 화면으로 가는 링크 2개(DS `Button variant="ghost" size="small"` + 아이콘). "실행 기록"(`History`), "승인 인박스"(`Inbox`) + pending 수가 1 이상이면 `Badge appearance="danger"`(숫자). 접근 이름 `"승인 인박스, 대기 1건"`.
  - **T3과 맞출 라우트 제안:** `/projects/:projectId/ai-office/runs`, `/ai-office/runs/:runId`, `/ai-office/gates`. 확정은 T3 몫 — 이 문서의 링크는 그 값을 따른다.

**요약 바(.ai-office-summary)** — 한 줄 가로 나열, 좁으면 줄바꿈(`flex-wrap:wrap`). 항목 사이 `gap: var(--chanho-space-300)`, 각 항목 = 아이콘 16px(`--chanho-color-text-subtle`) + 라벨(`font-size-75`, text-subtle) + 값(`font-size-200`, semibold, text-default). 배경 `--chanho-color-background-subtle`, `padding: var(--chanho-space-150) var(--chanho-space-200)`, `border-radius: var(--chanho-radius-medium)`. 캔버스 밖이므로 픽셀 스타일 없음.

| 순서 | 아이콘(lucide) | 라벨 | 값 | 비고 |
|---|---|---|---|---|
| 1 | `Coins` | 오늘 비용 | `$1.24` | USD 소수 2자리 |
| 2 | `Wallet` | 이달 비용 | `$18.40 / $50.00` | 상한 없으면 `$18.40` |
| 3 | `Keyboard` | 작업 중 | `2` | RUNNING 페르소나 수 |
| 4 | `CircleAlert` | 승인 대기 | `1` | 1 이상이면 값이 링크(게이트 인박스), 색 `--chanho-color-text-warning` |
| 5 | `Power` / `OctagonX` | 킬 스위치 | `Lozenge` success "가동 중" / danger "정지됨" | Lozenge 안에도 아이콘 |
| 6 | `Clock` | 마지막 갱신 | `12초 전` | `time.ts` 상대 표기. 30초 넘으면 text-warning. 옆에 `RefreshCw` 아이콘 버튼 `aria-label="지금 새로 고침"`(갱신 중엔 disabled + 아이콘 회전 — reduced-motion이면 회전 없음) |

**배너(조건부, DS `Banner`)** — 요약 바 아래. (prop은 `variant`: info/warning/danger — 실측)
- 킬 스위치 ON: `variant="danger"`(role=alert), "킬 스위치가 켜져 있어 모든 AI 작업이 멈췄습니다. 새 실행은 시작되지 않습니다."
- 폴링 실패(첫 로드 이후): `variant="warning"`, "사무실 상태를 새로 고치지 못했습니다. 마지막으로 받은 상태를 보여 주고 있습니다 (10초 뒤 다시 시도)", `action={{ label: "지금 다시 시도", onClick }}`. 복구되면 자동으로 사라진다.

### 1.3 캔버스 프레임과 배율

- `.ai-office-stage`: `border: 1px solid var(--chanho-color-border-default); border-radius: var(--chanho-radius-large); background: var(--office-void); padding: var(--chanho-space-200); overflow-x: auto; overflow-y: hidden;` — 방 바깥 여백은 `--office-void`(방 벽보다 한 단 어두운 색)로 칠해 "게임 화면" 액자 느낌.
- `.ai-office-room`: `position: relative; width: calc(var(--room-w) * var(--k) * 1px); height: calc(var(--room-h) * var(--k) * 1px); margin: 0 auto;` — 스테이지 안 가운데 정렬.
- **배율 k** = `clamp(2, floor(stage 내부 폭 / room-w), 4)` 정수. `ResizeObserver`로 스테이지 폭을 재고, 값이 바뀔 때만 `--k` 갱신. 내부 폭 < 2×room-w(704px)이면 k=2 고정 + 가로 스크롤(방을 줄이지 않는다 — 비정수 배율은 도트가 뭉개진다).
- 1280 기준 실측 산수: 1280 − 사이드바 240 − 콘텐츠 패딩 64 = **976px** → stage 내부 ≈ 942 → k=2(704×384). 1920에서는 k=3(1056×576) 또는 사이드바 접으면 k=4.
- SVG: `<svg viewBox="0 0 {room-w} {room-h}" width="100%" height="100%" shape-rendering="crispEdges" aria-hidden="true" focusable="false">`, `position:absolute; inset:0`.
- HTML 레이어: `position:absolute; inset:0`. 안의 요소 좌표는 전부 **아트 픽셀 × k**: `left: calc(var(--x) * var(--k) * 1px)` 식으로 인라인 스타일에 `--x`, `--y` 정수만 넣는다(px 하드코딩 없음).

### 1.4 방 배치 (아트 픽셀 좌표, 원점 = 방 왼쪽 위)

페르소나 ≤ 6명 기본 방 352×192. 7명부터는 아래 확장 공식이 정본(7~8명=352×208 — 초판의 "≤8명 192" 서술은 공식과 모순돼 정정, T2 리뷰 확인).

| 요소 | 좌표 (x, y) | 크기 | 비고 |
|---|---|---|---|
| 벽 | (0,0) | 352×32 | `WALL` 타일 22개 가로 반복. 아래 4ap가 걸레받이 |
| 창문 1·2 | (112,6), (176,6) | 32×16 | `WINDOW`. 다크에선 밤하늘+별 |
| **게시판** | **(258,4)** | 64×22 | `BOARD`. 휴게 구역 위 벽 — 1행 말풍선과 겹치지 않는 자리(검증함) |
| 커피 머신 | (328,12) | 16×20 | `COFFEE`, 장식 |
| 바닥 | (0,32)~ | 16×16 타일 | `(tx+ty)` 짝수=`FLOOR_A`, 홀수=`FLOOR_B` |
| 업무 구역 | x 0~255 | 셀 64×64 | 셀 = 책상 1세트. 한 줄 4셀 |
| 셀 원점 | x0 = 64·(i mod 4), y0 = 40 + 64·⌊i/4⌋ | | i = 페르소나 정렬 순서(§1.5) |
| 휴게 러그 | (266,50)–(345,145) | 80×96 | 외곽 1ap `ol` + 채움 `rug` + 안쪽 1ap 테두리 `rug2`(inset 3ap) |
| 소파 | (280,164) | 48×18 | `SOFA` |
| 화분 | (4,160), (242,156) | 12×18 | `PLANT` |
| 유휴 자리 | x ∈ {270, 294, 318}, y = 52 + 32·j | 서기 16×24 | 유휴 k번째 자리 = (270+24·(k mod 3), 52+32·⌊k/3⌋) |

**셀 내부(원점 x0,y0 기준)** — 그리는 순서대로:

| 레이어 | 에셋 | 위치 | 조건 |
|---|---|---|---|
| 1 | `CHAIR` | (x0+17, y0+6) | 항상(비어 있으면 빈 의자) |
| 2 | 앉은 아바타 16×16 (`AVATAR_STAND` 0~15행 / 차단 시 `AVATAR_SEAT_SLUMP`) | (x0+16, y0+0) | RUNNING·WAITING_APPROVAL·BLOCKED |
| 3 | `DESK` | (x0+4, y0+16) | 항상 — 아바타 14행 이하를 가린다 |
| 4 | `MONITOR_OFF` / `MONITOR_ON_A·B` | (x0+5, y0+6) | RUNNING이면 ON 2프레임, 그 외 OFF |
| 5 | `HAND` ×2 | 왼 (x0+19, y0+17), 오 (x0+27, y0+17) | RUNNING만. 프레임별 한쪽 y−1 |
| 6 | `MAGNIFIER` | (x0+32, y0+14) | 활성 run의 type = REVIEW |
| 7 | `RED_MARK` | (x0+36, y0+22) | BLOCKED |
| 8 | 서기 아바타 + 그림자 | (x0+44, y0+10) | QUEUED |
| 9 | `ALERT`(❗) | (x0+31, y0+0) | WAITING_APPROVAL |
| 9 | `ZZ` | (x0+30, y0+0) | BLOCKED |
| 9 | `HOURGLASS` | (x0+56, y0+2) | QUEUED |
| HTML | 명패 | 가운데 x0+24, 위 y0+33 | 항상 |
| HTML | 말풍선 | 상자 x0+2~x0+62, 아래끝 y0−1, 꼬리 x = 머리 중심(앉음 x0+24 / 서기 x0+52) | IDLE 제외 |

- 서기 아바타 그림자: 발밑 (ax+2, ay+22) 12×2ap 사각 `--office-shadow`(반투명). 앉은 아바타는 그림자 없음.
- **정렬·렌더 순서:** 바닥 → 러그 → 벽 → 벽 오브젝트 → 셀들(행 위→아래, 셀 안은 위 표 순서) → 유휴 아바타(발 y 오름차순) → 오버레이(9) → HTML 레이어.
- **방 크기 확장(9명 이상):** R = ⌈N/4⌉(책상 행), J = ⌈N/3⌉(유휴 자리 행). `room-h = roundUp16(max(192, 40 + 64·R + 16, 52 + 32·J + 52))`. 폭은 352 고정. 소파는 항상 `(280, room-h − 28)`, 왼쪽 화분 `(4, room-h − 32)`, 러그 높이 = `max(96, 32·J + 4)`.
- 비활성 페르소나(`active=false`)도 책상은 유지(명패 "· 비활성" 접미), 아바타는 어디에도 그리지 않는다.

### 1.5 페르소나 정렬(책상·유휴 자리·카드·탭 순서 공통)

롤 순서 PLANNER → DESIGNER → FRONTEND → BACKEND → OPS → REVIEWER, 같은 롤은 `id` 오름차순. **책상과 유휴 자리는 이 정렬의 인덱스로 고정** — 폴링마다 자리가 바뀌지 않는다(유휴 자리는 "유휴 중 몇 번째"가 아니라 페르소나 인덱스 i를 그대로 쓴다: 유휴 자리 k = i).

### 1.6 개인 오피스 패널 배치

- 폭 380px(레이아웃 상수 — 토큰 아님, transform/position 계열 예외로 허용), `.ai-office-body` 오른쪽.
- **도킹(밀어내기):** `.ai-office-body` 폭 ≥ 1100px → `grid-template-columns: minmax(0,1fr) 380px; gap: var(--chanho-space-300)`. 캔버스 배율이 다시 계산된다(k가 줄 수 있음).
- **오버레이:** 그보다 좁으면(1280 기본이 여기) 패널이 `.ai-office-body` 안에서 `position:absolute; top:0; right:0; bottom:0`로 캔버스 위에 뜬다. `box-shadow: var(--chanho-shadow-overlay)`, 배경 `--chanho-color-background-surface-overlay`. 캔버스는 리플로하지 않는다(배율 점프 없음). 패널에 가려지지 않은 캔버스 부분은 계속 클릭 가능 — 다른 아바타를 누르면 패널 내용만 바뀐다(**비모달**).
- 열림/닫힘 전이: `transform: translateX(100%) → 0`, `transition: transform var(--chanho-transition-slow)`.

---

## 2. 픽셀 스타일 가이드

### 2.1 그리드·배율

- 아트 픽셀(ap) 정수 좌표만 쓴다. 반 픽셀·회전·스케일 애니 금지(이동은 정수 ap 단위, §8).
- 타일 16×16ap, 캐릭터 16×24ap(서기) / 16×16ap(앉음, 책상 위로 보이는 부분), 가구는 16의 배수 폭 권장(책상 40은 예외 — 셀 64 안에 좌우 여백 4).
- 화면 배율은 정수 k(2~4)만. `transform: scale()`로 확대하지 않는다 — SVG viewBox + 컨테이너 크기로 확대한다(스크린리더·히트 영역이 실제 크기와 일치).

### 2.2 `image-rendering` / `shape-rendering` 적용 범위

- SVG 전부: `shape-rendering="crispEdges"`(속성) — 벡터 사각형 경계의 안티앨리어싱 제거. 좌표가 정수라 k 정수 배율에서 경계가 정확히 픽셀에 맞는다.
- `image-rendering: pixelated`: `.ai-office-room svg`, `.office-portrait svg`(패널·카드의 확대 초상)에만. 래스터를 쓰지 않으므로 사실상 안전장치다. **HTML 텍스트·DS 컴포넌트에는 적용하지 않는다.**
- 명패·말풍선 텍스트는 HTML(선명한 폰트 렌더) — 도트 폰트를 SVG로 그리지 않는다.

### 2.3 외곽선·음영·디더링 규칙

- **외곽선:** 모든 스프라이트 외곽 1ap `ol`(대각선도 계단식 1ap, 두 줄 두께 금지). 내부 구분선도 `ol`(팔·다리 사이, 책상 서랍).
- **광원:** 왼쪽 위. 음영(ramp 2단)은 오른쪽·아래 가장자리에, 하이라이트는 쓰지 않거나 1ap(눈빛·유리 반사)만.
- **디더링 금지.** 체커 디더는 k=2에서 모아레가 생기고 다크 전환 시 노이즈가 커진다 — 음영은 평면 2~3단 램프만.
- **안티앨리어싱 금지**(중간색 픽셀로 경계 부드럽게 하지 않음).
- 한 스프라이트 색 수 ≤ 8(외곽선 포함) — 제한 팔레트 감성 유지.

### 2.4 팔레트 — 확장 패밀리 `--office-*`

**공존 방법:** 캔버스(SVG + 명패·말풍선)와 픽셀 프레임(초상 액자·팀 카드 테두리)만 `--office-*`를 쓴다. 요약 바·탭·배너·패널 본문·카드 본문 텍스트는 `--chanho-*`만. hex는 **`ai-office.css`의 변수 정의 블록 한 곳에만** 존재하고, 규칙들은 전부 `var(--office-…)`로 참조한다(DS 규약의 "저장소가 정한 확장 패밀리" — wiki-front `--wiki-*`와 같은 지위).

```css
.ai-office { /* 라이트 = 낮 사무실 */
  --office-void:#8A9BA8; --office-ol:#2B2233; --office-hi:#FFF8E7;
  --office-floor1:#E8D9B0; --office-floorln:#CDB887;
  --office-wall1:#A9C3D1; --office-wall2:#8FAABB; --office-trim:#5E7689;
  --office-sky:#BFE6F2; --office-sky2:#9ED3E6;
  --office-wood1:#D3955E; --office-wood2:#B07442; --office-wood3:#80502C;
  --office-metal1:#CDD2DB; --office-metal2:#959CAD;
  --office-scroff:#3D4A5C; --office-scron:#7FE0C2; --office-scron2:#4FC4A4;
  --office-cork:#C9A06A; --office-cork2:#AD8450; --office-paper:#FFF8E7; --office-paper2:#E6DCC4;
  --office-leaf:#5DAA4E; --office-leaf2:#3E7D33; --office-pot:#C0694A;
  --office-fabric:#6F8FC9; --office-fabric2:#52709F; --office-rug:#E3A7A0; --office-rug2:#C98980;
  --office-shadow:#2B223333;
  --office-alert:#FFD84A; --office-alert2:#E0A91E; --office-red:#E0453A; --office-zz:#FFFFFF; --office-glass:#BFE6F2;
  --office-label-bg:#2B2233; --office-label-fg:#FFF8E7; --office-select:#FFD84A;
  --office-bubble-bg:#FFF8E7; --office-bubble-fg:#2B2233;
  --office-focus:#2B2233; --office-frame:#3A3145;
}
[data-theme="dark"] .ai-office { /* 다크 = 밤 사무실(조명 낮춤, 모니터 빛 강조) */
  --office-void:#0E0B14; --office-ol:#120E18; --office-hi:#F4F0E6;
  --office-floor1:#3A3450; --office-floorln:#2E2942;
  --office-wall1:#2C3A55; --office-wall2:#243049; --office-trim:#18203A;
  --office-sky:#1E2A5A; --office-sky2:#F4E9A8;
  --office-wood1:#8A5E3E; --office-wood2:#6B4630; --office-wood3:#4A2F20;
  --office-metal1:#8A90A0; --office-metal2:#5F6576;
  --office-scroff:#1C2433; --office-scron:#5CF2C8; --office-scron2:#2FBF98;
  --office-cork:#7E6444; --office-cork2:#66502F; --office-paper:#D9D2C0; --office-paper2:#B8B09B;
  --office-leaf:#3F7A38; --office-leaf2:#2A5626; --office-pot:#8A4A36;
  --office-fabric:#46608F; --office-fabric2:#34496D; --office-rug:#8F5E5A; --office-rug2:#744945;
  --office-shadow:#00000055;
  --office-alert:#FFD84A; --office-alert2:#E0A91E; --office-red:#FF5A4E; --office-zz:#F4F0E6; --office-glass:#8FB8CC;
  --office-label-bg:#120E18; --office-label-fg:#F4F0E6; --office-select:#FFD84A;
  --office-bubble-bg:#E9E4D6; --office-bubble-fg:#2B2233;
  --office-focus:#FFE066; --office-frame:#5B5270;
}
```

**캐릭터 팔레트(테마 무관 — 사람 색은 밤에도 같다):** 역시 `.ai-office`(또는 앱 루트 — 팀 카드·패널 초상도 쓰므로 `.ai-office`가 카드·패널을 감싸게 배치) 한 곳에 정의.

```css
.ai-office {
  --office-skin-a:#F2C9A0; --office-skin-a2:#D9A57B;
  --office-skin-b:#C98F62; --office-skin-b2:#A8714A;
  --office-skin-c:#8D5A3B; --office-skin-c2:#6E432A;
  --office-hair-0:#3B2A20; --office-hair-02:#24180F;
  --office-hair-1:#7A4E2A; --office-hair-12:#57361B;
  --office-hair-2:#D6A84A; --office-hair-22:#B08434;
  --office-hair-3:#2F3350; --office-hair-32:#1E2138;
  --office-pants:#3D4468; --office-pants2:#2B3150;
  --office-role-planner:#F0B43C;  --office-role-planner2:#C98A1E;  --office-acc-planner:#FFE08A;  --office-acc-planner2:#E0A91E;
  --office-role-designer:#D9589A; --office-role-designer2:#A83A72; --office-acc-designer:#7A3FB0; --office-acc-designer2:#5A2A86;
  --office-role-frontend:#3FB8B0; --office-role-frontend2:#23857F; --office-acc-frontend:#4A5468; --office-acc-frontend2:#2E3445;
  --office-role-backend:#5B6CD6;  --office-role-backend2:#3C49A3;  --office-acc-backend:#2F3A7A;  --office-acc-backend2:#222A5A;
  --office-role-ops:#5DAA4E;      --office-role-ops2:#3E7D33;      --office-acc-ops:#F08A3C;      --office-acc-ops2:#C2621E;
  --office-role-reviewer:#D64F4F; --office-role-reviewer2:#A33434; --office-acc-reviewer:#2B2233; --office-acc-reviewer2:#2B2233;
}
```

아바타 한 명의 `<g>`에 인라인 style로 **8개 슬롯 변수**만 꽂는다(색 hex가 아니라 위 변수 참조):
`style="--av-skin:var(--office-skin-b);--av-skin2:var(--office-skin-b2);--av-hair:var(--office-hair-0);--av-hair2:var(--office-hair-02);--av-shirt:var(--office-role-designer);--av-shirt2:var(--office-role-designer2);--av-acc:var(--office-acc-designer);--av-acc2:var(--office-acc-designer2)"`

**피부·머리 배정:** `h = fnv1a32(slug)`; `skin = ["a","b","c"][h % 3]`; `hair = (h >>> 2) % 4`. 결정적이라 새로고침해도 같은 사람. (롤 구분은 셔츠+액세서리가 하고, 피부·머리는 같은 롤이 여럿일 때 개인 구분용.)

### 2.5 매트릭스 문자 → 클래스

SVG는 색별로 하나의 `<path class="px-…">`. 클래스는 `fill: var(…)` 한 줄씩(SVG **속성**에는 var()를 못 쓰지만 CSS 클래스의 `fill`에는 된다 — `docs/areas/design-system.md` 함정과 구분).

| 문자 | 캐릭터 계열 (아바타·손) | 가구 계열 (책상·모니터·의자·소파) | 오버레이 계열 | 게시판 | 벽/창/바닥/화분/커피 |
|---|---|---|---|---|---|
| `K` | ol | ol | ol | ol | ol |
| `S`/`s` | --av-skin / --av-skin2 | — | — | — | — |
| `H`/`h` | --av-hair / --av-hair2 | — | `H`=hi(유리 반사) | — | — |
| `C`/`c` | --av-shirt / --av-shirt2 | — | — | — | — |
| `P`/`p` | pants / pants2 | — | — | paper / — | — |
| `A`/`a` | --av-acc / --av-acc2 | — | — | — | — |
| `G` | glass(안경 렌즈 — 현재 미사용) | scron | glass | — | 커피: scron |
| `g` | — | scron2 | — | — | — |
| `W`/`w` | — | wood1 / wood2 | — | — | 벽: `w`=wall1 · 커피: `W`=hi, `w`=paper2 |
| `x`/`y` | — | wood2 / wood3 | — | `x`=wood2 | — |
| `M`/`m` | — | metal2 / metal1 | `M`=wood2(모래시계 받침·돋보기 손잡이) | — | 창: `M`=hi · 커피: metal2/metal1 |
| `O` | — | scroff | — | — | 화분: pot |
| `F`/`f` | — | fabric / fabric2 | — | — | — |
| `Y`/`y` | — | — | alert / alert2 | `Y`=alert | — |
| `Z` | — | — | zz | — | — |
| `R` | — | — | red | red(압정) | 커피: red(전원등) |
| `B` | — | — | — | fabric(압정) | — |
| `c`/`d`/`q` | — | — | — | cork / cork2 / paper2 | 창: `k`=sky, `q`=sky2 |
| `L`/`l` | — | — | — | — | 화분: leaf / leaf2 · 바닥: `l`=floorln |
| `a`/`b` | — | — | — | — | 바닥: floor1 / floorln |
| `v`/`t` | — | — | — | — | 벽: wall2 / trim |
| `o` | — | — | — | — | 화분: wood3 |
| `.` | 투명 | 투명 | 투명 | 투명 | 투명 |

(같은 문자가 계열마다 다른 색 — 스프라이트마다 "계열"을 하나 지정하고 그 계열 표로 변환한다. `sprites.py`의 `env_color(ch, theme, family)` / `char_color`가 정본.)

### 2.6 매트릭스 → SVG 변환 규칙 (구현 계약)

1. 행마다 왼쪽→오른쪽으로 같은 문자 연속 구간(run)을 찾는다(`.` 제외).
2. 구간 하나 = `M{x} {y}h{n}v1h-{n}z`. 같은 문자의 구간을 한 `d`에 이어 붙인다.
3. 문자별 `<path class="px-{계열}-{문자}" d="…"/>`를 칠 순서(밝은 면 → 외곽선 `K` 마지막)로 출력.
4. 스프라이트는 `<g transform="translate(x y)">`로 배치(정수). 변환은 빌드 타임 상수(모듈 로드 시 1회 memo)로 — 폴링마다 다시 계산하지 않는다.
5. 액세서리 레이어는 몸 매트릭스 위에 **문자 단위 덮어쓰기**(레이어의 `.`은 아래 유지) 후 한 번에 변환한다.

완성 예 — FRONTEND 서기 프레임 A(부록 A 매트릭스를 위 규칙으로 변환한 결과, 그대로 붙여 넣어 쓸 수 있음):

```svg
<svg viewBox="0 0 16 24" width="16" height="24" shape-rendering="crispEdges" aria-hidden="true">
  <path class="px-P" d="M5 18h6v1h-6zM5 19h6v1h-6zM5 20h2v1h-2zM9 20h2v1h-2zM5 21h1v1h-1zM10 21h1v1h-1z"/>
  <path class="px-p" d="M6 21h1v1h-1zM9 21h1v1h-1z"/>
  <path class="px-C" d="M5 12h2v1h-2zM9 12h2v1h-2zM4 13h8v1h-8zM3 14h1v1h-1zM5 14h6v1h-6zM12 14h1v1h-1zM3 15h1v1h-1zM5 15h6v1h-6zM12 15h1v1h-1zM5 16h6v1h-6z"/>
  <path class="px-c" d="M3 16h1v1h-1zM12 16h1v1h-1zM5 17h6v1h-6z"/>
  <path class="px-S" d="M5 6h6v1h-6zM4 7h8v1h-8zM4 8h1v1h-1zM6 8h4v1h-4zM11 8h1v1h-1zM3 9h2v1h-2zM6 9h4v1h-4zM11 9h2v1h-2zM3 10h4v1h-4zM9 10h4v1h-4zM4 11h8v1h-8zM3 17h1v1h-1zM12 17h1v1h-1z"/>
  <path class="px-s" d="M7 10h2v1h-2zM7 12h2v1h-2z"/>
  <path class="px-H" d="M5 2h6v1h-6zM3 3h10v1h-10zM3 4h9v1h-9zM3 5h9v1h-9zM4 6h1v1h-1zM11 6h1v1h-1z"/>
  <path class="px-h" d="M12 4h1v1h-1zM12 5h1v1h-1z"/>
  <path class="px-A" d="M4 1h1v1h-1zM11 1h1v1h-1zM3 2h1v1h-1zM12 2h1v1h-1zM2 6h1v1h-1zM13 6h1v1h-1zM2 7h1v1h-1zM13 7h1v1h-1z"/>
  <path class="px-a" d="M5 1h6v1h-6zM2 8h1v1h-1zM13 8h1v1h-1z"/>
  <path class="px-K" d="M4 0h8v1h-8zM3 1h1v1h-1zM12 1h1v1h-1zM2 2h1v1h-1zM4 2h1v1h-1zM11 2h1v1h-1zM13 2h1v1h-1zM2 3h1v1h-1zM13 3h1v1h-1zM2 4h1v1h-1zM13 4h1v1h-1zM2 5h1v1h-1zM13 5h1v1h-1zM1 6h1v1h-1zM3 6h1v1h-1zM12 6h1v1h-1zM14 6h1v1h-1zM1 7h1v1h-1zM3 7h1v1h-1zM12 7h1v1h-1zM14 7h1v1h-1zM1 8h1v1h-1zM3 8h1v1h-1zM5 8h1v1h-1zM10 8h1v1h-1zM12 8h1v1h-1zM14 8h1v1h-1zM2 9h1v1h-1zM5 9h1v1h-1zM10 9h1v1h-1zM13 9h1v1h-1zM2 10h1v1h-1zM13 10h1v1h-1zM3 11h1v1h-1zM12 11h1v1h-1zM4 12h1v1h-1zM11 12h1v1h-1zM3 13h1v1h-1zM12 13h1v1h-1zM2 14h1v1h-1zM4 14h1v1h-1zM11 14h1v1h-1zM13 14h1v1h-1zM2 15h1v1h-1zM4 15h1v1h-1zM11 15h1v1h-1zM13 15h1v1h-1zM2 16h1v1h-1zM4 16h1v1h-1zM11 16h1v1h-1zM13 16h1v1h-1zM2 17h1v1h-1zM4 17h1v1h-1zM11 17h1v1h-1zM13 17h1v1h-1zM3 18h2v1h-2zM11 18h2v1h-2zM4 19h1v1h-1zM11 19h1v1h-1zM4 20h1v1h-1zM7 20h2v1h-2zM11 20h1v1h-1zM4 21h1v1h-1zM7 21h2v1h-2zM11 21h1v1h-1zM3 22h4v1h-4zM9 22h4v1h-4z"/>
</svg>
```

```css
.px-K{fill:var(--office-ol)} .px-S{fill:var(--av-skin)} .px-s{fill:var(--av-skin2)}
.px-H{fill:var(--av-hair)} .px-h{fill:var(--av-hair2)} .px-C{fill:var(--av-shirt)} .px-c{fill:var(--av-shirt2)}
.px-P{fill:var(--office-pants)} .px-p{fill:var(--office-pants2)} .px-A{fill:var(--av-acc)} .px-a{fill:var(--av-acc2)}
```

---

## 3. 에셋 목록과 도트 시안

매트릭스 원문은 **부록 A**(그대로 복사해 상수로 쓴다). 여기서는 목록·변형 규칙·프레임만.

### 3.1 아바타 (완성 시안 — 6롤 전부)

| 롤 | 한국어 라벨 | 셔츠(C/c) | 액세서리 레이어 | lucide 롤 아이콘(패널·카드) |
|---|---|---|---|---|
| PLANNER | 기획 | 호박색 | 머리 올림(번) + 오른쪽 귀 뒤 연필 | `ClipboardList` |
| DESIGNER | 디자인 | 자홍 | 보라 베레모 | `Palette` |
| FRONTEND | 프론트엔드 | 청록 | 헤드폰(머리띠+이어컵) | `AppWindow` |
| BACKEND | 백엔드 | 남색 | 니트 비니(방울) | `Server` |
| OPS | 운영 | 초록 | 주황 안전모(챙) | `HardHat` |
| REVIEWER | 리뷰 | 진홍 | 뿔테 안경 | `SearchCheck` |

- 롤 구분은 **실루엣(액세서리) + 셔츠색** 두 겹 — 색각 이상이어도 모자 모양으로 구분된다. 캔버스 밖에서는 항상 롤 아이콘 + 텍스트 라벨을 같이 쓴다(색만으로 롤을 말하지 않는다).
- 페르소나 `emoji` 필드는 캔버스에 그리지 않는다(시스템 이모지는 도트와 섞이면 해상도·스타일이 튄다). 패널 헤더·팀 카드 이름 앞에 `aria-hidden` 텍스트로만 쓴다.

**프레임 정의**

| 프레임 | 매트릭스 | 쓰는 상태 |
|---|---|---|
| 서기 A | `AVATAR_STAND` | QUEUED, IDLE |
| 서기 B(숨쉬기) | 서기 A의 0~16행을 1ap 아래로(맨 위에 빈 행 삽입, 17행 버림), 18~23행(다리)은 그대로 | QUEUED, IDLE |
| 앉음 | `AVATAR_STAND` 0~15행 | RUNNING, WAITING_APPROVAL |
| 앉음-타이핑 A/B | 앉음 + `HAND` 두 개, A=왼손 y−1, B=오른손 y−1. 모니터 `MONITOR_ON_A`/`_B`와 동기 | RUNNING |
| 엎드림 | `AVATAR_SEAT_SLUMP` (머리 1ap 아래, 눈 감은 가로선) | BLOCKED |

액세서리 레이어는 모든 프레임에 같은 오프셋으로 덮는다(서기 B·엎드림은 레이어도 1ap 아래로 — 머리와 같이 움직이게).

### 3.2 책상 세트 (완성 시안)

`DESK`(40×16, 윗면 0~5행·키보드 14~26열 2~3행·앞판 서랍), `MONITOR_OFF`/`MONITOR_ON_A`/`MONITOR_ON_B`(12×14, 화면이 보는 사람 쪽 3/4 시점 — 책상 왼쪽 끝이라 얼굴을 가리지 않음), `CHAIR`(14×12, 등받이), `HAND`(4×3).

### 3.3 상태 오버레이 (완성 시안)

| 에셋 | 크기 | 의미 | 색 |
|---|---|---|---|
| `ALERT` ❗ | 8×11 | 승인 대기 | alert/alert2 + ol |
| `ZZ` | 12×12 | 차단(잠든 듯 멈춤) | zz + ol |
| `HOURGLASS` | 7×9 | 대기열 | alert + wood2 받침 |
| `MAGNIFIER` | 9×9 | 리뷰 run | glass + hi 반사 + wood2 손잡이 |
| `RED_MARK` | 7×7 | 차단 표식(책상 앞판) | red + ol |
| 말풍선 | HTML | 이슈키·최근 활동 | §4.2 |

유니코드 이모지 ❗💤를 쓰지 않는다 — 전부 위 도트 에셋(플랫폼마다 이모지 모양이 달라 "오리지널 도트" 원칙이 깨진다).

### 3.4 환경 (시안 + 변형 규칙)

- `FLOOR_A`/`FLOOR_B`(16×16 나무 판자, 이음매 위치만 다름) — 체커 배치로 반복감 제거.
- `WALL`(16×32, 벽+걸레받이), `WINDOW`(32×16 — 다크에선 `sky`가 밤색, `sky2`가 별).
- `BOARD`(64×22 코르크 + 종이 3장 + 포스트잇, 압정 3색).
- `PLANT`(12×18), `SOFA`(48×18), `COFFEE`(16×20).
- 러그는 매트릭스 대신 사각형 3개(§1.4) — 크기가 인원에 따라 늘기 때문.
- **추가 에셋 변형 규칙**(후속에 오브젝트를 늘릴 때): 16의 배수 폭, 1ap ol 외곽, 가구는 `wood`/`metal`/`fabric` 램프만, 새 색이 필요하면 `--office-*`에 라이트·다크 두 값을 함께 추가.

---

## 4. 상태 표현 (D-P3a-4 시각화)

### 4.1 상태 → 장면

"상태"는 페르소나의 **현재 활성 run**(없으면 IDLE)에서 파생. 활성 = QUEUED·RUNNING·WAITING_APPROVAL·BLOCKED. DONE·FAILED·CANCELLED은 종결이라 IDLE로 본다.

| 상태 | 아바타 위치 | 프레임·루프 | 오버레이 | 모니터 | 말풍선 1행 / 2행 | 명패 | 상태 글리프(캔버스 밖) |
|---|---|---|---|---|---|---|---|
| RUNNING | 자기 책상에 앉음 | 타이핑 A/B | (REVIEW면 책상 돋보기) | ON A/B | `ALM-123` / 최근 활동 12자 | 이름 | `Keyboard` "작업 중", Lozenge info |
| QUEUED | 자기 책상 **옆** 서기 (x0+44) | 숨쉬기 A/B | ⌛ | OFF | `대기열 · ALM-123` / — | 이름 | `Hourglass` "대기열", neutral |
| WAITING_APPROVAL | 자기 책상에 앉음(손 내림) | 정지(앉음) | ❗ 통통 | OFF | `승인 대기 · ALM-123` / 최근 활동 | 이름 | `CircleAlert` "승인 대기", warning |
| BLOCKED | 자기 책상에 엎드림 | 정지(엎드림) | Zz 둥실 + 책상 빨간 표식 | OFF | `차단됨 · ALM-123` / — | 이름 | `Ban` "차단됨", danger |
| IDLE | 휴게 구역 자기 자리 | 숨쉬기 A/B | 없음 | OFF, 의자 빔 | (말풍선 없음) | 이름 | `Coffee` "휴식 중", neutral |
| 비활성 | 없음 | — | — | OFF | 없음 | `이름 · 비활성` | `PowerOff` "비활성", neutral |

- 이슈키가 없는 run: 1행 `작업 중`/`대기열`/… 만.
- "최근 활동" = D-P3a-1의 감사 요약(5분 이내일 때만 옴). 없으면 2행 생략(1행짜리 말풍선).
- REVIEW run은 1행 앞에 "리뷰" 접두 없이 돋보기로만 구분하지 않는다 — **1행을 `리뷰 · ALM-123`**으로(텍스트 병행).

### 4.2 말풍선 명세 (HTML)

- 요소: `<div class="office-bubble" style="--x:{x0+2};--y:{y0-1};--tail:{꼬리x − (x0+2)}" aria-hidden="true">` — 정보는 아바타 버튼의 접근 이름이 가지므로 말풍선은 숨김.
- 상자: `position:absolute; left: calc(var(--x)*var(--k)*1px); bottom: calc((var(--room-h) − var(--y)) * var(--k) * 1px + 6px);` 폭 `max-width: calc(60 * var(--k) * 1px)`, `width:max-content`, 셀 밖으로 절대 안 나감(검증: 셀 64ap 안에 60ap).
- 스타일: `background: var(--office-bubble-bg); color: var(--office-bubble-fg); border: 2px solid var(--office-ol); border-radius: 0; padding: 2px 6px; font: 12px/16px "Galmuri11", var(--chanho-font-family-sans);` 모서리는 `clip-path`로 2px 계단 노치(픽셀 둥근 모서리).
  - 12px/16px, 2px 두께는 **도트 폰트 고유 크기에 묶인 값**이라 토큰이 아닌 상수로 둔다(갈무리11은 12px의 정수배에서만 선명) — §7.
- 꼬리: `::after` 6×4px 계단 삼각형(ol 채움), `left: calc(var(--tail)*var(--k)*1px − 3px)`.
- 텍스트: 1행·2행 각각 `white-space:nowrap; overflow:hidden; text-overflow:ellipsis`. **(T4 정정)** 2행의 코드 선(先)절단(12 그래핌+"…")은 폐기 — CSS 말줄임과 겹쳐 이중 "……"이 되는 실결함(캡처 검증). CSS 말줄임 한 번만 쓴다. 1행은 접두(줄어듦)와 이슈키(안 줄어듦)를 분리해 좁은 폭에서 이슈키를 보존한다. 서버 가림 표지("… 생략)")로 끝나는 2행은 도구 한글 라벨로 치환한다(officeModel.bubbleActivity).
- 대비: 라이트 14.4:1, 다크 12.0:1(계산값, §10).

### 4.3 명패 (HTML)

`<span class="office-nameplate">` 가운데 정렬 at (x0+24, y0+33). `background: var(--office-label-bg); color: var(--office-label-fg); font: 12px/16px "Galmuri11", sans; padding: 0 4px; max-width: calc(56*var(--k)*1px); ellipsis`. 대비 라이트 14.4:1 / 다크 16.8:1. 선택된 페르소나(패널 열림)는 `background: var(--office-select); color: var(--office-ol)`(13:1 이상). 명패 자체는 `aria-hidden` — 이름은 버튼이 가진다.

### 4.4 클릭 어포던스 (HTML 히트 버튼)

- 페르소나마다 `<button type="button" class="office-hit">` 하나. 영역:
  - 앉음/빈 책상: 셀의 (x0+4, y0−1)~(x0+44, y0+41) — 아바타+책상+명패. 유휴·대기열로 자리를 떠나도 **책상 버튼은 그 페르소나를 가리킨다**.
  - 서기(QUEUED·IDLE): 아바타 (ax−2, ay)~(ax+18, ay+24). 이 경우 책상 버튼과 아바타 버튼이 둘 다 같은 페르소나를 연다 → **탭 순서 중복 방지를 위해 버튼은 하나만**: 현재 아바타가 있는 쪽이 `<button>`, 다른 쪽(빈 책상)은 `aria-hidden`인 포인터 전용 `<div role="presentation">` 클릭 영역.
  - k=2에서 최소 40×48 CSS px — WCAG 2.5.8(24×24) 충족.
- 상태: hover → `cursor:pointer`, 명패 배경 `--office-select` 미리보기 없이 **밑줄 1px**(명패 텍스트) + 아바타 1ap 들림(`translateY(calc(-1*var(--k)*1px))`, reduced-motion에선 들림 없음). active → 들림 해제. focus-visible → `outline: 2px solid var(--office-focus); outline-offset: 2px;`(라이트 ol / 다크 노랑 — 대비 §10). 선택됨 → 명패 `--office-select` + `aria-expanded="true"`.
- 접근 이름: `"{이름}, {롤 라벨}, {상태 라벨}[, 이슈 {키}][, 최근 활동: {요약 원문}] — 개인 오피스 열기"`. 요약은 말줄임 전 원문.
- ❗는 별도 링크: `<a class="office-hit-alert" href="…/ai-office/gates?persona={id}">`, ALERT 에셋 영역(8×11ap를 사방 2ap 확장), 접근 이름 `"{이름}의 승인 대기 — 승인 인박스 열기"`. 탭 순서는 해당 아바타 버튼 바로 다음.
- 게시판: `<button class="office-hit-board">` (258,4)~(322,26), 접근 이름 `"게시판 — 최근 작업 보고서 {n}건"`. 오늘 새 보고서가 있으면 게시판 오른쪽 위 모서리에 DS `Badge appearance="brand"`(숫자, HTML 레이어). 클릭 → 패널이 "게시판" 모드로 열린다(§5.5).

---

## 5. 개인 오피스 패널 (AGP-40)

### 5.1 구조

`<aside id="ai-office-panel" class="ai-office-panel" aria-labelledby="ai-office-panel-title">` — **비모달 영역**(dialog 아님: 캔버스와 동시에 조작). 내부 스크롤 `overflow-y:auto`, `padding: var(--chanho-space-300)`, 섹션 사이 `gap: var(--chanho-space-300)`, 배경 `--chanho-color-background-surface`(도킹) / `surface-overlay`(오버레이), 왼쪽 경계 `1px solid var(--chanho-color-border-default)`.

```
┌──────────────────────────────────────┐
│ ▓▓ 픽셀 헤더 띠 (8px, --office-frame) ▓│
│ ┌────────┐  🛠 백엔드봇           [X] │
│ │ 초상   │  [Server] 백엔드            │
│ │ 16×16  │  [⌨ 작업 중] (Lozenge)      │
│ │  ×4    │                             │
│ └────────┘                             │
│ ── 현재 작업 ───────────────────────── │
│ 이슈  ALM-123 (링크)                   │
│ 종류  작업 · 자동   시도  2회           │
│ 시작  14분 전 (14:03)   모델 claude-…  │
│ [실행 상세 →]                          │
│  ● 14:17  update_issue  설명 보완      │
│  │ 14:12  create_pr     PR #41 생성    │
│  ● 14:05  read_issue    ALM-123 읽음   │
│ ── 오늘 한 일 (12) ─────────────────── │
│ 14:17 update_issue · 설명 보완 …       │
│ …                                      │
│ ── 최근 실행 ───────────────────────── │
│ [✓ 완료] ALM-120 · 작업 · 어제 18:02 → │
│ …                                      │
└──────────────────────────────────────┘
```

### 5.2 헤더 (픽셀 프레임 + DS 혼용)

- 위 8px 띠: `background: var(--office-frame)` + 아래 2px `--office-ol` — 캔버스 세계에서 왔다는 표시. (장식, aria 없음)
- 초상 `.office-portrait`: 72×72 CSS 상자, `border: 4px solid var(--office-ol); box-shadow: inset 0 0 0 2px var(--office-hi); background: var(--office-floor1)`, 안에 아바타 서기 A **0~15행(머리·어깨)** 16×16을 ×4 = 64×64 SVG. 상태 루프 없음(정지 초상). 롤 액세서리 포함.
- 이름: `<h2 id="ai-office-panel-title" tabIndex={-1}>` `font-size-400`, semibold, DS sans. 앞에 `emoji`(`aria-hidden`).
- 롤: `AgentRoleGlyph` 14px + 텍스트, `font-size-75`, text-subtle.
- 상태: `AgentStatusLozenge`(Lozenge 안에 아이콘 12px + 라벨, §6.2 매핑).
- 닫기: DS `Button variant="ghost" size="small" aria-label="개인 오피스 닫기"` + `X` 16px. 오른쪽 위.

**혼용 규칙:** 픽셀 요소는 헤더 띠·초상 액자 두 가지뿐. 제목·본문·목록·버튼·배너는 전부 DS(도트 폰트 X, 각진 테두리 X) — 긴 한국어 글을 도트 폰트로 읽히지 않는다(가독성, D-P3a-3).

### 5.3 섹션

모든 섹션 제목 `<h3>` `font-size-200` semibold + 오른쪽에 개수(text-subtle). 시간 표기는 `components/time.ts`만.

**현재 작업** (활성 run이 있을 때)
- `<dl>` 2열 그리드(`grid-template-columns: max-content 1fr; gap: var(--chanho-space-75) var(--chanho-space-200)`): 이슈(키 = `?issue=KEY` 여는 링크 — alm 전역 이슈 모달 관례), 종류(`작업`/`리뷰` + ` · 자동`/` · 수동` ← trigger SCHEDULER/USER), 상태 글리프, 시작(상대 + 절대 `title`), 시도(`{attempt}회`), 모델(mono, `font-family-mono`).
- WAITING_APPROVAL: `Banner variant="warning"` "사람의 승인을 기다리고 있습니다." + `action={{ label: "승인 인박스 열기", onClick }}`.
- BLOCKED: `Banner variant="danger"` "차단됨 — 다음 조치가 필요합니다." (+ 사유 필드가 오면 그 문장).
- 버튼 `Button variant="secondary" size="small"`: `History` 14px 아이콘 + "실행 상세" — T3 run 상세 라우트로 이동.
- **run 타임라인:** 그 run의 오늘 감사 항목(최신 위). 세로 레일 `border-left: 2px solid var(--chanho-color-border-default)`, 항목마다 8px 점(`radius-full`, 최신 1개만 `--chanho-color-background-brand`, 나머지 `--chanho-color-border-default`), 시간 `HH:mm`(mono, `font-size-75`, text-subtle) · 도구명(mono) · 요약(text-default, 2줄 말줄임). 최대 10개 + "더 보기"(같은 자리에서 펼침, 버튼 텍스트 "{n}개 더 보기").
- 활성 run 없음: 한 줄 "지금 진행 중인 작업이 없습니다" (text-subtle) — 섹션은 남긴다(구조가 상태마다 바뀌지 않게).

**오늘 한 일** — 오늘 감사 로그(최대 50). 행: `HH:mm` · `Wrench` 12px + 도구명(mono) · 요약(1줄 말줄임, 전체는 `title`). 이슈키가 요약에 있으면 링크화하지 않는다(MVP). 비면 "오늘 기록된 활동이 없습니다".

**최근 실행** — 최근 run 20. `<ul>` 행 = 링크 한 개(행 전체, T3 run 상세): `AgentRunStatusGlyph`(아이콘+텍스트: 완료 `CircleCheck`… T3와 공유 — §6.2) · 이슈키 · 종류 · 시작 시각 · 소요. hover `--chanho-color-background-neutral-hovered`. 비면 "아직 실행 기록이 없습니다".

### 5.4 상태·포커스

- 로딩(첫 조회): 섹션 자리에 DS `Spinner size="medium" label="불러오는 중"` 하나. 헤더는 office 데이터로 즉시 그린다(이름·롤·상태는 이미 있음).
- 오류: `<p role="alert">` "개인 오피스를 불러오지 못했습니다" + `Button variant="secondary" size="small"` "다시 시도". 헤더는 유지.
- 열려 있는 동안 activity도 10초 폴링(같은 타이머에 묶어 두 요청을 같이 보낸다).
- **포커스:** 열림 → `h2`(tabIndex −1)로 이동. `Esc` 또는 닫기 → 패널을 연 요소(아바타 버튼/카드 버튼/게시판)로 복귀. 다른 아바타 클릭으로 내용이 바뀌면 다시 `h2`로. 포커스 트랩 없음(비모달).
- 아바타 버튼은 `aria-controls="ai-office-panel"` + `aria-expanded`.

### 5.5 게시판 모드

게시판 클릭 시 같은 패널에 다른 내용: 헤더 초상 자리에 `BOARD`의 가운데 32×22 크롭 ×2, 제목 "게시판", 부제 "최근 작업 보고서". 목록 = 최근 종결 run N(office 응답의 "최근 종결 run"): 상태 글리프 · 페르소나 이름(롤 아이콘) · 이슈키 · 종결 시각 · 산출물 링크(PR `GitPullRequest`, 문서 `FileText` — 있을 때만). 비면 "아직 게시된 보고서가 없습니다". AGP-41(회고 run 자동 게시)은 이번 웨이브 밖 — 그때 이 목록 맨 위에 "일일 보고" 항목이 붙는다(후속).

---

## 6. 팀 카드 (AGP-11 — 캔버스의 텍스트 동등 대안)

### 6.1 카드 그리드

- `.ai-team-grid { display:grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: var(--chanho-space-200); }`, 순서 §1.5.
- 카드는 DS `Card` 대신 자체 타일 마크업(`design-system.md` 함정 9 — Card에 grid 덮어쓰기 금지): `<article class="ai-team-card" aria-labelledby="card-{id}-name">`.
- 카드 프레임(픽셀): `background: var(--chanho-color-background-surface-raised); border: 2px solid var(--office-frame); border-radius: 0; clip-path: 2px 계단 노치; padding: var(--chanho-space-200);` 위 4px 롤 색 띠(`--office-role-*`, 장식 — 롤은 텍스트로도 표기).

```
┌▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀┐  ← 4px 롤 색 띠
│ ┌──────┐ 🛠 백엔드봇          │
│ │초상  │ [Server] 백엔드      │
│ │16×16 │                      │
│ │ ×3   │ [⌨ 작업 중]          │
│ └──────┘                      │
│ [FileText] ALM-123            │
│ 코드 수정 중 — update_issue…  │
│ [Coins] 오늘 $0.42 · [Clock] 14분 전 │
│              [개인 오피스]    │
└───────────────────────────────┘
```

- 초상: 48×48(16×16 머리·어깨 ×3), 액자 `border: 2px solid var(--office-ol); background: var(--office-floor1)`. 상태 루프 없음.
- 이름 `<h3 id="card-{id}-name">` `font-size-200` semibold(emoji 앞 `aria-hidden`), 롤 = 아이콘+텍스트 `font-size-75` text-subtle.
- 상태: `AgentStatusLozenge`.
- 현재 이슈: `FileText` 14px + 이슈키 링크(`?issue=`) / 없으면 text-subtle "진행 중인 작업 없음". 아래 최근 활동 1줄 말줄임(`title`에 원문) — 5분 이내일 때만.
- 메타 줄: `Coins` "오늘 $0.42" · `Clock` 활성 run 시작 상대 시각(없으면 마지막 종결 시각 "마지막 작업 어제").
- 액션: `Button variant="secondary" size="small"` "개인 오피스" — 접근 이름 `"{이름} 개인 오피스 열기"`, `aria-controls`/`aria-expanded`. 카드 전체를 버튼으로 만들지 않는다(안에 이슈 링크가 있어 버튼-안-링크가 된다).
- WAITING_APPROVAL 카드는 액션 옆에 `Button variant="ghost" size="small"` "승인 인박스"(`Inbox`).

**(T2 리뷰 반영 정정)** 카드에는 현재 run의 **종류(TASK/REVIEW)**도 텍스트로 노출한다 — 캔버스의 돋보기·"리뷰 ·" 접두와 등가가 되도록, 이슈키 옆에 AgentRunStatusGlyph와 함께 종류 표기(예: "리뷰 · AGP-12"). 카드가 캔버스의 완전한 텍스트 대안이라는 §6 전제의 필수 조건.

### 6.2 값 글리프 (아이콘 + 텍스트 규약 — 텍스트만 금지)

새 로컬 컴포넌트 2개(기존 `StatusGlyph` 계약과 같은 `variant="auto"|"icon"`, auto의 접근 이름 접두어 `"AI 상태: "` / `"실행 상태: "`). Select 옵션·체크박스 라벨 안에선 `variant="icon"`.

**AgentStatusGlyph / Lozenge** (페르소나 상태 — 캔버스·카드·패널 공통)

| 상태 | 아이콘 | 텍스트 | Lozenge appearance |
|---|---|---|---|
| RUNNING | `Keyboard` | 작업 중 | info |
| QUEUED | `Hourglass` | 대기열 | neutral |
| WAITING_APPROVAL | `CircleAlert` | 승인 대기 | warning |
| BLOCKED | `Ban` | 차단됨 | danger |
| IDLE | `Coffee` | 휴식 중 | neutral |
| 비활성 | `PowerOff` | 비활성 | neutral |

**AgentRunStatusGlyph** (run 상태 — 패널 최근 실행·게시판, **T3 Run 목록과 공유**)

| RunStatus | 아이콘 | 텍스트 | appearance |
|---|---|---|---|
| QUEUED | `Hourglass` | 대기열 | neutral |
| RUNNING | `Keyboard` | 실행 중 | info |
| WAITING_APPROVAL | `CircleAlert` | 승인 대기 | warning |
| BLOCKED | `Ban` | 차단됨 | danger |
| DONE | `CircleCheck` | 완료 | success |
| FAILED | `TriangleAlert` | 실패 | danger |
| CANCELLED | `CircleSlash` | 취소됨 | neutral |

(표의 아이콘은 전부 alm-front 설치본 `lucide-react`에서 export 존재를 확인했다.)

**AgentRoleGlyph** — §3.1 표의 아이콘 + 한국어 라벨.

### 6.3 상태별

- 로딩(첫 조회): 카드 자리 스켈레톤 없이 가운데 `Spinner size="large" label="AI 팀을 불러오는 중"` — 캔버스와 같은 규칙(§8.4).
- 빈(페르소나 0): `EmptyState` "AI 팀이 아직 없습니다".
- 오류: 캔버스와 같은 배너 규칙(마지막 데이터 유지).

---

## 7. 폰트

### 7.1 결정: 갈무리11 (Galmuri11) — 로컬 번들

| 후보 | 라이선스 | 판정 |
|---|---|---|
| **갈무리(Galmuri11)** — quiple(이민서) | **SIL OFL 1.1**. 번들 `LICENSE.txt` 실측: "Copyright (c) 2019–2025 Lee Minseo … licensed under the SIL Open Font License, Version 1.1", **예약 글꼴 이름(RFN) 선언 없음** | **채택.** 12px 격자 도트 한글, KS X 1001 완성형 초과 커버(Galmuri11은 한글 음절 영역 포함), woff2 제공, npm `galmuri@2.40.3`(OFL-1.1 표기) |
| Neo둥근모 — Dalgona | SIL OFL 1.1 | 대안(합격). 16px 격자라 k 정수배 크기와 맞추기 불리, 갈무리가 더 작은 크기에서 선명 |
| 둥근모꼴+Fixedsys 원본 | 퍼블릭 도메인으로 알려짐 | 제외. 웹에 도는 변환본들의 출처·변형 이력이 제각각이라 "확인된 라이선스" 기준을 못 넘음 |

### 7.2 번들 방법 (CDN 불가 전제)

- `galmuri` 패키지(68MB, bdf/ttf 포함)를 의존성으로 넣지 않는다. 대신 **`Galmuri11.woff2`(504,736 B) 원본 파일 하나와 `LICENSE.txt`(OFL 전문)**를 `alm-front/src/features/alm/office/fonts/`에 복사해 커밋한다(버전 2.40.3 명시 README 한 줄). OFL은 재배포 시 저작권 표시·라이선스 동봉을 요구 — `LICENSE.txt`를 같은 폴더에 둔다.
- **서브셋·수정 금지**(원본 그대로) — 수정본은 OFL상 파생물이 되어 이름·고지 관리가 늘어난다. 용량은 아래 지연 로딩으로 감당.
- `ai-office.css`(사무실 라우트의 lazy 청크에서만 import):
  ```css
  @font-face {
    font-family: "Galmuri11";
    src: url("./fonts/Galmuri11.woff2") format("woff2");
    font-display: swap;
  }
  ```
  브라우저는 이 글꼴을 쓰는 텍스트가 화면에 있을 때만 받는다 → 사무실 화면을 열 때 1회 약 0.5MB, 이후 캐시.
- 적용 범위: `.office-nameplate`, `.office-bubble`만. `font-family: "Galmuri11", var(--chanho-font-family-sans)`. 크기는 **12px(또는 24px)만** — 다른 크기는 도트가 뭉개진다. `-webkit-font-smoothing: none`은 쓰지 않는다(macOS에서 무효, 효과 불균일).
- **폴백 정본:** 폰트 로드 실패·지연 시 DS sans로 그대로 읽힌다(`swap`) — 레이아웃은 명패·말풍선 폭이 max-width로 묶여 있어 깨지지 않는다. 픽셀 느낌은 액자·외곽선이 유지.
- 제3자 고지: alm-front에 `THIRD_PARTY_NOTICES`류 문서가 있으면 한 줄 추가(없으면 폰트 폴더의 LICENSE.txt로 충족).

---

## 8. 모션

### 8.1 루프 애니 (CSS만, JS 타이머 없음)

프레임은 SVG 안에 `<g class="f-a">`/`<g class="f-b">` 두 벌을 겹쳐 두고 CSS로 번갈아 보인다(`steps` — 중간값 없음).

```css
@keyframes office-2f { 0%,49.99% { opacity:1 } 50%,100% { opacity:0 } }
.office-loop .f-a { animation: office-2f var(--loop) steps(1,end) infinite; animation-delay: var(--phase); }
.office-loop .f-b { animation: office-2f var(--loop) steps(1,end) infinite reverse; animation-delay: var(--phase); }
```

| 루프 | 대상 | `--loop` | 비고 |
|---|---|---|---|
| 타이핑 | 손 2개 + 모니터 화면 | **600ms**(프레임당 300ms) | 사람 타자 리듬, 너무 빠르면 불안해 보임 |
| 숨쉬기 | 서기 아바타(몸+액세서리) | 1200ms | |
| ❗ 통통 | ALERT (프레임 B = y−1) | 800ms | |
| Zz 둥실 | ZZ (프레임 B = y−1) | 1400ms | |
| ⌛ | HOURGLASS (프레임 B = y−1) | 1000ms | |

- `--phase` = `-(i × 170ms)` — 페르소나 인덱스로 위상을 흩어 전원이 동시에 까딱이지 않게.
- 루프 CSS 변수(600ms 등)는 이 기능 전용 상수(모션 토큰 `--chanho-transition-*`는 UI 전이용 100~250ms뿐).

### 8.2 폴링 전이 (10초 간격에서 어색하지 않게)

- React key = 페르소나 id. 폴링 결과로 **요소를 다시 마운트하지 않는다** — 루프 애니가 매 10초 리셋되어 튀는 것을 막는다(상태 클래스만 교체).
- **자리 이동**(책상 ↔ 휴게 ↔ 책상 옆): 아바타 `<g>`의 `transform: translate(x y)`를 CSS `transition: transform 640ms steps(8, end)` — 8계단으로 끊어 움직여 도트 게임의 걸음 느낌. 이동 중에는 서기 프레임(숨쉬기 루프)으로 표시, 도착 후 상태 프레임으로 교체. 이동 경로는 직선(길찾기 없음, 가구 위를 지나가도 허용 — 640ms라 눈에 거슬리지 않음).
- 오버레이(❗·Zz·⌛·돋보기·빨간 표식) 등장/퇴장: `opacity` `var(--chanho-transition-base)`.
- 말풍선 내용 변경: 교체 즉시(텍스트 크로스페이드 안 함 — 10초마다 깜빡이는 게 더 산만), 새로 생길 때만 `opacity` 0→1 `var(--chanho-transition-base)`.
- 모니터 ON/OFF: 즉시.
- **첫 렌더**는 전이 없이 제자리에 둔다(페이지 열 때 전원이 걸어 들어오지 않게) — 첫 데이터 적용 후에만 `transition` 클래스 부여.
- 탭이 숨겨지면(`document.hidden`) 폴링 중지, 다시 보이면 즉시 1회 조회. 그동안 여러 상태가 바뀌었어도 이동은 최종 위치로 한 번만.

### 8.3 reduced-motion

`@media (prefers-reduced-motion: reduce)` 에서:
- 모든 루프 정지 — `.f-b` 숨김, `.f-a`만 정지 표시. RUNNING은 모니터 ON + 말풍선으로, WAITING은 정지 ❗로 여전히 구분된다(움직임에 의존하는 정보 없음).
- 자리 이동·호버 들림·패널 슬라이드·새로고침 아이콘 회전: 전부 즉시(`transition: none`).

### 8.4 로딩·빈·오류 (캔버스)

- 첫 조회 중: 방 크기 자리(기본 352×192 × k)를 `--office-void`로 채우고 가운데 DS `Spinner size="large" label="사무실을 불러오는 중"` — 로드 후 레이아웃 점프 없음.
- 첫 조회 실패: 스테이지 안에 `EmptyState`(`title="사무실 상태를 불러오지 못했습니다"`, `description="agent-service 연결을 확인하세요"`, `primaryAction={{ label: "다시 시도", onClick }}`).
- 이후 실패: §1.2 배너 + 마지막 데이터 유지 + 요약 바 "마지막 갱신" 경고색.

---

## 9. DS 확장 판단

- **필수 확장 없음.** 쓰는 DS: `Tabs`, `Button`(variant primary/secondary/ghost, size small), `Badge`(neutral/brand/danger), `Lozenge`(neutral/info/success/warning/danger), `Banner`(variant info/warning/danger, `action`), `Spinner`(small/medium/large, `label`), `EmptyState`(`title`/`description`/`primaryAction`) — 전부 `@chanho/react` 0.11.0 타입 선언에서 실측.
- 개인 오피스 패널은 DS에 `Drawer`/`SidePanel`이 없다. 그러나 이 패널은 **비모달 도킹 영역**(레이아웃 칼럼)이지 오버레이 컴포넌트가 아니므로 화면 레이아웃 마크업(`.ai-office-panel`)으로 둔다. 선례: org-admin의 "UserDetailDrawer"도 DS `Modal`로 처리. → **후속 후보:** 비모달 사이드 패널이 두 번째 소비처(예: 위키)에서 필요해지면 그때 `@chanho/react`에 `SidePanel`로 승격.
- 신규 **로컬** 컴포넌트(alm-front `src/features/alm/office/` 제안): `PixelSprite`(매트릭스→SVG memo), `OfficeCanvas`, `OfficePanel`, `TeamCards`, `AgentStatusGlyph`/`AgentRunStatusGlyph`/`AgentRoleGlyph`(→ `components/`에 두어 T3와 공유).
- 신규 토큰 없음 — `--office-*`는 기능 스코프 확장 패밀리(§2.4).

---

## 10. 접근성 (WCAG 2.2 AA)

**동등 대안:** 캔버스는 정보다. 같은 정보를 두 경로로 준다 — (1) **팀 카드 뷰**(모든 상태·이슈·비용을 텍스트+아이콘으로), (2) 캔버스의 히트 버튼 접근 이름(§4.4). 캔버스 `<section aria-label="AI 사무실 평면도">` 안 첫 요소로 `.visually-hidden` 요약 `"AI 팀원 6명 — 작업 중 2, 대기열 1, 승인 대기 1, 차단됨 1, 휴식 중 1"`.

**라이브 알림:** `aria-live="polite"` 영역 하나(시각 숨김). 폴링 결과 중 **WAITING_APPROVAL·BLOCKED로 새로 바뀐 경우만** 알린다 — "백엔드봇이 승인을 기다립니다 (ALM-123)", "운영봇이 차단됐습니다 (ALM-98)". 다른 전이는 알리지 않는다(10초마다 떠드는 것 방지).

**키보드 순서:** 뷰 탭 → 실행 기록 → 승인 인박스 → 요약 바의 승인 대기 링크·새로 고침 → (캔버스) 게시판 → 페르소나 버튼들(§1.5 정렬 순, 위치 무관) — 각 버튼 뒤에 그 사람의 ❗ 링크 → 패널(열려 있으면). 패널 안: h2(프로그램 포커스) → 닫기 → 이슈 링크 → 버튼들 → 목록 링크. `Esc` 닫기 + 포커스 복귀.

**대비(계산값):**

| 조합 | 비 | 기준 |
|---|---|---|
| 명패 라이트 `#FFF8E7` / `#2B2233` | 14.38 | 텍스트 4.5 ✓ |
| 명패 다크 `#F4F0E6` / `#120E18` | 16.75 | ✓ |
| 말풍선 라이트 `#2B2233` / `#FFF8E7` | 14.38 | ✓ |
| 말풍선 다크 `#2B2233` / `#E9E4D6` | 11.99 | ✓ (다크에서 흰 배경 눈부심 줄이려 E9E4D6) |
| 포커스 라이트 `#2B2233` vs 바닥 `#E8D9B0` / 바닥선 / 러그 / 벽 / 책상 | 10.86 / 7.83 / 7.47 / 8.27 / 5.97 | 비텍스트 3 ✓ |
| 포커스 다크 `#FFE066` vs 바닥 `#3A3450` / 벽 / 러그 / 책상 | 9.01 / 8.74 / 4.11 / 4.29 | ✓ |
| 오버레이(❗) 라이트: 채움은 바닥과 1.01 → **외곽선 `ol`이 경계**(10.86) | | 1.4.11 ✓ (외곽선이 식별 경계) |
| 오버레이 다크: 채움 `#FFD84A` vs 바닥 ≈ 9 | | ✓ |

- 스프라이트 외곽선 `ol`은 다크 바닥과 1.6:1로 약하다 — 캐릭터 식별은 피부·셔츠·액세서리 채움색(바닥 대비 3:1 이상)이 담당하고, 상태 정보는 전부 텍스트 대안이 있으므로 허용. 오버레이는 다크에서 채움색 자체가 고대비.
- 색만으로 상태 구분 금지: 상태마다 **자세/위치 + 오버레이 모양 + 말풍선 텍스트** 세 겹. 캔버스 밖은 아이콘+텍스트.
- 히트 영역 ≥ 24×24 CSS(2.5.8) ✓. 포커스 인디케이터가 말풍선에 가려지지 않게: 말풍선은 `pointer-events:none` + 포커스된 버튼의 `z-index`를 말풍선보다 위로(2.4.11).
- `prefers-reduced-motion` 대응 §8.3. 3회/초 초과 깜빡임 없음(최빠른 루프 300ms/프레임, 면적 작음).

---

## 11. 데이터 요구 (T1과 맞출 것 — 디자인이 기대는 필드)

D-P3a-1 응답에 이미 있는 것 외에, 이 디자인이 쓰는데 목록에 없던 것:

| 필드 | 쓰는 곳 | 없을 때 디자인 처리 |
|---|---|---|
| `killSwitch: boolean` (office 응답에 포함 — 기존 `GET /api/agent/kill-switch`와 같은 값) | 요약 바·배너 | 별도 호출 대신 한 번의 폴링으로 받기를 권장. 못 받으면 요약 바 5번 항목 숨김 |
| 이달 상한 `monthlyCapUsd` (기존 `/api/agent/budget`에 있음) | 요약 바 2번 | 상한 표기 생략 |
| **페르소나별 오늘 비용** | 팀 카드 메타 줄 | "오늘 —" 표기(0과 구분) |
| 활성 run의 `type`(TASK/REVIEW)·`trigger` | 돋보기·"리뷰 ·" 접두·패널 종류 | 돋보기 생략 |
| 감사 요약의 `runId`(어느 run의 활동인지) | 패널 "현재 작업" 타임라인 | 타임라인 생략, "오늘 한 일"만 |
| WAITING_APPROVAL run의 pending gate id(선택) | ❗ 링크를 게이트로 직행 | `?persona={id}` 필터 링크로 대체 |
| 최근 종결 run의 산출물 링크(PR·문서) | 게시판 모드 | 링크 생략 |

**범위 질문(미결):** `/api/agent/office`는 플랫폼 전역 페르소나를 준다. 프로젝트 라우트 안의 사무실이므로 **"이 프로젝트 이슈의 run만 활성으로 볼지"**는 T1·오케스트레이터 결정 필요. 디자인은 어느 쪽이든 같다(다른 프로젝트 run이면 말풍선 이슈키가 다른 프로젝트 키로 보일 뿐).

---

## 12. 레퍼런스 대비 "레퍼런스 없음 — 임시 적용" 목록 (무음 누락 금지)

참고 캡처가 없는 화면이라(오리지널 디자인 지시) 아래는 디자이너 판단으로 정했다. 도그푸딩 후 조정 대상.

1. 진입점을 사이드바가 아니라 뷰 탭 끝으로 — 실측 구조 기준(§1.1).
2. QUEUED "책상 앞 대기"를 **책상 옆 서기**로 해석(앉지 않은 상태 = 아직 시작 안 함).
3. BLOCKED의 "💤+빨간 표시" → 도트 Zz + 책상 앞판 빨간 표식 + 엎드린 자세.
4. 말풍선을 셀 폭(60ap)에 가두고 이슈키/활동 2행으로 — 셀 간 겹침 방지(렌더 검증함).
5. 게시판을 휴게 구역 위 벽으로 — 1행 말풍선이 벽을 덮는 문제 회피.
6. 다크 = 밤 사무실(창밖 별, 모니터 빛 강조). 캐릭터 색은 테마 무관.
7. 유휴 아바타는 휴게 구역에서 숨쉬기만(커피 들기 등 소품 모션은 후속).
8. 걷기 사이클 없이 8계단 슬라이드 이동(걷기 4프레임은 후속 후보).
9. 회의 중(MEETING) 상태는 스펙 §8에 있으나 회의 run(AGP-15)이 이번 웨이브 밖 — 휴게 러그를 회의 자리로 쓰는 안을 후속으로 남김.

---

## 13. 제출 전 체크 (product-design §7)

- [x] 색·간격·radius: 캔버스 밖은 `--chanho-*`만, 캔버스는 `--office-*` 한 블록(hex는 정의부에만). 예외 상수 명시: 패널 폭 380px, 도트 폰트 12/16px·2px 테두리, 루프 주기
- [x] 레퍼런스 없음 항목 명시(§12)
- [x] 대비 계산(§10)
- [x] 키보드 순서·포커스 이동·Esc 복귀(§5.4·§10)
- [x] 아이콘 버튼 aria-label, 색만으로 상태 구분 안 함
- [x] 라이트/다크 두 벌 렌더 확인(미리보기 이미지)
- [x] 로딩·빈·오류 상태(§5.4·§6.3·§8.4)
- [x] 같은 동작 같은 컴포넌트(상태 글리프 3종을 T3와 공유)
- [x] §6 핸드오프 항목(레이아웃·DS 이름·상태·접근성·레퍼런스 없음·DS 확장) 전부

---

## 부록 A. 스프라이트 매트릭스 원문

표기: 한 글자 = 1ap, `.` = 투명. 문자 → 색은 §2.5 표(스프라이트 계열: 아바타·액세서리·손 = 캐릭터 / DESK·MONITOR·CHAIR·SOFA = 가구 / ALERT·ZZ·HOURGLASS·MAGNIFIER·RED_MARK = 오버레이 / BOARD = 게시판 / FLOOR·WALL·WINDOW·PLANT·COFFEE = 각 이름 열).
`MONITOR_ON_A/B`는 `MONITOR_OFF`의 2~6행만 바뀐다. `AVATAR_SEAT`(앉음)는 `AVATAR_STAND`의 0~15행을 그대로 쓰므로 따로 적지 않았다.

#### `AVATAR_STAND` — 16×24 — 정면 서기(대기열·휴게) 프레임 A

```text
................
.....KKKKKK.....
...KKHHHHHHKK...
..KHHHHHHHHHHK..
..KHHHHHHHHHhK..
..KHHHHHHHHHhK..
..KHHSSSSSSHhK..
..KHSSSSSSSSHK..
..KHSKSSSSKSHK..
..KSSKSSSSKSSK..
..KSSSSssSSSSK..
...KSSSSSSSSK...
....KCCssCCK....
...KCCCCCCCCK...
..KCKCCCCCCKCK..
..KCKCCCCCCKCK..
..KcKCCCCCCKcK..
..KSKccccccKSK..
...KKPPPPPPKK...
....KPPPPPPK....
....KPPKKPPK....
....KPpKKpPK....
...KKKK..KKKK...
................
```

#### `AVATAR_SEAT_SLUMP` — 16×16 — 차단 시 앉은 자세(머리 1px 내려감·눈 감음)

```text
................
................
.....KKKKKK.....
...KKHHHHHHKK...
..KHHHHHHHHHHK..
..KHHHHHHHHHhK..
..KHHHHHHHHHhK..
..KHHSSSSSSHhK..
..KHSSSSSSSSHK..
..KHSSSSSSSSHK..
..KSKKSSSSKKSK..
..KSSSSssSSSSK..
...KSSSSSSSSK...
....KCCssCCK....
...KCCCCCCCCK...
..KCKCCCCCCKCK..
```

#### `ACC.PLANNER` — 16×10 — 액세서리 레이어 — 0행부터 덮어씀

```text
......KKKK......
......KHHK......
................
................
................
.............KK.
.............KAK
.............KAK
.............KaK
..............K.
```

#### `ACC.DESIGNER` — 16×6 — 액세서리 레이어 — 0행부터 덮어씀

```text
.......KK.......
....KKKAAKKKK...
..KKAAAAAAAAAKK.
.KAAAAAAAAAAAAK.
.KaaaaaaaaaaaK..
..KK.......KK...
```

#### `ACC.FRONTEND` — 16×10 — 액세서리 레이어 — 0행부터 덮어씀

```text
....KKKKKKKK....
...KAaaaaaaAK...
..KA........AK..
................
................
................
.KAK........KAK.
.KAK........KAK.
.KaK........KaK.
..K..........K..
```

#### `ACC.BACKEND` — 16×6 — 액세서리 레이어 — 0행부터 덮어씀

```text
.......KK.......
.....KKAAKK.....
...KKAAAAAAKK...
..KAAAAAAAAAAK..
..KaAaAaAaAaAK..
..KKKKKKKKKKKK..
```

#### `ACC.OPS` — 16×7 — 액세서리 레이어 — 0행부터 덮어씀

```text
......KKKK......
....KKAAAAKK....
...KAAAaAAAAK...
..KAAAAaAAAAAK..
.KKKKKKKKKKKKKK.
.KaaaaaaaaaaaaK.
..KKKKKKKKKKKK..
```

#### `ACC.REVIEWER` — 16×11 — 액세서리 레이어 — 0행부터 덮어씀

```text
................
................
................
................
................
................
................
...KKKK..KKKK...
...K..KKKK..K...
...K..K..K..K...
...KKKK..KKKK...
```

#### `DESK` — 40×16

```text
.KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK.
KWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWK
KWWWWWWWWWWWWWKKKKKKKKKKKKKWWWWWWWWWWWWK
KWWWWWWWWWWWWWKMmMmMmMmMmMKWWWWWWWWWWWWK
KWWWWWWWWWWWWWKKKKKKKKKKKKKWWWWWWWWWWWWK
KwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwK
KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK
KxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxK
KxxxxxxxxxxxxxxxxxxxxxxxxxKKKKKKKKKKKKxK
KxxxxxxxxxxxxxxxxxxxxxxxxxKxxxxKKxxxxKxK
KxxxxxxxxxxxxxxxxxxxxxxxxxKxxxxxxxxxxKxK
KxxxxxxxxxxxxxxxxxxxxxxxxxKKKKKKKKKKKKxK
KyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyK
KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK
.KyK................................KyK.
.KKK................................KKK.
```

#### `MONITOR_OFF` — 12×14

```text
KKKKKKKKKKKK
KmmmmmmmmmmK
KmOOOOOOOOmK
KmOOOOOOOOmK
KmOOOOOOOOmK
KmOOOOOOOOmK
KmOOOOOOOOmK
KmmmmmmmmmmK
KKKKKKKKKKKK
....KMMK....
....KMMK....
..KKKKKKKK..
..KMMMMMMK..
..KKKKKKKK..
```

#### `MONITOR_ON_A` — 12×14

```text
KKKKKKKKKKKK
KmmmmmmmmmmK
KmGGGGGGGGmK
KmGgggGgGGmK
KmGGGGGGGGmK
KmGggGgggGmK
KmGGGGGGGGmK
KmmmmmmmmmmK
KKKKKKKKKKKK
....KMMK....
....KMMK....
..KKKKKKKK..
..KMMMMMMK..
..KKKKKKKK..
```

#### `MONITOR_ON_B` — 12×14

```text
KKKKKKKKKKKK
KmmmmmmmmmmK
KmGGGGGGGGmK
KmGggGggGGmK
KmGGGGGGGGmK
KmGgggGgGGmK
KmGggGGGGGmK
KmmmmmmmmmmK
KKKKKKKKKKKK
....KMMK....
....KMMK....
..KKKKKKKK..
..KMMMMMMK..
..KKKKKKKK..
```

#### `CHAIR` — 14×12

```text
..KKKKKKKKKK..
.KFFFFFFFFFFK.
KFFFFFFFFFFFFK
KFffffffffffFK
KFFFFFFFFFFFFK
KFFFFFFFFFFFFK
KFFFFFFFFFFFFK
KffffffffffffK
.KKKKKKKKKKKK.
.....KMMK.....
.....KMMK.....
.....KKKK.....
```

#### `HAND` — 4×3

```text
.KK.
KSSK
.KK.
```

#### `ALERT` — 8×11

```text
..KKKK..
.KYYYYK.
KYYKKYYK
KYYKKYYK
KYYKKYYK
KYYKKYYK
KyYYYYyK
KYYKKYYK
.KyyyyK.
..KKKK..
...KK...
```

#### `ZZ` — 12×12

```text
......KKKKKK
......KZZZZK
......KKKZKK
.......KZK..
......KZKKK.
KKKKKKKZZZZK
KZZZZZKKKKKK
KKKKZZK.....
..KZZKK.....
.KZZKKKK....
KZZZZZZK....
KKKKKKKK....
```

#### `HOURGLASS` — 7×9

```text
KKKKKKK
KMMMMMK
.KYYYK.
..KYK..
...K...
..KYK..
.KYYYK.
KMMMMMK
KKKKKKK
```

#### `MAGNIFIER` — 9×9

```text
.KKKK....
KGGGGK...
KGHGGK...
KGGGGK...
KGGGGK...
.KKKKKK..
.....KMK.
......KMK
.......KK
```

#### `RED_MARK` — 7×7

```text
.KKKKK.
KRRRRRK
KRKRKRK
KRRKRRK
KRKRKRK
KRRRRRK
.KKKKK.
```

#### `FLOOR_A` — 16×16

```text
aaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaa
llllllllllllllll
aaaaaaaaaaalaaaa
aaaaaaaaaaalaaaa
aaaaaaaaaaalaaaa
aaaaaaaaaaalaaaa
aaaaaaaaaaalaaaa
aaaaaaaaaaalaaaa
aaaaaaaaaaalaaaa
llllllllllllllll
```

#### `FLOOR_B` — 16×16

```text
aaalaaaaaaaaaaaa
aaalaaaaaaaaaaaa
aaalaaaaaaaaaaaa
aaalaaaaaaaaaaaa
aaalaaaaaaaaaaaa
aaalaaaaaaaaaaaa
aaalaaaaaaaaaaaa
llllllllllllllll
aaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaa
llllllllllllllll
```

#### `WALL` — 16×32

```text
wwwwwwwwwwwwwwww
wwwwwwwwwwwwwwww
wwwwwwwwwwwwwwww
vwwwwwwwwwwwwwwv
wwwwwwwwwwwwwwww
wwwwwwwwwwwwwwww
wwwwwwwwwwwwwwww
wwwwwwwwwwwwwwww
wwwwwwwwwwwwwwww
wwwwwwwwwwwwwwww
wwwwwwwwwwwwwwww
wwwwwwwwwwwwwwww
wwwwwwwwwwwwwwww
wwwwwwwwwwwwwwww
wwwwwwwwwwwwwwww
wwwwwwwwwwwwwwww
wwwwwwwwwwwwwwww
wwwwwwwwwwwwwwww
wwwwwwwwwwwwwwww
wwwwwwwwwwwwwwww
wwwwwwwwwwwwwwww
wwwwwwwwwwwwwwww
wwwwwwwwwwwwwwww
wwwwwwwwwwwwwwww
vvvvvvvvvvvvvvvv
vvvvvvvvvvvvvvvv
tttttttttttttttt
tttttttttttttttt
tttttttttttttttt
KKKKKKKKKKKKKKKK
tttttttttttttttt
tttttttttttttttt
```

#### `WINDOW` — 32×16

```text
KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK
KMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMK
KMkkkkkkkkkkkkkKKkkkkkkkkkkkkkMK
KMkqkkkkkkkkkkkKKkkkkkkkkkkkkkMK
KMkkqkkkkkkkkkkKKkkkkkkkqkkkkkMK
KMkkkkkkkkkkkkkKKkkkkkkkkqkkkkMK
KMkkkkkkkkkkkkkKKkkkkkkkkkkkkkMK
KMKKKKKKKKKKKKKKKKKKKKKKKKKKKKMK
KMkkkkkkkkkkkkkKKkkkkkkkkkkkkkMK
KMkkkkkkkqkkkkkKKkkkkkkkkkkkkkMK
KMkkkkkkkkkkkkkKKkkkqkkkkkkkkkMK
KMkkkkkkkkkkkkkKKkkkkkkkkkkkkkMK
KMkkkkkkkkkkkkkKKkkkkkkkkkkkkkMK
KMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMK
KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK
................................
```

#### `BOARD` — 64×22

```text
KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK
KxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxK
KxccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccxK
KxcccccccccKcccccccccccccccccccccccccccccccKccccccccccccccccccxK
KxcccKKKKKKRKKKKKccccccccccKcccccccccKKKKKKBKKKKKcccccccccccccxK
KxcccKppppppppppKccccKKKKKKYKKKKKccccKppppppppppKcccccccccccccxK
KxcccKpKKKKKKKKpKccccKppppppppppKccccKpKKKKKKKKpKcccKKKKKKKcccxK
KxcccKppppppppppKccccKpKKKKKKKppKccccKppppppppppKcccKYYYYYKcccxK
KxcccKpKKKKKKpppKccccKppppppppppKccccKpKKKKKKKKpKcccKYKKKYKcccxK
KxcccKppppppppppKccccKpKKKKKKKKpKccccKppppppppppKcccKYYYYYKcccxK
KxcccKpKKKKKKKKpKccccKppppppppppKccccKpKKKKKKpppKcccKYYYYYKcccxK
KxcccKppppppppppKccccKpKKKKKppppKccccKppppppppppKcccKKKKKKKcccxK
KxcccKpKKKKpppppKccccKppppppppppKccccKpKKKppppppKcccccccccccccxK
KxcccKppppppppppKccccKpKKKKKKKKpKccccKppppppppppKcccccccccccccxK
KxcccKpKKKKKKKppKccccKppppppppppKccccKpKKKKKKKppKcccccccccccccxK
KxcccKqqqqqqqqqqKccccKqqqqqqqqqqKccccKqqqqqqqqqqKcccccccccccccxK
KxcccKKKKKKKKKKKKccccKKKKKKKKKKKKccccKKKKKKKKKKKKcccccccccccccxK
KxddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddxK
KxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxK
KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK
............KK....................................KK............
............KK....................................KK............
```

#### `PLANT` — 12×18

```text
....KK......
...KLLK.KK..
..KLLlK.KLK.
.KKLlLKKLLK.
KLLKLLKLLlK.
KLlLKLLLlKKK
.KLLLKLLKLLK
..KLlLLLLLlK
...KLLlLLKK.
....KKLLK...
...KKKKKKK..
..KOOOOOOOK.
..KOOOOOOOK.
..KoOOOOOoK.
...KOOOOOK..
...KoOOOoK..
....KKKKK...
............
```

#### `SOFA` — 48×18

```text
...KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK...
..KFFFFFFFFFFFFFFFFFFFFKKFFFFFFFFFFFFFFFFFFFFK..
..KFFFFFFFFFFFFFFFFFFFFKKFFFFFFFFFFFFFFFFFFFFK..
..KFFFFFFFFFFFFFFFFFFFFKKFFFFFFFFFFFFFFFFFFFFK..
..KFFFFFFFFFFFFFFFFFFFFKKFFFFFFFFFFFFFFFFFFFFK..
KKKKKKFFFFFFFFFFFFFFFFFKKFFFFFFFFFFFFFFFFFKKKKKK
KFFFFKFFFFFFFFFFFFFFFFFKKFFFFFFFFFFFFFFFFFKFFFFK
KFFFFKfffffffffffffffffKKfffffffffffffffffKFFFFK
KFFFFKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKFFFFK
KFFFFKFFFFFFFFFFFFFFFFFKKFFFFFFFFFFFFFFFFFKFFFFK
KFFFFKFFFFFFFFFFFFFFFFFKKFFFFFFFFFFFFFFFFFKFFFFK
KFFFFKFFFFFFFFFFFFFFFFFKKFFFFFFFFFFFFFFFFFKFFFFK
KFFFFKFFFFFFFFFFFFFFFFFKKFFFFFFFFFFFFFFFFFKFFFFK
KffffKfffffffffffffffffKKfffffffffffffffffKffffK
KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK
..KMK......................................KMK..
..KKK......................................KKK..
................................................
```

#### `COFFEE` — 16×20

```text
KKKKKKKKKKKKKKKK
KmmmmmmmmmmmmmmK
KmKKKKmmmmmmmmmK
KmKGGKmmmRmmmmmK
KmKKKKmmmmmmmmmK
KMMMMMMMMMMMMMMK
KKKKKKKKKKKKKKKK
KmK..........KmK
KmK...KMMK...KmK
KmK...KMMK...KmK
KmK..........KmK
KmK...KKKK...KmK
KmK..KWWWWK..KmK
KmK..KWWWWKK.KmK
KmK..KwwwwK..KmK
KmK...KKKK...KmK
KMMMMMMMMMMMMMMK
KmmmmmmmmmmmmmmK
KKKKKKKKKKKKKKKK
................
```

