---
tags: [msa-template, plan, admin, console, packaging]
date: 2026-10-24
상태: 기획 초안 — 웨이브 C0~C5 구현 대기, 결정 필요 14건(§9)
---

# 통합 관리 콘솔 + 제품 분리 판매 준비 (2026-10-24)

사용자 지시(원문): "어드민 페이지도 만들어 대시보드와 함께" → 사용자가 고른 안: **통합 관리 콘솔**(admin.atlassian.com 같은 한 곳에서 대시보드 + 사용자·팀·권한 + 제품 설정 + 보안 + 감사 로그 + 시스템). **기존 myFront `/app`(관리자 대시보드·PAT)을 확장**한다.
추가 지시(원문): "이거 제품 각각 나갈 수도 있거든 고려좀" — 위키 단독·ALM 단독·(게시판·AI 에이전트) 조합으로 따로 설치·판매될 수 있다.

**방향 한 줄**: 콘솔은 어떤 제품 조합에도 들어가는 **플랫폼 코어**(Keycloak·auth·org·gateway + 콘솔)에 둔다. 콘솔은 게이트웨이가 설치 스위치 하나에서 파생한 "설치된 제품" 목록만 보고 화면·위젯을 그린다(미설치 제품 API는 부르지 않는다). 위키·ALM 안의 중복 관리 화면(`/admin/org`, `/settings/org`)은 콘솔로 옮기고 리다이렉트한다.

관련: myFront `docs/superpowers/specs/2026-09-06-admin-dashboard-and-token-scopes-design.md`(현 대시보드·헬스 집계·PAT 스코프 계약 — 이 문서가 그 후속), [[2026-10-18-feature-gaps]](F-15 킬스위치·F-20 대시보드 에이전트 카드·F-21 PAT), [[2026-10-18-full-audit-improvement-plan]], design-system `packages/org-admin/README.md`, 루트 `INSTALL.md` §4(설치 옵션).

## 변경 로그

| 날짜 | 변경 |
|---|---|
| 2026-10-24 | 초안. 코디네이터 추가 조건(제품 분리 판매) 반영 — §1 콘솔 배치 판단, §2.3 설치 제품 파생, §7 제품 분리 준비도, 웨이브 C1(제품 분리) |

---

## 0. 문제 정의·대상·완료 기준·범위

### 0.1 문제

1. **관리 화면이 세 군데로 흩어져 있다.** 구성원·초대·팀·역할·권한 이력·메일 설정은 `@chanho/org-admin` 패키지로 **위키 `/admin/org/*`와 ALM `/settings/org`에 각각** 마운트돼 있고, 플랫폼 상태·PAT·AI 에이전트는 myFront `/app`, 검색 색인·전역 감사·이관은 위키 `/admin/*`에 있다. 관리자는 "어디서 무엇을 바꾸는지"를 외워야 한다.
2. **보안 설정을 화면에서 볼 수 없다.** 자가가입·비밀번호 정책·OTP·구글 도메인 제한은 `scripts/keycloak-harden.ps1`(10-24, 미커밋)로만 바꾸고 확인한다. 초대 허용 도메인은 env(`ORG_INVITATION_ALLOWED_DOMAINS`)뿐이다. gRPC 인증 모드(monitor/enforce), 기본 비밀값, 백업 성공 여부도 화면에 없다.
3. **제품 단독 설치를 전제로 짜여 있지 않다.** 지금 compose는 위키·ALM·게시판·에이전트·이관·공개 문서가 **전부 프로필 없이 항상 뜨고**, nginx `/`는 chanho 브랜드 제품 소개 사이트(myFront 포털)다. 위키만 산 고객에게 ALM 백엔드와 마케팅 사이트가 같이 깔린다.

### 0.2 대상 사용자

- **전역 관리자**(org GLOBAL ADMIN) — 사내 IT/플랫폼 담당. 1차 사용자.
- **(후속) 위임 관리자** — 구성원 관리만 맡는 인사/팀장 성격. MVP 밖(§2.4, 결정 D-03).
- **설치 담당자**(온프렘 운영자) — 제품 조합 선택·업그레이드. §7의 대상.

### 0.3 완료 기준 (실사용 지표 없음 → 검증 가능한 기준)

- 관리 작업 **전부를 콘솔 한 곳에서** 시작할 수 있다: 위키·ALM의 조직 관리 진입점이 콘솔로 리다이렉트되고, 같은 기능의 화면이 두 앱에 남지 않는다.
- 위키 단독(`PLATFORM_PRODUCTS=wiki`) 설치에서 콘솔을 열면 ALM·게시판·에이전트 메뉴/위젯이 **없고**, 브라우저 네트워크 탭에 `/api/alm/**`·`/api/agent/**`·`/api/board/**` 요청이 **0건**이다.
- 대시보드 첫 화면: 헬스·구성원 수가 **LCP 2.5s 이하**(core-web-vitals "좋음"), 카드 하나가 실패해도 나머지 카드는 그려진다(카드별 오류). 승인 버튼 등 조작은 **INP 200ms 이하**(낙관적 표시 후 서버 확정).
- 부하: 콘솔을 몇 명이 열어도 각 서비스가 받는 집계 호출은 캐시 TTL당 1회(현 스펙 §0 부하 원칙 유지).

### 0.4 범위

**포함**: 콘솔 IA·라우팅·권한, 대시보드 위젯, 디렉터리(구성원·초대·승인·팀·역할·권한 이력·에이전트 계정), 제품(설치된 것만: 위키·ALM·게시판·AI 에이전트 설정 진입), 보안(인증 정책 보기→변경, 도메인 제한, 세션·토큰, 보안 경고), 통합 감사 로그 조회, 시스템(메일·검색 모드·백업 상태·버전·라이선스 고지), 제품 분리 설치 스위치와 준비도 점검.

**명시적 제외**:
- 결제·청구·구독(온프렘 싱글테넌트 확정 — 메모리 `deployment-model-onprem-vs-saas`). 라이선스 **키** 검증은 결정 D-12 전까지 만들지 않는다.
- 로그 검색·메트릭 대시보드 자체 구현(로그는 Alloy→Loki→Grafana 확정 — 콘솔은 Grafana로 **링크**만).
- Keycloak 관리 콘솔 기능 전체 복제(클라이언트·IdP 추가·realm 생성 등). 콘솔은 화이트리스트 항목만 다룬다(§5.3).
- 자체 로그인 폼·ROPC(확정 결정). 비밀번호 재설정 메일 플로는 Keycloak 것을 쓴다.
- 이관(migration-service) 기능 추가(09-06 보류 지시) — 기존 위키 `/admin/migrations`는 그대로 두고 콘솔에서는 링크만.
- ALM 통합 검색(미머지 `feat/wave-d-alm-search` 재이식 금지).
- 멀티테넌트·조직 여러 개.

### 0.5 근거와 한계

- **Atlassian Administration 구조**(공개 문서 지식, 구조만 차용 — 브랜드·문구·아이콘 복제 금지): Overview(제품·사용자 수·추천 작업) / Directory(Users·Groups·Managed accounts) / Products(앱별 설정·접근) / Security(Authentication policies·External users·User security·Audit log·Data security) / Settings(Domains·Emails, Billing 제외). 우리 매핑은 §2.1.
- 참고 컨플루언스 클라우드(tom-chkim-dev)는 사이트 관리자 화면 캡처를 이번엔 뜨지 않았다 → **⚠️ 확인필요**: 디자이너 단계에서 admin.atlassian.com 레이아웃 캡처를 `assets/2026-10-24-admin-console/`에 받아 "스펙의 일부"로 인용한다(좌측 섹션 내비 + 상단 조직 전환 없음 + 카드 그리드 Overview).
- 이 문서는 각 리포 main 최신 커밋 기준이다. 보안 작업 반영분: platform-backend `c257784`(행 없음=PENDING·초대 허용 도메인·생성 권한 V10·`/api/org/invitations/policy`·`/api/org/settings/creation`·`/api/org/me/capabilities`), auth-server `8bd9082`(리프레시 때 KC 계정·롤 재확인), agent-service `f2cf55e`(전역 관리자=org GLOBAL ADMIN), wiki/alm `B1` 게이트. infra-settings는 **미커밋**(`scripts/keycloak-harden.ps1`·`realm-export.prod.json`·runbook `keycloak-production-mode.md`) — C3은 이 머지가 선행이다.

---

## 1. 콘솔은 어디에 두나 — myFront 분리 빌드 (판단·근거)

### 1.1 선택지

| 안 | 내용 | 배포·nginx·CI 비용 | 위험 |
|---|---|---|---|
| **A. myFront 안 + 콘솔 전용 빌드 엔트리** (추천) | myFront에 두 번째 Vite 엔트리 `console.html`/`src/console/main.tsx`. 라우트 표는 `/app/**`만(홈 런처·PAT·관리 콘솔·게시판·에이전트). `src/site`·`src/pages`·`src/showcase`·`src/designs`·`src/profile`·템플릿 허브는 **import 금지**. `npm run build:console` → `dist-console/` | CI: 같은 리포 워크플로에 빌드 1잡 추가(dist 아티팩트 2개). 배포: `deploy-frontend-dist.ps1`에 대상 1개(`/srv/console`). nginx: `location /app/`·`/assets-console/` 1~2블록 | 두 엔트리가 공유 모듈(`src/auth`, `src/app/components`)을 통해 사이트 코드를 끌어올 수 있다 → **경계 검사 테스트**(콘솔 번들 매니페스트에 `src/site/**` 청크가 없을 것)와 knip 엔트리 등록으로 막는다 |
| B. 코어 전용 새 리포 `platform-console` | 경량 앱을 새로 만든다 | 새 리포·CI·GHCR/dist·dispatch·배포 대상·README·라이선스·SEO 제외 설정 전부 신설. `src/auth`·adminStore·tokens·agents 화면을 복사 → 드리프트 | 복제 코드가 갈라진다(이 플랫폼이 S-02에서 구조로 막은 바로 그 문제) |
| C. 지금처럼 myFront 단일 빌드 | 콘솔이 마케팅 사이트와 한 번들 | 추가 비용 없음 | 제품 단독 설치에 브랜드 사이트가 같이 나간다(§0.1-3) — 판매 요건 위반 |

### 1.2 판단

**A안.** 근거: (1) 콘솔에 필요한 자산(`src/auth` OIDC·백채널 로그아웃 모듈, `adminStore` 오류 계약·관리자 판정, PAT·에이전트 화면, MUI 대시보드 셸)이 이미 myFront `/app`에 있다 — 옮기면 복제, 두면 재사용. (2) 추가 비용이 CI 잡 1개·배포 대상 1개·nginx 블록 1~2개로 작다. (3) 제품 소개 사이트는 우리(chanho) 배포에서만 `/`에 남고, **고객 설치에는 `dist-console`만 깔린다**. (4) B안으로 갈 재검토 조건을 미리 적는다: 콘솔이 MUI 아닌 DS(`@chanho/react`)로 전면 전환되거나, 콘솔 릴리스 주기가 사이트와 충돌하기 시작하면 그때 리포를 뺀다.

### 1.3 nginx·진입 경로

- 콘솔 경로는 두 빌드 모두 `/app/**`(기존 북마크 유지). 콘솔 관리 섹션은 `/app/admin/**`.
- **고객 설치(`PLATFORM_SITE=none`, 기본)**: nginx `location /`는 `/app`으로 302. `/app` 홈은 "설치된 제품 런처"(위키·ALM·게시판 카드 + 관리자면 콘솔 진입).
- **우리 배포(`PLATFORM_SITE=portal`)**: `/`는 지금처럼 포털 사이트, `/app/**`만 콘솔 빌드로 서빙.
- 미설치 제품 경로(`/wiki/`, `/alm/`)는 nginx가 "이 제품은 설치되지 않았습니다" 정적 페이지(200이 아니라 404)로 답한다 — myFront 폴백에 삼켜지지 않게(지금 `location = /wiki` 정규화 블록과 같은 이유).
- 결정 D-01: 스위치 이름(`PLATFORM_SITE`)과 기본값.

---

## 2. 정보 구조(IA)·라우트·권한

### 2.1 섹션 매핑 (Atlassian 구조 → 우리 콘솔)

| Atlassian 구조 | 콘솔 섹션 | 라우트 | 하위 화면 |
|---|---|---|---|
| Overview | **개요** | `/app/admin` | 대시보드 위젯(§3), 추천 작업(보안 경고·승인 대기) |
| Directory | **디렉터리** | `/app/admin/directory/*` | `members`(구성원 목록·상세·정지/퇴사) · `pending`(승인 대기) · `invitations`(초대·링크) · `teams`(팀·팀원·리드) · `roles`(전역 역할) · `agents`(AI 에이전트 계정 — 에이전트 설치 시) |
| Products | **제품** | `/app/admin/products/*` | `wiki`(검색 색인·스페이스 생성 권한·공동 편집 상태·이관 링크) · `alm`(배너·프로젝트 생성 권한·휴지통 자동 비우기 링크) · `board`(—, 현재 설정 없음: 통계만) · `agent`(기존 `/app/agents` 이동: 페르소나·러너·킬스위치·예산) — **설치된 제품만** |
| Security | **보안** | `/app/admin/security/*` | `authentication`(자가가입·비밀번호 정책·무차별 대입 보호·OTP·이메일 검증) · `domains`(초대 허용 도메인·구글 hd 도메인) · `sessions`(PAT 전체 현황·사용자별 강제 로그아웃) · `grpc`(서비스 간 인증 모드 표시) · `alerts`(보안 경고 목록) |
| Audit log | **감사 로그** | `/app/admin/audit` | 통합 피드(출처·행위자·대상·기간 필터) + 출처별 탭 |
| Settings | **시스템** | `/app/admin/system/*` | `mail`(org-admin 메일 설정·발송 로그) · `search`(SEARCH_MODE 표시·전환 안내) · `backup`(최근 성공·다음 예약) · `products`(설치된 제품·버전·스위치 값 — 읽기 전용) · `about`(버전·THIRD-PARTY-NOTICES·라이선스) |

- 사용자 레벨 화면은 콘솔 밖 그대로: `/app/tokens`(내 PAT), `/app/board/**`(게시판 설치 시).
- 기존 `/app/agents`는 `/app/admin/products/agent`로 옮기고 옛 경로는 리다이렉트.
- 기존 `/app` 홈(`AppHomePage` → 관리자면 `AdminDashboardPage`)은: 홈 = 제품 런처, 관리자 대시보드는 `/app/admin`으로 이동. 관리자에게는 홈 상단에 "관리 콘솔" 진입 카드 + 경고 배지.

### 2.2 권한

- 콘솔 전체는 **org GLOBAL ADMIN만**(관리자 판정 통일 작업과 같은 기준: `/api/org/me`의 `globalRoles`에 `ADMIN`). 판정 전에는 그리지 않고, 판정 실패는 비관리자로 떨어진다(현 `useAdminIdentity` 규칙 유지).
- 서버 쪽 강제는 각 API가 한다(게이트웨이 `AdminGate`·서비스 `GlobalAdminGuard`). 화면 숨김은 편의일 뿐 — AC에 "API 직접 호출도 403"을 넣는다.
- PAT는 `/api/platform/**` 전면 거부(현행) 유지. 콘솔 신규 관리 API도 **세션 JWT 전용**으로 둔다(결정 D-04: org·auth 관리 API에 PAT `admin` 스코프 허용 여부 — 현행 유지 권장).
- KC realm `ROLE_ADMIN`은 판정에 쓰지 않는다(agent-service `f2cf55e`와 같은 방향).

### 2.3 설치된 제품만 보이게 — `/api/platform/features` 확장

확정 결정 "설치 옵션은 모드 스위치 하나로"와 같은 방식이다. 게이트웨이가 **스위치 하나(`PLATFORM_PRODUCTS`)**에서 라우트·헬스 행·features를 파생한다.

```json
{
  "search":   { "mode": "lite", "unified": false, "reindex": false },
  "products": { "wiki": true, "alm": false, "board": false, "agent": false,
                "collaboration": false, "migration": false, "docs": false },
  "mail":     { "mode": "relay" }
}
```

- 기존 `search` 세 필드는 그대로(wiki-front 계약). `products`·`mail`은 **추가만** 한다 — 프론트는 `products`가 없으면(옛 게이트웨이) "현재 동작 유지 = 전부 설치"로 읽는다(⚠️ 기존 `search`의 "모르면 lite" 규칙과 반대 방향이라 결정 D-05로 명시).
- 콘솔·위키·ALM 프론트는 `products[x] === false`면 그 제품의 메뉴·위젯·링크를 그리지 않고 **API를 호출하지 않는다**.
- 게이트웨이: 미설치 제품 라우트는 CircuitBreaker 503 대신 **404 `{"error":"product_not_installed"}`**. 헬스 표에서 그 행을 뺀다(SEARCH_MODE가 검색 행을 빼는 것과 같은 규칙).
- `mail.mode`는 org-service가 정본이다(MAIL_MODE). 게이트웨이가 env를 같이 읽을지 org에 물을지는 결정 D-06.

### 2.4 위임 관리자 (MVP 밖)

Atlassian의 "user access admin / product admin" 같은 범위 위임은 MVP에 넣지 않는다. 지금 org에는 GLOBAL ADMIN 외에 전역 역할이 없고, 위임 범위를 만들면 org 권한 모델(proto 포함) 변경이다. 후보: `GLOBAL:DIRECTORY_ADMIN`(디렉터리만), 제품 관리자(스페이스·프로젝트 ADMIN은 이미 제품 안에서 처리). **❓ 정책대기 D-03.**

---

## 3. 대시보드 위젯 (`/app/admin`)

갱신 원칙: 헬스만 60초 폴링(탭 숨김이면 중단), 나머지는 진입 1회 + 수동 새로고침(현 스펙 §0). 카드마다 독립 로딩·오류(403/404/503 구분 문구는 `AdminApiError` 매핑 재사용). "미설치"는 카드를 **그리지 않는다**(빈 카드 아님).

| # | 위젯 | 지표 | 출처 API | 상태 | 갱신 | 빈 상태 / 오류 상태 |
|---|---|---|---|---|---|---|
| W1 | 구성원 | ACTIVE·PENDING·SUSPENDED·DEACTIVATED 수, 에이전트 수, 팀 수, 미수락 초대 수 | org `GET /api/org/admin/stats` | **있음** | 진입 1회 | 0명이면 "초대하기" CTA / 503: "조직 서비스에 연결할 수 없습니다" |
| W2 | 승인 대기 큐 | PENDING 상위 5명(이름·이메일·가입 경로·요청 시각) + **바로 승인/거절** | org 구성원 목록 `status=PENDING`(org-admin `PendingScreen`이 쓰는 API) + 상태 변경 API | **있음**(목록·승인) — ⚠️ 대시보드용 `size=5` 정렬 파라미터 확인필요 | 진입 1회, 승인 후 W1·W2 재조회 | 0건: "승인 대기 없음" / 승인 실패: 행 롤백 + 사유 |
| W3 | 최근 7일 활성 사용자 | 7일·30일 활성 수, 일별 스파크라인(7점) | auth-server 신규 `GET /api/auth/admin/stats/activity` | **신규**(§5.1) | 진입 1회(서버 캐시 5분) | 데이터 없음: "집계 시작 전" / 404: "인증 서버가 이 통계를 아직 제공하지 않습니다" |
| W4 | 서비스 헬스 | 컴포넌트별 UP/DOWN/UNKNOWN·버전·응답시간, 설치 제품만 | gateway `GET /api/platform/health` | **있음**(+ 제품 파생은 C1) | **60초 폴링**(서버 20초 캐시) | 전부 UNKNOWN: "게이트웨이가 상태를 모으지 못했습니다" |
| W5 | 저장소 사용량 | DB별 크기(postgres 데이터베이스 단위), 첨부(위키·ALM 바이트), 객체 저장소 버킷 사용량 | 위키 `attachmentBytes`·ALM stats(있음) + **신규** 게이트웨이 `GET /api/platform/stats/storage`(DB 크기는 각 서비스가 자기 DB `pg_database_size`를 actuator info/전용 내부 API로) | 부분 신규(§5.1) | 진입 1회(서버 캐시 10분) | 항목별 "측정 안 됨" 허용 |
| W6 | 위키 규모 | 스페이스·문서·초안·휴지통·첨부·최근 7일 편집·댓글 | wiki `GET /api/wiki/admin/stats` | **있음** | 진입 1회 | 위키 미설치: 카드 없음 |
| W7 | ALM 규모 | 프로젝트·이슈(열림/전체)·최근 7일 생성 등 현 AlmStats | alm `GET /api/alm/admin/stats` | **있음** | 진입 1회 | ALM 미설치: 카드 없음 |
| W8 | 게시판 규모 | 게시글·댓글 수 | board 신규 `GET /api/board/admin/stats` | **신규**(작음) | 진입 1회 | 게시판 미설치: 카드 없음 |
| W9 | AI 에이전트 비용 | 이번 달 누적 USD / 월 상한, 진행 막대, 킬스위치 상태(켜짐=빨강) | agent `GET /api/agent/budget`(`monthlyCapUsd`·`platformMonthToDateUsd`·`killSwitch`) | **있음** | 진입 1회 | 상한 미설정: "상한 없음" 경고 / 에이전트 미설치: 카드 없음 |
| W10 | 최근 감사 이벤트 | 출처 통합 최근 10건 | 통합 감사 신규 `GET /api/platform/audit?size=10`(§5.4) — C2 전에는 org 권한 이력 + 위키·ALM 피드 클라이언트 병합(현행) | 부분 신규 | 진입 1회 | 0건: "기록 없음" / 출처 하나 실패: 나머지로 그리고 "위키 기록을 불러오지 못함" 배지 |
| W11 | 보안 경고 | 아래 경고 규칙 목록(심각도·조치 링크) | 신규 `GET /api/platform/security/posture`(§5.2) | **신규** | 진입 1회(서버 캐시 60초) | 경고 0: "확인된 위험 없음"(마지막 점검 시각) |
| W12 | 백업 | 최근 성공 시각·크기·경과 시간(26시간 초과면 경고), 다음 예약 | 신규 — 호스트 백업 스크립트가 남기는 상태(§5.5) | **신규** | 진입 1회 | 기록 없음: "백업 기록이 없습니다 — 예약을 등록하세요"(runbook 링크) |
| W13 | 설치 옵션 | 설치 제품, `SEARCH_MODE`, `MAIL_MODE`, 플랫폼 러너 사용 여부, 버전 | gateway `GET /api/platform/features`(확장) + health의 버전 | 확장(C1) | 세션 1회 | — |
| W14 | PAT 현황 | 활성 토큰 수·만료 임박·스코프 분포 | gateway `GET /api/platform/stats/tokens` | **있음** | 진입 1회 | — |

**보안 경고 규칙(W11, 서버가 판정)** — 각 규칙은 `id·severity·message·action(href|runbook)`:

| id | 조건 | 심각도 | 출처 |
|---|---|---|---|
| `demo_accounts_enabled` | KC realm에 데모 계정(`alice`, `admin`) enabled | 높음 | KC admin API(읽기) |
| `self_registration_on` | realm `registrationAllowed=true` | 높음 | KC |
| `brute_force_off` / `weak_password_policy` | `bruteForceProtected=false` / 정책에 `length(<12)` | 중간 | KC |
| `kc_events_off` | `eventsEnabled=false` 또는 `adminEventsEnabled=false` | 중간 | KC |
| `grpc_auth_monitor` | `PLATFORM_GRPC_AUTH_MODE=monitor`(enforce 아님) + 최근 24시간 무토큰 호출 수 | 중간(무토큰 호출 > 0이면 높음) | org-service(신규 필드) |
| `default_secrets` | 기본 비밀값 가드가 warn으로 통과한 항목(이름만, 값 금지) | 높음 | 각 서비스 기동 가드 결과 → health `info`(⚠️ 확인필요: 가드 결과 노출 지점) |
| `tls_missing` | 공개 URL(`KC_PUBLIC_URL`/게이트웨이가 본 `X-Forwarded-Proto`)이 http | 중간 | gateway |
| `backup_stale` | 최근 백업 성공이 26시간 초과 또는 없음 | 높음 | §5.5 |
| `agent_budget_uncapped` | 에이전트 설치 + 월 상한 없음 | 낮음 | agent |
| `invite_domains_open` | 초대 허용 도메인 비어 있음 + 구글 hd 미설정 | 낮음 | org + KC |
| `global_admin_single` | GLOBAL ADMIN이 1명뿐(분실 위험) | 낮음 | org |

---

## 4. 화면별 기능과 기존 자산 재사용

### 4.1 원칙 — 관리 화면은 한 벌

- **`@chanho/org-admin`을 콘솔(myFront)에 마운트**하고, 위키 `/admin/org/*`·ALM `/settings/org`의 마운트는 **콘솔로 리다이렉트**(`/app/admin/directory/...`, 하위 경로 보존)로 바꾼다. 패키지는 지금도 `basePath`로 호스트 경로를 받는 구조(`paths.ts`)라 그대로 쓴다.
- ALM의 `OrgAdminPage`는 `projects`를 넘겨 권한 이력에서 프로젝트 이름을 풀고 있다(`ResourceName`). 콘솔에서는 **설치된 제품의 이름 해석기만 주입**한다(위키 스페이스·ALM 프로젝트 이름 조회 — 미설치면 id로 표시). ⚠️ 확인필요: org-admin의 이름 해석 주입 인터페이스가 제품 둘을 동시에 받는지.
- 스타일 충돌: myFront는 MUI, org-admin은 CSS 모듈 + `@chanho/tokens`. 콘솔 영역에 DS 토큰 CSS를 로드하고, 콘솔 셸(사이드 내비·헤더)은 기존 MUI `AppLayout`을 쓴다. 디자이너가 두 계열 시각 차를 판정한다(⚠️ 디자인 결정 — 셸까지 DS로 바꿀지).
- 제품 고유 설정(위키 색인 관리·ALM 배너·워크플로 등)은 **제품 안에 둔다** — 콘솔은 진입 링크와 요약만. 제품을 따로 팔 때 제품 관리자가 제품 안에서 일할 수 있어야 하기 때문이다.

### 4.2 화면별

| 화면 | 기능 | 재사용 | 새로 만드는 것 |
|---|---|---|---|
| 개요 | §3 위젯 | `AdminDashboardPage`·`dashboard.logic.ts`·`StatCard`·헬스 폴링 | W3·W5·W8·W11·W12 카드, 설치 제품 필터 |
| 디렉터리 > 구성원 | 검색·상태 필터·상세(팀·전역 역할·가입 경로·최근 로그인)·정지/퇴사/재활성·아바타 | org-admin 구성원 화면 | 상세에 "최근 로그인·활성 세션 수"(auth 신규) — C4 |
| 디렉터리 > 승인 대기 | 일괄 승인·거절 | org-admin `PendingScreen` | — |
| 디렉터리 > 초대 | 이메일 초대·링크 초대·만료·재발송, 허용 도메인 안내 | org-admin `InvitationsScreen`·`InviteForm` + `GET /api/org/invitations/policy` | 허용 도메인 위반 시 폼 안 안내(정책 API는 있음) |
| 디렉터리 > 팀 / 역할 | 팀 CRUD·팀원·리드, 전역 역할 부여 | org-admin `TeamsScreen`·`GlobalRolesScreen`·`TeamPresetEditor` | — |
| 디렉터리 > 에이전트 계정 | 페르소나 멤버 목록 | org `/api/org/members/agents` + 기존 agents 화면 | — |
| 제품 > 위키 | 스페이스 생성 권한, 검색 색인(lite면 숨김), 공동 편집 플래그 상태(읽기), 이관 링크 | org `GET/PUT /api/org/settings/creation`(SPACE), 위키 `/admin/search` 링크 | 생성 권한 편집 UI(API 있음) |
| 제품 > ALM | 프로젝트 생성 권한, 배너(`PUT /api/alm/admin/banner`) | 같은 creation API(PROJECT) | 배너 편집을 콘솔에 둘지 ALM에 둘지 — 제품 안 유지 권장, 콘솔은 링크 |
| 제품 > AI 에이전트 | 페르소나·러너·킬스위치·예산·플랫폼 자격 | `AgentsPage`·`KillSwitchCard`·`RunnersSection` 그대로 이동 | 월 상한 편집(⚠️ 확인필요: 예산 상한 변경 API 유무 — 현재 GET만 확인) |
| 보안 > 인증 | 현재 값 표시(C3) → 화이트리스트 변경(C5) | `keycloak-harden.ps1`의 항목 정의를 그대로 화면 항목으로 | auth-server KC 브리지(§5.3) |
| 보안 > 도메인 | 초대 허용 도메인 편집, 구글 hd 도메인 | org 정책 API(현재 env 정본) | org 설정 테이블화(결정 D-08) |
| 보안 > 세션·토큰 | 전체 PAT 통계, 사용자별 PAT 강제 폐기, 사용자 강제 로그아웃(리프레시 전부 폐기 + KC 세션 종료) | `stats/tokens` | auth 관리 API(§5.1) |
| 감사 로그 | 통합 피드·필터·CSV 내보내기(C4) | org-admin `GrantAuditScreen`·`grantAuditFilter`, 위키 전역 감사 피드, ALM admin audit | 통합 조회 계약(§5.4) |
| 시스템 > 메일 | 메일 설정·발송 로그 | org-admin `MailScreen`·`MailLogLink` | — |
| 시스템 > 검색 | 모드 표시, 전환은 `search-up.ps1` 안내(화면에서 바꾸지 않음 — compose 프로필이 바뀌어야 하므로) | features | — |
| 시스템 > 백업 | 최근 N회 결과, 예약 상태, 복구 리허설(`restore-drill.ps1`) 최근 결과 | — | §5.5 |
| 시스템 > 정보 | 서비스별 버전(health info), THIRD-PARTY-NOTICES 열람, 라이선스(MIT) | health 버전 열 | NOTICES 정적 파일 서빙(라이선스 엔지니어 산출물 경로 대기) |

### 4.3 위키·ALM 쪽 정리

| 위치 | 지금 | 콘솔 이후 |
|---|---|---|
| wiki-front `/admin/org/*`, `/admin/teams` | org-admin 마운트 | `/app/admin/directory/*`로 리다이렉트(하위 경로 매핑) |
| wiki-front `/admin/audit` | 위키 전역 감사 | 유지(위키 단독 운영자의 제품 내 감사) + 콘솔 통합 피드에도 합류 |
| wiki-front `/admin/search`, `/admin/migrations` | 위키 고유 | 유지, 콘솔 제품 > 위키에서 링크 |
| alm-front `/settings/org` | org-admin 마운트 | 콘솔로 리다이렉트 |
| alm-front 에이전트 오피스·AI 팀 가이드(`/wiki/spaces/5/pages/47` 하드코딩) | 무조건 표시 | `products.agent`·`products.wiki`로 가림(§7.1 D-링크) |
| myFront `/app/agents` | 에이전트 관리 | `/app/admin/products/agent`로 이동 + 리다이렉트 |

---

## 5. 백엔드 공백

### 5.1 신규·확장 API 목록

집계 위치 원칙: **각 서비스가 자기 데이터의 통계를 낸다**(현 `/admin/stats` 패턴 유지). 게이트웨이 BFF는 **(a) 설치 정보 파생, (b) 여러 출처를 한 응답으로 합쳐야 화면이 성립하는 것(헬스·보안 경고·감사 통합)** 에만 쓴다. 게이트웨이에 도메인 데이터 질의를 넣지 않는다.

| # | 서비스 | 엔드포인트 | shape(제안) | 웨이브 | 비고 |
|---|---|---|---|---|---|
| B1 | gateway | `GET /api/platform/features` 확장 | §2.3 | C1 | `PLATFORM_PRODUCTS` 파생. 기존 `search` 불변 |
| B2 | gateway | 미설치 제품 라우트 404 + 헬스 행 제외 | `{"error":"product_not_installed"}` | C1 | `SearchModeEnvironmentPostProcessor`와 같은 방식 |
| B3 | auth-server | `GET /api/auth/admin/stats/activity?days=30` | `{ "active7d": 23, "active30d": 31, "daily": [{"date":"2026-10-18","users":12}, ...], "measuredSince": "..." }` | C2 | `users.last_login_at`만으로는 리프레시로 계속 쓰는 사람이 빠진다 → 리프레시 회전 때 `last_seen_at` 갱신(일 단위로 반올림해 쓰기 부하 억제) + 일별 집계 테이블. **D-07** |
| B4 | auth-server | `DELETE /api/auth/admin/users/{userId}/sessions` · `DELETE /api/auth/admin/users/{userId}/tokens` | 204 | C4 | 리프레시 전부 폐기 + KC 세션 종료(백채널, 확정 결정과 같은 경로). 전역 관리자 판정은 org GLOBAL ADMIN |
| B5 | org-service | `GET /api/org/admin/security` | `{ "grpcAuthMode": "monitor", "unauthenticatedCalls24h": 0, "globalAdminCount": 1, "invitationAllowedDomains": ["corp.example.com"], "invitationDomainsSource": "env" }` | C2 | 경고 판정 재료 |
| B6 | org-service | `PUT /api/org/settings/invitation` (허용 도메인) | `{ "allowedDomains": [...] }` | C3 | env → DB 정본 전환 여부 **D-08** |
| B7 | gateway | `GET /api/platform/security/posture` | `{ "checkedAt": "...", "alerts": [{ "id": "self_registration_on", "severity": "HIGH", "message": "...", "action": { "kind": "route", "href": "/app/admin/security/authentication" } }] }` | C2(KC 항목은 C3) | B5·B7-KC·health info를 모은다. 60초 캐시. **비밀값은 이름만**, 값·해시 금지 |
| B8 | auth-server | `GET /api/auth/admin/keycloak/realm-policy` (읽기) | `{ "registrationAllowed": false, "bruteForceProtected": true, "passwordPolicy": "length(12) and ...", "otpRequiredForNewUsers": false, "verifyEmail": false, "eventsEnabled": true, "adminEventsEnabled": true, "googleHostedDomain": "corp.example.com", "demoAccounts": [{"username":"alice","enabled":true}] }` | C3 | §5.3 |
| B9 | auth-server | `PATCH /api/auth/admin/keycloak/realm-policy` (화이트리스트 쓰기) | 위 필드 중 화이트리스트만 | C5 | §5.3, **D-09** |
| B10 | board-service | `GET /api/board/admin/stats` | `{ "posts": 120, "comments": 430, "postsLast7Days": 9 }` | C2 | 작음. board는 org 판정 경로 확인(B1 커밋 `d49861e`로 org gRPC env 있음) |
| B11 | 각 서비스 + gateway | `GET /api/platform/stats/storage` | `{ "databases": [{"name":"wikidb","bytes":...}], "objectStores": [{"bucket":"alm-attachments","bytes":...}], "measuredAt": "..." }` | C4 | DB 크기는 서비스별 내부 엔드포인트(actuator는 내부 전용 확정 — `/actuator/info`에 넣거나 `/internal/*/storage`). 객체 저장소는 SeaweedFS 교체 후 API가 바뀌므로 **교체 머지 후** |
| B12 | gateway | `GET /api/platform/ops/backup` | `{ "last": { "status": "completed", "finishedAt": "...", "bytes": ..., "bundle": "platform-20261024-030000" }, "lastDrill": {...}, "schedule": "03:00 매일" }` | C2 | §5.5 |
| B13 | gateway(BFF) | `GET /api/platform/audit` | §5.4 | C2 | |
| B14 | agent-service | 월 상한 변경 `PUT /api/agent/budget` | `{ "monthlyCapUsd": 200 }` | C4 | ⚠️ 확인필요 — 현재 상한이 env 고정인지 |

### 5.2 보안 상태 판정 위치

보안 경고(W11)는 **서버(게이트웨이 BFF)가 판정**하고 프론트는 목록만 그린다 — 판정 규칙이 프론트에 있으면 위키·ALM·콘솔이 서로 다른 경고를 낼 수 있다. 게이트웨이는 B5(org)·B8(auth→KC)·health info·자기 설정(TLS)을 모은다. 출처 하나가 죽으면 그 규칙은 `UNKNOWN` 경고("확인하지 못함")로 내보낸다(조용히 빠지면 "위험 없음"으로 오독된다).

### 5.3 Keycloak 보안 설정을 콘솔에서 바꾸는 방법

**제안: auth-server가 KC Admin REST API를 감싸는 관리 API(B8 읽기 → B9 화이트리스트 쓰기).**

확정 결정과의 충돌 검토:

| 확정 결정 | 충돌? | 판단 |
|---|---|---|
| 로그인은 KC 리다이렉트(OIDC)+구글, ROPC·자체 폼 금지 | 없음 | 관리 API는 로그인 경로를 바꾸지 않는다. 비밀번호 입력을 콘솔이 받지 않는다 |
| 로그아웃은 백채널 | 없음 | B4 강제 로그아웃도 같은 백채널 경로를 쓴다 |
| 컨테이너 auth↔KC는 수동 `ClientRegistration`(split-horizon) | 없음(별개 클라이언트) | 관리 호출은 **별도 서비스 계정 클라이언트**(`platform-admin-bridge`, client_credentials)로 한다. 로그인용 ClientRegistration은 건드리지 않는다. ⚠️ 실측 필요: 내부 주소(`http://keycloak:8080`)로 받은 서비스 계정 토큰을 Admin API가 받는지 — `KC_HOSTNAME` 고정 이후 iss는 공개 호스트로 고정되므로 통과할 것으로 보지만 07-19 iss-호스트 대조 거부 전례가 있어 C3 착수 첫 작업으로 실측 |
| 구성원 상태 정본은 org | 주의 | 콘솔의 "정지/퇴사"는 **org에만** 쓴다(대조 워커가 auth 계정 닫힘으로 전파). KC 사용자 enabled를 콘솔이 직접 바꾸지 않는다 — 데모 계정 비활성화만 예외로 두되 그것도 B9 화이트리스트 항목으로 감사 기록 |

권한 위험: KC에서 realm 설정 쓰기는 `realm-management/manage-realm`이 필요하고 이 롤은 사실상 realm 전체 관리(클라이언트·IdP 변경 포함)다. 앱 컨테이너(auth-server)에 이 자격을 두면 auth-server 탈취 = realm 탈취가 된다. 그래서:

- **C3(읽기)**: 서비스 계정에 `view-realm`·`view-events`·`view-users`·`view-identity-providers`만. 화면은 현재 값 + "바꾸려면: `pwsh -File scripts\keycloak-harden.ps1 -Apply ...`" 명령을 그대로 보여 준다(복사 버튼).
- **C5(쓰기)**: 결정 D-09가 "콘솔에서 바꾼다"로 나면 `manage-realm`을 추가하되, auth-server가 **화이트리스트 필드만**(registrationAllowed·bruteForceProtected·passwordPolicy 프리셋·verifyEmail/resetPasswordAllowed(SMTP 있을 때)·CONFIGURE_TOTP defaultAction·Google IdP hostedDomain·데모 계정 enabled) PATCH하고, 변경 전 값을 감사 이벤트에 남긴다. 비밀번호 정책은 자유 문자열이 아니라 프리셋(기본/강화)로만.
- 대안(D-09 B안): 쓰기는 영구히 스크립트로만 — 콘솔은 읽기·경고·명령 안내. 보안상 더 단단하고 구현이 작다.

### 5.4 감사 로그 통합 조회 계약

출처는 4개(+α), 저장소는 그대로 두고 **조회만 합친다**(감사 데이터를 한 DB로 옮기지 않는다 — 제품 단독 설치에서 출처가 빠질 수 있어야 하므로).

| 출처 | 현재 API | 범위 |
|---|---|---|
| `org` | `GET /api/org/grants/audit`(권한 부여·회수) + 구성원 상태 변경·초대(⚠️ 확인필요: 상태 변경이 감사 테이블에 남는지) | 코어 |
| `wiki` | `GET /api/wiki/audit`(전역 피드) | 위키 설치 시 |
| `alm` | `GET /api/alm/admin/audit` | ALM 설치 시 |
| `keycloak` | KC 이벤트(LOGIN·LOGIN_ERROR·LOGOUT·UPDATE_PASSWORD) + 관리 이벤트 — `eventsEnabled`는 harden 스크립트가 켬(90일 보관) | 코어, B8과 같은 서비스 계정 `view-events` |
| `agent` | 에이전트 도구 호출(MCP)·run 원장 | 에이전트 설치 시 ⚠️ 확인필요: 도구 호출 감사 조회 API 유무 |
| `console` | 콘솔이 바꾼 설정(B6·B9·생성 권한·메일) | 각 서비스가 자기 감사에 남김 |

통합 계약(게이트웨이 BFF `GET /api/platform/audit`):

```
GET /api/platform/audit?sources=org,wiki,keycloak&actor=<memberId>&from=2026-10-01T00:00:00+09:00&to=...&q=<텍스트>&cursor=<불투명>&size=50
200 {
  "items": [{
    "id": "wiki:12345",            // 출처:원본id — 전역 유일
    "source": "wiki",
    "occurredAt": "2026-10-24T10:12:00+09:00",
    "actor": { "memberId": 7, "displayName": "김찬호", "kind": "HUMAN" },  // KC 이벤트는 sub→member 매핑, 실패 시 memberId null + username
    "action": "page.delete",       // 출처별 원래 action을 "도메인.동사"로 정규화
    "target": { "type": "PAGE", "id": "123", "label": "릴리스 노트" },
    "ip": "10.0.0.5",              // 있는 출처만
    "detail": { ... }              // 출처 원본 일부(비밀값 제외)
  }],
  "nextCursor": "…",               // 출처별 커서를 묶은 불투명 값
  "sources": { "org": "ok", "wiki": "ok", "keycloak": "unavailable" }   // 출처별 상태 — 일부 실패도 200
}
```

- **병합 방식**: 출처마다 `occurredAt desc`로 `size`건씩 받아 k-way 병합, 출처별 마지막 위치를 커서에 담는다. 각 출처 API는 **시각 커서(`before=<occurredAt,id>`) 페이지네이션**을 지원해야 한다(오프셋은 병합 커서와 맞지 않음) — 지원 안 하는 출처는 C2에서 보강.
- 필터 `actor`·`from/to`는 각 출처로 내려 보낸다(못 받는 출처는 게이트웨이가 거르되 그 출처 응답이 느려지므로 C2 범위에서 출처 API를 맞춘다). 텍스트 `q`는 C4.
- 권한: org GLOBAL ADMIN만. 결과에서 **초안 문서 제목**은 위키 규칙(초안 가시성 확정 결정)과 같은 기준이어야 한다 — 전역 ADMIN은 볼 수 있는 대상이라 그대로 내되, 위키 피드가 이미 걸러 주는 방식을 따른다.
- 보관 기간은 출처별로 다르다(KC 90일 등). 화면에 출처별 보관 기간을 표시.
- 내보내기(CSV)는 C4, 기간 상한 90일.

### 5.5 백업 상태 전달

백업은 호스트(Windows 예약 작업, `backup-platform.ps1`·`register-backup-task.ps1`)에서 돌고, 결과는 번들 `manifest.json`(status=completed)에 남는다. 컨테이너는 이걸 못 본다. 제안:

- **A안(추천)**: 스크립트가 끝에 `infra/state/ops/backup-last.json`(요약만: 상태·시각·크기·번들 이름, 경로·비밀 제외)을 쓰고, 이 디렉터리를 게이트웨이에 **읽기 전용 바인드 마운트** → B12가 읽는다. 네트워크·토큰 불필요.
- B안: 스크립트가 org 내부 API로 POST(`X-Internal-Token`) — 호스트에서 내부 API에 닿는 경로를 새로 열어야 해 비추천.
- 같은 파일에 `restore-drill.ps1` 결과도. **D-10.**

---

## 6. 사용자 스토리 (요약 지도)

| 활동 | 스토리(MVP 굵게) |
|---|---|
| 상태 파악 | **관리자로서 한 화면에서 구성원·헬스·규모·비용·경고를 본다** / 저장소 추세를 본다 |
| 사람 관리 | **승인 대기를 대시보드에서 바로 승인한다** / **구성원·초대·팀·역할을 콘솔에서 관리한다(위키·ALM에서 와도 콘솔로)** / 특정 사용자를 강제 로그아웃한다 |
| 제품 관리 | **설치된 제품의 설정 진입점과 생성 권한을 본다·바꾼다** / 에이전트 예산을 바꾼다 |
| 보안 | **현재 인증 정책과 보안 경고를 본다** / 초대 허용 도메인을 바꾼다 / 인증 정책을 콘솔에서 바꾼다 |
| 감사 | **최근 감사 이벤트를 한 피드로 본다** / 필터·내보내기 |
| 시스템 | **메일·검색 모드·백업 상태·버전을 본다** / NOTICES를 연다 |
| 설치 | **위키만 / ALM만 / 조합으로 설치한다** / 단독 설치에 제품을 추가한다 |

---

## 7. 제품 분리 판매 준비도 점검

### 7.1 제품 간 의존 목록

등급: **하드**(없으면 기동·핵심 기능 실패) / **소프트**(링크·부가 기능이 깨짐) / **빌드**(런타임 무관).

| # | 의존 | 등급 | 지금 상태 | 분리 조치 |
|---|---|---|---|---|
| D1 | 모든 제품 → 코어(Keycloak·auth·org·gateway·eureka·postgres·redis) | 하드 | 정상 | 코어로 고정 |
| D2 | org-service → **minio**(아바타) | 하드 | compose `depends_on: minio`. 위키는 s3mock, ALM은 minio | 객체 저장소를 **코어 인프라**로 분류(라이선스 작업의 SeaweedFS 교체 후 하나로). 위키 s3mock도 같은 저장소로 모을지는 교체 작업과 함께 결정 |
| D3 | agent-service → **ALM**(run이 ALM 프로젝트에 묶임, `alm-base-url`, 후보 프로젝트) | 하드 | 기본 배선 | **에이전트는 ALM 애드온**으로 판매 단위 정의(ALM 없이 에이전트 단독 불가). D-13 |
| D4 | agent-service → 위키(회의록 기록 `wiki-base-url`) | 소프트 | 오피스 회의록이 위키 문서 | 위키 미설치면 회의록 기능 숨김(⚠️ 확인필요: agent-service가 위키 없을 때 실패하는지 우회하는지) |
| D5 | alm-front → 위키 링크(AI 팀 가이드 `/wiki/spaces/5/pages/47` 하드코딩, 오피스 회의록 링크) | 소프트 | 무조건 표시 | 가이드는 위키 고정 id 대신 **공개 문서(/docs) 또는 앱 내장 도움말**로, 회의록 링크는 `products.wiki`로 가림 |
| D6 | alm-front 에이전트 오피스·AI 팀 메뉴 → agent API | 소프트 | `/api/agent/personas` 200 여부로 판정(미설치면 503 CB 경로) | `products.agent`로 판정해 호출 자체를 안 함 |
| D7 | wiki-front 통합 검색(cross-app) | 소프트 | `search.unified`로 이미 가림, ALM은 main 색인에 없음 | 유지 |
| D8 | search-service·opensearch → 위키 | 하드(위키 전용) | profile `search` | **위키 옵션**으로 분류. ALM 단독엔 의미 없음 — `SEARCH_MODE`를 위키 미설치 시 무시 |
| D9 | collaboration-service → 위키 DB(`wikidb`) 직결 | 하드(위키 전용) | 항상 뜸(플래그는 꺼짐) | 위키 옵션 profile `wiki-collab`(기본 끔 — 플래그가 꺼져 있으므로) |
| D10 | migration-service → 위키 내부 import API | 하드(위키 전용) | 항상 뜸 | 위키 애드온 profile `migration`(기본 끔, 09-06 보류와 정합) |
| D11 | docs-backend(공개 문서) | 없음(우리 사이트 전용) | 항상 뜸 | 고객 설치 제외 profile `docs` |
| D12 | `@chanho/org-admin`을 위키·ALM이 각각 소비 | 빌드 + 중복 화면 | 두 앱 번들에 포함 | 콘솔로 일원화(§4.3) 후 두 앱에서 의존 제거 |
| D13 | 공유 DS(`@chanho/react`·`tokens`) | 빌드 | GitHub Packages(alm-front tgz 잔존) | 런타임 무관. 버전 정합만 |
| D14 | common-proto에 위키·ALM 서비스 정의 공존 | 빌드 | 0.17.0 단일 발행 | 런타임 무관(확정 결정 유지) |
| D15 | 메일: wiki·alm 알림 → org 메일 허브 | 하드(코어 경유) | 정상 | 코어. 제품 단독에서도 동일 |
| D16 | 게이트웨이 헬스 표·라우트가 모든 제품 주소를 기본값으로 가짐 | 소프트 | 행을 비우는 수동 스위치 | `PLATFORM_PRODUCTS` 파생(B1·B2) |
| D17 | myFront 포털(마케팅 사이트)이 nginx `/` | 판매 장애 | 항상 | §1.3 `PLATFORM_SITE` |
| D18 | board-service | 독립 | postgres·eureka만 | 단독 판매 가능 단위 |
| D19 | Keycloak 테마·realm 이름(`sso-demo`)·브랜드 | 소프트 | chanho 테마 | 고객 브랜드 교체 절차(INSTALL) — 이번 범위 밖, 메모만 |
| D20 | 백업 인벤토리(`infra/backup/inventory.json`)가 모든 DB를 전제 | 하드(백업 실패) | fail-closed라 없는 DB면 실패 | 설치 제품에 맞춰 인벤토리 파생 |
| D21 | `smoke-stack.ps1`·`deploy-health-gate.ps1`이 전 서비스 전제 | 하드(배포 게이트 실패) | — | `PLATFORM_PRODUCTS` 인식 |

### 7.2 설치 스위치 제안 — `PLATFORM_PRODUCTS`

- `.env` 한 줄: `PLATFORM_PRODUCTS=wiki,alm,board,agent` (코어는 항상, 쓰지 않는다). 기본값 결정 **D-11**(현 배포 호환을 위해 `wiki,alm,board,agent`, 신규 설치 INSTALL 안내는 명시 선택).
- 파생(스위치 하나 원칙, SEARCH_MODE와 같은 구조):
  - compose: `products-up.ps1`(또는 deploy 워크플로)이 `PLATFORM_PRODUCTS`(+ SEARCH_MODE·MAIL_MODE·러너)에서 `COMPOSE_PROFILES`를 계산해 넘긴다. 사람이 `COMPOSE_PROFILES`를 직접 쓰지 않는다(두 스위치 드리프트 방지). `check-secrets.ps1`/스모크가 둘의 불일치를 실패로 본다.
  - compose 프로필: `wiki`(wiki-backend), `wiki-collab`, `alm`(alm-backend), `board`, `agent`(agent-service·agent-db-init), `migration`, `docs` + 기존 `search`·`agent-runner`·`mail-*`. 코어 서비스는 프로필 없음.
  - 규칙: 코어 서비스가 제품 서비스에 `depends_on` 하지 않는다(프로필 꺼진 서비스를 기다리면 compose가 실패) — 현 compose 실측상 코어→제품 의존 없음(org→minio만, minio는 코어로 분류).
  - 게이트웨이: 같은 env를 읽어 features·라우트 404·헬스 행 파생(B1·B2).
  - 프론트 dist 배포: 설치 제품의 dist만 `/srv/apps/<product>`에 깐다.
  - 백업 인벤토리·스모크·헬스 게이트: 설치 제품만.
  - 의존 검사: `agent`가 있는데 `alm`이 없으면 기동 전 실패(D3).
- Postgres는 하나(DB 분리 runbook 유지). DB 초기화 스크립트(`*-db-init`)는 해당 제품 프로필에 묶는다.

### 7.3 제품별 최소 구성 (compose `mem_limit` 기본값 합 — 상한이지 실사용 아님)

| 묶음 | 컨테이너 | mem_limit 합 |
|---|---|---|
| **코어** | postgres 768 · keycloak 768 · redis 256 · minio 384(→SeaweedFS) · eureka 384 · gateway 640 · auth-server 512 · org-service 640 · nginx 128 | **약 4.4 GiB**(4,480 MiB) |
| 관측(권장, 확정 로그 경로) | loki 384 · alloy 256 · grafana 256 | +896 MiB |
| **위키 단독** | 코어+관측 + wiki-backend 768 + s3mock 384 | **약 6.4 GiB**(6,528) — 공동 편집 켜면 +192, 검색 opensearch 모드 +1,984(opensearch 1,536·search-service 448), 이관 +448 |
| **ALM 단독** | 코어+관측 + alm-backend 768 | **약 6.0 GiB**(6,144) |
| **ALM + 에이전트** | + agent-service 640 (플랫폼 러너 +1,312) | 약 6.6 GiB(러너 포함 7.9) |
| **게시판 단독** | 코어+관측 + board-service 448 | 약 5.7 GiB(5,824) |
| **전체(위키+ALM+게시판+에이전트, lite 검색)** | | 약 8.2 GiB(8,384) |
| 메일 | `MAIL_MODE=full` +1 GiB, relay +128, mail-dev +128 | |

⚠️ 확인필요: 실측 RSS(유휴·부하)를 C1 AC로 남긴다 — 위 표는 상한 합이다. 코어 4.4 GiB 중 Keycloak·Postgres가 큰 몫이라 "위키 단독 최소 8 GiB 머신 권장"이 판매 문구 후보.

### 7.4 업그레이드 경로 (단독 → 묶음 추가)

1. `.env`의 `PLATFORM_PRODUCTS`에 제품 추가(예: `wiki` → `wiki,alm`).
2. `products-up.ps1` 실행 → 새 프로필 서비스와 DB init만 올라온다. 기존 서비스는 재생성되지 않아야 한다(env 드리프트 금지 — 게이트웨이만 재기동: features·라우트가 바뀌므로).
3. 새 제품 Flyway가 빈 DB에서 시작. **org에는 이미 구성원·팀이 있으므로** 새 제품에서 권한은 org grant로 즉시 동작 — 제품 추가 시 "기본 권한 프리셋(전체 구성원 팀에 프로젝트 생성 권한 등)"은 `creation_policy` 기본값(ALL_ACTIVE)을 따른다.
4. 프론트 dist 배포 대상 추가, nginx는 설정 변경 없음(미설치 안내 블록이 설치되면 자연히 앱으로).
5. 백업 인벤토리에 새 DB 자동 포함, 첫 백업 후 W12 확인.
6. 제거(묶음 → 단독)는 데이터 보존이 걸리므로 C1 범위 밖. 프로필에서 빼면 컨테이너만 내려가고 DB는 남는다고 문서화.

AC는 C1-3 참고.

### 7.5 라이선스 키·에디션

지금은 전 리포 MIT 공개(메모리 `seo-geo-setup`)라 기술적 키 검증은 실효가 약하다(소스를 고치면 우회). 선택지: (a) 키 없음 — 판매는 지원 계약·설치 대행으로, 제품 단위는 `PLATFORM_PRODUCTS`로만; (b) 서명된 라이선스 파일(제품 목록·좌석 수·만료) — 콘솔이 표시·경고만(하드 차단 없음); (c) 상용 에디션 분기(소스 라이선스 변경 필요). **❓ 정책대기 D-12** — 결정 전에는 (a)로 가정하고 콘솔 "시스템 > 정보"에 라이선스(MIT)·NOTICES만 둔다.

---

## 8. 웨이브

크기: S(1~2일) / M(3~5일) / L(1~2주). 우선순위: P0=Must, P1=Should, P2=Could.

### 웨이브 요약

| 웨이브 | 이름 | 범위 | 크기 | 선행 의존 | 우선 |
|---|---|---|---|---|---|
| **C0** | 콘솔 골격 + 디렉터리 일원화 | 프론트(myFront)·DS(org-admin 이름 해석 주입 확인)·위키/ALM 프론트(리다이렉트) | M | 보안 작업 org `c257784`(main 반영됨). 관리자 판정 통일(agent `f2cf55e` 반영, 위키·ALM 확인) | P0 |
| **C1** | 제품 분리 설치 | 게이트웨이(B1·B2)·infra(compose 프로필·`products-up.ps1`·스모크·헬스 게이트·백업 인벤토리)·myFront 콘솔 빌드 엔트리·nginx·위키/ALM 프론트 `products` 게이트 | L | C0의 라우트 구조. 라이선스 작업의 SeaweedFS 교체와 compose 충돌 → **같은 시기 compose 편집 금지, 교체 머지 후 착수** | P0 |
| **C2** | 대시보드 확장 + 감사 통합(읽기) | auth(B3)·org(B5)·board(B10)·gateway(B7 일부·B12·B13)·infra(백업 상태 파일)·myFront 위젯 | M~L | C1(features `products`) | P0 |
| **C3** | 보안 섹션(읽기) + 도메인 설정 | auth(B8, KC 서비스 계정 읽기 롤)·org(B6)·gateway(B7 KC 항목)·infra(realm-export.prod에 서비스 계정 클라이언트)·myFront | M | **infra-settings 미커밋 harden 작업 머지 선행**(`keycloak-harden.ps1`·`realm-export.prod.json`·runbook) | P1 |
| **C4** | 세션·토큰 통제, 저장소, 감사 고급 | auth(B4)·각 서비스+gateway(B11)·agent(B14)·감사 필터·CSV | M | C2. B11은 SeaweedFS 교체 후 | P1 |
| **C5** | KC 정책 쓰기 | auth(B9, manage-realm)·myFront | M | **D-09가 "콘솔에서 쓴다"일 때만**. C3 | P2 |

### C0 — 콘솔 골격 + 디렉터리 일원화

- C0-1 콘솔 셸·내비·권한 게이트
  - Given 전역 관리자가 로그인했을 때 When `/app/admin`에 들어가면 Then 좌측에 개요·디렉터리·제품·보안·감사 로그·시스템 섹션이 보이고 기존 대시보드 카드가 개요에 그려진다.
  - Given 비관리자 When `/app/admin/**`에 직접 들어가면 Then "전역 관리자만 볼 수 있습니다" 안내가 나오고 관리 API 직접 호출도 403이다.
- C0-2 디렉터리를 콘솔에 마운트
  - Given 콘솔 디렉터리 When 구성원·승인 대기·초대·팀·역할·권한 이력·메일 화면을 열면 Then 위키 `/admin/org`에서 하던 작업이 전부 같은 결과로 된다(org-admin 기존 테스트 통과 + 콘솔 통합 테스트).
- C0-3 중복 화면 리다이렉트
  - Given 위키 `/admin/org/teams` 또는 ALM `/settings/org` 북마크 When 열면 Then 콘솔의 대응 화면(`/app/admin/directory/teams`)으로 이동한다.
- C0-4 대시보드 승인 바로 하기(W2)
  - Given 승인 대기 2명 When 대시보드에서 한 명을 승인하면 Then 행이 즉시 사라지고(200ms 이하) 구성원 카드 PENDING이 1 줄어든다. 서버 실패 시 행이 돌아오고 사유가 보인다.
- C0-5 `/app/agents` → `/app/admin/products/agent` 이동(리다이렉트).

### C1 — 제품 분리 설치

- C1-1 설치 스위치와 파생
  - Given `PLATFORM_PRODUCTS=wiki` When `products-up.ps1`로 기동하면 Then alm-backend·agent-service·board-service·migration-service·docs-backend 컨테이너가 없고, 스모크·헬스 게이트·백업 계획이 통과한다.
  - Given 같은 설치 When `/api/platform/features`를 부르면 Then `products.wiki=true`, 나머지 false이고 `/api/alm/projects`는 404 `product_not_installed`다.
  - Given `PLATFORM_PRODUCTS=agent`(ALM 없음) When 기동하면 Then 스크립트가 "에이전트는 ALM이 필요합니다"로 기동 전에 실패한다.
- C1-2 설치된 제품만 그리기
  - Given 위키 단독 설치 When 관리자가 콘솔 개요·제품·감사를 차례로 열면 Then ALM·게시판·에이전트 메뉴·카드·감사 출처가 없고 네트워크 탭에 `/api/alm/**`·`/api/agent/**`·`/api/board/**` 요청이 0건이다.
  - Given ALM 단독 설치 When ALM 설정 메뉴를 열면 Then 위키로 가는 AI 팀 가이드 링크와 에이전트 오피스가 보이지 않는다.
- C1-3 업그레이드
  - Given 위키 단독 운영 중(구성원 10명) When `PLATFORM_PRODUCTS=wiki,alm`으로 바꾸고 `products-up.ps1`을 다시 돌리면 Then wiki-backend·org-service는 재생성되지 않고 alm-backend만 새로 뜨며, 기존 구성원이 ALM에 바로 로그인해 프로젝트를 만들 수 있다.
- C1-4 콘솔 전용 빌드
  - Given `PLATFORM_SITE=none` 설치 When 브라우저로 `/`에 가면 Then `/app`(제품 런처)로 이동하고, 콘솔 번들에 제품 소개 사이트 청크가 없다(빌드 경계 테스트).
- C1-5 메모리 실측: 위키 단독·ALM 단독·전체의 유휴 RSS를 INSTALL에 기록(§7.3 갱신).

### C2 — 대시보드 확장 + 감사 통합(읽기)

- C2-1 활성 사용자(W3)
  - Given 최근 7일 동안 로그인 또는 토큰 갱신한 사용자 12명 When 대시보드를 열면 Then "최근 7일 활성 12"와 7일 스파크라인이 보인다(리프레시로만 쓰는 사람도 포함).
- C2-2 보안 경고(W11 — KC 제외 규칙)
  - Given gRPC 모드가 monitor이고 백업 기록이 30시간 전 When 대시보드를 열면 Then 경고 2건(gRPC 중간·백업 높음)이 조치 링크와 함께 보이고, 출처를 못 읽은 규칙은 "확인하지 못함"으로 표시된다.
- C2-3 백업 상태(W12)
  - Given 오늘 03:00 백업 성공 When 시스템 > 백업을 열면 Then 완료 시각·크기·번들 이름이 보이고 경고가 없다.
- C2-4 통합 감사 피드
  - Given 위키 문서 삭제·org 권한 부여·ALM 이슈 삭제가 차례로 일어났을 때 When 감사 로그를 열면 Then 세 건이 시간 역순 한 목록으로, 출처·행위자·대상과 함께 보인다.
  - Given 위키 서비스가 내려가 있을 때 When 감사 로그를 열면 Then org·ALM 항목은 보이고 "위키 기록을 불러오지 못함"이 표시된다.
  - Given 행위자 필터 When 특정 구성원을 고르면 Then 모든 출처에서 그 사람 이벤트만 보이고 다음 페이지가 중복·누락 없이 이어진다.
- C2-5 게시판 규모(W8) — 게시판 설치 시 카드.

### C3 — 보안 섹션(읽기) + 도메인

- C3-1 인증 정책 보기
  - Given harden 적용된 realm When 보안 > 인증을 열면 Then 자가가입 꺼짐·무차별 대입 보호 켜짐·비밀번호 정책·OTP·이벤트 보관 기간이 보이고, 각 항목 옆에 바꾸는 명령이 복사 가능하게 보인다.
  - Given 개발용 realm(자가가입 켜짐·데모 계정 활성) When 대시보드를 열면 Then 높음 경고 2건이 보인다.
- C3-2 초대 허용 도메인
  - Given 허용 도메인 `corp.example.com` When 관리자가 `partner.example.com`을 추가하면 Then 그 도메인 초대가 허용되고 변경이 감사 로그에 남는다(D-08이 DB 정본일 때).
- C3-3 KC 이벤트를 감사 피드에(`keycloak` 출처 — 로그인 실패 포함).

### C4 — 세션·토큰 통제, 저장소, 감사 고급

- C4-1 강제 로그아웃: Given 사용자 A가 두 기기에 로그인 When 관리자가 A의 세션을 종료하면 Then A의 다음 API 호출(토큰 만료 후 리프레시)이 실패해 로그인 화면으로 가고 감사에 남는다.
- C4-2 저장소(W5): Given 설치 제품 DB When 개요를 열면 Then DB별 크기와 첨부 합계가 보이고 측정 못한 항목은 "측정 안 됨"이다.
- C4-3 감사 텍스트 검색·CSV 내보내기(90일 상한).
- C4-4 에이전트 월 상한 편집(B14 확인 후).

### C5 — KC 정책 쓰기 (D-09 조건부)

- C5-1 Given 자가가입 켜짐 When 관리자가 콘솔에서 끄면 Then KC 가입 링크가 사라지고 변경 전·후 값이 감사에 남는다.
- C5-2 Given 비밀번호 정책 "기본" When "강화"로 바꾸면 Then 다음 비밀번호 변경부터 적용되고 기존 사용자는 영향 없음이 안내된다.

---

## 9. 결정 필요

| id | 질문 | 권장 | 막는 웨이브 |
|---|---|---|---|
| D-01 | 고객 설치에서 `/`를 무엇으로? 스위치 이름 `PLATFORM_SITE`(none/portal) | none 기본 → `/app` 런처 | C1 |
| D-02 | 콘솔 배치 A안(myFront 분리 빌드) 승인 | A안 | C0 |
| D-03 | 위임 관리자(디렉터리 전용 등) 도입 여부·시점 | MVP 밖, 후속 | — |
| D-04 | 콘솔 관리 API에 PAT `admin` 스코프 허용 | 불허(세션 전용 유지) | C2 |
| D-05 | `features.products`가 없을 때(옛 게이트웨이) 해석 | "전부 설치"로(현 동작 유지) | C1 |
| D-06 | `mail.mode`를 features에 넣을 때 게이트웨이가 env를 읽나 org에 묻나 | org에 묻기(정본 org) | C2 |
| D-07 | "활성 사용자" 정의: 로그인만 vs 로그인+리프레시 회전 | 로그인+리프레시(일 단위 `last_seen_at`) | C2 |
| D-08 | 초대 허용 도메인 정본: env vs DB(콘솔 편집) | DB 정본, env는 최초 시드 | C3 |
| D-09 | KC 보안 설정 쓰기를 콘솔에서 할지(auth-server에 manage-realm) vs 스크립트 전용 | **사용자 판단 필요** — 보안상 스크립트 전용(B안)이 더 단단 | C5 |
| D-10 | 백업 상태 전달 방식(파일 마운트 vs 내부 API) | 파일 마운트 | C2 |
| D-11 | `PLATFORM_PRODUCTS` 기본값 | 현 배포 호환 `wiki,alm,board,agent` | C1 |
| D-12 | 라이선스 키·에디션(없음 / 서명 파일 표시 전용 / 상용 분기) | 없음으로 시작 | — |
| D-13 | 판매 단위 정의: 에이전트=ALM 애드온, 게시판=독립 제품 맞나 | 그렇게 | C1 |
| D-14 | 콘솔 셸을 MUI 유지 vs DS(`@chanho/react`)로 | MUI 유지(디자이너 판정) | C0 |

⚠️ 확인필요 목록(구현 착수 시 첫 작업): 승인 대기 목록의 정렬·size 파라미터(W2), org 구성원 상태 변경의 감사 기록 여부(§5.4), agent 도구 호출 감사 API·예산 상한 변경 API(§5.4·B14), agent-service의 위키 미설치 동작(D4), 기본 비밀값 가드 결과 노출 지점(W11 `default_secrets`), org-admin 이름 해석 주입이 제품 둘을 받는지(§4.1), KC 서비스 계정 토큰의 split-horizon 실측(§5.3), 메모리 실측(§7.3).

---

## 10. 영향 리포·핸드오프

| 리포 | 영향 | 롤 |
|---|---|---|
| myFront | 콘솔 셸·라우트·위젯·콘솔 빌드 엔트리·org-admin 마운트·에이전트 화면 이동 | 프론트·디자이너 |
| design-system `org-admin` | 이름 해석 주입·콘솔 경로(`basePath=/app/admin/directory`) 검증, 필요 시 0.4.0 | 프론트 |
| wiki-front / alm-front | org 관리 리다이렉트, `products` 게이트(에이전트·위키 링크), org-admin 의존 제거 | 프론트 |
| gateway-server | features 확장·제품 파생 라우트/헬스·보안 posture·감사 BFF·백업 상태 | 백엔드 |
| auth-server | 활동 통계·세션/토큰 관리·KC 브리지(읽기→쓰기) | 백엔드(보안) |
| platform-backend(org) | 보안 상태·초대 도메인 설정·감사 커서 페이지네이션 | 백엔드 |
| wiki/alm/board/agent backend | 감사 커서·board stats·저장소 크기·예산 API | 백엔드 |
| infra-settings | compose 프로필·`PLATFORM_PRODUCTS`·`products-up.ps1`·nginx 콘솔/미설치 블록·스모크·헬스 게이트·백업 인벤토리 파생·백업 상태 파일·KC 서비스 계정 클라이언트·INSTALL/README 정합(+ `AGENTS.md`·루트 `CLAUDE.md` 확정 결정에 "제품 설치 스위치" 추가 시 함께 갱신) | 운영 |

- **→ 디자이너**: §2.1 IA·§3 위젯 표가 입력. admin.atlassian.com 구조 캡처를 `assets/2026-10-24-admin-console/`에 받아 인용(⚠️ 아직 없음). 결정 D-14 판정.
- **→ 백엔드**: §5.1 shape는 제안이다 — 확정은 `platform-backend` §9 계약 절차로, 프론트 어댑터와 같은 시점 배포(features는 wiki-front 계약이므로 특히).
- **→ 운영**: C1은 라이선스 엔지니어의 Valkey·SeaweedFS 교체와 compose를 같이 만진다 — 교체 머지 후 착수, 배포 겹침 금지(10-18 교훈).
- **→ 리뷰**: §8 AC가 통합 테스트 기대치. 특히 "미설치 제품 API 0건"은 네트워크 단언으로.
