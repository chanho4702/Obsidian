# P3e — AI 사무실 "생동감" 확장 디자인 스펙 (구성 명세)

2026-09-27 · 디자이너 산출물 · 정본 [[2026-09-26-p3a-office-design]]의 **확장판**(P3a 문서의 절 번호를 그대로 참조하고, 여기서 바꾸는 값은 "P3a §x 정정"으로 적는다) · 관련 [[2026-09-27-agent-service-p3b-meetings]] [[2026-09-27-agent-service-p3c-manager]]

**용도:** 프론트 구현자가 이 문서 + P3a 문서만 보고 되묻지 않고 구현한다.

**사용자 요구(원문 취지):** "팀원들을 전부 사무실에 보여 주고, 클릭하면 뭐 하는지 볼 수 있게. 귀여운 애니메이션·재미 요소를 많이. 게시판을 클릭하면 어떤 주제로 개발할지 목표가 보이게. 회의실이라면 말풍선이 떠다닌다거나."

**원칙(P3a와 동일):** 도트는 전부 **오리지널**(부록 B 매트릭스가 원본). 실제 게임의 에셋·캐릭터·연출을 참조·추출·모사하지 않는다 — 차용한 건 "탑다운 3/4 시점, 16px 도트, 1px 외곽선, 제한 팔레트"라는 장르 문법뿐이다. 장식은 **정보를 가리지 않고**, reduced-motion에서는 전부 멈추며, 정보성 변화는 팀 카드·접근 이름에 텍스트로 그대로 있다.

미리보기(부록 B 매트릭스로 렌더, 명패·말풍선·표찰 자리는 빈 상자/색 띠로 표시):

![[assets/2026-09-27-p3e-office/p3e_meeting_light.png]]
![[assets/2026-09-27-p3e-office/p3e_meeting_dark.png]]
![[assets/2026-09-27-p3e-office/p3e_quiet_light.png]]
![[assets/2026-09-27-p3e-office/p3e_meeting_room_light_x2.png]]
![[assets/2026-09-27-p3e-office/p3e_sprites_light.png]]

전체 목록: `assets/2026-09-27-p3e-office/` — `p3e_meeting_{light,dark}.png`(회의 중: 5명 참석·미니 말풍선 3개·커피 따르는 봇·땀방울·고양이), `p3e_quiet_{light,dark}.png`(회의 없음: 컵 들고 복귀·전구/음표·식물 흔들림·고양이 기지개/깸·구름/별똥별), `p3e_meeting_full_light.png` + `p3e_meeting_room_*_x2.png`(회의실 확대, 만석·입석), `p3e_sprites_{light,dark}.png`(신규 에셋 시트 ×8).

재렌더: `sprites_p3e.py`(신규 매트릭스, P3a `sprites.py`를 import) + `layout_p3e.py`(배치 렌더 + **겹침 자동 검사** — 회의실 밖 이탈, 미니 말풍선의 벽·표찰 침범, 작업 이펙트와 P3a 말풍선 겹침, 산책 경로의 게시판 침범, 방 밖 이탈을 검사하고 `errors: none`을 출력). 매트릭스를 고치면 `python sprites_p3e.py --dump`로 부록 B를 다시 뽑는다. 현재 6개 장면 전부 `errors: none`.

---

## 0. 핵심 결정 요약

| 항목 | 결정 |
|---|---|
| 회의실 배치 | **방을 오른쪽으로 7타일 넓힌다**: 352 → **464ap**. x 352~463 = 유리 칸막이(352~355) + 회의실(356~463). 휴게 러그를 회의실로 승격하는 안은 **기각** — 유휴(가장 흔한 상태) 자리 9칸과 회의 좌석이 같은 면적을 다툰다 |
| 배율 영향 | 1280 기준 스테이지 내부 ≈942px ≥ 464×2=928 → **k=2 유지, 스크롤 없음**. 높이 공식은 불변(P3a §1.4) |
| 좌석 | 먼 쪽 5석(정면) + 가까운 쪽 3석(뒷모습) = **8석**. 진행자 = 먼 쪽 가운데 **상석**(금테 의자). 9번째부터는 테이블 아래 **입석** |
| 회의 연출 | 참석자가 자기 책상 대신 회의실에 앉는다(8계단 이동 재사용). 빈 책상 모니터에 포스트잇. 화이트보드가 차트로 바뀌고 벽 램프가 켜진다. 참석자 머리 위로 **미니 말풍선(8종 중 회의 종류별 풀)이 뽀글 떠올라 사라지는 루프** — 동시 최대 3개 |
| 회의실 클릭 | 게시판처럼 **개인 오피스 패널의 "회의실" 모드**(비모달, P3a §5 패널 재사용). 종류·안건·진행자·경과·참석자 명단·실행 상세 링크 |
| 게시판 | 패널 최상단에 **"지금 만드는 것" 목표 섹션** — 에픽별 제목·상태·도트 진행바(10칸)·"n/m 완료"·지금 붙어 있는 AI 수. 데이터는 alm-front 이슈 스토어(**백엔드 변경 없음**) |
| 잡동사니 애니 | 유휴 봇 커피 산책(60~120초마다 1명, 2프레임 걷기, 컵 들고 복귀) · 커피 머신 클릭 = "오늘 커피값" 팝 · 식물 흔들림 · 라이트 구름 / 다크 별똥별 · 작업 중 봇 땀방울/전구/음표 |
| 고양이 | **넣는 것을 제안**(시안 완료, 플래그 하나로 끔). 소파에서 자다가 45~90초마다 기지개, 클릭하면 "야옹". 채택 여부는 사용자 결정 — §4.6 |
| 성능 | 장식 애니 동시 **최대 10개**, transform/opacity만, JS는 **디렉터 타이머 1개**(폴링 10초와 독립), 탭 숨김·화면 밖이면 정지 |
| DS 확장 | **필수 없음**. 로컬 컴포넌트 `PixelProgress` 1개 신설(§3.3) |

---

## 1. 방 레이아웃 확장 (P3a §1.3·§1.4 정정)

### 1.1 새 방 폭과 배율

- `ROOM_W = 464`(29타일). 높이는 P3a §1.4 공식 그대로(현실 7~8명 → 208, 9명부터 늘어남). 회의실은 방 전체 높이를 쓴다.
- 배율 산수(P3a §1.3 공식 불변): 1280 → 스테이지 내부 ≈942 → floor(942/464)=2 → **k=2(928×416)**, 여유 14px. 내부 폭 < 928이면 k=2 + 가로 스크롤(기존 규칙). 1920(사이드바 있음) → 내부 ≈1582 → k=3(1392). 사이드바 접으면 ≈1822 → k=3.
- **도킹 임계값 정정(P3a §1.6):** `.ai-office-body` 폭 **≥ 1380px**일 때만 패널 도킹(밀어내기). 근거: 380(패널) + 24(gap) + 928(k=2 방) + 32(스테이지 패딩) + 2(테두리) = 1366 → 올림 1380. 그보다 좁으면 기존 오버레이. (1100으로 두면 1100~1366 구간에서 도킹 때문에 가로 스크롤이 생긴다.)

### 1.2 추가 요소 좌표 (아트 픽셀, 원점 = 방 왼쪽 위, h = room-h)

| 요소 | 좌표 (x, y) | 크기 | 비고 |
|---|---|---|---|
| 벽 | (0,0) | 464×32 | `WALL` 타일 29개(기존 22 → 29) |
| 회의실 바닥 | x 352~463, y 32~ | 16×16 | `FLOOR_CARPET` 타일(tx 22~28). 업무·휴게 구역 바닥은 기존 체커 |
| 유리 칸막이 | x 352~355, y 32~h−1 | 4×(h−32) | 사각형 4줄: 352 `ol` · 353 `hi` · 354 `glass` · 355 `ol`. **문 틈** y [h−58, h−26) 비움, 틈 위아래 끝(y h−59, y h−26)에 4×1 `ol` 문설주 |
| 회의 중 램프 | (362, 9) | 8×7 | `MEETING_LAMP_ON`/`_OFF` |
| 화이트보드 | (386, 3) | 48×22 | `WHITEBOARD_IDLE`/`_ACTIVE`, 가운데 x 410 |
| 회의실 표찰(HTML) | 가운데 x 410, 위 y 25 | 폭 ≤ 80ap | §2.6 |
| 먼 쪽 의자 ×4 | (sx+1, 90), sx ∈ {362, 382, 422, 442} | 14×12 | 기존 `CHAIR` |
| 상석 의자 | (403, 82) | 14×14 | `CHAIR_HOST` — 머리 위로 금테 3행이 보인다 |
| 먼 쪽 좌석(아바타) | (sx, 84), sx ∈ **{362, 382, 402, 422, 442}** | 16×16 | 앉음 프레임(P3a `AVATAR_SEAT`). 슬롯 인덱스 0~4, **2 = 상석** |
| 회의 테이블 | (360, 98) | 100×26 | `MEETING_TABLE` — 먼 쪽 아바타 14~15행을 가린다 |
| 가까운 쪽 좌석(아바타) | (sx, 112), sx ∈ **{378, 402, 426}** | 16×16 | 뒷모습 `AVATAR_BACK` 0~15행 + `ACC_BACK`. 테이블 **뒤에** 칠한다(머리가 테이블 앞판을 덮음) |
| 가까운 쪽 의자 등받이 | (sx+1, 124) | 14×7 | `CHAIR_BACK` — 아바타 **뒤에** 칠한다(어깨를 덮음). 빈 좌석이어도 항상 |
| 입석(9번째~) | (362 + 20·(j mod 5), 140 + 28·⌊j/5⌋) | 16×24 | 서기 프레임 + 숨쉬기 |
| 회의실 화분 | (448, h−22) | 12×18 | 기존 `PLANT` |
| 커피 산책 지점 | (328, 18) | 16×24 | 커피 머신 앞(뒷모습) — §4.1 |
| 고양이(제안) | (285, h−32) | 16×12 | 소파 왼쪽 쿠션 — §4.6 |

- 입석 수용: 입석이 생기는 건 참석 9명 이상 = 페르소나 9명 이상 → room-h ≥ 256이라 입석 3행(20명 기준 최대 12명)까지 방 안에 들어간다(검증: `p3e_meeting_full_light.png`).
- 다른 기존 좌표(책상 셀·유휴 자리·게시판·커피 머신·러그·소파·화분)는 **전부 그대로**.

### 1.3 렌더 순서 (P3a §1.4 "정렬·렌더 순서" 정정)

바닥(체커 + 카펫) → 러그 → 벽 → **창 유리 → 하늘 이펙트(구름/별똥별, 유리 영역 clip) → 창틀** → 게시판·커피 머신·화이트보드·램프 → 화분·소파 → 칸막이 → **고양이** → 책상 셀들(P3a 순서, + 포스트잇) → 상석 의자·먼 쪽 의자 → 먼 쪽 좌석 아바타 → 테이블 → 가까운 쪽 좌석 아바타 → 가까운 쪽 의자 등받이 → 입석 → 유휴 아바타 → **산책 봇(+컵)** → 김(steam) → 오버레이(P3a 9번) → 작업 이펙트 → 미니 말풍선 → HTML 레이어.

- 창은 한 매트릭스(`WINDOW`)를 **문자별 path로 이미 나누므로** 새 매트릭스 없이 순서만 바꾼다: `px-window-k`·`px-window-q` 먼저, 이펙트 `<g clip-path>`, 그다음 `px-window-M`·`px-window-K`.

---

## 2. 회의실

### 2.1 데이터원

`GET /api/agent/office` 응답에 P3e에서 추가되는 `activeMeeting: { runId, type, issueKey, attendeePersonaIds[], startedAt } | null`. 구 백엔드(필드 없음) = `null`로 본다 → 회의실은 빈 방으로 항상 그린다.

- **진행자:** 응답에 진행자 필드가 없다. 디자인 계약: **`attendeePersonaIds[0]` = 진행자(소집자)**. 백엔드가 이 순서를 보장하지 못하면 `hostPersonaId`를 추가해 달라는 것이 이 스펙의 데이터 요청이다(§8). 둘 다 없으면 참석자 중 P3a §1.5 정렬 첫 사람.
- 참석자 id 중 `personas`에 없거나 `active=false`인 사람은 그리지 않는다(패널 명단에는 "비활성"으로 남긴다).
- `issueKey`가 합성 키(`PROJECT-<id>`)면 기존 `isProjectWideMeeting`/`linkableIssueKey`로 "프로젝트 전반" 처리(P3b 규약 그대로).

### 2.2 누가 회의실로 가는가 (위치 우선순위)

참석자 p에 대해, 위에서부터 처음 맞는 규칙:

1. `active=false` → 어디에도 안 그림(P3a 규칙).
2. p의 `currentRun`이 **회의 run이 아니고**(`id ≠ activeMeeting.runId`) 상태가 WAITING_APPROVAL 또는 BLOCKED → **자기 책상에 남는다**(사람의 조치가 필요한 상태 — ❗·Zz와 게이트 링크가 책상에 있어야 한다). 패널 명단에 "자리에 있음 · 승인 대기" 식으로 표기.
3. 그 외(현재 run 없음 / 회의 run / QUEUED·RUNNING) → **회의실 좌석.**

- 비참석자는 P3a 규칙 그대로.
- **회의 run 자체가 WAITING_APPROVAL**(에스컬레이션 게이트 등)이면: 참석자는 회의실에 그대로, 진행자 좌석 머리 위(진행자 sx+4, y 71)에 P3a `ALERT` 통통 + 게이트 링크(P3a §4.4 ❗ 링크와 같은 규칙, 좌표만 회의실), 미니 말풍선 스폰 **중지**("회의 일시 정지").
- 회의 run이 BLOCKED이면: 진행자 머리 위 `ZZ`, 미니 말풍선 중지.

### 2.3 좌석 배정

- 좌석 채우는 순서(진행자 먼저, 이후 참석자를 P3a §1.5 정렬 순으로): **먼 쪽 2(상석, 진행자) → 먼 쪽 1 → 먼 쪽 3 → 가까운 쪽 1(가운데) → 가까운 쪽 0 → 가까운 쪽 2 → 먼 쪽 0 → 먼 쪽 4**. 흔한 4~6명 회의에서 얼굴이 최대한 정면으로 보이게 한 순서.
- 9번째부터 입석 j = 0, 1, …(§1.2).
- 폴링마다 같은 참석 명단이면 좌석이 바뀌지 않는다(배정은 명단+정렬로 결정적).
- 매니저 보고(`type = MANAGER`, 참석 1명)도 같은 규칙 — 매니저 혼자 상석에 앉아 서류 말풍선만 띄운다(§2.5 풀). 회의가 아니라는 구분은 표찰·패널 문구("매니저 보고")가 한다.

### 2.4 회의 중 장면

| 요소 | 회의 없음 | 회의 중 |
|---|---|---|
| 화이트보드 | `WHITEBOARD_IDLE`(옅은 회색 줄) | `WHITEBOARD_ACTIVE`(글줄 + 막대 차트) |
| 램프 | `MEETING_LAMP_OFF`(금속색) | `MEETING_LAMP_ON`(빨강 + 하이라이트) |
| 표찰(HTML) | "회의실" — 명패 스타일(ol 배경) | "{회의 이름} · {n}분째" — **노랑 배경**(`--office-alert` / 글자 `--office-ol`) |
| 좌석 | 빈 의자 8 | 참석자 앉음(먼 쪽 = 정면 앉음 정지 프레임, 가까운 쪽 = 뒷모습 정지) |
| 참석자 책상 | — | 의자 빔, 모니터 OFF, 모니터 화면에 `POSTIT` (x0+8, y0+8). **P3a 말풍선 숨김**(빈 책상 위에 떠 있지 않게). 명패는 그대로 |
| 미니 말풍선 | — | §2.5 루프 |

- 회의 이름 = 기존 `agentMeetingRunName(type)`("착수/계획 회의", "회고 회의", "에스컬레이션 회의", "매니저 보고"). 경과 = `startedAt`부터 분(1분 미만 "방금"), 폴링(10초) 때 갱신 — 별도 타이머 없음.
- **이동:** 참석자가 책상/휴게 → 좌석으로 갈 때 P3a §8.2의 640ms `steps(8)` 직선 이동을 그대로 쓴다(칸막이·가구를 지나가도 허용 — P3a와 같은 판단). 이동 중엔 서기 프레임, 도착 후 좌석 프레임(가까운 쪽이면 뒷모습). 회의 종료 시 역방향으로 원래 상태 위치.
- **첫 렌더**에서 이미 회의 중이면 이동 없이 좌석에 둔다(P3a §8.2 첫 렌더 규칙).

### 2.5 미니 말풍선 — "뽀글뽀글" 루프

**에셋:** `MB_FRAME`(14×11 말풍선 틀, 꼬리 왼쪽 아래) + 글리프 레이어 10×7을 (2,1)에 덮어써 한 스프라이트로(P3a §2.6-5 덮어쓰기 규칙). `MB_PUFF`(7×7, 등장·소멸 "뽁").

| 글리프 | 뜻(장식) | 풀: MEETING | RETRO | ESCALATION | MANAGER |
|---|---|---|---|---|---|
| `DOTS` "…" | 말하는 중 | 40% | 35% | 45% | — |
| `BULB` 전구 | 아이디어 | 25% | 20% | — | — |
| `QUESTION` 물음표 | 질문 | 20% | — | 35% | — |
| `CHART` 막대 | 계획·수치 | 15% | — | — | — |
| `STAR` 별 | 칭찬(회고) | — | 30% | — | — |
| `CHECK` 체크 | 확인 | — | 15% | — | 40% |
| `SWEAT` 땀 | 난감 | — | — | 20% | — |
| `DOC` 서류 | 보고서 | — | — | — | 60% |

(느낌표 모양은 쓰지 않는다 — ❗는 "승인 대기" 정보 전용이다.)

**위치:** 좌석 아바타 좌상단 (sx, sy) 기준 말풍선 좌상단 = (sx+2, sy−12). 먼 쪽은 8ap, 가까운 쪽은 4ap 떠오른다(가까운 쪽은 테이블 위를 떠다니고 먼 쪽 얼굴을 오래 가리지 않게). 검증: 가장 높이 올라간 먼 쪽 말풍선 윗변 y 64 ≥ 34, 표찰(y 25~32)과 벽을 침범하지 않음, 가장 오른쪽(sx 442) 오른변 x 457 ≤ 463.

**한 개의 수명 = 2000ms:**

| 구간 | 모습 |
|---|---|
| 0~160ms | `MB_PUFF`(말풍선 꼬리 끝 근처, 말풍선 좌상단 기준 (1, 4)) |
| 160~1840ms | 말풍선 등장 → 420ms마다 2ap씩 위로(먼 쪽 4계단 = 8ap / 가까운 쪽 2계단 = 4ap 후 정지) |
| 1840~2000ms | 마지막 위치에서 `MB_PUFF` 1프레임 → 제거 |

구현: 말풍선 `<g>` 하나에 CSS 애니 두 개 — `transform: translateY()`를 `steps()`로(정수 ap만, P3a §2.1), 퍼프/말풍선 교체는 `opacity` 키프레임 `steps(1)`. `animationend`에서 제거(안전장치로 2100ms 타임아웃).

**스폰 규칙(디렉터, §5.2):**
- 다음 스폰까지 **600~1400ms 균등 랜덤**. 동시 **최대 3개**(가득 차면 이번 스폰은 건너뛰고 다음 간격을 다시 뽑는다).
- 대상: 좌석에 앉은 참석자 중 랜덤, **진행자 가중치 1.5**, 직전 대상과 같은 사람 금지(참석 1명이면 예외), 이미 말풍선이 떠 있는 사람 제외. 입석은 대상 아님.
- 글리프: 회의 종류 풀에서 위 표 가중치로.
- 난수는 주입 가능한 `rng`(기본 `Math.random`) — 테스트에서 고정 시드로 결정적으로 검증.
- 멈추는 조건: 회의 없음 / 회의 run이 WAITING_APPROVAL·BLOCKED / reduced-motion / 탭 숨김 / 스테이지가 화면 밖(§5.3).

**reduced-motion:** 스폰 없음. 대신 진행자 머리 위에 `DOTS` 말풍선 **1개를 정지 상태로** 둔다(떠오름·퍼프 없음) — "회의 중"이라는 인상은 유지, 움직임 0.

### 2.6 회의실 표찰 (HTML)

`<span class="office-nameplate office-meeting-sign" aria-hidden="true">`, 가운데 x 410, 위 y 25(화이트보드 받침 아래 벽 걸레받이 위). 명패와 같은 폰트·패딩(P3a §4.3), `max-width: calc(80 * var(--k) * 1px)`, 말줄임. 회의 중 = `background: var(--office-alert); color: var(--office-ol)`(대비 11.0 / 다크 13.8), 없을 때 = 명패와 같은 `--office-label-bg`/`-fg`. 정보는 회의실 버튼 접근 이름이 가진다.

### 2.7 클릭 대상

| 버튼 | 영역(ap) | 접근 이름 | 동작 |
|---|---|---|---|
| **회의실** `<button class="office-hit-meeting">` | (356, 32)~(463, 132) — 화이트보드·램프·테이블·좌석 포함 | 회의 중: `"회의실 — {회의 이름} 진행 중, 안건 {키 또는 '프로젝트 전반'}, 참석 {n}명, {m}분째"` / 없음: `"회의실 — 진행 중인 회의 없음"` | 패널 "회의실" 모드(§2.8). `aria-controls="ai-office-panel"` + `aria-expanded` |
| **좌석 아바타** (참석자마다) | (sx−2, sy)~(sx+18, sy+16), 입석은 (x−2, y)~(x+18, y+24) | P3a §4.4 이름 + `", 회의 중 — {회의 이름}"` | 그 사람 개인 오피스. 회의실 버튼 **위**(z-index)에 둔다 |

- 참석자가 회의실에 있으면 **버튼은 좌석 쪽 하나**, 빈 책상은 포인터 전용 영역(P3a §4.4 서기 규칙과 동일 — 탭 순서 중복 방지).
- 좌석 hover/focus 시 그 사람의 **명패를 머리 위에 임시로 띄운다**(HTML, 명패 스타일, 가운데 sx+8, 아래끝 sy−1, 포인터 이벤트 없음). 회의실엔 이름표를 상시 두지 않는다(108ap에 8개는 겹친다) — 누가 누구인지는 hover·패널·접근 이름으로.
- 회의 run이 WAITING_APPROVAL이면 진행자 ❗ 링크(`office-hit-alert`, ALERT 영역 사방 2ap 확장). 탭 순서는 진행자 좌석 버튼 바로 다음.

### 2.8 패널 "회의실" 모드 (P3a §5 확장)

`PanelTarget`에 `{ kind: "meeting" }` 추가. 헤더·섹션·포커스·Esc 규칙은 P3a §5.2·§5.4 그대로.

```
┌──────────────────────────────────────┐
│ ▓▓ 픽셀 헤더 띠 ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ │
│ ┌────────┐  회의실                [X] │
│ │화이트  │  [UsersRound] 착수/계획 회의│
│ │보드 ×2 │  [● 진행 중 12분] (Lozenge) │
│ └────────┘                             │
│ ── 진행 중인 회의 ──────────────────── │
│ 종류   [UsersRound] 착수/계획 · 수동   │
│ 안건   ALM-42 (링크) / 프로젝트 전반   │
│ 진행자 [ClipboardPen] 매니저봇         │
│ 시작   12분 전 (14:03)                 │
│ [실행 상세 →]                          │
│ ── 참석자 (5) ──────────────────────── │
│ [초상] 매니저봇  매니저  [진행자]    → │
│ [초상] 기획봇    기획                → │
│ [초상] 백엔드봇  백엔드  [⚠ 자리에 있음·승인 대기] → │
│ ── 회의록 ─────────────────────────── │
│ [게시판에서 회의록 보기 →]             │
└──────────────────────────────────────┘
```

- 헤더 초상: `WHITEBOARD_ACTIVE`(없으면 `_IDLE`) 가운데 32×22 크롭 ×2(게시판 초상과 같은 틀). 제목 `h2` "회의실". 부제: 회의 중이면 `AgentRunTypeGlyph`(기존, 아이콘+텍스트)로 회의 이름, 없으면 "진행 중인 회의 없음".
- 상태 Lozenge: 회의 중 `appearance="info"` + `Users` 12px + "진행 중 {n}분"; WAITING_APPROVAL이면 기존 `AgentRunStatusLozenge`(승인 대기).
- **진행 중인 회의** `<dl>`(P3a §5.3 현재 작업과 같은 그리드): 종류(`AgentRunTypeGlyph` + ` · 자동/수동`은 run 정보가 있으면), 안건(이슈 링크 `?issue=KEY` / "프로젝트 전반"), 진행자(`AgentRoleGlyph` 12 + 이름), 시작(상대 + 절대 `title`, `components/time.ts`). 버튼 `Button variant="secondary" size="small"` `History` + "실행 상세" → `/ai-office/runs/:runId`.
- **참석자 (n)**: `<ul>`, 행 = `<button>` 하나(행 전체, 그 사람 개인 오피스로 패널 전환 — 포커스는 새 `h2`로). 행 내용: 16×16 초상 ×2(`OfficePortrait` 재사용), 이름, `AgentRoleGlyph`, 진행자면 `Badge appearance="brand"` "진행자"(DS `Lozenge`에는 brand가 없다 — 0.11.0 실측. 역할 라벨이지 상태 값이 아니라 아이콘+텍스트 규약 대상 아님). §2.2 규칙 2로 책상에 남은 사람은 `AgentStatusLozenge`(승인 대기/차단됨) + " · 자리에 있음". 비활성 참석자는 행을 버튼으로 만들지 않고 text-subtle "· 비활성".
- **회의록**: `Button variant="ghost" size="small"` `FileText` + "게시판에서 회의록 보기" → 패널을 게시판 모드로.
- **회의 없음:** "진행 중인 회의 섹션" 자리에 "지금 진행 중인 회의가 없습니다"(text-subtle) + 기존 회의 소집 진입점과 **같은 권한 조건**일 때만 `Button variant="secondary" size="small"` `UsersRound` + "회의 소집"(기존 `MeetingConveneModal`을 연다). 참석자 섹션은 숨기고, 회의록 버튼은 남긴다.
- 열려 있는 동안 회의가 끝나면(폴링) 내용이 "회의 없음"으로 바뀐다 — 패널을 닫지 않는다.

### 2.9 팀 카드·요약 (캔버스의 텍스트 동등성 유지)

- 회의실에 있는 참석자 카드: 이슈 줄 위에 한 줄 추가 — `AgentRunTypeGlyph`(회의 종류 아이콘) + "회의 중 · {회의 종류 라벨} · {안건 키 또는 '프로젝트 전반'}". §2.2 규칙 2로 자리에 남은 참석자는 "회의 불참(승인 대기 처리 중)" 대신 **표기하지 않는다**(상태 Lozenge가 이미 말한다).
- 캔버스 시각 숨김 요약(P3a §10) 뒤에 `", 회의 중 {n}"`(0이면 생략). `AgentPersonaState`에 새 값을 **추가하지 않는다** — 회의 참석은 run 상태가 아니라 위치다. 파생 함수 `meetingSeatOf(persona, activeMeeting)`(officeModel)로 분리.

---

## 3. 게시판 확장 — "지금 뭘 만드는 중"

### 3.1 위치

게시판 모드 패널(P3a §5.5 / 현 `BoardBody`)의 **맨 위 섹션**, 기존 "회의록"·"최근 종결" 위. 부제 문구를 "개발 목표 · 회의록 · 최근 작업 보고서"로.

### 3.2 섹션 "지금 만드는 것" (`<h3>` + 개수)

```
── 지금 만드는 것 (3) ──────────────────
[Zap] 결제 모듈 개편            [◐ 진행 중]
      ALM-12 · ▰▰▰▰▰▰▱▱▱▱ 7/12 완료
      [⌨] AI 2명 작업 중
[Zap] 온보딩 가이드              [○ 할 일]
      ALM-30 · ▱▱▱▱▱▱▱▱▱▱ 0/4 완료
[Zap] 검색 개선                  [✓ 완료]
      ALM-7  · ▰▰▰▰▰▰▰▰▰▰ 5/5 완료
완료된 목표 2개 더 보기
```

행 구성(`<li>`, 행 자체는 버튼 아님):
1. 1행: 에픽 타입 아이콘(이슈 타입 레지스트리의 아이콘 — 기존 `typeIcons` 경유) + **제목**(= `?issue=KEY` 링크, 2줄 말줄임) + 오른쪽 상태(기존 이슈 상태 글리프 — 아이콘+텍스트, `statusIcon()`/Lozenge 기존 컴포넌트 그대로).
2. 2행: 이슈키(mono, text-subtle) · `PixelProgress`(§3.3) · "{done}/{total} 완료"(font-size-75). 하위 0개면 진행바 대신 text-subtle "하위 이슈 없음".
3. 3행(조건부): 이 에픽 또는 그 하위 이슈를 `currentRun.issueKey`로 가진 활성 페르소나가 있으면 `Keyboard` 12px + "AI {n}명 작업 중"(n = 그런 페르소나 수). 호버 `title`에 이름 나열. 캔버스의 "누가 무엇을" 과 게시판의 "무엇을 위해"를 잇는 줄.

### 3.3 `PixelProgress` — 도트 진행바 (로컬 컴포넌트, 신규)

- 10칸 고정. 칸 = 8×8 CSS px(패널 안이라 k와 무관한 고정 크기), 칸 사이 2px, 바깥 테두리 2px `--office-ol`, 모서리 2px 계단 노치(`clip-path`, P3a 카드 프레임과 같은 모양). 전체 폭 = 10·8 + 9·2 + 2·2 + 안쪽 여백 2·2 = 106px.
- 채움 칸 수 = `round(done/total × 10)`, 단 **0 < done < total이면 최소 1칸·최대 9칸**(시작했는데 빈 바 / 덜 끝났는데 꽉 찬 바 방지).
- 색: 채움 `--office-leaf2`, 빈 칸 `--office-paper2`(라이트 대비 3.68 / 다크 3.96 — 1.4.11 비텍스트 3:1 ✓, 계산값). 완료(done = total, total>0)면 채움 전체를 `--office-leaf2` 그대로 + 행의 상태 글리프가 "완료"를 말한다.
- 마크업: `<span role="progressbar" aria-valuemin="0" aria-valuemax={total} aria-valuenow={done} aria-label="{에픽 제목} 진행">` 안에 칸 10개 `<i aria-hidden>`. 옆의 "7/12 완료" 텍스트가 시각 정보의 텍스트 병기.
- **혼용 규칙 정정(P3a §5.2):** 패널 안 픽셀 요소 = 헤더 띠 · 초상 액자 · **도트 진행바** 3가지. 진행바는 캔버스 세계 표식(게시판 = 사무실 소품)이라 픽셀로 둔다. DS `ProgressBar`를 쓰지 않는 이유: 사용자 요구가 "도트 진행바"이고, DS 것은 매끈한 바라 게시판 초상·헤더 띠와 결이 어긋난다. 다른 화면으로 번지지 않게 `office/` 로컬에만 둔다.

### 3.4 데이터 (백엔드 불필요 — 구현 노트)

- 소스: jiraStore 파사드의 `listIssues(projectId)` + `listIssueTypes()` + 프로젝트 워크플로 상태(완료 판정). 새 백엔드 API·필드 없음.
- **목표 = 타입 계층이 `epic`인 이슈**(`typeLevel(types, issue.type) === "epic"`, 타임라인과 같은 판정). 에픽 타입이 하나도 없으면 폴백: `parentId === null`이면서 하위가 1개 이상인 이슈.
- **진행 = 하위 전체**(parentId 체인을 따라 내려간 모든 자손, 에픽 자신 제외, 방문 집합으로 순환 방지). done = 상태 kind가 `complete`인 자손 수(`statusKind()`).
- 정렬: 상태 kind `active` → `new` → `complete`, 같은 그룹은 "AI 작업 중 수" 내림차순 → 키 번호 오름차순. 기본 **완료 아닌 것 최대 5개** + 완료 에픽은 접어서 "완료된 목표 {n}개 더 보기"(같은 자리에서 펼침). 완료 아닌 것이 5개를 넘으면 "목표 {n}개 더 보기".
- 로드 시점: 게시판 패널을 **열 때 1회**, 열려 있는 동안 **60초마다** 다시(사무실 10초 폴링과 분리 — 이슈 목록은 무겁고 자주 안 바뀐다). 탭 숨김이면 멈춤.
- 상태: 로딩 = 섹션 자리 `Spinner size="small" label="목표를 불러오는 중"`(나머지 섹션은 즉시 표시) / 오류 = `<p role="alert">` "목표를 불러오지 못했습니다" + `Button variant="secondary" size="small"` "다시 시도" / 빈 = "아직 목표(에픽)가 없습니다"(text-subtle).
- 게시판 버튼 접근 이름 정정: `"게시판 — 진행 중 목표 {n}개, 회의록 {m}건, 최근 작업 보고서 {k}건"`. 목표 수는 패널을 한 번이라도 연 뒤에만 알 수 있으므로, 모르면 목표 부분을 뺀다.

---

## 4. 잡동사니 애니 (귀여움 — 전부 오리지널, 장식)

모두 `aria-hidden`인 SVG 안 장식이다. 정보가 담긴 것은 커피 팝(비용)과 고양이 "야옹"(장식이지만 클릭 결과라 알림) 두 가지뿐이고, 둘 다 텍스트로 전달한다.

### 4.1 유휴 봇 커피 산책

- **간격:** 이전 산책이 끝난 뒤 **60~120초 균등 랜덤**. 동시에 **1명만**.
- **대상:** 상태 IDLE이고 회의 참석 아님, 패널에 선택돼 있지 않음, hover·focus 중 아님, 직전 산책자 아님. 없으면 다음 간격을 다시 뽑는다.
- **경로(타일 그리드 위 직각 3구간):** 유휴 자리 (sx, sy) → (sx, 26) 위로 → (328, 26) 옆으로 → (328, 18) 위로. 복귀는 역순. 복도 y 26은 게시판(y ≤ 25)을 지나지 않고 러그 위(발끝 y 49 < 50)로 다닌다(검증함). 편도 44~156ap.
- **속도·프레임:** 2ap/125ms = 16ap/s(1타일/초 — 느긋하게). 구간마다 `transform` 전이를 `steps(거리/2)`, 시간 = 거리/16초. 다리 2프레임(`WALK_A`/`WALK_B`) 250ms 루프(프레임당 125ms, 한 걸음 = 한 계단과 동기). **위로 가는 구간은 뒷모습**(`AVATAR_BACK` + 다리 행), 옆·아래는 정면 걷기(옆모습 스프라이트는 만들지 않는다 — 6롤×액세서리 비용 대비 효과 작음).
- **커피 머신 앞(1600ms):** 뒷모습 서기 정지 + 머신 위 `STEAM_A`/`_B` 400ms 2프레임 (333, 5). 머신의 화면(`G`)을 200ms 간격으로 한 번 깜빡(ON→OFF→ON).
- **복귀:** 정면 걷기 + `CUP`을 오른손에 (ax+12, ay+14). 자리 도착 후 **8초 동안 컵을 든 채** 숨쉬기(컵도 1ap 같이 들썩), 그다음 컵 사라짐(즉시).
- **끼어들기:** 산책 도중 폴링으로 그 사람 상태가 IDLE이 아니게 되거나 회의 참석자가 되면 **산책 즉시 취소** → 현재 좌표에서 새 목표로 P3a 640ms 8계단 이동(컵도 즉시 사라짐).
- **클릭:** 히트 버튼은 **유휴 자리에 고정**(움직이는 버튼은 키보드 포커스를 흔든다). 걷는 아바타는 `pointer-events:none`. 빈 유휴 자리를 눌러도 그 사람이 열린다.
- 킬 스위치 ON이면 산책 없음(모두 멈춘 사무실 — 배너와 결이 맞게).

### 4.2 커피 머신 클릭 → "오늘 커피값" 팝

- 버튼 `<button class="office-hit-coffee">` 영역 (326, 10)~(345, 33). 접근 이름 `"커피 머신 — 오늘 AI 비용 {$x.xx}"`(정보가 이름에 이미 있다).
- 누르면 커피 머신 **아래**에 픽셀 말풍선(P3a §4.2 `.office-bubble` 스타일 재사용, 꼬리가 **위**, 꼬리 x = 336). 상자 오른쪽 끝을 x 348에 맞추고 왼쪽으로 자란다(칸막이 352를 넘지 않음), 위 y 35, `max-width: calc(96 * var(--k) * 1px)`. 2행:
  - 1행: `오늘 커피값 $1.24`
  - 2행(재미 카피, 오늘 비용 기준): `$0` "아직 한 잔도 안 마셨어요" / `< $1` "가볍게 한 잔" / `< $5` "적당히 마시는 중" / `≥ $5` "오늘은 카페인 과다!" / 이달 상한이 있고 이달 비용 ≥ 상한의 90%면 우선 "이달 원두가 거의 떨어졌어요"
  - 오늘 비용 = `todayCostTotal(personas)`(이미 있는 합계 — 요약 바 1번과 같은 값). 이달 = `budget.platformMonthToDateUsd`/`monthlyCapUsd`.
- 동시에 시각 숨김 `aria-live="polite"` 영역(P3a §10의 것 재사용)에 `"오늘 커피값 $1.24 — 적당히 마시는 중"`.
- 닫힘: 5초 뒤 자동 / 다시 누르면 / Esc / 다른 캔버스 버튼 클릭. 포커스는 버튼에 머문다. `pointer-events:none`(밑의 유휴 봇 클릭을 막지 않음). 등장 `opacity` `var(--chanho-transition-base)`, reduced-motion이면 즉시.
- 킬 스위치 ON: 머신 전원등(`px-coffee-R`)을 `--office-metal2`로(꺼짐), 1행 그대로, 2행 "커피 머신 전원이 꺼져 있어요 (킬 스위치)".

### 4.3 식물 잎 흔들림

- `PLANT` ↔ `PLANT_SWAY`(0~4행 1ap 오른쪽) 두 벌을 겹쳐 두고 **CSS만**으로: 긴 주기 안에서 흔들림 프레임을 짧게 두 번 보인다. `@keyframes office-sway { 0%,100%{opacity:0} 1%,2.4%{opacity:1} 2.5%,3.9%{opacity:0} 4%,5.4%{opacity:1} 5.5%{opacity:0} }`(흔들 프레임 레이어에, `steps(1)`).
- 주기: 화분마다 다르게 — 왼쪽 아래 **23s**, 휴게 **29s**, 회의실 **31s**(서로 소수라 동시에 흔들리는 일이 드묾). 한 번 흔들림 ≈ 0.4초 × 2.
- JS 없음. reduced-motion: 레이어 숨김.

### 4.4 창밖 — 라이트 구름 / 다크 별똥별

- **구름(라이트):** 창마다 `CLOUD` 1개, 위쪽 두 칸 유리 영역(창 원점 + (2,2)~(29,6))에 `clipPath`. 왼쪽 밖(x−12)에서 오른쪽 밖(x+30)으로 `translateX` **steps(21)**(2ap씩), 주기 **48s**(창2는 `animation-delay: -21s`로 위치를 엇갈림). 창살(`M`·`K`)이 위에 칠해져 창틀 뒤로 지나간다. 다크에선 숨김.
- **별똥별(다크):** 창 하나에만(창1), 유리 전체 영역 clip. 주기 **71s** 안에서 0~0.85% 구간(≈600ms)만 보이며 (x+12, y+2) → (x+2, y+8)로 `steps(6)` 대각 이동, 나머지는 `opacity:0`. 창2는 주기 **97s**로 따로(드물게 한 번씩). 라이트에선 숨김.
- 테마 전환은 CSS만: `.office-sky-day`/`.office-sky-night`를 `[data-theme="dark"] .ai-office` 스코프로 `display` 전환. JS 없음.
- reduced-motion: 구름은 **정지 상태로 한 자리**(창1 (x+8), 창2 (x+18))에 보이고, 별똥별은 숨김.

### 4.5 작업 중 이펙트 (땀방울·전구·음표)

- 대상: RUNNING이고 자기 책상에 앉아 있는 페르소나. 위치는 머리 오른쪽 — 명패·P3a 말풍선·돋보기와 안 겹치는 자리(검증함):

| 에셋 | 크기 | 좌표(셀 원점 기준) |
|---|---|---|
| `FX_SWEAT` | 4×5 | (x0+31, y0+4) |
| `FX_BULB` | 7×8 | (x0+31, y0+0) |
| `FX_NOTE` | 7×8 | (x0+31, y0+0) |

- **간격:** 다음 이펙트까지 **8~15초 균등 랜덤**, 동시 **최대 1개**, 직전 대상 제외.
- **종류 가중치:** 그 run의 `attempt ≥ 2`(재시도 중)면 SWEAT 70% · BULB 15% · NOTE 15% — 진땀 흘리는 모습이 사실과 맞게. 그 외 BULB 45% · NOTE 35% · SWEAT 20%.
- **수명 1600ms:** 등장 즉시 → 400ms마다 1ap 위아래(2프레임 통통, P3a ❗와 같은 방식) → 사라짐 즉시. 전부 `transform`/`opacity`.
- WAITING_APPROVAL·BLOCKED·REVIEW(돋보기)는 대상에서 빼지 않되 좌표 충돌이 있는 ❗·Zz 상태는 애초에 RUNNING이 아니라 자동 제외된다.
- reduced-motion: 없음.

### 4.6 사무실 고양이 — **제안(채택 여부는 사용자 결정)**

제안 이유: 사람이 없는 새벽·유휴 시간에도 사무실이 살아 있어 보이게 하는 가장 싼 장치. 정보 0이라 해가 없고, 끄기 쉽다.

- 에셋 4벌(부록 B): `CAT_SLEEP_A`/`_B`(숨쉬기), `CAT_STRETCH`(기지개), `CAT_AWAKE`(앉아서 정면). 털색은 테마 무관 주황(사람 색처럼 밤에도 같다).
- 위치 (285, h−32) — 소파 왼쪽 쿠션 위(검증: 소파와 겹침 = 올라가 있음).
- 루프: 평소 A/B **2000ms** 숨쉬기(CSS). **45~90초 랜덤**마다(디렉터) `CAT_STRETCH` 1200ms → 다시 자기.
- 클릭: `<button class="office-hit-cat">` 영역 (283, h−32)~(302, h−20)(k=2에서 40×24 CSS — §6), 접근 이름 `"사무실 고양이"`. 누르면 `CAT_AWAKE` 2초 + 머리 위 픽셀 말풍선 "야옹"(1행, 꼬리 아래, 왼쪽 끝 x 283) + live 영역 `"고양이: 야옹"`. 2초 뒤 다시 잠. 연속 클릭 3회 이상이면 문구 "…야옹?"(장난 한 줄).
- 탭 순서 **맨 끝**(모든 페르소나·링크 뒤) — 업무 동선을 끼어들지 않게.
- reduced-motion: 숨쉬기·기지개 없음(A 정지), 클릭 반응(깸 + "야옹")은 상태 변화라 유지.
- 끄기: 로컬 상수 `OFFICE_CAT = true` 하나. 사용자가 거절하면 false로 두고 에셋만 남긴다(스펙은 유지).

---

## 5. 성능·절제 규칙

### 5.1 동시 애니 예산 (P3a 루프 제외, 장식 추가분)

| 종류 | 동시 최대 | 방식 |
|---|---|---|
| 미니 말풍선 | 3 | JS 스폰 + CSS 애니 |
| 산책 봇(+컵·김) | 1 | JS 구간 체이닝 + CSS 전이 |
| 작업 이펙트 | 1 | JS 스폰 + CSS 애니 |
| 고양이 | 1 | CSS 루프 + JS 기지개 |
| 식물 흔들림 | 3(화분 수) | CSS만 |
| 하늘 | 2(창 수) | CSS만 |
| **합계** | **≤ 10** (+ 커피 팝·고양이 말풍선은 클릭 반응, 수명 ≤ 5초) | |

- 새로 만드는 모든 애니는 `transform`(정수 ap 이동)·`opacity`만. `filter`·`box-shadow`·레이아웃 속성 애니 금지. `will-change`는 쓰지 않는다(요소가 작고 짧음 — 레이어 남발 방지).
- SVG 경로는 모듈 로드 시 1회 memo(P3a §2.6-4) — 스폰은 이미 만든 path를 `<use>` 또는 memo된 `<PixelSprite>`로 꽂기만 한다.

### 5.2 JS 타이머 구조 — "앰비언트 디렉터" 1개

- `useOfficeAmbience()` 훅 하나가 **`setTimeout` 체인 하나**로 모든 랜덤 이벤트(미니 말풍선 스폰·산책 시작·작업 이펙트·고양이 기지개)의 "다음 예정 시각"을 관리한다(가장 이른 것에 맞춰 한 번만 예약). 요소마다 `setInterval`을 두지 않는다.
- **10초 폴링과 독립** — 폴링은 데이터만 바꾸고, 디렉터는 매 발화 때 **최신 스냅샷**(ref)을 읽어 대상 자격을 다시 판정한다. 폴링이 디렉터를 리셋하지 않는다(애니가 10초마다 끊기지 않게).
- 스폰된 장식의 수명은 CSS `animationend`/`transitionend`로 끝내고, 안전장치 타임아웃만 둔다.
- `rng`·`now`를 주입받아 테스트에서 가짜 타이머 + 고정 난수로 결정적으로 검증.

### 5.3 멈춤 조건

| 조건 | 동작 |
|---|---|
| `prefers-reduced-motion: reduce` | 디렉터 시작 안 함. CSS 루프 전부 정지(§5.4 표) |
| `document.hidden` | 디렉터 정지, 떠 있던 장식 즉시 제거. 복귀 시 새 간격부터 |
| 스테이지가 화면 밖(`IntersectionObserver`, 임계 0) | 디렉터 정지 + `.ai-office-room`에 `is-offscreen` → CSS 애니 `animation-play-state: paused` |
| 팀 카드 탭 선택 | 캔버스가 안 보이므로 위와 같음 |
| 첫 데이터 전(로딩) | 시작 안 함 |
| 킬 스위치 ON | 산책·작업 이펙트 없음(멈춘 사무실). 미니 말풍선·고양이·하늘·식물은 유지(회의 run은 킬 스위치에서 이미 멈춰 있을 것) |

### 5.4 reduced-motion 정리 (P3a §8.3 확장)

| 요소 | reduced-motion에서 |
|---|---|
| 미니 말풍선 | 진행자 위 `DOTS` 1개 정지 |
| 회의실 자리 이동 | 즉시(P3a 규칙) |
| 산책 | 없음 |
| 커피 팝 | 즉시 표시·즉시 사라짐(정보는 그대로) |
| 식물 | 정지(기본 프레임) |
| 구름 | 정지 1개씩 / 별똥별 숨김 |
| 작업 이펙트 | 없음 |
| 고양이 | 자는 A 정지, 클릭 반응만 유지 |

---

## 6. 접근성 (WCAG 2.2 AA — P3a §10 확장)

**탭 순서(정정):** 뷰 탭 → 실행 기록 → 승인 인박스 → 요약 바 → (캔버스) **게시판 → 회의실 → 커피 머신** → 페르소나 버튼들(P3a §1.5 정렬 순 — 회의실에 앉아 있어도 순서는 정렬 인덱스, 각 버튼 뒤 그 사람의 ❗ 링크, 진행자 ❗는 진행자 버튼 뒤) → **고양이** → 패널.

**라이브 알림(추가, polite, 전이 시 1회):**
- 회의 시작: `"{회의 이름}이 시작됐습니다 — 참석 {n}명"`(조사는 기존 `subjectJosa` 패턴처럼 받침 판정).
- 회의 종료: `"{회의 이름}이 끝났습니다"`.
- 커피 팝·고양이 "야옹"은 클릭한 사람에게 결과를 들려주는 용도(§4.2·§4.6).
- 그 밖의 장식(산책·이펙트·말풍선)은 알리지 않는다.

**동등 대안:** 회의 참석 = 팀 카드 "회의 중" 줄 + 좌석 버튼 접근 이름 + 회의실 버튼 접근 이름 + 패널 명단. 목표 진행 = 텍스트 "n/m 완료" + progressbar 역할. 장식 애니는 전부 정보 없음.

**대비(계산값):**

| 조합 | 비 | 기준 |
|---|---|---|
| 회의실 표찰(회의 중) 라이트 `#2B2233`/`#FFD84A` | 11.00 | 텍스트 4.5 ✓ |
| 회의실 표찰(회의 중) 다크 `#120E18`/`#FFD84A` | 13.77 | ✓ |
| 미니 말풍선 외곽선 vs 채움 라이트 / 다크 | 14.38 / 15.01 | 비텍스트 3 ✓(장식이지만 식별 경계 확보) |
| 도트 진행바 채움 vs 빈칸 라이트 `#3E7D33`/`#E6DCC4` | 3.68 | 1.4.11 3 ✓ |
| 도트 진행바 채움 vs 빈칸 다크 `#2A5626`/`#B8B09B` | 3.96 | ✓ |
| 포커스 링 vs 카펫 라이트 `#2B2233`/`#B9C7D6` · 다크 `#FFE066`/`#2F3A52` | 8.85 · 8.72 | 비텍스트 3 ✓ |
| 구름 vs 하늘 `#FFFFFF`/`#BFE6F2` | 1.33 | 순수 장식(정보 없음) — 기준 대상 아님 |

- 깜빡임: 가장 빠른 신규 루프는 걷기 125ms/프레임이지만 **다리 몇 픽셀의 모양 변화**(밝기 플래시 아님, 면적 극소) — 2.3.1 일반 플래시 임계 대상 아님. 커피 머신 화면 깜빡임은 1회(200ms × 2)라 3회/초 미만.
- 히트 영역: 회의실·커피·고양이·좌석 버튼 전부 k=2에서 ≥ 24×24 CSS(2.5.8) ✓(고양이 20×11ap → 40×22 CSS: **세로 22 < 24** → 영역을 (283, h−32)~(302, h−20)으로 12ap = 24 CSS px로 잡는다).
- 포커스된 버튼이 미니 말풍선·표찰에 가리지 않게: 장식 레이어는 SVG(아래), 버튼은 HTML(위). 표찰·커피 팝·"야옹"은 `pointer-events:none` + 포커스된 버튼 `z-index`가 위(P3a §10 규칙).

---

## 7. 팔레트·문자→색 추가 (P3a §2.4·§2.5 확장)

**새 `--office-*` 쌍**(hex는 `ai-office.css` 정의 블록에만):

```css
.ai-office {
  --office-carpet:#B9C7D6; --office-carpet2:#A3B3C5;
  --office-cloud:#FFFFFF;  --office-cloud2:#DDF1F8;
  /* 테마 무관(캐릭터 팔레트 블록에) — 고양이 */
  --office-cat:#E89A4A; --office-cat2:#C0762E; --office-cat-belly:#FFF8E7; --office-cat-nose:#E3A7A0;
}
[data-theme="dark"] .ai-office {
  --office-carpet:#2F3A52; --office-carpet2:#27314A;
  /* cloud는 다크에서 쓰지 않지만 쌍 규칙상 같은 값으로 둔다 */
  --office-cloud:#FFFFFF;  --office-cloud2:#DDF1F8;
}
```

그 밖의 신규 에셋 색은 **기존 변수 재사용**(`--office-bubble-bg`·`-alert`·`-leaf2`·`-glass`·`-fabric` 등).

**새 계열과 문자 → 색**(스프라이트마다 계열 하나, 같은 문자도 계열마다 다름 — P3a 규약):

| 계열 | 에셋 | 문자 → 변수 |
|---|---|---|
| `char`(기존) | `AVATAR_BACK`·`ACC_BACK`·`WALK_*` | P3a §2.5 캐릭터 열 그대로 |
| `furn2` | `MEETING_TABLE`·`CHAIR_HOST`·`CHAIR_BACK` | K ol · W wood1 · w/x wood2 · y wood3 · M metal2 · m metal1 · F fabric · f fabric2 · **A alert(금테)** · p paper · q paper2 · c wood3(커피) |
| `wb` | `WHITEBOARD_*` | K ol · m metal1 · M metal2 · H hi(판면) · F fabric2(글줄) · R red · Y alert2 · L leaf2 |
| `lamp` | `MEETING_LAMP_*` | K ol · R red · H hi · m/M metal2 |
| `note` | `POSTIT` | K ol · Y alert · y alert2 |
| `carpet` | `FLOOR_CARPET` | a carpet · b carpet2 |
| `mb` | `MB_FRAME`+글리프 | K ol · B bubble-bg · Y alert · H hi · M metal2 · L leaf2 · R red · F fabric · p paper · G glass |
| `puff` | `MB_PUFF` | K ol · B bubble-bg |
| `fx` | `FX_*` | K ol · G glass · H hi · Y alert · M metal2 · F fabric |
| `item` | `CUP`·`STEAM_*` | K ol · c wood3 · p paper · H hi |
| `sky` | `CLOUD`·`METEOR` | W cloud · w cloud2 · q sky2 · H hi |
| `plant`(기존) | `PLANT_SWAY` | P3a 화분 열 |
| `cat` | `CAT_*` | K ol · O cat · o cat2 · W cat-belly · P cat-nose |

`pixel.ts`의 `Family`·`PAINT_ORDER`에 위 계열을 추가한다(칠 순서: 밝은 면 먼저, `K` 마지막).

---

## 8. 데이터 요구·구현 노트

| 항목 | 요구 | 없을 때 디자인 처리 |
|---|---|---|
| `activeMeeting` | P3e 백엔드 추가분(리드 공지 shape) | 회의실 빈 방 |
| 진행자 | **`attendeePersonaIds[0]` = 진행자** 순서 보장, 또는 `hostPersonaId` 추가 — 백엔드와 확정할 것 | 정렬 첫 참석자를 진행자로 |
| 회의 run의 상태 | 진행자 `currentRun`(id = runId)에서 읽는다 — 진행자의 currentRun이 회의 run이 아니면 RUNNING으로 간주 | ❗/Zz 연출 생략 |
| 목표(에픽) | 없음 — jiraStore 기존 함수(§3.4) | — |
| 오늘 커피값 | 없음 — `todayCostTotal` | — |

구현 체크(프론트):
- `ROOM_W` 464, 배경 memo 키에 폭 포함 불필요(상수), 높이 키 그대로.
- `officeModel`: `meetingSeatOf`, `meetingSeats(activeMeeting, personas)`(§2.3 순서), `epicGoals(issues, types, statuses, personas)`, `coffeeCopy(todayUsd, budget)` — 전부 순수 함수, 단위 테스트 대상.
- `useOfficeAmbience({ personas, activeMeeting, rng, now })` — 디렉터(§5.2). 테스트: 가짜 타이머로 "동시 3개 상한", "직전 대상 제외", "reduced-motion이면 스폰 0", "IDLE 아니게 되면 산책 취소".
- 캔버스 테스트(jsdom)는 애니 대신 **구조**를 검증: 회의 중 참석자 좌석 위치 속성, 빈 책상 포스트잇, 버튼 접근 이름, 표찰 문구.

---

## 9. 레퍼런스 없음 — 임시 적용 목록 (무음 누락 금지)

참고 캡처 없는 오리지널 연출이라 아래는 디자이너 판단. 도그푸딩 후 조정 대상.

1. 회의실 = 방 오른쪽 확장(러그 승격 기각 — §0 근거). P3a §12-9 "휴게 러그를 회의 자리로" 후속 안을 **대체**.
2. 좌석 8 = 먼 쪽 5 + 가까운 쪽 3, 상석 = 먼 쪽 가운데 금테 의자.
3. 뒷모습 스프라이트 신설(가까운 쪽 좌석·위로 걷기·커피 따르기 공용). 옆모습은 만들지 않음 — 옆으로 걸을 때도 정면.
4. 회의실엔 상시 이름표 없음 — hover/focus 때만 임시 명패.
5. 미니 말풍선 종류별 풀과 가중치, 수명 2000ms·간격 600~1400ms·최대 3.
6. 승인 대기·차단 참석자는 회의실로 가지 않고 책상에 남음(§2.2-2).
7. 회의실 클릭 = 팝오버 대신 **패널 모드** — 게시판과 같은 동작, 명단·링크가 길어 팝오버에 맞지 않음. 커피는 짧은 정보라 캔버스 안 픽셀 말풍선.
8. 도트 진행바를 패널 픽셀 요소로 허용(혼용 규칙 3번째).
9. 목표 = 에픽 계층, 진행 = 모든 자손 기준, 완료 아닌 것 5개 + 접기.
10. 작업 이펙트 땀방울은 재시도(attempt ≥ 2)에 가중 — 장식이지만 사실과 어긋나지 않게.
11. 고양이는 제안(§4.6) — 채택 전까지 결정 대기.
12. 매니저 보고도 회의실에 앉힘(혼자, 서류 말풍선).

---

## 10. 제출 전 체크 (product-design §7)

- [x] 색: 캔버스는 `--office-*`(신규 쌍은 라이트·다크 함께), 캔버스 밖은 `--chanho-*`. 예외 상수 명시: 방 폭 464, 도킹 1380, 진행바 칸 8px, 루프·간격 상수(§2.5·§4)
- [x] 레퍼런스 없음 목록(§9)
- [x] 대비 계산(§6)
- [x] 키보드 순서·포커스·Esc(§6, 패널은 P3a §5.4)
- [x] 색만으로 구분 안 함(회의 = 위치 + 표찰 텍스트 + 카드 줄, 진행 = 텍스트 병기)
- [x] 라이트/다크 렌더 확인(PNG) + 겹침 자동 검사 `errors: none`
- [x] 로딩·빈·오류(목표 섹션 §3.4, 회의 없음 §2.8)
- [x] reduced-motion 전 요소 표(§5.4)
- [x] 핸드오프 항목(레이아웃·DS 이름·상태·접근성·레퍼런스 없음·DS 확장) — DS 필수 확장 없음, 로컬 `PixelProgress`만

---

## 부록 B. 신규 스프라이트 매트릭스 원문

표기: 한 글자 = 1ap, `.` = 투명. 문자 → 색은 §7 표. `sprites_p3e.py --dump`로 생성한 원문(손으로 고치지 말 것 — 스크립트를 고치고 다시 뽑는다).
- `MEETING_LAMP_OFF` = `MEETING_LAMP_ON`에서 `R`·`H` → `m`.
- 뒷모습 앉음(가까운 쪽 좌석) = `AVATAR_BACK` 0~15행 + 뒷모습 액세서리. 뒷모습 걷기 = `AVATAR_BACK`에 `WALK_A/B`의 18~22행을 덮음.
- 뒷모습 액세서리: DESIGNER·FRONTEND·BACKEND·OPS는 P3a 앞모습 레이어 그대로(좌우 대칭 모자), REVIEWER는 없음(안경은 뒤에서 안 보임 — 셔츠색이 구분), PLANNER만 아래 전용 레이어.
- 미니 말풍선 완성형 = `MB_FRAME` 위에 `MB_{글리프}`를 (2,1)부터 문자 단위로 덮어씀.

#### `AVATAR_BACK` — 16×24 — 계열 `char` — 뒷모습 서기 16×24 — 회의 앞줄(0~15행)·위로 걷기·커피 따르기

```text
................
.....KKKKKK.....
...KKHHHHHHKK...
..KHHHHHHHHHHK..
..KHHHHHHHHHHK..
..KHHHHHHHHHhK..
..KHHHHHHHHHhK..
..KHHHHHHHHHhK..
..KSHHHHHHHHSK..
..KShHHHHHHhSK..
...KhhhhhhhhK...
....KKSSSSKK....
....KCCCCCCK....
...KCCCCCCCCK...
..KCKCCCCCCKCK..
..KCKCCccCCKCK..
..KcKCCccCCKcK..
..KSKccccccKSK..
...KKPPPPPPKK...
....KPPPPPPK....
....KPPKKPPK....
....KPpKKpPK....
...KKKK..KKKK...
................
```

#### `ACC_BACK.PLANNER` — 16×10 — 계열 `char` — 뒷모습 액세서리 — 연필이 왼쪽(거울). DESIGNER/FRONTEND/BACKEND/OPS는 앞모습 레이어 그대로, REVIEWER는 없음

```text
......KKKK......
......KHHK......
................
................
................
.KK.............
KAK.............
KAK.............
KaK.............
.K..............
```

#### `WALK_A` — 16×24 — 계열 `char` — 걷기 A — AVATAR_STAND의 18~22행만 교체(왼발 디딤)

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
....KPpK.KKK....
...KKKK.........
................
```

#### `WALK_B` — 16×24 — 계열 `char` — 걷기 B — 오른발 디딤. 뒷모습 걷기는 AVATAR_BACK에 같은 다리 행을 덮는다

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
....KKK.KpPK....
.........KKKK...
................
```

#### `MEETING_TABLE` — 100×26 — 계열 `furn2` — 회의 테이블 100×26 — 먼 쪽 5석 앞 서류·머그 2

```text
.KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK.
KWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWK
KWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWK
KWWWWWWKKKKKKKWWWWWWWWWWWWWKKKKKKKWWWWWWWWWWWWWKKKKKKKWWWWWWWWWWWWWKKKKKKKWWWWWWWWWWWWWKKKKKKKWWWWWK
KWWWWWWKpppppKWWWWWWWWWWWWWKpppppKWWWWWWWWWWWWWKpppppKWWWWWWWWWWWWWKpppppKWWWWWWWWWWWWWKpppppKWWWWWK
KWWWWWWKpKKKpKWWWWWWWWWWWWWKpKKKpKWWWWWWWWWWWWWKpKKKpKWWWWWWWWWWWWWKpKKKpKWWWWWWWWWWWWWKpKKKpKWWWWWK
KWWWWWWKpppppKWWWWWWWWWWWWWKpppppKWWWWWWWWWWWWWKpppppKWWWWWWWWWWWWWKpppppKWWWWWWWWWWWWWKpppppKWWWWWK
KWWWWWWKqqqqqKWWWWWWWWWWWWWKqqqqqKWWWWWWWWWWWWWKqqqqqKWWWWWWWWWWWWWKqqqqqKWWWWWWWWWWWWWKqqqqqKWWWWWK
KWWWWWWKKKKKKKWWWWWWWWWWWWWKKKKKKKWWWWWWWWWWWWWKKKKKKKWWWWWWWWWWWWWKKKKKKKWWWWWWWWWWWWWKKKKKKKWWWWWK
KWWWWWWWWWWWWWWWWWWKKKKWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWKKKKWWWWWWWWWWWWWWWWWWK
KWWWWWWWWWWWWWWWWWWKccKKWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWKccKKWWWWWWWWWWWWWWWWWK
KWWWWWWWWWWWWWWWWWWKppKKWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWKppKKWWWWWWWWWWWWWWWWWK
KWWWWWWWWWWWWWWWWWWKppKWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWKppKWWWWWWWWWWWWWWWWWWK
KWWWWWWWWWWWWWWWWWWWKKWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWKKWWWWWWWWWWWWWWWWWWWK
KWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWK
KWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWK
KwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwK
KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK
KxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxK
KxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxK
KxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxK
KxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxK
KxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxK
KyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyK
KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK
..KMK..........................................................................................KMK..
```

#### `CHAIR_HOST` — 14×14 — 계열 `furn2` — 진행자 의자 14×14 — 높은 등받이 + 금색 테두리(A)

```text
..KKKKKKKKKK..
.KAAAAAAAAAAK.
KAFFFFFFFFFFAK
KAFFFFFFFFFFAK
KAFffffffffFAK
KAFFFFFFFFFFAK
KAFFFFFFFFFFAK
KAFFFFFFFFFFAK
KAffffffffffAK
KAAAAAAAAAAAAK
.KKKKKKKKKKKK.
.....KMMK.....
.....KMMK.....
.....KKKK.....
```

#### `CHAIR_BACK` — 14×7 — 계열 `furn2` — 앞줄 의자 등받이(뒤에서 본 모습) 14×7 — 아바타 위에 칠한다

```text
.KKKKKKKKKKKK.
KFFFFFFFFFFFFK
KFFFFFFFFFFFFK
KFFFFFFFFFFFFK
KffffffffffffK
.KKKKKKKKKKKK.
.....KMMK.....
```

#### `WHITEBOARD_IDLE` — 48×22 — 계열 `wb` — 화이트보드 48×22 — 회의 없을 때(옅은 줄)

```text
KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK
KmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmK
KmHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHmK
KmHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHmK
KmHHHmmmmmmmmHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHmK
KmHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHmK
KmHHHmmmmmHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHmK
KmHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHmK
KmHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHmK
KmHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHmK
KmHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHmK
KmHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHmK
KmHHHHHHHHHHHHHHHHHHHHHHHHHHHHmmmmmmmmmHHHHHHHmK
KmHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHmK
KmHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHmK
KmHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHmK
KmHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHmK
KmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmK
KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK
......KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK......
.....KMMMMFFMMRRMMMMMMMMMMMMMMMMMMMMMMMMMMK.....
.....KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK.....
```

#### `WHITEBOARD_ACTIVE` — 48×22 — 계열 `wb` — 화이트보드 — 회의 중(글줄 + 막대 차트)

```text
KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK
KmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmK
KmHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHmK
KmHHFFFFFFFFFFFFHHHHHHHHHHHHHHHHHHHHHHHRRHHHHHmK
KmHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHYYHHHRRHHHHHmK
KmHHFFFFFFFFHHHHHHHHHHHHHHHHHHHHHHYYHHHRRHHHHHmK
KmHHHHHHHHHHHHHHHHHHHHHHHHHHHLLHHHYYHHHRRHHHHHmK
KmHHHHHHHHHHHHHHHHHHHHHHHHHHHLLHHHYYHHHRRHHHHHmK
KmHHFFFFFFFFFFHHHHHHHHHHHHHHHLLHHHYYHHHRRHHHHHmK
KmHHHHHHHHHHHHHHHHHHHHHHHHHHHLLHHHYYHHHRRHHHHHmK
KmHHFFFFFFFFFFFFFHHHHHHHHHHHHLLHHHYYHHHRRHHHHHmK
KmHHHHHHHHHHHHHHHHHHHHHHHHHHHLLHHHYYHHHRRHHHHHmK
KmHHFFFFFFHHHHHHHHHHHHHHHHHHHLLHHHYYHHHRRHHHHHmK
KmHHHHHHHHHHHHHHHHHHHHHHHHHHFFFFFFFFFFFFFFHHHHmK
KmHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHmK
KmHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHmK
KmHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHmK
KmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmK
KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK
......KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK......
.....KMMMMFFMMRRMMMMMMMMMMMMMMMMMMMMMMMMMMK.....
.....KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK.....
```

#### `MEETING_LAMP_ON` — 8×7 — 계열 `lamp` — 회의 중 램프 8×7(빨강). OFF는 R·H → m

```text
.KKKKKK.
KRRRRRRK
KRHRRRRK
KRRRRRRK
.KKKKKK.
...KK...
..KMMK..
```

#### `POSTIT` — 5×5 — 계열 `note` — 빈 책상 모니터의 '회의 중' 포스트잇 5×5

```text
KKKKK
KYYYK
KyyYK
KYYYK
KKKKK
```

#### `FLOOR_CARPET` — 16×16 — 계열 `carpet` — 회의실 카펫 타일 16×16

```text
aaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaa
aabaaaaaaabaaaaa
aaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaa
aaaaaabaaaaaaaba
aaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaa
aabaaaaaaabaaaaa
aaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaa
aaaaaabaaaaaaaba
aaaaaaaaaaaaaaaa
```

#### `MB_FRAME` — 14×11 — 계열 `mb` — 미니 말풍선 틀 14×11 — 글리프 10×7을 (2,1)에 덮어씀

```text
..KKKKKKKKKK..
.KBBBBBBBBBBK.
KBBBBBBBBBBBBK
KBBBBBBBBBBBBK
KBBBBBBBBBBBBK
KBBBBBBBBBBBBK
KBBBBBBBBBBBBK
.KBBBBBBBBBBK.
..KBBKKKKKKK..
..KBK.........
..KK..........
```

#### `MB_DOTS` — 10×7 — 계열 `mb` — 미니 말풍선 글리프 10×7

```text
..........
..........
.KK.KK.KK.
.KK.KK.KK.
..........
..........
..........
```

#### `MB_BULB` — 10×7 — 계열 `mb` — 미니 말풍선 글리프 10×7

```text
...KKKK...
..KYYYYK..
..KYHYYK..
..KYYYYK..
...KYYK...
...KMMK...
....KK....
```

#### `MB_QUESTION` — 10×7 — 계열 `mb` — 미니 말풍선 글리프 10×7

```text
...KKKK...
..KK..KK..
......KK..
....KKK...
....KK....
..........
....KK....
```

#### `MB_CHECK` — 10×7 — 계열 `mb` — 미니 말풍선 글리프 10×7

```text
..........
.......LL.
......LL..
.LL..LL...
..LLLL....
...LL.....
..........
```

#### `MB_CHART` — 10×7 — 계열 `mb` — 미니 말풍선 글리프 10×7

```text
..........
.......RR.
....YY.RR.
....YY.RR.
.FF.YY.RR.
.FF.YY.RR.
.KKKKKKKK.
```

#### `MB_STAR` — 10×7 — 계열 `mb` — 미니 말풍선 글리프 10×7

```text
.....K....
....KYK...
.KKKYYYKKK
..KYYYYYK.
...KYYYK..
..KYK.KYK.
..KK...KK.
```

#### `MB_DOC` — 10×7 — 계열 `mb` — 미니 말풍선 글리프 10×7

```text
..........
...KKKKK..
...KpppKK.
...KpKKpK.
...KppppK.
...KKKKKK.
..........
```

#### `MB_SWEAT` — 10×7 — 계열 `mb` — 미니 말풍선 글리프 10×7

```text
.....K....
....KGK...
...KGGGK..
...KGHGK..
....KKK...
..........
..........
```

#### `MB_PUFF` — 7×7 — 계열 `puff` — 뽁 퍼프 7×7 — 말풍선 등장·소멸 1프레임

```text
.K...K.
K.....K
...B...
..BBB..
...B...
K.....K
.K...K.
```

#### `FX_SWEAT` — 4×5 — 계열 `fx` — 땀방울 4×5 — 재시도(attempt≥2) 작업 중에 주로

```text
.K..
KGK.
KGGK
KHGK
.KK.
```

#### `FX_BULB` — 7×8 — 계열 `fx` — 전구 7×8

```text
.KKKKK.
KYYYYYK
KYHYYYK
KYYYYYK
.KYYYK.
..KMK..
..KMK..
...K...
```

#### `FX_NOTE` — 7×8 — 계열 `fx` — 음표 7×8(흥얼)

```text
...KKKK
...KFFK
...K..K
...K...
.KKK...
KFFK...
KFFK...
.KK....
```

#### `CUP` — 5×5 — 계열 `item` — 커피 컵 5×5 — 손에 든 채 복귀

```text
KKKK.
KccKK
KppKK
KppK.
.KK..
```

#### `STEAM_A` — 5×6 — 계열 `item` — 김 5×6 프레임 A(커피 머신 위)

```text
.H...
..H..
.H...
..H.H
.H.H.
..H..
```

#### `STEAM_B` — 5×6 — 계열 `item` — 김 프레임 B

```text
..H..
.H...
..H.H
.H.H.
..H..
.H...
```

#### `CLOUD` — 12×5 — 계열 `sky` — 구름 12×5 — 라이트 창밖

```text
....WWW.....
..WWWWWWW...
.WWWWWWWWWW.
WWWWWWWWWWWW
.wwwwwwwwww.
```

#### `METEOR` — 7×3 — 계열 `sky` — 별똥별 7×3 — 다크 창밖

```text
.....qq
..qqq..
HH.....
```

#### `PLANT_SWAY` — 12×18 — 계열 `plant` — 화분 흔들림 프레임 — PLANT 0~4행을 1ap 오른쪽으로

```text
.....KK.....
....KLLK.KK.
...KLLlK.KLK
..KKLlLKKLLK
.KLLKLLKLLlK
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

#### `CAT_SLEEP_A` — 16×12 — 계열 `cat` — (제안) 고양이 자는 중 A 16×12

```text
................
................
................
................
..K...K.........
.KOK.KOK........
.KOOKOOOKKKKKK..
KOOOOOOOOOOOOOK.
KOKKOKKOOOoOOoK.
KOOOPOOOOoOOoOK.
.KWWWKOOOOOOOK..
..KKKKKKKKKKK...
```

#### `CAT_SLEEP_B` — 16×12 — 계열 `cat` — (제안) 자는 중 B — 숨쉬기(등 1ap 아래)

```text
................
................
................
................
................
..K...K.........
.KOK.KOKKKKKK...
KOOOKOOOOOOOOKK.
KOKKOKKOOOoOOoK.
KOOOPOOOOoOOoOK.
.KWWWKOOOOOOOK..
..KKKKKKKKKKK...
```

#### `CAT_STRETCH` — 16×12 — 계열 `cat` — (제안) 기지개

```text
................
................
............KK..
...........KOOK.
..........KOoOK.
..K...K..KOOOK..
.KOK.KOKKOOOOK..
KOOOKOOOOOoOK...
KOKOOKOKOOOOK...
KOOOPOOKKOOOK...
KWWKWWK..KOOK...
KKKKKKK..KKKK...
```

#### `CAT_AWAKE` — 16×12 — 계열 `cat` — (제안) 깸 — 클릭 시 '야옹'과 함께

```text
................
....K...K.......
...KOK.KOK......
...KOOKOOK......
..KOOOOOOOK.....
..KOKOOOKOK.....
..KOOOPOOOK.....
...KOWWWOK......
...KOWWWOK..K...
..KOOWWWOOK.KOK.
..KOOOOOOOKKOK..
...KKKKKKKKKK...
```
