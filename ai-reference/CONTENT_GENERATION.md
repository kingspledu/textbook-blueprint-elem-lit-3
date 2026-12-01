# CONTENT GENERATION RULES

## 1. Slot Budgets & Strict Constraints

| Component | Fixed Rule | Character / Word Budget |
|---|---|---|
| `CMP_ESSENTIAL_EXPRESSIONS` | 2–5 items per Day | ≤ 85 chars per expression |
| `CMP_KEYWORDS_GRID` | **Exactly 10 words** per Day, strict A–Z alphabetical | Word: 1–2 words; Example: 4–10 words (≤ 75 chars) |
| `CMP_DIALOGUE_BOX` | 2 speakers, **10–14 turns** | ≤ 110 chars per turn (avg 8 words) |
| `CMP_DRILL_SUBSTITUTION` | 1 model + **6–20 numbered cues** | ≤ 90 chars per cue |
| `CMP_REVIEW_KEYWORDS` | 4 Day groups × 10 words = **40 words** | Must match Day 1–4 Key Words 100% |

## 2. Pedagogical Rules (Audio-Lingual Progression)
- **CEFR Level**: Maintain Level 1 (`CEFR A1`) vocabulary and sentence simplicity.
- **Inductive Grammar**: Teach grammar through model + substitution/response cues, NOT long abstract explanations.
- **Cross-Page Synchronization**: Generating a new Unit MUST automatically propagate all 40 Day 1–4 Key Words into Day 5 `This Week's Key Words`, and all Essential Expressions into Day 5 `This Week's Essential Expressions`.
- **Overflow Policy**: Never shrink font sizes or break page boundaries. Regenerate concise text to fit the fixed slot.
