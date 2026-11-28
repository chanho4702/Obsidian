# P3f — AI 팀 권한 모델: 프로젝트 권한 기반 관리 (AGP-64)

2026-09-27 사용자 지시: "페르소나 생성은 권한으로 제어하고 권한 있는 사람이 할 수 있게, 프로젝트 내에서도 컨트롤 가능하게, 프로젝트 생성자는 무조건." 검수: 오케스트레이터 직독.

## 실측 근거
- agent-service 관리 API 12곳이 전부 `@PreAuthorize("hasRole('ADMIN')")`(JWT realm 역할 — 전역 관리자만).
- alm-backend `ProjectService`는 프로젝트 생성 시 `permissions.grantProjectAdmin(creator, projectId)` — org-service에 PROJECT ADMIN grant 자동 부여(:74). 판정은 org gRPC `CheckPermission(user, resourceType, resourceId, action)`(alm `GrpcPermissionClient`).
- → "프로젝트 생성자는 무조건" = PROJECT ADMIN 판정으로 자연 충족. 위임(다른 사람에게 PROJECT ADMIN grant)도 같은 경로.

## 설계 결정
- **D-P3f-1 (판정 규칙)**: 관리 행위 허용 = 전역 ADMIN(기존 JWT ROLE_ADMIN — 유지) **OR** org CheckPermission(PROJECT, <대상 프로젝트>, ADMIN). 대상 프로젝트는 행위 대상에서 파생: 페르소나→persona.project_id, run·게이트→run.project_id, 회의 소집·USER run→요청 projectId/이슈의 프로젝트.
- **D-P3f-2 (org 연동)**: agent-service에 org PermissionService gRPC 클라이언트(alm GrpcPermissionClient 방식 그대로 — 공유 common-proto **동일 발행 버전** 사용, 새 proto 금지·브랜치 proto 금지). 짧은 TTL 캐시(alm과 동일 정책). 판정 실패(org 장애)는 **fail-closed**(거부 403 — 전역 ADMIN은 JWT만으로 통과하므로 운영 마비 없음).
- **D-P3f-3 (프로젝트 소속 페르소나)**: V8 `persona.project_id BIGINT NULL`(null=전사 공용 — 생성·관리는 전역 ADMIN만). 프로젝트 관리자는 project_id=자기 프로젝트로만 생성. 사무실(office)은 projectId 필터 시 해당 프로젝트 페르소나+전사 공용 페르소나를 보여준다.
- **D-P3f-4 (부여 상한)**: 페르소나 생성·수정 시 grants 각 항목에 대해 호출자가 그 자원(PROJECT/SPACE)의 ADMIN인지 CheckPermission — 아니면 403("관리하지 않는 자원 권한은 부여할 수 없습니다"). GLOBAL grant는 전역 ADMIN만. (자기 권한 이상을 페르소나에 줘서 우회하는 경로 차단.)
- **D-P3f-5 (적용 범위)**: 페르소나 생성·활성 토글·PAT 발급/철회(페르소나 소속 기준), USER run 생성·회의 소집(대상 프로젝트), run 취소/재개·게이트 승인/거절(run 프로젝트). **전역만 유지**: 킬 스위치·예산 설정·전사 공용 페르소나·토큰 전체 목록(GET /tokens는 프로젝트 관리자에겐 자기 프로젝트 페르소나 토큰만 — 필터링).
- **D-P3f-6 (권한 조회 API)**: `GET /api/agent/permissions?projectId=` → `{canManage: boolean, isGlobalAdmin: boolean}` — 프론트가 버튼 노출 판정에 사용(현재 isGlobalAdmin 기반 → 프로젝트 권한 기반으로).
- **D-P3f-7 (프론트)**: alm-front 프로젝트 설정에 "AI 팀" 섹션(프로젝트 관리자만): 프로젝트 페르소나 목록·생성(부여 가능 자원만 선택지)·활성 토글·토큰 발급. 사무실의 회의 소집·실행 취소/재개·게이트 결정 버튼 노출을 canManage로. myFront /app은 전사 공용 관리로 유지. (AGP-62 편집·스킬·캐릭터 커스텀은 이 "AI 팀" 화면 위에 다음 웨이브로.)

## 태스크
- T1 (backend, agent-service): D-P3f-1~6 + CLAUDE.md 권한 절 + 테스트(프로젝트 관리자 허용/타 프로젝트 거부/전역 관리자 통과/org 장애 fail-closed/부여 상한/공용 페르소나 전역 전용/토큰 목록 필터).
- T2 (frontend, alm-front — P3e 완료 후): D-P3f-7.
- 검수: 오케스트레이터 직독 → 푸시·배포 → 도그푸딩 마감.
