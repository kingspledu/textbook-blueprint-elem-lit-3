import base64
import html
import json
import os
from playwright.sync_api import sync_playwright

ROOT = r"C:\Users\고보민\.gemini\antigravity\scratch\textbook-blueprint"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

def load_json(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)

def esc(v):
    return html.escape("" if v is None else str(v))

def img_uri(rel_path):
    abs_p = os.path.join(ROOT, rel_path)
    if not os.path.exists(abs_p):
        return None
    ext = os.path.splitext(abs_p)[1].lower().lstrip(".")
    mime = "image/png" if ext == "png" else "image/jpeg"
    with open(abs_p, "rb") as f:
        return f"data:{mime};base64,{base64.b64encode(f.read()).decode('ascii')}"

def render_syllable_boxes(n):
    return '<span class="syl-group">' + "".join('<span class="syl-box"></span>' for _ in range(int(n))) + "</span>"

def render_segments(segs):
    if not segs:
        return ""
    out = []
    for s in segs:
        if isinstance(s, str):
            out.append(esc(s).replace("\n", "<br>"))
        elif s.get("type") == "text":
            out.append(esc(s.get("value", "")).replace("\n", "<br>"))
        elif s.get("type") == "syllable_blank":
            out.append(render_syllable_boxes(s.get("syllable_count", 2)))
        elif s.get("type") == "blank":
            out.append('<span class="write-line-inline"></span>')
    return "".join(out)

# 1. COVER
def render_cover(manifest):
    return f'''
    <div class="page page-cover">
      <div class="cover-sub-top">초등 문해력</div>
      <div class="cover-notebook">
        <div class="cover-big">한 문장<br>정리의 힘</div>
      </div>
      <div class="cover-edition-pill"><span class="ed-main">기본편</span> <span class="ed-num">3</span><span class="ed-unit">권</span></div>
      <div class="cover-bottom">
        <ul class="cover-bullets">
          <li>초등 국어 · 과학 · 사회 교과 연계 지문 수록</li>
          <li>서술형 평가 대비 쓰기 유형 문제 강화</li>
        </ul>
        <div class="cover-right-meta">
          <div class="cover-grade">{esc(manifest["target_grade_label"])}</div>
          <div class="cover-brand">TEXTBOOK BLUEPRINT EDITION</div>
        </div>
      </div>
    </div>
    '''

# 2. TABLE OF CONTENTS
def render_toc(week_structure):
    blocks = []
    for w in week_structure["weeks"]:
        rows = "".join(
            f'<div class="toc-row"><span class="toc-day">{l["day"]}일차</span><span class="toc-title">{esc(l["body_title"])}</span><span class="toc-tag">{esc(l["genre"])} | {esc(l["subject"])} {esc(l["grade_term"])}</span><span class="toc-pg">{l["passage_printed"]}</span></div>'
            for l in w["lessons"]
        )
        bp = w["break_page"]
        rows += f'<div class="toc-row toc-break"><span class="toc-day-pink">쉬어가기</span><span class="toc-title">{esc(bp["activity_title"])}</span><span class="toc-pg">{bp["printed_page_number"]}</span></div>'
        blocks.append(f'<div class="toc-week"><div class="toc-wk-badge"><div>실전</div><div class="toc-wk-num">{w["week_number"]}주</div></div><div class="toc-list">{rows}</div></div>')
    return f'''
    <div class="page page-toc">
      <div class="toc-banner"><div>이 책의 차례</div><div class="toc-banner-title">초등 문해력 한 문장 정리의 힘</div></div>
      <div class="toc-body">{"".join(blocks)}</div>
    </div>
    '''

# 3. INTRODUCTION (p.8 4-panel with REAL S001~S004 photos)
def render_intro(front_matter, scene_map):
    intro = front_matter["introduction"]
    cards = []
    for i, pan in enumerate(intro["panels"], 1):
        sid = f"S00{i}"
        uri = img_uri(scene_map[sid]["file"]) if sid in scene_map else None
        img_el = f'<img src="{uri}" class="intro-img" />' if uri else '<div class="intro-img"></div>'
        cards.append(f'<div class="intro-card">{img_el}<div class="intro-cap">{esc(pan["caption"])}</div></div>')
    return f'''
    <div class="page page-intro">
      <div class="intro-title-pill">🐱 &nbsp;{esc(intro["title"])}</div>
      <div class="intro-grid">{"".join(cards)}</div>
      <div class="folio folio-left">{intro["printed_page_number"]}</div>
    </div>
    '''

# 4. WEEK_DIVIDER
def render_week_divider(week_obj):
    wnum = week_obj["week_number"]
    folio = week_obj["divider_page"]["printed_page_number"]
    rows = "".join(f'''
      <tr>
        <td class="wd-day">{l["day"]}</td>
        <td class="wd-content"><div class="wd-title">{esc(l["body_title"])}</div><div class="wd-meta">| {esc(l["genre"])} | {esc(l["subject"])} {esc(l["grade_term"])}</div></td>
        <td>{l["passage_printed"]}~{l["worksheet_printed"]}쪽</td>
        <td>월 &nbsp;&nbsp;&nbsp;&nbsp;&nbsp; 일</td>
        <td>😺 😺 😺</td>
      </tr>
    ''' for l in week_obj["lessons"])
    return f'''
    <div class="page page-week-divider">
      <div class="wd-hero">실전</div>
      <div class="wd-week-num"><span>{wnum}</span>주</div>
      <table class="wd-table">
        <thead><tr><th style="width:9%">일차</th><th style="width:41%">공부할 내용</th><th style="width:15%">쪽수</th><th style="width:17%">공부할 날</th><th style="width:18%">스스로 평가</th></tr></thead>
        <tbody>{rows}</tbody>
      </table>
      <div class="folio folio-right" style="color:#fff">{folio}</div>
    </div>
    '''

# 5. READING_PASSAGE (with REAL cropped photorealistic images from illustrations_manifest)
def render_passage(lesson, target_scenes):
    is_guide = lesson["passage_structure"].get("is_learning_guide_variant", False)
    paras = "".join(f'<p class="para"><span class="para-pill">{esc(p["label"])}</span> {esc(p["verified_text"])}</p>' for p in lesson["passage_structure"]["paragraphs"])
    imgs_html = ""
    if target_scenes:
        items = []
        for sc in target_scenes[:2]:
            uri = img_uri(sc["file"])
            if uri:
                items.append(f'<div class="p-img-box"><img src="{uri}" class="passage-real-img" /><div class="image-caption">{esc(sc.get("caption",""))}</div></div>')
        if items:
            imgs_html = f'<div class="image-row image-row-{len(items)}">{"".join(items)}</div>'
    gloss = "".join(f'<div class="gloss-row"><span class="gloss-term">{esc(g["term"])}</span> {esc(g["definition"])}</div>' for g in lesson["passage_structure"].get("glossary_slots", []))
    frame_cls = "passage-frame guide-frame" if is_guide else "passage-frame standard-frame"
    guide_badge = '<div class="guide-badge">학습 길잡이</div>' if is_guide else ""
    return f'''
    <div class="page page-passage">
      <div class="day-ribbon-wrap">
        <div class="day-ribbon"><div class="day-num-row"><span class="day-num">{lesson["day"]}</span><span class="day-unit">일차</span></div><div class="day-mode">실전</div></div>
        {guide_badge}
      </div>
      <div class="{frame_cls}">
        <div class="meta-row"><div class="meta-pill"><span>{esc(lesson["genre"])}</span><span class="meta-sep">|</span><span class="meta-subj">{esc(lesson["subject"])} {esc(lesson["grade_term"])}</span></div></div>
        <h1 class="passage-title">{esc(lesson["title"]["body_title"])}</h1>
        <div class="paragraphs">{paras}</div>
        {imgs_html}
      </div>
      <div class="glossary-wrap"><div class="glossary-badge">낱말 풀이</div><div class="glossary-box">{gloss}</div></div>
      <div class="folio folio-left">{lesson["pages"]["passage"]}</div>
    </div>
    '''

# 6. NOTE_SUMMARY_WORKSHEET with dedicated SVG/CSS organizers
def render_organizer(org):
    otype = org.get("type", "")
    # A. Classification tree
    if otype == "classification_tree" and "root_node" in org and "branches" in org:
        rn = org["root_node"]
        rlines = "<br>".join(esc(x) for x in rn.get("prefix_lines", [rn.get("label", "")]))
        rblank = render_syllable_boxes(rn["syllable_blank"]["syllable_count"]) if rn.get("syllable_blank") else ""
        brs = "".join(
            f'<div class="org-branch-row"><div class="org-connector-h"></div><div class="org-sub-node">{esc(br.get("label",""))}</div><div class="org-connector-h2"></div><div class="org-desc-box">{render_segments(br.get("segments",[])) or esc(br.get("text",""))}</div></div>'
            for br in org["branches"]
        )
        return f'<div class="organizer-tree"><div class="org-root-node"><div class="org-root-text">{rlines}</div>{rblank}</div><div class="org-stem-h"></div><div class="org-branches-col">{brs}</div></div>'

    # B. Venn Diagram / Comparison
    if "venn" in otype:
        left = org.get("left") or org.get("left_circle") or {}
        right = org.get("right") or org.get("right_circle") or {}
        center = org.get("center") or org.get("overlap") or org.get("common") or {}
        def fmt_node(n):
            if isinstance(n, str): return esc(n)
            parts = []
            if n.get("segments"): parts.append(render_segments(n["segments"]))
            if isinstance(n.get("items"), list):
                for it in n["items"]:
                    parts.append("• " + (render_segments(it["segments"]) if isinstance(it, dict) and it.get("segments") else esc(it if isinstance(it, str) else it.get("text", ""))))
            if not parts and n.get("text"): parts.append(esc(n["text"]))
            return "<br>".join(parts)
        return f'''
        <div class="venn-wrap">
          <div class="venn-col"><div class="venn-pill">{esc(left.get("title") or left.get("label") or "대상 A")}</div><div class="venn-circle venn-left">{fmt_node(left)}</div></div>
          <div class="venn-center">{fmt_node(center) or "공통점"}</div>
          <div class="venn-col"><div class="venn-pill">{esc(right.get("title") or right.get("label") or "대상 B")}</div><div class="venn-circle venn-right">{fmt_node(right)}</div></div>
        </div>
        '''

    # C. Sequence / Chronological Flow
    if "sequence" in otype or "chronological" in otype or "flow" in otype:
        steps = org.get("steps") or org.get("events") or org.get("nodes") or []
        title = org.get("title") or ""
        cards = []
        for i, st in enumerate(steps[:6]):
            body = render_segments(st["segments"]) if isinstance(st, dict) and st.get("segments") else esc(st if isinstance(st, str) else st.get("text") or st.get("label") or "")
            arrow = '<span class="seq-arrow">➔</span>' if i < len(steps[:6]) - 1 else ''
            cards.append(f'<div class="seq-card">{body}</div>{arrow}')
        return f'<div class="seq-wrap">{f"<div class=org-pill-title>{esc(title)}</div>" if title else ""}<div class="seq-grid">{"".join(cards)}</div></div>'

    # D. Fallback structured cards
    return f'<div class="org-generic"><div class="org-pill-title">도식 구조: {esc(otype)}</div></div>'

def render_worksheet(lesson):
    ld = lesson["learning_data"]
    rows = "".join(f'<tr><td class="col-pnum">{r["paragraph_number"]}</td><td class="col-kw">{esc(r.get("keyword_display",""))}</td><td class="col-ms">{esc(r.get("main_sentence_template",""))}</td></tr>' for r in ld["paragraph_analysis"])
    ov = ld["overall_core_content"]
    rows += f'<tr class="row-overall"><td class="col-pnum">전체</td><td class="col-kw">{esc(ov.get("keyword_display",""))}</td><td class="col-ms"><div>{esc(ov.get("main_sentence_prefix", ov.get("main_sentence_template","")))} <span class="write-line-inline"></span></div><div class="write-line-full"></div></td></tr>'
    org_html = render_organizer(ld["summary_organizer"])
    os_obj = ld["one_sentence_summary"]
    os_html = render_segments(os_obj["segments"]) if os_obj.get("segments") else esc(os_obj.get("prefix","")) + ' <span class="write-line-inline"></span><div class="write-line-full"></div>'
    rings = "".join('<div class="nb-ring"></div>' for _ in range(11))
    return f'''
    <div class="page page-worksheet">
      <div class="ws-top-bar">
        <div class="ws-header-left"><div class="mascot-badge">🐱</div><div class="ws-prompt">노트에 글의 내용을 정리하고 한 문장으로 요약해 봐!</div></div>
        <div class="ws-date-pill"><span>공부한 날</span><span class="date-input"></span><span>월</span><span class="date-input"></span><span>일</span></div>
      </div>
      <div class="week-edge-tab"><span class="wk-num">{lesson["week"]}</span><span class="wk-unit">주</span></div>
      <div class="notebook-frame">
        <div class="notebook-rings">{rings}</div>
        <div class="sec-tab-row"><div class="sec-tab"><span class="sec-tab-bar"></span>중심 내용 찾기</div></div>
        <div class="ws-table-title">{esc(lesson["title"]["body_title"])}</div>
        <table class="core-table"><thead><tr><th class="col-pnum">문단</th><th class="col-kw">핵심</th><th class="col-ms">중심 문장</th></tr></thead><tbody>{rows}</tbody></table>
        <div class="sec-tab-row sec-gap"><div class="sec-tab"><span class="sec-tab-bar"></span>내용 간추리기</div></div>
        {org_html}
        <div class="sec-tab-row sec-gap"><div class="sec-tab"><span class="sec-tab-bar"></span>한 문장 정리하기</div></div>
        <div class="one-sentence-box"><div class="one-sentence-text">{os_html}</div></div>
      </div>
      <div class="folio folio-right">{lesson["pages"]["worksheet"]}</div>
    </div>
    '''

# 7A. WEEKLY BREAK W01 (3 real scenes S022~S024 + speech bubbles)
def render_break_w01(brk, scene_map):
    sids = ["S022", "S023", "S024"]
    scenes = brk.get("scenes") or []
    cards = []
    for i, sid in enumerate(sids):
        uri = img_uri(scene_map[sid]["file"])
        sc = scenes[i] if i < len(scenes) else {}
        bubbles = sc.get("speech_bubbles") or sc.get("items") or []
        b1 = esc(bubbles[0].get("text", "") if len(bubbles) > 0 and isinstance(bubbles[0], dict) else "")
        b2 = esc(bubbles[1].get("text", "") if len(bubbles) > 1 and isinstance(bubbles[1], dict) else "")
        cards.append(f'''
          <div class="brk-scene-card">
            <img src="{uri}" class="brk-scene-img" />
            <div class="brk-bubbles">
              <div class="brk-bubble">{b1}<div class="brk-ans-box">{'거꾸로' if i==0 else ''}</div></div>
              <div class="brk-bubble">{b2}<div class="brk-ans-box"></div></div>
            </div>
          </div>
        ''')
    return f'''
    <div class="page page-break">
      <div class="break-pink-badge">쉬어<br>가기</div>
      <h1 class="break-title">{esc(brk.get("activity_title","틀린 말을 찾아라!"))}</h1>
      <p class="break-instr">{esc(brk.get("instructions", brk.get("instruction","")))}</p>
      <div class="brk-scenes-wrap">{"".join(cards)}</div>
      <div class="folio folio-left">56</div>
    </div>
    '''

# 7B. WEEKLY BREAK W04 (Crossword 8x11 grid)
def render_break_w04(brk):
    matrix = brk.get("answer_matrix") or []
    grid_rows = []
    for row in matrix:
        cells = "".join(f'<td class="cw-cell {"cw-active" if ch and ch != "." else "cw-empty"}"></td>' for ch in row)
        grid_rows.append(f'<tr>{cells}</tr>')
    across = brk.get("across_clues") or brk.get("clues", {}).get("across") or []
    down = brk.get("down_clues") or brk.get("clues", {}).get("down") or []
    a_html = "".join(f'<li><b>{c.get("number","")}.</b> {esc(c.get("clue") or c.get("hint") or "")}</li>' for c in across[:6])
    d_html = "".join(f'<li><b>{c.get("number","")}.</b> {esc(c.get("clue") or c.get("hint") or "")}</li>' for c in down[:6])
    return f'''
    <div class="page page-break">
      <div class="break-pink-badge">쉬어<br>가기</div>
      <h1 class="break-title">{esc(brk.get("activity_title","가로 세로 낱말 퍼즐"))}</h1>
      <p class="break-instr">{esc(brk.get("instructions", brk.get("instruction","")))}</p>
      <table class="cw-table">{"".join(grid_rows)}</table>
      <div class="cw-clues">
        <div><h3>가로 열쇠</h3><ul>{a_html}</ul></div>
        <div><h3>세로 열쇠</h3><ul>{d_html}</ul></div>
      </div>
      <div class="folio folio-left">92</div>
    </div>
    '''

# 8. ANSWER COVER
def render_answer_cover():
    return '''
    <div class="page page-ans-cover">
      <div class="ac-badge"><div class="ac-num">3권</div><div class="ac-grade">초등 4~5학년</div></div>
      <div class="ac-mid">
        <div class="ac-sub">초등 문해력</div>
        <div class="ac-box">한 문장<br>정리의 힘</div>
      </div>
      <div class="ac-title">정답과 해설</div>
    </div>
    '''

# 9. ANSWER EXPLANATION (2-column)
def render_answer_pair(ans_list, folio):
    cols = []
    for a in ans_list:
        ht = a.get("help_text") or {}
        ht_html = "".join(f'<div class="ans-help-item"><b>• {esc(k)}</b><br>{esc(v)}</div>' for k, v in ht.items()) if isinstance(ht, dict) else f'<div class="ans-help-item">{esc(ht)}</div>'
        cols.append(f'''
          <div class="ans-col">
            <div class="ans-head"><span class="ans-lid">{esc(a["lesson_id"])}</span> {esc(a["passage_title"])} <span class="ans-pg">{a["passage_printed_pages"][0]}~{a["passage_printed_pages"][1]}쪽</span></div>
            <div class="ans-box"><div class="ans-sub">한 문장 정리하기 정답</div><div class="ans-sent">{esc(a["one_sentence_answer"].get("full_sentence",""))}</div></div>
            <div class="ans-help-badge">도움말</div>
            {ht_html}
          </div>
        ''')
    return f'<div class="page page-answer"><div class="ans-top-badge">정답과 해설</div><div class="ans-grid">{"".join(cols)}</div><div class="folio folio-left">{folio} 정답과 해설</div></div>'

CSS = '''
@page { size: 566.4pt 835.4pt; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: 'Malgun Gothic', 'Noto Sans KR', sans-serif; color: #2E2E2E; background: #fff; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.page { position: relative; width: 566.4pt; height: 835.4pt; overflow: hidden; page-break-after: always; background: #fff; }
.folio { position: absolute; bottom: 20pt; font-size: 9.5pt; font-weight: 700; color: #555; }
.folio-left { left: 50pt; } .folio-right { right: 50pt; }
/* Cover */
.page-cover { background: #74DBE4; padding: 54pt 46pt; }
.cover-sub-top { font-size: 40pt; font-weight: 900; color: #162E44; transform: rotate(-11deg); margin-top: 24pt; margin-left: 10pt; }
.cover-notebook { background: #fff; border-radius: 10pt; padding: 48pt 36pt; margin-top: 26pt; transform: rotate(-11deg); box-shadow: 0 12pt 24pt rgba(0,0,0,0.12); border-left: 14pt dotted #74DBE4; }
.cover-big { font-size: 72pt; font-weight: 900; color: #1C498C; line-height: 1.08; letter-spacing: -2pt; }
.cover-edition-pill { position: absolute; right: 0; bottom: 108pt; background: #E9FAFC; padding: 14pt 38pt 14pt 28pt; border-radius: 999pt 0 0 999pt; font-weight: 900; }
.ed-main { font-size: 28pt; color: #162E44; } .ed-num { font-size: 38pt; color: #F25763; margin-left: 8pt; } .ed-unit { font-size: 18pt; color: #162E44; }
.cover-bottom { position: absolute; left: 46pt; right: 46pt; bottom: 36pt; display: flex; justify-content: space-between; align-items: flex-end; }
.cover-bullets { list-style: disc; padding-left: 14pt; font-size: 9.5pt; font-weight: 700; color: #16324A; line-height: 1.7; }
.cover-right-meta { text-align: right; }
.cover-grade { font-size: 16pt; font-weight: 900; color: #162E44; }
.cover-brand { font-size: 9pt; font-weight: 800; color: #1C498C; margin-top: 4pt; }
/* TOC */
.toc-banner { background: #D8F1FD; padding: 18pt 40pt; display: flex; justify-content: space-between; align-items: flex-end; font-weight: 900; color: #24688A; font-size: 18pt; }
.toc-banner-title { font-size: 13pt; color: #3680A6; }
.toc-body { padding: 14pt 38pt; display: flex; flex-direction: column; gap: 9pt; }
.toc-week { display: flex; gap: 12pt; align-items: stretch; }
.toc-wk-badge { width: 54pt; background: #6E9CD0; color: #fff; font-weight: 900; font-size: 13pt; display: flex; flex-direction: column; align-items: center; justify-content: center; border-radius: 6pt; }
.toc-wk-num { background: #FDF1CE; color: #3B5C87; width: 100%; text-align: center; font-size: 11pt; padding: 2pt 0; margin-top: 4pt; }
.toc-list { flex: 1; display: flex; flex-direction: column; gap: 2pt; font-size: 8.2pt; }
.toc-row { display: flex; align-items: center; gap: 7pt; border-bottom: 0.5pt dashed #E2E8F0; padding-bottom: 1.8pt; }
.toc-day { background: #EBF3FC; color: #3B6CA8; font-weight: 800; padding: 1pt 6pt; border-radius: 4pt; width: 34pt; text-align: center; }
.toc-day-pink { color: #DF6C91; font-weight: 900; width: 40pt; }
.toc-title { flex: 1; font-weight: 600; }
.toc-tag { font-size: 7.5pt; color: #4A6D94; border: 0.6pt solid #B8CEE9; border-radius: 999pt; padding: 1pt 6pt; }
.toc-pg { width: 20pt; text-align: right; font-weight: 700; color: #444; }
/* Intro */
.page-intro { background: #FFFDF0; padding: 40pt 44pt; }
.intro-title-pill { background: #fff; border: 1.4pt solid #666; border-radius: 999pt; padding: 10pt 22pt; text-align: center; font-size: 15pt; font-weight: 900; color: #333; margin-bottom: 24pt; }
.intro-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 18pt; }
.intro-card { display: flex; flex-direction: column; gap: 8pt; }
.intro-img { width: 100%; height: 225pt; object-fit: cover; border-radius: 8pt; border: 1pt solid #E6DFC5; }
.intro-cap { font-size: 9.8pt; line-height: 1.55; color: #333; font-weight: 600; word-break: keep-all; }
/* Week Divider */
.page-week-divider { background: #7FA9E0; padding: 46pt 44pt; }
.wd-hero { font-size: 108pt; font-weight: 900; color: #fff; text-align: right; margin-top: 120pt; letter-spacing: 6pt; }
.wd-week-num { text-align: right; font-size: 26pt; font-weight: 800; color: #3D6298; margin-top: 105pt; margin-bottom: 12pt; }
.wd-week-num span { font-size: 44pt; }
.wd-table { width: 100%; border-collapse: collapse; background: #fff; font-size: 8.8pt; }
.wd-table th { background: #5C89C7; color: #fff; padding: 6pt; border: 0.7pt solid #B8CEE9; }
.wd-table td { padding: 6.5pt 8pt; border: 0.7pt solid #C8D9EE; text-align: center; }
.wd-day { background: #C2D7F3; font-weight: 800; color: #2F568B; }
.wd-content { text-align: left !important; }
.wd-title { font-weight: 700; } .wd-meta { font-size: 7.6pt; color: #5C7AA3; }
/* Passage */
.day-ribbon-wrap { position: absolute; left: 4pt; top: 50pt; width: 66pt; z-index: 3; }
.day-ribbon { background: #6E9CD0; color: #fff; padding: 8pt 6pt 10pt 8pt; clip-path: polygon(0 0, 100% 0, 86% 24%, 100% 48%, 100% 100%, 0 100%); text-align: center; }
.day-num-row { display: flex; align-items: baseline; justify-content: center; gap: 2pt; }
.day-num { font-size: 22pt; font-weight: 800; line-height: 1; } .day-unit { font-size: 9pt; font-weight: 700; }
.day-mode { font-size: 18pt; font-weight: 800; margin-top: 4pt; }
.guide-badge { margin-top: 2pt; background: #F6DB7D; color: #7D5317; font-size: 8.2pt; font-weight: 700; text-align: center; padding: 3pt 2pt; }
.passage-frame { position: absolute; left: 76pt; top: 50pt; width: 435pt; height: 615pt; padding: 12pt 20pt; }
.guide-frame { background: #F2FAFF; border: 1.8pt solid #6E9CD0; }
.meta-row { display: flex; justify-content: flex-end; margin-bottom: 6pt; }
.meta-pill { background: #8EB2E5; color: #fff; font-size: 8pt; font-weight: 700; padding: 2pt 9pt; border-radius: 999pt; display: inline-flex; gap: 4pt; }
.meta-subj { color: #1E3A63; }
.passage-title { text-align: center; font-size: 15.5pt; font-weight: 800; color: #444; margin-bottom: 10pt; }
.paragraphs { font-size: 10.6pt; line-height: 1.88; text-align: justify; word-break: keep-all; }
.para { margin-bottom: 7pt; }
.para-pill { display: inline-block; background: #87AFE0; color: #fff; font-size: 7.8pt; font-weight: 700; padding: 1.5pt 7pt; border-radius: 999pt; margin-right: 3pt; line-height: 1.2; }
.image-row { margin-top: 12pt; display: flex; justify-content: center; gap: 12pt; }
.p-img-box { display: flex; flex-direction: column; align-items: center; }
.image-row-1 .passage-real-img { width: 185pt; height: 114pt; object-fit: cover; border-radius: 5pt; border: 0.6pt solid #CBD5E1; }
.image-row-2 .passage-real-img { width: 175pt; height: 108pt; object-fit: cover; border-radius: 5pt; border: 0.6pt solid #CBD5E1; }
.image-caption { margin-top: 3pt; font-size: 8pt; color: #555; }
.glossary-wrap { position: absolute; left: 74pt; top: 708pt; width: 437pt; }
.glossary-badge { display: inline-block; background: #C2AE87; color: #fff; font-size: 7.8pt; font-weight: 700; padding: 2pt 10pt; border-radius: 999pt; margin-bottom: 3pt; }
.glossary-box { background: #FCFBF2; padding: 6pt 10pt; font-size: 7.9pt; line-height: 1.55; color: #444; }
.gloss-term { color: #B34B3B; font-weight: 700; margin-right: 4pt; }
/* Worksheet */
.ws-top-bar { position: absolute; left: 44pt; top: 34pt; width: 448pt; display: flex; align-items: center; justify-content: space-between; }
.ws-header-left { display: flex; align-items: center; gap: 8pt; }
.mascot-badge { width: 22pt; height: 22pt; border-radius: 50%; background: #FFF1B8; border: 1.2pt solid #8C6D3F; display: flex; align-items: center; justify-content: center; font-size: 12pt; }
.ws-prompt { font-size: 9.8pt; font-weight: 700; color: #555; border-bottom: 1pt solid #bbb; padding-bottom: 2pt; }
.ws-date-pill { background: #F4EC9F; border-radius: 999pt; padding: 4pt 10pt; display: flex; align-items: center; gap: 4pt; font-size: 8pt; font-weight: 700; color: #6B5D27; }
.date-input { display: inline-block; width: 28pt; height: 15pt; background: #fff; border-radius: 999pt; }
.week-edge-tab { position: absolute; right: 0; top: 128pt; width: 40pt; height: 44pt; background: #C9CCF4; color: #4E5494; display: flex; align-items: baseline; justify-content: center; padding-top: 8pt; font-weight: 800; }
.wk-num { font-size: 20pt; }
.notebook-frame { position: absolute; left: 46pt; top: 70pt; width: 446pt; height: 706pt; border: 1.2pt solid #DCDCDC; padding: 0 16pt 12pt 20pt; background: #fff; }
.notebook-rings { position: absolute; left: -10pt; top: 18pt; height: 660pt; display: flex; flex-direction: column; justify-content: space-between; }
.nb-ring { width: 18pt; height: 7pt; border-radius: 999pt; border: 1.4pt solid #D2D2D2; background: #F6F6F6; }
.sec-tab-row { margin-left: -23pt; } .sec-gap { margin-top: 14pt; }
.sec-tab { display: inline-flex; align-items: center; gap: 6pt; background: #BDE4F7; color: #2B5E86; font-size: 9.3pt; font-weight: 800; padding: 3.5pt 14pt 3.5pt 0; clip-path: polygon(0 0, 100% 0, 92% 100%, 0 100%); }
.sec-tab-bar { display: inline-block; width: 5pt; height: 16pt; background: #74B4DF; }
.ws-table-title { text-align: center; font-size: 11.2pt; font-weight: 800; color: #444; margin: 5pt 0 6pt; }
.core-table { width: 100%; border-collapse: collapse; font-size: 8.6pt; line-height: 1.48; }
.core-table th { background: #ECF8CE; color: #4B6B2A; padding: 4pt; border-bottom: 1.2pt solid #B6D888; border-right: 0.7pt dashed #CDE0B1; }
.core-table td { padding: 5pt 6pt; border-bottom: 0.7pt dashed #D5E2C4; border-right: 0.7pt dashed #D5E2C4; }
.col-pnum { width: 9%; text-align: center; font-weight: 700; } .col-kw { width: 29%; text-align: center; } .col-ms { width: 62%; word-break: keep-all; }
.write-line-inline { display: inline-block; width: 90pt; border-bottom: 0.9pt solid #999; }
.write-line-full { height: 13pt; border-bottom: 0.9pt solid #999; margin-top: 3pt; }
/* Organizers */
.organizer-tree { display: flex; align-items: center; margin-top: 8pt; }
.org-root-node { width: 82pt; background: #DCF0BE; border-radius: 6pt; padding: 8pt 6pt; text-align: center; font-size: 8.8pt; font-weight: 700; color: #38521E; }
.org-stem-h, .org-connector-h, .org-connector-h2 { width: 12pt; height: 1.2pt; background: #9BB386; }
.org-branches-col { flex: 1; border-left: 1.2pt solid #9BB386; display: flex; flex-direction: column; gap: 7pt; }
.org-branch-row { display: flex; align-items: center; }
.org-sub-node { width: 72pt; background: #DCF0BE; border-radius: 5pt; padding: 7pt 5pt; text-align: center; font-size: 8.6pt; font-weight: 700; color: #38521E; flex-shrink: 0; }
.org-desc-box { flex: 1; background: #F7FBE9; border-radius: 5pt; padding: 6pt 9pt; font-size: 8.6pt; line-height: 1.6; }
.venn-wrap { display: flex; align-items: center; justify-content: center; margin-top: 8pt; position: relative; }
.venn-col { width: 175pt; text-align: center; }
.venn-pill { display: inline-block; background: #DCF0BE; color: #38521E; font-weight: 800; font-size: 8.5pt; padding: 2.5pt 12pt; border-radius: 999pt; margin-bottom: 4pt; }
.venn-circle { background: rgba(247, 251, 233, 0.9); border: 1.5pt solid #B6D888; border-radius: 14pt; padding: 10pt 12pt; font-size: 8.3pt; line-height: 1.6; min-height: 92pt; text-align: left; }
.venn-center { width: 96pt; margin: 16pt -16pt 0; z-index: 2; background: #EDF7DB; border: 1.5pt solid #8EB85C; border-radius: 12pt; padding: 8pt 7pt; font-size: 8pt; font-weight: 700; text-align: center; color: #38521E; }
.seq-wrap { margin-top: 8pt; display: flex; flex-direction: column; align-items: center; gap: 6pt; }
.org-pill-title { background: #DCF0BE; color: #38521E; font-weight: 800; font-size: 8.6pt; padding: 3pt 14pt; border-radius: 5pt; }
.seq-grid { display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 5pt; }
.seq-card { width: 112pt; background: #F7FBE9; border: 1pt solid #CDE0B1; border-radius: 6pt; padding: 7pt 8pt; font-size: 8pt; line-height: 1.5; text-align: center; }
.seq-arrow { color: #7DA353; font-weight: 900; font-size: 11pt; }
.syl-group { display: inline-flex; vertical-align: middle; margin: 0 2pt; }
.syl-box { display: inline-block; width: 19pt; height: 19pt; background: #fff; border: 0.9pt solid #888; margin-left: -0.9pt; }
.syl-box:first-child { margin-left: 0; }
.one-sentence-box { margin-top: 8pt; background: #FDF1CE; border-radius: 7pt; padding: 9pt 12pt; }
.one-sentence-text { font-size: 9pt; line-height: 2.1; word-break: keep-all; }
/* Weekly Breaks */
.page-break { background: #FFFBE7; padding: 44pt 48pt; }
.break-pink-badge { position: absolute; left: 0; top: 0; width: 92pt; height: 92pt; background: #F5A3BC; color: #fff; font-size: 19pt; font-weight: 900; border-bottom-right-radius: 86pt; padding: 14pt 16pt; line-height: 1.15; }
.break-title { margin-left: 68pt; margin-top: 14pt; font-size: 18pt; font-weight: 900; color: #444; }
.break-instr { margin-top: 16pt; font-size: 9.8pt; color: #555; margin-bottom: 12pt; }
.brk-scenes-wrap { display: flex; flex-direction: column; gap: 10pt; }
.brk-scene-card { background: #fff; border: 1pt solid #EFE0BC; border-radius: 9pt; padding: 8pt; display: flex; gap: 10pt; align-items: center; }
.brk-scene-img { width: 200pt; height: 122pt; object-fit: cover; border-radius: 6pt; flex-shrink: 0; }
.brk-bubbles { flex: 1; display: flex; flex-direction: column; gap: 6pt; }
.brk-bubble { background: #F8FAFC; border: 0.9pt solid #CBD5E1; border-radius: 8pt; padding: 6pt 8pt; font-size: 8.2pt; line-height: 1.45; }
.brk-ans-box { margin-top: 4pt; width: 78pt; height: 18pt; border: 1pt solid #E6B59C; background: #fff; border-radius: 4pt; font-size: 8.5pt; color: #888; display: flex; align-items: center; justify-content: center; }
.cw-table { margin: 10pt auto 16pt; border-collapse: collapse; }
.cw-cell { width: 26pt; height: 26pt; }
.cw-active { background: #fff; border: 1.2pt solid #64748B; }
.cw-empty { background: transparent; border: none; }
.cw-clues { display: grid; grid-template-columns: 1fr 1fr; gap: 16pt; background: #fff; border: 1pt solid #EFE0BC; border-radius: 8pt; padding: 12pt 14pt; font-size: 8.4pt; line-height: 1.6; }
.cw-clues h3 { font-size: 9.5pt; color: #B34B3B; margin-bottom: 4pt; }
.cw-clues ul { list-style: none; }
/* Answer Cover */
.page-ans-cover { background: #E3FAFF; padding: 48pt; }
.ac-badge { position: absolute; right: 0; top: 68pt; background: #fff; padding: 14pt 26pt; border-radius: 12pt 0 0 12pt; text-align: center; }
.ac-num { font-size: 28pt; font-weight: 900; color: #F25763; } .ac-grade { font-size: 10pt; font-weight: 700; color: #444; }
.ac-mid { margin-top: 190pt; transform: rotate(-10deg); }
.ac-sub { font-size: 32pt; font-weight: 900; color: #444; margin-bottom: 12pt; }
.ac-box { background: #fff; border: 2pt solid #56C3CE; padding: 36pt 28pt; font-size: 58pt; font-weight: 900; color: #2068AE; line-height: 1.1; }
.ac-title { position: absolute; right: 54pt; bottom: 58pt; font-size: 28pt; font-weight: 900; color: #444; }
/* Answer 2-col */
.page-answer { background: #fff; padding: 40pt 36pt; }
.ans-top-badge { display: inline-block; background: #ED874E; color: #fff; font-size: 13.5pt; font-weight: 800; padding: 5pt 14pt; border-radius: 4pt; margin-bottom: 14pt; }
.ans-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 18pt; }
.ans-col { border-top: 1.5pt solid #8EB2E5; padding-top: 10pt; }
.ans-head { font-size: 10pt; font-weight: 800; color: #333; margin-bottom: 8pt; }
.ans-lid { background: #6E9CD0; color: #fff; padding: 1.5pt 6pt; border-radius: 3pt; font-size: 8.2pt; margin-right: 4pt; }
.ans-pg { font-size: 7.8pt; color: #777; font-weight: 400; float: right; }
.ans-box { background: #FDF1CE; border-radius: 5pt; padding: 8pt 10pt; margin-bottom: 10pt; }
.ans-sub { font-size: 7.8pt; font-weight: 700; color: #8A6D22; margin-bottom: 3pt; }
.ans-sent { font-size: 8.8pt; line-height: 1.5; }
.ans-help-badge { display: inline-block; background: #7FA9C7; color: #fff; font-size: 7.8pt; font-weight: 700; padding: 2pt 8pt; border-radius: 999pt; margin-bottom: 6pt; }
.ans-help-item { font-size: 8.2pt; line-height: 1.55; color: #444; margin-bottom: 6pt; }
'''

def main():
    master = load_json("source/original_textbook_master.json")
    imani = load_json("assets/illustrations_manifest.json")["scenes"]
    by_target = {}
    for sid, obj in imani.items():
        by_target.setdefault(obj["target"], []).append(obj)

    w1 = master["architecture"]["week_structure"]["weeks"][0]
    pages_html = [
        render_cover(master["manifest"]),
        render_toc(master["architecture"]["week_structure"]),
        render_intro(master["front_matter"], imani),
        render_week_divider(w1),
        # W01D01 (classification_tree + 1 photo S005)
        render_passage(master["lessons"]["W01D01"], by_target.get("W01D01", [])),
        render_worksheet(master["lessons"]["W01D01"]),
        # W01D02 (venn_diagram + 2 photos S006/S007)
        render_passage(master["lessons"]["W01D02"], by_target.get("W01D02", [])),
        render_worksheet(master["lessons"]["W01D02"]),
        # W01D03 (sequence_flow + 1 photo S008)
        render_passage(master["lessons"]["W01D03"], by_target.get("W01D03", [])),
        render_worksheet(master["lessons"]["W01D03"]),
        # Weekly Break W01 (3 real scenes S022~S024) + W04 (Crossword grid)
        render_break_w01(master["weekly_breaks"]["W01"], imani),
        render_break_w04(master["weekly_breaks"]["W04"]),
        # Answer Cover + 2-column Answer Explanation
        render_answer_cover(),
        render_answer_pair([master["answer_key"]["lesson_answers"]["W01D01"], master["answer_key"]["lesson_answers"]["W01D02"]], 100),
    ]

    full_html = f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(pages_html)}</body></html>'
    out_html = os.path.join(ROOT, "reports", "repro_complete_showcase.html")
    out_pdf = os.path.join(ROOT, "reports", "repro_complete_showcase.pdf")
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(full_html)

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME_EXE, headless=True)
        page = browser.new_page(viewport={"width": 755, "height": 1114})
        page.set_content(full_html, wait_until="load")
        overflows = page.evaluate("""() => Array.from(document.querySelectorAll('.page')).map((el, i) => ({
            page: i + 1, overflow_y: el.scrollHeight > el.clientHeight + 2, overflow_x: el.scrollWidth > el.clientWidth + 2
        }))""")
        page.pdf(path=out_pdf, width="7.8667in", height="11.6028in", margin={"top":"0","right":"0","bottom":"0","left":"0"}, print_background=True, prefer_css_page_size=True)
        browser.close()

    bad = [o for o in overflows if o["overflow_y"] or o["overflow_x"]]
    print(f"Rendered 14-page COMPLETE 9-template showcase PDF: {out_pdf}")
    print(f"Overflow check: {len(overflows) - len(bad)}/{len(overflows)} PASS (overflows={bad})")

if __name__ == "__main__":
    main()
