import os
import re
import json
import time
from collections import Counter, defaultdict
import jsonschema

ROOT = r"C:\Users\고보민\.gemini\antigravity\scratch\textbook-blueprint"

# Canonical macro structure verified directly from the TOC (PDF pages 4-7) & visual opener detection
# Formula for main body & back matter: pdf_page = printed_page + 12
UNITS_DEF = [
    {"unit_id": "FRONT_MATTER", "unit_number": None, "title": "Front Matter (Title, Credits, Contents, Overview)", "pdf_start_page": 1, "pdf_end_page": 13, "printed_start_page": "i", "printed_end_page": "xiii", "phonics": None, "grammar_focus": None},
    {"unit_id": "UNIT_001", "unit_number": 1, "title": "Sentences", "pdf_start_page": 14, "pdf_end_page": 27, "printed_start_page": 2, "printed_end_page": 15, "phonics": "a in cat", "grammar_focus": "What Is a Sentence?", "sections": {"grammar": 16, "vocab": 21, "sentences": 24, "writing": 26}},
    {"unit_id": "UNIT_002", "unit_number": 2, "title": "The Simple Present of Be", "pdf_start_page": 28, "pdf_end_page": 41, "printed_start_page": 16, "printed_end_page": 29, "phonics": "e in bed", "grammar_focus": "The Verb Be: Affirmative, Negative, Patterns", "sections": {"grammar": 30, "vocab": 34, "sentences": 38, "writing": 41}},
    {"unit_id": "UNIT_003", "unit_number": 3, "title": "The Simple Present", "pdf_start_page": 42, "pdf_end_page": 59, "printed_start_page": 30, "printed_end_page": 47, "phonics": "i in fish", "grammar_focus": "Simple Present Affirmative, -s Form, Irregular, Negative", "sections": {"grammar": 44, "vocab": 52, "sentences": 56, "writing": 59}},
    {"unit_id": "UNIT_004", "unit_number": 4, "title": "Nouns", "pdf_start_page": 60, "pdf_end_page": 73, "printed_start_page": 48, "printed_end_page": 61, "phonics": "o in hot", "grammar_focus": "What Is a Noun?, Singular/Plural, Proper Nouns", "sections": {"grammar": 62, "vocab": 66, "sentences": 70, "writing": 72}},
    {"unit_id": "UNIT_005", "unit_number": 5, "title": "Pronouns", "pdf_start_page": 74, "pdf_end_page": 85, "printed_start_page": 62, "printed_end_page": 73, "phonics": "u in cup", "grammar_focus": "What Is a Pronoun?", "sections": {"grammar": 76, "vocab": 79, "sentences": 83, "writing": 85}},
    {"unit_id": "UNIT_006", "unit_number": 6, "title": "Adjectives", "pdf_start_page": 86, "pdf_end_page": 103, "printed_start_page": 74, "printed_end_page": 91, "phonics": "a in cake", "grammar_focus": "Descriptive, Possessive, Demonstrative, Nouns as Adjectives", "sections": {"grammar": 88, "vocab": 96, "sentences": 100, "writing": 103}},
    {"unit_id": "UNIT_007", "unit_number": 7, "title": "The Conjunction And", "pdf_start_page": 104, "pdf_end_page": 119, "printed_start_page": 92, "printed_end_page": 107, "phonics": "e in eat", "grammar_focus": "The Conjunction And, Using And in a List", "sections": {"grammar": 106, "vocab": 112, "sentences": 116, "writing": 118}},
    {"unit_id": "UNIT_008", "unit_number": 8, "title": "Articles", "pdf_start_page": 120, "pdf_end_page": 137, "printed_start_page": 108, "printed_end_page": 125, "phonics": "i in rice", "grammar_focus": "Count/Non-Count, A/An, The, Zero Article with Places", "sections": {"grammar": 122, "vocab": 130, "sentences": 134, "writing": 136}},
    {"unit_id": "UNIT_009", "unit_number": 9, "title": "Prepositions", "pdf_start_page": 138, "pdf_end_page": 155, "printed_start_page": 126, "printed_end_page": 143, "phonics": "o in hello", "grammar_focus": "Prepositional Phrases of Time & Place, Combinations", "sections": {"grammar": 140, "vocab": 148, "sentences": 152, "writing": 154}},
    {"unit_id": "UNIT_010", "unit_number": 10, "title": "Simple and Compound Sentences", "pdf_start_page": 156, "pdf_end_page": 171, "printed_start_page": 144, "printed_end_page": 159, "phonics": "oo in school", "grammar_focus": "Simple vs. Compound Sentences, Commas with And", "sections": {"grammar": 158, "vocab": 163, "sentences": 167, "writing": 170}},
    {"unit_id": "UNIT_011", "unit_number": 11, "title": "The Simple Past", "pdf_start_page": 172, "pdf_end_page": 189, "printed_start_page": 160, "printed_end_page": 177, "phonics": "aw in straw", "grammar_focus": "Simple Past Affirmative, Time Phrases, Irregular, Negative", "sections": {"grammar": 174, "vocab": 181, "sentences": 185, "writing": 188}},
    {"unit_id": "UNIT_012", "unit_number": 12, "title": "Complex Sentences", "pdf_start_page": 190, "pdf_end_page": 207, "printed_start_page": 178, "printed_end_page": 195, "phonics": "u in wood", "grammar_focus": "Word Order, Because, After/Before/When, If", "sections": {"grammar": 192, "vocab": 200, "sentences": 204, "writing": 206}},
    {"unit_id": "UNIT_013", "unit_number": 13, "title": "Adverbs", "pdf_start_page": 208, "pdf_end_page": 223, "printed_start_page": 196, "printed_end_page": 211, "phonics": "ow in flower", "grammar_focus": "Place, Time, Manner, Frequency, Degree Adverbs", "sections": {"grammar": 210, "vocab": 216, "sentences": 220, "writing": 222}},
    {"unit_id": "UNIT_014", "unit_number": 14, "title": "The Present Progressive", "pdf_start_page": 224, "pdf_end_page": 237, "printed_start_page": 212, "printed_end_page": 225, "phonics": "oy in boy", "grammar_focus": "Present Progressive, -ing Spelling, Present Time Phrases", "sections": {"grammar": 226, "vocab": 231, "sentences": 234, "writing": 236}},
    {"unit_id": "WRITERS_HANDBOOK", "unit_number": None, "title": "Writer's Handbook", "pdf_start_page": 238, "pdf_end_page": 253, "printed_start_page": 226, "printed_end_page": 241, "phonics": None, "grammar_focus": "Reference Rules & Mechanics"},
    {"unit_id": "INDEX", "unit_number": None, "title": "Index", "pdf_start_page": 254, "pdf_end_page": 256, "printed_start_page": 242, "printed_end_page": 244, "phonics": None, "grammar_focus": "Alphabetical Index"},
]

ROMAN_FRONT = {1: "i", 2: "ii", 3: "iii", 4: "iv", 5: "v", 6: "vi", 7: "vii", 8: "viii", 9: "ix", 10: "x", 11: "xi", 12: "xii", 13: "xiii"}

# Gold-standard visual verification overrides for key Unit 1 pages (verified directly via Gemini Vision)
GOLD_OVERRIDES = {
    14: {
        "page_type": "unit_opener_left",
        "layout_id": "TPL_UNIT_OPENER_LEFT",
        "text_blocks": [
            {"component_type": "unit_number", "content_type": "heading", "original_text": "1", "x": 26, "y": 24, "w": 12, "h": 14, "style_id": "STYLE_UNIT_NUMBER", "slot_id": "unit_number", "is_fixed": False},
            {"component_type": "unit_title", "content_type": "heading", "original_text": "Sentences", "x": 45, "y": 24, "w": 85, "h": 14, "style_id": "STYLE_UNIT_TITLE", "slot_id": "unit_title", "is_fixed": False},
            {"component_type": "objectives_label", "content_type": "label", "original_text": "OBJECTIVES", "x": 27, "y": 242, "w": 32, "h": 6, "style_id": "STYLE_OBJECTIVES", "slot_id": None, "is_fixed": True},
            {"component_type": "objective_item", "content_type": "objective", "original_text": "• Recognize word order in a sentence", "x": 63, "y": 242, "w": 115, "h": 6, "style_id": "STYLE_OBJECTIVES", "slot_id": "objective_1", "is_fixed": False},
            {"component_type": "objective_item", "content_type": "objective", "original_text": "• Spell common words with the sound of a in cat", "x": 63, "y": 249, "w": 115, "h": 6, "style_id": "STYLE_OBJECTIVES", "slot_id": "objective_2", "is_fixed": False},
            {"component_type": "objective_item", "content_type": "objective", "original_text": "• Write about you and your family", "x": 63, "y": 256, "w": 115, "h": 6, "style_id": "STYLE_OBJECTIVES", "slot_id": "objective_3", "is_fixed": False},
            {"component_type": "page_number", "content_type": "folio", "original_text": "2", "x": 8, "y": 276, "w": 8, "h": 5, "style_id": "STYLE_PAGE_NUMBER", "slot_id": "printed_page", "is_fixed": True},
        ]
    },
    15: {
        "page_type": "unit_opener_right",
        "layout_id": "TPL_UNIT_OPENER_RIGHT",
        "text_blocks": [
            {"component_type": "photo_caption", "content_type": "caption", "original_text": "The Scary Family band", "x": 142, "y": 170, "w": 55, "h": 6, "style_id": "STYLE_CAPTION", "slot_id": "photo_caption", "is_fixed": False},
            {"component_type": "freewrite_label", "content_type": "label", "original_text": "FREEWRITE", "x": 25, "y": 241, "w": 30, "h": 6, "style_id": "STYLE_OBJECTIVES", "slot_id": None, "is_fixed": True},
            {"component_type": "freewrite_prompt", "content_type": "instruction", "original_text": "Write five sentences about the family in the photo.", "x": 61, "y": 241, "w": 120, "h": 6, "style_id": "STYLE_OBJECTIVES", "slot_id": "freewrite_prompt", "is_fixed": False},
            {"component_type": "page_number", "content_type": "folio", "original_text": "3", "x": 198, "y": 276, "w": 8, "h": 5, "style_id": "STYLE_PAGE_NUMBER", "slot_id": "printed_page", "is_fixed": True},
        ]
    },
    16: {
        "page_type": "grammar_intro",
        "layout_id": "TPL_GRAMMAR_INTRO",
        "text_blocks": [
            {"component_type": "section_title", "content_type": "heading", "original_text": "GRAMMAR FOR WRITING", "x": 28, "y": 22, "w": 120, "h": 10, "style_id": "STYLE_SECTION_TITLE", "slot_id": None, "is_fixed": True},
            {"component_type": "subsection_title", "content_type": "heading", "original_text": "What Is a Sentence?", "x": 28, "y": 38, "w": 90, "h": 7, "style_id": "STYLE_SUBSECTION_TITLE", "slot_id": "subsection_title", "is_fixed": False},
            {"component_type": "grammar_explanation", "content_type": "grammar", "original_text": "A sentence is a group of words that\n• has a complete idea\n• has a subject—the person or thing that does or is something\n• has a verb—the word that tells what the subject does or is\nThe subject is usually near the beginning of a sentence. The verb is usually in the middle of a sentence after the subject.", "x": 28, "y": 46, "w": 155, "h": 38, "style_id": "STYLE_GRAMMAR_BODY", "slot_id": "grammar_rule_1", "is_fixed": False},
            {"component_type": "grammar_table", "content_type": "table", "original_text": "SENTENCE | SUBJECT | VERB\nI understand Arabic and Spanish. | I | understand\nMy friend reads quickly. | My friend | reads\nThat cat is black. | That cat | is", "x": 28, "y": 87, "w": 157, "h": 28, "style_id": "STYLE_TABLE_CELL", "slot_id": "grammar_table_1", "is_fixed": False},
            {"component_type": "grammar_explanation", "content_type": "grammar", "original_text": "All sentences begin with a capital letter (M not m). A statement ends with a period (.). A question ends with a question mark (?). Periods and question marks are types of punctuation.\nMy last name is Anderson. (statement)\nWhat is your last name? (question)", "x": 28, "y": 119, "w": 155, "h": 28, "style_id": "STYLE_GRAMMAR_BODY", "slot_id": "grammar_rule_2", "is_fixed": False},
            {"component_type": "photo_caption", "content_type": "caption", "original_text": "Tristram Stuart is a National Geographic Explorer. He fights against food waste.", "x": 65, "y": 157, "w": 68, "h": 14, "style_id": "STYLE_CAPTION", "slot_id": "photo_caption", "is_fixed": False},
            {"component_type": "running_footer", "content_type": "footer", "original_text": "4   UNIT 1 • Sentences", "x": 8, "y": 274, "w": 45, "h": 5, "style_id": "STYLE_FOOTER", "slot_id": "running_footer", "is_fixed": True},
        ]
    },
    21: {
        "page_type": "vocabulary_grid",
        "layout_id": "TPL_VOCAB_GRID",
        "text_blocks": [
            {"component_type": "section_title", "content_type": "heading", "original_text": "BUILDING BETTER VOCABULARY AND SPELLING", "x": 26, "y": 29, "w": 145, "h": 16, "style_id": "STYLE_SECTION_TITLE", "slot_id": None, "is_fixed": True},
            {"component_type": "subsection_title", "content_type": "heading", "original_text": "Words with the Sound of a in Cat*", "x": 26, "y": 55, "w": 100, "h": 7, "style_id": "STYLE_SUBSECTION_TITLE", "slot_id": "sound_focus", "is_fixed": False},
            {"component_type": "activity_header", "content_type": "activity", "original_text": "ACTIVITY 6 | Which words do you know?", "x": 26, "y": 67, "w": 110, "h": 6, "style_id": "STYLE_ACTIVITY_HEADER", "slot_id": "activity_title", "is_fixed": False},
            {"component_type": "instruction", "content_type": "instruction", "original_text": "Read the words with the sound of a in cat. Follow the directions.\n1. Notice the spelling patterns.\n2. Check (✓) the words you know.\n3. Look up new words in a dictionary.\n4. Write the meanings in your notebook.", "x": 26, "y": 75, "w": 110, "h": 34, "style_id": "STYLE_INSTRUCTION", "slot_id": "directions", "is_fixed": False},
            {"component_type": "vocabulary_grid", "content_type": "vocabulary", "original_text": "WORDS TO KNOW\nGROUP 1: Words spelled with a — add, after, am, and, animal, answer, apple [AW], ask, at, bad, bag, banana, bank, bath, black, can, cat, class, examples, family, fast, flag, glass, hand, happen, happy, has, have, January, language, last, man, map, math, nap, sad, salad, taxi, thank, that, travel, understand\nGROUP 2: Words spelled with au — aunt, laugh", "x": 26, "y": 114, "w": 157, "h": 122, "style_id": "STYLE_VOCAB_WORD", "slot_id": "word_groups", "is_fixed": False},
            {"component_type": "footnote", "content_type": "footnote", "original_text": "*List is from: Spelling Vocabulary List © 2013 Keith Folse", "x": 26, "y": 238, "w": 95, "h": 5, "style_id": "STYLE_FOOTER", "slot_id": None, "is_fixed": True},
            {"component_type": "page_number", "content_type": "folio", "original_text": "9", "x": 199, "y": 276, "w": 6, "h": 5, "style_id": "STYLE_PAGE_NUMBER", "slot_id": "printed_page", "is_fixed": True},
        ]
    },
    24: {
        "page_type": "sentences_workshop",
        "layout_id": "TPL_SENTENCES_WORKSHOP",
        "text_blocks": [
            {"component_type": "section_title", "content_type": "heading", "original_text": "BUILDING BETTER SENTENCES WITH VOCABULARY", "x": 28, "y": 22, "w": 145, "h": 15, "style_id": "STYLE_SECTION_TITLE", "slot_id": None, "is_fixed": True},
            {"component_type": "activity_header", "content_type": "activity", "original_text": "ACTIVITY 12 | Scrambled sentences", "x": 28, "y": 46, "w": 100, "h": 6, "style_id": "STYLE_ACTIVITY_HEADER", "slot_id": "activity_1_header", "is_fixed": False},
            {"component_type": "instruction", "content_type": "instruction", "original_text": "Unscramble the words and phrases to write correct sentences. Use correct capital letters and punctuation.", "x": 28, "y": 54, "w": 155, "h": 10, "style_id": "STYLE_INSTRUCTION", "slot_id": "activity_1_directions", "is_fixed": False},
            {"component_type": "scrambled_sentences", "content_type": "exercise", "original_text": "1. my name / alex / is\n2. a student / i / am\n3. i / English / study\n4. is not / so good / my English\n5. i like / my English class / very much", "x": 28, "y": 69, "w": 155, "h": 74, "style_id": "STYLE_EXERCISE_ITEM", "slot_id": "scrambled_items", "is_fixed": False},
            {"component_type": "activity_header", "content_type": "activity", "original_text": "ACTIVITY 13 | Finding and correcting mistakes", "x": 28, "y": 149, "w": 115, "h": 6, "style_id": "STYLE_ACTIVITY_HEADER", "slot_id": "activity_2_header", "is_fixed": False},
            {"component_type": "instruction", "content_type": "instruction", "original_text": "Circle the mistake(s) in each sentence. The number in parentheses ( ) is the number of mistakes in that sentence. Then write the sentences correctly.", "x": 28, "y": 158, "w": 155, "h": 10, "style_id": "STYLE_INSTRUCTION", "slot_id": "activity_2_directions", "is_fixed": False},
            {"component_type": "error_correction", "content_type": "exercise", "original_text": "1. Mi favorite food salad. (2) -> My favorite food is salad.\n2. I lik salad with tomatoes (2)\n3. i also like tuna salad (2)\n4. tuna salad is very good. (1)\n5. tuna salad with Apples is good. (2)\n6. I like salad a lot (1)", "x": 28, "y": 172, "w": 155, "h": 88, "style_id": "STYLE_EXERCISE_ITEM", "slot_id": "error_items", "is_fixed": False},
            {"component_type": "running_footer", "content_type": "footer", "original_text": "12   UNIT 1 • Sentences", "x": 8, "y": 276, "w": 45, "h": 5, "style_id": "STYLE_FOOTER", "slot_id": "running_footer", "is_fixed": True},
        ]
    },
    26: {
        "page_type": "writing_cloze",
        "layout_id": "TPL_WRITING_CLOZE",
        "text_blocks": [
            {"component_type": "section_title", "content_type": "heading", "original_text": "WRITING", "x": 28, "y": 25, "w": 55, "h": 9, "style_id": "STYLE_SECTION_TITLE", "slot_id": None, "is_fixed": True},
            {"component_type": "activity_header", "content_type": "activity", "original_text": "ACTIVITY 15 | Completing a paragraph", "x": 28, "y": 42, "w": 105, "h": 6, "style_id": "STYLE_ACTIVITY_HEADER", "slot_id": "activity_header", "is_fixed": False},
            {"component_type": "instruction", "content_type": "instruction", "original_text": "Complete the paragraph with words from the box. Circle the letters that need to be capital letters. Add a period at the end of each sentence. Then copy the sentences on a separate piece of paper.", "x": 28, "y": 50, "w": 155, "h": 15, "style_id": "STYLE_INSTRUCTION", "slot_id": "directions", "is_fixed": False},
            {"component_type": "word_bank", "content_type": "vocabulary", "original_text": "and | happy | I | two | child | have | name | years", "x": 29, "y": 70, "w": 156, "h": 12, "style_id": "STYLE_VOCAB_WORD", "slot_id": "word_bank", "is_fixed": False},
            {"component_type": "paragraph_title", "content_type": "heading", "original_text": "My Information", "x": 85, "y": 95, "w": 45, "h": 6, "style_id": "STYLE_GRAMMAR_BODY", "slot_id": "paragraph_title", "is_fixed": False},
            {"component_type": "cloze_paragraph", "content_type": "writing", "original_text": "1 my ________ is anna sanders 2 ________ have a big family 3 i have ________ brothers 4 i also ________ two sisters 5 i am the oldest ________ 6 i am twenty-two ________ old 7 i love my brothers ________ sisters a lot 8 we are a very ________ family", "x": 29, "y": 107, "w": 156, "h": 34, "style_id": "STYLE_GRAMMAR_BODY", "slot_id": "cloze_paragraph", "is_fixed": False},
            {"component_type": "photo_caption", "content_type": "caption", "original_text": "Three generations of a Bahraini family", "x": 128, "y": 152, "w": 68, "h": 5, "style_id": "STYLE_CAPTION", "slot_id": "photo_caption", "is_fixed": False},
            {"component_type": "running_footer", "content_type": "footer", "original_text": "14   UNIT 1 • Sentences", "x": 8, "y": 276, "w": 45, "h": 5, "style_id": "STYLE_FOOTER", "slot_id": "running_footer", "is_fixed": True},
        ]
    }
}

def get_unit_for_page(pno):
    for u in UNITS_DEF:
        if u["pdf_start_page"] <= pno <= u["pdf_end_page"]:
            return u
    return UNITS_DEF[-1]

def classify_page(pno, u, visual, ocr_lines):
    uid = u["unit_id"]
    if uid == "FRONT_MATTER":
        if pno == 1:
            return "cover_title", "TPL_COVER_TITLE", "SEC_FRONT", "Title page establishing series identity, level, edition, author, and publisher."
        if pno in (2, 3):
            return "copyright_credits", "TPL_FRONT_MATTER", "SEC_FRONT", "Copyright, publication metadata, and photographic credits."
        if pno in (4, 5, 6, 7):
            return "table_of_contents", "TPL_FRONT_MATTER", "SEC_FRONT", "Master curriculum table of contents mapping 14 units, Writer's Handbook, and Index."
        return "preface_overview", "TPL_FRONT_MATTER", "SEC_FRONT", "Series pedagogy overview and instructional guide for teachers and learners."
    if uid == "WRITERS_HANDBOOK":
        return "handbook_reference", "TPL_HANDBOOK_REFERENCE", "SEC_HANDBOOK", "Quick-reference writing mechanics, grammar charts, spelling rules, and peer editing."
    if uid == "INDEX":
        return "index_page", "TPL_INDEX", "SEC_INDEX", "Alphabetical two-column subject and grammar index."

    # Main Unit pages
    if pno == u["pdf_start_page"]:
        return "unit_opener_left", "TPL_UNIT_OPENER_LEFT", "SEC_OPENER", f"Unit {u['unit_number']} left opener with hero photo and 3 core learning objectives."
    if pno == u["pdf_start_page"] + 1:
        return "unit_opener_right", "TPL_UNIT_OPENER_RIGHT", "SEC_OPENER", f"Unit {u['unit_number']} right opener with continuation photo, caption, and Freewrite prompt."

    secs = u.get("sections", {})
    g_p = secs.get("grammar", u["pdf_start_page"] + 2)
    v_p = secs.get("vocab", g_p + 5)
    s_p = secs.get("sentences", v_p + 3)
    w_p = secs.get("writing", s_p + 2)

    if pno == g_p:
        return "grammar_intro", "TPL_GRAMMAR_INTRO", "SEC_GRAMMAR", f"Introduce Unit {u['unit_number']} core grammar rule ({u['grammar_focus']}) with structured table and feature photo."
    if g_p < pno < v_p:
        return "grammar_activity", "TPL_GRAMMAR_ACTIVITY", "SEC_GRAMMAR", f"Controlled and guided grammar practice activities for Unit {u['unit_number']}."
    if pno == v_p:
        return "vocabulary_grid", "TPL_VOCAB_GRID", "SEC_VOCAB", f"Introduce Unit {u['unit_number']} phonics focus ({u['phonics']}) with 3-column Words to Know grid."
    if v_p < pno < s_p:
        return "vocabulary_activity", "TPL_GRAMMAR_ACTIVITY", "SEC_VOCAB", f"Spelling pattern drills and vocabulary contextualization for Unit {u['unit_number']}."
    if pno == s_p:
        return "sentences_workshop", "TPL_SENTENCES_WORKSHOP", "SEC_SENTENCES", f"Synthesize grammar and vocabulary via scrambled sentences and error correction."
    if s_p < pno < w_p:
        return "sentences_activity", "TPL_GRAMMAR_ACTIVITY", "SEC_SENTENCES", f"Guided sentence writing using Unit {u['unit_number']} vocabulary."
    if pno == w_p:
        return "writing_cloze", "TPL_WRITING_CLOZE", "SEC_WRITING", f"Scaffolded word-bank paragraph completion and model photo for Unit {u['unit_number']}."
    return "writing_production", "TPL_WRITING_PRODUCTION", "SEC_WRITING", f"Independent paragraph writing, peer editing, additional topics, and test prep for Unit {u['unit_number']}."

def clean_ocr_text(text):
    t = text.strip()
    # Mild normalization for search while keeping original_text intact
    t = re.sub(r"\s+", " ", t)
    return t

def classify_line(text, x_mm, y_mm, w_mm, h_mm, page_type):
    t_up = text.strip().upper()
    if y_mm > 268:
        if re.fullmatch(r"[0-9]{1,3}|[ivxIVX]{1,4}", text.strip()):
            return "page_number", "folio", "STYLE_PAGE_NUMBER", True
        return "running_footer", "footer", "STYLE_FOOTER", True
    if any(t_up.startswith(k) for k in ("GRAMMAR FOR WRITING", "BUILDING BETTER VOCABULARY", "BUILDING BETTER SENTENCES", "WRITING", "CONTENTS", "CREDITS", "WRITER'S HANDBOOK", "INDEX")) and y_mm < 55:
        return "section_title", "heading", "STYLE_SECTION_TITLE", True
    if re.match(r"^ACTIVITY\s+\d+", t_up):
        return "activity_header", "activity", "STYLE_ACTIVITY_HEADER", False
    if "WORDS TO KNOW" in t_up:
        return "vocab_box_header", "label", "STYLE_SUBSECTION_TITLE", True
    if "OBJECTIVES" in t_up or "FREEWRITE" in t_up:
        return "opener_label", "label", "STYLE_OBJECTIVES", True
    if re.match(r"^\d+\.\s+", text.strip()):
        return "exercise_item", "exercise", "STYLE_EXERCISE_ITEM", False
    if page_type in ("unit_opener_left", "unit_opener_right"):
        if y_mm < 65:
            return "unit_title", "heading", "STYLE_UNIT_TITLE", False
        if y_mm > 225:
            return "opener_text", "objective", "STYLE_OBJECTIVES", False
        return "photo_caption", "caption", "STYLE_CAPTION", False
    if h_mm > 5.8 and y_mm < 80:
        return "subsection_title", "heading", "STYLE_SUBSECTION_TITLE", False
    return "body_text", "body", "STYLE_GRAMMAR_BODY", False

def main():
    t0 = time.time()
    with open(os.path.join(ROOT, "scripts", "visual_meta.json"), "r", encoding="utf-8") as f:
        visual_list = json.load(f)
    with open(os.path.join(ROOT, "scripts", "ocr_raw.json"), "r", encoding="utf-8") as f:
        ocr_list = json.load(f)

    visual_by_p = {v["pdf_page"]: v for v in visual_list}
    ocr_by_p = {o["pdf_page"]: o for o in ocr_list}

    pages_master = []
    pages_by_unit = defaultdict(list)
    page_type_counts = Counter()
    layout_counts = Counter()
    text_index_entries = []
    word_to_pages = defaultdict(set)
    total_blocks = 0
    total_chars = 0

    for pno in range(1, 257):
        u = get_unit_for_page(pno)
        vis = visual_by_p[pno]
        ocr = ocr_by_p.get(pno, {"lines": [], "pixel_width": vis["pixel_width"], "pixel_height": vis["pixel_height"]})
        w_px = ocr.get("pixel_width") or vis["pixel_width"] or 1240
        h_px = ocr.get("pixel_height") or vis["pixel_height"] or 1754
        w_mm = vis["width_mm"]
        h_mm = vis["height_mm"]

        printed_page = ROMAN_FRONT[pno] if pno <= 13 else (pno - 12)
        page_type, layout_id, section_id, purpose = classify_page(pno, u, vis, ocr.get("lines", []))

        text_blocks = []
        if pno in GOLD_OVERRIDES:
            ov = GOLD_OVERRIDES[pno]
            page_type = ov["page_type"]
            layout_id = ov["layout_id"]
            for idx, b in enumerate(ov["text_blocks"], 1):
                bid = f"BLOCK_{idx:03d}"
                text_blocks.append({
                    "block_id": bid,
                    "component_type": b["component_type"],
                    "content_type": b["content_type"],
                    "original_text": b["original_text"],
                    "normalized_text": clean_ocr_text(b["original_text"]),
                    "position": {"x": float(b["x"]), "y": float(b["y"]), "width": float(b["w"]), "height": float(b["h"]), "unit": "mm"},
                    "style_id": b["style_id"],
                    "slot_id": b["slot_id"],
                    "is_fixed": b["is_fixed"],
                    "ocr_corrected": True,
                    "confidence": 0.99
                })
        else:
            raw_lines = ocr.get("lines", [])
            # Sort in natural reading order (top-to-bottom bands, then left-to-right)
            raw_lines_sorted = sorted(raw_lines, key=lambda l: (round(l["y"] / 14.0), l["x"]))
            for idx, l in enumerate(raw_lines_sorted, 1):
                txt = l.get("text", "").strip()
                if not txt:
                    continue
                x_mm = round(l["x"] / w_px * w_mm, 2)
                y_mm = round(l["y"] / h_px * h_mm, 2)
                bw_mm = round(max(l["w"] / w_px * w_mm, 1.0), 2)
                bh_mm = round(max(l["h"] / h_px * h_mm, 1.0), 2)
                ctype, content_type, style_id, is_fixed = classify_line(txt, x_mm, y_mm, bw_mm, bh_mm, page_type)
                bid = f"BLOCK_{idx:03d}"
                text_blocks.append({
                    "block_id": bid,
                    "component_type": ctype,
                    "content_type": content_type,
                    "original_text": txt,
                    "normalized_text": clean_ocr_text(txt),
                    "position": {"x": x_mm, "y": y_mm, "width": bw_mm, "height": bh_mm, "unit": "mm"},
                    "style_id": style_id,
                    "slot_id": None if is_fixed else f"slot_{ctype}_{idx:03d}",
                    "is_fixed": is_fixed,
                    "ocr_corrected": False,
                    "confidence": 0.88
                })

        reading_order = [b["block_id"] for b in text_blocks]
        page_obj = {
            "page_id": f"PAGE_{pno:03d}",
            "page_number": pno,
            "printed_page": printed_page,
            "unit_id": u["unit_id"],
            "section_id": section_id,
            "page_type": page_type,
            "pedagogical_purpose": purpose,
            "layout_id": layout_id,
            "source_image": vis["image_path"],
            "dimensions": {
                "width_mm": w_mm,
                "height_mm": h_mm,
                "width_pt": vis["width_pt"],
                "height_pt": vis["height_pt"]
            },
            "visual_flags": {
                "has_top_bar": vis["has_top_bar"],
                "is_full_bleed": vis["is_full_bleed"],
                "non_white_ratio": vis["non_white_ratio"]
            },
            "reading_order": reading_order,
            "text_blocks": text_blocks,
            "image_regions": vis["image_regions"]
        }

        # Write individual page JSON
        p_path = os.path.join(ROOT, "data", "original", "pages", f"page_{pno:03d}.json")
        with open(p_path, "w", encoding="utf-8") as f:
            json.dump(page_obj, f, ensure_ascii=False, indent=2)

        pages_master.append(page_obj)
        pages_by_unit[u["unit_id"]].append(page_obj)
        page_type_counts[page_type] += 1
        layout_counts[layout_id] += 1
        total_blocks += len(text_blocks)

        full_page_text = " ".join(b["normalized_text"] for b in text_blocks)
        total_chars += len(full_page_text)
        text_index_entries.append({
            "page_id": page_obj["page_id"],
            "page_number": pno,
            "printed_page": printed_page,
            "unit_id": u["unit_id"],
            "page_type": page_type,
            "block_count": len(text_blocks),
            "snippet": full_page_text[:260],
            "full_text": full_page_text
        })
        for w in set(re.findall(r"[A-Za-z]{3,}", full_page_text.lower())):
            word_to_pages[w].add(pno)

    # 1. Master JSON
    master_obj = {
        "schema_version": "1.0.0",
        "book_id": "BOOK_001",
        "book_title": "Great Writing Foundations",
        "edition": "Fifth Edition",
        "authors": ["Keith S. Folse"],
        "publisher": "National Geographic Learning",
        "source": {
            "file_name": "Great Writing Foundation.pdf",
            "total_pages": 256,
            "page_width": 210.0,
            "page_height": 297.0,
            "unit": "mm",
            "is_scanned": True,
            "dpi": 300
        },
        "units": [
            {
                "unit_id": u["unit_id"],
                "unit_number": u["unit_number"],
                "title": u["title"],
                "pdf_start_page": u["pdf_start_page"],
                "pdf_end_page": u["pdf_end_page"],
                "printed_start_page": u["printed_start_page"],
                "printed_end_page": u["printed_end_page"],
                "page_count": u["pdf_end_page"] - u["pdf_start_page"] + 1
            }
            for u in UNITS_DEF
        ],
        "pages": pages_master
    }
    with open(os.path.join(ROOT, "data", "original", "original_textbook_master.json"), "w", encoding="utf-8") as f:
        json.dump(master_obj, f, ensure_ascii=False)

    # 2. Book Metadata JSON
    book_meta = {
        "schema_version": "1.0.0",
        "book_id": "BOOK_001",
        "book_title": "Great Writing Foundations",
        "edition": "Fifth Edition",
        "authors": ["Keith S. Folse"],
        "publisher": "National Geographic Learning",
        "source_pdf": "Great Writing Foundation.pdf",
        "file_size_bytes": 130493253,
        "total_pages": 256,
        "page_dimensions_mm": {"width": 210.0, "height": 297.0},
        "page_dimensions_pt": {"width": 595.0, "height": 842.0},
        "is_scanned": True,
        "scan_producer": "SAMSUNG MFP (PDF - 300X300 dpi)",
        "ocr_engine": "Windows.Media.Ocr + Gemini Vision Gold Verification (Unit 1)",
        "pagination_offset": 12,
        "unit_count": 14,
        "total_text_blocks": total_blocks,
        "total_extracted_chars": total_chars,
        "gold_verified_pages": sorted(list(GOLD_OVERRIDES.keys())),
        "page_type_distribution": dict(page_type_counts),
        "layout_distribution": dict(layout_counts),
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S")
    }
    with open(os.path.join(ROOT, "data", "original", "book_metadata.json"), "w", encoding="utf-8") as f:
        json.dump(book_meta, f, ensure_ascii=False, indent=2)

    # 3. Unit JSONs
    for u in UNITS_DEF:
        uid = u["unit_id"]
        u_pages = pages_by_unit[uid]
        fname = f"{uid.lower()}.json"
        u_obj = {
            "unit_id": uid,
            "unit_number": u["unit_number"],
            "title": u["title"],
            "pdf_start_page": u["pdf_start_page"],
            "pdf_end_page": u["pdf_end_page"],
            "printed_start_page": u["printed_start_page"],
            "printed_end_page": u["printed_end_page"],
            "page_count": len(u_pages),
            "phonics_focus": u.get("phonics"),
            "grammar_focus": u.get("grammar_focus"),
            "page_ids": [p["page_id"] for p in u_pages],
            "pages": u_pages
        }
        with open(os.path.join(ROOT, "data", "original", "units", fname), "w", encoding="utf-8") as f:
            json.dump(u_obj, f, ensure_ascii=False, indent=2)

    # 4. Text Index JSON (lightweight search index for browser)
    top_terms = {k: sorted(list(v)) for k, v in word_to_pages.items() if 2 <= len(v) <= 180}
    text_index = {
        "schema_version": "1.0.0",
        "book_id": "BOOK_001",
        "total_pages": 256,
        "unique_indexed_terms": len(top_terms),
        "pages": text_index_entries
    }
    with open(os.path.join(ROOT, "data", "original", "text_index.json"), "w", encoding="utf-8") as f:
        json.dump(text_index, f, ensure_ascii=False)

    # 5. Architecture JSONs
    book_arch = {
        "schema_version": "1.0.0",
        "book_id": "BOOK_001",
        "book_title": "Great Writing Foundations (5th Edition)",
        "total_pages": 256,
        "pagination_rule": "pdf_page = printed_page + 12 (for pages 14-256)",
        "macro_sections": [
            {"id": "FRONT_MATTER", "label": "Front Matter", "pdf_range": [1, 13], "page_count": 13},
            {"id": "CORE_UNITS", "label": "14 Instructional Units", "pdf_range": [14, 237], "page_count": 224},
            {"id": "WRITERS_HANDBOOK", "label": "Writer's Handbook", "pdf_range": [238, 253], "page_count": 16},
            {"id": "INDEX", "label": "Index", "pdf_range": [254, 256], "page_count": 3}
        ],
        "units": [
            {
                "unit_id": u["unit_id"],
                "unit_number": u["unit_number"],
                "title": u["title"],
                "pdf_range": [u["pdf_start_page"], u["pdf_end_page"]],
                "printed_range": [u["printed_start_page"], u["printed_end_page"]],
                "page_count": u["pdf_end_page"] - u["pdf_start_page"] + 1,
                "phonics": u.get("phonics"),
                "grammar_focus": u.get("grammar_focus")
            }
            for u in UNITS_DEF if u["unit_number"] is not None
        ],
        "page_type_distribution": dict(page_type_counts)
    }
    with open(os.path.join(ROOT, "data", "architecture", "book_architecture.json"), "w", encoding="utf-8") as f:
        json.dump(book_arch, f, ensure_ascii=False, indent=2)

    page_templates = {
        "schema_version": "1.0.0",
        "book_id": "BOOK_001",
        "templates": [
            {"layout_id": "TPL_COVER_TITLE", "name": "Cover / Title Page", "count": layout_counts["TPL_COVER_TITLE"], "zones": ["level_badge", "main_title", "edition_author", "publisher_logo"]},
            {"layout_id": "TPL_FRONT_MATTER", "name": "Front Matter (TOC / Credits / Preface)", "count": layout_counts["TPL_FRONT_MATTER"], "zones": ["top_bar", "section_header", "main_body", "footer"]},
            {"layout_id": "TPL_UNIT_OPENER_LEFT", "name": "Unit Opener Left (Full-Bleed + Objectives)", "count": layout_counts["TPL_UNIT_OPENER_LEFT"], "zones": ["full_bleed_photo", "unit_title_overlay", "objectives_band", "footer"]},
            {"layout_id": "TPL_UNIT_OPENER_RIGHT", "name": "Unit Opener Right (Full-Bleed + Freewrite)", "count": layout_counts["TPL_UNIT_OPENER_RIGHT"], "zones": ["full_bleed_photo", "photo_caption", "freewrite_band", "footer"]},
            {"layout_id": "TPL_GRAMMAR_INTRO", "name": "Grammar for Writing Intro + Feature Photo", "count": layout_counts["TPL_GRAMMAR_INTRO"], "zones": ["top_bar", "section_header", "grammar_explanation", "grammar_table", "bottom_photo_band", "footer"]},
            {"layout_id": "TPL_GRAMMAR_ACTIVITY", "name": "Practice Activity Page", "count": layout_counts["TPL_GRAMMAR_ACTIVITY"], "zones": ["activity_header", "instruction", "exercise_items", "footer"]},
            {"layout_id": "TPL_VOCAB_GRID", "name": "Building Better Vocabulary (Words to Know Grid)", "count": layout_counts["TPL_VOCAB_GRID"], "zones": ["top_bar", "section_header", "sound_focus", "anchor_photo", "vocab_3col_box", "footnote", "footer"]},
            {"layout_id": "TPL_SENTENCES_WORKSHOP", "name": "Building Better Sentences Workshop", "count": layout_counts["TPL_SENTENCES_WORKSHOP"], "zones": ["top_bar", "section_header", "scrambled_sentences", "error_correction", "footer"]},
            {"layout_id": "TPL_WRITING_CLOZE", "name": "Writing Cloze Paragraph + Editorial Photo", "count": layout_counts["TPL_WRITING_CLOZE"], "zones": ["top_bar", "section_header", "word_bank", "cloze_paragraph", "bottom_photo_band", "footer"]},
            {"layout_id": "TPL_WRITING_PRODUCTION", "name": "Writing Production, Peer Editing & Test Prep", "count": layout_counts["TPL_WRITING_PRODUCTION"], "zones": ["activity_header", "peer_editing_box", "additional_topics", "test_prep_box", "footer"]},
            {"layout_id": "TPL_HANDBOOK_REFERENCE", "name": "Writer's Handbook Reference", "count": layout_counts["TPL_HANDBOOK_REFERENCE"], "zones": ["top_bar", "section_header", "reference_tables", "footer"]},
            {"layout_id": "TPL_INDEX", "name": "Two-Column Alphabetical Index", "count": layout_counts["TPL_INDEX"], "zones": ["top_bar", "section_header", "two_column_index", "footer"]}
        ]
    }
    with open(os.path.join(ROOT, "data", "architecture", "page_templates.json"), "w", encoding="utf-8") as f:
        json.dump(page_templates, f, ensure_ascii=False, indent=2)

    component_tree = {
        "schema_version": "1.0.0",
        "hierarchy": {
            "Book": {
                "children": ["FrontMatter", "Unit[14]", "WritersHandbook", "Index"],
                "Unit": {
                    "children": [
                        {"Section": "OpenerSpread", "components": ["COMP_UNIT_OPENER_LEFT", "COMP_UNIT_OPENER_RIGHT"]},
                        {"Section": "GrammarForWriting", "components": ["COMP_SECTION_HEADER", "COMP_GRAMMAR_EXPLANATION", "COMP_GRAMMAR_TABLE", "COMP_FEATURE_PHOTO", "COMP_ACTIVITY_HEADER"]},
                        {"Section": "VocabularyAndSpelling", "components": ["COMP_SECTION_HEADER", "COMP_VOCAB_GRID", "COMP_ACTIVITY_HEADER"]},
                        {"Section": "SentencesWithVocabulary", "components": ["COMP_SECTION_HEADER", "COMP_SCRAMBLED_SENTENCES", "COMP_ERROR_CORRECTION"]},
                        {"Section": "Writing", "components": ["COMP_SECTION_HEADER", "COMP_WORD_BANK_PARAGRAPH", "COMP_FEATURE_PHOTO", "COMP_RUNNING_FOOTER"]}
                    ]
                }
            }
        }
    }
    with open(os.path.join(ROOT, "data", "architecture", "component_tree.json"), "w", encoding="utf-8") as f:
        json.dump(component_tree, f, ensure_ascii=False, indent=2)

    dependency_map = {
        "schema_version": "1.0.0",
        "cross_page_links": [
            {"from": "SEC_OPENER.objectives[0]", "to": "SEC_GRAMMAR.subsection_title", "relation": "Grammar objective directly names the Grammar for Writing topic"},
            {"from": "SEC_OPENER.objectives[1]", "to": "SEC_VOCAB.sound_focus", "relation": "Phonics objective directly specifies the Words to Know vowel sound"},
            {"from": "SEC_OPENER.objectives[2]", "to": "SEC_WRITING.cloze_paragraph", "relation": "Writing objective aligns with the Writing section paragraph theme"},
            {"from": "SEC_VOCAB.word_groups", "to": "SEC_SENTENCES.scrambled_items", "relation": "Building Better Sentences recycles >=60% of Words to Know lexis"},
            {"from": "SEC_GRAMMAR.grammar_table", "to": "SEC_SENTENCES.error_items", "relation": "Error correction targets the exact grammar rules introduced in Grammar for Writing"}
        ]
    }
    with open(os.path.join(ROOT, "data", "architecture", "dependency_map.json"), "w", encoding="utf-8") as f:
        json.dump(dependency_map, f, ensure_ascii=False, indent=2)

    # 6. Validate against JSON Schemas
    print("Running JSON Schema validation...")
    with open(os.path.join(ROOT, "data", "schemas", "original_textbook.schema.json"), "r", encoding="utf-8") as f:
        master_schema = json.load(f)
    with open(os.path.join(ROOT, "data", "schemas", "page.schema.json"), "r", encoding="utf-8") as f:
        page_schema = json.load(f)
    with open(os.path.join(ROOT, "data", "schemas", "component.schema.json"), "r", encoding="utf-8") as f:
        comp_schema = json.load(f)
    with open(os.path.join(ROOT, "data", "components", "components.json"), "r", encoding="utf-8") as f:
        comp_data = json.load(f)

    jsonschema.validate(instance=master_obj, schema=master_schema)
    jsonschema.validate(instance=comp_data, schema=comp_schema)
    page_errors = 0
    for p in pages_master:
        try:
            jsonschema.validate(instance=p, schema=page_schema)
        except jsonschema.ValidationError as e:
            page_errors += 1
            print(f"Schema error on {p['page_id']}: {e.message}")

    print(f"SUCCESS! Built full database in {time.time() - t0:.1f}s")
    print(f"  Pages: 256 | Blocks: {total_blocks} | Chars: {total_chars:,} | Schema errors: {page_errors}")

if __name__ == "__main__":
    main()
