# AI MASTER REFERENCE — TEXTBOOK BLUEPRINT (Great Writing Foundations, 5th Ed.)

> **Mission**: Enable any AI system to produce a brand-new textbook with **100% identical edition specifications** (page count, layout coordinates, typography, color palette, component counts, and pedagogical cycle) **without ever viewing the original PDF**.

---

## 1. Canonical Book Identity
- **Book ID**: `BOOK_001`
- **Source Edition**: *Great Writing Foundations* (Fifth Edition), Keith S. Folse, National Geographic Learning
- **Total Pages**: `256` (PDF Pages `PAGE_001`–`PAGE_256`; Front Matter 13 pp., 14 Units 224 pp., Writer's Handbook 16 pp., Index 3 pp.)
- **Trim & Canvas Size**: `210.0 mm × 297.0 mm` (`595.0 pt × 842.0 pt`, A4 scan ratio `1 : 1.414`)
- **Pagination Formula**: For all main body & back matter pages (`PAGE_014`–`PAGE_256`), `pdf_page = printed_page + 12`.

---

## 2. Mandatory Reading Order for AI Agents
Before generating a single word of replacement content, load and obey these JSON specifications in order:
1. `data/architecture/book_architecture.json` — Macro book map (14 units + front/back matter)
2. `data/architecture/page_templates.json` — Fixed template IDs & coordinate zones
3. `data/design/design_tokens.json` & `data/design/styles.json` — Immutable colors, typography, spacing
4. `data/components/components.json` — Fixed component contracts & variable slot limits
5. `data/learning/learning_structure.json` — 5-stage unit pedagogy & CEFR A1–A2 progression
6. `data/original/pages/page_NNN.json` — Exact original text blocks, positions, and slot counts for the target page

---

## 3. Immutable Fixed Elements vs. Replaceable Variable Elements

| Category | FIXED (Never Modify) | VARIABLE (AI Generates New Content) |
|---|---|---|
| **Macro Structure** | 256 pages, 14 units, exact page sequence, 5-stage unit cycle | Unit themes, photographic subjects, characters, cultural contexts |
| **Page Geometry** | 210×297 mm, 25 mm margins, 160 mm content width, top bar (`y=8mm`) | Text inside variable slots (strictly within `max_chars`) |
| **Design System** | `#3B6E8C` teal, `#7D6E6B` taupe, `#6B8E78` AW badge, `#2C82A0` model blue | New illustrations / editorial photos fitting the exact image region box |
| **Component Counts** | Exact number of activities, blanks (8), scrambled items (5), error items (6) | New vocabulary words, example sentences, cloze paragraphs, error prompts |
| **Pedagogy** | Grammar scope & sequence (Units 1–14), 14 vowel phonics targets | Fresh domain contexts (e.g., Global Food, Space, Everyday Tech, Travel) |

---

## 4. Strict AI Generation Contract
1. **Never alter layout or CSS**: Output structured slot JSON matching `data/schemas/content.schema.json`. The deterministic rendering engine (`engine/renderer.js`) applies all coordinates, fonts, and colors.
2. **Never overflow a slot**: If generated text exceeds `max_chars` or line budget, rewrite the content more concisely—never shrink fonts or expand boxes.
3. **Preserve exact item counts**: If `PAGE_024` has 5 scrambled sentences and 6 error-correction items (with item 1 pre-solved as a blue model), your replacement must have exactly 5 and 6 items.
4. **Maintain CEFR A1–A2 readability**: Match sentence length bands defined in `data/learning/sentence_rules.json`.
5. **Run automated validation**: Pass `engine/validator.js` with `0` structural, slot-count, or overflow errors before PDF export.
