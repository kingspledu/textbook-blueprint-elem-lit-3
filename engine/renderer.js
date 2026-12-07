/**
 * engine/renderer.js
 * Deterministic edition renderer: binds new content slots strictly to fixed Great Writing templates.
 */
window.BlueprintRenderer = (function () {
  function esc(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function renderPage(pageSpec) {
    const s = pageSpec.slots || {};
    const layout = pageSpec.layout_id;

    if (layout === "TPL_UNIT_OPENER_LEFT") {
      const objs = (s.objectives || []).map((o) => `<li>• ${esc(o)}</li>`).join("");
      return `
        <div class="gw-page" data-layout="${esc(layout)}">
          <div class="gw-opener-bg">
            <div class="gw-opener-titlebar">
              <span class="gw-opener-num">${esc(s.unit_number)}</span>
              <span class="gw-opener-pipe"></span>
              <span class="gw-opener-title">${esc(s.unit_title)}</span>
            </div>
            <div style="position:absolute;top:52%;left:24mm;right:24mm;text-align:center;opacity:0.72;font-family:var(--gw-font-sans);font-size:9pt;border:1px dashed rgba(255,255,255,0.4);padding:10mm;border-radius:3mm;">
              [Full-Bleed Editorial Photo Slot]<br/>
              <span style="font-size:8.5pt;opacity:0.9;">${esc(s.photo_prompt || "New thematic full-bleed photograph")}</span>
            </div>
            <div class="gw-opener-band">
              <div class="gw-opener-label">OBJECTIVES</div>
              <ul class="gw-opener-list">${objs}</ul>
            </div>
            <div class="gw-footer inverse"><span>${esc(pageSpec.printed_page)}</span><span></span></div>
          </div>
        </div>`;
    }

    if (layout === "TPL_UNIT_OPENER_RIGHT") {
      return `
        <div class="gw-page" data-layout="${esc(layout)}">
          <div class="gw-opener-bg" style="background:linear-gradient(160deg, #1d4e68 0%, #2c6e7a 55%, #163a4f 100%);">
            <div style="position:absolute;top:54%;right:14mm;max-width:65mm;text-align:right;font-family:var(--gw-font-sans);font-size:9pt;font-weight:700;">
              ${esc(s.photo_caption)}
            </div>
            <div class="gw-opener-band" style="align-items:center;">
              <div class="gw-opener-label">FREEWRITE &nbsp;|</div>
              <div style="font-size:10pt;">${esc(s.freewrite_prompt)}</div>
            </div>
            <div class="gw-footer inverse"><span></span><span>${esc(pageSpec.printed_page)}</span></div>
          </div>
        </div>`;
    }

    if (layout === "TPL_GRAMMAR_INTRO") {
      const bullets = (s.bullet_points || []).map((b) => `<li style="margin:1.2mm 0;">${esc(b)}</li>`).join("");
      const ths = (s.table_headers || []).map((h) => `<th>${esc(h)}</th>`).join("");
      const trs = (s.table_rows || [])
        .map((r) => `<tr>${r.map((c) => `<td>${esc(c)}</td>`).join("")}</tr>`)
        .join("");
      const exs = (s.examples || []).map((e) => `<div style="margin:1.5mm 0 1.5mm 6mm;font-family:var(--gw-font-sans);font-size:9.5pt;">${esc(e)}</div>`).join("");
      return `
        <div class="gw-page" data-layout="${esc(layout)}">
          <div class="gw-top-bar"></div>
          <div class="gw-content">
            <h1 class="gw-section-h1">${esc(s.section_title)}</h1>
            <h2 class="gw-subsection-h2">${esc(s.subsection_title)}</h2>
            <p class="gw-body-serif">${esc(s.intro_text)}</p>
            <ul style="margin:0 0 3mm 6mm;padding-left:4mm;font-size:10.5pt;line-height:1.45;">${bullets}</ul>
            <p class="gw-body-serif">${esc(s.closing_intro)}</p>
            <table class="gw-grammar-table">
              <thead><tr>${ths}</tr></thead>
              <tbody>${trs}</tbody>
            </table>
            <p class="gw-body-serif">${esc(s.punctuation_note)}</p>
            ${exs}
          </div>
          <div class="gw-feature-photo-box">
            <div class="gw-feature-caption">${esc(s.photo_caption)}</div>
            <div style="margin:auto;opacity:0.65;font-family:var(--gw-font-sans);font-size:8.5pt;border:1px dashed rgba(255,255,255,0.45);padding:6mm 10mm;border-radius:2mm;">
              [Editorial Feature Photo Region: 210mm × 122mm]
            </div>
          </div>
          <div class="gw-footer inverse"><span>${esc(s.running_footer || pageSpec.printed_page)}</span><span></span></div>
        </div>`;
    }

    if (layout === "TPL_VOCAB_GRID") {
      const steps = (s.steps || []).map((st, i) => `<div><strong>${i + 1}.</strong> ${esc(st)}</div>`).join("");
      const allWords = [];
      (s.word_groups || []).forEach((g) => {
        allWords.push({ isHeader: true, label: g.group });
        (g.words || []).forEach((w) => allWords.push({ isHeader: false, word: w.word, aw: w.aw }));
      });
      const gridHtml = allWords
        .map((item) => {
          if (item.isHeader) {
            return `<div style="grid-column:1/-1;font-weight:700;margin-top:2mm;color:#2B2B2B;">${esc(item.label)}</div>`;
          }
          return `<div class="gw-vocab-item"><span class="gw-checkbox"></span><span>${esc(item.word)}</span>${item.aw ? '<span class="gw-aw-badge">AW</span>' : ""}</div>`;
        })
        .join("");

      return `
        <div class="gw-page" data-layout="${esc(layout)}">
          <div class="gw-top-bar"></div>
          <div class="gw-content">
            <h1 class="gw-section-h1">${esc(s.section_title)}</h1>
            <h2 class="gw-subsection-h2">${esc(s.sound_focus)}</h2>
            <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:6mm;">
              <div style="flex:1;">
                <div class="gw-activity-header">
                  <span class="gw-act-num">ACTIVITY ${esc(s.activity_number)}</span>
                  <span class="gw-act-sep">|</span>
                  <span class="gw-act-title">${esc(s.activity_title)}</span>
                </div>
                <p class="gw-body-serif">${esc(s.directions)}</p>
                <div style="font-size:10pt;line-height:1.55;margin-left:2mm;">${steps}</div>
              </div>
              <div style="width:34mm;height:36mm;border:0.3mm dashed var(--gw-border);display:flex;flex-direction:column;align-items:center;justify-content:center;font-family:var(--gw-font-sans);font-size:8.5pt;color:var(--gw-teal);background:#f6f9fb;">
                <span style="font-size:18pt;">🪐</span>
                <strong style="margin-top:2mm;">${esc(s.anchor_word || "anchor")}</strong>
              </div>
            </div>
            <div class="gw-vocab-box">
              <div class="gw-vocab-box-title">WORDS TO KNOW</div>
              <div class="gw-vocab-grid">${gridHtml}</div>
            </div>
            <div style="font-family:var(--gw-font-sans);font-size:7.5pt;color:#595959;margin-top:2mm;">${esc(s.footnote || "")}</div>
          </div>
          <div class="gw-footer"><span></span><span>${esc(pageSpec.printed_page)}</span></div>
        </div>`;
    }

    if (layout === "TPL_SENTENCES_WORKSHOP") {
      const scrHtml = (s.scrambled_items || [])
        .map((it, i) => `<div class="gw-exercise-item"><strong>${i + 1}.</strong> ${esc(it)}<div class="gw-writing-line"></div></div>`)
        .join("");
      const modelHtml = s.error_model
        ? `<div class="gw-exercise-item"><strong>1.</strong> ${esc(s.error_model.wrong)}<div class="gw-model-answer">${esc(s.error_model.correct)}</div></div>`
        : "";
      const errHtml = (s.error_items || [])
        .map((it, i) => `<div class="gw-exercise-item"><strong>${i + 2}.</strong> ${esc(it)}<div class="gw-writing-line"></div></div>`)
        .join("");

      return `
        <div class="gw-page" data-layout="${esc(layout)}">
          <div class="gw-top-bar"></div>
          <div class="gw-content">
            <h1 class="gw-section-h1">${esc(s.section_title)}</h1>
            <div class="gw-activity-header">
              <span class="gw-act-num">ACTIVITY ${esc(s.activity_1_number)}</span>
              <span class="gw-act-sep">|</span>
              <span class="gw-act-title">${esc(s.activity_1_title)}</span>
            </div>
            <p class="gw-body-serif">${esc(s.activity_1_directions)}</p>
            ${scrHtml}
            <div class="gw-activity-header" style="margin-top:6mm;">
              <span class="gw-act-num">ACTIVITY ${esc(s.activity_2_number)}</span>
              <span class="gw-act-sep">|</span>
              <span class="gw-act-title">${esc(s.activity_2_title)}</span>
            </div>
            <p class="gw-body-serif">${esc(s.activity_2_directions)}</p>
            ${modelHtml}
            ${errHtml}
          </div>
          <div class="gw-footer"><span>${esc(s.running_footer || pageSpec.printed_page)}</span><span></span></div>
        </div>`;
    }

    if (layout === "TPL_WRITING_CLOZE") {
      const bankHtml = (s.word_bank || []).map((w) => `<div>${esc(w)}</div>`).join("");
      const clozeHtml = (s.cloze_segments || [])
        .map((seg) => `<sup><strong>${seg.num}</strong></sup> ${esc(seg.before)} <span class="gw-blank"></span> ${esc(seg.after)} `)
        .join("");

      return `
        <div class="gw-page" data-layout="${esc(layout)}">
          <div class="gw-top-bar"></div>
          <div class="gw-content">
            <h1 class="gw-section-h1">${esc(s.section_title)}</h1>
            <div class="gw-activity-header">
              <span class="gw-act-num">ACTIVITY ${esc(s.activity_number)}</span>
              <span class="gw-act-sep">|</span>
              <span class="gw-act-title">${esc(s.activity_title)}</span>
            </div>
            <p class="gw-body-serif">${esc(s.directions)}</p>
            <div class="gw-word-bank">${bankHtml}</div>
            <div class="gw-para-title">${esc(s.paragraph_title)}</div>
            <div class="gw-cloze-para">${clozeHtml}</div>
          </div>
          <div class="gw-feature-photo-box" style="height:115mm;align-items:flex-end;">
            <div class="gw-feature-caption" style="text-align:right;">${esc(s.photo_caption)}</div>
            <div style="margin:auto;opacity:0.65;font-family:var(--gw-font-sans);font-size:8.5pt;border:1px dashed rgba(255,255,255,0.45);padding:6mm 10mm;border-radius:2mm;">
              [Editorial Context Photo Region: 210mm × 115mm]
            </div>
          </div>
          <div class="gw-footer inverse"><span>${esc(s.running_footer || pageSpec.printed_page)}</span><span></span></div>
        </div>`;
    }

    return `<div class="gw-page"><div class="gw-content"><p>Template <code>${esc(layout)}</code> preview ready.</p></div></div>`;
  }

  return { renderPage };
})();
