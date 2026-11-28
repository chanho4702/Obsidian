# P3a — AI 사무실 감독 UI MVP (AGP-39·40·11·12·13)

2026-09-26. 스펙 §8(감독 UI, alm-front 중심). 사용자 지시: **포켓몬풍 디자인**(레트로 탑다운 픽셀아트 — 단, 포켓몬 실제 에셋은 저작권상 금지, 오리지널 도트 에셋만).

## 범위

- **AGP-39 AI 사무실 캔버스**: 프로젝트의 "AI 사무실" 화면 — 탑다운 픽셀 오피스(책상 그리드), 페르소나별 도트 아바타 + 실시간 상태(대기/작업 중+이슈키 말풍선/승인 대기/차단), 게시판 오브젝트(최근 작업 보고서 링크).
- **AGP-40 개인 오피스**: 아바타 클릭 → 패널(현재 run 타임라인, 오늘 활동=감사 로그 요약, 최근 run 목록).
- **AGP-11 팀 탭 카드**: 사무실 축약형 — 페르소나 카드(상태·현재 이슈·오늘 비용).
- **AGP-12 Run 목록/상세**: 테이블(+type/trigger 구분), 상세(에러 로그·계보·산출물 링크), ADMIN 액션(cancel/resume).
- **AGP-13 게이트 인박스**: pending 게이트 목록 + approve/reject(ADMIN).

이월 해소 동봉: RunSummaryResponse에 type·trigger·parentRunId 추가(P2c 최종 리뷰 M5 — 프론트가 REVIEW/TASK 구분에 필수).

이번 웨이브 밖: AGP-41 본체(회고 run 자동 게시 — 회의 run과 함께), AGP-14(하네스 편집), AGP-15(회의 run), AGP-45(매니저), Redis Streams 실시간 푸시(SSE — MVP는 10초 폴링).

## 설계 결정

- **D-P3a-1 (데이터원)**: MVP는 REST 폴링(10초). agent-service에 집계 엔드포인트 `GET /api/agent/office`(인증 사용자) 신설 — personas(롤·이모지·활성) + 페르소나별 현재 활성 run(상태·이슈키·attempt·모델·시작시각) + 최근 종결 run N개 + pending gates 수 + 오늘/이달 비용(UsageLedger). 말풍선 텍스트 = 그 페르소나 최근 tool_call_audit summary(도구명+요약, 5분 이내일 때만 노출). 개인 오피스는 `GET /api/agent/personas/{id}/activity`(최근 run 20 + 오늘 감사 로그 50).
- **D-P3a-2 (위치·노출)**: alm-front 프로젝트 사이드바에 "AI 사무실" 메뉴 — `useAiTeamActive`(AGP-54 기존 훅) 활성일 때만. 라우트 `/projects/:key/ai-office`. 팀 카드는 사무실 화면 내 탭/토글(별도 페이지 아님 — 스펙 "사무실 뷰의 축약형").
- **D-P3a-3 (픽셀 스타일)**: 오리지널 에셋만. 도트는 코드 렌더(SVG/캔버스 + `image-rendering: pixelated`), 32×32 그리드 기준. 한글 픽셀 폰트는 라이선스 확인된 것(예: 둥근모꼴+Fixedsys = 무료)을 로컬 번들하거나, 못 구하면 시스템 폰트 + 픽셀 UI 프레임만. 사무실 밖 표(run 목록·게이트 인박스)는 DS(@chanho) 표준 컴포넌트 — 픽셀 스타일은 사무실 캔버스·카드에만(가독성·일관성).
- **D-P3a-4 (상태 매핑)**: RUNNING=책상에서 타이핑 애니(이슈키 말풍선), QUEUED=책상 앞 대기, WAITING_APPROVAL=머리 위 ❗(게이트 인박스 링크), BLOCKED=💤+빨간 표시, 유휴(활성 run 없음)=휴게 구역. REVIEW run은 리뷰어 책상에 돋보기 아이콘.
- **D-P3a-5 (jiraStore 규약)**: 데이터는 store 파사드 경유(프로덕션 REST/테스트 목업 듀얼) — 기존 alm-front 규약 유지. 값 표기는 아이콘+텍스트 규약 준수.

## 태스크

- T0 (designer): 픽셀 사무실 디자인 스펙 — 레이아웃(캔버스·패널·게시판), 에셋 목록(아바타 6롤 변형·책상·오브젝트), 상태 표현, 색 팔레트(다크/라이트), 폰트 결정. 산출물: 마크다운 스펙(+가능하면 SVG 시안). T1과 병렬.
- T1 (backend, agent-service): office/activity API + RunSummaryResponse 확장(M5) + 테스트.
- T2 (frontend, alm-front): 사무실 캔버스 + 개인 오피스 + 게시판(T0 스펙·T1 API) + 팀 카드 탭.
- T3 (frontend, alm-front): run 목록/상세 + 게이트 인박스(DS 표준, ADMIN 액션) + 라우팅/메뉴.
- T4: 리뷰·최종 리뷰·Playwright 캡처 검증(headless — Chrome MCP localhost 불가)·푸시·도그푸딩 마감.

T2·T3은 같은 리포라 순차. 백엔드/프론트 리뷰 게이트 각각, 최종 리뷰는 두 리포 묶어서.
