# TEXTBOOK BLUEPRINT — 「초등 문해력 한 문장 정리의 힘 기본편 3권」

원본 스캔 PDF(71페이지)를 전수 분석하여 **원본 PDF 없이도 동일 판본 규격(`566.4 × 835.4pt`)의 신규 초등 문해력 교재를 100% 재현**할 수 있도록 구축한 공개 블루프린트·JSON 데이터베이스·고정 템플릿 렌더러·실사 35mm 캐릭터/삽화 파이프라인·AI 레퍼런스 웹사이트입니다.

## 공개 웹페이지 (GitHub Pages)
- **메인 AI 레퍼런스 웹사이트 (14개 메뉴):** https://kingspledu.github.io/textbook-blueprint-elem-lit-3/
- **본 교재 전용 캐릭터 일관성 메타페이지 (실사 35mm 고정 8인 + 키 비교 라인업):** https://kingspledu.github.io/textbook-blueprint-elem-lit-3/character-consistency.html
- **전 9종 페이지 + 도식별 SVG 통합 쇼케이스 PDF (14p · 오버플로 0건):** https://kingspledu.github.io/textbook-blueprint-elem-lit-3/reports/repro_complete_showcase.pdf
- **외부 AI 원샷 재현 프롬프트:** https://kingspledu.github.io/textbook-blueprint-elem-lit-3/AI_ONESHOT_PROMPT.md
- **원본 판본 분석 명세서 전문:** https://kingspledu.github.io/textbook-blueprint-elem-lit-3/TEXTBOOK_BLUEPRINT_SPEC.md

## 핵심 완료 내역
1. **원본 71페이지 전수 매핑 & 20개 학습 단위 직접 시각 추출 (`source/`)**
   - `source/page_map.json` (71p), `source/source_manifest.json`, `source/front_matter.json`
   - 실전 1~4주 **20개 레슨(`W01D01`~`W04D05`)**, **쉬어가기 4종(`W01_break`~`W04_break`)**, **정답·도움말 20종(`answer_W01D01`~`W04D05`)**
   - 통합 마스터: `source/original_textbook_master.json`, `source/answer_key/answer_master.json` (**111/111 JSON Schema & 정합성 PASS**)
   - 누락 구간(책 9~44쪽 기초·연습 본문) 및 불일치(62쪽 차례/본문 제목 차이, 46쪽 형광펜 주석 레이어) 투명 분리 보존
2. **구조·디자인·스키마 (`architecture/`, `design/`, `schemas/`, `annotations/`)**
   - 4주 × 5일 배열 공식, 템플릿 12종, 컴포넌트 23종, 150 DPI 스캔 샘플링 보정 HEX 색상 토큰, 타이포그래피·기하 규격, JSON Schema 4종
3. **실사 35mm 고정 캐릭터 & Aside Google Flow 6탭 2×2 삽화 파이프라인**
   - 8인 실사 캐릭터 바이블(`design/characters.json`), 8/8 16:9 단독 턴어라운드 시트 + 8인 키 비교 라인업(`assets/characters/`)
   - 2×2(좌 86%) + 우측 14% 순백(`#FFFFFF`) 워터마크 격리 시트 7장(`assets/raw_sheets/`) → **28/28장면 자동 4분할 크롭**(`assets/illustrations/S001.png`~`S028.png`, 워터마크 침범 0%)
   - `assets/illustrations_manifest.json`, `engine/aside_flow_6tab_pipeline.js`, `engine/crop_2x2_sheets.py`
4. **고정 템플릿 PDF/PNG 렌더러 & 검증 엔진 (`engine/`, `reports/`, `generated/`)**
   - `engine/full_book_renderer.py`: 표지·차례·8쪽 4컷·주간 안내·지문·노트 정리(분류도·벤다이어그램·순서도 SVG)·쉬어가기(실사 3장면/가로세로 퍼즐)·정답 표지·2단 정답지 전 9종 출력
   - `generated/lessons/GEN_W01D01_desert.json` → `generated/pages/GEN_W01D01_desert.pdf` (원본과 완전 분리된 신규 지문 + 생성 실사 `S026.png` 교체 검증)
   - `engine/content_validator.py`, `engine/build_master_database.py`, `engine/verify_site.py`

## 로컬 실행 및 검증
```powershell
python engine/build_master_database.py
python engine/content_validator.py
python engine/full_book_renderer.py
python engine/verify_site.py
```
