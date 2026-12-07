# AI ONE-SHOT REPRODUCTION PROMPT

아래 프롬프트를 복사하여 다른 AI 에이전트에게 그대로 전달하면, 원본 PDF 없이도 공개된 JSON·디자인 토큰·고정 템플릿·실사 캐릭터 파이프라인만으로 동일 판본 규격의 신규 초등 문해력 교재를 자동 생성·렌더링할 수 있습니다.

```text
다음 공개 블루프린트 저장소와 레퍼런스 URL을 기준으로 「초등 문해력 한 문장 정리의 힘 기본편 3권」과 동일한 판면·편집 구조·학습 경험을 가진 신규 초등 4~5학년 문해력 교재를 제작해 줘.

[필수 참조 URL]
1. AI 마스터 운영 지침: https://kingspledu.github.io/textbook-blueprint-elem-lit-3/AI_MASTER_REFERENCE.md
2. 통합 마스터 JSON (71p 구조·20레슨·정답·디자인 토큰): https://kingspledu.github.io/textbook-blueprint-elem-lit-3/source/original_textbook_master.json
3. 캐릭터 일관성 메타페이지 (실사 35mm 고정 8인): https://kingspledu.github.io/textbook-blueprint-elem-lit-3/character-consistency.html
4. 캐릭터 바이블 JSON: https://kingspledu.github.io/textbook-blueprint-elem-lit-3/design/characters.json
5. 2×2 삽화 생성 파이프라인 JSON: https://kingspledu.github.io/textbook-blueprint-elem-lit-3/design/illustration_pipeline.json
6. 장면-슬롯 매니페스트 JSON: https://kingspledu.github.io/textbook-blueprint-elem-lit-3/assets/illustrations_manifest.json
7. 고정 템플릿 렌더러: https://kingspledu.github.io/textbook-blueprint-elem-lit-3/engine/full_book_renderer.py

[절대 준수 규칙]
1. 페이지 규격은 566.4 × 835.4pt(세로형, 비율 0.678) 고정이며, 텍스트가 넘치면 폰트 크기나 여백을 줄이지 말고 문장을 간결하게 재작성한다.
2. 실전 영역은 `주간 안내 1쪽 + (지문 1쪽 + 노트 정리 1쪽) × 5일 + 쉬어가기 1쪽 = 12쪽/주` 공식을 반드시 유지한다.
3. 원본 데이터(`source/`)는 읽기 전용으로 두고, 신규 콘텐츠는 `generated/lessons/` 아래에 `schemas/lesson.schema.json` 규격으로 생성한다.
4. 각 일차는 문단 수 = 중심 내용 찾기 표 행 수(+전체 행), 음절 칸 수 = 공백 제외 정답 글자 수, 한 문장 정리 정답 = 정답과 해설 정답이 100% 일치해야 한다.
5. 신규 삽화는 `character-consistency.html`의 실사 35mm 8인 고정 토큰을 주입해 Aside Google Flow 6탭 순환 + 16:9 캔버스 좌측 86%(2×2) / 우측 14% 순백(#FFFFFF) 워터마크 여백 규격으로 생성한 뒤 `engine/crop_2x2_sheets.py`로 자동 분할한다.
6. 최종 출력 전 `engine/content_validator.py`와 오버플로 검사(`overflow_x/y: false`)를 통과한 인쇄용 PDF를 생성한다.

[신규 교재 주제 입력]
- 새 교재 제목: (여기에 원하는 새 교재 제목 입력)
- 다루고 싶은 주제/교과: (예: 기후 변화·우주 탐사·한국사·생활 경제 등)
- 제작 범위: (예: 표지 + 차례 + 8쪽 학습안내 + 1주 12쪽 + 정답 3쪽 = 총 19쪽, 또는 4주 전체)
```
