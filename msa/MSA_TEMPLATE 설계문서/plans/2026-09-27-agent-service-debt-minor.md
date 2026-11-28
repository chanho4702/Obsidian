# 품질부채 Minor 일괄 (AGP-21~30·38·49~51, 13건)

2026-09-27. P1·P2a 최종 리뷰 이연분(M1~M10 계열) + 도그푸딩 실측분 일괄. 검수: 오케스트레이터 직독.

## 배분

### T1 — agent-service 10건
- **AGP-21(M1)**: GET /api/agent/tokens ADMIN 제한(현재 인증자 전체 — 라벨·페르소나 노출 축소).
- **AGP-23(M5)**: 앱 로그 제로 해소 — PAT 검증 실패(만료·해시 불일치)·서비스 토큰 mint 실패를 warn 로깅(토큰 원문 금지, 접두·id만).
- **AGP-25(M6)**: DownstreamErrors 세분화 — 404→NotFoundException(404), 401→업스트림 인증 결함으로 구분(503 or 명시 메시지 — 구현자 판단·문서화). 파급: createUserRun "없는 이슈 409→404"(CLAUDE.md·프론트 문서의 기존 명시 갱신), MCP plain-text 오류 문구 테스트 갱신. **동작 계약 변경이므로 바뀌는 표면 전수 보고 필수.**
- **AGP-26(M7)**: toTipTapHtml < & 이스케이프(create_issue·update_issue 공용 경로).
- **AGP-27(M9)**: claim_issue 스킴 인지 — 도구에 선택 status 파라미터 + 미지정 시 프로젝트 스킴에서 "진행 중" 카테고리 상태 해석(ALM 스킴 조회 API 실코드 확인, 불가하면 기존 "inprogress" 폴백 유지·한계 문서화). RunService CLAIM_STATUS 동일 경로.
- **AGP-28(M10)**: MCP 경로 술어 3중 중복(SecurityConfig·PatAuthFilter·?)을 공유 상수로.
- **AGP-29(M8)**: persona 비활성화 수단 — PATCH /api/agent/personas/{id}/active(ADMIN, body {active}) + **비활성 페르소나 PAT는 인증 거부**(PatAuthFilter/PatService — 이게 없으면 비활성화가 장식), 기존 active 필터(참석·디스패처) 확인. org member 상태 연동은 범위 밖(AGP-22와 별개).
- **AGP-38**: MCP 도구 입력 인코딩 방어 — 비UTF8/제어문자/깨진 서로게이트 검증을 도구 계층 공통 지점(Audited 또는 파라미터 정규화 헬퍼)에서, plain-text 오류로 거부.
- **AGP-50**: BudgetGuard 배선 컨텍스트 테스트(실 컨텍스트에서 BudgetService가 permissive 기본을 대체하는지).
- **AGP-51**: HarnessMaterializer가 settings.local.json(개인 로컬 설정) 복사 제외.
- **AGP-30 일부**: ClientsConfigTest 타이밍 플레이크 픽스. (nginx SSE 실검증 파트는 오케스트레이터가 기존 실적으로 판정 — 이 세션의 MCP 왕복 수십 회가 전부 nginx:80 SSE 경유 성공.)

### T2 — platform-backend(org-service) 1건
- **AGP-22(M3)**: refreshAsAgent가 member status를 ACTIVE로 정규화하지 않음 — 원지적(M3) 확인 후 정규화 + 테스트. org 리포 규약(CLAUDE.md) 준수.

### T3 — alm-backend 1건
- **AGP-49**: issue_web_link UNIQUE(issue_id, url) 제약 — 마이그레이션(V 최신+1): 기존 중복 선정리(오래된 쪽 유지) 후 제약. addWebLink 멱등 로직과 제약의 관계(경합 시 제약 위반을 멱등 성공으로 흡수) 확인·테스트.

## 규약
각 태스크 로컬 커밋·푸시 금지, 오케스트레이터 직독 검수 후 일괄 푸시. 공유 아티팩트(common-*) 변경 금지. 트레일러 Fable 5 강제.
