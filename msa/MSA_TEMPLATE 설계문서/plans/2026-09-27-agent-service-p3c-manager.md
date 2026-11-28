# P3c — 관리 에이전트(매니저 페르소나) MVP (AGP-45)

2026-09-27. 스펙 §10.4-3(운영 원칙: "매니저 페르소나가 보드 정리·작업 배분·진행 독려·검증 조율을 담당 — 사람은 매니저의 보고를 받는 구조"). 검수: 오케스트레이터 실코드 직독(P3b와 동일).

## 설계 결정

- **D-P3c-1 (매니저 = 클론 없는 run 재사용)**: 새 엔진 없이 P3b 회의 파이프라인 재사용 — `RunType.MANAGER`를 clone·claim 없는 run 계열(MEETING_TYPES 포함)로 편입하되 프롬프트만 매니저 전용. `PersonaRole.MANAGER` 추가(기존 6롤 + 1, DB varchar라 additive).
- **D-P3c-2 (트리거)**: `platform.agent.meetings.manager-cron`(기본 빈=off, retro-cron과 동일 패턴·같은 스케줄링 설정 클래스) — repos 매핑 프로젝트별 1건. 수동 소집은 meetings API에 type=MANAGER 허용(참석 규칙: MANAGER 롤 활성 페르소나 1명 단독 — 없으면 400/cron 스킵 로그).
- **D-P3c-3 (매니저 순찰 자료)**: 서버가 프롬프트에 실어주는 요약 — ① 최근 24h run 라인(회고와 동일 재사용) ② 대기 게이트 목록(kind·요청 요약·경과시간) ③ **정체 신호**: inprogress인데 활성 run 없는 이슈(N일 경과), BLOCKED run 목록. ③은 서버 조회로 산출(alm search + run 조인 — 구현 난도 보고 단순화 허용: 최소 ①+②는 필수, ③은 프롬프트 규약으로 "search_issues로 직접 점검"을 지시해도 좋다 — 구현자가 판단·보고).
- **D-P3c-4 (매니저 행동 범위)**: MVP는 **코멘트와 보고**만 — 정체 이슈 독려/정리 코멘트(add_comment), 우선순위 정정(update_issue priority), 처리 제안. **배분(assign)·라벨 부여 도구는 이번에 안 만든다**(후속 티켓로 등록: assign_issue 도구). 이슈 상태 전이 금지(claim 금지 — 매니저는 실무자가 아니다). 일일 매니저 보고 페이지(보드 현황·병목·독려 내역·사람에게 필요한 결정) 작성 → report_result(pageId 필수 — 게시판 게시, "사람은 보고를 받는다").
- **D-P3c-5 (프론트)**: MANAGER 타입 라벨("매니저 보고")·아이콘을 AgentGlyphs·게시판·run 목록에 추가. MANAGER 롤 라벨·아바타 변형(픽셀 — 디자이너 스펙의 slug 해시 변형 규칙 재사용, 롤 구분 요소는 클립보드) — 아바타 매트릭스 신작은 과하면 기존 롤 중 시각 재사용+명판 구분 허용(구현자 판단·보고).

## 태스크
- T1 (backend): enum 2종·참석 규칙·매니저 프롬프트·manager-cron·meetings API 허용·순찰 자료·테스트. 후속 티켓(assign_issue) AGP 등록은 오케스트레이터가.
- T2 (frontend): MANAGER 라벨·글리프·게시판/run 목록 표기(+아바타 처리 보고). 소집 모달에 MANAGER 종류 추가.
- 검수: 오케스트레이터 직독 → 픽스 → 푸시 → 도그푸딩 마감.
