# agent-service 품질부채 high 4건 (AGP-37·48·52·53)

2026-09-26. P2c(a3fbd0b..23ad069) 위에서 진행. P2a 최종 리뷰·도그푸딩 실측에서 이연된 결함 중 급한 4건.

## 설계 결정

- **D-H1 (AGP-52, 디스패처 기아)**: `Dispatcher.pickNewIssue`가 `search(page=0)` 한 페이지만 보므로, 그 페이지가 활성 run 보유·예산 초과·프로젝트 한도 초과 이슈로 가득 차면 뒤 페이지의 정당한 후보가 영구 기아. 수정: 페이지 순회(후보를 찾거나 마지막 페이지에 닿을 때까지, 상한 N페이지 — 폭주 방지 5페이지 기본, 설정 가능). 검색 필터 개선(서버에 "활성 run 없는 것만" 조건)은 alm-backend 계약 변경이라 범위 밖.
- **D-H2 (AGP-53, error 보존)**: `Run.fail/block/cancelWithNote`가 error를 대입 덮어쓰기 — resume 노트·취소 노트가 원인 기록을 지운다. 수정: 기존 error가 있으면 구분자(`\n---\n` + 타임스탬프 접두)로 append. 컬럼은 TEXT라 폭 문제 없음(단, 무한 성장 방지 상한 — 예: 8000자 초과 시 앞부분 유지+말줄임 표기, 최초 원인이 잘리지 않게 **앞을 보존**). WorkerResult.failure 데드 오버로드(3-인자) 제거 동봉(호출부 확인 후).
- **D-H3 (AGP-37, update_issue 도구)**: 기존 `AlmClient.update`(full-replace PUT + expectedVersion 409) 재사용. 도구 인자: issueKey 필수 + title/description/priority 선택(널=미변경). 흐름: getByKey→현재 값에 변경분 머지→PUT(expectedVersion), 409 시 1회 재조회·재시도 후 실패는 그대로 전파(claim과 동일 패턴 — IssueClaimSupport 참고). Audited.run 감사·ToolActor 페르소나 규약 준수. 도구 22종이 된다(문서 갱신).
- **D-H4 (AGP-48, 워커 env 화이트리스트)**: `ProcessCommandExecutor`가 부모 env 전체 상속 + putAll — 진짜 커튼으로 교체: `environment().clear()` 후 화이트리스트만 주입. Windows에서 git/claude 실행에 필요한 최소 세트(PATH, SystemRoot, SystemDrive, TEMP, TMP, USERPROFILE, APPDATA, LOCALAPPDATA, PROGRAMDATA, COMSPEC, PATHEXT, HOMEDRIVE, HOMEPATH — 실측으로 조정) + 인증 2종(CLAUDE_CODE_OAUTH_TOKEN/ANTHROPIC_API_KEY, 기존 workerEnv) + extraEnv. git clone(같은 executor 사용)도 동일 커튼 — 사내 git 자격증명이 env로 오는 경우가 있으면 깨질 수 있으나 현 구성은 공개 리포+로컬 git credential manager(자격증명은 env가 아님)라 무해, 문서에 명시. **설정 이스케이프 해치**: `platform.agent.worker.extra-env-keys`(추가 통과 키 목록)로 온프렘 변형 대응. CLAUDE.md §5.1의 "실제 격리는 안 된다" 문구를 실상(화이트리스트 커튼)으로 갱신.

## 태스크 (순차, 같은 체크아웃)

- T1: AGP-52 + AGP-53 (run/dispatcher 도메인) + 테스트
- T2: AGP-48 (worker env 커튼) + 테스트(커튼 실증 — 부모 env의 무관 변수가 자식에 없음)
- T3: AGP-37 (MCP update_issue 도구) + 테스트 + CLAUDE.md 도구 목록 22종 갱신
- T4: 최종 전체 리뷰 → 픽스 → 푸시 → 도그푸딩 마감

규약: 태스크별 리뷰 게이트, 파일 지정 스테이징, 로컬 커밋만(최종 리뷰 후 일괄 푸시), 페이블 자체 검증(Codex 없음).
