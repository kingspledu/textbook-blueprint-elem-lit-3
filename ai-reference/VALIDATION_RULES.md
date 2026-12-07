# VALIDATION RULES — Edition Fidelity Verification Checklist

Every generated textbook payload MUST pass all 5 validation gates in `engine/validator.js`:

## Gate 1: Structural Integrity
- Total page count == `256` (or exact unit page count for single-unit builds, e.g., `14` pages for Unit 1).
- Every `page_id` (`PAGE_001`–`PAGE_256`) exists in exact ascending order with matching `layout_id`.
- Every unit contains all 5 pedagogical stages in canonical order.

## Gate 2: Design Token & Geometry Compliance
- Page dimensions locked to `210.0 mm × 297.0 mm` (`±0.1 mm`).
- Margins locked to `25 mm` left/right, `20 mm` top, `18 mm` bottom.
- Only approved color tokens from `data/design/colors.json` and typography scales from `data/design/typography.json`.

## Gate 3: Content Slot Count & Length Compliance
- `objectives.length === 3` on every Unit Opener Left.
- `word_bank.length === cloze_blank_count === 8` on Writing Cloze pages.
- `scrambled_items.length === original_count` and `error_items.length === original_count`.
- Every text slot length `<= max_chars` (zero text overflow or clipping).

## Gate 4: JSON Schema Compliance
- `original_textbook_master.json` passes `original_textbook.schema.json`.
- Every `page_NNN.json` passes `page.schema.json`.
- `components.json` passes `component.schema.json`.
- New content payload passes `content.schema.json`.

## Gate 5: Visual & Print Readiness
- Rendered page height equals `297 mm` with zero scrollbars or clipped footers.
- Running folio matches `printed_page` on every page (`even` left-aligned, `odd` right-aligned).
