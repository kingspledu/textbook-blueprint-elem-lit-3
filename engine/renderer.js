// engine/renderer.js — Deterministic JIS B5 Same-Edition Textbook Renderer
function esc(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

export class TextbookRenderer {
  renderDayOpener(pkg, pageNumber = 36) {
    const d = pkg.day_opener;
    const isOdd = pageNumber % 2 === 1;
    const exprHtml = (d.essential_expressions || [])
      .map((e) => `<li>${esc(e)}</li>`)
      .join("");
    const kwHtml = (d.key_words || [])
      .map(
        (k) => `<tr><td class="kw-word">${esc(k.word)}</td><td>${esc(k.example)}</td></tr>`
      )
      .join("");

    return `
      <div class="b5-page" data-layout="LAYOUT_DAY_OPENER">
        <div class="b5-day-top">
          <div class="b5-day-badge">
            <div class="unit-lbl">UNIT · ${esc(pkg.unit_number)}</div>
            <div class="day-lbl">Day ${esc(d.day_number)}</div>
          </div>
          <div class="b5-word-of-life">
            <div class="wol-title">The Word of Life:</div>
            <div class="wol-quote">"${esc(d.word_of_life?.quote)}" &nbsp;<strong>${esc(d.word_of_life?.source)}</strong></div>
          </div>
        </div>

        <div class="b5-sub-heading">Today's Essential Expressions</div>
        <ul class="b5-expressions-list">${exprHtml}</ul>

        <div class="b5-sub-heading">Today's Key Words</div>
        <table class="b5-keywords-table"><tbody>${kwHtml}</tbody></table>

        <div class="b5-footer ${isOdd ? "recto" : "verso"}">
          <span>UNIT · ${esc(pkg.unit_number)}</span>
          <span class="b5-folio-circle">${esc(pageNumber)}</span>
        </div>
      </div>
    `;
  }

  renderDialogue(pkg, pageNumber = 27) {
    const dlg = pkg.dialogue;
    const isOdd = pageNumber % 2 === 1;
    const turnsHtml = (dlg.turns || [])
      .map(
        (t) => `<tr><td class="spk">${esc(t.speaker)}:</td><td>${esc(t.text)}</td></tr>`
      )
      .join("");

    return `
      <div class="b5-page" data-layout="LAYOUT_DIALOGUE">
        <div class="b5-running-header">DAY · ${esc(pkg.day_opener?.day_number || 2)}</div>
        <div class="b5-sec-header">
          <div class="b5-sec-bar"></div>
          <div class="b5-sec-titles">
            <div class="b5-sec-title">DIALOGUE</div>
            <div class="b5-sec-subtitle">${esc(dlg.title)}</div>
          </div>
        </div>
        <div class="b5-setting">➔ Setting: ${esc(dlg.setting)}</div>

        <div class="b5-illustration-placeholder">
          <div style="font-weight:700; color:#539892; font-size:10pt; margin-bottom:2mm;">[ GRAYSCALE SCENE ILLUSTRATION SLOT — 146 × 54 mm ]</div>
          <div style="font-size:9pt; max-width:115mm;">${esc(dlg.illustration_brief || dlg.setting)}</div>
        </div>

        <div class="b5-dialogue-card">
          <div class="b5-arrow-badge">➔</div>
          <table class="b5-dialogue-table"><tbody>${turnsHtml}</tbody></table>
        </div>

        <div class="b5-footer ${isOdd ? "recto" : "verso"}">
          <span>UNIT · ${esc(pkg.unit_number)}</span>
          <span class="b5-folio-circle">${esc(pageNumber)}</span>
        </div>
      </div>
    `;
  }

  renderDrill(pkg, pageNumber = 28) {
    const dr = pkg.drill;
    const isOdd = pageNumber % 2 === 1;
    const cuesHtml = (dr.cues || [])
      .map(
        (c, i) => `<div class="b5-cue-item"><span class="b5-cue-num">${i + 1}.</span><span>${esc(c)}</span></div>`
      )
      .join("");

    return `
      <div class="b5-page" data-layout="LAYOUT_DRILL">
        <div class="b5-running-header">DAY · ${esc(pkg.day_opener?.day_number || 2)}</div>
        <div class="b5-sec-header">
          <div class="b5-sec-num">2</div>
          <div class="b5-sec-titles">
            <div class="b5-sec-title">${esc(dr.title || "SUBSTITUTION")}</div>
            <div class="b5-sec-subtitle">${esc(dr.subtitle)}</div>
          </div>
        </div>

        <div class="b5-setting">➔ ${esc(dr.instruction)}</div>
        <div class="b5-model-box"><strong>Model:</strong> ${esc(dr.model)}</div>
        <div class="b5-cue-grid">${cuesHtml}</div>

        <div class="b5-footer ${isOdd ? "recto" : "verso"}">
          <span>UNIT · ${esc(pkg.unit_number)}</span>
          <span class="b5-folio-circle">${esc(pageNumber)}</span>
        </div>
      </div>
    `;
  }
}
