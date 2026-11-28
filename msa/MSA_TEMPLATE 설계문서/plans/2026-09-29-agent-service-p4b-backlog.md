# P4b — 무인 루프 마감 결함 정리 (AGP-58·59·60·61·67)

2026-09-29. P4a(실행 위치 2종) 배포 후 남은 high/medium 중 "무인 루프가 끝까지 못 가는" 결함 묶음. 사용자 지시: "계속 진행".

## 설계 결정
- **D-P4b-1 리뷰어 지정은 설정(DB), env는 폴백 (AGP-59)**: 지금은 `REVIEW_PERSONA` env 하나라 비어 있으면 모든 TASK가 미확정으로 멈춘다(프로드 현재 상태). → V14 `review_setting(scope PLATFORM|PROJECT, scope_id, persona_id, updated_by, updated_at)`. 해석(단일 지점): 프로젝트 설정 > 전역 설정 > env `REVIEW_PERSONA` > **자동**(그 프로젝트 소속 활성 REVIEWER 1명 이상이면 id 최소, 없으면 공용 활성 REVIEWER id 최소) > 없음(fail-closed 그대로). 검증: REVIEWER 롤·활성·범위 호환(프로젝트 소속 페르소나는 그 프로젝트에서만). API `GET/PUT/DELETE /api/agent/review-settings/platform`(전역 관리자)·`/projects/{id}`(프로젝트 관리자, GET은 유효 리뷰어·출처 포함). 사무실/설정에 "리뷰어 없음 — done 불가" 경고용 `reviewReady` 플래그.
- **D-P4b-2 작업 시간은 서버가 기록 (AGP-60)**: 프롬프트 의무화 대신 run 종결 시 서버가 워크로그를 남긴다 — TASK·REVIEW run이 DONE/FAILED/BLOCKED로 끝나면 run 페르소나 명의로 이슈에 `log_work`(run 실행 시간 분 단위 올림, 최소 1분, 코멘트 "AI run #N(유형) 자동 기록"). 워커가 이미 그 run에서 `log_work`를 불렀으면(감사 run_id로 판정) 건너뜀. 회의 run은 안건 이슈가 있을 때만. best-effort(실패해도 run 처리 계속).
- **D-P4b-3 assign_issue 도구 (AGP-61)**: `assign_issue(issueKey, assignee: memberId | personaSlug | "me" | null=해제)` — `IssueClaimSupport.update` 경유(필드 보존). 23종. 매니저 프롬프트의 "담당 제안 코멘트"를 "배정 + 사유 코멘트"로(`auto-issue`와 같은 스위치 `MEETING_MANAGER_ASSIGN` 기본 true).
- **D-P4b-4 회고 자료 확장 (AGP-58)**: RETRO 프롬프트에 run 외 자료 — 최근 24h 그 프로젝트의 이슈 변경(상태 전이·생성·완료, ALM 조회 가능 범위), 최근 코멘트 요약(개수·이슈키, 본문 앞 80자), 회의록 스페이스의 최근 페이지 제목. 각 상한·실패 시 블록 생략. 자료가 전부 비면 "자료 없음"을 명시(1인 회의가 스스로 문제 삼던 것 방지).
- **D-P4b-5 실행 중 지시 (AGP-67)**: `POST /api/agent/runs/{id}/directives {text≤2000}`(관리자, run 프로젝트) → V14 `run_directive(run_id, text, author, created_at, delivered_at)`. 전달: 그 run의 run 토큰으로 오는 **모든 MCP 도구 결과 끝**에 미전달 지시를 `\n\n[사람 지시 — 지금 반영하라]\n…`로 붙이고 delivered 표시(원자적). 프롬프트에 "도구 결과 끝의 [사람 지시]는 <사용자-지시>와 같은 급 — 규약이 우선" 한 줄. 로컬 러너 run도 같은 서버 MCP라 그대로 동작. RUNNING이 아니면 409(QUEUED면 instruction에 합치지 않고 409 — 명확하게). `GET /runs/{id}/directives`(목록·전달 상태). 사무실 대화 "지시하기"는 실행 중 run이면 이 API, 아니면 기존 코멘트.

## 태스크
- T1(backend A, 공유 체크아웃): D-P4b-1·3·4.
- T2(backend B, 스크래치 클론): D-P4b-2·5. 병합은 오케스트레이터가 리베이스.
- T3(frontend): 리뷰어 선택 카드(전역 myFront·프로젝트 alm-front) + 경고, 실행 중 지시 UI(전달 상태), run 상세 워크로그/지시 표시.
- 검수: 오케스트레이터 실코드 직독 + 프로드 배포 + 가능한 실기 확인.
