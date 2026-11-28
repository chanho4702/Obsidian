# agent-service P2c — 운영 원칙 잔여 3건 (AGP-42·43·44)

2026-09-26. 스펙 `specs/2026-09-05-agent-service-design.md` §10.4(운영 원칙 4, 되돌리지 말 것) 중
P2a에서 이슈로 이연된 3건을 구현한다. 기반: P2a 완결본(agent-service main 6b98e55).

## 현재 상태(실측)

- §10.4-1 절반 구현됨: 워커 프롬프트에 최근 코멘트 10건 포함(`RunService.buildJob` → `WorkerLauncher.buildPrompt`, 데이터 경계 + 규약 우선 문구). **없는 것**: USER 트리거 run을 만들 API 자체(RunController에는 cancel/resume/list뿐), 지시문 첨부 수단.
- §10.4-2 절반 구현됨: `run.model` 컬럼(V3)과 `buildCommand`의 `--model` 배선. **없는 것**: 자동화 정책 기본값(Dispatcher가 항상 model=null), 오버라이드 입구.
- §10.4-4 미구현: `report_result(DONE)`/프로세스 성공 → 곧바로 run DONE, 이슈 done 전환은 워커 자신이 함. 리뷰어 검증 없음.

## 설계 결정

- **D-P2c-1 (워크스페이스 재사용)**: 워커 커밋은 로컬 워크스페이스에만 남는다(푸시 없음, CommitLinkParser가 `origin/main..HEAD` 파싱). 따라서 REVIEW run과 반려-fix continuation은 **원 TASK run의 워크스페이스를 재사용**한다(clone·하네스 실체화 생략, mcp-config는 기존 방식대로 형제 디렉터리). 이를 위해 `Run.workspacePath`를 실제 경로로 영속화한다(지금은 "pending" 고정) — `WorkerResult.workspacePath`를 `applyOutcome`에서 기록.
- **D-P2c-2 (리뷰 판정 채널)**: 리뷰어의 판정 = `report_result` status. DONE=통과(리뷰어가 스스로 `update_issue_status done`+승인 코멘트), FAILED=반려(리뷰어가 지적 코멘트를 남긴 뒤 FAILED 보고). 반려 시 시스템이 **원 페르소나 명의 fix TASK continuation**(attempt+1, 같은 워크스페이스)을 만든다 — 지적 코멘트는 기존 recentComments 경로로 fix 프롬프트에 자동 유입. attempt 한도 소진 시 기존 규칙대로 BLOCKED.
- **D-P2c-3 (TASK 워커 규약 변경)**: 무인 TASK 워커 프롬프트에서 "이슈 done 전환"을 금지한다(보고서·report_result까지만). done 전환 권한은 REVIEW run 통과 시 리뷰어에게만. 리뷰가 못 뜨는 설정 결함(리뷰어 페르소나 미존재 등)이면 이슈에 경고 코멘트를 남기고 run만 DONE — 이슈는 inprogress에 남아 사람 눈에 띈다(fail-closed, "검증 없는 확정 없음").
- **D-P2c-4 (REVIEW 무한루프 가드)**: REVIEW run의 DONE/FAILED은 새 REVIEW를 만들지 않는다(type 검사). REVIEW run의 인프라 실패(타임아웃 등)는 기존 retry/BLOCKED 경로.
- **D-P2c-5 (모델 정책 해석 순서)**: USER 지정 > 프로젝트별 맵(`platform.agent.scheduler.project-models.<KEY>`, repos와 동일한 대소문자 무관 조회) > 전역 기본(`platform.agent.scheduler.default-model`) > null(워커 기본). REVIEW run은 `platform.agent.review.model`이 있으면 그걸, 없으면 위 해석.
- **D-P2c-6 (USER run 권한)**: `POST /api/agent/runs`는 ADMIN(cancel/resume과 동일 — 예산을 소모하는 행위). instruction은 TEXT, 프롬프트에서 `<사용자-지시>` 경계로 감싼다(코멘트와 동일한 인젝션 방어, 규약 우선 문구 유지).
- **V4 마이그레이션**: `run.instruction TEXT`, `run.parent_run_id BIGINT REFERENCES run(id)`(REVIEW·fix continuation 계보 추적).

## 태스크

- **T1** (V4 + 도메인): V4 마이그레이션, `RunType.REVIEW`, Run 엔티티(instruction·parentRunId·workspacePath 실제 영속화·REVIEW 팩토리·워크스페이스 승계 continuation), 모델 정책 해석(SchedulerProperties default-model/project-models + Dispatcher 배선). 테스트.
- **T2** (AGP-42 USER run): RunController POST + RunService.createUserRun(페르소나 해석·중복 409·모델 해석·즉시 execute), WorkerJob.instruction + buildPrompt `<사용자-지시>` 섹션. 테스트.
- **T3** (AGP-44 리뷰 상시화): ReviewService — TASK DONE 양 경로(RunToolService.completeRun 후처리 + RunService.applyOutcome)에서 REVIEW run 생성·실행, WorkerLauncher 기존-워크스페이스 모드 + 리뷰 프롬프트, REVIEW 종결 후처리(반려→fix continuation), `platform.agent.review.*` 설정, TASK 프롬프트 규약 문구 수정(D-P2c-3), 설정 결함 경고 코멘트. 테스트(무한루프 가드·양 경로·반려 루프 포함).
- **T4** (문서·마감): agent-service CLAUDE.md §5 갱신(리뷰 루프·USER run·모델 정책), 위키 "AI 팀 사용 가이드"(page 47) 갱신, AGP-42/43/44 도그푸딩 마감(보고서·done). 최종 리뷰.

태스크당 구현 → 리뷰 게이트(스펙+품질) → 픽스 순. 같은 리포 단독 작업이므로 태스크는 순차 실행.
main 직접 커밋·푸시(배포 트리거 — 게이트 통과 필수), 페이블 세션이므로 Codex 교차검증 없음(자체 검증).
