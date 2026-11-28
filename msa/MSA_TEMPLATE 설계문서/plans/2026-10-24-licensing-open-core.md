---
tags: [msa-template, plan, licensing, open-core, edition, packaging]
date: 2026-10-24
상태: 기획 초안 — 웨이브 L0~L2 구현 대기, 결정 필요 12건(§6)
---

# 라이선스 키·에디션·오픈코어 (2026-10-24)

사용자 결정(2026-10-24, 원문 요지):
1. 제품(위키·ALM·게시판·AI 에이전트)은 **각각 단독 판매**될 수 있다.
2. 라이선스 키·에디션을 도입하되 **계정 수로 나눈다**.
3. 리포 공개 정책은 **오픈코어** — 기본 기능은 MIT 공개 유지, 엔터프라이즈 기능은 비공개 모듈.

이 문서는 [[2026-10-24-admin-console]]의 **D-12(라이선스 키·에디션)를 위 결정으로 닫고**, 그 문서 §7(제품 분리·`PLATFORM_PRODUCTS`)을 전제로 한다. 판매 단위(D-13: 에이전트=ALM 애드온, 게시판=독립 제품)도 그 문서의 권장안을 그대로 받는다.

관련: 루트 `CLAUDE.md` 확정 설계 결정(구성원 상태 정본=org, 설치 옵션 모드 스위치, `common-starter` 공용 규약, 서비스 간 gRPC 토큰), `INSTALL.md` §4(설치 옵션)·메모리 표, [[2026-10-18-feature-gaps]], 메모리 `deployment-model-onprem-vs-saas`(온프렘·싱글테넌트 확정, 결제·청구는 범위 밖).

## 변경 로그

| 날짜 | 변경 |
|---|---|
| 2026-10-24 | 초안. 에디션 매트릭스·집계 규칙·라이선스 파일·오픈코어 구조·웨이브 L0~L2·결정 12건 |

---

## 0. 문제 정의·범위·전제

### 0.1 문제

1. **팔 수 있는 단위가 코드에 없다.** 지금 모든 리포가 MIT이고(`LICENSE` 실측: wiki-front·alm-front·myFront·design-system·platform-backend·wiki-backend·alm-backend·auth-server·gateway-server·**agent-service까지** MIT 파일), 설치본에 "누구에게 몇 계정을 팔았는지"를 표현하는 장치가 없다.
2. **유료로 받을 근거가 될 기능이 비어 있다.** 이 세션 권한 점검에서 드러난 공백 — SSO/SAML·LDAP 디렉터리 연동, SCIM 프로비저닝, MFA 강제 정책, 감사 로그 장기 보존·내보내기, 개인정보 파기(퇴사자 데이터 정리) — 은 기업 구매자가 체크리스트로 묻는 항목이고 오픈코어 제품들이 유료판에 두는 항목이다(§1.4 근거).
3. **공개 범위가 정책 없이 갈려 있다.** `gh repo list chanho4702` 실측: 공개 = design-system·WIKI(wiki-front)·ALM(alm-front)·wiki-backend·myFront·backend-server(board)·migration-service·alm-backend·platform-backend·auth-server·gateway-server·collaboration-service·eureka-server. **비공개 = infra-settings·agent-service**(+ 무관한 Docs). 즉 "설치 묶음(compose·스크립트)"과 "AI 에이전트"는 이미 비공개인데, 그게 의도된 오픈코어 경계인지 정해진 적이 없다.

### 0.2 대상 사용자

- **판매자**(나) — 키 발급·갱신·사용량 확인.
- **고객 전역 관리자**(org GLOBAL ADMIN) — 키 설치·교체, 계정 수 확인, 초과 경고 대응.
- **커뮤니티 사용자** — 키 없이 MIT 판을 쓰는 사람. 이 사람의 경험이 나빠지면 안 된다(오픈코어 신뢰).

### 0.3 완료 기준 (실사용 지표 없음 → 검증 가능한 기준)

- 키가 **없는** 설치는 오늘과 똑같이 동작한다(회귀 0 — 기존 E2E·스모크 그대로 통과, 콘솔에 "Community" 표시만 추가).
- 서명 라이선스 파일을 콘솔에서 올리면 **재기동 없이** 에디션·계정 수·만료가 반영되고, 1바이트라도 고친 파일은 거부된다.
- 계정 수 초과는 **새 활성화만** 막고, 기존 사용자 로그인·데이터 읽기/쓰기는 어떤 경우에도 막히지 않는다(§2.4 원칙을 AC로).
- 폐쇄망(외부 통신 0)에서 위 전부가 동작한다 — 라이선스 검증에 네트워크 호출이 없다.
- 엔터프라이즈 모듈이 **없는** 공개 이미지·공개 빌드에서 엔터프라이즈 화면·API가 나타나지 않고, 공개 리포 빌드가 비공개 패키지 없이 성공한다.

### 0.4 범위

**포함**: 에디션·제품 매트릭스, 계정 수 집계·초과 동작, 서명 라이선스 파일 형식·검증 위치·설치 UX, 판매자용 발급 도구(요구사항), 오픈코어 리포·빌드·이미지 구조, 확장점(SPI) 위치, 라이선스 문서 체계·기여 정책, 첫 엔터프라이즈 기능 이전 웨이브.

**명시적 제외**:
- 결제·청구·구독 자동 갱신·온라인 활성화 서버(온프렘 싱글테넌트 확정. 키는 판매자가 수동 발급).
- 가격·에디션 이름 확정(사업 결정 — §6에 후보만).
- DRM 수준의 우회 방지(난독화·바이너리 무결성 검사·원격 킬). 공개 코어가 MIT라 기술적 강제는 원래 "정직한 고객을 위한 장치"까지다(§3.6).
- 이미 공개된 MIT 코드의 회수·재라이선스(불가능하고 하지 않는다 — §4.5).
- 제품별 접근 그룹(Atlassian식 "앱 접근 권한") — L0은 플랫폼 전체 집계. 제품별 좌석은 결정 L-D04 뒤 후속(§2.2).
- 이관 도구 추가 개발(09-06 보류 지시 유지). 다만 "향후 이관 신규 기능은 비공개" 원칙만 적어 둔다.
- 멀티테넌트·SaaS 과금.

### 0.5 전제와 한계

- 구성원 모델 실측(platform-backend org-service): `MemberStatus` = PENDING / ACTIVE / SUSPENDED / DEACTIVATED, `MemberKind` = HUMAN / AGENT. **ACTIVE가 되는 지점은 다섯 곳뿐** — `acceptInvitation()`(초대 소진), `approve()`(승인), `reactivate()`(정지 해제), `markBootstrap()`(첫 관리자), `Member.of()`(LEGACY·픽스처). 에이전트는 `agentOf()`/`refreshAsAgent()`로 등록 즉시 ACTIVE·kind=AGENT. 이 다섯 곳이 좌석 검사 지점이다(§2.3).
- org에는 **제품 접근 권한 개념이 없다**(common-proto에 product 관련 정의 0건 실측). ACTIVE 구성원은 설치된 모든 제품에 로그인할 수 있고, 제품 안 권한은 스페이스·프로젝트 grant로 갈린다. 그래서 "제품별로 따로 센다"는 지금 구조로는 "전원이 모든 제품의 좌석"과 같다.
- **Keycloak 자체는 Apache-2.0**이고 LDAP 페더레이션·SAML IdP·OTP를 기본 제공한다. 고객은 KC 관리 콘솔에서 직접 LDAP를 붙일 수 있다 — 우리가 KC 기능 자체를 막을 수도, 막아서도 안 된다. 따라서 "SSO/LDAP = 엔터프라이즈"의 실체는 **콘솔에서의 설정 UI + LDAP/AD 그룹 → org 팀 동기화 + 자동 활성화 정책 + 지원**이다(§1.2 주석).
- 공개 웹 근거는 2차 출처가 섞여 있다(§1.4에 출처 품질 표기).
- ⚠️ 이 보관함(`chanho4702/Obsidian`)은 **공개 리포**다(`gh repo list` 실측 PUBLIC). 이 문서에는 개인키·실가격을 쓰지 않지만, 에디션 전략·우회 한계 서술이 공개된다 — 결정 L-D12.

---

## 1. 에디션·제품 매트릭스

### 1.1 에디션 3단 (이름은 후보 — L-D01)

| 에디션(가칭) | 배포물 | 라이선스 키 | 계정 수 | 지원 |
|---|---|---|---|---|
| **Community** | 공개 이미지·공개 소스(MIT) | 없음 | 상한 정책 L-D02(권장: 코드상 상한 없음) | 커뮤니티(이슈) |
| **Standard** | 공개 이미지 + 키 | 필요 | 구매 좌석(구간) | 업무시간 지원·업데이트 |
| **Enterprise** | **엔터프라이즈 이미지**(공개 이미지 + 비공개 확장 레이어) + 키 | 필요 | 구매 좌석(구간) | 우선 지원·설치/업그레이드 지원 |

Standard는 비공개 코드 없이 "좌석 계약 + 지원 + 일부 경량 엔터프라이즈 기능"의 판이다. 경량 기능도 비공개 모듈에 두면 Standard 고객도 엔터프라이즈 이미지를 받아야 하므로, **이미지는 하나(엔터프라이즈 이미지)로 두고 키의 에디션 값이 기능을 연다**가 운영이 단순하다(GitLab EE가 키 없으면 CE처럼 동작하는 방식과 같음). → Standard·Enterprise 고객 모두 엔터프라이즈 이미지를 받고, 공개 이미지는 Community 전용.

### 1.2 기능 × 에디션 (플랫폼 공통 — 모든 제품에 걸린다)

표기: ● 포함 / ◐ 제한판 / — 없음. "현행"은 지금 MIT로 이미 있는 기능 — **무료판에서 빼지 않는다**(§4.5 원칙).

| 기능 | 현행? | Community | Standard | Enterprise | 근거·비고 |
|---|---|---|---|---|---|
| OIDC 로그인(KC 리다이렉트)+구글, 백채널 로그아웃 | 현행 | ● | ● | ● | 확정 결정. 기본 인증을 유료로 두지 않는다 |
| 초대·승인·정지·퇴사, 팀·역할·권한 이력 | 현행 | ● | ● | ● | |
| 관리 콘솔·대시보드·PAT(스코프 10종) | 현행/C0~ | ● | ● | ● | 관리 콘솔 기획 C0~C3은 공개 코어 |
| 감사 로그 **조회**(org grants·위키·ALM 피드, 통합 피드) | 현행/C2 | ● | ● | ● | 조회는 기본 |
| MFA(KC OTP) 켜기 — harden 스크립트·콘솔 읽기 | 현행(스크립트) | ● | ● | ● | **보안 기본값은 유료로 막지 않는다** 권장(GitLab CE도 2FA 강제 무료). 반대 의견은 L-D05 |
| MFA **조건부 강제**(관리자만·그룹별·유예기간) + 콘솔 쓰기 UI | 신규 | — | — | ● | 비공개 모듈 |
| SSO 설정 UI(SAML IdP·LDAP/AD 연결 마법사 — KC Admin API 경유) | 신규 | — | ● | ● | KC 직접 설정은 누구나 가능(§0.5). 유료 가치는 UI·검증·지원 |
| LDAP/AD **그룹 → org 팀 동기화** + 디렉터리 사용자 자동 활성화 정책 | 신규 | — | — | ● | Mattermost가 AD/LDAP 그룹 동기화를 유료로 둠 |
| **SCIM 2.0** 프로비저닝(org가 서버 — 구성원 상태 정본=org와 정합) | 신규 | — | — | ● | 확정 결정상 SCIM 엔드포인트는 org에 있어야 함 |
| 감사 **내보내기**(CSV/JSON, 기간 상한) | 신규(C4-3) | — | ● | ● | ⚠️ 관리 콘솔 C4-3이 공개 코어로 잡혀 있음 → 이 문서 결정 L-D06으로 비공개 이동 여부 |
| 감사 **장기 보존**(보관 정책·외부 저장소 아카이브·SIEM 스트리밍) | 신규 | — | — | ● | Mattermost 무료판이 컴플라이언스 내보내기·보존을 제외 |
| 데이터 보존 정책·**개인정보 파기**(퇴사자 N일 후 익명화·법적 보존 예외) | 신규 | ◐ 수동 런북 | ◐ 수동 | ● 정책 자동화 | 개인정보보호법 대응. 수동 파기 절차(런북)는 무료에 둔다 — 법적 의무를 유료로 막지 않기 위함 |
| 백업 스크립트·복원 리허설 | 현행(infra-settings, 비공개 리포) | ●(배포물에 포함) | ● | ● | §4.6 — 설치 묶음 공개 여부 L-D09 |
| HA(서비스 이중화·무중단 배포 프로파일·DB 복제 가이드) | 일부 현행(위키·collab ×2) | — 단일 노드 | — | ● | 지원 범위로 판다(코드보다 구성·검증) |
| 이관 도구(migration-service) | 현행 MIT 공개 | ● 현행 그대로 | ● | ● | 회수 불가. **신규**(DC 라이브 커넥터 등)는 재개 시 비공개 |
| 위임 관리자(디렉터리 전용 관리자 등) | 신규(관리 콘솔 D-03) | — | — | ● | |
| 브랜딩(KC 테마·로고 교체 도구) | 신규 | ◐ 수동 | ● | ● | |
| 지원 | — | 커뮤니티 | 업무시간 | 우선·SLA | |

### 1.3 제품별 (제품 고유 기능)

| 제품 | Community(현행 유지) | Standard | Enterprise 후보(신규만) |
|---|---|---|---|
| **위키** | 스페이스·페이지·권한·페이지 제한·초안·휴지통·라벨·첨부·내보내기·인라인 댓글·구독·템플릿·라이트 검색·공동 편집(플래그) | 지원·좌석 | 법적 보존(legal hold)·스페이스 권한 감사 리포트·페이지 분석(조회 통계)·OpenSearch 통합 검색 HA 구성 지원 |
| **ALM** | 이슈·보드·스프린트·워크플로·AQL·자동화 규칙(**현행 무제한 유지**)·대시보드·워크로그·첨부 | 지원·좌석 | 포트폴리오(프로젝트 간 로드맵)·고급 자동화(예약 실행·외부 웹훅 액션·전역 규칙)·SLA 타이머 |
| **게시판** | 현행 전부 | 지원·좌석 | 당분간 없음 — 게시판은 Community/Standard 2단으로 충분(L-D07) |
| **AI 에이전트**(ALM 애드온) | — (공개판 없음, 현재 비공개 리포) | ● 애드온 | ● 애드온 + 실행 위치(내 PC 러너)·관리자 감사 |

"자동화 실행량 상한"은 **권장하지 않는다** — ALM 자동화(`alm-backend/.../automation`)가 이미 MIT로 상한 없이 공개돼 있어, 무료판에 상한을 새로 넣으면 "있던 기능 축소"가 된다. 유료 차별은 새 액션 종류로 한다.

에이전트: agent-service는 이미 비공개라 **유일하게 "기존 기능 전체를 유료로" 둘 수 있는 제품**이다. 다만 LICENSE 파일이 MIT이고 과거 이미지가 공개 GHCR로 나갔다면 그 버전은 MIT로 배포된 것 — ⚠️ 확인필요(L-D08).

### 1.4 근거 — 경쟁 오픈코어 관행

| 제품 | 모델 | 계정 집계 | 무료판에서 빠진 것 | 출처 품질 |
|---|---|---|---|---|
| GitLab | 한 리포, `ee/` 디렉터리만 독점 라이선스·나머지 MIT. EE 바이너리는 키 없으면 CE처럼 동작 | billable users — 승인 대기·비활성·차단은 제외. 일 1회 집계, **기간 중 최대 사용자 수**로 갱신 시 true-up(소급 청구) | SAML 그룹 동기화·감사 이벤트 스트리밍 등 | 공식 문서·핸드북 + 2차 |
| Mattermost | 오픈소스 프로젝트 → 상용 Enterprise 빌드. 무료 Entry 등급 존재 | 활성 사용자 | 컴플라이언스(내보내기·법적 보존·데이터 보존), AD/LDAP 그룹 동기화 | 공식 문서(최신) + 구 블로그 |
| Atlassian DC | 상용, 사용자 구간(tier) 판매 | 제품 접근 권한 보유자 | — | 초과 시 동작이 문서마다 다름: 추가 불가 / **읽기 전용 전환** / 커뮤니티 보고상 **전원 잠김** 사례(2024) — 우리가 피해야 할 반면교사 |
| Plane | Community(AGPL)·Commercial·Airgapped **별도 코드베이스**, 키는 포털에서 발급·워크스페이스 단위 활성화 | 좌석(2026-04부터 셀프호스트 최소 10석, 폐쇄망판 100석) | 고급 기능 | 공식 블로그·문서 |
| Outline | BSL 1.1(2030년 Apache 전환), 사내 셀프호스트 허용 | — | SAML 등은 유료(2차 출처 간 불일치) | 2차 출처만 |

**시사점(권장안의 근거)**:
1. **GitLab형 단일 이미지 + 키**가 우리 규모(1인 판매자, 서비스 다수)에 맞다. Plane형 별도 코드베이스는 유지 비용이 서비스 수만큼 곱해진다.
2. 집계는 **승인 대기·비활성 제외, 활성 사람만**(GitLab과 같음). **기간 중 최대치**를 기록해 갱신 때 정산.
3. 초과 시 **읽기 전용·전원 잠금은 금지**(Atlassian 사례). "새 활성화만 차단"이 업계에서 가장 덜 미움받는 선.
4. 무료판에서 빠지는 것은 **컴플라이언스(내보내기·보존)·디렉터리 동기화(LDAP 그룹·SCIM)** — 업계 공통. 기본 SSO(OIDC)와 MFA는 무료가 추세.

---

## 2. 계정 수 집계 규칙

### 2.1 무엇을 1계정으로 세는가

| 대상 | 셈? | 이유 |
|---|---|---|
| org `kind=HUMAN`, `status=ACTIVE` | **센다** | 실제로 제품을 쓸 수 있는 사람 |
| PENDING(승인 대기·초대 미소진) | 안 센다 | 로그인해도 `/api/org/me`만 됨(`MemberMirrorFilter`). GitLab도 제외 |
| SUSPENDED(일시 정지) | 안 센다 | `allowsLogin()=false`. 해제(`reactivate`) 때 좌석 검사 |
| DEACTIVATED(퇴사) | 안 센다 | 재초대가 유일한 복귀 경로 → 초대 소진 때 검사 |
| `kind=AGENT`(에이전트 페르소나) | **안 센다**(권장, L-D03) | 에이전트는 애드온으로 따로 판다. 사람 좌석에 섞으면 ALM 고객이 에이전트를 늘릴수록 사람 좌석이 줄어드는 역유인 |
| 부트스트랩 첫 관리자 | 센다(단 차단하지 않음) | 설치가 막히면 안 됨 — `markBootstrap()`은 상한 검사 예외 |
| PAT | 안 센다 | 사람에게 딸린 토큰. 서비스 계정 개념은 없음 |
| 외부 게스트 | 해당 없음 | 게스트 개념 없음. 생기면 별도 규칙 |

에이전트 애드온의 단위는 **페르소나 수 구간** 또는 **ALM 좌석 연동(ALM 좌석 수 이하 무제한)** 중 택 — L-D03.

### 2.2 제품별 vs 플랫폼 전체

- **L0 권장: 플랫폼 전체 1개 카운트**를 라이선스된 모든 제품에 적용. 라이선스 파일은 제품별 좌석 칸을 갖되(형식은 미래 대비), L0 검증은 "설치·라이선스된 제품 중 **가장 작은 좌석 수**"를 상한으로 쓴다. 이유: org에 제품 접근 개념이 없어 ACTIVE 전원이 모든 설치 제품의 사용자이기 때문(§0.5).
  - 예: 위키 100석 + ALM 50석을 산 고객은 L0에서는 활성 50명까지만 → 판매 시 "두 제품 좌석을 같게"를 기본 견적으로 한다.
- **후속(L3 후보, L-D04)**: 제품 접근 그룹 — "위키 사용자"·"ALM 사용자" 시스템 팀을 org에 두고 제품 진입 시 CheckPermission에 제품 접근 검사를 추가. **org 권한 모델·proto 변경**(main 먼저 발행)이고 위키·ALM 게이트를 다 건드리는 큰 작업이라 L0~L2와 분리.

### 2.3 집계 시점·캐시

| 용도 | 방식 |
|---|---|
| **활성화 검사**(차단 판단) | 캐시 없이 트랜잭션 안에서 계산. 다섯 활성화 지점(`acceptInvitation`·`approve`·`reactivate`·`markBootstrap`(예외)·LEGACY 경로)에서 "활성화 후 수 ≤ 허용치"를 검사. 동시 승인 경합에서 상한을 넘지 않도록 직렬화 — 방법은 백엔드 설계 몫(⚠️ 계약 결정 대기) |
| 콘솔·대시보드 표시 | 60초 캐시(관리 콘솔 부하 원칙과 같음) |
| **최대 사용자 기록**(true-up) | 일 1회 스냅샷 + 활성화 때마다 최고치 갱신 → `peakActive`(라이선스 기간 중 최대) |
| 사용량 보고서 | 관리자가 콘솔에서 내려받는 JSON(설치 id·라이선스 id·일별 활성 수·최대치·버전). 폐쇄망 고객은 갱신 때 이 파일을 판매자에게 전달 |

### 2.4 초과 시 동작 — 원칙: **데이터 잠금 금지, 기존 사용자 유지**

| 상태 | 조건 | 동작 |
|---|---|---|
| 정상 | 활성 ≤ 좌석 | — |
| **여유 구간** | 좌석 < 활성 ≤ 좌석 × 1.1(최소 +2) | 활성화 허용. 콘솔·관리자 배너 "좌석 N/M 초과(여유 구간)". 최대치 기록 |
| **유예** | 여유 구간을 넘는 첫 활성화 시점부터 30일 | 활성화 허용 + 경고 강화(관리자 매 로그인 배너, 대시보드 경고 높음) |
| **신규 활성화 차단** | 유예 종료 후에도 초과 | 승인·초대 소진·정지 해제가 `409 {"error":"license_seat_limit"}`로 실패. 초대받은 사람은 **PENDING에 머물며** "좌석이 가득 찼습니다 — 관리자에게 문의" 안내. 관리자는 정지/퇴사로 좌석을 비우거나 키를 교체 |
| 절대 하지 않는 것 | — | 기존 ACTIVE 로그아웃·읽기 전용 전환·데이터 숨김·API 전체 차단·관리자 로그인 차단 |

여유 비율·유예 일수는 라이선스 파일 값으로 덮을 수 있게 한다(판매자 재량). 기본값은 L-D10.

### 2.5 오프라인(폐쇄망) 검증

- 검증은 **내장 공개키로 서명만 확인** — 네트워크 호출 0.
- 사용량 보고·갱신은 파일 왕복(고객→판매자: 사용량 보고서, 판매자→고객: 새 라이선스 파일).
- 시계 조작 대응은 §3.6.

---

## 3. 라이선스 키 설계

### 3.1 형식 — 서명된 라이선스 파일

- 서명: **Ed25519**(JDK 15+ 표준 `EdDSA` 지원 — 우리는 Java 24, 외부 라이브러리 불필요. 서명이 짧아 파일·복사 붙여넣기에 적합).
- 모양(텍스트 한 줄, 콘솔에 붙여넣기 가능): `chanho-lic-v1.<payload base64url>.<signature base64url>` — payload는 정규화된 JSON 바이트 그대로 서명(재직렬화 없이 바이트 검증).
- 키 교체: payload에 `kid`. 제품 빌드에 공개키 **여러 개**를 내장(현행 + 다음 키) → 판매자 키 유출·교체 시 다음 릴리스에서 옛 `kid` 폐기.

### 3.2 내용 (payload 필드 — 제안, 계약 확정은 백엔드)

| 필드 | 예 | 비고 |
|---|---|---|
| `licenseId` | `L-2026-0007` | 판매자 원장 키 |
| `kid` | `2026a` | 서명 키 id |
| `customer` | `{ "name": "OO기업", "contact": "it@…" }` | 표시용 |
| `installationId` | `inst-…` 또는 `null` | 설치 묶기(선택). 설치 때 org가 만든 UUID를 고객이 주문 시 전달. **기본은 묶지 않음**(재설치·DR 때 마찰) — L-D11 |
| `products` | `{ "wiki": {"edition":"ENTERPRISE","seats":100}, "alm": {"edition":"STANDARD","seats":100}, "agent": {"addon":true,"personas":10} }` | 단독 판매 표현. `agent`는 `alm` 없으면 무효(D-13) |
| `issuedAt` / `notBefore` / `expiresAt` | ISO-8601 | 구독 만료 |
| `supportUntil` | ISO-8601 | 지원·업데이트 만료(구독과 분리 가능 — 영구 라이선스 판매 대비) |
| `grace` | `{ "overagePct":10, "overageMin":2, "days":30, "expiryDays":30 }` | 생략 시 기본값 |
| `features` | `["audit.export", …]` | 에디션 기본 묶음 외 개별 추가(판매 협상용). 없으면 에디션 기본 |
| `trial` | `true/false` | 평가판(짧은 만료, 콘솔 표시) |

### 3.3 어디서 검사하나 — **org-service(권장)**

| 후보 | 장점 | 단점 | 판단 |
|---|---|---|---|
| **org-service** | 계정 활성화 지점이 org(§0.5) → 좌석 검사가 같은 트랜잭션. 구성원 상태 정본=org 확정 결정과 정합. 제품 단독 설치에도 항상 있음(코어) | 다른 서비스는 org에 물어야 함 | **채택** |
| gateway | 모든 요청이 지남 | 계정 활성화를 모름. 좌석 검사 불가. 도메인 판단을 게이트웨이에 넣지 않는 원칙(관리 콘솔 §5.1)과 충돌 | 표시용 파생만(`/api/platform/features`에 `license` 요약 추가) |
| 각 서비스 개별 검증 | 서로 독립 | 파일 배포가 서비스 수만큼, 판정 불일치 | 엔터프라이즈 모듈의 **재검증**에만(아래) |

흐름:
1. 관리자가 콘솔에서 파일 업로드 → org가 서명·`kid`·제품 의존(agent⇒alm)·`notBefore` 검사 후 DB에 원문 저장(이전 키는 이력으로 보존).
2. org가 상태를 계산해 노출: 관리 API(콘솔용) + 내부 gRPC(엔터프라이즈 모듈용 — **proto 변경은 main 먼저 → 태그 발행**, 공유 아티팩트 버전 하나 원칙).
3. 엔터프라이즈 모듈(비공개)은 org에서 **서명된 원문**을 받아 **자기 쪽 내장 공개키로 다시 검증**한 뒤 기능을 연다 — 공개 org-service 코드만 고쳐서 "Enterprise"라고 응답하게 해도 비공개 모듈은 속지 않는다(비용 거의 0인 강화).
4. 게이트웨이 `/api/platform/features`에 `license: { "edition": {...제품별}, "status": "valid|grace|expired|none" }` 요약 추가 — 출처는 org(D-06과 같은 "org에 묻기"), 캐시 60초. 프론트는 이걸로 엔터프라이즈 메뉴를 그린다(**화면 숨김은 편의, 강제는 서버** — 관리 콘솔 §2.2와 같은 원칙).

### 3.4 설치·교체 UX (관리 콘솔 "시스템 > 라이선스")

- 화면 요소: 현재 에디션(제품별), 고객명, 좌석 사용 `활성 37 / 50`(+최대치 41), 만료일·지원 만료일·남은 일수, 상태 배지(유효·여유 구간·유예·만료·없음), **설치 id 복사**, 파일 업로드/붙여넣기, 사용량 보고서 내려받기, 이력(교체 기록).
- 업로드 전 **미리보기**: "이 키를 적용하면: 위키 Enterprise 100석, 만료 2027-10-31. 현재 활성 37 — 문제 없음" → 확인 후 적용. 새 키가 현재 활성 수보다 좌석이 적으면 경고(차단은 아님 — 신규 활성화만 막힌다는 안내).
- 교체는 재기동 없이 반영. 실패 사유는 사람 말로: "서명이 맞지 않습니다", "다른 설치용 키입니다", "에이전트는 ALM 라이선스가 필요합니다", "아직 시작일 전입니다".
- 키 없음(Community)이면 "라이선스 없음 — Community(MIT)" + NOTICES 링크. 관리 콘솔 §7.5에서 잡은 "시스템 > 정보"의 라이선스 고지 자리를 이 화면으로 확장.
- 디자이너 입력: 참고 캡처 없음 → ⚠️ 확인필요 — GitLab "Admin > Subscription" 화면·Atlassian DC "Versions & licenses" 화면 구조를 디자이너 단계에서 `assets/2026-10-24-licensing/`에 캡처해 인용(구조만, 브랜드·문구 복제 금지).

### 3.5 만료 시 동작

| 단계 | 동작 |
|---|---|
| 만료 60·30·7일 전 | 콘솔 배너·대시보드 경고, (메일 모드가 있으면) 전역 관리자에게 메일 1회씩 |
| 만료 후 `expiryDays`(기본 30일) | 유예 — 전부 그대로, 경고 높음 |
| 유예 종료 | **엔터프라이즈 기능은 "동결"**: 이미 켜 둔 설정은 계속 동작(SSO·디렉터리 동기화가 끊기면 로그인 장애 = 데이터 잠금과 같다), 설정 변경·새 내보내기 등 **새 조작만** `403 {"error":"license_expired"}`. 좌석 검사는 마지막 유효 키의 좌석 수로 계속(Community로 떨어뜨려 상한을 없애지도, 0으로 막지도 않음) |
| `supportUntil` 경과 | 경고만. 그 이후 날짜에 빌드된 버전으로 올리면 "지원 기간 이후 버전" 표시(차단 없음 — 업그레이드 차단은 보안 패치를 막는다) |

### 3.6 위변조·시계 조작 — 현실적인 선

- **막는 것**: 파일 위변조(서명), 다른 고객 키 재사용(설치 id 묶음은 선택), 단순 시계 되돌리기(아래).
- **시계**: org가 관측한 최대 시각(`lastSeenAt` 고수위)을 저장. 현재 시각이 그보다 48시간 이상 과거면 "시스템 시계가 되돌아갔습니다" 경고 + 만료 계산은 고수위 기준. 차단은 하지 않는다(NTP 오류로 정상 고객이 잠기는 것을 막기 위해).
- **안 막는 것(명시)**: 공개 MIT 코어를 고쳐 좌석 검사를 없애는 것, 비공개 jar를 디컴파일·패치하는 것. 대응은 기술이 아니라 **EULA·감사 조항·사용량 보고**다. 오픈코어의 라이선스 키는 "정직한 고객이 실수로 넘지 않게 하는 장치"로 설계한다 — 이 이상(난독화·원격 검증)은 폐쇄망 고객 마찰만 키운다.

### 3.7 판매자용 발급 도구 (비공개 리포 — 요구사항만)

- 키 쌍 생성(`kid` 지정), **개인키는 오프라인 보관**(리포·CI 비밀에 두지 않음, 암호로 보호된 파일 + 백업 2부).
- 발급: 대화식/인자식 CLI — 고객·제품·좌석·기간 입력 → 파일 출력 + 발급 원장(CSV/JSON, 비공개 리포 또는 로컬)에 기록.
- 검증·해독: 고객이 보낸 키·사용량 보고서를 읽어 true-up 계산(`peakActive - seats`).
- 평가판 키 일괄 발급(30일).
- 폐기 목록은 두지 않는다(오프라인에서 전달 수단이 없음) — 짧은 구독 기간 + 갱신 파일로 대신.
- 위치: 비공개 리포 `license-tools`(가칭). 검증 코드는 공개 코어와 **같은 라이브러리**를 써서 형식 드리프트를 막는다.

---

## 4. 오픈코어 리포 구조

### 4.1 원칙

1. 공개 코어는 **엔터프라이즈 모듈 없이 완전하게 빌드·동작**한다(Community = 진짜 제품).
2. 비공개 코드는 공개 코드를 **고치지 않고 붙는다**(확장점·플러그인). 공개 리포에 `if (enterprise)` 분기·비공개 패키지 import를 두지 않는다.
3. 이미 MIT로 나간 코드는 그대로 MIT. 엔터프라이즈 기능은 **앞으로 비공개에서만** 개발한다.
4. 확장점 자체(인터페이스·기본 구현·라이선스 검증 라이브러리·라이선스 화면)는 공개다 — GitLab도 CE 쪽에 EE 훅 지점이 있다.

### 4.2 백엔드 — 비공개 리포 + Spring 자동구성 + SPI

- **비공개 리포 1개**: `platform-enterprise`(가칭) — gradle 멀티모듈. 서비스별 jar: `enterprise-org`(SCIM·LDAP 그룹 동기화·MFA 정책·보존/파기), `enterprise-audit`(내보내기·장기 보존 — org·wiki·alm 공용), `enterprise-wiki`, `enterprise-alm`. 서비스 리포마다 `*-enterprise`를 만들면 리포가 2배가 되어 버전 정합이 깨진다 → 하나로. (agent-service는 리포 전체가 비공개라 그대로 두고 필요하면 여기서 참조)
- **확장점 위치**: 여러 서비스가 쓰는 SPI(라이선스 조회 클라이언트, `LicensedFeature` 판정, 감사 내보내기 인터페이스)는 `common-starter`(공개, 같은 `v*` 태그 발행 — 공용 규약 확정 결정과 정합). 서비스 고유 SPI(예: org의 `DirectoryProvisioner`, `MemberRetentionPolicy`)는 그 서비스 리포에.
- **기본 구현**: 공개 쪽은 `@ConditionalOnMissingBean` 기본 빈(없음/수동). 엔터프라이즈 jar는 Spring Boot 자동구성 등록(`AutoConfiguration.imports`)으로 빈을 덮는다.
- **런타임 게이트**: 키는 재기동 없이 바뀌므로 "빈을 올릴지"는 jar 존재로, "기능을 열지"는 **호출 시점 라이선스 판정**으로(시작 시 조건부 빈으로 끄면 키 교체에 재기동이 필요해짐). 잠긴 기능은 `403 {"error":"license_required"}` — common-starter `{"error": …}` 계약 재사용, `product_not_installed`와 같은 코드형 메시지.
- **DB 마이그레이션**: 엔터프라이즈 테이블은 서비스 기본 스키마와 **다른 Flyway 위치·이력 테이블**로(공개 판 V 번호와 충돌 방지, 엔터프라이즈 jar를 빼도 공개 스키마는 무결). 구체 방식은 백엔드 설계 — ⚠️ 계약 결정 대기.

### 4.3 이미지

| 이미지 | 내용 | 레지스트리 | 대상 |
|---|---|---|---|
| 공개 `ghcr.io/chanho4702/<svc>:<ver>` | 지금과 같음 | GHCR public | Community |
| 엔터프라이즈 `ghcr.io/chanho4702/<svc>-ee:<ver>` | 공개 이미지 `FROM` + 엔터프라이즈 jar 레이어(확장 경로를 클래스패스에 추가) | **GHCR private** | Standard·Enterprise |

- 엔터프라이즈 이미지가 필요한 서비스는 엔터프라이즈 jar가 붙는 서비스만(org·wiki·alm·auth 등). 나머지는 공개 이미지 그대로.
- 배포: 고객별 읽기 전용 토큰으로 pull, **폐쇄망은 `docker save` 묶음**(tar + 체크섬)으로 전달.
- compose 스위치: 확정 결정 "설치 옵션은 모드 스위치 하나로"를 따라 `PLATFORM_EDITION=community|enterprise`(이미지 접미사만 파생) 하나. 에디션 **기능**은 키가 정하고, 이 스위치는 "어떤 이미지를 받나"만 정한다. `PLATFORM_PRODUCTS`(관리 콘솔 §7.2)와 같은 파생 스크립트에서 함께 계산.
- CI: 공개 리포 CI는 지금 그대로. 비공개 리포 CI가 공개 이미지 태그를 받아 `-ee`를 만든다(공개 버전과 같은 버전 문자열 — `-PappVersion` 스탬프 정합).

### 4.4 프론트

- 엔터프라이즈 화면(SSO 마법사·SCIM 토큰·보존 정책·감사 내보내기)은 **비공개 npm 패키지** `@chanho/console-enterprise`(GitHub Packages private).
- 공개 myFront 콘솔은 **확장 슬롯**(라우트·메뉴·카드를 등록하는 얇은 레지스트리)만 갖고, 공개 빌드에서는 빈 구현(Vite alias로 스텁)으로 빌드된다.
- 산출물 2벌: 공개 dist(Community) / 엔터프라이즈 dist(비공개 CI가 패키지 포함해 빌드). 엔터프라이즈 화면은 지연 청크라 첫 화면 성능 영향 없음(LCP 2.5s 이하 관리 콘솔 AC 유지).
- 런타임 원격 모듈(모듈 페더레이션)은 쓰지 않는다 — 폐쇄망·캐시·버전 정합 비용 대비 이득 없음.
- 엔터프라이즈 메뉴는 `features.license`가 해당 에디션일 때만 그린다(키 없으면 엔터프라이즈 dist여도 메뉴 숨김 + "Enterprise 기능" 안내 카드 — L-D06과 함께 판단).

### 4.5 이미 공개된 MIT 코드

- MIT는 회수 불가 — 이미 받은 사람은 영구히 쓸 수 있다. 우리는 **공개 코드에서 기능을 빼지 않는다**(빼면 포크만 늘고 신뢰를 잃는다).
- 엔터프라이즈 후보 중 **이미 MIT로 존재하는 것**: 감사 조회 피드(org·wiki·alm), 이관 도구(migration-service), ALM 자동화, 위키 페이지 제한·공동 편집, 백업 스크립트(단 infra-settings는 비공개 — §4.6). → 전부 Community 유지, 유료 차별은 그 위의 **신규** 기능으로.
- agent-service: 리포는 비공개지만 LICENSE가 MIT. 작성자 단독 저작이면 재라이선스 가능 — 단 과거 공개 배포물(GHCR 이미지가 public이었는지)은 그 버전이 MIT로 나간 것. ⚠️ 확인필요 L-D08.

### 4.6 라이선스 문서 체계

| 위치 | 라이선스 |
|---|---|
| 공개 리포 | `LICENSE` = MIT(현행 유지). README에 "이 리포는 Community(MIT). 엔터프라이즈 기능은 별도 상용 라이선스" 한 단락 + 에디션 비교 링크 |
| 비공개 리포(`platform-enterprise`·`license-tools`·agent-service) | `LICENSE` = 상용(All rights reserved, EULA 참조). agent-service는 L-D08 결과에 따라 MIT 파일 교체 |
| 엔터프라이즈 이미지 | OCI 라벨 `org.opencontainers.image.licenses`에 상용 표기, 이미지 안 `/licenses/EULA.txt` + 서드파티 `NOTICES` |
| 고객 계약 | EULA(설치 수·좌석·감사 조항·사용량 보고 의무·지원 범위). **법률 검토 필요**(이 문서 범위 밖) |
| infra-settings(설치 묶음, 현재 비공개) | L-D09: Community 사용자가 설치할 수 있으려면 compose·스크립트 공개판이 필요하다. 지금은 공개 리포만으로는 설치가 안 된다 — "Community = 진짜 제품" 원칙과 어긋남 |

### 4.7 기여 정책 (CLA)

- MIT로 들어온 외부 기여는 MIT가 허용하는 범위에서 비공개 엔터프라이즈 코드에도 쓸 수 있다 → **CLA는 필수 아님**.
- 권장: **DCO**(`Signed-off-by`) + `CONTRIBUTING.md`에 "기여는 MIT로 받는다, 엔터프라이즈 디렉터리·리포에는 외부 기여를 받지 않는다". 공개 리포 전체에 `CONTRIBUTING`이 지금 없음(실측).
- CLA가 필요해지는 경우: 공개 코어 자체를 나중에 다른 라이선스(AGPL·BSL 등)로 바꿀 가능성을 열어 두려 할 때. 사용자 결정(MIT 유지)과 맞지 않으므로 지금은 불필요 — L-D12 옆에 메모.

---

## 5. 웨이브

크기: S(1~2일) / M(3~5일) / L(1~2주). 우선순위: P0=Must, P1=Should, P2=Could.

### 웨이브 요약

| 웨이브 | 이름 | 범위 | 크기 | 선행 의존 | 우선 |
|---|---|---|---|---|---|
| **L0** | 계정 집계·라이선스 검증 코어 + 콘솔 라이선스 화면 | 공개: common-starter(검증 라이브러리·공개키·SPI 골격), org(저장·상태·좌석 검사·최대치·사용량 보고·gRPC), proto(라이선스 조회 — main 발행), gateway(features `license` 요약), myFront(시스템 > 라이선스·배너), 비공개: `license-tools` 최소판(키 생성·발급·검증) | L | 백엔드는 **C0과 병행 가능**. 콘솔 화면은 **C0(콘솔 셸) 후**. features 확장은 **C1(B1 `products`)과 같은 계약 회차**로 묶어 wiki-front 계약을 한 번만 바꾼다 | P0 |
| **L1** | 엔터프라이즈 모듈 분리 골격 | 비공개 `platform-enterprise` 리포·CI, `-ee` 이미지 빌드, GHCR private, `PLATFORM_EDITION` 파생, myFront 확장 슬롯 + 비공개 프론트 패키지 골격, 공개 리포 README·CONTRIBUTING(DCO), 비공개 LICENSE/EULA 틀 | L | L0. **C1(compose 프로필·`products-up.ps1`) 머지 후** — 같은 파생 스크립트를 쓰고 compose를 같이 만진다(배포 겹침 금지 10-18 교훈, SeaweedFS 교체와도 순서) | P0 |
| **L2a** | 첫 엔터프라이즈 기능: 감사 내보내기 | `enterprise-audit` — 통합 감사 피드(C2 B13) 위에 CSV/JSON 내보내기·기간 상한·내보내기 자체의 감사 기록 | M | L1, 관리 콘솔 C2(감사 통합). C4-3을 이걸로 대체(L-D06) | P1 |
| **L2b** | 첫 엔터프라이즈 기능: SSO/LDAP 설정 마법사 | `enterprise-org`+auth 브리지 — LDAP/SAML 연결을 KC Admin API로 설정·연결 시험, 런북(설정 가이드)은 **공개**(KC 직접 설정법 — 커뮤니티 신뢰) | M | L1, 관리 콘솔 C3(KC 서비스 계정 읽기)·D-09(쓰기 권한 판단 — manage-realm 위험이 같음) | P1 |
| L2c | LDAP 그룹 → org 팀 동기화 | `enterprise-org` | M | L2b | P2 |
| L2d | SCIM 2.0 | `enterprise-org`(org가 SCIM 서버) | L | L1. 구성원 상태 정본=org와 정합 검토 | P2 |
| L2e | 보존 정책·개인정보 파기 자동화 | `enterprise-org`·`enterprise-wiki`·`enterprise-alm` + **공개 수동 파기 런북**(무료) | L | L1, 법무 확인 | P2 |
| (L3) | 제품별 좌석(제품 접근 그룹) | org 권한 모델·proto·위키/ALM 게이트 | L | L-D04 | 결정 후 |

### L0 — 계정 집계·라이선스 검증 코어

- **L0-1 키 없는 설치는 그대로**
  - Given 라이선스 파일을 올린 적 없는 설치 When 기존 스모크·E2E를 돌리면 Then 전부 통과하고, 콘솔 시스템 > 라이선스에 "Community(MIT) — 라이선스 없음"과 활성 사람 수가 보인다.
  - Given 키 없는 설치 When 활성 사람 수가 몇이든 초대를 소진하면 Then 좌석 검사로 막히지 않는다(L-D02가 "상한 없음"일 때. "상한 N"이면 그 값으로 AC 교체).
- **L0-2 키 설치·교체**
  - Given 판매자 도구로 발급한 위키 Enterprise 50석 파일 When 관리자가 콘솔에 붙여넣고 확인하면 Then 재기동 없이 에디션·좌석·만료가 표시되고 교체 이력이 남는다.
  - Given 같은 파일의 payload 1바이트를 바꾼 파일 When 올리면 Then "서명이 맞지 않습니다"로 거부되고 기존 키가 유지된다.
  - Given `agent` 애드온만 있고 `alm`이 없는 파일 When 올리면 Then "에이전트는 ALM 라이선스가 필요합니다"로 거부된다.
- **L0-3 집계 규칙**
  - Given ACTIVE 사람 10·PENDING 3·SUSPENDED 1·DEACTIVATED 2·에이전트 5 When 라이선스 화면을 열면 Then 사용 좌석은 10이다.
- **L0-4 초과 단계**
  - Given 10석 키·활성 10 When 승인 2건을 하면 Then 둘 다 성공하고(여유 구간 최소 +2) "여유 구간" 배너가 보인다.
  - Given 유예 30일이 지난 초과 상태 When 관리자가 승인·정지 해제를 하거나 사용자가 초대를 소진하면 Then `license_seat_limit`로 실패하고 그 사람은 PENDING에 남아 안내를 보며, **기존 활성 사용자는 모두 평소대로 로그인·편집한다**.
  - Given 같은 상태 When 동시에 승인 요청 5건이 들어오면 Then 허용치를 1명도 넘겨 활성화되지 않는다.
- **L0-5 만료·시계**
  - Given 만료 + 유예 종료 When 사용자가 로그인·문서 편집을 하면 Then 정상 동작하고, 관리자 화면에 "만료 — 갱신 필요"가 보인다.
  - Given 서버 시계를 3일 되돌림 When 라이선스 화면을 열면 Then "시스템 시계가 되돌아갔습니다" 경고가 보이고 남은 일수가 늘어나지 않는다.
- **L0-6 폐쇄망·사용량 보고**
  - Given 외부 통신 차단 When 키 설치·검증·사용량 보고서 내려받기를 하면 Then 전부 성공하고, 보고서에 라이선스 기간 중 최대 활성 수가 있다.
- **L0-7 첫 관리자 예외**
  - Given 좌석 상한에 걸린 상태의 새 설치 When 부트스트랩 관리자로 첫 로그인하면 Then 활성화된다(설치가 막히지 않는다).

### L1 — 엔터프라이즈 모듈 분리 골격

- **L1-1 공개 빌드 독립**
  - Given 비공개 패키지 접근 권한이 없는 환경 When 공개 리포 전부를 빌드하면 Then 성공하고 엔터프라이즈 화면·API가 산출물에 없다.
- **L1-2 엔터프라이즈 이미지**
  - Given `PLATFORM_EDITION=enterprise` + Enterprise 키 When 기동하면 Then `-ee` 이미지로 뜨고 콘솔에 엔터프라이즈 메뉴(빈 자리라도)가 보인다.
  - Given `-ee` 이미지 + **키 없음** When 기동하면 Then Community와 똑같이 동작하고 엔터프라이즈 API는 `license_required`다.
- **L1-3 위조 응답 방어**
  - Given org가 Enterprise라고 응답하도록 고친 개발 빌드 + 키 없음 When 엔터프라이즈 API를 부르면 Then 엔터프라이즈 모듈이 서명 원문 재검증에 실패해 `license_required`다.
- **L1-4 폐쇄망 반입**
  - Given `docker save` 묶음 When 인터넷 없는 머신에서 설치 스크립트로 적재·기동하면 Then 스모크가 통과한다.

### L2a — 감사 내보내기

- Given Enterprise(또는 Standard, L-D06) 키 When 관리자가 감사 로그에서 기간 30일·출처 위키+org를 골라 CSV로 내보내면 Then 화면 피드와 같은 건수·순서의 파일을 받고, 내보내기 행위가 감사에 남는다.
- Given Community When 같은 버튼 자리를 보면 Then 버튼 대신 "Enterprise 기능" 안내가 보이고 API 직접 호출은 `license_required`다.

### L2b — SSO/LDAP 설정 마법사

- Given Enterprise 키 When 관리자가 LDAP 주소·바인드 정보를 넣고 "연결 시험"을 누르면 Then 성공/실패 사유가 보이고, 저장 시 KC에 사용자 페더레이션이 생기며 변경이 감사에 남는다.
- Given Community When 공개 문서의 "Keycloak에서 LDAP 직접 연결" 런북을 따르면 Then 같은 로그인이 된다(무료 경로를 막지 않는다는 AC).

---

## 6. 결정 필요 (사용자에게)

| id | 질문 | 후보·권장 | 막는 웨이브 |
|---|---|---|---|
| L-D01 | 에디션 이름·단 수 | 후보: Community / Standard / Enterprise (또는 Free / Team / Enterprise). 사업 결정 | L0(표시 문자열만) |
| L-D02 | **무료판 계정 상한** | (A, 권장) 상한 없음 — 차별은 기능·지원(GitLab CE·Plane CE형). MIT 코드의 상한은 한 줄 패치로 사라져 신뢰만 깎는다. (B) 키 없는 설치 상한 N(후보 10 / 25) — "작은 팀 무료, 커지면 유료"가 분명해짐(Mattermost 무료 등급형). B면 값 결정 | L0 |
| L-D03 | 에이전트 계정 집계·애드온 단위 | 사람 좌석에서 **제외**(권장). 애드온 단위: 페르소나 수 구간 vs ALM 좌석 연동 | L0 |
| L-D04 | 제품별 좌석 | L0은 플랫폼 전체 1카운트(최소 좌석 적용). 제품 접근 그룹(L3)을 만들지·언제 | L3 |
| L-D05 | MFA 강제를 무료에 둘지 | 기본 OTP 켜기는 무료(권장), 조건부·그룹별 강제만 Enterprise | L2 |
| L-D06 | 감사 내보내기의 에디션 | Standard부터(권장) vs Enterprise만. 관리 콘솔 C4-3(공개 코어로 잡힘)을 비공개 L2a로 옮기는 것 포함 | L2a, 관리 콘솔 C4 |
| L-D07 | 게시판 에디션 | Community/Standard 2단(엔터프라이즈 기능 없음) 권장 | — |
| L-D08 | agent-service 라이선스 | 비공개 상용으로 교체 권장. ⚠️ 확인필요: GHCR agent-service 이미지가 과거 public이었는지(그 버전은 MIT로 나간 것) | L1 |
| L-D09 | 설치 묶음(infra-settings) 공개 | Community 설치용 **공개 설치 리포**(compose·스크립트·INSTALL만, 운영 비밀·우리 배포 워크플로 제외)를 새로 낼지. 안 내면 "Community = 진짜 제품"이 아님 | L1 |
| L-D10 | 초과·만료 기본값 | 여유 10%(최소 +2) / 유예 30일 / 만료 유예 30일 권장. 키 파일로 덮어쓰기 허용 | L0 |
| L-D11 | 키를 설치 id에 묶을지 | 기본 안 묶음 권장(DR·재설치 마찰). 대형 고객만 선택 | L0 |
| L-D12 | 이 기획 문서의 공개 | 보관함 리포가 PUBLIC — 에디션 전략·우회 한계 서술이 공개된다. 그대로 둘지, 사업 문서를 비공개 위치로 옮길지. (CLA는 MIT 유지 결정상 불필요 — DCO로) | — |

가격 구간은 사업 결정이라 후보만: 좌석 구간 **25 / 50 / 100 / 250 / 500 / 1,000 / 무제한**(Atlassian DC식 구간 판매 — 소규모 온프렘 타깃에 맞춰 아래쪽을 촘촘히), Plane처럼 최소 구매 좌석(예: 10) 둘지.

⚠️ 확인필요(구현 착수 시 첫 작업): 다섯 활성화 지점 외에 ACTIVE를 만드는 경로가 있는지(LEGACY 백필·`member-row-backfill` 런북 경로 포함), 동시 승인 직렬화 방식, 엔터프라이즈 Flyway 분리 방식, `-ee` 이미지에서 확장 jar 클래스패스 주입 방식(현 Dockerfile 레이어 구조), GHCR 공개/비공개 패키지 현황(agent-service 포함), 메일 모드 없는 설치의 만료 알림 대체.

---

## 7. 영향 리포·핸드오프

| 리포 | 영향 | 롤 |
|---|---|---|
| platform-backend(`common-starter`) | 라이선스 검증 라이브러리·공개키 내장·`LicensedFeature` SPI·`license_required` 오류 | 백엔드 |
| platform-backend(`common-proto`) | 라이선스 조회 RPC — main 먼저 발행(0.18.0 후보), wiki·alm·board가 같은 발행본 | 백엔드(`protobuf-grpc-api-review`) |
| platform-backend(org-service) | 라이선스 저장·상태·좌석 검사(활성화 5지점)·최대치·사용량 보고·관리 API·gRPC | 백엔드 |
| gateway-server | `features.license` 요약(org 출처, 60초 캐시) — C1 `products`와 같은 회차 | 백엔드 |
| myFront | 시스템 > 라이선스 화면·좌석/만료 배너·확장 슬롯 | 프론트·디자이너 |
| wiki-front / alm-front | `features.license` 읽기(엔터프라이즈 메뉴 표시) — L2 이후 | 프론트 |
| infra-settings | `PLATFORM_EDITION` 파생, `-ee` 이미지 배선, 폐쇄망 묶음 스크립트, INSTALL 에디션 절 (+ 루트 `CLAUDE.md`·`AGENTS.md` 확정 결정에 "오픈코어 경계·라이선스 검증 위치=org" 추가 시 함께 갱신) | 운영 |
| 신규 비공개 `platform-enterprise` | 엔터프라이즈 jar·`-ee` 이미지 CI | 백엔드·운영 |
| 신규 비공개 `license-tools` | 키 생성·발급·원장·true-up | 백엔드 |
| 신규 비공개 `@chanho/console-enterprise` | 엔터프라이즈 화면 | 프론트 |
| 공개 리포 전반 | README 에디션 단락·`CONTRIBUTING.md`(DCO) | 운영 |

- **→ 디자이너**: §3.4 화면 요소가 입력. 참고 캡처(GitLab Subscription·Atlassian DC Versions & licenses) ⚠️ 아직 없음 → `assets/2026-10-24-licensing/`에 받아 인용.
- **→ 백엔드**: §3.2 필드·§2.3 검사 지점·§2.4 오류 코드는 제안 — 확정은 `platform-backend` 계약 절차. 계약 결정 대기: 라이선스 관리 API shape, gRPC 메시지, 동시 활성화 직렬화, 엔터프라이즈 Flyway 분리.
- **→ 운영**: L1은 관리 콘솔 C1(compose 프로필·파생 스크립트) 머지 후. 배포 겹침 금지.
- **→ 리뷰**: §5 AC가 통합 테스트 기대치. 특히 "초과·만료에도 기존 사용자 로그인·편집 정상", "공개 빌드에 엔터프라이즈 산출물 0", "위조 org 응답에 엔터프라이즈 모듈이 속지 않음".
- **관리 콘솔 기획과의 정합**: [[2026-10-24-admin-console]] D-12는 이 문서로 닫힘(서명 라이선스 파일 + 오픈코어). 그 문서 §0.4 제외 항목("라이선스 키 검증은 D-12 전까지 만들지 않는다")과 §7.5·C4-3에 이 문서 포인터를 다는 갱신이 필요하다(이번 산출 범위 밖 — 코디네이터 판단).

## 출처

- GitLab — [Manage users and seats](https://docs.gitlab.com/subscriptions/gitlab_com), [Self-managed subscription(16.2 아카이브)](https://archives.docs.gitlab.com/16.2/ee/subscriptions/self_managed), [핸드북 True-ups](https://handbook.gitlab.com/handbook/business-technology/enterprise-applications/quote-to-cash/troubleshooting), [Stewardship(ee 디렉터리 분리 원칙)](https://handbook.gitlab.com/handbook/company/stewardship/), [포럼: 키 없으면 CE처럼 동작](https://forum.gitlab.com/t/is-this-product-open-source-no-charge-i-host-from-home/32225)
- Mattermost — [Editions and Offerings](https://docs.mattermost.com/product-overview/editions-and-offerings.html)
- Atlassian — [Jira 라이선스 한도 헬스 체크(읽기 전용 언급)](https://ja.confluence.atlassian.com/jirakb/health-check-jira-license-limit-1402415831.html), [CONFSERVER-66310(초과 시 전체 읽기 전용)](https://jira.atlassian.com/browse/CONFSERVER-66310), [커뮤니티: 한도 도달로 전원 잠김 사례](https://community.atlassian.com/forums/Enterprise-articles/The-day-software-development-came-to-a-standstill-at-a-major/ba-p/2847230)
- Plane — [Editions and versions](https://developers.plane.so/self-hosting/editions-and-versions), [Activate Pro and Business](https://developers.plane.so/self-hosting/manage/manage-licenses/activate-pro-and-business), [셀프호스트 최소 좌석 공지](https://forum.plane.so/t/new-seat-minimums-on-self-hosted-commercial-and-air-gapped-starting-april-24/96)
- Outline — [opentechhub 요약(2차)](https://www.opentechhub.io/outline/), [Contabo 비교(2차)](https://contabo.com/blog/de/docmost-vs-outline-vs-notion-welches-wiki-selbst-hosten/)
