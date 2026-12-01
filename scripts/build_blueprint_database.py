import os
import re
import json
from collections import Counter, defaultdict
from datetime import datetime

BASE_DIR = r"C:\Users\고보민\.gemini\antigravity\scratch\textbook-blueprint"
PAGES_DIR = os.path.join(BASE_DIR, "data", "original", "pages")
UNITS_DIR = os.path.join(BASE_DIR, "data", "original", "units")
ARCH_DIR = os.path.join(BASE_DIR, "data", "architecture")
DESIGN_DIR = os.path.join(BASE_DIR, "data", "design")
COMP_DIR = os.path.join(BASE_DIR, "data", "components")
LEARN_DIR = os.path.join(BASE_DIR, "data", "learning")
SCHEMA_DIR = os.path.join(BASE_DIR, "data", "schemas")

# Canonical trim size for SDA Level 1 textbook (standard B5 / 182x257 mm)
CANONICAL_W_MM = 182.0
CANONICAL_H_MM = 257.0

PAGE_TYPE_NORMALIZE = {
    "day_intro": "day_opener",
    "contents": "table_of_contents",
    "review_day_intro": "review_day",
    "qa_interview": "review_interview",
    "interview": "review_interview",
    "substitution": "drill",
    "practice": "drill",
    "vocabulary_and_role_play": "conversation",
}

STYLE_TO_LAYOUT = {
    "cover": "LAYOUT_COVER",
    "front_matter": "LAYOUT_FRONT_MATTER",
    "table_of_contents": "LAYOUT_TOC",
    "unit_divider": "LAYOUT_UNIT_DIVIDER",
    "day_opener": "LAYOUT_DAY_OPENER",
    "dialogue": "LAYOUT_DIALOGUE",
    "drill": "LAYOUT_DRILL",
    "conversation": "LAYOUT_CONVERSATION",
    "functional_questions": "LAYOUT_FUNCTIONAL_Q",
    "review_day": "LAYOUT_REVIEW_DAY",
    "review_keywords": "LAYOUT_REVIEW_KEYWORDS",
    "review_interview": "LAYOUT_REVIEW_INTERVIEW",
    "stopwatch": "LAYOUT_STOPWATCH",
    "blank": "LAYOUT_BLANK",
}

def save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def main():
    with open(os.path.join(BASE_DIR, "data", "original", "pdf_raw_inventory.json"), "r", encoding="utf-8") as f:
        inv = json.load(f)
    inv_map = {p["scan_index"]: p for p in inv["pages"]}

    pages = []
    for n in range(1, 102):
        fpath = os.path.join(PAGES_DIR, f"page_{n:03d}.json")
        with open(fpath, "r", encoding="utf-8") as f:
            p = json.load(f)

        # Normalize page_type while preserving original
        raw_pt = p.get("raw_page_type") or p.get("page_type", "unknown")
        norm_pt = PAGE_TYPE_NORMALIZE.get(raw_pt, raw_pt)
        p["raw_page_type"] = raw_pt
        p["page_type"] = norm_pt
        p["layout_id"] = STYLE_TO_LAYOUT.get(norm_pt, "LAYOUT_STANDARD")

        # Attach scan dimensions & image asset link
        im = inv_map[n]
        p["source_asset"] = {
            "asset_id": f"ASSET_PAGE_{n:03d}",
            "image_path": im["image_path"],
            "scan_width_pt": im["width_pt"],
            "scan_height_pt": im["height_pt"],
            "scan_width_mm": im["width_mm"],
            "scan_height_mm": im["height_mm"],
            "rendered_px": im["rendered_px"],
            "orientation": im["orientation"],
            "canonical_trim_mm": {"width": CANONICAL_W_MM, "height": CANONICAL_H_MM},
        }

        # Enrich every text_block with mm coordinates & slot_id
        comp_counter = Counter()
        for idx, blk in enumerate(p.get("text_blocks", []), start=1):
            ctype = blk.get("component_type", "body_text")
            comp_counter[ctype] += 1
            blk["slot_id"] = f"{p['layout_id']}__{ctype.upper()}_{comp_counter[ctype]:02d}"
            pct = blk.get("position_pct") or {"x": 10, "y": 10, "w": 80, "h": 5}
            blk["position_mm"] = {
                "x": round(pct.get("x", 0) / 100.0 * CANONICAL_W_MM, 1),
                "y": round(pct.get("y", 0) / 100.0 * CANONICAL_H_MM, 1),
                "width": round(pct.get("w", 0) / 100.0 * CANONICAL_W_MM, 1),
                "height": round(pct.get("h", 0) / 100.0 * CANONICAL_H_MM, 1),
                "unit": "mm",
            }
            if not blk.get("normalized_text"):
                blk["normalized_text"] = re.sub(r"\s+", " ", blk.get("original_text", "")).strip()

        # Enrich visual_elements with asset_id and position_mm
        for vidx, vis in enumerate(p.get("visual_elements", []), start=1):
            vis["asset_id"] = f"VIS_P{n:03d}_{vidx:02d}"
            vpct = vis.get("position_pct") or {"x": 10, "y": 10, "w": 80, "h": 20}
            vis["position_mm"] = {
                "x": round(vpct.get("x", 0) / 100.0 * CANONICAL_W_MM, 1),
                "y": round(vpct.get("y", 0) / 100.0 * CANONICAL_H_MM, 1),
                "width": round(vpct.get("w", 0) / 100.0 * CANONICAL_W_MM, 1),
                "height": round(vpct.get("h", 0) / 100.0 * CANONICAL_H_MM, 1),
                "unit": "mm",
            }

        pages.append(p)

    # Reconstruct canonical reading order (fixing swapped pairs & marking duplicates)
    duplicate_scans = {14: 13, 43: 42}
    swap_pairs = [(40, 41), (50, 51), (52, 53), (54, 55), (60, 61), (64, 65), (80, 81), (94, 95)]
    swap_map = {}
    for a, b in swap_pairs:
        swap_map[a] = b
        swap_map[b] = a

    canonical_sequence = []
    visited = set()
    for n in range(1, 102):
        if n in visited:
            continue
        if n in swap_map and swap_map[n] > n:
            b = swap_map[n]
            # Put b before a so printed page order is ascending
            canonical_sequence.append(b)
            canonical_sequence.append(a := n)
            visited.add(n)
            visited.add(b)
        else:
            canonical_sequence.append(n)
            visited.add(n)

    order_rank = {}
    rank = 0
    for sc in canonical_sequence:
        if sc in duplicate_scans:
            order_rank[sc] = None
        else:
            rank += 1
            order_rank[sc] = rank

    # Write updated per-page JSONs with canonical_reading_order_index & anomaly flags
    for p in pages:
        sc = p["scan_index"]
        p["canonical_reading_order_index"] = order_rank[sc]
        p["is_duplicate_scan"] = sc in duplicate_scans
        p["duplicate_of_scan_index"] = duplicate_scans.get(sc)
        p["is_swapped_scan"] = sc in swap_map
        save_json(os.path.join(PAGES_DIR, f"page_{sc:03d}.json"), p)

    # Pagination audit summary
    printed_nums = [p["printed_page_number"] for p in pages if p["printed_page_number"] is not None]
    missing_printed = [x for x in range(19, 101) if x not in set(printed_nums)]
    pagination_audit = {
        "total_scanned_pages": len(pages),
        "unique_logical_pages": rank,
        "swapped_scan_pairs": [{"scan_a": a, "scan_b": b, "printed_a": pages[a-1]["printed_page_number"], "printed_b": pages[b-1]["printed_page_number"]} for a, b in swap_pairs],
        "duplicate_scans": [{"scan_index": k, "duplicate_of": v, "printed_page_number": pages[k-1]["printed_page_number"], "note": "Duplicate scan in source PDF"} for k, v in duplicate_scans.items()],
        "missing_printed_pages_in_range_19_100": missing_printed,
        "missing_toc_units": ["UNIT 4 (omitted between scan 12 Unit 3 TOC and scan 13 Unit 5 TOC)"],
        "landscape_rotated_scans": inv["landscape_pages"],
        "blank_pages": [p["scan_index"] for p in pages if p["is_blank"]],
        "pages_with_handwritten_annotations": [p["scan_index"] for p in pages if p.get("handwritten_annotations")],
    }

    # 1. book_metadata.json
    total_blocks = sum(len(p["text_blocks"]) for p in pages)
    total_chars = sum(len(b["original_text"]) for p in pages for b in p["text_blocks"])
    total_visuals = sum(len(p.get("visual_elements", [])) for p in pages)
    book_metadata = {
        "book_id": "SDA_YTCSE_L1_NE",
        "book_title": "You Too Can Speak English (New Edition) — Level 1",
        "series_title": "You Too Can Speak English",
        "edition": "New Edition",
        "level": 1,
        "publisher": "SDA BOOKS (SDA 삼육외국어학원)",
        "original_copyright_basis": "Modern English Series - Cycle One, Seido Foundation, Japan (1985)",
        "languages": ["en", "ko"],
        "source_pdf": {
            "file_name": inv["source_file"],
            "file_size_bytes": inv["file_size_bytes"],
            "total_pages": inv["total_pages"],
            "is_scanned_pdf": True,
            "producer": inv["pdf_metadata"].get("producer", "mlkit"),
            "canonical_trim_mm": {"width": CANONICAL_W_MM, "height": CANONICAL_H_MM, "standard": "JIS B5"},
        },
        "coverage": {
            "scanned_range": "001-101",
            "units_covered": ["FRONT_MATTER", "CONTENTS", "UNIT_001", "UNIT_002", "UNIT_003 (divider only)"],
            "total_units_in_full_book": 7,
            "days_per_unit": 5,
            "class_period_minutes": 50,
            "course_duration": "2-month course (35 class periods + appendix)",
        },
        "extraction_stats": {
            "total_pages_transcribed": len(pages),
            "completion_rate_pct": 100.0,
            "total_text_blocks": total_blocks,
            "total_characters": total_chars,
            "total_visual_elements": total_visuals,
            "extraction_method": "gemini_direct_vision",
            "generated_at": datetime.now().isoformat(),
            "schema_version": "1.0.0",
        },
        "pagination_audit": pagination_audit,
    }
    save_json(os.path.join(BASE_DIR, "data", "original", "book_metadata.json"), book_metadata)

    # 2. original_textbook_master.json
    master = {
        "schema_version": "1.0.0",
        "book_id": book_metadata["book_id"],
        "book_title": book_metadata["book_title"],
        "source": book_metadata["source_pdf"],
        "metadata": book_metadata,
        "canonical_reading_order_scan_indices": [sc for sc in canonical_sequence if sc not in duplicate_scans],
        "pages": pages,
    }
    save_json(os.path.join(BASE_DIR, "data", "original", "original_textbook_master.json"), master)

    # 3. Unit JSONs
    unit_groups = defaultdict(list)
    for p in pages:
        u = p["unit_id"]
        if u == "BLANK":
            # Assign blank verso to preceding unit context
            u = "UNIT_001" if p["scan_index"] < 58 else "UNIT_002"
        unit_groups[u].append(p)

    unit_file_map = {
        "FRONT_MATTER": "front_matter.json",
        "CONTENTS": "contents.json",
        "UNIT_001": "unit_001.json",
        "UNIT_002": "unit_002.json",
        "UNIT_003": "unit_003.json",
    }
    for uid, upages in unit_groups.items():
        upages_sorted = sorted(upages, key=lambda x: (x["canonical_reading_order_index"] or 9999, x["scan_index"]))
        days = defaultdict(list)
        vocab = []
        expressions = []
        dialogues = []
        drills = []
        for p in upages_sorted:
            if p["is_duplicate_scan"]:
                continue
            dkey = f"DAY_{p['day_number']:02d}" if p.get("day_number") else "UNASSIGNED"
            days[dkey].append(p["page_id"])
            blocks = p["text_blocks"]
            for i, b in enumerate(blocks):
                st = b.get("style_id", "")
                ct = b.get("component_type", "")
                if st == "STYLE_VOCAB_WORD" or ct == "vocab_word":
                    ex = ""
                    if i + 1 < len(blocks) and (blocks[i+1].get("style_id") == "STYLE_VOCAB_EXAMPLE" or blocks[i+1].get("component_type") == "vocab_example"):
                        ex = blocks[i+1]["normalized_text"]
                    vocab.append({
                        "word": b["normalized_text"].lstrip("•·- ").strip(),
                        "example_sentence": ex,
                        "day": p.get("day_number"),
                        "page_id": p["page_id"],
                        "printed_page": p["printed_page_number"],
                    })
                elif st == "STYLE_EXPRESSION_ITEM" or ct == "expression_item":
                    expressions.append({
                        "expression": b["normalized_text"].lstrip("•·- ").strip(),
                        "day": p.get("day_number"),
                        "page_id": p["page_id"],
                        "printed_page": p["printed_page_number"],
                    })
            if p["page_type"] == "dialogue":
                turns = []
                for b in blocks:
                    if b.get("component_type") in ("dialogue_text", "dialogue_turn") or b.get("style_id") == "STYLE_DIALOGUE_TEXT":
                        turns.append({"speaker": b.get("speaker"), "text": b["normalized_text"]})
                dialogues.append({
                    "page_id": p["page_id"],
                    "printed_page": p["printed_page_number"],
                    "day": p.get("day_number"),
                    "turns": turns,
                })
            if p["page_type"] in ("drill", "functional_questions", "conversation"):
                headers = [b["normalized_text"] for b in blocks if b.get("style_id") in ("STYLE_SECTION_HEADER", "STYLE_SECTION_SUBTITLE")]
                if headers:
                    drills.append({
                        "page_id": p["page_id"],
                        "printed_page": p["printed_page_number"],
                        "day": p.get("day_number"),
                        "page_type": p["page_type"],
                        "headers": headers,
                        "block_count": len(blocks),
                    })

        unit_obj = {
            "unit_id": uid,
            "page_count": len(upages_sorted),
            "page_ids": [p["page_id"] for p in upages_sorted],
            "printed_page_range": [
                min((p["printed_page_number"] for p in upages_sorted if p["printed_page_number"] is not None), default=None),
                max((p["printed_page_number"] for p in upages_sorted if p["printed_page_number"] is not None), default=None),
            ],
            "days": dict(days),
            "vocabulary_set": vocab,
            "essential_expressions": expressions,
            "dialogues": dialogues,
            "activities_and_drills": drills,
        }
        save_json(os.path.join(UNITS_DIR, unit_file_map.get(uid, f"{uid.lower()}.json")), unit_obj)

    # 4. text_index.json (searchable inverted + flat block index)
    entries = []
    word_freq = Counter()
    for p in pages:
        for b in p["text_blocks"]:
            txt = b["normalized_text"]
            entries.append({
                "page_id": p["page_id"],
                "scan_index": p["scan_index"],
                "printed_page": p["printed_page_number"],
                "unit_id": p["unit_id"],
                "day": p["day_number"],
                "page_type": p["page_type"],
                "block_id": b["block_id"],
                "component_type": b["component_type"],
                "style_id": b["style_id"],
                "text": txt,
            })
            for tok in re.findall(r"[A-Za-z][A-Za-z'-]{1,}|[가-힣]{2,}", txt.lower()):
                word_freq[tok] += 1

    text_index = {
        "total_indexed_blocks": len(entries),
        "unique_tokens": len(word_freq),
        "top_tokens": word_freq.most_common(120),
        "blocks": entries,
    }
    save_json(os.path.join(BASE_DIR, "data", "original", "text_index.json"), text_index)

    # 5. Architecture JSONs
    ptype_counts = Counter(p["page_type"] for p in pages)
    book_arch = {
        "book_id": book_metadata["book_id"],
        "macro_structure": [
            {"section": "Front Matter", "unit_id": "FRONT_MATTER", "scan_range": "001-009", "printed_range": "Unnumbered", "purpose": "Cover, inside cover, Korean foreword (인사말), English Preface, Greetings, How to Study Dialogues (EN/KO), Suggestions (EN/KO)"},
            {"section": "Table of Contents", "unit_id": "CONTENTS", "scan_range": "010-016", "printed_range": "Unnumbered", "purpose": "Full 7-unit + Appendix syllabus overview (Unit 4 TOC missing in scan; Unit 5 TOC duplicated)"},
            {"section": "Unit 1", "unit_id": "UNIT_001", "scan_range": "017-057", "printed_range": "19-57", "days": "Day 1 - Day 5", "purpose": "Introductions, Classroom English, Self-Introductions, Be-Verb & Adjectives, Singular/Plural, Functional Questions 1-8, Review Day 5"},
            {"section": "Unit 2", "unit_id": "UNIT_002", "scan_range": "058-100", "printed_range": "60-100", "days": "Day 6 - Day 10", "purpose": "A Beautiful Day Dialogue, Nationalities & Occupations, Chart 1/2/3 Drills, Be-Verb Q&A, Functional Questions 9-12, Review Day 10"},
            {"section": "Unit 3 (Opener)", "unit_id": "UNIT_003", "scan_range": "101-101", "printed_range": "Unnumbered", "purpose": "Unit 3 divider page marking boundary of PDF volume 1"},
        ],
        "unit_pattern": {
            "total_days_per_unit": 5,
            "pages_per_unit_avg": 40,
            "standard_day_sequence": [
                {"day_offset": 1, "role": "Unit Opener + Introductions/Dialogue + Controlled Substitution Drills + Guided Conversation"},
                {"day_offset": 2, "role": "Day Opener + Dialogue (or Core Pattern) + Substitution/Repetition Drills + Conversation"},
                {"day_offset": 3, "role": "Day Opener + Controlled Drills (Substitution / Chart / Response) + Functional Questions"},
                {"day_offset": 4, "role": "Day Opener + Expansion Drills (Contrary Adjectives / Plural / Q&A) + Functional Questions"},
                {"day_offset": 5, "role": "REVIEW DAY: (1) This Week's Essential Expressions, (2) This Week's Key Words, (3) Q&A Interview, (4) Stopwatch"},
            ],
        },
        "page_type_distribution": dict(ptype_counts.most_common()),
        "fixed_vs_variable_contract": {
            "fixed_elements": [
                "Total page count & exact page sequence per unit (Unit Divider + Blank Verso + 5 Days)",
                "JIS B5 trim size (182 x 257 mm) & asymmetric recto/verso footer placement",
                "Teal/Mint brand palette (#539892, #59A9A2, #97D3D2) & typographic hierarchy",
                "Day Opener structure: Teal Day Badge + Word of Life + 2-5 Essential Expressions + 10 Alphabetical Key Words with 1 example each",
                "Dialogue page structure: Section Header + Italic Subtitle + Setting line + Grayscale Illustration + Rounded Teal Dialogue Box (10-14 turns)",
                "Drill page structure: Numbered Section Header + Instruction + Model Box + Numbered Cues (6-20 items)",
                "Review Day 5/10 exact 4-part sequence: Essential Expressions -> Key Words -> Q&A Interview -> Stopwatch",
            ],
            "variable_elements": [
                "Unit theme & communicative situation (e.g., Travel, Business, Campus Life, Healthcare)",
                "Character names, nationalities, occupations, and dialogue settings",
                "10 Key Words per Day (40 per Unit) and their matching example sentences",
                "Target sentence patterns & substitution drill cues",
                "Illustration subjects (keeping exact bounding box dimensions and grayscale style)",
                "Conversation role-play prompts & interview questions",
                "Inspirational quote ('The Word of Life' or customizable motto slot)",
            ],
        },
    }
    save_json(os.path.join(ARCH_DIR, "book_architecture.json"), book_arch)

    # page_templates.json
    page_templates = {
        "schema_version": "1.0.0",
        "canonical_page_mm": {"width": CANONICAL_W_MM, "height": CANONICAL_H_MM},
        "templates": [
            {
                "layout_id": "LAYOUT_COVER",
                "page_type": "cover",
                "count_in_source": ptype_counts.get("cover", 0),
                "zones": [
                    {"zone": "title_block", "y_mm": [52, 82], "slots": ["book_title_line1", "book_title_line2"]},
                    {"zone": "teal_ribbon", "y_mm": [84, 98], "slots": ["edition_badge"]},
                    {"zone": "level_subtitle", "y_mm": [104, 120], "slots": ["level_indicator", "tagline"]},
                    {"zone": "publisher_footer", "y_mm": [224, 244], "slots": ["publisher_logo"]},
                ],
            },
            {
                "layout_id": "LAYOUT_UNIT_DIVIDER",
                "page_type": "unit_divider",
                "count_in_source": ptype_counts.get("unit_divider", 0),
                "zones": [
                    {"zone": "center_band", "y_mm": [82, 110], "slots": ["series_title", "unit_label", "unit_number_accent"]},
                ],
                "rules": ["Always followed by a blank verso page (LAYOUT_BLANK) before Day 1/6/11 begins on a recto or next spread."],
            },
            {
                "layout_id": "LAYOUT_DAY_OPENER",
                "page_type": "day_opener",
                "count_in_source": ptype_counts.get("day_opener", 0),
                "zones": [
                    {"zone": "top_badge_and_quote", "y_mm": [12, 48], "slots": ["unit_day_teal_badge", "word_of_life_header", "word_of_life_quote"]},
                    {"zone": "essential_expressions", "y_mm": [56, 92], "slots": ["expressions_heading", "expression_item (2-5 bullets)"]},
                    {"zone": "key_words_table", "y_mm": [98, 224], "slots": ["keywords_heading", "vocab_word (exactly 10 alphabetical) + vocab_example (10 sentences)"]},
                    {"zone": "page_footer", "y_mm": [236, 248], "slots": ["page_number_circle", "unit_label"]},
                ],
                "fixed_counts": {"key_words": 10, "essential_expressions_min": 2, "essential_expressions_max": 5},
            },
            {
                "layout_id": "LAYOUT_DIALOGUE",
                "page_type": "dialogue",
                "count_in_source": ptype_counts.get("dialogue", 0),
                "zones": [
                    {"zone": "running_header", "y_mm": [10, 18], "slots": ["day_running_header"]},
                    {"zone": "section_header", "y_mm": [18, 36], "slots": ["vertical_teal_bar", "section_title_DIALOGUE", "italic_subtitle", "setting_line"]},
                    {"zone": "illustration_box", "y_mm": [38, 102], "slots": ["dialogue_scene_illustration (grayscale)"]},
                    {"zone": "dialogue_card", "y_mm": [106, 228], "slots": ["teal_arrow_icon", "dialogue_turns (10-14 speaker:utterance pairs)"]},
                    {"zone": "page_footer", "y_mm": [236, 248], "slots": ["unit_label", "page_number_circle"]},
                ],
                "fixed_counts": {"dialogue_turns_min": 10, "dialogue_turns_max": 14},
            },
            {
                "layout_id": "LAYOUT_DRILL",
                "page_type": "drill",
                "count_in_source": ptype_counts.get("drill", 0),
                "zones": [
                    {"zone": "running_header", "y_mm": [10, 18], "slots": ["day_running_header"]},
                    {"zone": "section_header", "y_mm": [18, 36], "slots": ["section_number_teal", "section_title", "italic_subtitle"]},
                    {"zone": "model_box", "y_mm": [38, 72], "slots": ["instruction_arrow", "drill_model_examples"]},
                    {"zone": "cue_list", "y_mm": [76, 226], "slots": ["numbered_drill_cues (6-20 items, 1 or 2 columns)"]},
                    {"zone": "page_footer", "y_mm": [236, 248], "slots": ["page_number_circle", "unit_label"]},
                ],
            },
            {
                "layout_id": "LAYOUT_CONVERSATION",
                "page_type": "conversation",
                "count_in_source": ptype_counts.get("conversation", 0),
                "zones": [
                    {"zone": "running_header", "y_mm": [10, 18], "slots": ["day_running_header"]},
                    {"zone": "section_header", "y_mm": [18, 36], "slots": ["section_number_teal", "section_title_CONVERSATION", "italic_subtitle"]},
                    {"zone": "activity_body", "y_mm": [40, 226], "slots": ["role_play_instruction", "prompt_cards_or_numbered_questions", "optional_illustration"]},
                    {"zone": "page_footer", "y_mm": [236, 248], "slots": ["page_number_circle", "unit_label"]},
                ],
            },
            {
                "layout_id": "LAYOUT_FUNCTIONAL_Q",
                "page_type": "functional_questions",
                "count_in_source": ptype_counts.get("functional_questions", 0),
                "zones": [
                    {"zone": "running_header", "y_mm": [10, 18], "slots": ["day_running_header"]},
                    {"zone": "fq_header", "y_mm": [20, 38], "slots": ["functional_question_badge", "topic_title"]},
                    {"zone": "qa_pattern_box", "y_mm": [42, 110], "slots": ["question_model", "answer_variations"]},
                    {"zone": "practice_prompts", "y_mm": [116, 226], "slots": ["guided_conversation_items"]},
                    {"zone": "page_footer", "y_mm": [236, 248], "slots": ["page_number_circle", "unit_label"]},
                ],
            },
            {
                "layout_id": "LAYOUT_REVIEW_DAY",
                "page_type": "review_day",
                "count_in_source": ptype_counts.get("review_day", 0),
                "zones": [
                    {"zone": "review_header", "y_mm": [14, 42], "slots": ["unit_day_badge", "REVIEW_DAY_banner", "section_1_essential_expressions"]},
                    {"zone": "day_groups", "y_mm": [48, 226], "slots": ["Day_N_group (4 day groups summarizing unit expressions)"]},
                    {"zone": "page_footer", "y_mm": [236, 248], "slots": ["page_number_circle", "unit_label"]},
                ],
            },
            {
                "layout_id": "LAYOUT_REVIEW_KEYWORDS",
                "page_type": "review_keywords",
                "count_in_source": ptype_counts.get("review_keywords", 0),
                "zones": [
                    {"zone": "section_header", "y_mm": [18, 36], "slots": ["section_2_THIS_WEEKS_KEY_WORDS"]},
                    {"zone": "day_keyword_lists", "y_mm": [44, 210], "slots": ["4_day_groups_x_10_words_comma_separated"]},
                    {"zone": "page_footer", "y_mm": [236, 248], "slots": ["unit_label", "page_number_circle"]},
                ],
            },
            {
                "layout_id": "LAYOUT_REVIEW_INTERVIEW",
                "page_type": "review_interview",
                "count_in_source": ptype_counts.get("review_interview", 0),
                "zones": [
                    {"zone": "section_header", "y_mm": [18, 36], "slots": ["section_3_QA_INTERVIEW"]},
                    {"zone": "interview_questions", "y_mm": [42, 226], "slots": ["numbered_interview_questions_with_answer_lines"]},
                    {"zone": "page_footer", "y_mm": [236, 248], "slots": ["page_number_circle", "unit_label"]},
                ],
            },
            {
                "layout_id": "LAYOUT_STOPWATCH",
                "page_type": "stopwatch",
                "count_in_source": ptype_counts.get("stopwatch", 0),
                "zones": [
                    {"zone": "section_header", "y_mm": [18, 36], "slots": ["section_4_STOPWATCH"]},
                    {"zone": "timed_speaking_grid", "y_mm": [44, 226], "slots": ["stopwatch_instructions", "timed_cue_grid_or_score_box"]},
                    {"zone": "page_footer", "y_mm": [236, 248], "slots": ["unit_label", "page_number_circle"]},
                ],
            },
        ],
    }
    save_json(os.path.join(ARCH_DIR, "page_templates.json"), page_templates)

    # component_tree.json
    comp_tree = {
        "root": "TextbookDocument",
        "hierarchy": [
            {"layer": 1, "name": "Book Layer", "id_pattern": "SDA_YTCSE_L1_NE", "children": ["Unit"]},
            {"layer": 2, "name": "Unit Layer", "id_pattern": "UNIT_001..UNIT_007", "children": ["Day", "Page"]},
            {"layer": 3, "name": "Page Layer", "id_pattern": "PAGE_001..PAGE_101", "children": ["RunningHeader", "Section", "RunningFooter"]},
            {"layer": 4, "name": "Section Layer", "id_pattern": "SEC_001..SEC_N", "children": ["Component"]},
            {"layer": 5, "name": "Component Layer", "id_pattern": "SLOT_ID", "children": ["TextBlock", "VisualElement"]},
            {"layer": 6, "name": "Text Layer", "id_pattern": "BLOCK_001..BLOCK_N", "fields": ["original_text", "normalized_text", "speaker"]},
            {"layer": 7, "name": "Style Layer", "id_pattern": "STYLE_*", "source": "data/design/styles.json"},
            {"layer": 8, "name": "Asset Layer", "id_pattern": "ASSET_PAGE_* / VIS_*", "source": "assets/original_pages/"},
        ],
    }
    save_json(os.path.join(ARCH_DIR, "component_tree.json"), comp_tree)

    # dependency_map.json
    dep_map = {
        "cross_page_dependencies": [
            {
                "rule_id": "DEP_001",
                "name": "Day Key Words -> Review Day Key Words Rollup",
                "description": "Every unit's Day 5/10 Review Key Words page MUST exactly aggregate the 40 Key Words (10/day × 4 days) introduced on that unit's four Day Opener pages.",
                "unit_1_sources": ["PAGE_019", "PAGE_026", "PAGE_036", "PAGE_045"],
                "unit_1_target": "PAGE_054",
                "unit_2_sources": ["PAGE_061", "PAGE_069", "PAGE_081", "PAGE_089"],
                "unit_2_target": "PAGE_098",
            },
            {
                "rule_id": "DEP_002",
                "name": "Day Essential Expressions -> Review Day Essential Expressions Rollup",
                "description": "Review Day Section 1 ('This Week's Essential Expressions') consolidates the core grammatical patterns from Days 1-4 of the same unit.",
                "unit_1_target": "PAGE_055",
                "unit_2_target": "PAGE_097",
            },
            {
                "rule_id": "DEP_003",
                "name": "Dialogue -> Controlled Substitution Drills -> Guided Conversation",
                "description": "Structures introduced in each unit's Dialogue (e.g., PAGE_027 Getting to Know You, PAGE_060 A Beautiful Day) directly feed the immediately following Substitution Drills and Conversation role-plays.",
            },
            {
                "rule_id": "DEP_004",
                "name": "Unit Divider -> Blank Verso -> Day Opener",
                "description": "Each Unit Divider page (PAGE_017, PAGE_058, PAGE_101) is followed by an intentional blank verso page (PAGE_018, PAGE_059) before the unit's first Day Opener.",
            },
        ]
    }
    save_json(os.path.join(ARCH_DIR, "dependency_map.json"), dep_map)

    # 6. Design System JSONs
    colors = {
        "palette_name": "SDA Teal & Slate Editorial System",
        "measured_from_scans": True,
        "tokens": {
            "brand.teal.dark": {"hex": "#539892", "usage": "Dialogue icons, section vertical bars, headings, Review Day badges"},
            "brand.teal.primary": {"hex": "#59A9A2", "usage": "Primary accent, boxed initial letters, numbered section numerals"},
            "brand.teal.cover": {"hex": "#6FB0AE", "usage": "Cover title typography and cover horizontal ribbon"},
            "brand.teal.badge": {"hex": "#84BFBE", "usage": "Day Opener header block background (UNIT · N / Day M)"},
            "brand.teal.tint": {"hex": "#CFE9E8", "usage": "Contents day banner stripe, subtle vertical margin bar"},
            "brand.teal.soft_bg": {"hex": "#EFF8F7", "usage": "Optional callout / digital preview highlight"},
            "brand.coral.unit_accent": {"hex": "#E8B4B8", "usage": "Faint coral numeral accent on Unit Divider pages"},
            "neutral.ink": {"hex": "#1E2426", "usage": "Primary English & Korean body text"},
            "neutral.charcoal": {"hex": "#343D40", "usage": "Section headers (ALL CAPS) and bold speaker names"},
            "neutral.slate": {"hex": "#5A6569", "usage": "Italic subtitles, setting lines, running headers"},
            "neutral.footer_circle": {"hex": "#7A8285", "usage": "Circular page number badge fill (white numeral inside)"},
            "neutral.border": {"hex": "#8FB8B4", "usage": "Rounded dialogue card border (1pt) and horizontal section rules"},
            "neutral.paper": {"hex": "#FFFFFF", "usage": "Page canvas background"},
        },
    }
    save_json(os.path.join(DESIGN_DIR, "colors.json"), colors)

    typography = {
        "font_families": {
            "display_en": {"primary": "Century Gothic", "fallbacks": ["Avant Garde", "Poppins", "Montserrat", "sans-serif"], "usage": "Cover title, boxed headings, UNIT/DAY badges, section headers"},
            "body_en": {"primary": "Helvetica Neue", "fallbacks": ["Arial", "Inter", "Noto Sans", "sans-serif"], "usage": "Dialogues, drills, key words, instructions, body copy"},
            "body_ko": {"primary": "Noto Sans KR", "fallbacks": ["Malgun Gothic", "Apple SD Gothic Neo", "sans-serif"], "usage": "인사말, 학습방법, Korean instructions"},
        },
        "scale_pt": {
            "cover_title": {"size_pt": 28, "weight": 700, "line_height": 1.15, "tracking": "0.04em"},
            "unit_divider": {"size_pt": 32, "weight": 700, "line_height": 1.1, "tracking": "0.06em"},
            "day_badge_num": {"size_pt": 24, "weight": 800, "line_height": 1.0, "tracking": "0.02em"},
            "section_header": {"size_pt": 14, "weight": 700, "line_height": 1.2, "tracking": "0.05em", "transform": "uppercase"},
            "section_subtitle": {"size_pt": 10.5, "weight": 400, "style": "italic", "line_height": 1.3},
            "body_regular": {"size_pt": 10.5, "weight": 400, "line_height": 1.55},
            "dialogue_text": {"size_pt": 10.5, "weight": 400, "line_height": 1.65},
            "vocab_word": {"size_pt": 10.5, "weight": 700, "line_height": 1.5},
            "instruction": {"size_pt": 9.5, "weight": 400, "style": "italic", "line_height": 1.4},
            "running_header": {"size_pt": 10, "weight": 700, "tracking": "0.08em"},
            "footer_page": {"size_pt": 9.5, "weight": 700},
        },
    }
    save_json(os.path.join(DESIGN_DIR, "typography.json"), typography)

    grid_system = {
        "trim_size": {"standard": "JIS B5", "width_mm": CANONICAL_W_MM, "height_mm": CANONICAL_H_MM, "aspect_ratio": round(CANONICAL_W_MM / CANONICAL_H_MM, 4)},
        "margins_mm": {"top": 18, "bottom": 18, "inner_gutter": 20, "outer": 16},
        "content_area_mm": {"width": 146, "height": 221},
        "columns": {
            "default": 1,
            "vocab_table": {"cols": 2, "col1_width_pct": 32, "col2_width_pct": 68, "gap_mm": 6},
            "dialogue_box": {"cols": 2, "speaker_col_mm": 24, "utterance_col_mm": 110, "border_radius_mm": 4, "padding_mm": 8},
            "drill_grid": {"cols": 2, "gap_mm": 8},
        },
        "folio_placement": {
            "even_verso": "bottom-left: [Circle Page#] UNIT · N",
            "odd_recto": "bottom-right: UNIT · N [Circle Page#]",
        },
    }
    save_json(os.path.join(DESIGN_DIR, "grid_system.json"), grid_system)

    styles_list = {
        "STYLE_COVER_TITLE": {"font": "display_en", "size_pt": 28, "weight": 700, "color": "#59A9A2", "transform": "uppercase"},
        "STYLE_BOXED_HEADING": {"font": "display_en", "size_pt": 20, "weight": 700, "color": "#539892", "decoration": "first-letter-teal-box"},
        "STYLE_UNIT_DIVIDER": {"font": "display_en", "size_pt": 32, "weight": 700, "color": "#539892"},
        "STYLE_DAY_BADGE": {"font": "display_en", "size_pt": 22, "weight": 800, "color": "#FFFFFF", "background": "#84BFBE"},
        "STYLE_SECTION_HEADER": {"font": "display_en", "size_pt": 14, "weight": 700, "color": "#343D40", "transform": "uppercase", "border_left": "3px solid #539892"},
        "STYLE_SECTION_SUBTITLE": {"font": "body_en", "size_pt": 10.5, "weight": 400, "style": "italic", "color": "#5A6569"},
        "STYLE_RUNNING_HEADER": {"font": "display_en", "size_pt": 10, "weight": 700, "color": "#539892", "align": "outer-top"},
        "STYLE_FOOTER_PAGE": {"font": "display_en", "size_pt": 9.5, "weight": 700, "color": "#7A8285", "badge_bg": "#7A8285", "badge_fg": "#FFFFFF"},
        "STYLE_WORD_OF_LIFE": {"font": "body_en", "size_pt": 10, "weight": 400, "color": "#1E2426", "label_color": "#59A9A2"},
        "STYLE_EXPRESSION_ITEM": {"font": "body_en", "size_pt": 10.5, "weight": 500, "color": "#1E2426", "bullet": "•"},
        "STYLE_VOCAB_WORD": {"font": "body_en", "size_pt": 10.5, "weight": 700, "color": "#1E2426", "bullet": "•"},
        "STYLE_VOCAB_EXAMPLE": {"font": "body_en", "size_pt": 10.5, "weight": 400, "color": "#1E2426"},
        "STYLE_DIALOGUE_SETTING": {"font": "body_en", "size_pt": 9.5, "weight": 400, "style": "italic", "color": "#5A6569", "icon": "arrow"},
        "STYLE_DIALOGUE_SPEAKER": {"font": "body_en", "size_pt": 10.5, "weight": 700, "color": "#1E2426"},
        "STYLE_DIALOGUE_TEXT": {"font": "body_en", "size_pt": 10.5, "weight": 400, "color": "#1E2426", "line_height": 1.65},
        "STYLE_INSTRUCTION": {"font": "body_en", "size_pt": 9.5, "weight": 400, "style": "italic", "color": "#343D40", "icon": "arrow"},
        "STYLE_DRILL_MODEL": {"font": "body_en", "size_pt": 10.5, "weight": 600, "color": "#1E2426", "background": "#EFF8F7"},
        "STYLE_DRILL_CUE": {"font": "body_en", "size_pt": 10.5, "weight": 400, "color": "#1E2426"},
        "STYLE_CONVERSATION_PROMPT": {"font": "body_en", "size_pt": 10.5, "weight": 400, "color": "#1E2426"},
        "STYLE_BODY_REGULAR": {"font": "body_en", "size_pt": 10.5, "weight": 400, "color": "#1E2426"},
        "STYLE_BODY_BOLD": {"font": "body_en", "size_pt": 10.5, "weight": 700, "color": "#1E2426"},
        "STYLE_KOREAN_BODY": {"font": "body_ko", "size_pt": 10, "weight": 400, "color": "#1E2426", "line_height": 1.7},
        "STYLE_TOC_ENTRY": {"font": "body_en", "size_pt": 10, "weight": 400, "color": "#1E2426"},
        "STYLE_SPEECH_BUBBLE": {"font": "body_en", "size_pt": 9.5, "weight": 400, "color": "#1E2426"},
    }
    save_json(os.path.join(DESIGN_DIR, "styles.json"), {"schema_version": "1.0.0", "styles": styles_list})

    design_tokens = {
        "schema_version": "1.0.0",
        "colors": {k: v["hex"] for k, v in colors["tokens"].items()},
        "typography": typography,
        "grid": grid_system,
        "radii_mm": {"dialogue_box": 4, "day_badge": 1, "page_circle": 999},
        "borders": {"section_rule": "1px solid #8FB8B4", "dialogue_card": "1.2px solid #8FB8B4", "section_accent_bar": "4px solid #539892"},
    }
    save_json(os.path.join(DESIGN_DIR, "design_tokens.json"), design_tokens)

    # 7. Components Library JSONs
    components = {
        "schema_version": "1.0.0",
        "components": [
            {"component_id": "CMP_UNIT_HEADER", "name": "Unit Divider Banner", "fixed": ["Centered horizontal band", "Series title + UNIT label + muted numeral"], "variable": ["unit_number"]},
            {"component_id": "CMP_DAY_BADGE", "name": "Day Opener Teal Badge", "fixed": ["Top-left teal square (#84BFBE)", "UNIT · N header + white Day M"], "variable": ["unit_number", "day_number"]},
            {"component_id": "CMP_WORD_OF_LIFE", "name": "The Word of Life Quote Block", "fixed": ["Positioned right of Day Badge", "Teal label + 2-3 line quote + reference"], "variable": ["quote_text", "quote_source"]},
            {"component_id": "CMP_ESSENTIAL_EXPRESSIONS", "name": "Today's Essential Expressions", "fixed": ["Teal section title", "2 to 5 bulleted target patterns"], "variable": ["expressions[]"]},
            {"component_id": "CMP_KEYWORDS_GRID", "name": "Today's Key Words (10-Item Grid)", "fixed": ["Teal section title", "2-column layout (32% bold bulleted word / 68% example sentence)", "EXACTLY 10 alphabetical words"], "variable": ["items[10]{word, example_sentence}"]},
            {"component_id": "CMP_SECTION_HEADER", "name": "Section Header & Subtitle", "fixed": ["Teal vertical bar or teal large numeral + ALL CAPS title + horizontal rule + italic subtitle"], "variable": ["section_number", "section_title", "subtitle"]},
            {"component_id": "CMP_DIALOGUE_BOX", "name": "Dialogue Card", "fixed": ["Setting line with arrow icon", "Top grayscale scene illustration (w:80%, h:24%)", "Rounded teal-bordered card with circular arrow badge", "2-column Speaker: Utterance layout (10-14 turns)"], "variable": ["setting", "illustration_brief", "turns[10..14]{speaker, utterance}"]},
            {"component_id": "CMP_DRILL_SUBSTITUTION", "name": "Substitution / Repetition / Response Drill", "fixed": ["Instruction arrow line", "Model pattern (T/S or example sentence)", "Numbered cues 1..N (6-20 items)"], "variable": ["instruction", "model", "cues[]"]},
            {"component_id": "CMP_FUNCTIONAL_QUESTION", "name": "Functional Question Module", "fixed": ["Functional Question number & topic title", "Question + 3-5 answer structures", "Practice prompts"], "variable": ["fq_number", "topic", "question", "answers[]", "prompts[]"]},
            {"component_id": "CMP_CONVERSATION_ACTIVITY", "name": "Guided Conversation / Role-Play", "fixed": ["Section header + italicized role-play prompt + numbered cues or pairs"], "variable": ["scenario", "prompts[]"]},
            {"component_id": "CMP_REVIEW_KEYWORDS", "name": "This Week's Key Words Rollup", "fixed": ["4 Day sub-headers with circular arrow icon", "10 comma-separated alphabetical words per Day"], "variable": ["days[4]{day_number, words[10]}"]},
            {"component_id": "CMP_REVIEW_INTERVIEW", "name": "Q & A: Interview", "fixed": ["Numbered personal questions synthesizing unit grammar"], "variable": ["questions[]"]},
            {"component_id": "CMP_STOPWATCH", "name": "Stopwatch Fluency Activity", "fixed": ["Timed speaking challenge instructions + cue prompts + time record slots"], "variable": ["instructions", "cues[]"]},
            {"component_id": "CMP_PAGE_FOOTER", "name": "Running Footer & Folio Badge", "fixed": ["Gray circular badge with white page number + 'UNIT · N'", "Alternates outer-left (even) / outer-right (odd)"], "variable": ["page_number", "unit_number"]},
        ],
    }
    save_json(os.path.join(COMP_DIR, "components.json"), components)

    component_schemas = {
        "schema_version": "1.0.0",
        "slot_constraints": {
            "CMP_KEYWORDS_GRID": {"min_items": 10, "max_items": 10, "alphabetical": True, "max_example_chars": 75},
            "CMP_ESSENTIAL_EXPRESSIONS": {"min_items": 2, "max_items": 5, "max_item_chars": 85},
            "CMP_DIALOGUE_BOX": {"min_turns": 10, "max_turns": 14, "max_turn_chars": 110},
            "CMP_DRILL_SUBSTITUTION": {"min_cues": 6, "max_cues": 20, "max_cue_chars": 90},
            "CMP_REVIEW_KEYWORDS": {"days_count": 4, "words_per_day": 10, "must_match_day_openers": True},
        },
    }
    save_json(os.path.join(COMP_DIR, "component_schemas.json"), component_schemas)

    # 8. Learning Structure & Content Generation Rules JSONs
    learning_structure = {
        "methodology": "Audio-Lingual Communicative Progression (Drill-to-Conversation)",
        "unit_cycle_days": 5,
        "daily_progression": [
            "1. Preview: Day Opener (Essential Expressions + 10 Key Words in context)",
            "2. Presentation: Situational Dialogue or Core Pattern Model",
            "3. Controlled Practice: Repetition -> Substitution -> Response / Chart / Q&A Drills",
            "4. Free Production: Guided Conversation, Role-Play & Functional Questions",
            "5. Consolidation (Day 5): Weekly Expressions -> Weekly 40 Key Words -> Q&A Interview -> Timed Stopwatch Fluency",
        ],
        "difficulty_progression": {
            "UNIT_001": "CEFR A1 (Early): Greetings, introductions, classroom commands, be-verb statements/negatives/yes-no questions, basic adjectives, singular/plural nouns, Functional Questions 1-8",
            "UNIT_002": "CEFR A1 (Core): Weather/small talk, nationalities & countries, occupations (Chart 1), be-verb wh-questions & contractions, Functional Questions 9-12, fluency stopwatch",
        },
    }
    save_json(os.path.join(LEARN_DIR, "learning_structure.json"), learning_structure)

    vocab_rules = {
        "words_per_day": 10,
        "instructional_days_per_unit": 4,
        "words_per_unit": 40,
        "ordering": "Strict alphabetical A-Z within each Day",
        "example_sentence_rule": "Each word MUST have exactly 1 short natural sentence (4-10 words) using the day's target grammar pattern.",
        "review_sync_rule": "Day 5/10 'This Week's Key Words' MUST list the exact 40 words grouped by Day 1..4 in identical alphabetical order.",
        "pos_balance": "Mix of high-frequency concrete nouns, everyday adjectives, and basic action verbs appropriate to CEFR A1.",
    }
    save_json(os.path.join(LEARN_DIR, "vocabulary_rules.json"), vocab_rules)

    sentence_rules = {
        "essential_expressions_per_day": {"min": 2, "max": 5},
        "dialogue_utterance_length_words": {"min": 3, "max": 18, "avg": 8},
        "dialogue_speakers": {"count": 2, "naming": "Culturally diverse everyday first names (e.g., Jinho & Jamal, Youngmi & Tyson)"},
        "overflow_prevention": "If a newly generated sentence exceeds the original slot character budget by >15%, regenerate a shorter sentence rather than altering font size or box height.",
    }
    save_json(os.path.join(LEARN_DIR, "sentence_rules.json"), sentence_rules)

    grammar_rules = {
        "presentation_style": "Inductive through controlled oral drills (no dense Korean grammar lectures on main pages).",
        "unit_1_targets": ["Be-verb (am/is/are) affirmative, negative, interrogative", "Imperatives (Classroom English)", "Predicate adjectives & contrary pairs", "Singular vs. Plural nouns"],
        "unit_2_targets": ["Tag questions (isn't it?)", "Origin & Nationalities (Where are you from? / I'm from...)", "Occupations with a/an (Chart 1)", "Wh-questions & Functional Questions (Means, Purpose, etc.)"],
    }
    save_json(os.path.join(LEARN_DIR, "grammar_rules.json"), grammar_rules)

    exercise_patterns = {
        "patterns": [
            {"type": "INTRODUCTIONS", "structure": "2 cartoon scenes with speech bubbles + partner practice prompt"},
            {"type": "DIALOGUE", "structure": "Setting + Illustration + 10-14 alternating turns"},
            {"type": "SUBSTITUTION", "structure": "Model sentence + 6-20 numbered cue words/phrases for oral substitution"},
            {"type": "REPETITION", "structure": "Chart/Map visual cues + model sentences for choral repetition"},
            {"type": "Q & A DRILL", "structure": "Teacher/Student paired Q&A transformation cues"},
            {"type": "RESPONSE DRILL", "structure": "Prompt statement/question requiring patterned affirmative/negative response"},
            {"type": "CONVERSATION", "structure": "Guided role-play or Functional Questions (1-12) with model Q&A"},
            {"type": "REVIEW: INTERVIEW & STOPWATCH", "structure": "Open-ended partner interview + timed fluency speed drill"},
        ]
    }
    save_json(os.path.join(LEARN_DIR, "exercise_patterns.json"), exercise_patterns)

    # 9. Formal JSON Schemas (Draft 2020-12 / Draft-07 compatible)
    page_schema = {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "title": "TextbookBlueprintPage",
        "type": "object",
        "required": ["page_id", "scan_index", "unit_id", "page_type", "layout_id", "is_blank", "reading_order", "text_blocks", "source_asset", "extraction_method"],
        "properties": {
            "page_id": {"type": "string", "pattern": "^PAGE_[0-9]{3}$"},
            "scan_index": {"type": "integer", "minimum": 1, "maximum": 101},
            "printed_page_number": {"type": ["integer", "null"]},
            "canonical_reading_order_index": {"type": ["integer", "null"]},
            "unit_id": {"type": "string", "enum": ["FRONT_MATTER", "CONTENTS", "UNIT_001", "UNIT_002", "UNIT_003", "BLANK"]},
            "day_number": {"type": ["integer", "null"]},
            "page_type": {"type": "string"},
            "layout_id": {"type": "string"},
            "is_blank": {"type": "boolean"},
            "reading_order": {"type": "array", "items": {"type": "string"}},
            "text_blocks": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["block_id", "component_type", "content_type", "original_text", "normalized_text", "style_id", "position_mm", "slot_id"],
                    "properties": {
                        "block_id": {"type": "string"},
                        "slot_id": {"type": "string"},
                        "component_type": {"type": "string"},
                        "content_type": {"type": "string"},
                        "original_text": {"type": "string"},
                        "normalized_text": {"type": "string"},
                        "style_id": {"type": "string"},
                        "position_mm": {
                            "type": "object",
                            "required": ["x", "y", "width", "height", "unit"],
                            "properties": {
                                "x": {"type": "number"},
                                "y": {"type": "number"},
                                "width": {"type": "number"},
                                "height": {"type": "number"},
                                "unit": {"type": "string", "const": "mm"},
                            },
                        },
                    },
                },
            },
            "extraction_method": {"type": "string"},
        },
    }
    save_json(os.path.join(SCHEMA_DIR, "page.schema.json"), page_schema)

    master_schema = {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "title": "OriginalTextbookMaster",
        "type": "object",
        "required": ["schema_version", "book_id", "book_title", "source", "canonical_reading_order_scan_indices", "pages"],
        "properties": {
            "schema_version": {"type": "string"},
            "book_id": {"type": "string"},
            "book_title": {"type": "string"},
            "pages": {"type": "array", "minItems": 101, "maxItems": 101, "items": page_schema},
        },
    }
    save_json(os.path.join(SCHEMA_DIR, "original_textbook.schema.json"), master_schema)

    comp_schema = {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "title": "ComponentLibrary",
        "type": "object",
        "required": ["schema_version", "components"],
        "properties": {
            "schema_version": {"type": "string"},
            "components": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["component_id", "name", "fixed", "variable"],
                },
            },
        },
    }
    save_json(os.path.join(SCHEMA_DIR, "component.schema.json"), comp_schema)

    content_schema = {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "title": "NewTextbookContentPackage",
        "type": "object",
        "required": ["theme", "unit_number", "day_opener", "dialogue", "drill"],
        "properties": {
            "theme": {"type": "string"},
            "unit_number": {"type": "integer", "minimum": 1},
            "day_opener": {
                "type": "object",
                "required": ["day_number", "word_of_life", "essential_expressions", "key_words"],
                "properties": {
                    "day_number": {"type": "integer"},
                    "word_of_life": {"type": "object", "required": ["quote", "source"]},
                    "essential_expressions": {"type": "array", "minItems": 2, "maxItems": 5, "items": {"type": "string"}},
                    "key_words": {
                        "type": "array",
                        "minItems": 10,
                        "maxItems": 10,
                        "items": {"type": "object", "required": ["word", "example"]},
                    },
                },
            },
            "dialogue": {
                "type": "object",
                "required": ["title", "setting", "turns"],
                "properties": {
                    "title": {"type": "string"},
                    "setting": {"type": "string"},
                    "turns": {
                        "type": "array",
                        "minItems": 10,
                        "maxItems": 14,
                        "items": {"type": "object", "required": ["speaker", "text"]},
                    },
                },
            },
            "drill": {
                "type": "object",
                "required": ["title", "subtitle", "instruction", "model", "cues"],
                "properties": {
                    "cues": {"type": "array", "minItems": 6, "maxItems": 20, "items": {"type": "string"}},
                },
            },
        },
    }
    save_json(os.path.join(SCHEMA_DIR, "content.schema.json"), content_schema)

    print("SUCCESS! Built full Textbook Blueprint JSON database:")
    print(f"  - Pages enriched: {len(pages)}")
    print(f"  - Total text blocks: {total_blocks} ({total_chars:,} chars)")
    print(f"  - Unique tokens indexed: {len(word_freq):,}")
    print(f"  - Pagination swaps mapped: {len(swap_pairs)}, duplicates: {len(duplicate_scans)}, missing printed: {missing_printed}")

if __name__ == "__main__":
    main()
