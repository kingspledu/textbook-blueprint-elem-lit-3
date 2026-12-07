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

def render_week_divider(week_obj):
    wnum = week_obj["week_number"]
    folio = week_obj["divider_page"]["printed_page_number"]
    rows = []
    for l in week_obj["lessons"]:
        rows.append(f'''
          <tr>
            <td class="wd-day">{l["day"]}</td>
            <td class="wd-content">
              <div class="wd-title">{esc(l["body_title"])}</div>
              <div class="wd-meta">| {esc(l["genre"])} | {esc(l["subject"])} {esc(l["grade_term"])}</div>
            </td>
            <td class="wd-pages">{l["passage_printed"]}~{l["worksheet_printed"]}쪽</td>
            <td class="wd-date">월 &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; 일</td>
            <td class="wd-rate">😺 &nbsp; 😺 &nbsp; 😺</td>
          </tr>
        ''')
    return f'''
    <div class="page page-week-divider">
      <div class="wd-hero">실전</div>
      <div class="wd-week-num"><span>{wnum}</span>주</div>
      <table class="wd-table">
        <thead>
          <tr>
            <th style="width:9%">일차</th>
            <th style="width:41%">공부할 내용</th>
            <th style="width:15%">쪽수</th>
            <th style="width:17%">공부할 날</th>
            <th style="width:18%">스스로 평가</th>
          </tr>
        </thead>
        <tbody>{"".join(rows)}</tbody>
      </table>
      <div class="folio folio-right" style="color:#fff">{folio}</div>
    </div>
    '''

def render_passage(lesson):
    is_guide = lesson["passage_structure"].get("is_learning_guide_variant", False)
    paras = "".join(
        f'<p class="para"><span class="para-pill">{esc(p["label"])}</span> {esc(p["verified_text"])}</p>'
        for p in lesson["passage_structure"]["paragraphs"]
    )
    img_html = ""
    slots = lesson["passage_structure"].get("image_slots") or []
    if slots:
        cap = esc(slots[0].get("caption") or "")
        img_html = f'''
        <div class="image-slot">
          <div class="passage-img-placeholder">[이미지 슬롯: {esc(slots[0].get("slot_id", "IMG"))}]</div>
          {f'<div class="image-caption">{cap}</div>' if cap else ''}
        </div>'''
    gloss = "".join(
        f'<div class="gloss-row"><span class="gloss-term">{esc(g["term"])}</span> {esc(g["definition"])}</div>'
        for g in lesson["passage_structure"].get("glossary_slots", [])
    )
    frame_cls = "passage-frame guide-frame" if is_guide else "passage-frame standard-frame"
    guide_badge = '<div class="guide-badge">학습 길잡이</div>' if is_guide else ""
    return f'''
    <div class="page page-passage">
      <div class="day-ribbon-wrap">
        <div class="day-ribbon">
          <div class="day-num-row"><span class="day-num">{lesson["day"]}</span><span class="day-unit">일차</span></div>
          <div class="day-mode">실전</div>
        </div>
        {guide_badge}
      </div>
      <div class="{frame_cls}">
        <div class="meta-row">
          <div class="meta-pill"><span>{esc(lesson["genre"])}</span><span class="meta-sep">|</span><span class="meta-subj">{esc(lesson["subject"])} {esc(lesson["grade_term"])}</span></div>
        </div>
        <h1 class="passage-title">{esc(lesson["title"]["body_title"])}</h1>
        <div class="paragraphs">{paras}</div>
        {img_html}
      </div>
      <div class="glossary-wrap">
        <div class="glossary-badge">낱말 풀이</div>
        <div class="glossary-box">{gloss}</div>
      </div>
      <div class="folio folio-left">{lesson["pages"]["passage"]}</div>
    </div>
    '''

def render_organizer_generic(org):
    otype = org.get("type", "generic")
    if otype == "classification_tree" and "root_node" in org and "branches" in org:
        rn = org["root_node"]
        rlines = "<br>".join(esc(x) for x in rn.get("prefix_lines", [rn.get("label", "")]))
        rblank = render_syllable_boxes(rn["syllable_blank"]["syllable_count"]) if rn.get("syllable_blank") else ""
        brs = []
        for br in org["branches"]:
            bdesc = render_segments(br.get("segments", [])) or esc(br.get("text", ""))
            brs.append(f'<div class="org-branch-row"><div class="org-connector-h"></div><div class="org-sub-node">{esc(br.get("label",""))}</div><div class="org-connector-h2"></div><div class="org-desc-box">{bdesc}</div></div>')
        return f'<div class="organizer-tree"><div class="org-root-node"><div class="org-root-text">{rlines}</div>{rblank}</div><div class="org-stem-h"></div><div class="org-branches-col">{"".join(brs)}</div></div>'
    # Clean structured fallback for all other diagram types (venn, sequence, timeline, contrast, table)
    summary_lines = []
    if org.get("title"):
        summary_lines.append(f'<div class="org-pill-title">{esc(org["title"])}</div>')
    def collect_items(obj):
        items = []
        if isinstance(obj, dict):
            if "label" in obj and ("segments" in obj or "items" in obj or "text" in obj):
                txt = render_segments(obj.get("segments", [])) if obj.get("segments") else esc(obj.get("text", ""))
                if not txt and isinstance(obj.get("items"), list):
                    txt = " · ".join(render_segments(x.get("segments", [])) if isinstance(x, dict) and x.get("segments") else esc(x if isinstance(x, str) else x.get("text", "")) for x in obj["items"])
                items.append((esc(obj["label"]), txt))
            else:
                for v in obj.values():
                    items.extend(collect_items(v))
        elif isinstance(obj, list):
            for v in obj:
                items.extend(collect_items(v))
        return items
    pairs = collect_items(org)
    if pairs:
        cards = "".join(f'<div class="org-generic-row"><div class="org-sub-node">{k}</div><div class="org-desc-box">{v}</div></div>' for k, v in pairs[:5])
        return f'<div class="org-generic">{"".join(summary_lines)}{cards}</div>'
    return f'<div class="org-generic"><div class="org-pill-title">도식 유형: {esc(otype)}</div></div>'

def render_worksheet(lesson):
    ld = lesson["learning_data"]
    rows = []
    for row in ld["paragraph_analysis"]:
        kw = esc(row.get("keyword_display", ""))
        ms = esc(row.get("main_sentence_template", ""))
        rows.append(f'<tr><td class="col-pnum">{row["paragraph_number"]}</td><td class="col-kw">{kw}</td><td class="col-ms">{ms}</td></tr>')
    ov = ld["overall_core_content"]
    ov_kw = esc(ov.get("keyword_display", ""))
    ov_pref = esc(ov.get("main_sentence_prefix", ov.get("main_sentence_template", "")))
    rows.append(f'<tr class="row-overall"><td class="col-pnum">전체</td><td class="col-kw">{ov_kw}</td><td class="col-ms"><div>{ov_pref} <span class="write-line-inline"></span></div><div class="write-line-full"></div></td></tr>')

    org_html = render_organizer_generic(ld["summary_organizer"])
    os_obj = ld["one_sentence_summary"]
    if os_obj.get("segments"):
        os_html = render_segments(os_obj["segments"])
    else:
        os_html = esc(os_obj.get("prefix", "")) + ' <span class="write-line-inline"></span><div class="write-line-full"></div>'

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
        <table class="core-table"><thead><tr><th class="col-pnum">문단</th><th class="col-kw">핵심</th><th class="col-ms">중심 문장</th></tr></thead><tbody>{"".join(rows)}</tbody></table>
        <div class="sec-tab-row sec-gap"><div class="sec-tab"><span class="sec-tab-bar"></span>내용 간추리기</div></div>
        {org_html}
        <div class="sec-tab-row sec-gap"><div class="sec-tab"><span class="sec-tab-bar"></span>한 문장 정리하기</div></div>
        <div class="one-sentence-box"><div class="one-sentence-text">{os_html}</div></div>
      </div>
      <div class="folio folio-right">{lesson["pages"]["worksheet"]}</div>
    </div>
    '''

def render_break_page(brk, folio):
    title = esc(brk.get("activity_title", "쉬어가기"))
    instr = esc(brk.get("instructions", brk.get("instruction", "")))
    return f'''
    <div class="page page-break">
      <div class="break-pink-badge">쉬어<br>가기</div>
      <h1 class="break-title">{title}</h1>
      <p class="break-instr">{instr}</p>
      <div class="break-body-card">
        <div style="font-size:10pt;color:#666;margin-bottom:8pt;">활동 유형: <b>{esc(brk.get("activity_type", ""))}</b></div>
        <pre style="white-space:pre-wrap;font-size:8.5pt;line-height:1.5;color:#444;font-family:inherit;">{esc(json.dumps({k:v for k,v in brk.items() if k not in ('book_id','source_verification')}, ensure_ascii=False, indent=2)[:1500])}</pre>
      </div>
      <div class="folio folio-left">{folio}</div>
    </div>
    '''

def render_answer_pair(ans_list, folio):
    cols = []
    for a in ans_list:
        ht = a.get("help_text") or {}
        if isinstance(ht, dict):
            ht_html = "".join(f'<div class="ans-help-item"><b>• {esc(k)}</b><br>{esc(v)}</div>' for k, v in ht.items())
        else:
            ht_html = f'<div class="ans-help-item">{esc(ht)}</div>'
        os_ans = a["one_sentence_answer"].get("full_sentence", "")
        cols.append(f'''
          <div class="ans-col">
            <div class="ans-head"><span class="ans-lid">{esc(a["lesson_id"])}</span> {esc(a["passage_title"])} <span class="ans-pg">{a["passage_printed_pages"][0]}~{a["passage_printed_pages"][1]}쪽</span></div>
            <div class="ans-box">
              <div class="ans-sub">한 문장 정리하기 정답</div>
              <div class="ans-sent">{esc(os_ans)}</div>
            </div>
            <div class="ans-help-badge">도움말</div>
            {ht_html}
          </div>
        ''')
    return f'''
    <div class="page page-answer">
      <div class="ans-top-badge">정답과 해설</div>
      <div class="ans-grid">{"".join(cols)}</div>
      <div class="folio folio-left">{folio} 정답과 해설</div>
    </div>
    '''

CSS = '''
@page { size: 566.4pt 835.4pt; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: 'Malgun Gothic', 'Noto Sans KR', sans-serif; color: #2E2E2E; background: #fff; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.page { position: relative; width: 566.4pt; height: 835.4pt; overflow: hidden; page-break-after: always; background: #fff; }
.folio { position: absolute; bottom: 22pt; font-size: 9.8pt; font-weight: 700; color: #555; }
.folio-left { left: 54pt; }
.folio-right { right: 54pt; }
/* Week Divider */
.page-week-divider { background: #7FA9E0; padding: 48pt 46pt; }
.wd-hero { font-size: 110pt; font-weight: 900; color: #fff; text-align: right; margin-top: 130pt; letter-spacing: 6pt; }
.wd-week-num { text-align: right; font-size: 28pt; font-weight: 800; color: #3D6298; margin-top: 110pt; margin-bottom: 14pt; }
.wd-week-num span { font-size: 46pt; }
.wd-table { width: 100%; border-collapse: collapse; background: #fff; font-size: 9pt; }
.wd-table th { background: #5C89C7; color: #fff; padding: 6pt; border: 0.7pt solid #B8CEE9; }
.wd-table td { padding: 7pt 8pt; border: 0.7pt solid #C8D9EE; text-align: center; }
.wd-day { background: #C2D7F3; font-weight: 800; color: #2F568B; }
.wd-content { text-align: left !important; }
.wd-title { font-weight: 700; color: #333; }
.wd-meta { font-size: 7.8pt; color: #5C7AA3; margin-top: 2pt; }
/* Passage */
.day-ribbon-wrap { position: absolute; left: 4pt; top: 52pt; width: 66pt; z-index: 3; }
.day-ribbon { background: #6E9CD0; color: #fff; padding: 8pt 6pt 10pt 8pt; clip-path: polygon(0 0, 100% 0, 86% 24%, 100% 48%, 100% 100%, 0 100%); text-align: center; }
.day-num-row { display: flex; align-items: baseline; justify-content: center; gap: 2pt; }
.day-num { font-size: 23pt; font-weight: 800; line-height: 1; }
.day-unit { font-size: 9.5pt; font-weight: 700; }
.day-mode { font-size: 19pt; font-weight: 800; margin-top: 4pt; }
.guide-badge { margin-top: 2pt; background: #F6DB7D; color: #7D5317; font-size: 8.5pt; font-weight: 700; text-align: center; padding: 3.5pt 2pt; }
.passage-frame { position: absolute; left: 76pt; top: 52pt; width: 435pt; height: 610pt; padding: 12pt 20pt; }
.guide-frame { background: #F2FAFF; border: 1.8pt solid #6E9CD0; }
.meta-row { display: flex; justify-content: flex-end; margin-bottom: 6pt; }
.meta-pill { background: #8EB2E5; color: #fff; font-size: 8.2pt; font-weight: 700; padding: 2.5pt 9pt; border-radius: 999pt; display: inline-flex; gap: 4pt; }
.meta-subj { color: #1E3A63; }
.passage-title { text-align: center; font-size: 16pt; font-weight: 800; color: #444; margin-bottom: 12pt; }
.paragraphs { font-size: 10.8pt; line-height: 1.9; text-align: justify; word-break: keep-all; }
.para { margin-bottom: 8pt; }
.para-pill { display: inline-block; background: #87AFE0; color: #fff; font-size: 8pt; font-weight: 700; padding: 1.5pt 7pt; border-radius: 999pt; margin-right: 3pt; line-height: 1.2; }
.image-slot { margin-top: 12pt; display: flex; flex-direction: column; align-items: center; }
.passage-img-placeholder { width: 170pt; height: 95pt; background: #EBF4FC; border: 1pt dashed #7FA9E0; display: flex; align-items: center; justify-content: center; color: #4A6C94; font-size: 8.5pt; }
.image-caption { margin-top: 3pt; font-size: 8.2pt; color: #555; }
.glossary-wrap { position: absolute; left: 74pt; top: 706pt; width: 437pt; }
.glossary-badge { display: inline-block; background: #C2AE87; color: #fff; font-size: 8pt; font-weight: 700; padding: 2pt 10pt; border-radius: 999pt; margin-bottom: 3pt; }
.glossary-box { background: #FCFBF2; padding: 6pt 10pt; font-size: 8pt; line-height: 1.55; color: #444; }
.gloss-term { color: #B34B3B; font-weight: 700; margin-right: 4pt; }
/* Worksheet */
.ws-top-bar { position: absolute; left: 44pt; top: 36pt; width: 448pt; display: flex; align-items: center; justify-content: space-between; }
.ws-header-left { display: flex; align-items: center; gap: 8pt; }
.mascot-badge { width: 22pt; height: 22pt; border-radius: 50%; background: #FFF1B8; border: 1.2pt solid #8C6D3F; display: flex; align-items: center; justify-content: center; font-size: 12pt; }
.ws-prompt { font-size: 10pt; font-weight: 700; color: #555; border-bottom: 1pt solid #bbb; padding-bottom: 2pt; }
.ws-date-pill { background: #F4EC9F; border-radius: 999pt; padding: 4pt 10pt; display: flex; align-items: center; gap: 4pt; font-size: 8.2pt; font-weight: 700; color: #6B5D27; }
.date-input { display: inline-block; width: 30pt; height: 16pt; background: #fff; border-radius: 999pt; }
.week-edge-tab { position: absolute; right: 0; top: 130pt; width: 40pt; height: 44pt; background: #C9CCF4; color: #4E5494; display: flex; align-items: baseline; justify-content: center; padding-top: 8pt; font-weight: 800; }
.wk-num { font-size: 20pt; }
.notebook-frame { position: absolute; left: 46pt; top: 72pt; width: 446pt; height: 702pt; border: 1.2pt solid #DCDCDC; padding: 0 16pt 12pt 20pt; background: #fff; }
.notebook-rings { position: absolute; left: -10pt; top: 18pt; height: 660pt; display: flex; flex-direction: column; justify-content: space-between; }
.nb-ring { width: 18pt; height: 7pt; border-radius: 999pt; border: 1.4pt solid #D2D2D2; background: #F6F6F6; }
.sec-tab-row { margin-left: -23pt; }
.sec-gap { margin-top: 14pt; }
.sec-tab { display: inline-flex; align-items: center; gap: 6pt; background: #BDE4F7; color: #2B5E86; font-size: 9.5pt; font-weight: 800; padding: 3.5pt 14pt 3.5pt 0; clip-path: polygon(0 0, 100% 0, 92% 100%, 0 100%); }
.sec-tab-bar { display: inline-block; width: 5pt; height: 16pt; background: #74B4DF; }
.ws-table-title { text-align: center; font-size: 11.5pt; font-weight: 800; color: #444; margin: 5pt 0 6pt; }
.core-table { width: 100%; border-collapse: collapse; font-size: 8.8pt; line-height: 1.5; }
.core-table th { background: #ECF8CE; color: #4B6B2A; padding: 4.5pt; border-bottom: 1.2pt solid #B6D888; border-right: 0.7pt dashed #CDE0B1; }
.core-table td { padding: 5.5pt 6pt; border-bottom: 0.7pt dashed #D5E2C4; border-right: 0.7pt dashed #D5E2C4; }
.col-pnum { width: 9%; text-align: center; font-weight: 700; }
.col-kw { width: 29%; text-align: center; }
.col-ms { width: 62%; word-break: keep-all; }
.write-line-inline { display: inline-block; width: 95pt; border-bottom: 0.9pt solid #999; }
.write-line-full { height: 14pt; border-bottom: 0.9pt solid #999; margin-top: 3pt; }
.organizer-tree { display: flex; align-items: center; margin-top: 8pt; }
.org-root-node { width: 82pt; background: #DCF0BE; border-radius: 6pt; padding: 8pt 6pt; text-align: center; font-size: 9pt; font-weight: 700; color: #38521E; }
.org-stem-h, .org-connector-h, .org-connector-h2 { width: 12pt; height: 1.2pt; background: #9BB386; }
.org-branches-col { flex: 1; border-left: 1.2pt solid #9BB386; display: flex; flex-direction: column; gap: 7pt; }
.org-branch-row, .org-generic-row { display: flex; align-items: center; gap: 6pt; }
.org-generic { margin-top: 8pt; display: flex; flex-direction: column; gap: 6pt; }
.org-pill-title { align-self: center; background: #DCF0BE; color: #38521E; font-weight: 700; font-size: 9pt; padding: 3pt 12pt; border-radius: 5pt; }
.org-sub-node { width: 76pt; background: #DCF0BE; border-radius: 5pt; padding: 7pt 5pt; text-align: center; font-size: 8.8pt; font-weight: 700; color: #38521E; flex-shrink: 0; }
.org-desc-box { flex: 1; background: #F7FBE9; border-radius: 5pt; padding: 6pt 9pt; font-size: 8.8pt; line-height: 1.6; }
.syl-group { display: inline-flex; vertical-align: middle; margin: 0 2pt; }
.syl-box { display: inline-block; width: 20pt; height: 20pt; background: #fff; border: 0.9pt solid #888; margin-left: -0.9pt; }
.syl-box:first-child { margin-left: 0; }
.one-sentence-box { margin-top: 8pt; background: #FDF1CE; border-radius: 7pt; padding: 10pt 12pt; }
.one-sentence-text { font-size: 9.2pt; line-height: 2.15; word-break: keep-all; }
/* Break */
.page-break { background: #FFFBE7; padding: 48pt 54pt; }
.break-pink-badge { position: absolute; left: 0; top: 0; width: 96pt; height: 96pt; background: #F5A3BC; color: #fff; font-size: 20pt; font-weight: 900; border-bottom-right-radius: 90pt; padding: 16pt 18pt; line-height: 1.15; }
.break-title { margin-left: 72pt; margin-top: 20pt; font-size: 19pt; font-weight: 800; color: #444; }
.break-instr { margin-top: 22pt; font-size: 10.5pt; color: #555; }
.break-body-card { margin-top: 18pt; background: #fff; border: 1.2pt solid #F0D9A8; border-radius: 10pt; padding: 16pt; height: 590pt; overflow: hidden; }
/* Answer */
.page-answer { background: #fff; padding: 42pt 36pt; }
.ans-top-badge { display: inline-block; background: #ED874E; color: #fff; font-size: 14pt; font-weight: 800; padding: 5pt 14pt; border-radius: 4pt; margin-bottom: 16pt; }
.ans-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 18pt; }
.ans-col { border-top: 1.5pt solid #8EB2E5; padding-top: 10pt; }
.ans-head { font-size: 10.5pt; font-weight: 800; color: #333; margin-bottom: 8pt; }
.ans-lid { background: #6E9CD0; color: #fff; padding: 1.5pt 6pt; border-radius: 3pt; font-size: 8.5pt; margin-right: 4pt; }
.ans-pg { font-size: 8pt; color: #777; font-weight: 400; float: right; }
.ans-box { background: #FDF1CE; border-radius: 5pt; padding: 8pt 10pt; margin-bottom: 10pt; }
.ans-sub { font-size: 8pt; font-weight: 700; color: #8A6D22; margin-bottom: 3pt; }
.ans-sent { font-size: 9pt; line-height: 1.5; color: #333; }
.ans-help-badge { display: inline-block; background: #7FA9C7; color: #fff; font-size: 8pt; font-weight: 700; padding: 2pt 8pt; border-radius: 999pt; margin-bottom: 6pt; }
.ans-help-item { font-size: 8.4pt; line-height: 1.55; color: #444; margin-bottom: 7pt; }
'''

def main():
    master = load_json("source/original_textbook_master.json")
    w1 = master["architecture"]["week_structure"]["weeks"][0]
    pages_html = [render_week_divider(w1)]
    for lmeta in w1["lessons"]:
        lid = lmeta["lesson_id"]
        lesson = master["lessons"][lid]
        pages_html.append(render_passage(lesson))
        pages_html.append(render_worksheet(lesson))
    pages_html.append(render_break_page(master["weekly_breaks"]["W01"], 56))
    pages_html.append(render_answer_pair([master["answer_key"]["lesson_answers"]["W01D01"], master["answer_key"]["lesson_answers"]["W01D02"]], 100))

    full_html = f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(pages_html)}</body></html>'
    out_html = os.path.join(ROOT, "reports", "repro_week01_sample.html")
    out_pdf = os.path.join(ROOT, "reports", "repro_week01_sample.pdf")
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(full_html)

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME_EXE, headless=True)
        page = browser.new_page(viewport={"width": 755, "height": 1114})
        page.set_content(full_html, wait_until="load")
        page.pdf(path=out_pdf, width="7.8667in", height="11.6028in", margin={"top":"0","right":"0","bottom":"0","left":"0"}, print_background=True, prefer_css_page_size=True)
        browser.close()
    print(f"Rendered 13-page Week 1 + Answer sample booklet: {out_pdf}")

if __name__ == "__main__":
    main()
