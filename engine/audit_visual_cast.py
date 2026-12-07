import json

with open(r"C:\Users\고보민\.gemini\antigravity\scratch\textbook-blueprint\source\original_textbook_master.json", encoding="utf-8") as f:
    m = json.load(f)

total_slots = 0
for lid, l in m["lessons"].items():
    slots = l["passage_structure"].get("image_slots", [])
    total_slots += len(slots)
    caps = [s.get("caption") or s.get("description") or s.get("slot_id") for s in slots]
    print(f"{lid} (p.{l['pages']['passage']}) | {l['genre']} | {l['title']['body_title']} | slots={len(slots)} {caps}")
print("Total passage image slots:", total_slots)
print("--- BREAKS ---")
for wk, b in m["weekly_breaks"].items():
    print(wk, b.get("activity_title"), b.get("activity_type"))
