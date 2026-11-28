---
tags: [msa-template, plan, alm]
date: 2026-10-24
상태: 기획 초안 — 웨이브 A~D 구현 대기, 결정 필요 10건(§7)
---

# ALM 지라 동등성 + Linear 상호작용 (2026-10-24)

사용자 지시(원문): "alm 프로젝트 상세 매뉴들도 조금 약해 기능적 및 uiux 적으로도 … alm도 결국 지라를 많이 카피는 해야겟다 ui ux나 기능으로나 워크플로 기능도 강화 할필요는 있겠어". 추가 지시: "https://linear.app/ 의 장(점)도 최대한 카피해줘".

**방향 한 줄**: 데이터 구조(워크플로·스킴·권한·필드 구성)는 **지라**를 따르고, 조작감(키보드·즉시 반응·미리보기·다중 선택·보기 옵션)은 **Linear** 수준으로 끌어올린다. Linear의 브랜드·로고·일러스트·문구는 복제하지 않는다(상표·트레이드 드레스). 가져오는 것은 상호작용 패턴뿐이다.

관련: [[2026-10-18-feature-gaps]](F-08~F-14 ALM 항목 — 웹 링크·첨부 미리보기·스프린트 삭제·복제·필터 공유·단축키·열 표시는 끝났다), alm-front `docs/roadmap/2026-08-28-jira-parity-requirements.md`(지라 코어 갭 인벤토리, 이 문서가 그 §5.2·§5.1의 후속).

## 0. 문제 정의와 기준

- **문제**: 프로젝트 상세(요약·보드·백로그·이슈·이슈 상세)가 "있기는 한데 약하다". 원인은 두 가지다.
  1. **워크플로가 껍데기만 지라다.** 전환 규칙(from→to)은 저장되고 강제되지만 화면은 전환을 보여 주지 않는다. 상태 드롭다운에 모든 상태가 다 나오고, 고르면 서버가 거부한다. 조건·검증·후처리·전환 화면이 없다. 이슈 타입별 워크플로도 없다.
  2. **조작이 느리고 손이 많이 간다.** 보드 이동은 서버 왕복 뒤 전체를 다시 읽는다. 우클릭 메뉴, 명령 팔레트, 미리보기, 보드·백로그 다중 선택이 없다.
- **대상 사용자**: 팀원(보드·이슈 처리), 스크럼 마스터·PM(백로그·스프린트), 프로젝트 관리자(워크플로 구성), 지라에서 넘어온 온프렘 사용자.
- **완료 기준**(실사용 지표가 없으므로): 항목마다 AC가 실스택(dev `:18000`)과 목업 양쪽에서 끝까지 동작한다. 상호작용 항목은 아래 수치를 AC에 쓴다(근거: `core-web-vitals`의 INP "좋음" 200ms 기준).
  - 보드 드래그, 상태 변경, 단축키 속성 변경: **입력 후 다음 화면 갱신까지 200ms 이하(INP 좋음)**. 서버 응답을 기다리지 않는다(낙관적 반영).
  - 명령 팔레트 열기, 미리보기 열기: 키를 누르고 **100ms 안에** 보인다(로컬 데이터만 쓴다).
- **우선순위 표기**: P0 = Must(이번 세션), P1 = Should(이번 세션, S/M 크기), P2 = Could(다음 이후), W = Won't(이번엔 안 함). 실사용 데이터가 없어 RICE 점수는 매기지 않는다.

### 근거 출처와 한계

- **지라 실사이트**(tom-chkim-dev, cloudId `119d766c-…`, Atlassian Rovo MCP, **읽기만**): 이번에는 접근이 됐다(10-18에는 미승인).
  - 프로젝트 13개: software classic 9 · next-gen 1 · service_desk 2 · product_discovery 1. 기준 프로젝트는 classic `ARS`(Task·Sub-task·Story·Bug·Epic).
  - `ARS` 워크플로: 상태 4개(Backlog·Selected for Development → 분류 To Do / In Progress → In Progress / Done → Done). `getTransitionsForJiraIssue`(ARS-12, ARS-5) 결과 **전환 4개가 전부 `isGlobal: true`, `hasScreen: false`, `isConditional: false`**, 전환 이름은 대상 상태 이름과 같다. 즉 기본 "소프트웨어 단순 워크플로"는 **모든 상태 ↔ 모든 상태 전역 전환**이고, 해결(resolution)은 Done 진입 때 자동으로 `Done`이 붙는다(ARS-1·2·6~11은 Done + resolution Done, Done이 아닌 이슈는 resolution null).
  - Story 생성 필드 16개(`getJiraIssueTypeMetaWithFields`): Summary·Issue Type·Project·Reporter(필수) + Assignee·Attachment·Components·Team·**Start date**·Description·Due date·Fix versions(복수, add/remove)·Linked Issues·Labels·Parent·Priority(기본 Medium). Story points(`customfield_10016`)는 생성 화면에 없고 이슈에 null.
  - 이슈 응답에 `watches{watchCount,isWatching}`·`votes{votes,hasVoted}`가 기본으로 붙는다.
  - 링크 타입 13개(Blocks·Cloners·Duplicate·Relates·Problem/Incident + Teamboard 의존 4종 + Polaris·Discovery). 우리 기본 5종과 핵심은 같다.
  - ⚠️ 확인필요: MCP는 워크플로 편집기(조건·검증·후처리)·보드 설정(열 매핑)·자동화 규칙을 읽는 도구가 없다. 이 부분은 **지라 클라우드 공식 기능 이름 지식**으로 대체했다(Workflow editor: statuses·transitions·conditions·validators·post functions·transition screens·resolution·workflow schemes per issue type; Board: column↔status 매핑·WIP·swimlane·quick filters; Automation rules).
- **Linear**(공개 문서, WebFetch/WebSearch로 읽기만): Display options, Triage, Cycles, Concepts, Select issues, Board layout, Inbox, Filters, Creating issues, Peek(검색 결과 요약). `linear.app/docs/keyboard-shortcuts`·`configuring-workflows`는 404였다 — 단축키 세부는 select-issues·board-layout·inbox 문서에 나온 키만 근거로 쓴다. `/method`는 본문이 안 읽혔다(목차만) — 철학 인용은 하지 않는다.
- **우리 코드**: 각 리포 `main` 체크아웃 기준(2026-10-24). alm-backend 마지막 마이그레이션 **V28**(`V28__saved_filter_shared.sql`) → **다음 번호 V29**.
- **동시 작업**: alm-front에서 UI 담당이 레이아웃·잘림·드롭다운(스타일 범위)을 고치는 중이다. 이 문서는 **기능·워크플로·상호작용**만 다루고, 순수 스타일 결함은 넣지 않았다.
- **확정 사항과의 정합**(어기는 제안 없음): 설정 전용 페이지, 상태 카테고리 추가·삭제 가능하나 **kind(new/active/complete) 고정**, 상태·타입 레지스트리, dagre 워크플로 캔버스, SVAR 간트(open 플래그 금지), 서버 V11 저장·규칙 강제, 이슈·프로젝트 키 불변, `expectedVersion` 낙관적 락, 이벤트는 Redis Streams(아웃박스 V26), 권한은 org-service `PROJECT` gRPC, UI는 100% `@chanho/react`, 값은 아이콘+텍스트.

---

## 1. 결함 하나 먼저 — 서버에 "해결 자동 규칙"이 없다 (P0)

이 기획 중 코드를 읽다 발견했다. 실스택 재현은 아직 안 했다(⚠️ 확인필요: dev `:18000`에서 보드로 Done에 끌어 놓은 뒤 `GET /api/alm/issues/{id}`의 `resolution`이 null인지 확인).

- **목업**은 완료 의미(kind=complete) 진입 시 해결을 `done`으로 채우고, 이탈 시 비운다 — `alm-front/src/features/alm/store/mock/rules.ts:212` `applyResolutionRule`, `mock/db.ts:420`.
- **서버**는 그 규칙이 없다. `Issue.applyResolution`(`alm-backend/.../domain/Issue.java:244`)은 받은 값을 그대로 넣을 뿐이고, 보드 이동 `Issue.moveTo`(`Issue.java:259`)는 상태와 순서만 바꾼다. `IssueService.update`(`IssueService.java:185`)도 요청 값을 그대로 쓴다. 서버 코드에 "완료된 이슈에만 해결" 같은 검사가 없다(grep 0건).
- **REST 어댑터**는 "기본값·해제 규칙은 프론트 몫"이라고 적고 값만 옮긴다(`store/api/issues.ts:282`). 그런데 프론트 어디에서도 규칙을 적용하지 않는다. 상세 모달은 해결이 비어 있으면 화면에만 "완료"로 보여 준다(`IssueDetailModal.tsx:1139` `issue.resolution ?? "done"`).
- **영향**: 프로덕션(REST)에서 보드로 완료시킨 이슈는 해결이 비고 `resolved_at`(V23)도 안 찍힌다. AQL `resolved >= -7d`, "해결일로 거슬러 찾기"(ALM 특색), 릴리스·스프린트 리포트의 완료 판정이 해결을 보는 곳이면 어긋난다. 반대로 완료에서 되돌린 이슈는 해결이 남는다.
- **처리**: 웨이브 A의 A1(서버가 규칙의 정본) + V29 백필(결정 필요 §7-6).

---

## 2. 프로젝트 상세 메뉴 대조표

지라 클라우드 소프트웨어 프로젝트 내비게이션 기준. 우리 뷰 탭은 `alm-front/src/features/alm/components/ProjectLayout.tsx:26-33`(요약·리포트·릴리스·타임라인·보드·백로그·이슈·보관함) + 헤더 바로 가기(`:102`) + 설정(사이드바 ⋯, `SettingsSideNav.tsx:16-26`).

크기: S(하루 안) · M(2~3일) · L(그 이상)

| 지라 메뉴 | 우리 대응 화면 | 기능 공백 | UI 공백 | 크기 | P |
|---|---|---|---|---|---|
| Summary | 요약 `DashboardPage` | 지표·분포·작업량·마감·최근은 있다. "누가 무엇을 바꿨나" 활동 피드가 이슈 단위뿐 | 카드 클릭 → 필터된 이슈 목록 이동이 일부만 | S | P2 |
| Timeline | 타임라인 `TimelinePage`(SVAR) | **시작일 필드가 없다** — 막대 시작이 생성일 기반이라 계획을 못 그린다. 막대 드래그로 일정 변경 없음(읽기 전용) | 행에서 바로 만들기·하위 펼치기 | M | P1(시작일) / P2(드래그) |
| Backlog | 백로그 `BacklogPage` | **에픽·버전 패널 없음**(지라 백로그 좌측 패널로 거르기·배정). 다중 선택·일괄 이동 없음. "맨 위/맨 아래로" 없음 | 우클릭 메뉴, 행 미리보기 | M | P1 |
| Board | 보드 `BoardPage` | **열=상태 1:1**(`store/model/board.ts:8-13`) — 지라는 열 하나에 여러 상태, 미매핑 상태 칸이 있다. 드래그 중 **갈 수 없는 열 표시 없음**(놓은 뒤 서버 거부 토스트, `BoardPage.tsx:225-231`). 플래그 없음. 카드 표시 필드 선택 없음 | 낙관적 이동 없음(성공·실패 모두 재조회, `:232`), 다중 선택, 미리보기 | M | **P0**(전환 표시·낙관적) / P1(열 매핑) |
| Calendar | 없음 | 마감일 기준 월 달력 | 화면 전체 | M | P2 |
| List | 이슈 `IssueListPage` | **셀 인라인 편집 없음**(목록에서 상태·담당자·우선순위 바로 바꾸기). 그룹핑 없음 | 표시 옵션(그룹·정렬·속성) | M | P1 |
| Reports | 리포트 `ReportsPage` | 번다운·스프린트·워크로그 있음. 누적 흐름(CFD)·속도(velocity)·통제 차트 없음 | — | M | P2 |
| Releases | 릴리스 `ReleasesPage` | 있음. 수정 버전이 이슈당 1개(지라는 복수, 실사이트 Fix versions `add/remove`) | — | M | P2 |
| Components | 프로젝트 설정 › 컴포넌트 | 기능은 있다. 지라는 내비게이션에 컴포넌트 목록(이슈 수 포함)을 둔다 | 뷰 쪽 진입점 없음 | S | P2 |
| Issues | 이슈 목록 + 검색 `/search`(AQL) | 저장 필터·공유 있음. "보기"(필터+표시 옵션 묶음) 저장 없음 | — | (List와 병합) | P1 |
| Forms | 없음 | 외부 접수 양식 | — | L | W |
| Pages | 없음(위키는 별도 앱) | 프로젝트↔위키 스페이스 연결 링크 | 탭 하나 | S | P2 |
| Shortcuts | 헤더 바로 가기 `ProjectShortcutsPanel` | 있음 | — | — | — |
| Code / Deployments | 없음 | 개발 도구 연동 | — | L | W(08-28 제외 유지) |
| Archived work items | 보관함 `ArchivePage` | 있음 | — | — | — |
| Project settings › Workflows | 설정 › 워크플로(캔버스) | 조건·검증·후처리·전환 화면·이슈 타입별 워크플로 없음 → §3 | — | L | P0~P1 |
| Project settings › Automation | 없음 | 규칙 엔진 → §3 | — | L | P2 |
| Project settings › Features | 없음 | 백로그·스프린트·타임라인 탭 켜고 끄기(칸반 팀은 백로그 탭 불필요) | 탭 숨김 | S | P2 |
| Project settings › Notifications | 개인 설정 › 알림 설정만 | 프로젝트 단위 알림 스킴(누구에게 어떤 이벤트) | — | M | P2 |

---

## 3. 워크플로 대조표

| 지라 요소 | 우리 현황(근거) | 공백 | 백엔드·마이그레이션 | P |
|---|---|---|---|---|
| 상태 카테고리 | 전역 `StatusCategory`, kind new/active/complete 고정, 사용자 카테고리 추가·삭제 가능(V11 `status_category`) | 없음. Linear의 Canceled는 kind로 넣지 않는다(확정 사항) → 해결 "하지 않음"으로 표현(§7-2) | — | — |
| 상태 | 전역 레지스트리 `StatusDef`(이름 전역 유일, 아이콘 V20) | 없음 | — | — |
| 전환(from→to) | `SettingsBody.Transition(id, name, from, to)`(`SettingsBody.java:34`), 서버 강제 `SchemeService.assertTransitionAllowed`(`SchemeService.java:214-223`) — update(`IssueService.java:197`)·move(`IssueRankService.java:54`) 두 경로 | **화면이 전환을 안 쓴다.** 상세 상태 Select가 모든 상태를 나열(`IssueDetailModal.tsx:1118-1131`), 거부는 저장 뒤 오류. 전환 **이름**이 화면 어디에도 안 나온다 | 서버: 이슈별 가용 전환 조회 `GET /api/alm/issues/{id}/transitions`(조건까지 평가한 결과). 마이그레이션 없음 | **P0** |
| 전역 전환("All statuses") | `from: []` 지원, 캔버스 가상 노드 `WORKFLOW_ANY_NODE` | 없음. 지라 기본 워크플로가 전부 전역 전환이다(실사이트 확인) — 우리 기본값(전환 목록 비면 전부 허용)과 같은 의미 | — | — |
| 조건(Conditions) | 없음 | 전환을 **누가** 할 수 있나: "담당자만", "프로젝트 역할(관리자/편집자)", "하위 이슈가 모두 완료일 때" | 서버: `Transition`에 `conditions[]` 추가(JSON TEXT 본문이라 **마이그레이션 없음**), 평가는 org-service 역할 gRPC 재사용 | P1 |
| 검증(Validators) | 생성 시 필수 필드만(`assertRequiredFields`) | 전환 시 "이 필드가 채워져 있어야 한다"(예: 완료 전 담당자·수정 버전) | 서버: `Transition.validators[]`(필드 id 목록), 문구는 기존 `requiredMessage` 재사용. 마이그레이션 없음 | P1 |
| 후처리(Post functions) | 없음(해결 규칙조차 서버에 없음, §1) | 고정 후처리: 해결 설정/해제(내장, 항상), "담당자를 나로", "담당자 비우기", "코멘트 남기기". 임의 스크립트는 안 함 | 서버: `Transition.postFunctions[]`(열거형 몇 개). 마이그레이션 없음 | P0(해결 내장) / P1(나머지) |
| 전환 화면(Transition screens) | 없음 | 전환할 때 묻는 칸: 해결·코멘트·담당자·수정 버전 중 고른 것. 완료 전환에서 해결을 묻는 것이 핵심 | 서버: `Transition.screenFields[]` + 전환 요청에 그 값 실기. 마이그레이션 없음 | P0(완료 시 해결) / P1(구성 가능) |
| 해결(Resolution) | enum 4종 고정(`IssueResolution.java:4`, V6 CHECK), 해결일 V23 | **서버 자동 규칙 없음(§1)**. 해결 값 레지스트리화(사용자 정의)는 없음 | 서버: 규칙 이관 + **V29 백필**. 레지스트리화는 V6 CHECK 교체가 필요해 별도(P2) | **P0** |
| 이슈 타입별 워크플로 스킴 | 스킴/커스텀 본문 하나 = 워크플로 하나(`SettingsBody.java:16-24`) | 버그와 스토리가 다른 흐름을 못 쓴다 | 서버: 본문에 `workflowsByType`(타입 id → 상태·전환 덮어쓰기, `fieldsByType`과 같은 패턴). JSON이라 **마이그레이션 없음**. 단 보드 열·완료 판정이 상태 합집합을 다뤄야 해 범위가 크다 | P1(L) |
| 보드 열 ↔ 상태 매핑 | 열=상태 1:1, 상태 목록에서 파생(`board.ts:8-13`, 주석 "항상 길이 3"은 낡았다) | 열 하나에 여러 상태, 미매핑 상태 칸, 열 순서·이름은 보드 소유 | 서버: `board.columns_json`(V12, TEXT)에 `statuses[]` — **마이그레이션 없음**, 읽을 때 구 형식 승격 | P1 |
| WIP 제한 | 열별 최대만, 초과 시 강조(이동 허용)(`BoardColumn.tsx:33-34,61`) | 최소 WIP, 스윔레인에서는 표시 생략(`BoardPage.tsx:304`) | 프론트만 | P2 |
| 스윔레인 | none/assignee/epic(`board.ts:6`) | 우선순위·이슈 타입·쿼리 기준 | 프론트(+columns_json 옆 swimlane 값 확장, 마이그레이션 없음) | P2 |
| 퀵 필터 | 텍스트·담당자 아바타 고정(`BoardFilterBar.tsx:11-38`) | 보드별 사용자 정의 퀵 필터(AQL 한 줄) | 서버: board JSON에 `quickFilters[]`, 마이그레이션 없음 | P2 |
| 자동화(Automation rules) | 없음. 이벤트 아웃박스(V26)·Redis Streams는 있다 | 트리거(생성·전환·필드 변경·예약) → 조건 → 동작(필드 설정·전환·코멘트·담당자). 08-28 문서에서 "제외하되 로드맵 유지" | 서버: **V30 `automation_rule`**(웨이브 D 이후). 아웃박스 소비자로 실행 | P2(L) |

---

## 4. 이슈 상세 · 보드 · 백로그 핵심 기능 공백

지라 이슈 뷰 목록 기준. 판정 ✅ 있음 · 🟡 부분 · ❌ 없음.

| 지라 이슈 뷰 기능 | 현황(근거) | 판정 | 처리 |
|---|---|---|---|
| 하위 이슈(child issues) | 상세에 하위 이슈 목록·추가(`IssueDetailModal.tsx:953-959`), 계층 무제한 | ✅ | — |
| 연결된 작업(linked work)·웹 링크 | 링크 레지스트리 V15, 웹 링크 V22 | ✅ | — |
| 활동: 전체/코멘트/기록/워크로그 | 탭 3개: 코멘트(`:1457`)·워크로그(`:1543`)·활동(`:1605`) | 🟡 | **"전체" 탭**(시간순 합본) 없음 — P2 S |
| 관찰자(watchers) | `WatchButton`(`:816`), V9 | ✅ | — |
| 투표(votes) | 없음(실사이트는 모든 이슈에 votes) | ❌ | P2 S(V31) |
| 플래그(flag/장애물) | 없음 | ❌ | **P1 S** — 보드 카드·백로그 행 표시가 핵심. V30 `issue.flagged` |
| 시간 추적 | 예상+기록 2값(ALM 특색) | 🟡 | 유지(특색) |
| 개발 패널 | 없음 | ❌ | W |
| 마감일·스프린트·라벨·컴포넌트·첨부 | 있음 | ✅ | — |
| 시작일(start date) | 없음(실사이트 Story 생성 필드에 있음) | ❌ | **P1 S** — 타임라인 계획의 전제. V30 `issue.start_date` + 필드 구성 14번째 |
| 스토리 포인트·추정 | 미도입(`labels.ts:294`, 08-28 §10-1 정책대기) | ❓ | 결정 필요 §7-1 |
| 환경(environment) | 없음 | ❌ | W(커스텀 필드 없이 설명으로 충분) |
| 수정 버전 | 이슈당 1개 | 🟡 | P2 M(복수화는 마이그레이션 필요) |
| 보고자 변경 | `reporter_id updatable=false`(`Issue.java:65`) | ❌ | P2 S(지라는 바꿀 수 있다) |
| 상태 버튼 = 전환 목록 | 상태 Select에 모든 상태 | 🟡 | **P0**(웨이브 A) |
| 다른 프로젝트로 이동 | 없음 | ❌ | W — 키가 바뀌므로 "키 불변" 원칙과 충돌, 복제(있음)로 대체 |

| 보드 · 백로그 | 현황 | 판정 | 처리 |
|---|---|---|---|
| 드래그 중 갈 수 없는 열 흐림 | 없음 | ❌ | **P0** |
| 낙관적 이동·실패 시 되돌림 | 없음(재조회) | ❌ | **P0** |
| 열에 여러 상태 매핑 | 없음 | ❌ | P1 |
| 열 인라인 생성 | 있음(`BoardColumn.tsx:22-23`), 백로그 하단도 있음 | ✅ | — |
| 카드 표시 필드 | 고정(제목·라벨·타입·키·우선순위·담당자, `IssueCard.tsx`) | 🟡 | P1 — 표시 옵션(D1)에 병합 |
| 백로그 에픽·버전 패널 | 없음 | ❌ | P1 M |
| 보드·백로그 다중 선택·일괄 | 목록에만 있음(`IssueListPage.tsx:115`) | 🟡 | P1(웨이브 B) |
| 우클릭 메뉴(맨 위로·스프린트로·플래그·담당자) | 없음(앱 전체 `onContextMenu` 0건) | ❌ | P1(웨이브 B) |

---

## 5. Linear 장점 대조

상호작용 패턴만 가져온다. "지라 대조 병합"은 §2~§4의 같은 항목과 하나로 묶었다는 뜻이다.

| # | Linear 동작(근거 문서) | 우리 현황(file:line) | 지라 대조 병합 | 가치 · 크기 · P |
|---|---|---|---|---|
| L1 | **명령 팔레트** ⌘/Ctrl+K — 이동·생성·선택 이슈 일괄 편집을 한 곳에서(Select issues) | 없음. 상단바 검색 모달(`SearchModal`)만 | — | 높음 · M · **P0**. DS에 Command 컴포넌트 없음 → §6 영향 |
| L2 | **거의 모든 동작에 단축키, 메뉴에 단축키 힌트** | F-13: `?`·`/`·`c`·`g d/p/b/i`, 목록 `j/k/o`, 상세 `e/a/i/l/m`(`keyboardShortcuts.ts`, STATUS "키보드 단축키") | 지라 단축키 | 중간 · S · P1 — 상세·목록·보드 공통으로 `s` 상태, `p` 우선순위, `a` 담당자, `l` 라벨, `x` 선택. 드롭다운·컨텍스트 메뉴 항목 오른쪽에 키 표시 |
| L3 | **즉시 반응**: 낙관적 업데이트·로컬 캐시·지연 없는 전환 | 보드 이동 후 재조회(`BoardPage.tsx:232`), 상세 저장 후 재조회(`IssueDetailModal.tsx:422`) | 보드 낙관적 이동(§4) | 높음 · M · **P0**(보드) / P1(상세·목록). 409(`expectedVersion`)·전환 거부면 되돌리고 이유 토스트 |
| L4 | **미리보기(Peek)**: Space로 열고 닫기, 누르고 있는 동안만, ↑↓로 이웃 이슈 이동, 보드 카드에서도(Peek) | 없음. 상세는 `?issue=` 모달 하나 | — | 높음 · M · P1. 미리보기는 읽기 전용 패널(설명·담당자·상태·우선순위·스프린트·라벨·추정·생성/수정일) |
| L5 | **우클릭 컨텍스트 메뉴**, 선택한 여러 이슈에도(Select issues) | 없음(`onContextMenu` 0건) | 보드·백로그 우클릭(§4) | 높음 · M · P1. DS에 ContextMenu 없음 → §6 |
| L6 | **다중 선택**: `x`, Shift+클릭, Shift+↑↓ 범위, ⌘A 전체, Esc 해제(Select issues) | 목록 체크박스만(`IssueListPage.tsx:115,291`) | 보드·백로그 다중 선택(§4) | 높음 · M · P1 |
| L7 | **일괄 편집** — 선택 후 팔레트·우클릭에서 필드 변경 | 목록 대량 변경 모달 `BulkEditModal` + 서버 `POST /issues/bulk`(`issueOps.ts:112`) | 지라 대량 변경 | 중간 · S · P1 — API 재사용, 진입점만 늘린다 |
| L8 | **보기(Display) 옵션** Shift+V: 레이아웃(목록/보드 ⌘B), 그룹·하위 그룹, 정렬, 표시 속성, 하위 이슈 표시·중첩, 빈 그룹, "모두의 기본값으로"(Display options) | 목록: 열 표시·순서·너비(F-14, `uiStore tablePrefs`). 그룹·목록↔보드 전환 없음 | 지라 List 그룹·카드 표시 필드·보드 스윔레인 | 높음 · M · P1. 개인 보기는 uiStore, 저장된 보기는 서버 → V31 |
| L9 | **필터 바** F: 모든 속성, is/is not/any of, AND/OR, URL에 필터(Filters) | 칩 드롭다운 한 줄 + `/search` AQL·스마트 검색, URL 공유(ALM 특색) | — | 낮음 · — · — 이미 지라·Linear 수준. 보드 필터 바만 같은 칩으로 통일(P2 S) |
| L10 | **인라인 생성** — 목록·보드 열에서 바로(Board layout "+") | 보드 열·백로그 하단 있음(`BoardColumn.tsx:22`, `BacklogPage.tsx:398`). 목록·스프린트 패널·그룹 머리글에는 없음 | 지라 inline create | 중간 · S · P2 |
| L11 | **트리아지 인박스**: 수락(1)·거절(2)·중복(3)·미루기(H)(Triage) | 없음 | — | 중간 · M · P2 — 결정 필요 §7-4(새 상태 분류를 만들지 않는 방식으로) |
| L12 | **사이클 자동 이월**, 자동 예약, 쿨다운, 용량 추정(Cycles) | 스프린트 완료 시 미완료 이관 대상 선택(R1 S3), 수동 생성 | 지라 스프린트 | 중간 · M · P2 — 스프린트 모델 유지, "다음 스프린트 자동 생성 + 기본 이관 대상=다음 스프린트" 옵션만(§7-7) |
| L13 | **하위 이슈·관계** 단축 입력 | 하위 이슈·링크 있음, 단축키 없음 | §4 ✅ | 낮음 · S · P2 — 팔레트 명령으로 노출(L1에 포함) |
| L14 | **프로젝트·로드맵·진행 업데이트**(Projects, Initiatives, milestones) | 타임라인·릴리스·요약 | 지라 Timeline | 낮음 · L · W(이번엔 안 함) — 시작일(P1)만 먼저 |
| L15 | **알림 인박스**: 읽음 U, 미루기 H, 삭제 Backspace, j/k, 빠른 검색, 우선 탭(Inbox) | 벨 모달 `NotificationsModal`(`:15`), 서버 V9 | 10-18 F-05(위키 쪽 같은 공백) | 중간 · M · P2 — 전체 화면 `/notifications` + j/k/U |
| L16 | **미니멀·고밀도 디자인, 부드러운 전환 애니메이션** | 09-04 밀도 정비, 애니메이션 원칙 없음 | — | 중간 · S · P1 — 디자이너 몫: 모션 토큰(150~200ms, `prefers-reduced-motion` 존중) 정의만. **스타일 담당 작업과 겹치지 않게 토큰 결정까지만** |
| L17 | **마크다운 단축 입력**(`#`, `-`, `[]`, 백틱) | TipTap 에디터+@멘션(08-30) | — | 낮음 · S · P2 — TipTap 입력 규칙 활성 여부 확인(⚠️ 확인필요) |
| L18 | 이슈 ID·링크 복사 단축키, 생성 초안 보존(Creating issues) | 없음 | — | 낮음 · S · P2 — 팔레트 명령 "키 복사/링크 복사" |

---

## 6. 우선순위와 MVP 웨이브 (이번 세션 구현 묶음)

순서 원칙: **정확성(A) → 조작감 코어(B) → 워크플로 구조(C) → 보기·필드(D)**. A와 B는 서로 독립이라 병행할 수 있다(A는 백엔드 중심, B는 프론트 중심). C는 A의 전환 API 위에 선다. D는 마이그레이션이 있어 마지막.

### 요약 표

| 웨이브 | ID | 항목 | 범위 | 크기 | 마이그레이션 | MoSCoW · P |
|---|---|---|---|---|---|---|
| A 워크플로 정합 | A1 | 해결 자동 규칙을 서버 정본으로 + 백필 | 백엔드(+목업 정합) | S | **V29** `resolution_backfill` | Must · P0 |
| | A2 | 가용 전환 API + 상태 버튼을 전환 목록으로 | 둘 다 | M | 없음 | Must · P0 |
| | A3 | 보드 드래그: 갈 수 없는 열 흐림 + 낙관적 이동·되돌림 | 프론트 | M | 없음 | Must · P0 |
| | A4 | 완료 전환 화면(해결·코멘트 묻기) | 둘 다 | M | 없음 | Must · P0 |
| B 조작감 코어 | B1 | 명령 팔레트 ⌘K | 프론트(+DS) | M | 없음 | Must · P0 |
| | B2 | 미리보기(Space) | 프론트 | M | 없음 | Should · P1 |
| | B3 | 우클릭 컨텍스트 메뉴(목록·보드·백로그) | 프론트(+DS) | M | 없음 | Should · P1 |
| | B4 | 보드·백로그 다중 선택 + 일괄 편집 진입점 | 프론트 | M | 없음 | Should · P1 |
| | B5 | 속성 단축키 확장 + 메뉴에 키 힌트 | 프론트 | S | 없음 | Should · P1 |
| C 워크플로 구조 | C1 | 전환 조건(담당자만·역할·하위 완료) | 둘 다 | M | 없음(JSON) | Should · P1 |
| | C2 | 전환 검증(필수 필드) + 구성 가능한 전환 화면 | 둘 다 | M | 없음(JSON) | Should · P1 |
| | C3 | 고정 후처리(담당자 나로/비우기) | 둘 다 | S | 없음(JSON) | Should · P1 |
| | C4 | 보드 열에 여러 상태 매핑 + 미매핑 칸 | 둘 다 | M | 없음(columns_json) | Should · P1 |
| | C5 | 이슈 타입별 워크플로 | 둘 다 | L | 없음(JSON) | Could · P1→다음 세션 가능 |
| D 보기·필드 | D1 | 표시 옵션(그룹·정렬·표시 속성·목록↔보드) + 저장된 보기 | 둘 다 | M | **V31** `saved_view` | Should · P1 |
| | D2 | 플래그(장애물) | 둘 다 | S | **V30** `issue.flagged` | Should · P1 |
| | D3 | 시작일 필드(타임라인 계획) | 둘 다 | S | **V30** `issue.start_date` | Should · P1 |
| | D4 | 백로그 에픽·버전 패널 | 프론트 | M | 없음 | Should · P1 |

이번 세션 밖(P2): 자동화 규칙(V32 예정), 트리아지, 사이클 자동 예약, 캘린더, 알림 인박스 화면, 목록 셀 인라인 편집, 누적 흐름·속도 리포트, 투표, 전체 활동 탭, 해결 레지스트리화, 수정 버전 복수, 프로젝트 기능 켜기/끄기.
Won't: Forms, 개발 패널·Code, 다른 프로젝트로 이동, 환경 필드, Linear식 프로젝트·이니셔티브.

마이그레이션 번호는 V29부터 차례로 쓴다. 다른 세션이 alm-backend에 먼저 마이그레이션을 올리면 번호를 밀어 쓴다(착수 직전 `ls db/migration` 확인).

### 웨이브 A — 워크플로 정합 (P0)

**A1 해결 자동 규칙 서버화** · 백엔드 S · V29
스토리: 팀원으로서, 보드로 완료시킨 이슈가 "해결됨"으로 남아 나중에 해결일로 찾을 수 있기를 원한다.
- Given 해결이 빈 이슈가 진행 중일 때 / When 완료 의미 상태로 옮기면(보드 이동·상세 변경·대량 변경 어느 경로든) / Then 해결은 "완료", 해결일은 그 시각이 된다.
- Given 해결된 이슈가 완료 상태일 때 / When 완료가 아닌 상태로 되돌리면 / Then 해결과 해결일이 비워진다.
- Given 완료가 아닌 이슈일 때 / When 해결 값을 직접 보내면 / Then 400 `완료된 이슈에만 해결을 설정할 수 있습니다`(목업과 같은 문구).
- 서비스 경계: alm-backend가 정본. 목업 `applyResolutionRule`은 이미 같은 규칙이라 테스트로 정합만 확인. REST 어댑터 주석(`issues.ts:282`) 갱신. V29는 "완료 의미 상태인데 해결이 빈 이슈 → DONE + resolved_at=updated_at" 백필(실행 여부 §7-6).

**A2 가용 전환 API + 전환 기반 상태 버튼** · 둘 다 M
스토리: 팀원으로서, 지금 갈 수 있는 상태만 보고 고르고 싶다(고른 뒤 거절당하지 않게).
- Given 프로젝트에 전환 규칙이 있을 때 / When 이슈 상세의 상태 버튼을 열면 / Then 지금 상태에서 가능한 전환만 "전환 이름 → 대상 상태(아이콘+텍스트)"로 보인다. 전환 규칙이 비어 있으면 모든 상태가 보인다.
- Given 조건 때문에 못 하는 전환이 있을 때(C1 이후) / When 목록을 열면 / Then 그 전환은 숨기지 않고 비활성으로 보이며 이유가 함께 보인다.
- 계약 결정 대기(백엔드 §9): 응답 필드 `{id, name, to, isGlobal, available, unavailableReason, screenFields}` — 지라 `getTransitions` 응답(`isGlobal`·`isAvailable`·`hasScreen`)과 같은 뜻으로 맞춘다. 목업도 같은 함수 추가(불변 규칙 1).

**A3 보드 드래그 전환 표시 + 낙관적 이동** · 프론트 M
스토리: 팀원으로서, 카드를 끌 때 어디로 갈 수 있는지 바로 보고, 놓으면 즉시 옮겨지기를 원한다.
- Given 전환 규칙이 있는 보드 / When 카드를 들어 올리면 / Then 갈 수 없는 열은 흐려지고 놓을 수 없다(키보드 이동도 같다).
- Given 갈 수 있는 열 / When 놓으면 / Then 카드가 200ms 안에 새 열에 보이고(서버 응답을 기다리지 않음), 서버가 거부하거나 409면 원래 자리로 돌아가며 이유 토스트가 뜬다.
- 근거 데이터는 이미 프론트에 있다(`resolveSettings`의 `transitions`). 조건(C1)이 붙으면 A2 API 결과로 바꾼다.

**A4 완료 전환 화면** · 둘 다 M
스토리: 팀원으로서, 완료로 옮길 때 "어떻게 끝났는지(완료/하지 않음/중복/재현 불가)"를 그 자리에서 고르고 싶다.
- Given 해결 필드가 표시되는 프로젝트 / When 보드·상세·우클릭으로 완료 의미 상태로 옮기면 / Then 해결(기본 "완료")과 선택 코멘트를 묻는 작은 창이 뜨고, 확인하면 한 요청으로 전환·해결·코멘트가 저장된다.
- Given 같은 창 / When 취소하면 / Then 이동이 취소되고 카드가 제자리로 돌아간다.
- Given 해결 필드를 숨긴 프로젝트 / When 완료로 옮기면 / Then 창 없이 A1 규칙대로 "완료"가 붙는다.

### 웨이브 B — 조작감 코어 (Linear)

**B1 명령 팔레트** · 프론트 M · P0
스토리: 키보드 사용자로서, 마우스 없이 어디로든 가고 무엇이든 바꾸고 싶다.
- Given 앱 어디서든(입력란 포커스 제외 규칙은 F-13과 같다) / When ⌘/Ctrl+K를 누르면 / Then 100ms 안에 팔레트가 열리고, 이동(프로젝트·보드·백로그·설정)·만들기·최근 이슈·현재 이슈 명령(상태 전환·담당자·우선순위·라벨·키/링크 복사)이 검색된다.
- Given 이슈를 여러 개 선택한 상태 / When 팔레트에서 "상태 변경"을 고르면 / Then 선택 전부에 적용된다(일괄 API 재사용, 실패 건은 이유와 함께 보고).
- Given 팔레트 / When 명령을 고르면 / Then 그 명령에 단축키가 있으면 항목 오른쪽에 키가 보인다.

**B2 미리보기(Space)** · 프론트 M
- Given 목록·보드·백로그에서 이슈에 커서(j/k)나 마우스가 있을 때 / When Space를 누르면 / Then 화면을 떠나지 않고 옆 패널에 읽기 전용 요약이 뜨고, 다시 Space나 Esc로 닫힌다.
- Given 미리보기가 열린 상태 / When ↑/↓(또는 j/k)를 누르면 / Then 이웃 이슈로 미리보기가 바뀐다. Enter면 상세 모달로 연다.

**B3 우클릭 컨텍스트 메뉴** · 프론트(+DS) M
- Given 목록 행·보드 카드·백로그 행 / When 우클릭(또는 Shift+F10·메뉴 키)하면 / Then 상태 전환(가용 전환만)·담당자·우선순위·스프린트로 이동·맨 위/맨 아래로·플래그(D2 이후)·복제·링크 복사·삭제가 아이콘+텍스트와 단축키 힌트로 뜬다.
- Given 여러 이슈가 선택된 상태 / When 그중 하나를 우클릭하면 / Then 메뉴가 선택 전체에 적용된다고 표시된다("3개 이슈").

**B4 보드·백로그 다중 선택** · 프론트 M
- Given 보드·백로그 / When `x`, Shift+클릭, ⌘/Ctrl+클릭, Shift+↑↓로 고르면 / Then 선택 표시와 "n개 선택" 바가 뜨고 Esc로 해제된다.
- Given 선택한 카드들 / When 한 장을 끌어 다른 열·스프린트에 놓으면 / Then 전부 함께 옮겨지고(전환 불가 건은 남고 이유 보고), 결과는 낙관적으로 먼저 보인다.

**B5 속성 단축키 + 키 힌트** · 프론트 S
- Given 상세·목록 커서·보드 카드 포커스 / When `s`/`p`/`a`/`l`을 누르면 / Then 각각 상태(전환)·우선순위·담당자·라벨 선택지가 열린다(기존 `a`/`l` 동작과 같은 규칙). `?` 도움말 목록과 실제 바인딩을 함께 바꾼다(STATUS의 "손으로 맞춘다" 규칙).

### 웨이브 C — 워크플로 구조 강화 (지라)

**C1 전환 조건** · 둘 다 M
- Given 관리자가 "진행 중 → 완료"에 "담당자만" 조건을 걸었을 때 / When 담당자가 아닌 편집자가 시도하면 / Then 서버가 403이 아닌 400 계열 거부를 주고(권한 없음과 구분, §7-9), 화면에는 비활성 전환과 이유가 보인다.
- Given "하위 이슈가 모두 완료" 조건 / When 미완료 하위가 있는 상위를 완료로 옮기면 / Then 거부되고 남은 하위 수가 보인다.

**C2 전환 검증 + 전환 화면 구성** · 둘 다 M
- Given 전환에 "수정 버전 필수" 검증 / When 수정 버전이 빈 이슈를 그 전환으로 옮기면 / Then 전환 화면이 그 칸을 묻고, 비우면 `수정 버전은 필수입니다`(기존 문구 규칙).
- Given 워크플로 캔버스 / When 전환(선)을 고르면 / Then 옆 패널에서 이름·조건·검증·전환 화면 칸·후처리를 편집한다(캔버스 아래 키보드 목록에도 같은 편집).

**C3 고정 후처리** · 둘 다 S
- Given "시작" 전환에 "담당자를 실행자로" 후처리 / When 담당자 없는 이슈를 그 전환으로 옮기면 / Then 실행한 사람이 담당자가 되고 활동 기록에 남는다.

**C4 보드 열 다중 상태 매핑** · 둘 다 M
- Given 보드 설정 / When 관리자가 "검토"와 "QA" 상태를 "검증" 열 하나에 넣으면 / Then 두 상태의 카드가 한 열에 보이고, 그 열에 놓으면 첫 상태(가용 전환 중 첫 번째)로 간다.
- Given 어느 열에도 없는 상태 / When 보드 설정을 열면 / Then "미매핑 상태" 칸에 보이고, 그 상태의 이슈는 보드에 안 나온다는 안내가 있다.

**C5 이슈 타입별 워크플로** · 둘 다 L (여력이 없으면 다음 세션)
- Given 스킴에서 "버그"에 별도 워크플로를 지정 / When 버그를 전환하면 / Then 버그 워크플로의 전환만 보이고, 다른 타입은 기본 워크플로를 따른다(`fieldsByType`과 같은 덮어쓰기 방식).
- Given 타입을 바꾸는 수정 / When 새 타입 워크플로에 현재 상태가 없으면 / Then 같은 의미의 첫 상태로 이관하겠다고 묻는다(기존 이관 규칙 재사용).

### 웨이브 D — 보기·필드

**D1 표시 옵션 + 저장된 보기** · 둘 다 M · V31
- Given 이슈 목록 / When Shift+V로 표시 옵션을 열면 / Then 레이아웃(목록·보드), 그룹(상태·담당자·우선순위·스프린트·에픽·라벨), 정렬, 표시 속성, 하위 이슈 표시를 바꿀 수 있고 내 화면에만 바로 적용된다.
- Given 바꾼 보기 / When "보기로 저장"하면 / Then 필터+표시 옵션이 이름 붙은 보기로 서버에 저장되고 사이드바에 뜬다(공유 범위는 저장 필터 공유 V28 규칙을 따른다).

**D2 플래그** · 둘 다 S · V30
- Given 막힌 이슈 / When 우클릭·팔레트·상세 ⋯에서 "플래그"를 켜면 / Then 보드 카드·백로그 행·목록에 장애물 표시(아이콘+텍스트 "막힘")가 보이고, 선택적으로 이유 코멘트가 남는다.

**D3 시작일** · 둘 다 S · V30
- Given 필드 구성에서 시작일이 표시 / When 이슈에 시작일·마감일을 넣으면 / Then 타임라인 막대가 그 기간으로 그려진다. 시작일이 마감일보다 늦으면 400.

**D4 백로그 에픽·버전 패널** · 프론트 M
- Given 백로그 / When 에픽 패널에서 에픽을 고르면 / Then 그 에픽의 하위만 보이고, 이슈를 패널의 에픽에 끌어 놓으면 상위가 그 에픽이 된다(계층 규칙 그대로). 버전 패널도 같은 방식으로 수정 버전을 배정한다.

---

## 7. 결정 필요

1. ❓ **스토리 포인트 도입**(08-28 §10-1 이어짐): 실사이트도 Story points 필드가 있으나 생성 화면엔 없다. 예상 시간 2값(ALM 특색)만 유지할지, 보드 설정에서 "추정 단위(시간/포인트)"를 고르게 할지.
2. ❓ **"취소" 표현**: Linear는 Canceled 상태 분류가 따로 있다. 우리는 kind 3개 고정(확정)이라 **해결 "하지 않음"(WONT_DO)으로 표현**하는 것을 권한다. kind를 늘리려면 확정 사항 변경이다.
3. ❓ **완료 전환 화면 기본값**(A4): 해결 필드가 표시되는 프로젝트에서 완료로 옮길 때마다 창을 띄울지, "완료"를 자동으로 붙이고 창은 해결을 바꾸고 싶을 때만(Shift+놓기 등) 띄울지. 지라 기본 워크플로는 화면 없이 자동이다(실사이트 `hasScreen:false`). 권장: **자동 + 구성 가능(C2)**, A4는 전환 화면을 켠 전환에서만.
4. ❓ **트리아지**(L11): 도입한다면 새 상태 분류 없이 "new 의미의 지정 상태 + 트리아지 보기 + 수락/거절(=WONT_DO)/중복(=링크+해결 DUPLICATE)" 방식을 권한다. 도입 여부와 시기.
5. ❓ **자동화 규칙 범위**: 이번 세션 제외(P2)로 둔다. 다음에 할 때 동작 범위를 "필드 설정·전환·코멘트·담당자"로 묶을지.
6. ❓ **V29 해결 백필 실행**: 기존 데이터(완료인데 해결 빈 이슈)를 DONE으로 채우고 해결일=수정일로 잡을지. 실데이터가 바뀐다. 안 하면 과거 이슈는 AQL `resolved`에 안 잡힌다.
7. ❓ **스프린트 자동 예약·자동 이월**(L12): 스프린트 모델은 유지하고 "완료 시 다음 스프린트 자동 생성(같은 기간)" 옵션만 둘지.
8. ❓ **명령 팔레트·컨텍스트 메뉴 컴포넌트 위치**: `@chanho/react`에 `CommandMenu`·`ContextMenu`를 새로 넣을지(위키도 쓸 수 있음, DS 버전 올림·wiki-front 동반), alm-front 안에 DS 토큰으로만 만들지. 불변 규칙 2("100% DS")를 보면 DS 추가가 정석이다.
9. ❓ **전환 조건 거부의 HTTP 상태**: 조건 미충족을 403(권한)으로 줄지 400/409(규칙)로 줄지. 503(org 불능)과 403(권한 없음)을 구분하는 기존 규칙상, 조건 거부는 **400 + `{"error"}`**를 권한다.
10. ❓ **이슈 타입별 워크플로(C5) 범위**: 이번 세션에 넣을지 다음으로 미룰지. 보드 열·완료 판정·리포트가 상태 합집합을 다뤄야 해 L 크기다.

## 8. 영향 리포 · 크로스커팅

| 리포 | 항목 |
|---|---|
| alm-backend | A1(V29), A2·A4 전환 API, C1~C5(본문 JSON 확장, 마이그레이션 없음), C4(columns_json), D1(V31), D2·D3(V30) |
| alm-front | 전 항목. 불변 규칙: 화면은 `jiraStore.ts`만 호출, 목업·REST·파사드 동시 추가 |
| design-system | B1 CommandMenu, B3 ContextMenu, B2 패널(시트) — §7-8 결정에 따라. 올리면 wiki-front 버전도 함께 |
| org-service | C1 역할 조건 평가에 기존 gRPC(CheckPermission) 재사용 — proto 변경 없음 예상(⚠️ 확인필요: "하위 이슈 완료"는 ALM 내부라 무관) |
| gateway·인증 | 영향 없음(새 경로는 기존 `/api/alm/**` 아래) |
| search-service | 영향 없음(ALM 통합 검색 보류 유지) |

## 9. 핸드오프

- **디자이너**(`product-design`): B1 팔레트·B2 미리보기·B3 우클릭·A3 드래그 흐림·A4 전환 창·L16 모션 토큰. 근거는 지라 클라우드 이슈 뷰의 상태 버튼(전환 목록)과 Linear의 Peek·Command menu **패턴**(브랜드·문구 복제 금지). 지라 실사이트 화면 캡처는 아직 없다 — ⚠️ 확인필요: 디자이너가 tom-chkim-dev에서 이슈 뷰 상태 버튼·보드 설정 열 매핑 화면을 캡처해 시안 근거로 쓴다. 스타일 담당이 고치는 중인 레이아웃·드롭다운과 겹치는 부분은 그쪽 결과 위에 얹는다.
- **백엔드**(`platform-backend` §9): A2 응답 필드(§6 A2 "계약 결정 대기"), 전환 요청 본문에 화면 값(해결·코멘트·담당자) 싣는 형태, C1 거부 상태 코드(§7-9), V29~V31 번호 확인.
- **프론트·리뷰**: 각 AC가 통합 테스트 기대치다. 200ms·100ms 수치는 실브라우저 수동 확인(Playwright 캡처 + Performance 패널)으로, jsdom 테스트에서는 "서버 응답 전에 화면이 바뀐다"를 확인한다.

## 참고 소스

- 지라 실사이트(Atlassian Rovo MCP, 읽기만): `getVisibleJiraProjects`, `searchJiraIssuesUsingJql`(project = ARS), `getTransitionsForJiraIssue`(ARS-12, ARS-5), `getJiraIssueTypeMetaWithFields`(ARS Story), `getIssueLinkTypes`.
- Linear 공개 문서: [Display options](https://linear.app/docs/display-options) · [Triage](https://linear.app/docs/triage) · [Cycles](https://linear.app/docs/use-cycles) · [Concepts](https://linear.app/docs/conceptual-model) · [Select issues](https://linear.app/docs/select-issues) · [Board layout](https://linear.app/docs/board-layout) · [Inbox](https://linear.app/docs/inbox) · [Filters](https://linear.app/docs/filters) · [Creating issues](https://linear.app/docs/creating-issues) · [Peek preview](https://linear.app/docs/peek) · [Issue status](https://linear.app/docs/configuring-workflows?_rsc=tzjnj) · [Auto-close parent and sub-issues](https://linear.app/changelog/2024-09-06-auto-close-parent-and-sub-issues)
