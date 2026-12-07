# VALIDATION RULES

`engine/content_validator.py`가 아래 5개 영역을 자동 검증한다.

1. **구조 검증**: PDF 71페이지 고유 ID, 4주 × 5일(20개 지문·노트) + 4개 주간 안내 + 4개 쉬어가기 일치 여부.
2. **JSON Schema 검증**: `schemas/page.schema.json`, `lesson.schema.json`, `answer.schema.json`, `asset.schema.json` 통과 여부.
3. **교육 정합성 검증**: 문단 수 = 중심 내용 표 행 수, 음절 칸 수 = 정답 글자 수, 한 문장 정리 정답 = 정답과 해설 정답 일치 여부.
4. **레이아웃 오버플로 검증**: `engine/layout_renderer.py` 실행 시 모든 페이지에서 `overflow_x: false`, `overflow_y: false` 확인.
5. **시각 비교 검증**: 원본 스캔 이미지와 렌더링 PNG를 동일 비율로 나란히 비교(`reports/compare_*.png`).
