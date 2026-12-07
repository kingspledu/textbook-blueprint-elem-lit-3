import json
import os

ROOT = r"C:\Users\고보민\.gemini\antigravity\scratch\textbook-blueprint"

def main():
    with open(os.path.join(ROOT, "architecture", "week_structure.json"), encoding="utf-8") as f:
        ws = json.load(f)
    with open(os.path.join(ROOT, "source", "pdf_geometry_raw.json"), encoding="utf-8") as f:
        geo = {item["pdf_page_index"]: item for item in json.load(f)}

    pages = [
        {"pdf_page_index": 1, "printed_page_number": None, "page_id": "PDF_001_COVER", "page_type": "COVER", "template_id": "TPL_COVER", "week_id": None, "lesson_id": None},
        {"pdf_page_index": 2, "printed_page_number": None, "page_id": "PDF_002_TOC_01", "page_type": "TABLE_OF_CONTENTS", "template_id": "TPL_TABLE_OF_CONTENTS", "week_id": None, "lesson_id": None},
        {"pdf_page_index": 3, "printed_page_number": None, "page_id": "PDF_003_TOC_02", "page_type": "TABLE_OF_CONTENTS", "template_id": "TPL_TABLE_OF_CONTENTS", "week_id": None, "lesson_id": None},
        {"pdf_page_index": 4, "printed_page_number": 8, "page_id": "PRINTED_008", "page_type": "INTRODUCTION", "template_id": "TPL_INTRODUCTION", "week_id": None, "lesson_id": None},
    ]

    for w in ws["weeks"]:
        wid = w["week_id"]
        dp = w["divider_page"]
        pages.append({
            "pdf_page_index": dp["pdf_page_index"],
            "printed_page_number": dp["printed_page_number"],
            "page_id": f"PRINTED_{dp['printed_page_number']:03d}",
            "page_type": "WEEK_DIVIDER",
            "template_id": "TPL_WEEK_DIVIDER",
            "week_id": wid,
            "lesson_id": None,
        })
        for l in w["lessons"]:
            pages.append({
                "pdf_page_index": l["passage_pdf"],
                "printed_page_number": l["passage_printed"],
                "page_id": f"PRINTED_{l['passage_printed']:03d}",
                "page_type": "READING_PASSAGE",
                "template_id": "TPL_READING_PASSAGE",
                "week_id": wid,
                "lesson_id": l["lesson_id"],
                "body_title": l["body_title"],
                "toc_title": l["toc_title"],
                "title_mismatch": l["title_mismatch"],
                "genre": l["genre"],
                "subject": l["subject"],
                "grade_term": l["grade_term"],
            })
            pages.append({
                "pdf_page_index": l["worksheet_pdf"],
                "printed_page_number": l["worksheet_printed"],
                "page_id": f"PRINTED_{l['worksheet_printed']:03d}",
                "page_type": "NOTE_SUMMARY_WORKSHEET",
                "template_id": "TPL_NOTE_SUMMARY",
                "week_id": wid,
                "lesson_id": l["lesson_id"],
                "body_title": l["body_title"],
            })
        bp = w["break_page"]
        pages.append({
            "pdf_page_index": bp["pdf_page_index"],
            "printed_page_number": bp["printed_page_number"],
            "page_id": f"PRINTED_{bp['printed_page_number']:03d}",
            "page_type": "WEEKLY_BREAK_ACTIVITY",
            "template_id": f"TPL_WEEKLY_BREAK_{wid}",
            "week_id": wid,
            "lesson_id": None,
            "activity_title": bp["activity_title"],
            "activity_type": bp["activity_type"],
        })

    pages.append({
        "pdf_page_index": 53,
        "printed_page_number": 93,
        "printed_page_estimated": True,
        "page_id": "PRINTED_093_EST",
        "page_type": "ANSWER_COVER",
        "template_id": "TPL_ANSWER_COVER",
        "week_id": None,
        "lesson_id": None,
    })

    for pdf_idx in range(54, 72):
        printed = pdf_idx + 40
        pages.append({
            "pdf_page_index": pdf_idx,
            "printed_page_number": printed,
            "page_id": f"PRINTED_{printed:03d}",
            "page_type": "ANSWER_EXPLANATION",
            "template_id": "TPL_ANSWER_EXPLANATION",
            "week_id": None,
            "lesson_id": None,
        })

    for p in pages:
        g = geo[p["pdf_page_index"]]
        p["source_image"] = g["image_file"]
        p["page_size_pt"] = {
            "width_pt": g["width_pt"],
            "height_pt": g["height_pt"],
            "source": "scanned_pdf_canvas",
        }
        p["image_size_px"] = {
            "width": g["image_width_px"],
            "height": g["image_height_px"],
        }

    out = {
        "book_id": "MGB_ELEM_LIT_ONE_SENTENCE_BASIC_3",
        "total_pdf_pages": len(pages),
        "pages": pages,
    }
    out_path = os.path.join(ROOT, "source", "page_map.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"Wrote {out_path} with {len(pages)} pages.")

if __name__ == "__main__":
    main()
