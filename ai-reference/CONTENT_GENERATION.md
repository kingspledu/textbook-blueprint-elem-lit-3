# CONTENT GENERATION INSTRUCTIONS — Slot-by-Slot Rules

## Core Principle
Replace **theme, lexis, characters, sentences, paragraphs, and photos** while preserving **100% of structural slot counts, grammar targets, phonics targets, and character budgets**.

## Slot Budgets & Pedagogical Rules
1. **Unit Opener (`COMP_UNIT_OPENER_LEFT` & `RIGHT`)**
   - `unit_title`: 1–5 words matching the grammar target (e.g., `Sentences`).
   - `objectives`: Exactly **3 bullets** — Bullet 1: Grammar skill; Bullet 2: Phonics/spelling target; Bullet 3: New thematic writing topic.
   - `freewrite_prompt`: Single imperative sentence (`Write five sentences about ...`, <= 16 words).
2. **Grammar Explanation & Table (`COMP_GRAMMAR_EXPLANATION`, `COMP_GRAMMAR_TABLE`)**
   - Keep rules under 70 words; bold target grammar words in example sentences.
   - Table must keep the exact column count (e.g., `SENTENCE | SUBJECT | VERB`) and row count (3–6 rows).
3. **Vocabulary Grid (`COMP_VOCAB_GRID`)**
   - Maintain the exact vowel sound target for the unit (e.g., Unit 1 = `/æ/` as in *cat*).
   - Supply 30–36 words sorted alphabetically per spelling group; tag 2–4 Academic Word List items with `AW`.
4. **Scrambled Sentences (`COMP_SCRAMBLED_SENTENCES`)**
   - Exactly **5 items**, each with 3–5 slash-separated chunks (` / `), 5–9 words total, recycling unit vocabulary.
5. **Error Correction (`COMP_ERROR_CORRECTION`)**
   - Exactly **6 items**. Item 1 is the solved model showing the error sentence, `(N)` error count, and corrected blue sentence. Items 2–6 each include `(1)` or `(2)` matching the exact number of planted errors.
6. **Cloze Paragraph (`COMP_WORD_BANK_PARAGRAPH`)**
   - Exactly **8 words** in an alphabetical 4×2 Word Bank matching **8 numbered blanks** (`1`–`8`) in a cohesive 6–8 sentence paragraph with a short centered title.
