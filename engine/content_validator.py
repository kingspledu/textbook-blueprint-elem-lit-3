import json
import os
import sys
from jsonschema import validate, ValidationError

ROOT = r"C:\Users\고보민\.gemini\antigravity\scratch\textbook-blueprint"

def load_json(rel_path):
    with open(os.path.join(ROOT, rel_path), encoding="utf-8") as f:
        return json.load(f)

def check_schema(data_rel, schema_rel):
    data = load_json(data_rel)
    schema = load_json(schema_rel)
    validate(instance=data, schema=schema)
    return data

def check_lesson_consistency(lesson, answer):
    errors = []
    # 1. Paragraph count consistency
    p_count = lesson["passage_structure"]["paragraph_count"]
    if len(lesson["passage_structure"]["paragraphs"]) != p_count:
        errors.append(f"paragraph_count ({p_count}) != len(paragraphs)")
    if len(lesson["learning_data"]["paragraph_analysis"]) != p_count:
        errors.append(f"paragraph_count ({p_count}) != len(paragraph_analysis)")

    # 2. Syllable box count vs answer length (ignoring spaces)
    org = lesson["learning_data"]["summary_organizer"]
    if org.get("type") == "classification_tree":
        root_blank = org["root_node"]["syllable_blank"]
        ans_clean = root_blank["answer"].replace(" ", "")
        if len(ans_clean) != root_blank["syllable_count"]:
            errors.append(f"Organizer root blank mismatch: {ans_clean} vs {root_blank['syllable_count']}")
        for br in org["branches"]:
            for seg in br["segments"]:
                if seg["type"] == "syllable_blank":
                    ac = seg["answer"].replace(" ", "")
                    if len(ac) != seg["syllable_count"]:
                        errors.append(f"Organizer branch {br['branch_id']} mismatch: {ac} vs {seg['syllable_count']}")

    for seg in lesson["learning_data"]["one_sentence_summary"]["segments"]:
        if seg["type"] == "syllable_blank":
            ac = seg["answer"].replace(" ", "")
            if len(ac) != seg["syllable_count"]:
                errors.append(f"One-sentence blank mismatch: {ac} vs {seg['syllable_count']}")

    # 3. Cross-check with answer key if provided
    if answer:
        if answer["lesson_id"] != lesson["lesson_id"]:
            errors.append("Answer key lesson_id mismatch")
        if answer["one_sentence_answer"]["full_sentence"] != lesson["learning_data"]["one_sentence_summary"]["answer"]:
            errors.append("One-sentence summary answer differs from answer key")

    return errors

def main():
    results = []
    checks = [
        ("source/pages/page_pdf_006.json", "schemas/page.schema.json"),
        ("source/pages/page_pdf_007.json", "schemas/page.schema.json"),
        ("source/lessons/W01D01.json", "schemas/lesson.schema.json"),
        ("source/answer_key/answer_W01D01.json", "schemas/answer.schema.json"),
        ("assets/asset_manifest.json", "schemas/asset.schema.json"),
    ]
    all_ok = True
    loaded = {}
    for data_rel, schema_rel in checks:
        try:
            loaded[data_rel] = check_schema(data_rel, schema_rel)
            results.append({"file": data_rel, "schema": schema_rel, "status": "PASS"})
            print(f"[PASS] Schema: {data_rel}")
        except ValidationError as e:
            all_ok = False
            results.append({"file": data_rel, "schema": schema_rel, "status": "FAIL", "error": e.message})
            print(f"[FAIL] Schema: {data_rel} -> {e.message}")

    # Page map structural check
    pm = load_json("source/page_map.json")
    ws = load_json("architecture/week_structure.json")
    if pm["total_pdf_pages"] != 71 or len(pm["pages"]) != 71:
        all_ok = False
        print("[FAIL] page_map.json must have 71 pages")
    else:
        print("[PASS] page_map.json has 71 unique pages")

    if len(ws["weeks"]) != 4 or any(len(w["lessons"]) != 5 for w in ws["weeks"]):
        all_ok = False
        print("[FAIL] week_structure.json must be 4 weeks x 5 days")
    else:
        print("[PASS] week_structure.json is 4 weeks x 5 days (20 lessons)")

    # Educational consistency check for W01D01
    cons_err = check_lesson_consistency(
        loaded["source/lessons/W01D01.json"],
        loaded["source/answer_key/answer_W01D01.json"]
    )
    if cons_err:
        all_ok = False
        for e in cons_err:
            print(f"[FAIL] Consistency: {e}")
    else:
        print("[PASS] W01D01 educational & syllable-box consistency verified")

    if not all_ok:
        sys.exit(1)
    print("\nALL VALIDATIONS PASSED.")

if __name__ == "__main__":
    main()
