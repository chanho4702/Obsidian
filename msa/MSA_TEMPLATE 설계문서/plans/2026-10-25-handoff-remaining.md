---
tags: [msa-template, handoff]
date: 2026-10-25
상태: 다음 세션 인계 — 10-24~25 세션 종료 시점
---

# 남은 작업 인계 (2026-10-24~25 세션)

> 정본 규칙(10-25 변경): 산출물 정본은 **우리 위키 '개발' 스페이스**, Obsidian은 사본. 이 문서는 플랫폼 MCP 연결 전이라 Obsidian에 먼저 썼다 — **MCP가 연결되면 위키 '개발' 스페이스로 옮기고 여기엔 사본만 남긴다.**

## 0. 세션 요약 (무엇이 배포됐나)
전 리포 main = origin, 아래 전부 배포 완료(10-24~25).
- **DS** react 0.12→**0.15.0**, tokens 0.4→**0.7.0**, org-admin **0.3.2** — Atlassian 현행 팔레트(@atlaskit/tokens 20.7.0 근거·라이브 실측), 버튼 32px, Skeleton·CommandPalette·ContextMenu·Popover·MultiSelect, 팝업 겹침 근본 수정, 모션 토큰, compact 밀도.
- **권한·계정 Top 5 중 1~3**: org 행 없음=승인 대기(로그인 시 행 보장), 초대 권한 기본 off·도메인 허용 목록·이메일 검증, 스페이스/프로젝트 생성 권한(V10), auth 리프레시 시 KC 계정·롤 재확인(V8), 관리자 판정 org GLOBAL ADMIN 통합(agent·board·auth agents), 게시판 계정 상태 게이트·익명 열람 기본 차단(실측 200→401). 기존 사용자 백필 실측 고아 0명.
- **ALM**: 워크플로 엔진(해결 규칙 서버 정본·V29 백필·가용 전환·조건/검증/화면/후처리·타입별 워크플로·보드 열 다중 상태), 플래그·시작일·스토리 포인트·속도(V30), 저장된 보기(V31), 트리아지(V35), 자동화(V36·V37·V38 커서), 실시간 SSE·사이클·추정 척도·알림 인박스(V39·V40), 개발 기록(커밋 연결 V41). 프론트: Linear식 ⌘K·Space 미리보기·우클릭·다중/범위 선택·속성 단축키·실시간 하이라이트·인박스·즐겨찾기·브랜치 이름 복사·인라인 생성·초안 보존·스켈레톤·개발 패널·커밋 탭.
- **위키**: 사람 프로필·멘션 카드(F-07), 홈 최근/팔로잉/인기 피드(V44), 본문 스타일(패널·표·코드·할 일·펼치기 컨플 정렬), UI/UX 전수 정비, 스켈레톤, DS Select 교체.
- **myFront**: UI/UX 정비·견본 잔재 제거·게시판 오류 문구(403 승인 대기/503)·관리자 판정 org 기준.
- **agent-service**: MCP 27종(link_commits·transition_issue·list_transitions 추가, update_issue_status는 전환 API), 러너 중단 경합 버그 수정.
- **라이선스**: THIRD-PARTY-NOTICES 전 리포, 상표 문구 정리(alm·wiki 프론트·문서).
- **개발 기록 인프라**: `scripts/sync-commits.ps1`, `.mcp.json`(토큰 env 참조), 런북 `infra/runbooks/dev-on-platform.md`, CLAUDE.md 확정 결정 변경(작업기록 위치·커밋 이슈 키), 오케스트레이터 기록 절차.

관련 기획(정본 후보 — 위키로 옮길 것): `plans/2026-10-24-alm-jira-parity.md`, `plans/2026-10-24-admin-console.md`, `plans/2026-10-24-licensing-open-core.md`.

## 1. 사용자가 해야 할 것 (블로커)
| # | 할 일 | 막고 있는 것 |
|---|---|---|
| U1 | "Claude Code" AI 직원 생성 + `agp_` 토큰 → 환경변수 `PLATFORM_MCP_TOKEN` (런북 §2, 사람 PAT는 MCP 불가) → Claude Code 재시작 | 플랫폼 기록(§2) 전부 |
| U2 | 사람 PAT(`/app/tokens`, `alm:write`, 위키 사본엔 `wiki:read`) → `PLATFORM_PAT` | 커밋 동기화 |
| U3 | `C:\deploy\platform.env`에 `ANTHROPIC_TERMS_ACCEPTED=true` (Anthropic 약관 동의 — 대리 불가) | agent-runner CLI 분리 배포(§3-B) |
| U4 | GHCR `agent-runner` 패키지 Private 전환(Package settings → Danger Zone; API 불가). 10-25 확인 시 **여전히 public** | CLI 분리 배포 전까지 Anthropic CLI 공개 재배포 상태 |

## 2. 플랫폼 기록 시작 (U1·U2 후 바로)
1. ALM 제품별 프로젝트 생성: `WIKI`·`ALM`·`PLAT`·`DS`·`AGT`(현재 배포본에 새로; 기존 테스트 데이터는 두고 나중에 보관함). MCP에 create_project 없음 → 관리자 화면 또는 REST(사람 PAT `admin` 스코프).
2. 위키 '개발' 스페이스 생성. AI 직원에게 다섯 프로젝트·개발 스페이스 EDITOR.
3. 각 프로젝트 저장소 등록(`PUT /api/alm/projects/{id}/settings/repositories`).
4. 이 문서와 위 기획 3건을 위키로 이관, Obsidian은 사본.
5. 10-24~25 작업을 이슈로 정리(완료 상태) — 오늘 커밋엔 키가 없으니 날짜·리포 기준으로 `link_commits`로 직접 연결. 이후 `pwsh -File scripts/sync-commits.ps1 -Since 2026-10-01 -DryRun` → 실제 실행.
6. 이후 모든 작업은 오케스트레이터 "플랫폼에 기록하며 개발" 절 적용.

## 3. 배포 대기 (데이터·운영 영향 — 실행 전 사용자 확인)
### A. 저장소 교체 (infra 미병합 브랜치)
- 브랜치 `worktree-agent-ab758e69cc2980474` (worktree `C:\MSA_TEMPLATE\.claude\worktrees\agent-ab758e69cc2980474`, locked, 커밋 19e0448) — Valkey 8.1.10(Redis 7.4 RSAL 대체), SeaweedFS 4.48(MinIO·s3mock 대체), 백업 도구 rclone 전환, 루트 README·INSTALL 상표 문구·THIRD-PARTY-NOTICES, `scripts/notices/` 생성기, presentation build.js 문구.
- **순서가 중요**: 런북 `infra/runbooks/valkey-seaweedfs-migration.md`(브랜치 안)의 A(Valkey: Redis RDB v12를 Valkey가 못 읽음 → AOF 경유 새 볼륨)·B(SeaweedFS 이관 rclone) 절차를 **브랜치 체크아웃으로 먼저 끝내고 머지**. 머지 후 백엔드 배포가 먼저 돌면 alm·org·wiki가 빈 SeaweedFS를 봄(첨부 404).
- 남은 결정: SeaweedFS 내부 HTTP/gRPC 인증(JWT·mTLS), 버킷별 자격증명 분리, CLAUDE.md 확정 결정에 "저장소 SeaweedFS·Redis 호환 Valkey" 추가 여부, 메모리 `alm-attachments-minio` 갱신.
### B. agent-runner Claude Code CLI 분리 (agent-service 미병합 브랜치)
- `wt/license` (worktree `C:\MSA_TEMPLATE\.wt\agent-service-lic`, 커밋 66545f6) + infra 브랜치의 compose 변경(`agent-runner-cli` 1회성 설치 서비스). U3 필요. 머지 후 agent-service는 **수동 배포**(`gh workflow run deploy.yml -f service=agent-service -f tag=sha-<full>` — 이 리포는 DEPLOY_ENABLED 변수 없음). 배포 후 agent-runner 이미지를 다시 public으로 돌려도 됨.
### C. Keycloak 보안 강화
- `scripts/keycloak-harden.ps1` (인자 없음=계획만, `-Apply`, `-Rollback <폴더>`). 기본 `-DemoAccountAction ResetPassword` → **alice(org 전역 관리자, 사용자 주 계정) 비밀번호가 무작위로 바뀜**, 새 비번은 `C:\deploy\keycloak-backup\<시각>\`(ACL 제한)에만. 실행 전 사용자에게 알리고 실행. 운영 realm 파일 `infra/keycloak/realm-export.prod.json`(KC_REALM_IMPORT 스위치). RT 폐기 실패는 이제 치명 오류.

## 4. 다음 구현 웨이브
### 관리 콘솔 (`plans/2026-10-24-admin-console.md`)
- C0 콘솔 골격 + 디렉터리 일원화(myFront `/app`, org-admin 마운트, 위키 `/admin/org`·ALM `/settings/org` 리다이렉트, 대시보드에서 바로 승인) — P0
- C1 제품 분리 설치(`PLATFORM_PRODUCTS` 스위치 → 게이트웨이 features·미설치 404·헬스 제외, compose 프로필, 콘솔 전용 빌드 `dist-console`) — **§3-A 머지 후**(compose 충돌)
- C2 대시보드 확장 + 감사 통합 BFF, C3 보안 섹션(KC **읽기+안내만**, 사용자 결정), C4 세션·토큰 통제·저장소·감사 검색/CSV, C5 없음(KC 쓰기 안 함)
### 라이선스 (`plans/2026-10-24-licensing-open-core.md`) — 사용자 결정: 오픈코어 + **계정 수** 라이선스, **무료판 10명 상한**, 에이전트는 좌석 제외(ALM 애드온), 공개 설치 리포 분리, Obsidian 공개 유지
- L0 좌석 집계(HUMAN+ACTIVE, org 활성화 5지점에서 판정, 초과 시 새 활성화만 차단·기존 사용자 잠금 금지)·Ed25519 서명 라이선스 파일 검증(org)·콘솔 라이선스 화면·발급 도구 — C0과 병행
- L1 `platform-enterprise` private 리포·`-ee` 이미지·`PLATFORM_EDITION`·프론트 확장 슬롯·EULA — C1 후
- L2 감사 내보내기·SSO/LDAP 설정 마법사 등 엔터프라이즈 기능
- 공개 설치 리포 분리(infra-settings는 운영용 private 유지)
### 권한 Top 5 나머지
- 4: 디렉터리 연동·오프보딩(LDAP/AD·SAML 가이드·시험, KC 비활성·세션 종료 → org/auth 전파, SCIM) — L
- 5: (일부 완료: 운영 realm·하드닝 스크립트) 감사 통합(gRPC 권한 변경·로그인 이력·내보내기) — 관리 콘솔 C2와 합침
- 개인정보 파기·익명화(국내 개인정보보호법) — 공공·금융 고객이면 Top 5급
- 남은 소항목: 위키·ALM 게이트의 "조회 실패(FAILED) = 통과" 분기 닫을지 결정, PAT 교환에 KC 재확인, 자가가입 끈 뒤 비구글 초대 대상의 KC 계정 자동 생성

## 5. 작은 후속
- **README·리포 설명·프로필 업데이트**(사용자 요청): 제품 리포 README(오늘 기능·버전·스크린샷), GitHub 설명(ALM "Jira-inspired" 등)·토픽(`confluence-alternative`·`jira-alternative` 제거 — 외부 공개 변경), 프로필 `chanho4702/chanho4702`(공개 — **초안 보여 주고 확인 후** push).
- myFront 상표 문구 교체 목록(라이선스 보고 8항목: Home.tsx:123, landing.ts:15/83, site.mjs, products.ts:184/207/209, comparison.ts:35 MinIO→SeaweedFS·상표 고지, dev-docs-pages.json 파일명 키) — myFront에 아직 미반영 여부 확인 후 적용. 홈 숫자 "MCP 18종" → 실제 27종.
- 제품 덱 pptx/pdf 재생성(build.js 문구 바뀜, PowerPoint로 QA).
- DS: 단일 `Select` 목록(listbox)에 접근 이름 없음(MultiSelect엔 있음), 입력류 색 전환 하드코딩 120ms → 모션 토큰, Toast 동작 버튼(ALM "새 스프린트 보기"가 배너로 대체됨).
- ALM: 보드 드래그 키보드 경로(미리보기 Space와 충돌), 여러 카드 한 번에 드래그, 브랜치 접두 설정 화면, AQL `hasCommits`, 워커 run 끝 커밋 연결을 `link_commits` 경로로, 전환 검증 필드에 시작일·포인트.
- 위키: 생 select 3곳(코드 블록 언어·툴바 블록 타입·검색 1곳), 편집기 코드 블록 아래 여백.
- 실시간 동기화는 목업·계약 테스트로만 검증 — **실배포에서 두 탭으로 확인 필요**(헤더 "실시간" 배지).
- `bash.exe.stackdump`(루트, 출처 불명) 정리.

## 6. 운영 메모 (재발 방지)
- 무거운 테스트·여러 에이전트와 배포를 겹치면 헬스 게이트가 `compose ps 응답 없음(240s)`으로 오탐 → 자동 롤백(10-24 org 1회). 부하 낮을 때 하나씩.
- docs-backend는 wiki-backend 배포가 안 올려 줌 → `gh workflow run deploy.yml -f service=docs-backend -f tag=<wiki 이미지 태그>`.
- agent-service는 자동 배포 없음(위 §3-B). 배포 성공은 deploy 목록이 아니라 `docker inspect` 이미지 태그로 판정.
- 오늘(10-25) 사용자 지시로 Codex 교차검증은 쓰지 않았음 — 다음 세션은 원래 규칙(리뷰 단계 Codex) 복귀, 단 페이블 세션은 제외.
