# P3b — 회의 run 4종 + 사무실 게시판 게시 (AGP-15·41)

2026-09-27. 스펙 §6(회의 run)·§8(게시판 — "회고 run이 일일/스프린트 보고를 위키에 쓰고 사무실 게시판에 게시"). 검수 방식: 사용자 지시로 이번 웨이브는 **오케스트레이터가 직접 실코드 리뷰**(리뷰 서브에이전트 없음).

## 설계 결정

- **D-P3b-1 (회의 = 워커 run)**: 회의 run은 별도 엔진이 아니라 기존 워커 파이프라인의 run 타입 3종 추가(MEETING/RETRO/ESCALATION — REVIEW는 P2c 기존). 워커(claude -p)가 회의 프롬프트로 참석 페르소나들을 롤플레이 오케스트레이션(하네스 6롤)하고, 산출물은 위키 회의록 페이지(MCP create_page) + report_result.
- **D-P3b-2 (회의는 clone 없음)**: 회의 run은 코드 워크스페이스가 필요 없다 — WorkerLauncher에 회의 모드(clone·리포 매핑 생략, 빈 워크스페이스 + 하네스 실체화만). repoUrl 해석 실패로 회의가 죽는 일이 없어야 한다. 회의 run은 이슈 없이도 존재 가능 → run.issue_key nullable화는 하지 않고, 회의 대상 표기는 `MEET-<projectId>` 형태 합성 키 대신 **이슈 선택형**: 안건 이슈(에픽)가 있으면 그 키, 없으면 프로젝트 대표 문자열("PROJECT-<id>") — 기존 컬럼(NOT NULL varchar40) 재사용, 커밋 파서·claim은 회의 타입에서 스킵.
- **D-P3b-3 (산출물 연계)**: V6 `run.output_page_id BIGINT` — 워커가 `report_result`의 새 선택 인자 `pageId`로 회의록/보고 페이지를 보고하면 run에 기록. 게시판·감독 화면이 이걸로 위키 링크를 만든다. 보고서 의무 규약과 합치("보고 없는 완료 없음").
- **D-P3b-4 (트리거)**: ① 수동 `POST /api/agent/meetings`(ADMIN) {type, projectId, agendaIssueKey?, agenda?(지시문 재사용 — run.instruction), personaSlugs?(생략 시 롤 기본 참석 규칙: 계획=PLANNER+DESIGNER+FRONTEND+BACKEND, 회고=전원, 에스컬레이션=관련 롤+REVIEWER)} ② 회고 주기: `platform.agent.meetings.retro-cron`(기본 빈=off, Spring cron) — 프로젝트 목록은 스케줄러 repos 매핑 키 기준 ③ 에스컬레이션 자동: BLOCKED 승격 지점(handleRetryOrBlock·리뷰 반려 한도)에서 `meetings.auto-escalation`(기본 false — 비용) 켜져 있으면 ESCALATION run 생성(무한루프 가드: ESCALATION run 자신의 BLOCKED는 재발화 금지).
- **D-P3b-5 (회의 프롬프트)**: 참석 페르소나(이름·롤·말투)·회의 종류·안건(이슈 컨텍스트·최근 코멘트·instruction)·회의록 위키 템플릿(참석자/안건/논의/**결정**/액션아이템→이슈 링크)·규약(결정→이슈 생성은 create_issue 사용하되 `meetings.auto-issue`(기본 true — 스펙 "프로젝트 설정으로 자동 허용 가능") false면 request_gate(PLAN)) 명시. 스페이스: `meetings.space-id` 설정(회의록 쓰는 위키 스페이스, 필수 — 미설정이면 fail-closed 경고 코멘트 없이 API 400).
- **D-P3b-6 (리뷰 상시화와의 관계)**: 회의 run(MEETING/RETRO/ESCALATION)의 DONE은 REVIEW run을 만들지 않는다(코드 산출물이 없음 — ReviewService 가드에 TASK 한정 이미 있음, 확인만). 회의 run 자체는 게이트/예산/킬스위치 파이프라인 그대로 탄다.
- **D-P3b-7 (게시판)**: office API에 `boardPosts[]` — 최근 MEETING/RETRO/ESCALATION run 중 DONE + output_page_id 있는 것 5건(type·issueKey/프로젝트·pageId·제목은 위키 조회 없이 run 요약으로 — 제목 조회는 프론트가 위키 API로 하지 않고 "회의록/일일 보고" 라벨+시각으로 충분, MVP). 프론트 게시판 팝오버에 표시 + "회의 소집" 버튼(ADMIN, 종류·안건 입력 → POST /meetings).

## 태스크
- T1 (backend): RunType 3종·V6·meetings API·런처 회의 모드·회의 프롬프트·report_result pageId·자동 에스컬레이션·회고 cron·office boardPosts. 테스트.
- T2 (frontend): 게시판 팝오버 확장(boardPosts — 회의록 링크)+회의 소집 모달. 테스트.
- 검수: 태스크별 오케스트레이터 직접 diff 리뷰 → 픽스 → 푸시 → 도그푸딩 마감. 실기 회의 run 1회 스모크는 워커 환경(claude CLI) 있는 로컬에서 선택 실행.
