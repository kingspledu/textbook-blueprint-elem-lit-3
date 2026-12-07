# Textbook Blueprint — 초등 문해력 한 문장 정리의 힘 기본편 3권

원본 스캔 PDF(`초등문해력 한문장 정리의힘 기본편 3권-45페이지부터.pdf`, 71페이지)를 기반으로 판본 구조·디자인 시스템·원문 JSON·고정 템플릿 렌더링 엔진을 구축한 프로젝트입니다.

## 주요 디렉토리
- `source/`: 원본 범위 명세(`source_manifest.json`), 71페이지 매핑(`page_map.json`), 페이지별 JSON(`pages/`), 일차별 레슨 JSON(`lessons/`), 정답과 해설(`answer_key/`)
- `architecture/`: 책 전체 구조, 4주×5일 학습 구조, 페이지 템플릿 12종, 컴포넌트 라이브러리 23종, 학습 구조 및 콘텐츠 생성 규칙
- `design/`: 스캔 픽셀에서 샘플링한 색상 토큰(`colors.json`), 타이포그래피 역할(`typography.json`), 페이지 기하(`page_geometry.json`)
- `annotations/`: 46쪽 학습 길잡이 형광펜·원형·붉은 라벨 분리 레이어(`scan_annotations.json`)
- `schemas/`: JSON Schema 4종 (`page`, `lesson`, `answer`, `asset`)
- `generated/`: 원본과 완전 분리된 신규 콘텐츠 교체 테스트(`lessons/GEN_W01D01_desert.json`, `pages/GEN_W01D01_desert.pdf`)
- `engine/`: 페이지 맵 생성기(`build_page_map.py`), JSON 스키마·교육 정합성 검증기(`content_validator.py`), 고정 템플릿 HTML→PDF/PNG 렌더러(`layout_renderer.py`)
- `reports/`: 46~47쪽 원본 재현 PDF 및 원본 대비 나란히 비교 이미지(`compare_p046.png`, `compare_p047.png`)

## 실행 방법
```powershell
python engine/content_validator.py
python engine/layout_renderer.py
```
