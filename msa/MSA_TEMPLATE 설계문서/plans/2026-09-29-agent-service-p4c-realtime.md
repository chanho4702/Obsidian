# P4c — 사무실 실시간·run 조회·하네스 배포 (AGP-56·57·46)

2026-09-29, 사용자 "계속 진행".

## 설계 결정
- **D-P4c-1 run 조회 (AGP-56)**: `GET /api/agent/runs?status=&projectId=&personaId=&type=&page=0&size=20`(size ≤100) → `{items, page, size, total, hasNext}`(id DESC). 기존 무페이지 응답은 `?legacy` 없이도 깨지지 않게 — 기존 소비자(alm-front)는 이번에 같이 바꾼다. `GET /api/agent/runs/{id}` 단건(RunSummary + error(가림 없이 — run 오류는 이미 목록에 없음, 관리자만 전문? → 인증 사용자 누구나 요약, error 전문은 run 프로젝트 관리자만), outputPageId, attendeePersonaIds, executionSite, runnerId, rejectCount, instruction(관리자만)). 없는 id 404.
- **D-P4c-2 사무실 실시간 (AGP-57)**: SSE `GET /api/agent/office/stream?projectId=` — **데이터 없는 무효화 신호**만 보낸다(`event: office` + `data: {"reason":"run|gate|audit|directive","projectId":N|null,"at":…}`), 클라이언트는 받으면 office를 즉시 재조회. 이유: 권한·가림 규칙을 이벤트 페이로드에 복제하지 않기 위해(정본은 office API 하나). 서버: 인프로세스 이벤트 버스(ApplicationEventPublisher — run 상태 변경·게이트 생성/결정·감사 기록·지시 생성/전달·러너 claim/결과) → 프로젝트별 200ms 디바운스 → `SseEmitter`(구독자당 1, 15초 heartbeat 주석 줄, 타임아웃 30분 후 재연결). 단일 인스턴스 전제(수평 확장 시 Redis Streams 팬아웃 — 후속, CLAUDE.md에 명시). 인증: fetch 스트리밍(Authorization 헤더) — EventSource는 헤더를 못 싣는다. 게이트웨이는 그대로 프록시, nginx는 `/api/agent/office/stream`에 `proxy_buffering off`·`proxy_read_timeout 1h`. 폴링은 30초 폴백으로 유지(스트림 연결 중이면 60초).
- **D-P4c-3 하네스 배포 도구 (AGP-46)**: MCP `get_harness_bundle(path?)` — path 없으면 목록(경로·크기·sha256 + 설치 안내: 받은 파일을 자기 리포 `.claude/`에 두라), path 주면 그 텍스트 파일 본문(≤200KB, 텍스트만). 원천은 러너 harness 번들과 같은 `HarnessBundleService`(settings.local.json·worktrees 제외 규칙 동일). 사람 PAT·run 토큰 모두 호출 가능(읽기 전용, 공개 리포 내용). 도구 24종.

## 태스크
- T1 backend(공유 체크아웃): D-P4c-1·2·3 + CLAUDE.md.
- T2 infra(오케스트레이터): nginx SSE location.
- T3 frontend: run 목록 페이지네이션·run 상세 단건 API, 사무실 스트림 클라이언트(fetch 스트리밍·재연결·폴백), 가이드 문구.
