# BOOK ARCHITECTURE SPECIFICATION

## 1. Macro Structure (Scanned Volume: Pages 001–101)

| Section | Unit ID | Scan Range | Printed Folio | Pedagogical Function |
|---|---|---|---|---|
| Front Matter | `FRONT_MATTER` | `001–009` | Unnumbered | Cover, Inside Cover, 인사말, Preface, Greetings, How to Study Dialogues (EN/KO), Suggestions (EN/KO) |
| Table of Contents | `CONTENTS` | `010–016` | Unnumbered | 7-Unit + Appendix overview (Note: Unit 4 TOC missing in source scan; Unit 5 TOC duplicated on scan 13 & 14) |
| Unit 1 | `UNIT_001` | `017–057` | `19–57` | Days 1–5: Introductions, Classroom English, Self-Introductions, Be-Verb & Adjectives, Singular/Plural, Functional Questions 1–8, Review Day 5 |
| Unit 2 | `UNIT_002` | `058–100` | `60–100` | Days 6–10: A Beautiful Day Dialogue, Nationalities, Occupations (Chart 1), Chart Drills, Functional Questions 9–12, Review Day 10 |
| Unit 3 Opener | `UNIT_003` | `101` | Unnumbered | Unit 3 divider page |

## 2. Source PDF Forensic Pagination Audit

Because `sda1단계001-101.pdf` is a physical book scan, the blueprint system preserves **both** physical `scan_index` (`PAGE_001..PAGE_101`) and reconstructed `canonical_reading_order_index`:

- **8 Swapped Scan Pairs**: `(40↔41)`, `(50↔51)`, `(52↔53)`, `(54↔55)`, `(60↔61)`, `(64↔65)`, `(80↔81)`, `(94↔95)`
- **2 Duplicate Scans**: Scan `14` (dup of `13`, Unit 5 TOC), Scan `43` (dup of `42`, printed p. 43)
- **Missing Printed Folio**: Printed page `42` (between scan 41 and 42), Unit 4 TOC
- **Rotated Landscape Scan**: Scan `59` (blank verso before Unit 2)
- **Handwritten Student Notes**: Separated cleanly into `handwritten_annotations` on scans `001` and `097`

## 3. Standard 5-Day Unit Blueprint

1. **Unit Divider** (`LAYOUT_UNIT_DIVIDER`) + **Blank Verso** (`LAYOUT_BLANK`)
2. **Days 1–4**: `Day Opener` → `Dialogue / Introductions` → `Controlled Drills (Substitution / Repetition / Q&A / Response / Chart)` → `Conversation / Functional Questions`
3. **Day 5 (Review Day)**: `1. This Week's Essential Expressions` → `2. This Week's Key Words` → `3. Q & A: Interview` → `4. Stopwatch`
