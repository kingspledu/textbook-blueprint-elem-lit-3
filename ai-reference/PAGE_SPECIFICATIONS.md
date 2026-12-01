# PAGE SPECIFICATIONS

Every page in the edition maps to one of **11 canonical page templates** (`data/architecture/page_templates.json`), normalized to **JIS B5 (`182 × 257 mm`)**.

## Core Instructional Templates

### 1. `LAYOUT_DAY_OPENER` (e.g., `PAGE_019`, `PAGE_026`, `PAGE_036`, `PAGE_061`, `PAGE_069`, `PAGE_081`)
- **Top Zone (`y: 12–48 mm`)**: Left teal badge (`UNIT · N` / `Day M`) + Right `The Word of Life:` quote.
- **Middle Zone (`y: 56–92 mm`)**: `Today's Essential Expressions` (2–5 bulleted patterns).
- **Main Zone (`y: 98–224 mm`)**: `Today's Key Words` — 2-column grid (32% bold bulleted word, 68% example sentence), **strictly 10 alphabetical entries**.
- **Footer (`y: 236–248 mm`)**: Folio circle + `UNIT · N`.

### 2. `LAYOUT_DIALOGUE` (e.g., `PAGE_027`, `PAGE_060`)
- **Running Header (`y: 10–18 mm`)**: `DAY · N` outer-aligned.
- **Section Header (`y: 18–36 mm`)**: Teal vertical accent bar + `DIALOGUE` + italic title + `➔ Setting: ...`.
- **Illustration Zone (`y: 38–102 mm`)**: Grayscale editorial scene illustration (`w: 146 mm, h: 64 mm`).
- **Dialogue Card (`y: 106–228 mm`)**: Rounded `#8FB8B4` border (`radius: 4 mm`), teal circular arrow icon, 2-column `Speaker:` / utterance text (**10–14 turns**).

### 3. `LAYOUT_DRILL` (25+ pages)
- **Section Header**: Large teal section numeral (`1`, `2`, `3`) + ALL CAPS drill type (`SUBSTITUTION`, `REPETITION`, `Q & A DRILL`, `RESPONSE DRILL`, `CHART DRILL`) + italic subtitle.
- **Model Zone (`y: 38–72 mm`)**: Arrow instruction + T/S or example sentence model.
- **Cue Zone (`y: 76–226 mm`)**: Numbered cue list (`1.`–`20.`), 1-column or 2-column grid.

### 4. `LAYOUT_REVIEW_DAY` / `LAYOUT_REVIEW_KEYWORDS` / `LAYOUT_REVIEW_INTERVIEW` / `LAYOUT_STOPWATCH`
- Exact 4-page sequence concluding every 5-day unit (`PAGE_054–057` in Unit 1, `PAGE_097–100` in Unit 2).
