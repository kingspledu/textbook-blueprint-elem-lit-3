# VALIDATION RULES — EDITION REPRODUCTION QA

Every newly generated textbook package MUST pass all 5 automated validation gates (`engine/validator.js` + `data/schemas/*.schema.json`):

1. **Structural Gate**:
   - Exact page count and sequence match the target unit/book blueprint.
   - Every page references a valid `layout_id` and `unit_id`.
2. **Schema Gate**:
   - Original archive passes `original_textbook.schema.json` and `page.schema.json`.
   - New content package passes `content.schema.json`.
3. **Content Quantity Gate**:
   - Day Opener has `key_words.length === 10` sorted strictly A–Z.
   - Day Opener has `2 <= essential_expressions.length <= 5`.
   - Dialogue has `10 <= turns.length <= 14`.
   - Drill has `6 <= cues.length <= 20`.
4. **Overflow & Typography Gate**:
   - No Key Word example exceeds 75 characters.
   - No Dialogue turn exceeds 110 characters.
   - Rendered DOM height inside the `182 × 257 mm` page container does not overflow (`scrollHeight <= clientHeight`).
5. **Cross-Page Dependency Gate**:
   - Review Day `This Week's Key Words` matches the union of Days 1–4 Key Words with zero missing or extra words.
