# P3h — LLM 키 설정 2층: 전역·프로젝트 (AGP-66)

2026-09-27 사용자 지시: "키 넣는 것도 설정에 — 전역 설정과 프로젝트 설정으로 나눠서, 전체 서비스 공통 형태와 프로젝트 내에서만 쓰는 형태." 스펙 §3 Credential(3층)·§7의 PLATFORM·PROJECT 층 선구현(USER층 = AGP-18 후속). 검수: 오케스트레이터 직독.

## 설계 결정
- **D-P3h-1 (저장)**: V9 `credential(id, scope PLATFORM|PROJECT, scope_id VARCHAR NULL(PLATFORM은 null), provider VARCHAR(ANTHROPIC), ciphertext BYTEA, iv BYTEA, key_hint VARCHAR(8) — 끝 4자, updated_by BIGINT, updated_at timestamptz, UNIQUE(scope, scope_id, provider))`. AES-256-GCM, 마스터 키 `AGENT_CREDENTIAL_MASTER_KEY`(base64 32바이트) — 미설정이면 저장 API 503(fail-closed, 조회는 "미설정" 표시), 복호화 실패(키 교체 등)는 해당 자격증명 무효로 보고 경고 로그+해석에서 제외.
- **D-P3h-2 (API)**: `GET/PUT/DELETE /api/agent/credentials/platform`(전역 ADMIN), `GET/PUT/DELETE /api/agent/credentials/projects/{projectId}`(AGP-64 canManage). PUT 본문 `{provider:"ANTHROPIC", apiKey}` — 응답·GET은 `{set, provider, keyHint, updatedBy, updatedAt}`만. **원문은 어떤 응답·로그·감사 summary에도 없음**(테스트로 고정). 선택: PUT 시 `validate=true`면 저비용 호출로 키 검증(실패 400 — 원문 미포함 메시지).
- **D-P3h-3 (해석)**: `CredentialResolver.resolve(projectId)` = 프로젝트 키 > 전역 키 > 기존 env `ANTHROPIC_API_KEY`(호환) > 없음. 결과는 "출처(scope)"와 함께 반환 — 비용 원장·로그에 어떤 층 키를 썼는지 남김(원문 아님).
- **D-P3h-4 (워커 적용)**: WorkerLauncher.workerEnv가 run.projectId로 해석한 키를 run별 `ANTHROPIC_API_KEY`로 주입(env 커튼 extraEnv 경로 — 기존 인증 경로와 같은 자리). 해석 결과가 없으면 기존 동작(호스트 구독 세션/CLAUDE_CODE_OAUTH_TOKEN) 유지 — C 혼용 결정(도그푸딩=구독) 보존. 키가 있으면 키가 우선(프로젝트 과금 분리).
- **D-P3h-5 (대화 적용)**: AGP-65 자유 대화의 ChatClient도 같은 Resolver — 키 없으면 대화 비활성(UI 안내).
- **D-P3h-6 (UI)**: 전역 — myFront /app 관리(AI 에이전트 영역의 "LLM 키" 카드: 설정됨·힌트·갱신자·교체/삭제). 프로젝트 — alm-front 프로젝트 설정 "AI 팀" 화면(AGP-64 P3f T2와 같은 화면)의 "LLM 키" 섹션: 프로젝트 키 설정 여부 + **실제 적용될 키 출처 표시**("이 프로젝트는 전역 키 사용 중 …1234" 등). 입력 필드는 password 타입, 저장 후 즉시 비움.

## 순서
agent-service는 P3f T1(권한 모델)이 작업 중 — 그 커밋 이후 T1 착수(authz 재사용). myFront 전역 UI는 계약 확정 후 병렬. alm-front 프로젝트 UI는 P3f T2(AI 팀 화면)와 합쳐 구현.
