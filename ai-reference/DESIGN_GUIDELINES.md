# DESIGN GUIDELINES — SDA TEAL & SLATE EDITORIAL SYSTEM

## 1. Measured Color Palette (`data/design/colors.json`)

| Token | Hex | Usage |
|---|---|---|
| `brand.teal.dark` | `#539892` | Dialogue arrow badges, vertical bars, headings, Review Day headers |
| `brand.teal.primary` | `#59A9A2` | Primary brand accent, boxed initial letters, section numerals |
| `brand.teal.cover` | `#6FB0AE` | Cover title & horizontal ribbon |
| `brand.teal.badge` | `#84BFBE` | Day Opener square badge fill |
| `brand.teal.tint` | `#CFE9E8` | TOC day stripe, subtle margin accent |
| `neutral.ink` | `#1E2426` | Primary English & Korean body text |
| `neutral.charcoal` | `#343D40` | Section headers (ALL CAPS) & bold speakers |
| `neutral.slate` | `#5A6569` | Italic subtitles, setting lines, captions |
| `neutral.footer_circle` | `#7A8285` | Circular folio number badge fill |
| `neutral.border` | `#8FB8B4` | 1pt horizontal rules & rounded dialogue card border |

## 2. Typography (`data/design/typography.json`)
- **Display / Headers (EN)**: Century Gothic (fallback: Poppins, Montserrat, sans-serif)
- **Body / Drills / Dialogues (EN)**: Helvetica Neue (fallback: Arial, Inter, sans-serif) — `10.5 pt`, line-height `1.55–1.65`
- **Body (KO)**: Noto Sans KR / Malgun Gothic — `10 pt`, line-height `1.70`

## 3. Grid & Recto/Verso Folio Rules (`data/design/grid_system.json`)
- **Trim**: `182 × 257 mm` (JIS B5)
- **Margins**: Top `18 mm`, Bottom `18 mm`, Inner `20 mm`, Outer `16 mm`
- **Even Pages (Verso)**: Footer at bottom-left `[Circle Page#] UNIT · N`
- **Odd Pages (Recto)**: Footer at bottom-right `UNIT · N [Circle Page#]`
