# P4a — 실행 위치 2종: 서버 워커 환경 + 로컬 러너 (AGP-68·69)

2026-09-27 사용자 결정: "둘 다 해야지." 플랫폼 지시(맡아줘·USER run·스케줄러 픽업·회의)가 실제로 실행되는 곳을 둘로:
① **서버**(24시간, LLM API 키 과금) ② **로컬 러너**(사용자 PC, 그 사람의 Claude 구독 — PC가 켜져 있어야 함). 설정에서 실행 위치 선택.

## 현황(실측)
- 프로드 agent-service 컨테이너(eclipse-temurin:24-jre)에는 `claude`·`git`이 없다 → 지금 프로드에서 run은 launch 즉시 사고형 BLOCKED. 실기 E2E 성공은 호스트 프로세스(이 PC)로 돌렸기 때문.
- 워커 파이프라인(WorkerLauncher: 워크스페이스·clone·하네스·run 토큰·mcp-config·claude -p·결과 파싱·커밋 파서)은 완성돼 있다 — 문제는 "어디서 실행하느냐"뿐.

## 설계 결정
- **D-P4-1 (실행 위치 = run 속성)**: V13 `run.execution_site VARCHAR(10)`(SERVER|LOCAL) + `run.runner_id BIGINT NULL`. 결정 순서: 요청 지정 > 프로젝트 설정(`project_execution_site` — 프로젝트 AI 팀 설정) > 전역 기본(`platform.agent.execution.default-site`, 기본 SERVER). LOCAL인데 온라인 러너가 없으면 QUEUED 유지(러너가 오면 집어감) + 사무실에 "러너 대기" 표시.
- **D-P4-2 (서버 워커 환경 — AGP-68)**: agent-service 이미지를 **워커 가능 이미지**로: Node LTS + `@anthropic-ai/claude-code`(버전 고정) + git 포함 멀티스테이지 Dockerfile. 워크 디렉터리 볼륨(`/work`), 하네스 번들 경로(이미지에 `.claude` 번들 COPY 또는 볼륨 — 리포 규약 보고 판단), 인증은 기존 CredentialResolver(ANTHROPIC_API_KEY run별 주입) — **서버 모드는 API 키 필수**(구독 세션 파일 마운트 금지 — P2 결정: 컨테이너 내 구독 인증 취약). 리포 clone용 자격증명: 공개 리포는 불필요, 비공개는 run-scoped git 토큰(후속 — 이번엔 공개 리포 + 문서화). compose 배선(볼륨·env), 이미지 크기·보안(non-root 유지) 고려.
- **D-P4-3 (로컬 러너 — AGP-69)**: 새 모듈(agent-service 리포 내 `runner/` 서브프로젝트 또는 별도 경량 CLI — 판단은 구현자, 권장: agent-service 리포 안 별도 Gradle 서브모듈로 실행 jar 1개 = 기존 WorkerLauncher 코드 재사용).
  - 등록: AI 팀 설정에서 "러너 토큰" 발급(러너 전용 PAT 종류 — 사람 PAT·run 토큰과 구분, 발급자·프로젝트 범위) → PC에서 `java -jar agent-runner.jar --server https://… --token agr_…`.
  - 폴링: `POST /api/agent/runners/heartbeat`(30초 — 러너 버전·OS·동시 한도·현재 run 목록) + `POST /api/agent/runners/claim`(LOCAL run 1건 원자적 배정 → run 토큰·작업 명세 반환). 서버가 run을 RUNNING으로 두는 건 claim 시점.
  - 실행: 러너가 로컬에서 WorkerLauncher와 같은 절차(clone·하네스·claude -p·run 토큰 MCP) — 인증은 **그 PC의 Claude 로그인(구독)** 또는 러너 env의 키.
  - 보고: `POST /api/agent/runners/runs/{id}/result`(종료 코드·세션·비용·커밋 링크 입력·원문 tail) → 서버가 기존 applyOutcome 경로로 처리(리뷰 상시화·실패 정책·에스컬레이션 전부 동일 적용).
  - **생존 판정**: heartbeat 90초 끊기면 러너 오프라인, 그 러너의 RUNNING run은 사고형 BLOCKED("러너 연결 끊김")+알림.
- **D-P4-3b (토큰 위생 — 사용자 합의 2026-09-27)**: 사람용 직원 토큰(agp_) 발급 시 만료 기본 90일(요청에서 1~365일 지정, 무기한은 전역 관리자만 명시 선택). 만료 7일 전 발급자에게 알림(AlertService 메일 + AI 팀 화면 경고 배지). 러너 토큰(agr_)은 별도 종류 — 권한은 heartbeat·claim·결과 보고만(MCP 도구 호출 불가), 직원 토큰은 도구만(러너 API 불가). 기존 무기한 토큰은 그대로 두되 화면에 "무기한" 경고.
- **D-P4-4 (사무실)**: run 상태는 두 위치 동일하게 렌더. 추가 표지만: LOCAL run은 책상 모니터에 작은 "집" 아이콘, 러너 대기 중인 QUEUED는 "러너 대기" 라벨. AI 팀 설정에 러너 목록(온라인/오프라인·마지막 heartbeat·현재 run)·러너 토큰 발급·프로젝트 실행 위치 선택.

- **D-P4-5 (서버 실행 격리 — 2026-09-27 검수 결정, D-P4-2 수정)**: 워커를 agent-service 컨테이너 안에서 돌리지 않는다. 같은 uid 프로세스는 `/proc/1/environ`으로 마스터 키·DB 비밀번호·내부 토큰을 읽을 수 있고, 플랫폼 네트워크에서 postgres·redis·내부 API에 닿는다(프롬프트 주입 한 번이면 끝). → SERVER run은 **플랫폼 러너 컨테이너**(AGP-69 러너 프로그램과 같은 코드, 비밀 없음, 격리 네트워크, nginx 경유)가 claim해 실행. `runner.kind` PLATFORM|LOCAL: PLATFORM은 SERVER run만, claim 응답에 해석된 LLM 키를 받음(`AGENT_PLATFORM_RUNNER_TOKEN` env 부트스트랩, API 발급 불가); LOCAL은 LOCAL run만, 플랫폼·프로젝트 키를 절대 받지 않음(그 PC 구독/자기 키 — 과금 분리). `platform.agent.execution.in-process`(기본 true=로컬 dev, compose는 false). agent-service 이미지는 JRE 유지, claude·git·node·jdk는 러너 이미지로.

## 태스크
- T1 AGP-68 서버 워커 이미지(ops 성격 — backend/ops 엔지니어): Dockerfile·compose·CI 이미지 빌드·프로드 스모크(무해한 테스트 run 1건).
- T2 AGP-69 백엔드: execution_site·러너 도메인(V13)·러너 API·생존 판정·배정 원자성.
- T3 AGP-69 러너 모듈: 실행 jar(폴링·실행·보고), WorkerLauncher 재사용.
- T4 프론트: AI 팀 설정 러너 섹션·실행 위치 선택·사무실 표지.
- 검수: 오케스트레이터 직독 + 로컬 러너 실기 E2E(이 PC에서 러너 → 프로드 서버).
