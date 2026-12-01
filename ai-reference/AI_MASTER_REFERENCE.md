# AI MASTER REFERENCE — TEXTBOOK BLUEPRINT
## Source Edition: *You Too Can Speak English (New Edition, Level 1)* — SDA Books

> **Mission**: Enable any AI agent to generate a brand-new English conversation textbook with **100% identical edition geometry, typography, component counts, and pedagogical progression** — without ever viewing the original PDF.

---

## 1. Authoritative Data Sources

| Layer | File Path | Purpose |
|---|---|---|
| Master Original Text | `data/original/original_textbook_master.json` | Complete 101-page verbatim text, block coordinates (mm & %), styles, and canonical reading order |
| Per-Page JSONs | `data/original/pages/page_001.json` … `page_101.json` | Individual page blueprints with slot IDs & bounding boxes |
| Unit Rollups | `data/original/units/unit_001.json`, `unit_002.json` | Aggregated vocabulary, expressions, dialogues, drills by Unit & Day |
| Search Index | `data/original/text_index.json` | 1,580 indexed blocks & 1,567 tokens |
| Book Architecture | `data/architecture/book_architecture.json` | 5-day unit cycle, macro structure, fixed vs. variable contract |
| Page Templates | `data/architecture/page_templates.json` | 11 canonical page layouts with mm zone coordinates & fixed slot counts |
| Dependency Map | `data/architecture/dependency_map.json` | Cross-page rollup constraints (Day 1–4 → Day 5 Review) |
| Design System | `data/design/design_tokens.json`, `colors.json`, `typography.json`, `grid_system.json`, `styles.json` | Measured SDA Teal palette, JIS B5 grid, 24 `STYLE_*` definitions |
| Component Library | `data/components/components.json`, `component_schemas.json` | 14 reusable components & strict item/character limits |
| Pedagogical Rules | `data/learning/learning_structure.json`, `vocabulary_rules.json`, `sentence_rules.json`, `grammar_rules.json`, `exercise_patterns.json` | Audio-lingual drill-to-conversation rules |
| JSON Schemas | `data/schemas/*.schema.json` | Automated structural validation |

---

## 2. Non-Negotiable Edition Laws (Fixed vs. Variable)

1. **NEVER alter layout geometry or design tokens** to fit longer generated text. If text overflows a slot's character budget, regenerate shorter text.
2. **Preserve exact trim & margins**: JIS B5 (`182 × 257 mm`), top/bottom `18 mm`, inner gutter `20 mm`, outer `16 mm`.
3. **Preserve exact unit cadence**:
   - `Unit Divider` → `Blank Verso` → **4 Instructional Days** → **1 Review Day** (5th day).
   - Every Day Opener MUST contain: **1 Teal Day Badge**, **1 Quote (`The Word of Life`)**, **2–5 Essential Expressions**, and **EXACTLY 10 alphabetical Key Words** with 1 example sentence each.
   - Every Dialogue page MUST contain: **Setting line**, **Grayscale Illustration (`w:80%, h:24%`)**, and **10–14 alternating speaker turns** inside a rounded `#8FB8B4` bordered box.
   - Every Review Day MUST contain the exact 4-part sequence: **(1) This Week's Essential Expressions**, **(2) This Week's Key Words (exact 40-word rollup)**, **(3) Q & A: Interview**, **(4) Stopwatch**.
4. **Separation of Concerns**: AI generates structured JSON matching `data/schemas/content.schema.json`. The deterministic rendering engine (`engine/renderer.js`) applies `templates/` and `design_tokens.json` to render print-ready pages.
