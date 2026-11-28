# P3d — 실패 정책 재편: 사고형 즉시 중단 + 반려 예산 분리 + 알림 (AGP-55)

2026-09-27 사용자 결정(AGP-55 코멘트 80): ① 사고형(기술) 실패는 재시도 없이 즉시 중단+알림 ② 리뷰 반려는 별도 카운터로 운영자 설정(수용 한도·알림 임계). **P2a의 "재시도 3회 → BLOCKED" 정책을 이 결정이 대체한다.** 검수: 오케스트레이터 직독.

## 설계 결정

- **D-P3d-1 (사고형 = 즉시 BLOCKED + 알림)**: 인프라 실패(프로세스 비정상 종료·타임아웃·워커 self-FAILED·리뷰 무판정 종료·회의 무보고 종료) 전부 — continuation 재시도를 만들지 않고 곧바로 BLOCKED("사고형 실패 — 즉시 중단: <원인>") + 알림. 복구는 기존 사람 재개(/resume — 이때는 continuation 생성)와 자동 에스컬레이션 훅(onBlocked, 설정 시) 그대로. `scheduler.retry-max-attempts`는 폐기(설정 잔존 시 무시·문서 명시) — attempt는 이제 "계보 순번"일 뿐 예산이 아니다.
- **D-P3d-2 (반려 카운터 분리)**: V7 `run.reject_count INT NOT NULL DEFAULT 0` — 리뷰 반려 시 원 TASK의 reject_count+1을 fix continuation에 기록(계보 승계). 설정 2개(ReviewProperties): `REVIEW_REJECT_MAX`(자동 수정 수용 한도, 기본 2 — 초과 시 REVIEW run BLOCKED("반려 한도 N회 소진")+알림), `REVIEW_REJECT_ALERT_AT`(알림 임계, 기본 = rejectMax와 동일 — 도달 시 알림만 보내고 한도 내면 fix는 계속). alertAt > rejectMax인 설정은 기동 시 경고 로그(사실상 한도 알림만 동작).
- **D-P3d-3 (알림 채널)**: AlertService 신설 — ① 기존 이슈 코멘트(⛔, 유지) ② org 메일 허브 `POST {org-base-url}/internal/org/mail`(X-Internal-Token — wiki/alm이 쓰는 것과 같은 env 계약을 실코드로 확인해 동일 재사용, body {to,subject,text,html,source:"agent-service"}). 수신자 `platform.agent.alerts.mail-to`(쉼표 목록, 기본 빈=메일 생략·로그만). 토큰/수신자 미설정·org disabled·호출 실패 전부 fail-soft(run 처리 흐름 불침범 — 기존 safely* 패턴). 제목 예: "[AI팀] run 17 중단 — AGP-9 (사고형 실패)".
- **D-P3d-4 (알림 지점)**: (a) 사고형 즉시 BLOCKED(전 run 타입) (b) 반려 한도 소진 BLOCKED (c) 반려 alertAt 도달(진행 계속). 게이트 장기 대기는 범위 밖(매니저 보고가 커버).

## 태스크
- T1 (backend 단일): 위 전부 + CLAUDE.md(§5.1 재시도 문단 대체·§5.8 반려 예산·알림 절 신설) + 테스트(전이 변화 전수 — 기존 재시도 테스트들이 새 정책으로 갱신됨을 명시적으로, 반려 카운터 계보, alertAt/max 경계, 알림 fail-soft·수신자 미설정, 메일 페이로드). 프론트 변경 없음(BLOCKED 표시는 기존 화면).
- 검수: 오케스트레이터 직독 + 스위트 직접 실행 → 푸시 → 도그푸딩 마감.
