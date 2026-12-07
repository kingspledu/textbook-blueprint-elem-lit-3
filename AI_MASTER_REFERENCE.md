# AI MASTER REFERENCE — 「초등 문해력 한 문장 정리의 힘 기본편 3권」 판본 재현 운영 지침

이 문서는 원본 PDF 없이도 `textbook-blueprint/` 내부의 구조화된 JSON과 고정 템플릿만으로 동일 판본 규격의 신규 초등 문해력 교재를 제작하기 위한 기준 명세다.

## 1. 기준 데이터 위치
- 원본 범위 및 메타데이터: `source/source_manifest.json`, `source/page_map.json`
- 책·주차 구조: `architecture/book_architecture.json`, `architecture/week_structure.json`
- 페이지 템플릿 및 컴포넌트: `architecture/page_templates.json`, `architecture/component_library.json`
- 학습 구조 및 생성 규칙: `architecture/learning_structure.json`, `architecture/content_generation_rules.json`
- 디자인 시스템: `design/colors.json`, `design/typography.json`, `design/page_geometry.json`
- JSON 스키마: `schemas/page.schema.json`, `schemas/lesson.schema.json`, `schemas/answer.schema.json`, `schemas/asset.schema.json`
- 주석 레이어(46쪽 형광펜·필기 분리): `annotations/scan_annotations.json`
- 검증 및 렌더링 엔진: `engine/content_validator.py`, `engine/layout_renderer.py`

## 2. 필수 준수 규칙
1. **구조 우선**: `4주 × (주간 안내 1쪽 + (지문 1쪽 + 노트 정리 1쪽) × 5일 + 쉬어가기 1쪽) = 48쪽` 공식을 유지한다.
2. **원본/신규 분리**: `source/`는 읽기 전용이며 신규 콘텐츠는 반드시 `generated/` 아래에만 저장한다.
3. **고정 판면**: `566.4pt × 835.4pt`(세로형, 비율 0.678). 텍스트 넘침 발생 시 폰트 크기나 여백을 임의로 줄이지 말고 문장을 간결하게 재작성한다.
4. **교육 정합성**: 문단 수 = 중심 내용 찾기 표의 문단 행 수(마지막 `전체` 행 필수), 음절 칸 수 = 정답 글자 수(공백 제외).
5. **저작권 분리**: 원본 표지·캐릭터·사진(`assets/photographs/SRC_*`)은 참조 전용이며 신규 교재 출판 시 신규 제작 또는 라이선스 에셋으로 교체한다.
6. **누락 페이지 처리**: 책 9~44쪽 본문은 원본 PDF에 없으므로 임의로 복원하지 않는다.

## 3. 실사 고정 이미지·캐릭터 생성 파이프라인
신규 교재용 삽화·인물 이미지는 아래 2개 메타 규격을 표준으로 사용한다.
- **캐릭터 일관성 메타 (실사 고정)**: https://kingspledu.github.io/character-consistency-meta/
  - 본 교재 전용 페이지: `character-consistency.html` / 바이블 데이터: `design/characters.json` (8인 실사 캐스트, 16:9 단독 턴어라운드 시트 + cm 키 비교 라인업)
- **삽화 생성 파이프라인 메타 (2×2 · 우측 14% 워터마크 여백 · Aside 6탭 순환)**: https://kingspledu.github.io/reading-illustration-pipeline-meta/
  - **Aside Google Flow 6탭 순환 & 자동 우회**: `engine/aside_flow_6tab_pipeline.js` — Aside에 열려 있는 Google Flow 6개 탭(1→2→…→6)을 2.5~4.2초 랜덤 지터로 순환하고, 최상단 타일(`[role="group"]` index 0)만 감시하며, Rate Limit/실패 시 해당 탭을 10분 쿨다운 후 다음 정상 탭에서 즉시 자동 재시도한다.
  - **우측 14% 워터마크 격리 2×2 시트 & 자동 분할**: 16:9 캔버스 좌측 86%에 2×2 4패널, 우측 14%에 순백(`#FFFFFF`) 여백을 배치해 워터마크를 우측 여백에만 격리한 뒤 `engine/crop_2x2_sheets.py`로 자동 절단·4분할한다(워터마크 침범 0%).
  - 본 교재 28장면(7시트) 배치 명세: `design/illustration_pipeline.json` (28/28장면 생성·크롭 완료)

