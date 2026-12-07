import base64
import html
import json
import os
import sys
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = r"C:\Users\고보민\.gemini\antigravity\scratch\textbook-blueprint"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def img_to_data_uri(abs_path):
    if not abs_path or not os.path.exists(abs_path):
        return None
    ext = os.path.splitext(abs_path)[1].lower().lstrip(".")
    mime = "image/png" if ext == "png" else "image/jpeg"
    with open(abs_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return f"data:{mime};base64,{b64}"

def render_syllable_boxes(count):
    boxes = "".join('<span class="syl-box"></span>' for _ in range(count))
    return f'<span class="syl-group">{boxes}</span>'

def render_segments(segments):
    out = []
    for seg in segments:
        if seg["type"] == "text":
            txt = html.escape(seg["value"]).replace("\n", "<br>")
            out.append(txt)
        elif seg["type"] == "syllable_blank":
            out.append(render_syllable_boxes(seg["syllable_count"]))
    return "".join(out)

def build_passage_html(lesson, colors, asset_map):
    c = {k: v["normalized_hex"] for k, v in colors["tokens"].items()}
    is_guide = lesson["passage_structure"].get("is_learning_guide_variant", False)
    day = lesson["day"]
    title = html.escape(lesson["title"]["body_title"])
    genre = html.escape(lesson["genre"])
    subj = html.escape(f"{lesson['subject']} {lesson['grade_term']}")
    folio = lesson["pages"]["passage"]

    paras_html = []
    for p in lesson["passage_structure"]["paragraphs"]:
        lbl = html.escape(p["label"])
        txt = html.escape(p["verified_text"])
        # Format *term slightly accented if desired, keeping exact original asterisk
        paras_html.append(
            f'<p class="para"><span class="para-pill">{lbl}</span> {txt}</p>'
        )

    img_html = ""
    if lesson["passage_structure"].get("image_slots"):
        slot = lesson["passage_structure"]["image_slots"][0]
        aid = slot.get("asset_id")
        rel = asset_map.get(aid)
        data_uri = img_to_data_uri(os.path.join(ROOT, rel)) if rel else None
        cap = html.escape(slot.get("caption", ""))
        if data_uri:
            img_block = f'<img src="{data_uri}" class="passage-img" />'
        else:
            img_block = f'<div class="passage-img-placeholder">{html.escape(slot.get("placeholder_prompt", "삽화 슬롯"))}</div>'
        img_html = f'''
        <div class="image-slot">
          {img_block}
          <div class="image-caption">{cap}</div>
        </div>
        '''

    glossary_items = []
    for g in lesson["passage_structure"]["glossary_slots"]:
        glossary_items.append(
            f'<div class="gloss-row"><span class="gloss-term">{html.escape(g["term"])}</span> {html.escape(g["definition"])}</div>'
        )

    guide_badge = '<div class="guide-badge">학습 길잡이</div>' if is_guide else ""
    frame_cls = "passage-frame guide-frame" if is_guide else "passage-frame standard-frame"

    return f'''
    <div class="page page-passage">
      <div class="day-ribbon-wrap">
        <div class="day-ribbon">
          <div class="day-num-row"><span class="day-num">{day}</span><span class="day-unit">일차</span></div>
          <div class="day-mode">실전</div>
        </div>
        {guide_badge}
      </div>

      <div class="{frame_cls}">
        <div class="meta-row">
          <div class="meta-pill"><span class="meta-genre">{genre}</span><span class="meta-sep">|</span><span class="meta-subj">{subj}</span></div>
        </div>
        <h1 class="passage-title">{title}</h1>
        <div class="paragraphs">
          {"".join(paras_html)}
        </div>
        {img_html}
      </div>

      <div class="glossary-wrap">
        <div class="glossary-badge">낱말 풀이</div>
        <div class="glossary-box">
          {"".join(glossary_items)}
        </div>
      </div>

      <div class="folio folio-left">{folio}</div>
    </div>
    '''

def build_worksheet_html(lesson, colors):
    title = html.escape(lesson["title"]["body_title"])
    week = lesson["week"]
    folio = lesson["pages"]["worksheet"]
    ld = lesson["learning_data"]

    # Table rows
    rows_html = []
    for row in ld["paragraph_analysis"]:
        pnum = row["paragraph_number"]
        kw = html.escape(row["keyword_display"])
        if row.get("keyword_is_blank"):
            kw = '<span class="paren-blank">( &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; )</span>'
        ms = html.escape(row["main_sentence_template"]).replace(
            "(        )",
            '<span class="paren-blank-inline">( &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; )</span>'
        )
        rows_html.append(f'''
          <tr>
            <td class="col-pnum">{pnum}</td>
            <td class="col-kw">{kw}</td>
            <td class="col-ms">{ms}</td>
          </tr>
        ''')

    ov = ld["overall_core_content"]
    ov_kw = html.escape(ov["keyword_display"])
    ov_prefix = html.escape(ov["main_sentence_prefix"])
    rows_html.append(f'''
      <tr class="row-overall">
        <td class="col-pnum">전체</td>
        <td class="col-kw">{ov_kw}</td>
        <td class="col-ms">
          <div class="overall-line">{ov_prefix} <span class="write-line-inline"></span></div>
          <div class="write-line-full"></div>
        </td>
      </tr>
    ''')

    # Organizer (classification_tree)
    org = ld["summary_organizer"]
    root_lines = "<br>".join(html.escape(x) for x in org["root_node"]["prefix_lines"])
    root_blank = render_syllable_boxes(org["root_node"]["syllable_blank"]["syllable_count"])

    branches_html = []
    for br in org["branches"]:
        blabel = html.escape(br["label"])
        bdesc = render_segments(br["segments"])
        branches_html.append(f'''
          <div class="org-branch-row">
            <div class="org-connector-h"></div>
            <div class="org-sub-node">{blabel}</div>
            <div class="org-connector-h2"></div>
            <div class="org-desc-box">{bdesc}</div>
          </div>
        ''')

    one_sent_html = render_segments(ld["one_sentence_summary"]["segments"])

    rings_html = "".join('<div class="nb-ring"></div>' for _ in range(11))

    return f'''
    <div class="page page-worksheet">
      <div class="ws-top-bar">
        <div class="ws-header-left">
          <div class="mascot-badge">🐱</div>
          <div class="ws-prompt">노트에 글의 내용을 정리하고 한 문장으로 요약해 봐!</div>
        </div>
        <div class="ws-date-pill">
          <span class="date-label">공부한 날</span>
          <span class="date-input"></span><span class="date-unit">월</span>
          <span class="date-input"></span><span class="date-unit">일</span>
        </div>
      </div>

      <div class="week-edge-tab"><span class="wk-num">{week}</span><span class="wk-unit">주</span></div>

      <div class="notebook-frame">
        <div class="notebook-rings">{rings_html}</div>

        <!-- Section 1 -->
        <div class="sec-tab-row">
          <div class="sec-tab"><span class="sec-tab-bar"></span>중심 내용 찾기</div>
        </div>
        <div class="ws-table-title">{title}</div>
        <table class="core-table">
          <thead>
            <tr>
              <th class="col-pnum">문단</th>
              <th class="col-kw">핵심</th>
              <th class="col-ms">중심 문장</th>
            </tr>
          </thead>
          <tbody>
            {"".join(rows_html)}
          </tbody>
        </table>

        <!-- Section 2 -->
        <div class="sec-tab-row sec-gap">
          <div class="sec-tab"><span class="sec-tab-bar"></span>내용 간추리기</div>
        </div>
        <div class="organizer-tree">
          <div class="org-root-col">
            <div class="org-root-node">
              <div class="org-root-text">{root_lines}</div>
              <div class="org-root-blank">{root_blank}</div>
            </div>
          </div>
          <div class="org-stem-h"></div>
          <div class="org-branches-col">
            {"".join(branches_html)}
          </div>
        </div>

        <!-- Section 3 -->
        <div class="sec-tab-row sec-gap">
          <div class="sec-tab"><span class="sec-tab-bar"></span>한 문장 정리하기</div>
        </div>
        <div class="one-sentence-box">
          <div class="one-sentence-text">{one_sent_html}</div>
        </div>
      </div>

      <div class="folio folio-right">{folio}</div>
    </div>
    '''

def build_full_html(lesson, colors, asset_map):
    c = {k: v["normalized_hex"] for k, v in colors["tokens"].items()}
    p_html = build_passage_html(lesson, colors, asset_map)
    w_html = build_worksheet_html(lesson, colors)
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<style>
  @page {{
    size: 566.4pt 835.4pt;
    margin: 0;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: 'Malgun Gothic', 'Apple SD Gothic Neo', 'Noto Sans KR', sans-serif;
    color: {c["COLOR_BODY_GRAY"]};
    background: #fff;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  .page {{
    position: relative;
    width: 566.4pt;
    height: 835.4pt;
    overflow: hidden;
    page-break-after: always;
    background: #fff;
  }}

  /* === READING PASSAGE (p.46) === */
  .day-ribbon-wrap {{
    position: absolute;
    left: 4pt;
    top: 52pt;
    width: 66pt;
    z-index: 3;
  }}
  .day-ribbon {{
    background: {c["COLOR_DAY_BLUE"]};
    color: #fff;
    padding: 8pt 6pt 10pt 8pt;
    clip-path: polygon(0 0, 100% 0, 86% 24%, 100% 48%, 100% 100%, 0 100%);
    text-align: center;
  }}
  .day-num-row {{
    display: flex;
    align-items: baseline;
    justify-content: center;
    gap: 2pt;
  }}
  .day-num {{ font-size: 23pt; font-weight: 800; line-height: 1; }}
  .day-unit {{ font-size: 9.5pt; font-weight: 700; }}
  .day-mode {{ font-size: 19pt; font-weight: 800; margin-top: 4pt; letter-spacing: 1pt; }}
  .guide-badge {{
    margin-top: 2pt;
    background: {c["COLOR_GUIDE_BADGE_YELLOW"]};
    color: #7D5317;
    font-size: 8.5pt;
    font-weight: 700;
    text-align: center;
    padding: 3.5pt 2pt;
  }}

  .passage-frame {{
    position: absolute;
    left: 76pt;
    top: 52pt;
    width: 435pt;
    height: 572pt;
    padding: 12pt 22pt 16pt 22pt;
  }}
  .guide-frame {{
    background: {c["COLOR_PASSAGE_GUIDE_BG"]};
    border: 1.8pt solid {c["COLOR_DAY_BLUE"]};
  }}
  .standard-frame {{
    background: #fff;
    border: none;
  }}
  .meta-row {{
    display: flex;
    justify-content: flex-end;
    margin-bottom: 6pt;
  }}
  .meta-pill {{
    background: {c["COLOR_META_TAG_BLUE"]};
    color: #fff;
    font-size: 8.2pt;
    font-weight: 700;
    padding: 2.5pt 9pt;
    border-radius: 999pt;
    display: inline-flex;
    align-items: center;
    gap: 4pt;
  }}
  .meta-sep {{ opacity: 0.7; }}
  .meta-subj {{ color: #1E3A63; }}

  .passage-title {{
    text-align: center;
    font-size: 16.5pt;
    font-weight: 800;
    color: #444;
    margin-bottom: 14pt;
    letter-spacing: -0.3pt;
  }}
  .paragraphs {{
    font-size: 11.4pt;
    line-height: 2.02;
    letter-spacing: -0.2pt;
    text-align: justify;
    word-break: keep-all;
  }}
  .para {{
    margin-bottom: 9pt;
  }}
  .para-pill {{
    display: inline-block;
    background: {c["COLOR_PARAGRAPH_LABEL_BLUE"]};
    color: #fff;
    font-size: 8.2pt;
    font-weight: 700;
    padding: 1.5pt 7pt;
    border-radius: 999pt;
    vertical-align: 1pt;
    margin-right: 3pt;
    line-height: 1.3;
  }}

  .image-slot {{
    margin-top: 16pt;
    display: flex;
    flex-direction: column;
    align-items: center;
  }}
  .passage-img {{
    width: 180pt;
    height: 115pt;
    object-fit: cover;
    border: 0.5pt solid #d8e2ec;
  }}
  .passage-img-placeholder {{
    width: 180pt;
    height: 115pt;
    background: #E8F1FA;
    border: 1.2pt dashed #7FA9E0;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #4A6C94;
    font-size: 9pt;
    text-align: center;
    padding: 8pt;
  }}
  .image-caption {{
    width: 180pt;
    margin-top: 4pt;
    font-size: 8.5pt;
    color: #555;
    text-align: left;
  }}

  .glossary-wrap {{
    position: absolute;
    left: 74pt;
    top: 714pt;
    width: 437pt;
  }}
  .glossary-badge {{
    display: inline-block;
    background: {c["COLOR_GLOSSARY_LABEL"]};
    color: #fff;
    font-size: 8pt;
    font-weight: 700;
    padding: 2pt 10pt;
    border-radius: 999pt;
    margin-bottom: 4pt;
  }}
  .glossary-box {{
    background: {c["COLOR_GLOSSARY_CREAM"]};
    padding: 6pt 10pt;
    font-size: 8.2pt;
    line-height: 1.62;
    color: #444;
  }}
  .gloss-term {{
    color: {c["COLOR_GLOSSARY_TERM"]};
    font-weight: 700;
    margin-right: 4pt;
  }}

  .folio {{
    position: absolute;
    bottom: 24pt;
    font-size: 10pt;
    font-weight: 700;
    color: #555;
  }}
  .folio-left {{ left: 58pt; }}
  .folio-right {{ right: 56pt; }}

  /* === NOTE SUMMARY WORKSHEET (p.47) === */
  .ws-top-bar {{
    position: absolute;
    left: 44pt;
    top: 38pt;
    width: 448pt;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }}
  .ws-header-left {{
    display: flex;
    align-items: center;
    gap: 8pt;
  }}
  .mascot-badge {{
    width: 24pt;
    height: 24pt;
    border-radius: 50%;
    background: #FFF1B8;
    border: 1.2pt solid #8C6D3F;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 13pt;
  }}
  .ws-prompt {{
    font-size: 10.5pt;
    font-weight: 700;
    color: #555;
    border-bottom: 1pt solid #bbb;
    padding-bottom: 2pt;
  }}
  .ws-date-pill {{
    background: {c["COLOR_DATE_YELLOW"]};
    border-radius: 999pt;
    padding: 5pt 11pt;
    display: flex;
    align-items: center;
    gap: 5pt;
    font-size: 8.5pt;
    font-weight: 700;
    color: #6B5D27;
  }}
  .date-input {{
    display: inline-block;
    width: 34pt;
    height: 18pt;
    background: #fff;
    border-radius: 999pt;
  }}

  .week-edge-tab {{
    position: absolute;
    right: 0;
    top: 130pt;
    width: 40pt;
    height: 44pt;
    background: {c["COLOR_WEEK_TAB_LAVENDER"]};
    color: #4E5494;
    display: flex;
    align-items: baseline;
    justify-content: center;
    padding-top: 8pt;
    font-weight: 800;
  }}
  .wk-num {{ font-size: 20pt; }}
  .wk-unit {{ font-size: 10pt; margin-left: 1pt; }}

  .notebook-frame {{
    position: absolute;
    left: 46pt;
    top: 76pt;
    width: 446pt;
    height: 695pt;
    border: 1.2pt solid #DCDCDC;
    padding: 0 18pt 14pt 22pt;
    background: #fff;
  }}
  .notebook-rings {{
    position: absolute;
    left: -10pt;
    top: 18pt;
    height: 655pt;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .nb-ring {{
    width: 18pt;
    height: 7pt;
    border-radius: 999pt;
    border: 1.4pt solid #D2D2D2;
    background: #F6F6F6;
  }}

  .sec-tab-row {{
    margin-left: -25pt;
    margin-top: -1pt;
  }}
  .sec-gap {{
    margin-top: 22pt;
  }}
  .sec-tab {{
    display: inline-flex;
    align-items: center;
    gap: 6pt;
    background: {c["COLOR_SECTION_SKY"]};
    color: #2B5E86;
    font-size: 9.8pt;
    font-weight: 800;
    padding: 4pt 14pt 4pt 0;
    clip-path: polygon(0 0, 100% 0, 92% 100%, 0 100%);
  }}
  .sec-tab-bar {{
    display: inline-block;
    width: 5pt;
    height: 18pt;
    background: {c["COLOR_SECTION_SKY_ACCENT"]};
  }}

  .ws-table-title {{
    text-align: center;
    font-size: 12pt;
    font-weight: 800;
    color: #444;
    margin: 6pt 0 8pt 0;
  }}
  .core-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 9.5pt;
    line-height: 1.6;
  }}
  .core-table th {{
    background: {c["COLOR_TABLE_GREEN"]};
    color: #4B6B2A;
    font-weight: 700;
    padding: 5pt 6pt;
    border-bottom: 1.2pt solid {c["COLOR_TABLE_BORDER_GREEN"]};
    border-right: 0.8pt dashed #CDE0B1;
  }}
  .core-table th:last-child, .core-table td:last-child {{ border-right: none; }}
  .core-table td {{
    padding: 7pt 7pt;
    border-bottom: 0.8pt dashed #D5E2C4;
    border-right: 0.8pt dashed #D5E2C4;
    vertical-align: middle;
  }}
  .core-table tr.row-overall td {{
    border-bottom: 1.2pt solid {c["COLOR_TABLE_BORDER_GREEN"]};
    padding-top: 8pt;
    padding-bottom: 9pt;
  }}
  .col-pnum {{ width: 9%; text-align: center; font-weight: 700; color: #555; }}
  .col-kw {{ width: 30%; text-align: center; }}
  .col-ms {{ width: 61%; text-align: left; word-break: keep-all; }}
  .paren-blank, .paren-blank-inline {{ color: #666; }}
  .write-line-inline {{
    display: inline-block;
    width: 115pt;
    border-bottom: 0.9pt solid #999;
    vertical-align: -2pt;
  }}
  .write-line-full {{
    height: 18pt;
    border-bottom: 0.9pt solid #999;
    margin-top: 4pt;
  }}

  /* Organizer */
  .organizer-tree {{
    display: flex;
    align-items: center;
    margin-top: 10pt;
  }}
  .org-root-node {{
    width: 86pt;
    background: {c["COLOR_ORGANIZER_GREEN"]};
    border-radius: 6pt;
    padding: 10pt 8pt;
    text-align: center;
  }}
  .org-root-text {{
    font-size: 9.8pt;
    font-weight: 700;
    color: #38521E;
    line-height: 1.45;
    margin-bottom: 6pt;
  }}
  .org-stem-h {{
    width: 14pt;
    height: 1.2pt;
    background: #9BB386;
  }}
  .org-branches-col {{
    flex: 1;
    border-left: 1.2pt solid #9BB386;
    display: flex;
    flex-direction: column;
    gap: 10pt;
    padding: 2pt 0;
  }}
  .org-branch-row {{
    display: flex;
    align-items: center;
  }}
  .org-connector-h {{
    width: 14pt;
    height: 1.2pt;
    background: #9BB386;
  }}
  .org-sub-node {{
    width: 72pt;
    background: {c["COLOR_ORGANIZER_GREEN"]};
    border-radius: 5pt;
    padding: 11pt 6pt;
    text-align: center;
    font-size: 9.8pt;
    font-weight: 700;
    color: #38521E;
    flex-shrink: 0;
  }}
  .org-connector-h2 {{
    width: 14pt;
    height: 1.2pt;
    background: #9BB386;
  }}
  .org-desc-box {{
    flex: 1;
    background: {c["COLOR_ORGANIZER_BG"]};
    border-radius: 5pt;
    padding: 8pt 10pt;
    font-size: 9.6pt;
    line-height: 1.7;
    color: #333;
  }}

  /* Syllable boxes */
  .syl-group {{
    display: inline-flex;
    vertical-align: middle;
    margin: 0 2pt;
  }}
  .syl-box {{
    display: inline-block;
    width: 24pt;
    height: 24pt;
    background: #fff;
    border: 0.9pt solid #888;
    margin-left: -0.9pt;
  }}
  .syl-box:first-child {{ margin-left: 0; }}

  /* One sentence summary */
  .one-sentence-box {{
    margin-top: 10pt;
    background: {c["COLOR_SUMMARY_YELLOW"]};
    border-radius: 7pt;
    padding: 12pt 14pt;
  }}
  .one-sentence-text {{
    font-size: 9.8pt;
    line-height: 2.35;
    color: #333;
    word-break: keep-all;
  }}
</style>
</head>
<body>
{p_html}
{w_html}
</body>
</html>'''

def render_lesson_pair(lesson_rel, out_prefix):
    lesson = load_json(os.path.join(ROOT, lesson_rel))
    colors = load_json(os.path.join(ROOT, "design", "colors.json"))
    manifest = load_json(os.path.join(ROOT, "assets", "asset_manifest.json"))
    asset_map = {a["asset_id"]: a["file_path"] for a in manifest["assets"]}

    html_str = build_full_html(lesson, colors, asset_map)
    html_path = os.path.join(ROOT, f"{out_prefix}.html")
    pdf_path = os.path.join(ROOT, f"{out_prefix}.pdf")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_str)

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME_EXE, headless=True)
        page = browser.new_page(viewport={"width": 755, "height": 1114})
        page.set_content(html_str, wait_until="load")

        # Overflow check inside each .page
        overflows = page.evaluate("""() => {
            const pages = Array.from(document.querySelectorAll('.page'));
            return pages.map((el, i) => ({
                page_index: i + 1,
                scrollHeight: el.scrollHeight,
                clientHeight: el.clientHeight,
                scrollWidth: el.scrollWidth,
                clientWidth: el.clientWidth,
                overflow_y: el.scrollHeight > el.clientHeight + 2,
                overflow_x: el.scrollWidth > el.clientWidth + 2
            }));
        }""")

        # Save exact-dimension PDF (566.4pt x 835.4pt = 7.8667in x 11.6028in)
        page.pdf(
            path=pdf_path,
            width="7.8667in",
            height="11.6028in",
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
            print_background=True,
            prefer_css_page_size=True,
        )

        # Screenshot each page element for visual comparison
        page_els = page.locator(".page")
        png_paths = []
        for idx in range(page_els.count()):
            p_png = os.path.join(ROOT, f"{out_prefix}_p{idx+1}.png")
            page_els.nth(idx).screenshot(path=p_png)
            png_paths.append(p_png)

        browser.close()

    print(f"Rendered {pdf_path}")
    print("Overflow check:", json.dumps(overflows, ensure_ascii=False))
    return pdf_path, png_paths, overflows

def make_side_by_side(orig_rel, ren_abs, out_rel):
    im1 = Image.open(os.path.join(ROOT, orig_rel)).convert("RGB")
    im2 = Image.open(ren_abs).convert("RGB")
    target_h = 1200
    im1 = im1.resize((int(im1.width * target_h / im1.height), target_h), Image.LANCZOS)
    im2 = im2.resize((int(im2.width * target_h / im2.height), target_h), Image.LANCZOS)
    gap = 20
    canvas = Image.new("RGB", (im1.width + im2.width + gap, target_h), (235, 235, 235))
    canvas.paste(im1, (0, 0))
    canvas.paste(im2, (im1.width + gap, 0))
    out_abs = os.path.join(ROOT, out_rel)
    canvas.save(out_abs)
    print(f"Saved comparison image: {out_abs}")

if __name__ == "__main__":
    # 1. Reproduce original W01D01 (p.46-47)
    _, pngs_orig, ov_orig = render_lesson_pair("source/lessons/W01D01.json", "reports/repro_W01D01")
    make_side_by_side("assets/original_page_images/page_pdf_006.png", pngs_orig[0], "reports/compare_p046.png")
    make_side_by_side("assets/original_page_images/page_pdf_007.png", pngs_orig[1], "reports/compare_p047.png")

    # 2. Render new-content swap test (Phase 7) if file exists
    gen_rel = "generated/lessons/GEN_W01D01_desert.json"
    if os.path.exists(os.path.join(ROOT, gen_rel)):
        render_lesson_pair(gen_rel, "generated/pages/GEN_W01D01_desert")
