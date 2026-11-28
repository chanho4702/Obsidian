# AGP-62 — AI 직원 캐릭터 커스텀·편집 디자인 스펙 (구성 명세)

2026-09-27 · 디자이너 산출물 · 정본 [[2026-09-26-p3a-office-design]] → [[2026-09-27-p3e-office-liveliness]] → [[2026-09-27-p3g-office-dialog]]의 **확장판**(세 문서 절 번호를 그대로 참조하고, 바꾸는 값은 "P3a §x 정정"으로 적는다) · 관련 [[2026-09-27-agent-service-p3c-manager]](D-P3c-5 대체) · [[2026-09-27-agent-service-p3f-permissions]](D-P3f-7 "AI 팀" 화면 위 다음 웨이브)

**용도:** 프론트 구현자는 이 문서 + P3a·P3e·P3g만 보고 되묻지 않고 구현한다. 백엔드 구현자는 §5(계약)만 보면 된다.

**사용자 요구(원문):** "직원 추가·설정·스킬 입력 등 커스텀 + 캐릭터 커스텀 기능."

**원칙(P3a~P3g와 동일):** 도트는 전부 **오리지널**(부록 E 매트릭스가 원본). 실제 게임의 캐릭터 메이커·에셋·팔레트를 참조·추출·모사하지 않는다. 차용한 것은 "파츠 레이어 합성, 16px 도트, 1px 외곽선, 제한 팔레트"라는 장르 문법뿐이다.

미리보기(부록 E 매트릭스로 렌더, 라벨은 맑은 고딕 자리 글씨):

![[assets/2026-09-27-agp62/agp62_combos_light.png]]
![[assets/2026-09-27-agp62/agp62_hair_light.png]]
![[assets/2026-09-27-agp62/agp62_extras_dark.png]]
![[assets/2026-09-27-agp62/agp62_desk_dark.png]]
![[assets/2026-09-27-agp62/agp62_roles_light.png]]

재렌더: `assets/2026-09-27-agp62/parts_agp62.py`(파츠 매트릭스·합성 규칙 원본 — 기본 프레임은 **alm-front `matrices.ts`를 직접 파싱**하므로 운영 도트와 어긋날 수 없다) + `render_agp62.py`(시트 렌더, Python 3 + Pillow). `python parts_agp62.py`는 자체 검사(얼굴 영역 침범 금지·모자 영역 침범 금지·**기본값 = 현 운영 도트 픽셀 동일**)를 돈다. 매트릭스를 고치면 부록 E와 스크립트를 함께 고친다.

---

## 0. 핵심 결정 요약

| 항목 | 결정 |
|---|---|
| 파츠 수 | 피부톤 **6** · 머리 모양 **7** · 머리색 **8** · 셔츠색 **10**(+ "롤 기본") · 추가 액세서리 **6**(+ "없음") · 명판 이모지 표시 on/off |
| 합성 | 대머리 기본 프레임 → **머리 레이어** → **추가 액세서리 레이어** → **롤 액세서리 레이어(항상 맨 위)**. 모든 레이어에 같은 dy(숨쉬기 B·엎드림은 1). 16개 프레임 전부 같은 규칙(§3) |
| 하위호환 | 설정이 없는 직원은 **현 운영 도트와 픽셀 단위로 같다**(스크립트 자체 검사로 6롤 × 16프레임 확인). 기본 피부·머리색은 기존 slug 해시 공식을 **그대로**(팔레트가 늘어도 공식을 넓히지 않는다) |
| 롤 식별 보호 | 롤 액세서리가 차지하는 **자리(slot)**와 겹치는 추가 액세서리는 그 롤에서 **선택 불가**(§2.5). 겹치지 않아도 픽셀이 닿으면 롤 액세서리가 위에 칠해진다. **헤드폰은 추가 액세서리로 내지 않는다**(프론트엔드 롤 표식 그 자체라서) |
| avatarConfig | 버전드 JSON 문자열 `{"v":1,"skinTone":"a","hairStyle":"bob","hairColor":"4","accessory":"flower","showEmoji":1}` — 값은 전부 **문자열 키**(v·showEmoji만 숫자). 키가 없으면 기본값. 백엔드는 형태만 본다(객체·키 화이트리스트·스칼라 값·1KB) |
| MANAGER 도트 | 기획 아바타 차용(D-P3c-5) 종료 → **클립보드**(왼쪽 어깨, 앉아도 책상 위로 보임) + 전용 셔츠 **보라** `#8A5CC2`. 대화 장면·뒷모습 포함 16프레임 확정 |
| 편집 UI | AI 팀 설정 직원 표에 "편집" 열 → **직원 편집 다이얼로그**: 좌 실시간 도트 미리보기(서기·타이핑·대화 3모드 + 전 프레임 띠) / 우 탭 3개(외형·정보·능력). 스와치는 DS `RadioGroup`+`Radio`(도트 칩 + 이름 텍스트) |
| DS 확장 | **필수 없음**(§7). 로컬 컴포넌트·로컬 CSS만 |

---

## 1. 현재 구조와 이번에 바뀌는 지점 (실측)

- `pixel.ts` `avatarMatrix(role, frame)` = 기본 매트릭스(머리카락이 **몸 매트릭스 안에 박혀** 있음) → `overlay(롤 액세서리)`. 머리 모양을 바꾸려면 머리카락을 몸에서 떼어 내야 한다 → §3.1 "대머리 기본".
- `avatarVars(slug, role)` = 8슬롯 CSS 변수(`--av-skin/2 · --av-hair/2 · --av-shirt/2 · --av-acc/2`). 피부 `["a","b","c"][h % 3]`, 머리 `(h >>> 2) % 4`.
- `drawnRole()`이 MANAGER를 PLANNER로 접는다(P3c 임시). → **제거**, MANAGER 전용 액세서리·팔레트 추가(§4).
- `facePaths(role, expression)` = 표정 매트릭스(앉음 16×16 + 얼굴 패치) → 롤 액세서리. 대화 장면은 이것을 장면 px 격자에서 그대로 확대(P3g §4.2) — 커스텀 파츠도 **같은 합성**을 타므로 장면에서 자동으로 일관된다.
- `AiTeamSettings.tsx` 직원 표에는 편집 동작이 없다(추가·활성 토글만). 백엔드는 AGP-62로 `PATCH /api/agent/personas/{id}`(편집)와 **관리자 전용 `GET /api/agent/personas/{id}`(상세 — `voicePrompt`·`defaultModel`·`skills`·`avatarConfig`)**를 만든다. 목록(`GET /api/agent/personas` — 인증 사용자 누구나 보는 표면)에는 렌더용 `avatarConfig`만 추가된다(§5에서 맞춤).

---

## 2. 파츠 체계

### 2.1 피부톤 (6) — 키 `skinTone`

| 키 | 이름(칩 텍스트) | 주 `S` | 음영 `s` | 외곽선 대비(라이트/다크) | 비고 |
|---|---|---|---|---|---|
| `d` | 연한 분홍빛 | `#F8DCCB` | `#E2B7A1` | 11.7 / 14.6 | 신규 |
| `a` | 밝은 살구 | `#F2C9A0` | `#D9A57B` | 9.9 / 12.4 | 기존 |
| `e` | 올리브 베이지 | `#DDB47E` | `#BB915D` | 7.9 / 9.9 | 신규 |
| `b` | 황갈 | `#C98F62` | `#A8714A` | 5.5 / 6.9 | 기존 |
| `f` | 구릿빛 | `#A96F48` | `#875434` | 3.7 / 4.6 | 신규 |
| `c` | 갈색 | `#8D5A3B` | `#6E432A` | 2.7 / 3.3 | 기존 — **가장 어두운 한계** |

- 칩 순서는 밝기순(`d a e b f c`) — 키 순서가 아니다. 키는 기존 `a b c`를 보존하고 새 톤에 `d e f`를 붙였다(저장값 호환).
- **하한 규칙:** 눈·입은 외곽선색 `K` 1px라, 피부가 `c`보다 어두우면 표정이 안 읽힌다(대비 2.5:1 미만). 더 어두운 톤을 추가하려면 눈을 하이라이트 색으로 바꾸는 별도 설계가 먼저다 — **이번 범위 밖, 후속**(§10).
- 대비값은 `agp62_contrast.txt`(스크립트 산출).

### 2.2 머리 모양 (7) — 키 `hairStyle`

| 키 | 이름 | 앞모습 | 뒷모습 | 롤 모자와의 관계 |
|---|---|---|---|---|
| `short` | 짧은 머리 | 현 운영 도트 그대로(기본) | 그대로 | — |
| `bob` | 단발 | 머리 폭 좌우 1ap 확장, 턱선(11행)까지 옆머리, 가르마 앞머리 | 목덜미를 덮는 단발 | 모자 아래로 옆머리가 보인다 |
| `long` | 긴 머리 | 단발 + 어깨 위로 흘러내림(15행까지) | 등 가운데로 15행까지 | 모자 아래 옆머리·어깨 머리 |
| `bangs` | 일자 앞머리 | 짧은 머리 + 6행 가로 앞머리 + 7행 끝 삐침 4개 | 짧은 머리와 같음 | 모자가 앞머리 윗부분을 덮어도 6~7행이 남는다 |
| `curly` | 곱슬 | 폭 확장 + 음영 `h` 점 질감 | 폭 확장 + 질감 | 모자 아래 볼륨이 보인다 |
| `ponytail` | 포니테일 | 짧은 머리 + 왼쪽 뒤로 꼬리(4~9행) | 목 뒤로 꼬리(15행까지) | 헤드폰 이어컵이 꼬리를 일부 가림(롤 우선) |
| `buzz` | 짧게 민 머리 | 2~4행만, 음영색 `h` 한 톤, 구레나룻 없음 | 머리 전체 `h` 한 톤 | 모자를 쓰면 거의 안 보인다(의도) |

**머리 레이어 규칙(스크립트가 검사한다):**
1. **모자 영역 침범 금지:** 머리 레이어의 0행은 비운다(머리카락은 1행 외곽선보다 위로 솟지 않는다). 롤 모자(베레모·비니·안전모·헤드폰 머리띠)가 모든 머리 모양에서 같은 자리에 앉는다.
2. **얼굴 영역 침범 금지:** 앞모습 8~11행 × 4~11열은 `.` — 표정 패치(P3g §4.6)가 어떤 머리에서도 그대로 보인다.
3. **머리 실루엣 공유:** 대머리 기본의 머리 외곽선(`K`)은 모든 모양이 공유한다. 넓어지는 모양(단발·곱슬·긴 머리)은 레이어가 바깥 1ap에 새 외곽선을 긋고 원래 외곽선 칸을 머리색으로 덮는다(덮어쓰기는 레이어 규칙상 허용).
4. **사람 표식 예약:** 아호게(0~1행 삐침)·옆가르마는 사람 아바타(P3g `USER_*`)의 표식이라 봇 머리 모양으로 내지 않는다. 봇과 사람이 한 방에서 헷갈리지 않게 하는 장치.

### 2.3 머리색 (8) — 키 `hairColor`

| 키 | 이름 | 주 `H` | 음영 `h` | 비고 |
|---|---|---|---|---|
| `"0"` | 흑갈 | `#3B2A20` | `#24180F` | 기존 |
| `"1"` | 밤색 | `#7A4E2A` | `#57361B` | 기존 |
| `"2"` | 금발 | `#D6A84A` | `#B08434` | 기존 |
| `"3"` | 남흑 | `#2F3350` | `#1E2138` | 기존 |
| `"4"` | 적갈 | `#A5482B` | `#7E321C` | 신규 |
| `"5"` | 은회 | `#B9B6C4` | `#8F8C9E` | 신규 |
| `"6"` | 벚꽃 | `#E394B4` | `#C06E90` | 신규 |
| `"7"` | 청록 | `#3E9C95` | `#2A756F` | 신규 |

- 키는 **문자열** `"0"`~`"7"`(CSS 변수 `--office-hair-{키}`와 같은 표기). 숫자로 보내지 않는다 — 스키마 전체를 "문자열 키"로 통일.
- **알려진 약점(기존값):** `"0"`·`"3"`은 외곽선과 대비가 1.1~1.2:1이라 **다크 테마 뒷모습**에서 머리 윤곽이 바닥에 묻힌다(`agp62_combos_dark` 10번). 운영 중인 기본값이라 이번에 색을 바꾸지 않는다 — 실루엣은 셔츠·피부가 받친다. 조정은 후속(§10).

### 2.4 셔츠색 (10 + 롤 기본) — 키 `shirtColor`

| 키 | 이름 | 주 `C` | 음영 `c` | CSS 변수 |
|---|---|---|---|---|
| (키 없음) | **롤 기본** | 롤 색 | | `--office-role-{롤}` |
| `planner` | 호박 | `#F0B43C` | `#C98A1E` | 기존 `--office-role-planner` |
| `designer` | 자홍 | `#D9589A` | `#A83A72` | 기존 |
| `frontend` | 청록 | `#3FB8B0` | `#23857F` | 기존 |
| `backend` | 남색 | `#5B6CD6` | `#3C49A3` | 기존 |
| `ops` | 초록 | `#5DAA4E` | `#3E7D33` | 기존 |
| `reviewer` | 진홍 | `#D64F4F` | `#A33434` | 기존 |
| `manager` | 보라 | `#8A5CC2` | `#66409A` | **신규** `--office-role-manager` |
| `ivory` | 아이보리 | `#EDE6D6` | `#C7BDA8` | 신규 `--office-shirt-ivory` |
| `charcoal` | 차콜 | `#646A7A` | `#4A4F5C` | 신규 `--office-shirt-charcoal` |
| `sky` | 하늘 | `#7DB8E8` | `#5A94C6` | 신규 `--office-shirt-sky` |

- **기본은 "롤 기본"** = `shirtColor` 키를 **저장하지 않는다**. 명시적으로 롤 색 키를 저장하지 않는 이유: 롤이 바뀌면(슬러그 재등록 등) 셔츠도 따라가야 한다.
- 롤 색을 다른 롤이 입어도 된다(사용자 요구 "자유 선택"). 롤 식별은 **실루엣(액세서리)이 1차**(P3a §3.1 원칙 — 색각 이상 대비)이고, 캔버스 밖은 항상 롤 아이콘+텍스트라 색 혼동이 정보 손실로 이어지지 않는다. 편집 UI에서 롤 색을 고르면 보조 문구로 알린다(§6.4).
- 차콜은 바지(`--office-pants`)와 대비가 1.75:1로 낮다 — 경계는 외곽선 `K`(팔·허리)가 받친다(`agp62_combos_*` 11번 확인).

### 2.5 추가 액세서리 (6 + 없음) — 키 `accessory`

| 키 | 이름 | 자리(slot) | 색 `E`/`e` | 앞 | 뒤 | 합성 모드 | 쓸 수 없는 롤 |
|---|---|---|---|---|---|---|---|
| `none` | 없음 | — | — | — | — | — | — |
| `glasses` | 빨간 테 안경 | EYES | 렌즈 `#CFEAF5` / 테 `#D0453A` | 7~10행 | 안 보임 | **피부 위에만** | 리뷰 |
| `scarf` | 목도리 | NECK | `#E0553F` / `#B03A28` | 12~16행(왼쪽 늘어진 끝) | 12~13행 | 일반 | — |
| `bowtie` | 나비 리본 | NECK | `#FFD84A` / `#D9A21E` | 12~13행 | 안 보임 | 일반 | — |
| `cap` | 캡모자 | HEAD_TOP·HAIR_SIDE | `#6FB7E0` / `#3F86B5` | 0~6행(가운데 챙) | 0~6행(뒤 조절 구멍) | 일반 | 기획·디자인·프론트엔드·백엔드·운영 |
| `flower` | 꽃핀 | HAIR_SIDE | 꽃잎 `#F07C8C` / 꽃술 `#FFD84A` | 3~5행 왼쪽 | 좌우 반전 | 일반 | 디자인·백엔드·운영 |
| `blush` | 볼터치 | CHEEKS | `#F2A0A0` / — | 10행 양 볼 | 안 보임 | **피부 위에만** | — |

**롤 액세서리 자리표(정본):**

| 롤 | 롤 액세서리 | 차지하는 자리 |
|---|---|---|
| PLANNER | 머리 올림(번) + 오른쪽 귀 연필 | HEAD_TOP, EAR_R |
| DESIGNER | 베레모 | HEAD_TOP, HAIR_SIDE |
| FRONTEND | 헤드폰 | HEAD_TOP, EARS |
| BACKEND | 비니 | HEAD_TOP, HAIR_SIDE |
| OPS | 안전모 | HEAD_TOP, HAIR_SIDE |
| REVIEWER | 뿔테 안경 | EYES |
| MANAGER | 클립보드 | HAND_L |

**가용성 규칙:** `accessory`의 자리 ∩ 롤의 자리 ≠ ∅ 이면 그 롤에서 선택 불가. 이 규칙 하나로 위 표의 "쓸 수 없는 롤"이 나온다(`extra_allowed()` — 프론트는 같은 표를 상수로 둔다).

**왜 이 6종인가(요구 예시와의 차이, 무음 누락 금지):**
- **헤드폰 제외:** 프론트엔드 롤의 식별 요소 그 자체다. 다른 롤에 주면 "헤드폰 = 프론트엔드"라는 실루엣 규칙(P3a §3.1)이 깨진다. 모자를 안 쓰는 리뷰·매니저에게만 허용해도, 리뷰+헤드폰은 "안경 쓴 프론트엔드"와 구분이 안 된다.
- **모자는 롤 모자와 다른 모양만:** 캡모자(둥근 크라운 + **가운데 짧은 챙**, 하늘색)로 베레모(납작·넓음)·비니(방울·골지)·안전모(**넓은 챙**·주황)와 실루엣이 겹치지 않게 했다. 머리 위 자리가 비어 있는 리뷰·매니저만 쓴다.
- **안경은 리뷰와 다른 모양만:** 리뷰 = 검은 굵은 테·투명 렌즈. 추가 안경 = **빨간 테 + 하늘색 렌즈 틴트**. 게다가 안경을 쓸 수 있는 다른 롤은 모두 머리에 자기 표식이 있어 리뷰로 오인되지 않는다.
- **리본 = 나비 리본(목깃):** 머리 옆·위 리본은 모자 롤 셋과 모두 겹쳐 쓸 곳이 없다. 목깃 리본은 전 롤 가능.
- 볼터치·꽃핀은 요구 예시 밖의 추가분(전 롤/대부분 가능한 저비용 파츠).

**"피부 위에만" 합성 모드:** 레이어 칸이 `.`이 아니고 **아래 칸이 `S`/`s`일 때만** 덮는다. 안경 테가 눈(`K`)·머리카락을 덮지 않아 **표정 4종·깜빡임·엎드림(눈 감음)이 안경 너머로 그대로** 보인다(`agp62_extras_*` "기쁨 표정" 열). 안경·볼터치만 이 모드.

**한 명에 하나:** `accessory`는 단일 값. 조합(안경+목도리)은 내지 않는다 — 자리 충돌 규칙이 조합 수만큼 늘고, 16px에서 두 개 이상은 잡음이 된다.

### 2.6 명판 이모지 — 키 `showEmoji`

- `1` = 사무실 명패(HTML, P3a §4.3)의 이름 **뒤**에 페르소나 `emoji`를 붙인다. `0`/없음 = 현재처럼 안 붙인다(기본).
- P3a §3.1("시스템 이모지는 도트와 섞이면 튄다")의 결정은 기본값으로 유지하고, 직원별로 켤 수 있게만 연다. 명패는 HTML이라 도트 격자와 섞이지 않는다.
- 이모지 요소는 `aria-hidden="true"` — 접근 이름은 지금처럼 이름·상태만(P3a §10).
- `emoji`가 비어 있으면 `showEmoji=1`이어도 아무것도 붙지 않고, 편집 UI의 스위치는 비활성 + 보조 문구 "정보 탭에서 이모지를 먼저 입력하세요".
- 대화 장면 이름표(P3g §4.4 "이모지 제외 이름")는 **바꾸지 않는다** — 장면은 갈무리11 24px 도트 글꼴 전용 자리다.

---

## 3. 합성 규칙 (모든 프레임 — 구현 계약)

### 3.1 대머리 기본 (P3a 부록 A·P3e 부록 B·P3g 부록 C 파생)

기본 매트릭스의 머리카락 칸(`H`/`h`)을 두피 `S`로 바꾼 것. 머리 외곽선 `K`는 그대로.

| 대머리 기본 | 원본 | 바꾸는 행 |
|---|---|---|
| `BALD_STAND` | `AVATAR_STAND` | 0~11 |
| `BALD_SLUMP` | `AVATAR_SEAT_SLUMP` | 0~12 |
| `BALD_BACK` | `AVATAR_BACK` | 0~11 |
| `BALD_WALK_A/B` | `WALK_A/B` | 0~11 |
| `BALD_FACE_*` | `FACE_NORMAL/THINKING/HAPPY/TROUBLED/BLINK` | 0~11 |

구현은 **모듈 로드 시 1회 변환**(문자 치환 함수)으로 만들어도 되고 상수로 박아도 된다. `short` 머리 레이어 = 원본의 `H`/`h` 칸만 남긴 것 → `대머리 + short = 원본`(픽셀 동일, 스크립트 검사).

### 3.2 프레임별 규칙

| 프레임 | 기본 | 보기 | dy | 비고 |
|---|---|---|---|---|
| 서기 A | `BALD_STAND` | 앞 | 0 | |
| 서기 B(숨쉬기) | `breathe(BALD_STAND)` | 앞 | 1 | 레이어도 1ap 아래(P3a §3.1 규칙 그대로) |
| 앉음 | `BALD_STAND` 0~15행 | 앞 | 0 | 16행 넘는 레이어 칸은 버린다(긴 머리 끝 등) |
| 엎드림 | `BALD_SLUMP` | 앞 | 1 | |
| 먼 좌석(`seatFar`) | `BALD_STAND` 0~13행 | 앞 | 0 | |
| 뒷좌석(`seatBack`) | `BALD_BACK` 0~15행 | 뒤 | 0 | |
| 뒷모습 | `BALD_BACK` | 뒤 | 0 | |
| 걷기 A/B | `BALD_WALK_A/B` | 앞 | 0 | |
| 뒤 걷기 A/B | `withLegs(BALD_BACK, WALK_A/B)` | 뒤 | 0 | |
| 표정 5종 | `BALD_FACE_*` | 앞 | 0 | 대화 장면(P3g §4.2)은 이것을 장면 격자에서 확대 |

### 3.3 합성 순서 (한 프레임)

```
m = 대머리기본(frame)
m = overlay(m, HAIR[hairStyle][view], dy)
if accessory != none && allowed(role, accessory):
    m = overlay(m, EXTRA[accessory][view], dy, skinOnly = accessory in {glasses, blush})
m = overlay(m, ROLE_ACC[role][view], dy)        # 롤 액세서리는 항상 맨 위
```

- `overlay`는 기존 `pixel.ts` 함수. `skinOnly`만 새 매개변수(아래 칸이 `S`/`s`일 때만 덮음).
- 뒷모습 레이어가 없는 파츠(안경·나비 리본·볼터치)는 뒤 보기에서 빈 레이어.
- `ROLE_ACC.REVIEWER.back = []`(기존), `ROLE_ACC.MANAGER.back = ACC_BACK_MANAGER`(§4).
- **memo 키:** `av:{role}:{hairStyle}:{accessory}:{frame}` / `face:{role}:{hairStyle}:{accessory}:{expression}`. 색은 CSS 변수라 키에 넣지 않는다. 최대 조합 7×7×7×16 = 5,488이지만 실제로는 방에 있는 직원 수 × 쓰이는 프레임만 lazy로 만든다.
- 설정 없는 직원(`hairStyle=short`, `accessory=none`)은 기존 키와 같은 결과 — 기존 테스트(`pixel.test.ts`)의 기대 매트릭스가 그대로 통과해야 한다(회귀 기준).

### 3.4 색 슬롯 (P3a §2.4 정정: 8슬롯 → 10슬롯)

아바타 `<g>` 인라인 style에 꽂는 변수. 색 hex가 아니라 `--office-*` 참조만.

| 슬롯 | 값 |
|---|---|
| `--av-skin` / `--av-skin2` | `var(--office-skin-{skinTone})` / `var(--office-skin-{skinTone}2)` |
| `--av-hair` / `--av-hair2` | `var(--office-hair-{hairColor})` / `var(--office-hair-{hairColor}2)` |
| `--av-shirt` / `--av-shirt2` | 롤 기본이면 `var(--office-role-{role})`, 롤 색 키면 `var(--office-role-{키})`, 그 외 `var(--office-shirt-{키})` (+`2`) |
| `--av-acc` / `--av-acc2` | `var(--office-acc-{role})` (+`2`) — MANAGER 포함 |
| **`--av-extra` / `--av-extra2`** | 신규 — `var(--office-extra-{accessory})` (+`2`). `none`이면 넣지 않는다 |

문자→클래스(P3a §2.5 캐릭터 열 정정): `E` → `--av-extra`, `e` → `--av-extra2`. `pixel.ts` `PAINT_ORDER.char` = `"PpCcSsHhAaEeGK"`. `ai-office.css`에 `.px-char-E { fill: var(--av-extra); } .px-char-e { fill: var(--av-extra2); }`.

사람 아바타(`user` 계열·`userVars`)는 **바꾸지 않는다**(P3g §10 그대로).

### 3.5 팔레트 추가 (`ai-office.css` 캐릭터 팔레트 블록 — 테마 무관)

hex는 이 정의 블록에만 둔다(P3a §2.4 규약). 기존 변수는 그대로, 아래만 추가:

```css
.ai-office {
  /* AGP-62 피부 */
  --office-skin-d: #f8dccb;  --office-skin-d2: #e2b7a1;
  --office-skin-e: #ddb47e;  --office-skin-e2: #bb915d;
  --office-skin-f: #a96f48;  --office-skin-f2: #875434;
  /* AGP-62 머리색 */
  --office-hair-4: #a5482b;  --office-hair-42: #7e321c;
  --office-hair-5: #b9b6c4;  --office-hair-52: #8f8c9e;
  --office-hair-6: #e394b4;  --office-hair-62: #c06e90;
  --office-hair-7: #3e9c95;  --office-hair-72: #2a756f;
  /* AGP-62 MANAGER 롤 + 자유 셔츠 */
  --office-role-manager: #8a5cc2;  --office-role-manager2: #66409a;
  --office-acc-manager: #fff8e7;   --office-acc-manager2: #8a6a4a;
  --office-shirt-ivory: #ede6d6;    --office-shirt-ivory2: #c7bda8;
  --office-shirt-charcoal: #646a7a; --office-shirt-charcoal2: #4a4f5c;
  --office-shirt-sky: #7db8e8;      --office-shirt-sky2: #5a94c6;
  /* AGP-62 추가 액세서리 (E / e) */
  --office-extra-glasses: #cfeaf5;  --office-extra-glasses2: #d0453a;
  --office-extra-scarf: #e0553f;    --office-extra-scarf2: #b03a28;
  --office-extra-bowtie: #ffd84a;   --office-extra-bowtie2: #d9a21e;
  --office-extra-cap: #6fb7e0;      --office-extra-cap2: #3f86b5;
  --office-extra-flower: #f07c8c;   --office-extra-flower2: #ffd84a;
  --office-extra-blush: #f2a0a0;    --office-extra-blush2: #e08a8a;
}
```

다크 테마 재정의 없음 — 사람 색은 밤에도 같다(P3a §2.4 캐릭터 팔레트 규약).

**P3a §2.3 "스프라이트당 색 ≤ 8" 정정:** 추가 액세서리 2색이 더해지면 한 아바타가 최대 13색(외곽선 1 + 피부·머리·셔츠·바지·롤 액세서리·추가 액세서리 각 2)이 될 수 있다. 이 규칙은 제한 팔레트 "감성" 가이드였으므로 커스텀 아바타에 한해 **13색까지 허용**한다. 렌더 시트 14조합에서 잡음이 없음을 확인했다.

---

## 4. MANAGER 전용 도트 (D-P3c-5 대체 — 확정)

![[assets/2026-09-27-agp62/agp62_manager_light.png]]

| 항목 | 값 |
|---|---|
| 롤 표식 | **클립보드** — 왼쪽 어깨(0~4열, 9~15행)에 세워 든 모습. 종이 `A`(`--office-acc-manager`) + 글줄 `a`(`--office-acc-manager2`) + 외곽선·집게 `K` |
| 셔츠 | **보라** `--office-role-manager` `#8A5CC2` / `#66409A` — 기존 6롤 색상과 겹치지 않는 색상환 자리 |
| 뒷모습 | `ACC_BACK_MANAGER` — 보드 뒷면(갈색 `a`)이 오른쪽 가장자리(12~15열)로 비친다(몸 앞에 든 물건이 뒤에서 반대편으로 보이는 좌우 반전) |
| 앉음·책상 | 9~15행이라 책상(아바타 16행부터 가림) 위로 보인다. 모니터(셀 x0+5~16)와 1열 겹쳐 모니터가 위 — `agp62_desk_*` 7·8번에서 판독 확인 |
| 대화 장면 | 표정 5종 모두 클립보드가 얼굴 옆에 남는다(대화 중에도 매니저임이 보임) |
| 기획과의 구분 | 기획 = 머리 올림 + **오른쪽** 귀 연필(가는 세로 막대), 매니저 = 머리 위 표식 없음 + **왼쪽** 넓은 흰 판. 실루엣·위치·색 모두 다르다(`agp62_roles_*`) |

구현: `pixel.ts`의 `DrawnRole`·`drawnRole()` 폴백을 없애고 `ACC.MANAGER = M.ACC_MANAGER`, `backAccessory("MANAGER") = M.ACC_BACK_MANAGER`. 알 수 없는 롤 값은 여전히 PLANNER로 접는다(매트릭스·팔레트가 비지 않게 — 방어 폴백만 유지).

---

## 5. avatarConfig 스키마 (프론트·백엔드 계약)

### 5.1 형태

```json
{"v":1,"skinTone":"e","hairStyle":"ponytail","hairColor":"2","shirtColor":"ivory","accessory":"glasses","showEmoji":1}
```

| 키 | 타입 | 허용값(프론트 정본) | 없을 때 기본값 |
|---|---|---|---|
| `v` | 숫자 | `1` | `1`로 간주 |
| `skinTone` | 문자열 | `d a e b f c` | `["a","b","c"][fnv1a32(slug) % 3]` (기존 공식 그대로) |
| `hairStyle` | 문자열 | `short bob long bangs curly ponytail buzz` | `short` |
| `hairColor` | 문자열 | `"0"`~`"7"` | `String((fnv1a32(slug) >>> 2) % 4)` (기존 공식 그대로) |
| `shirtColor` | 문자열 | §2.4 키 10개 | **롤 기본**(키를 저장하지 않음) |
| `accessory` | 문자열 | `none glasses scarf bowtie cap flower blush` | `none` |
| `showEmoji` | 숫자 | `0` / `1` | `0` |

- **값은 전부 스칼라(문자열·숫자).** `null`·불리언·중첩·배열을 쓰지 않는다 — 백엔드 검증기가 거부한다. "기본값으로 되돌림"은 **키를 빼는 것**이다.
- **기본값 공식은 넓히지 않는다:** 팔레트가 6톤·8색으로 늘어도 설정 없는 직원은 옛 공식(3톤·4색)을 그대로 쓴다. 공식을 `% 6`으로 바꾸면 기존 직원 전원의 얼굴이 하루아침에 바뀐다.

### 5.2 프론트 읽기 규칙 (`parseAvatarConfig(raw: string | null, slug, role)`)

1. `raw`가 null·빈 문자열 → 전 필드 기본값.
2. `JSON.parse` 실패·객체 아님 → 전 필드 기본값(콘솔 경고 없음 — 사무실 폴링마다 찍히지 않게).
3. 필드마다 허용값 집합에 없으면 **그 필드만** 기본값. 알 수 없는 키는 무시.
4. `v > 1`이어도 아는 필드는 읽는다(전방 호환 — 새 파츠가 추가된 서버 값을 옛 프론트가 받아도 깨지지 않는다).
5. `accessory`가 롤에서 선택 불가면 **그리지 않는다**(저장값은 건드리지 않음). 편집 UI는 §6.4 규칙으로 알린다.
6. 결과는 `{skinTone, hairStyle, hairColor, shirtColor | null, accessory, showEmoji: boolean}` — 이 정규화 객체를 `avatarVars`·`avatarPaths`·`facePaths`·`OfficePortrait`에 넘긴다. `raw` 문자열 단위로 memo(폴링마다 다시 파싱하지 않음).

### 5.3 프론트 쓰기 규칙 (편집 다이얼로그 저장)

- 외형이 **하나라도 바뀌었을 때만** `avatarConfig`를 보낸다(안 바뀌면 필드 생략 = 서버 그대로).
- 보낼 때는 **현재 편집 상태 전체**를 명시해 직렬화: `v:1` + `skinTone`·`hairStyle`·`hairColor`·`accessory` 항상, `shirtColor`는 롤 기본이 아니면만, `showEmoji`는 `1`일 때만. 키 순서는 표 순서(서버가 공백 없는 JSON으로 정규화하므로 순서는 의미 없음 — 테스트 안정용).
- **"기본값으로" 후 저장** = `avatarConfig: ""`(빈 문자열 = 지움 — 서버 규약) → 서버 null → 전 필드 기본값.
- 직렬화 결과는 최대 ≈ 130바이트 — 1KB 상한과 여유가 크다.

### 5.4 백엔드 (agent-service — 진행 중 구현과 맞춘 값)

| 항목 | 값 |
|---|---|
| 저장 | `persona.avatar_config TEXT NULL`(V11) — **정규화된 JSON 문자열 그대로**. 파츠 값 의미는 검증하지 않는다(프론트 팔레트가 정본) |
| 검증 | JSON 객체 · 최상위 키 화이트리스트 · 값은 문자열/숫자만 · UTF-8 1024바이트 이하. 오류 문구에 입력값을 싣지 않는다 |
| 화이트리스트 | `v, skinTone, hairStyle, hairColor, shirtColor, accessory, showEmoji` — `showEmoji`(숫자 0\|1, 키 없음 = 기본)는 `AvatarConfigValidator.ALLOWED_KEYS`에 추가하기로 확정(팀 리드 지시 완료) |
| 입력 | `PATCH /api/agent/personas/{id}` 본문 `avatarConfig` — JSON 문자열 또는 객체(둘 다 받음). 프론트는 **문자열**로 보낸다. `null`/생략 = 그대로, `""` = 지움 |
| 출력 | 렌더용: 목록 `PersonaResponse.avatarConfig`, 사무실 폴링 `OfficePersona.avatarConfig`. 편집용: 관리자 전용 상세 `GET /api/agent/personas/{id}`의 `avatarConfig`. 모두 문자열 또는 null |

### 5.5 같은 PATCH의 다른 편집 필드 (편집 UI가 쓰는 계약)

| 필드 | 제약(서버) | UI |
|---|---|---|
| `name` | 1~80자, 지울 수 없음(`""` → 400) | 정보 탭 |
| `emoji` | ≤16자, `""` = 지움 | 정보 탭 |
| `voicePrompt` | TEXT, `""` = 지움 | 정보 탭 — 현재값은 **상세 API로만** 받는다(목록에는 없다 — 누구나 보는 표면에 프롬프트를 싣지 않음) |
| `skills` | ≤8,000자 마크다운, `""` = 지움. 워커 작업 공간 `.claude/skills/persona-{slug}/SKILL.md`로 실체화(V11 주석) | 능력 탭 |
| `defaultModel` | ≤60자, 영문·숫자·`. _ : @ / [ ] -`, `""` = 지움(→ 프로젝트/전역 기본) | 능력 탭 |
| 권한 | `canManagePersona` — 소속 프로젝트 관리자, 공용 직원은 전역 관리자만 | 행 "편집" 노출 조건 |

**프리필 = 관리자 전용 상세 API.** 편집 다이얼로그는 열 때 `GET /api/agent/personas/{id}`를 불러 `name`·`emoji`·`voicePrompt`·`defaultModel`·`skills`·`avatarConfig`를 채운다. 권한은 PATCH와 같은 `canManagePersona`(아니면 403). 프론트는 `jiraStore` 파사드에 `fetchAgentPersonaDetail(id)`(REST)와 목업 구현을 함께 추가한다(alm-front 불변 규칙 1). 목록 응답의 편집 필드로 대신 채우지 않는다 — 목록에는 `avatarConfig`만 있다.

---

## 6. 편집 UI

### 6.1 진입점 — 직원 표 "편집" 열 (AiTeamSettings `StaffSection`)

- `Table` columns 끝에 `{ key: "actions", header: "", ariaLabel: "작업" }`(토큰 표와 같은 패턴).
- 셀: `canManage && !shared`일 때만 `<Button variant="subtle" size="small" iconBefore={<Pencil size={14} aria-hidden />} aria-label={`${persona.name} 편집`}>편집</Button>`. 그 외는 빈 셀(공용 직원은 이 화면에서 편집 불가 — 기존 안내 문구 그대로).
- 표의 초상(`PersonaAvatar`)도 `avatarConfig`를 반영한다(§8).
- **직원 추가 후 흐름(결정):** `AddPersonaModal` 생성 성공 → 추가 모달을 닫고 **곧바로 편집 다이얼로그를 그 직원으로 연다**(외형 탭). 다이얼로그 맨 위 `Banner variant="info"` "직원을 만들었습니다. 외형과 능력을 설정해 보세요 — 건너뛰어도 기본 외형으로 일합니다." 추가 모달 자체에는 필드를 늘리지 않는다(권한 부여 폼이 이미 길다).

### 6.2 다이얼로그 구조

DS `Modal` 제어형, `title={`${persona.name} 편집`}`, `description="외형은 사무실·팀 카드·대화 장면에 모두 적용됩니다."`, `className="ai-team-modal is-editor"`.

```
┌ Modal: {이름} 편집 ───────────────────────────────────────────────────────────── ✕ ┐
│ [Banner info — 방금 만든 직원일 때만]                                                │
│ ┌ .ai-avatar-editor-preview (240px) ┐ ┌ .ai-avatar-editor-body ───────────────────┐ │
│ │ ┌ .ai-office .ai-avatar-stage ──┐ │ │ [Tabs: 🎨 외형 | 🪪 정보 | ✨ 능력]         │ │
│ │ │   (192×192 도트 미리보기)     │ │ │                                            │ │
│ │ │                               │ │ │  (탭 내용 — 세로 스크롤 영역)               │ │
│ │ └───────────────────────────────┘ │ │                                            │ │
│ │ (◉ 서기  ○ 타이핑  ○ 대화)        │ │                                            │ │
│ │ ┌ 전 프레임 띠 ────────────────┐  │ │                                            │ │
│ │ │ 앞 뒤 걷기 엎드림 😐🤔😊😥     │  │ │                                            │ │
│ │ └──────────────────────────────┘  │ │                                            │ │
│ │ [🎲 랜덤]  [↺ 기본값으로]         │ │                                            │ │
│ └───────────────────────────────────┘ └────────────────────────────────────────────┘ │
│                                                             [취소]  [저장]           │
└──────────────────────────────────────────────────────────────────────────────────────┘
```

**CSS(로컬, `app.css` `.ai-team-*` 옆 — 토큰만):**
- `.ai-team-modal.is-editor { width: min(880px, calc(100vw - var(--chanho-space-400))); }`
- `.ai-avatar-editor { display: grid; grid-template-columns: 240px minmax(0, 1fr); gap: var(--chanho-space-300); }` — 240px는 레이아웃 상수(미리보기 192 + 여백, P3a §1.6 패널 폭과 같은 지위의 예외).
- 폭 < 720px(`@container` 또는 `@media (max-width: 720px)`): `grid-template-columns: 1fr` — 미리보기가 위, 전 프레임 띠는 가로 스크롤.
- `.ai-avatar-editor-body`: `max-height: min(60vh, 560px); overflow-y: auto;` — 탭 내용만 스크롤, 미리보기와 푸터는 고정.
- 푸터는 기존 `.ai-team-form-actions`.

### 6.3 좌측 — 실시간 미리보기

**스테이지** `.ai-office.ai-avatar-stage`(팔레트 스코프 — 기존 `PersonaAvatar`와 같은 방식): 192×192 CSS px, `background: var(--office-floor1)`, `border: 4px solid var(--office-ol); box-shadow: inset 0 0 0 2px var(--office-hi)`(`.office-portrait` 액자와 같은 도트 프레임), SVG `shape-rendering="crispEdges"`, `image-rendering: pixelated`, `aria-hidden="true"`. 편집 상태가 바뀌면 **즉시** 다시 그린다(저장 전).

**모드 선택** — DS `RadioGroup`(가로, `aria-label="미리보기 동작"`) + `Radio` 3개, 라벨은 아이콘 14px + 텍스트:

| 값 | 라벨 | 스테이지 내용 | 애니 |
|---|---|---|---|
| `stand` | `PersonStanding` 서기 | 서기 A/B 16×24를 8배(128×192), 가운데 | 숨쉬기 A↔B 600ms(P3a §8.1 리듬) |
| `typing` | `Keyboard` 타이핑 | P3a 책상 셀 64×48을 3배 — 의자 → 앉음 → 책상 → 모니터 ON → 손(P3a §1.4 셀 표 그대로, x0=y0=0) | 모니터 A/B + 손 교대 600ms |
| `talk` | `MessageCircle` 대화 | 표정 16×16을 10배(160×160) + P3g 장면 효과(생각 말풍선·땀) | 평소 → 생각 → 기쁨 → 곤란을 1.2초씩 순환, 평소에 깜빡임. 스테이지 아래 캡션(DS sans `font-size-75`, text-subtle) "지금: 기쁨" — `aria-live` 아님 |

**전 프레임 띠** `.ai-avatar-strip` — 정지 썸네일 8개(각 16×24를 2배, `gap: var(--chanho-space-50)`): 서기 · 뒷모습 · 걷기 A · 엎드림 · 평소 · 생각 · 기쁨 · 곤란. 각 썸네일 아래 `font-size-50` 캡션. 구현자가 "이 파츠가 모든 프레임에서 성립하는지"를 사용자가 한눈에 확인하는 자리(요구 5의 사용자 측 대응). 띠 전체 `role="img" aria-label="모든 자세 미리보기"`.

**reduced-motion:** 애니 없음 — 서기는 A 고정, 타이핑은 A 고정, 대화는 순환하지 않고 **평소** 고정(표정은 띠에서 본다).

**랜덤·기본값 버튼**(미리보기 열 맨 아래, 외형에만 작용 — 위치가 범위를 말한다):
- `Button variant="secondary" iconBefore={<Dices size={16} aria-hidden />}` "랜덤" — 피부·머리 모양·머리색·액세서리(그 롤에서 가능한 것 중)를 균등 무작위, 셔츠는 50% 롤 기본 / 50% 10색 중 하나. `showEmoji`는 건드리지 않는다. 저장 전이라 되돌릴 수 있다(취소).
- `Button variant="subtle" iconBefore={<RotateCcw size={16} aria-hidden />}` "기본값으로" — 외형 전 필드를 §5.1 기본값(slug 해시)으로. 이미 기본이면 `disabled`.
- 두 버튼 모두 누르면 SR 알림: 다이얼로그 안 시각 숨김 `role="status"` 영역에 "외형을 무작위로 바꿨습니다: 단발, 적갈, 연한 분홍빛, 꽃핀" / "외형을 기본값으로 되돌렸습니다".

### 6.4 우측 탭 ① 외형

DS `Tabs label="직원 편집"`, 항목 라벨 노드 + `ariaLabel` 고정: `{ value:"look", label:<><Palette size={14} aria-hidden/> 외형</>, ariaLabel:"외형" }`, `{ value:"info", label:<><IdCard size={14} aria-hidden/> 정보</>, ariaLabel:"정보" }`, `{ value:"skill", label:<><Sparkles size={14} aria-hidden/> 능력</>, ariaLabel:"능력" }`. 기본 탭 = 외형.

외형 탭은 **그룹 6개**를 위→아래로. 각 그룹 = `<fieldset className="ai-avatar-group">` + `<legend className="ai-team-legend">`(기존 클래스) + DS `RadioGroup`(`aria-labelledby` = legend id 아님 — fieldset/legend가 이름을 준다. RadioGroup에는 추가 aria 불필요) + 보조 문구(`admin-scheme-note`).

**스와치 = `Radio`의 라벨 노드**(DS RadioProps `label: ReactNode` — 접근 이름은 라벨 텍스트에서 나온다):

```tsx
<Radio value="e" label={<span className="ai-avatar-chip"><SwatchDot kind="skin" k="e" /><span>올리브 베이지</span></span>} />
```

| 그룹(legend) | 칩 아이콘(`SwatchDot`, 로컬 SVG) | 칩 텍스트 | 배치 |
|---|---|---|---|
| 피부톤 | 16×16 viewBox 도트 칩: 1px `K` 테두리 + 주색 채움 + 오른쪽 아래 1/4 음영(`--office-skin-{k}` / `2`) | §2.1 이름 | `grid-template-columns: repeat(auto-fill, minmax(140px, 1fr))` |
| 머리 모양 | **그 모양의 머리 썸네일**(앉음 프레임 0~12행을 현재 피부·머리색으로, 롤 액세서리 없이) | §2.2 이름 | 같은 그리드 |
| 머리색 | 도트 칩(`--office-hair-{k}`) | §2.3 이름 | 같은 그리드 |
| 셔츠색 | 도트 칩. 첫 항목 "롤 기본 (호박)"은 칩에 롤 아이콘 12px 겹침 | "롤 기본 ({롤 색 이름})" + §2.4 이름 | 같은 그리드. 첫 항목 value는 센티널 `"role"`(DS 함정 — 빈 문자열 금지) |
| 액세서리 | **그 액세서리를 쓴 앉음 썸네일**(현재 롤·외형으로 합성) — "없음"은 현재 롤 그대로 | §2.5 이름 | 같은 그리드 |
| 명판 이모지 | — | DS `Switch label="명판에 이모지 표시"` (그룹이 아니라 단독, fieldset 없이) | — |

- 칩 SVG는 `aria-hidden`, 색·모양 이름은 텍스트가 전한다 — **색만으로 전달하지 않는다**(아이콘+텍스트 규약 · WCAG 1.4.1).
- 선택 표시는 DS Radio 인디케이터(원형 점) — 칩에 별도 선택 테두리를 그리지 않는다(같은 상태를 두 번 말하지 않게).
- `.ai-avatar-chip { display:inline-flex; align-items:center; gap: var(--chanho-space-75); }`. 도트는 정수 배율만(P3a §2.1): **색 칩 = 16×16 viewBox를 16px(1배), 썸네일(머리 모양·액세서리) = 32px(2배).** 20px 같은 비정수 배율 금지.
- 액세서리 그룹의 **선택 불가 항목:** `Radio disabled` + 라벨 텍스트 뒤 `<span className="ai-team-subtle">· {롤} 표식과 겹침</span>`. 그룹 보조 문구(동적): "{롤 라벨} 롤은 {자리 이름} 자리에 롤 표식이 있어 {항목들}을(를) 쓸 수 없습니다." (자리 이름: HEAD_TOP=머리 위, HAIR_SIDE=머리 옆, EYES=눈, EARS=귀, EAR_R=오른쪽 귀, HAND_L=왼손, NECK=목, CHEEKS=볼). 불가 항목이 없으면 문구 없음.
- **저장값이 선택 불가일 때**(롤이 바뀐 직원): 편집 상태를 `none`으로 정규화하고 외형 탭 맨 위 `Banner variant="warning"` "저장된 액세서리(캡모자)는 {롤} 롤에서 쓸 수 없어 표시되지 않습니다. 저장하면 '없음'으로 바뀝니다." — 이 경우만 외형이 "바뀐 것"으로 간주(dirty).
- 셔츠에 **다른 롤의 색**을 고르면 그룹 보조 문구: "다른 롤의 기본색입니다. 롤은 모자·소품 모양과 이름표로 구분되니 괜찮지만, 헷갈리면 롤 기본을 권합니다." — 막지는 않는다(요구: 자유 선택).
- 명판 이모지 Switch: 정보 탭의 이모지가 비어 있으면 `disabled` + 보조 문구 "정보 탭에서 이모지를 먼저 입력하세요". 켜져 있으면 미리보기 스테이지 아래에 명패 모형(`office-nameplate` 클래스 재사용, 이름 + 이모지) 1줄.

### 6.5 우측 탭 ② 정보

| 필드 | DS 컴포넌트 | 규칙 |
|---|---|---|
| 슬러그 | `TextField label="슬러그" value="@{slug}" readOnly` | description "만든 뒤에는 바꿀 수 없습니다" |
| 롤 | 읽기 전용 행: `AgentRoleGlyph` + 보조 "롤은 바꿀 수 없습니다. 다른 롤이 필요하면 직원을 새로 추가하세요" | PATCH에 role 없음 |
| 이름 | `TextField label="이름" maxLength={80}` | 필수 — 비면 `error="이름을 입력하세요"`, 저장 비활성 |
| 이모지 | `TextField label="이모지" maxLength={16} description="선택 · 명판 표시는 외형 탭에서"` | `""` = 지움 |
| 말투 | `TextArea label="말투" rows={3}` placeholder "예: 짧고 단정하게, 근거를 먼저 말한다" | 상세 API의 현재값으로 채운다. 바뀌었을 때만 PATCH에 싣고, 전부 지우면 `""`(지움) |

폼 오류는 필드 `error`(DS가 `aria-describedby`로 연결)로만 — 저장 시 오류가 있는 탭으로 전환하고 첫 오류 필드에 포커스.

### 6.6 우측 탭 ③ 능력

**스킬** — `TextArea label="스킬" rows={14} maxLength={8000}`:
- description: "이 직원이 잘하는 것과 일하는 방식을 마크다운으로 적습니다. 작업할 때 `SKILL.md`로 주어지고, 첫 줄은 회의 소개·대화에 요약으로 쓰입니다."
- 비어 있을 때만 TextArea 위에 `Button variant="subtle" size="small" iconBefore={<FileText size={14} aria-hidden />}` "예시 넣기" → 아래 골격을 채운다(덮어쓰기 방지를 위해 내용이 있으면 버튼 자체를 숨김):

```markdown
# {이름} — 한 줄 소개 (이 줄이 요약이 된다)

## 잘하는 것
- 

## 일하는 방식
- 

## 피하는 것
- 
```

- 글자 수 카운터: TextArea 아래 오른쪽 `font-size-75` `"1,234 / 8,000"`, 7,600(95%) 넘으면 `--chanho-color-text-warning`, 넘치면 입력 자체가 막힌다(maxLength). 카운터는 `aria-live="polite"`가 아니라 **포커스 떠날 때만** 갱신되는 `aria-describedby` 대상 — 타이핑마다 읽지 않게.
- 코드 폰트는 쓰지 않는다(DS TextArea 기본 — 마크다운이지만 산문 위주).

**기본 모델** — `Select label="기본 모델"`, 값 아이콘+텍스트(규약):

| value | label | icon |
|---|---|---|
| `default`(센티널) | 기본값 따름 (프로젝트·전역 설정) | `Settings2` |
| `claude-fable-5-1` | Claude Fable 5.1 | `Cpu` |
| `claude-opus-5-5` | Claude Opus 5.5 | `Cpu` |
| `claude-sonnet-5` | Claude Sonnet 5 | `Cpu` |
| `claude-haiku-4-5-20251001` | Claude Haiku 4.5 | `Cpu` |
| (저장값이 목록에 없으면) 그 값 | "사용자 지정: {값}" | `Cpu` |

- description: "이 직원의 작업(run)에 쓸 모델. 사용자가 실행할 때 고른 모델이 우선이고, 비우면 프로젝트·전역 기본을 따릅니다."
- `default` 선택 = PATCH `defaultModel: ""`(지움). 목록 밖 저장값은 옵션으로 보존(보이지 않는 값을 조용히 지우지 않는다).
- 모델 목록은 프론트 상수(`AGENT_MODEL_OPTIONS`) — 서버 목록 API는 없다(후속, §10).

### 6.7 저장·취소·상태

- **저장** `Button type="submit"`: 바뀐 필드만 PATCH(§5.3·§5.5). 바뀐 것이 없으면 `disabled`. 저장 중 `disabled` + 버튼 라벨 앞 DS `Spinner size="small"`(라벨 "저장 중").
  - 성공: `toast({ title: "{이름}을(를) 저장했습니다", appearance: "success" })` → 다이얼로그 닫힘 → 직원 목록 재조회. 사무실 화면은 다음 폴링(10초)에 반영 — 즉시 갱신 요구 없음.
  - 400: 서버 문구를 `toast danger description`으로 + 다이얼로그 유지(입력 보존). 403: "이 직원을 편집할 권한이 없습니다". 5xx/네트워크: "저장하지 못했습니다 — agent-service 연결을 확인하세요".
- **취소 / ✕ / Esc:** 바뀐 것이 있으면 DS `ConfirmDialog` "변경 사항을 버릴까요?"(확인 "버리기" danger / "계속 편집"). 없으면 바로 닫힘. 저장 중에는 닫기 막음(`AddPersonaModal`과 같은 규칙).
- **로딩(상세 조회):** "편집"을 누르면 다이얼로그를 **바로 열고**(제목·설명은 목록 행의 이름으로) 상세 API를 부른다. 응답이 오기 전에는:
  - 미리보기 스테이지는 목록 행의 `avatarConfig`로 **이미 그린다**(목록에 있는 값이라 깜빡임 없음). 모드 라디오·랜덤·기본값 버튼은 `disabled`.
  - 탭 내용 자리에 DS `Spinner label="직원 정보 불러오는 중"`. 저장 버튼 `disabled`.
  - 응답이 오면 전 필드를 채우고 편집 상태의 기준값(dirty 판정 기준)으로 삼는다. 로딩 중에는 입력이 없으므로 덮어쓸 편집 내용이 없다.
- **상세 조회 실패:** 탭 내용 자리에 DS `EmptyState`. 403이면 제목 "이 직원을 편집할 권한이 없습니다"에 액션 없음. 그 외는 제목 "직원 정보를 불러오지 못했습니다", 설명 "agent-service 연결을 확인하세요 — {오류}", `primaryAction={{ label: "다시 시도" }}`. 이 상태에서는 저장 불가, 취소만 가능(확인 대화 없음 — 바뀐 것이 없다).
- **늦게 온 응답:** 다이얼로그를 닫았거나 다른 직원으로 다시 열었으면 이전 응답은 버린다(`useLoad`와 같은 세대 번호 방식).
- **빈 상태:** 해당 없음(편집 대상은 항상 존재).

---

## 7. DS 확장 판단 — 필수 없음

| 필요 | 해결 | 근거 |
|---|---|---|
| 스와치 선택 | DS `RadioGroup` + `Radio`(ReactNode 라벨, Radix 방향키 순회·`disabled`) | 스와치는 "여럿 중 하나" = 라디오 의미 그대로. 새 컴포넌트는 같은 동작의 예외만 늘린다 |
| 미리보기 모드 토글 | 같은 `RadioGroup`(가로) | DS에 SegmentedControl이 없고, 3개짜리 단일 선택은 라디오로 충분 |
| 탭 | DS `Tabs` | — |
| 넓은 모달 | DS `Modal className` + 로컬 CSS 폭 | 기존 `ai-team-modal` 패턴 |
| 도트 칩·썸네일 | 로컬 `SwatchDot`·`AvatarThumb`(office 폴더, `PixelSprite` 재사용) | 도트는 사무실 전용 표현 — DS 범위 밖(P3a §9와 같은 판단) |

후보(필수 아님, 후속): 다른 화면에서도 "색·모양 스와치 선택"이 필요해지면 `@chanho/react`에 `SwatchPicker`(RadioGroup 래퍼 + 그리드 + 칩 슬롯)로 승격.

---

## 8. 적용 범위 — 외형이 반영되는 모든 곳

| 표면 | 파일 | 변경 |
|---|---|---|
| 사무실 캔버스(책상·대기열·유휴·걷기·회의실·커피 산책) | `OfficeCanvas.tsx` | `avatarPaths(role, frame)` → `avatarPaths(role, frame, cfg)`, `avatarVars(slug, role)` → `avatarVars(slug, role, cfg)` |
| 대화 장면 | `OfficeDialog.tsx` | `facePaths(role, expr)` → `facePaths(role, expr, cfg)`, vars 동일 |
| 개인 오피스 패널·팀 카드·패널 목록 초상 | `OfficePanel.tsx`, `TeamCards.tsx` | `OfficePortrait`에 `avatarConfig` prop |
| AI 팀 설정 표 초상 | `AiTeamSettings.tsx` | 같음 |
| 명패 | `OfficeCanvas.tsx` 명패 | `showEmoji && emoji` → 이름 뒤 `<span aria-hidden="true">{emoji}</span>` |

`cfg`는 §5.2 정규화 객체. `OfficePortrait({ slug, role, avatarConfig, className })` — `avatarConfig`는 원문 문자열을 받아 내부에서 parse(memo).

---

## 9. 접근성 (WCAG 2.2 AA)

- **다이얼로그:** DS `Modal`(포커스 트랩·Esc·트리거 복귀). 열리면 포커스는 탭 목록의 선택 탭(첫 조작 지점). 닫히면 "편집" 버튼으로 복귀.
- **키보드 전 경로:** 탭 → 모드 라디오(←→) → 전 프레임 띠(포커스 안 받음 — 장식 정보는 이미 라디오·그룹 텍스트에 있음) → 랜덤 → 기본값 → 탭 목록(←→) → 그룹마다 라디오(방향키 순회, 선택 불가 항목은 건너뜀 — Radix 기본) → Switch → 취소·저장. 마우스 전용 동작 없음(스와치 hover 미리보기 없음 — 선택이 곧 미리보기).
- **이름:** 모든 스와치의 접근 이름 = 텍스트 라벨("올리브 베이지", "꽃핀 · 디자인 표식과 겹침"). 그룹 이름 = legend. 아이콘 전용 버튼 없음(랜덤·기본값·편집 모두 텍스트 병기, 편집은 추가로 `aria-label`로 직원 이름 포함).
- **상태 알림:** 랜덤·기본값 결과는 `role="status"`(§6.3). 저장 결과는 토스트(DS가 live region). 선택 불가 이유는 라디오 라벨 텍스트에 포함 — 비활성 상태만으로 전달하지 않는다.
- **대비:** 칩 텍스트는 DS 텍스트 토큰(검증된 페어). 도트 칩 자체는 색 정보를 텍스트가 대신하므로 1.4.11 대상 아님. 선택 불가 부연은 `ai-team-subtle`(기존 — text-subtle, 4.5:1 이상 페어).
- **포커스 가시성:** DS Radio·Button·Tabs 기본 포커스 링. 스크롤 영역(`.ai-avatar-editor-body`) 안 포커스가 가려지지 않게 `scroll-padding-block: var(--chanho-space-200)`(2.4.11).
- **모션:** reduced-motion에서 미리보기 애니 전부 정지(§6.3).
- **다크모드:** 다이얼로그 크롬은 DS 토큰이라 자동. 미리보기 스테이지는 `.ai-office` 스코프라 `[data-theme="dark"]`에서 밤 사무실 바닥·외곽선으로 바뀐다(`agp62_*_dark.png`). 캐릭터 색은 테마 무관.

---

## 10. 레퍼런스 없음 — 임시 적용·후속 목록 (무음 누락 금지)

| 항목 | 이번 처리 | 후속 |
|---|---|---|
| 캐릭터 메이커 레퍼런스 캡처 | **없음** — 파츠 종류·수는 팀 리드 지시(6~8/6~8/8/10/5~6)를 그대로 따르고, 배치·모양은 P3a 도트 문법에서 창작 | 사용자 확인 |
| 헤드폰(요구 예시) | 추가 액세서리에서 **제외**(§2.5 근거) | 사용자가 원하면 "이어머프" 등 다른 실루엣으로 재설계 |
| 더 어두운 피부톤 | `c`가 하한(눈 대비) | 눈 하이라이트 방식 설계 후 추가 |
| 머리색 `0`·`3` 다크 뒷모습 대비 | 기존값 유지 | 외곽선 대비 ≥1.5가 되게 1단 밝히기 검토(기존 직원 외형이 바뀌므로 사용자 확인 필요) |
| 모델 목록 | 프론트 상수 5개 + 목록 밖 보존 | 서버 `GET /api/agent/models`(허용 모델 목록) |
| 액세서리 조합(2개 이상) | 단일 값 | 필요 시 `accessory2` 키 + 자리 충돌 규칙 확장 |
| 공용 직원 편집 | 이 화면에서 불가(기존 정책) | myFront `/app` 전사 관리 화면에 같은 다이얼로그 이식 |
| 스와치 공통 컴포넌트 | 로컬 | 두 번째 사용처가 생기면 DS `SwatchPicker` |

---

## 11. 제출 전 체크 (product-design §7)

- [x] 캔버스 밖 UI는 `--chanho-*`만, 도트는 `--office-*`(hex는 `ai-office.css` 정의 블록 한 곳)
- [x] 레퍼런스 없는 부분은 §10에 명시(헤드폰 제외 근거 포함)
- [x] 스와치 = 도트 칩 + 이름 텍스트(색만으로 전달하지 않음), 선택 불가 이유도 텍스트
- [x] 키보드만으로 전 흐름(라디오 방향키·탭·스위치·저장) — 마우스 전용 없음
- [x] 아이콘 전용 버튼 없음, 편집 버튼 `aria-label`에 직원 이름
- [x] 라이트/다크 렌더 확인(`agp62_*_light/dark.png`)
- [x] 저장 중·실패·변경 버림 확인 상태가 화면에 드러남
- [x] 대표 조합 14개 × 16프레임 렌더(`agp62_combos_*`), 책상 가림 확인(`agp62_desk_*`), 파츠별 가용성(`agp62_extras_*`), 머리 × 롤 모자(`agp62_hair_*`)
- [x] 기본값 = 운영 도트 픽셀 동일(스크립트 자체 검사, 6롤 × 16프레임)
- [x] §6 핸드오프 항목(컴포넌트·토큰·상태·접근성·후속·DS 확장) 전부 채움

---

## 부록 E. 신규 스프라이트 매트릭스 원문

`parts_agp62.py`가 정본(여기는 사본 — 고치면 둘 다). 전부 폭 16. 행 번호는 0부터, 적힌 행 이후는 `.`. 계열 `char`. 새 문자 `E`/`e` = 추가 액세서리 색.

### E.1 머리 레이어

`short`는 원본에서 추출(`AVATAR_STAND`·`AVATAR_BACK`의 0~11행 `H`/`h` 칸) — 매트릭스를 따로 두지 않는다.

#### `HAIR_BOB_FRONT` (0~12행)
```
................
................
...KKHHHHHHKK...
..KHHHHHHHHHHK..
.KHHHHHHHHHHhhK.
.KHHHHHHHHHHhhK.
.KHHHHSSSSHHhhK.
.KHHSSSSSSSSHhK.
.KHH........HhK.
.KHH........HhK.
.KHh........hhK.
.KhK........KhK.
..KK........KK..
```
#### `HAIR_BOB_BACK` (0~11행)
```
................
................
...KKHHHHHHKK...
..KHHHHHHHHHHK..
.KHHHHHHHHHHhhK.
.KHHHHHHHHHHhhK.
.KHHHHHHHHHHhhK.
.KHHHHHHHHHHhhK.
.KHHHHHHHHHHhhK.
.KHHHHHHHHHHhhK.
.KhhhhhhhhhhhhK.
..KKKKKKKKKKKK..
```
#### `HAIR_LONG_FRONT` = `HAIR_BOB_FRONT` 0~10행 + (11~15행)
```
.KHK........KHK.
.KHHK......KHHK.
.KHHK......KHHK.
.KHhK......KhHK.
..KKK......KKK..
```
#### `HAIR_LONG_BACK` = `HAIR_BOB_BACK` 0~10행 + (11~15행)
```
..KHHHHHHHHHhK..
...KHHHHHHHhK...
...KHHHHHHHhK...
...KhHHHHHhhK...
....KKKKKKKK....
```
#### `HAIR_BANGS_FRONT` = short 앞 + 6·7행 교체 / 뒤 = short 뒤
```
6: ...HHHHHHHHHh...
7: ...H..H..H..H...
```
#### `HAIR_CURLY_FRONT` (0~9행)
```
................
...KKKKKKKKKK...
..KHHhHHHHhHHK..
.KHhHHHhHHHHhHK.
.KHHHhHHHhHHhhK.
.KHhHHHHHHHhHhK.
.KHHHhSSSShHHhK.
.KHhSSSSSSSShHK.
.KHH........HhK.
..Kh........hK..
```
#### `HAIR_CURLY_BACK` (0~10행)
```
................
...KKKKKKKKKK...
..KHHhHHHHhHHK..
.KHhHHHhHHHHhHK.
.KHHHhHHHhHHhhK.
.KHhHHHHHhHHhHK.
.KHHHhHHhHHhHhK.
.KHhHHHHHHhHHhK.
.KHHhHHhHHHHhhK.
..KhHHhHHhHHhK..
...KhhhhhhhhK...
```
#### `HAIR_PONYTAIL_FRONT` = short 앞 + 왼쪽 0~2열 교체
```
4: KK (0~1열)
5: KhK
6: KHK
7: KHK
8: KhK
9: .KK
```
#### `HAIR_PONYTAIL_BACK` = short 뒤 0~8행 + 9~15행
```
 9: ...hHHHhhHHHh...
10: ...KhhhKKhhhK...
11: ......KhhK......
12: ......KHHK......
13: ......KHHK......
14: ......KHhK......
15: .......KK.......
```
#### `HAIR_BUZZ_FRONT` (0~5행) / 뒤 = short 뒤의 `H`를 전부 `h`로
```
................
................
...KKhhhhhhKK...
..KhhhhhhhhhhK..
..KhhhhhhhhhhK..
...h........h...
```

### E.2 추가 액세서리 레이어

#### `EXTRA_GLASSES_FRONT` (7~10행, **피부 위에만**) — 뒤 없음
```
 7: ....eee..eee....
 8: ...eEEEeeEEEe...
 9: ...eEEE..EEEe...
10: ....eee..eee....
```
#### `EXTRA_BLUSH_FRONT` (10행, **피부 위에만**) — 뒤 없음
```
10: ...EE......EE...
```
#### `EXTRA_SCARF_FRONT` (12~16행) / `EXTRA_SCARF_BACK` (12~13행)
```
12: ...KEEEEEEEEK...        12: ...KEEEEEEEEK...
13: ..KeEEEEEEEEeK..        13: ..KeeeeeeeeeeK..
14: ....KEeK........
15: ....KEeK........
16: .....KK.........
```
#### `EXTRA_BOWTIE_FRONT` (12~13행) — 뒤 없음
```
12: ....KEEKKEEK....
13: ....KEe..eEK....
```
#### `EXTRA_CAP_FRONT` / `EXTRA_CAP_BACK` (0~6행)
```
......KKKK......        ......KKKK......
....KKEEEEKK....        ....KKEEEEKK....
...KEEEEEEEeK...        ...KEEEEEEEeK...
..KEEEEEEEEEeK..        ..KEEEEEEEEEeK..
..KEEEEEEEEEeK..        ..KEEEEEEEEEeK..
..KKeeeeeeeeKK..        ..KEEEK..KEEeK..
...KKKKKKKKKK...        ..KKKKK..KKKKK..
```
#### `EXTRA_FLOWER_FRONT` (3~5행) / 뒤 = 앞의 좌우 반전
```
3: ....E...........
4: ...EeE..........
5: ....E...........
```

### E.3 MANAGER 롤 액세서리

#### `ACC_MANAGER` (9~15행)
```
 9: ..K.............
10: KKKKK...........
11: KAAAK...........
12: KAaaK...........
13: KAAAK...........
14: KAaaK...........
15: KKKKK...........
```
#### `ACC_BACK_MANAGER` (10~15행)
```
10: ............KKKK
11: ............KaaK
12: ............KaaK
13: ............KaaK
14: ............KaaK
15: ............KKKK
```
