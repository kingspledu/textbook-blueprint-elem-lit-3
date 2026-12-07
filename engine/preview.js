/**
 * engine/preview.js
 * Side-by-side Original Scan vs. Reconstructed New Edition Preview controller.
 */
window.BlueprintPreview = (function () {
  function mountComparison(containerEl, reproPayload, selectedPageId) {
    const pages = (reproPayload.units && reproPayload.units[0] && reproPayload.units[0].pages) || [];
    const target = pages.find((p) => p.page_id === selectedPageId) || pages[0];
    if (!target) {
      containerEl.innerHTML = `<div class="empty-state">No preview pages loaded.</div>`;
      return;
    }
    const pNum = parseInt(target.page_id.replace("PAGE_", ""), 10);
    const origImg = `assets/original_pages/page_${String(pNum).padStart(3, "0")}.jpg`;
    const renderedHtml = window.BlueprintRenderer.renderPage(target);

    containerEl.innerHTML = `
      <div class="compare-grid">
        <div class="compare-pane">
          <div class="compare-pane-header">
            <span>ORIGINAL SCAN — ${target.page_id} (p. ${target.printed_page})</span>
            <span class="pill pill-neutral">Source Edition</span>
          </div>
          <div class="compare-canvas">
            <img src="${origImg}" alt="Original ${target.page_id}" class="orig-scan-img" />
          </div>
        </div>
        <div class="compare-pane">
          <div class="compare-pane-header">
            <span>NEW EDITION RENDER — ${target.layout_id}</span>
            <span class="pill pill-success">Theme: ${reproPayload.theme}</span>
          </div>
          <div class="compare-canvas scaled-render-wrap">
            <div class="scaled-render-inner">${renderedHtml}</div>
          </div>
        </div>
      </div>
    `;
  }

  return { mountComparison };
})();
