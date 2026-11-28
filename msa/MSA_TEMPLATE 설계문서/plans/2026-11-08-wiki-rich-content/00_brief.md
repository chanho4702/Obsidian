# 브리프 — 위키 리치 콘텐츠 B 묶음 (W9 HTML 샌드박스 임베드 · W12 차트 블록 · W11 다이어그램 편집기)

작성 2026-11-08, 오케스트레이터. 이 묶음은 **설계만** 한다(기획 → 디자인 → 계약 → 구현 계획). 코드·리포 파일을 수정하지 않는다. 중간 산출물은 이 폴더(`C:\MSA_TEMPLATE\_workspace\wiki-rich-content\`)에, 최종 통합 문서는 Obsidian `C:\myBrain\내 로컬\msa\MSA_TEMPLATE 설계문서\plans\2026-11-08-wiki-rich-content-design.md`에 쓴다. 리포 `docs/`에는 아무것도 만들지 않는다(확정 결정). 플랫폼 MCP는 미연결(토큰 401) → 플랫폼 기록 생략.

## 왜 (사용자 결정 2026-11-08)
- 차별점: "AI 산출물(Claude 아티팩트·Codex 리포트·대시보드·발표 HTML)과 그림을 그대로 받아 안전하게 보여 주는 위키". Confluence Cloud는 HTML 매크로를 없앴고 Notion은 URL 임베드만, AFFiNE·Linear는 없음. 배경 분석: Obsidian `MSA_TEMPLATE 정리/48 …(2026-11-07).md`, 작업 목록 `49 …(2026-11-08).md` §2-1·§2-2.
- 사용자 원문: "HTML을 받을 수 있게 하면 어때", "드로우 아이오처럼 차트나 그림 그리는 기능", "리액트 플로우 이거까지".
- 다른 세션이 동시에 작업 중(infra Redis AUTH 11-08, `PLATFORM_PRODUCTS` 설계 참조가 `wiki-front/src/features/wiki/store/platformApi.ts`에 보임). 코드를 건드리지 않으므로 충돌 없음. 구현 계획에는 "착수 전 `git status -sb`·`git log` 확인"을 넣는다.

## 범위 (세 항목, 한 설계로)
| ID | 항목 | 사용자가 정한 방향 |
|---|---|---|
| W9 | HTML 문서·번들(index.html+에셋 zip)을 **첨부로** 올리고 `::html-embed{attachment=…}`로 **샌드박스 iframe** 렌더 | 본문 raw HTML은 계속 금지. `sandbox` iframe(allow-same-origin 없음) + 서빙 응답 `Content-Security-Policy: sandbox allow-scripts; default-src 'none'; img-src data: blob:; style-src 'unsafe-inline'; script-src 'unsafe-inline'`(번들 에셋은 self 경로만) + 쿠키 대신 **서명 단기 URL** + 페이지 권한 상속 + 태그 벗긴 텍스트 색인 + docs 인스턴스 읽기 렌더 + 높이 postMessage. 설치 스위치 `WIKI_HTML_EMBED=off|static|scripts`, 기본 `static` 권장. 가능하면 별도 호스트 서빙, 없으면 CSP sandbox 헤더로 대체. agent-service MCP에 "HTML 리포트를 페이지 첨부로 올리고 지시자 삽입" 도구 1개(설계만 — agent-service 계약 항목). 같이 묶을 것: W8 외부 임베드 allowlist iframe(❓ 정책대기), W10 HTML 붙여넣기·업로드 → 마크다운 변환(08-23 Should) |
| W12 | 차트 블록 — 마크다운 표(또는 `:::properties` 집계)에서 막대·선·원형, `::chart{type=bar source=…}` 지시자, 보기 전용 렌더 + 간단 편집 다이얼로그 | `recharts`(ALM이 이미 사용). Confluence 차트 매크로·Rovo Remix 대응 |
| W11 | 다이어그램 편집기 — 전체 화면 모달, 도형 팔레트(상자·타원·마름모·텍스트·이미지·그룹/스윔레인), 라벨·화살표 간선, 스냅 그리드, 자동 배치(dagre), 실행 취소, DS 토큰 노드 스타일·다크 모드. **저장 = 첨부**(다이어그램 JSON + 렌더 SVG 스냅샷), 본문 `::diagram{attachment=…}`. 보기·내보내기·검색은 SVG 스냅샷 | `@xyflow/react` 12 — ALM `alm-front/src/features/alm/components/WorkflowCanvas.tsx`(370줄)가 이미 쓴다 → 새 의존성 아님. 후속: W11-b draw.io(mxGraph XML) 가져오기, W11-c Yjs 공동 편집(공동 편집 플래그 N1 뒤). 편집기 위치(DS로 올려 ALM도 재사용?)는 ❓ 결정 |
| 제외 | W13 자유 그리기 화이트보드(Excalidraw)는 이번 범위 밖(W11로 부족할 때만). 로컬 퍼스트·캔버스 문서 유형 전환 없음 |

## 확정 결정 (뒤집지 말 것) — 루트 CLAUDE.md + wiki-front/CLAUDE.md
- 저장 포맷은 **마크다운 문자열**(`Page.body`). 새 블록은 remark-directive 리프/컨테이너 지시자로(`::bookmark{}`, `::properties-report[]`, `::excerpt-include[]`, `:::` 패널·컬럼 선례). 마크다운으로 표현 불가한 블록 추가 전 `wiki-front/docs/roadmap/2026-08-23-editor-parity-gap.md` §5 "저장 포맷 재논의 게이트" 확인 — 이 묶음은 전부 "첨부 + 지시자"라 A안(확장 문법)에 해당, 게이트 통과 근거를 문서에 적는다.
- 보기 렌더(react-markdown)는 **raw HTML을 렌더하지 않는다**, 에디터도 `html:false`. W9는 이 정책을 바꾸지 않는다(격리된 iframe에서만).
- 에디터 스키마 단일 원천 `wiki-front/src/features/wiki/editor/extensions/base.ts`. 화면은 `wikiStore.ts` 파사드만 호출(듀얼모드: 목업·REST 동시 추가).
- UI 100% `@chanho/react`+`@chanho/tokens`(React Flow·recharts는 캔버스 엔진으로 이미 허용된 예외 — ALM 선례).
- 설치 옵션은 모드 스위치 하나(`MAIL_MODE`·`SEARCH_MODE` 패턴). 게이트웨이 `GET /api/platform/features`가 플래그를 파생한다.
- 초안 가시성·권한: 첨부는 페이지 권한을 따른다(현행). 공개 docs 인스턴스는 읽기 전용 빌드(`.env.docs`, `/api/docs` 접두).
- 리소스 서버 공통 규약은 `common-starter`(JWT·`{"error"}`·공용 예외). 로그 stdout JSON.
- 커밋 이슈 키 규약·작업기록 위치 — 이번엔 코드 없음.

## 현재 코드 사실 (2026-11-08 실측)
- 첨부 API(`wiki-backend/.../attachment/AttachmentController.java`): `POST /api/wiki/pages/{pageId}/attachments`(임시 업로드) → `POST …/attachments/confirm`(본문 저장 시 확정, 미확정은 정리 대상), `GET /api/wiki/attachments/{id}`(Content-Disposition attachment 고정, nosniff), `GET …/{id}/inline`(SAFE_INLINE = png/jpeg/gif/webp/pdf만, 아니면 415, CORP same-origin, Cache private 60s), 버전 목록·복원, 삭제. MIME은 매직 바이트로 판별(`AttachmentMediaTypes.java`), 모르는 형식은 octet-stream. 상한 `WIKI_MAX_ATTACHMENT_MB` 기본 20. 저장소 `WIKI_STORAGE_WRITE_BACKEND` local|s3(운영은 s3mock — 49 N7 별건).
- 게이트웨이 `wiki-long` 라우트(60s)에 첨부 업로드·confirm·export·import가 묶여 있음(`gateway-server/src/main/resources/application.yml`).
- 프론트 지시자 선례: `editor/extensions/bookmarkCard.ts`(리프 지시자 ↔ TipTap 노드 왕복, 한 줄 전체만 매칭), `components/MarkdownView.tsx`(remark-directive, `md-properties-report`·`md-excerpt-include`·`md-mermaid` 분기, ALM 이슈 카드 렌더 존재), `components/ContentMacros.tsx`, 슬래시 메뉴 `editor/extensions/slashMenu.ts`(현재 항목: 제목·목록·패널 5종·토글·코드·구분선·표·목차·상태·페이지 속성·속성 보고서·발췌·수식·Mermaid·라벨별 목록·최근 업데이트·ALM 이슈·이미지·이모지).
- 이미지 업로드: 에디터 붙여넣기·드롭 → `uploadAttachment` → 본문 `![](attachment:…)` 경로(확인 필요: 정확한 URL 형식은 `editor/` CLAUDE.md).
- nginx `infra/nginx/default.conf`: 상위 보안 헤더(CSP) **없음**(주석 281 — 생기면 location add_header 상속 끊김 주의). 따라서 CSP는 wiki-backend 응답 헤더로 거는 것이 자연스럽다.
- 공동 편집: collaboration-service 2노드 healthy, wiki-front 빌드 플래그 꺼짐(49 N1).
- agent-service MCP 도구에 `create_page`·`update_page`·`append_to_page`·`find_pages`는 있고 첨부 업로드 도구는 없음.
- 마이그레이션 최신 번호는 착수 직전 `ls wiki-backend/src/main/resources/db/migration`(V45까지 확인됨, 11-01 이후 추가 가능).
- 운영 측정(49 §1-2): 위키 조회 평균 150ms 이하, DB 12MB — 성능 제약은 없음.

## 결정 대기(❓) — 기획이 질문으로 정리, 임의 확정 금지
1. `WIKI_HTML_EMBED` 기본값(static 권장)과 `scripts` 모드에서 허용 범위(폼 제출·팝업·top navigation은 항상 금지).
2. 서명 URL 계약: 만료(예 5분), 서명 키(내부 토큰 재사용 vs 전용), 쿠키 완전 미사용 여부, 별도 호스트 서빙 옵션(`WIKI_FILES_HOST`?).
3. HTML 번들 zip 구조 제한(index.html 필수, 상한 크기·파일 수, 허용 확장자).
4. W12 데이터 소스: 본문 표 id 참조 방식(표에 id가 없음 — 지시자 안에 데이터 인라인 vs 바로 위 표 참조 vs `:::properties` 집계).
5. W11 편집기 컴포넌트 위치: wiki-front 내부 vs `@chanho/react`(ALM 재사용) vs 새 공용 패키지.
6. W11 저장 포맷: React Flow JSON 그대로 vs 자체 중립 스키마(draw.io 가져오기·IR 호환 고려).
7. W8 외부 임베드 allowlist 도메인 목록·도입 여부(기존 ❓).
8. 공개 docs 인스턴스에서 `scripts` 모드 허용 여부(권장: docs는 항상 static).

## 산출물 파일
- `10_planner_spec.md` — 기획(문제·사용자·범위·유저스토리+AC·MoSCoW·영향 리포·열린 결정)
- `20_designer_spec.md` — 디자이너(화면 구성 명세·DS 토큰/컴포넌트·접근성·다크·레퍼런스 근거)
- `30_backend_contract.md` / `31_frontend_contract.md` / `32_ops_contract.md` — 계약·마이그레이션·스위치·CSP·게이트웨이
- `40_review.md` — 리뷰어 설계 검토
- 최종: Obsidian `plans/2026-11-08-wiki-rich-content-design.md`(통합) — 오케스트레이터가 병합
