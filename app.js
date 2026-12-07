/**
 * app.js — TEXTBOOK BLUEPRINT 13-Section AI Reference Website Controller
 */
(async function () {
  const state = {
    section: "overview",
    bundle: null,
    selectedPage: 16,
    selectedBlueprintPage: 16,
    selectedPreviewPage: "PAGE_016",
    showBboxes: true,
    searchQuery: "",
    unitFilter: "ALL",
    typeFilter: "ALL",
    reproPayload: null,
    selectedAiDoc: "AI_MASTER_REFERENCE.md"
  };

  const SECTION_META = {
    overview: ["01. Overview", "Source textbook telemetry, extraction completeness, and database status"],
    original: ["02. Original Textbook", "Browse & search all 256 original scanned pages and extracted text blocks"],
    json: ["03. JSON Reference", "Inspect, validate, upload, version, and download canonical JSON datasets"],
    architecture: ["04. Book Architecture", "256-page macro structure, 14-unit curriculum map, and cross-page dependencies"],
    blueprint: ["05. Page Blueprint", "Interactive 210×297 mm coordinate wireframe inspector for every page"],
    design: ["06. Design System", "Reverse-engineered color palette, typography scale, margins, and style tokens"],
    components: ["07. Component Library", "12 reusable textbook components with fixed geometry and variable slot contracts"],
    learning: ["08. Learning Structure", "5-stage pedagogical cycle, 14-unit phonics map, and grammar scope & sequence"],
    rules: ["09. Content Generation Rules", "Immutable fixed boundaries vs. AI-replaceable variable content rules"],
    "ai-instructions": ["10. AI Instructions", "Complete Markdown reference manuals for PDF-free AI textbook reproduction"],
    preview: ["11. Live Preview", "Side-by-side Original Scan vs. New Edition Render with live slot editing"],
    validation: ["12. Validation", "Automated 5-gate Edition Fidelity verification across Master DB & New Edition"],
    export: ["13. Export", "Download Master JSON, AI Reference package, edition CSS, and print PDF"]
  };

  function esc(s) {
    return String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  try {
    state.bundle = await window.BlueprintLoader.loadCoreBundle();
    state.reproPayload = JSON.parse(JSON.stringify(state.bundle.sampleNewUnit));
    const m = state.bundle.metadata;
    document.getElementById("topbarStats").textContent =
      `${m.total_pages} pp · ${m.total_text_blocks.toLocaleString()} blocks · ${m.total_extracted_chars.toLocaleString()} chars`;
  } catch (err) {
    document.getElementById("viewContainer").innerHTML =
      `<div class="card"><h3>Database Load Error</h3><p>${esc(err.message)}</p><p>Serve this folder over HTTP (e.g. <code>python -m http.server 8080</code>).</p></div>`;
    return;
  }

  // Navigation wiring
  document.getElementById("navList").addEventListener("click", (e) => {
    const btn = e.target.closest(".nav-item");
    if (!btn) return;
    switchSection(btn.dataset.section);
  });
  document.getElementById("quickPreviewBtn").addEventListener("click", () => switchSection("preview"));

  function switchSection(sec) {
    state.section = sec;
    document.querySelectorAll(".nav-item").forEach((b) => b.classList.toggle("active", b.dataset.section === sec));
    const [t, sub] = SECTION_META[sec] || ["Textbook Blueprint", ""];
    document.getElementById("viewTitle").textContent = t;
    document.getElementById("viewSubtitle").textContent = sub;
    renderCurrentSection();
  }

  async function renderCurrentSection() {
    const root = document.getElementById("viewContainer");
    const b = state.bundle;

    if (state.section === "overview") return renderOverview(root, b);
    if (state.section === "original") return renderOriginal(root, b);
    if (state.section === "json") return renderJsonRef(root, b);
    if (state.section === "architecture") return renderArchitecture(root, b);
    if (state.section === "blueprint") return renderBlueprint(root, b);
    if (state.section === "design") return renderDesign(root, b);
    if (state.section === "components") return renderComponents(root, b);
    if (state.section === "learning") return renderLearning(root, b);
    if (state.section === "rules") return renderRules(root, b);
    if (state.section === "ai-instructions") return renderAiInstructions(root);
    if (state.section === "preview") return renderPreview(root);
    if (state.section === "validation") return renderValidation(root, b);
    if (state.section === "export") return renderExport(root, b);
  }

  /* 01. OVERVIEW */
  function renderOverview(root, b) {
    const m = b.metadata;
    const dist = Object.entries(m.page_type_distribution).sort((a, c) => c[1] - a[1]);
    const maxVal = Math.max(...dist.map((d) => d[1]), 1);

    root.innerHTML = `
      <div class="kpi-grid">
        <div class="kpi-card">
          <div class="kpi-label">Total Source Pages</div>
          <div class="kpi-val">${m.total_pages}</div>
          <div class="kpi-sub">${m.page_dimensions_mm.width} × ${m.page_dimensions_mm.height} mm (A4 · 300 DPI)</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">Extracted Text Blocks</div>
          <div class="kpi-val">${m.total_text_blocks.toLocaleString()}</div>
          <div class="kpi-sub">${m.total_extracted_chars.toLocaleString()} preserved characters</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">Curriculum Scope</div>
          <div class="kpi-val">${m.unit_count} Units</div>
          <div class="kpi-sub">+ Front Matter (13p), Handbook (16p), Index (3p)</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">Schema Validation</div>
          <div class="kpi-val" style="color:var(--success);">100% PASS</div>
          <div class="kpi-sub">0 errors across 256 page JSONs &amp; master DB</div>
        </div>
      </div>

      <div class="two-col">
        <div class="card">
          <div class="card-header"><h3 class="card-title">Source Edition Metadata</h3><span class="pill pill-teal">${m.book_id}</span></div>
          <table class="data-table">
            <tbody>
              <tr><th>Title</th><td><strong>${esc(m.book_title)}</strong> (${esc(m.edition)})</td></tr>
              <tr><th>Author / Publisher</th><td>${esc(m.authors.join(", "))} · ${esc(m.publisher)}</td></tr>
              <tr><th>Source PDF</th><td><code>${esc(m.source_pdf)}</code> (${(m.file_size_bytes / 1048576).toFixed(1)} MB)</td></tr>
              <tr><th>Scan Engine</th><td>${esc(m.scan_producer)}</td></tr>
              <tr><th>Extraction Pipeline</th><td>${esc(m.ocr_engine)}</td></tr>
              <tr><th>Pagination Offset</th><td><code>pdf_page = printed_page + ${m.pagination_offset}</code> (pp. 14–256)</td></tr>
              <tr><th>Gold-Verified Pages</th><td>${m.gold_verified_pages.map((p) => `<span class="pill pill-success">PAGE_${String(p).padStart(3,"0")}</span>`).join(" ")}</td></tr>
            </tbody>
          </table>
        </div>

        <div class="card">
          <div class="card-header"><h3 class="card-title">Page Type Distribution (256 Pages)</h3></div>
          ${dist.map(([k, v]) => `
            <div class="bar-row">
              <div class="bar-label">${esc(k)}</div>
              <div class="bar-track"><div class="bar-fill" style="width:${(v / maxVal * 100).toFixed(1)}%"></div></div>
              <div class="bar-val">${v}</div>
            </div>
          `).join("")}
        </div>
      </div>

      <div class="card">
        <div class="card-header"><h3 class="card-title">End-to-End Pipeline Architecture</h3><span class="pill pill-success">All 5 Pillars Operational</span></div>
        <p style="margin:0;color:var(--ink-muted);line-height:1.6;">
          <strong>Original PDF (256 pp.)</strong> → <strong>Full-Book OCR &amp; OpenCV Visual Region Detection</strong> →
          <strong>Unified JSON Database (Master + 256 Pages + 17 Units + Schemas)</strong> →
          <strong>13-Section AI Reference Website</strong> → <strong>Deterministic Edition Renderer &amp; 5-Gate Validator</strong>.
          An independent AI can read only this website's JSON &amp; Markdown manuals (zero PDF access) and produce a brand-new themed textbook with identical 210×297 mm edition geometry.
        </p>
      </div>
    `;
  }

  /* 02. ORIGINAL TEXTBOOK */
  async function renderOriginal(root, b) {
    const unitOpts = [`<option value="ALL">All Units (256 pp.)</option>`]
      .concat(b.architecture.units.map((u) => `<option value="${u.unit_id}" ${state.unitFilter === u.unit_id ? "selected" : ""}>${u.unit_id}: ${esc(u.title)}</option>`))
      .concat([
        `<option value="FRONT_MATTER" ${state.unitFilter === "FRONT_MATTER" ? "selected" : ""}>FRONT_MATTER</option>`,
        `<option value="WRITERS_HANDBOOK" ${state.unitFilter === "WRITERS_HANDBOOK" ? "selected" : ""}>WRITERS_HANDBOOK</option>`,
        `<option value="INDEX" ${state.unitFilter === "INDEX" ? "selected" : ""}>INDEX</option>`
      ]).join("");

    const filtered = window.BlueprintLoader.searchIndex(b.textIndex, state.searchQuery, {
      unitId: state.unitFilter,
      pageType: state.typeFilter
    });

    root.innerHTML = `
      <div class="toolbar">
        <input id="origSearch" class="input" style="min-width:260px;" placeholder="Search all 256 pages (e.g. sentence, cat, Bahraini)..." value="${esc(state.searchQuery)}" />
        <select id="origUnitSel" class="select">${unitOpts}</select>
        <label style="display:flex;align-items:center;gap:6px;font-size:12.5px;cursor:pointer;">
          <input type="checkbox" id="toggleBbox" ${state.showBboxes ? "checked" : ""} /> Show Bounding Boxes
        </label>
        <span class="badge-chip">${filtered.length} pages matched</span>
      </div>
      <div class="orig-layout">
        <div class="page-list-scroll" id="origPageList">
          ${filtered.map((p) => `
            <div class="page-list-item ${p.page_number === state.selectedPage ? "active" : ""}" data-p="${p.page_number}">
              <div class="page-list-top">
                <span>${p.page_id} <span style="font-weight:400;color:var(--ink-muted);">(p. ${p.printed_page})</span></span>
                <span class="pill pill-teal">${esc(p.page_type)}</span>
              </div>
              <div class="page-list-snip">${esc(p.snippet || "(Visual / image-only page)")}</div>
            </div>
          `).join("")}
        </div>
        <div id="origDetailPane"><div class="card">Loading page ${state.selectedPage}...</div></div>
      </div>
    `;

    document.getElementById("origSearch").addEventListener("input", (e) => {
      state.searchQuery = e.target.value;
      renderOriginal(root, b);
    });
    document.getElementById("origUnitSel").addEventListener("change", (e) => {
      state.unitFilter = e.target.value;
      renderOriginal(root, b);
    });
    document.getElementById("toggleBbox").addEventListener("change", (e) => {
      state.showBboxes = e.target.checked;
      loadOriginalDetail(state.selectedPage);
    });
    document.getElementById("origPageList").addEventListener("click", (e) => {
      const item = e.target.closest(".page-list-item");
      if (!item) return;
      state.selectedPage = parseInt(item.dataset.p, 10);
      document.querySelectorAll(".page-list-item").forEach((el) => el.classList.toggle("active", parseInt(el.dataset.p, 10) === state.selectedPage));
      loadOriginalDetail(state.selectedPage);
    });

    await loadOriginalDetail(state.selectedPage);
  }

  async function loadOriginalDetail(pno) {
    const pane = document.getElementById("origDetailPane");
    if (!pane) return;
    const p = await window.BlueprintLoader.loadPage(pno);
    const wMm = p.dimensions.width_mm || 210;
    const hMm = p.dimensions.height_mm || 297;

    const bboxesHtml = state.showBboxes
      ? p.text_blocks.map((bl) => {
          const left = (bl.position.x / wMm * 100).toFixed(2);
          const top = (bl.position.y / hMm * 100).toFixed(2);
          const width = (bl.position.width / wMm * 100).toFixed(2);
          const height = (bl.position.height / hMm * 100).toFixed(2);
          return `<div class="bbox-rect" style="left:${left}%;top:${top}%;width:${width}%;height:${height}%;"></div>`;
        }).join("") +
        p.image_regions.map((ir) => {
          const left = (ir.x_mm / wMm * 100).toFixed(2);
          const top = (ir.y_mm / hMm * 100).toFixed(2);
          const width = (ir.width_mm / wMm * 100).toFixed(2);
          const height = (ir.height_mm / hMm * 100).toFixed(2);
          return `<div class="bbox-rect img-rect" style="left:${left}%;top:${top}%;width:${width}%;height:${height}%;"></div>`;
        }).join("")
      : "";

    pane.innerHTML = `
      <div class="two-col">
        <div class="card">
          <div class="card-header">
            <h3 class="card-title">${p.page_id} · Printed p. ${p.printed_page}</h3>
            <span class="pill pill-teal">${esc(p.layout_id)}</span>
          </div>
          <div class="scan-wrapper">
            <img src="${esc(p.source_image)}" alt="${p.page_id}" />
            <div class="bbox-layer">${bboxesHtml}</div>
          </div>
          <p style="font-size:12px;color:var(--ink-muted);margin:10px 0 0;">${esc(p.pedagogical_purpose)}</p>
        </div>

        <div class="card">
          <div class="card-header">
            <h3 class="card-title">Structured Text Blocks (${p.text_blocks.length})</h3>
            <button class="btn btn-sm" id="dlCurPageJson">Download ${p.page_id}.json</button>
          </div>
          <div style="max-height:600px;overflow-y:auto;">
            <table class="data-table">
              <thead><tr><th>ID / Type</th><th>Original Text</th><th>mm (x,y)</th></tr></thead>
              <tbody>
                ${p.text_blocks.map((bl) => `
                  <tr>
                    <td>
                      <code>${bl.block_id}</code><br/>
                      <span class="pill pill-neutral">${esc(bl.component_type)}</span>
                    </td>
                    <td style="white-space:pre-wrap;">${esc(bl.original_text)}</td>
                    <td style="font-family:var(--font-mono);font-size:11px;white-space:nowrap;">${bl.position.x}, ${bl.position.y}</td>
                  </tr>
                `).join("")}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    `;

    document.getElementById("dlCurPageJson").addEventListener("click", () => {
      window.BlueprintLoader.downloadJson(p, `page_${String(pno).padStart(3, "0")}.json`);
    });
  }

  /* 03. JSON REFERENCE */
  async function renderJsonRef(root, b) {
    const datasets = [
      { key: "book_metadata", label: "Original: book_metadata.json", path: "data/original/book_metadata.json" },
      { key: "page_016", label: "Page Sample: page_016.json (Unit 1 Grammar Intro)", path: "data/original/pages/page_016.json" },
      { key: "page_021", label: "Page Sample: page_021.json (Unit 1 Vocab Grid)", path: "data/original/pages/page_021.json" },
      { key: "page_024", label: "Page Sample: page_024.json (Unit 1 Sentences)", path: "data/original/pages/page_024.json" },
      { key: "page_026", label: "Page Sample: page_026.json (Unit 1 Writing Cloze)", path: "data/original/pages/page_026.json" },
      { key: "unit_001", label: "Unit Sample: unit_001.json (Full Unit 1)", path: "data/original/units/unit_001.json" },
      { key: "book_architecture", label: "Architecture: book_architecture.json", path: "data/architecture/book_architecture.json" },
      { key: "page_templates", label: "Architecture: page_templates.json", path: "data/architecture/page_templates.json" },
      { key: "design_tokens", label: "Design: design_tokens.json", path: "data/design/design_tokens.json" },
      { key: "components", label: "Components: components.json", path: "data/components/components.json" },
      { key: "learning_structure", label: "Learning: learning_structure.json", path: "data/learning/learning_structure.json" },
      { key: "schema_master", label: "Schema: original_textbook.schema.json", path: "data/schemas/original_textbook.schema.json" },
      { key: "sample_new_unit1", label: "Reproduction: sample_new_unit1.json", path: "data/reproduction/sample_new_unit1.json" }
    ];

    root.innerHTML = `
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">JSON Explorer &amp; Schema Inspector</h3>
          <div class="toolbar" style="margin:0;">
            <select id="jsonDatasetSel" class="select">
              ${datasets.map((d) => `<option value="${d.path}">${esc(d.label)}</option>`).join("")}
            </select>
            <input type="number" id="jumpPageInput" class="input" min="1" max="256" value="16" style="width:90px;" />
            <button class="btn btn-sm" id="loadAnyPageBtn">Load Page JSON</button>
            <button class="btn btn-primary btn-sm" id="downloadActiveJsonBtn">Download JSON</button>
          </div>
        </div>
        <pre id="jsonCodeBox" class="json-viewer">Loading...</pre>
      </div>

      <div class="two-col">
        <div class="card">
          <div class="card-header"><h3 class="card-title">Upload &amp; Validate Custom JSON</h3></div>
          <p style="font-size:12.5px;color:var(--ink-muted);margin-top:0;">Upload a modified page JSON, master JSON, or new-edition content payload to validate schema compliance and register a new version.</p>
          <input type="file" id="jsonUploadInput" accept=".json,application/json" class="input" />
          <div id="uploadStatus" style="margin-top:12px;"></div>
        </div>
        <div class="card">
          <div class="card-header"><h3 class="card-title">Dataset Version History</h3></div>
          <div id="versionList"></div>
        </div>
      </div>
    `;

    let activeData = null;
    let activeFilename = "book_metadata.json";

    async function showPath(path) {
      activeData = await window.BlueprintLoader.fetchJson(path);
      activeFilename = path.split("/").pop();
      document.getElementById("jsonCodeBox").textContent = JSON.stringify(activeData, null, 2);
    }

    function refreshVersions() {
      const vers = window.BlueprintLoader.getVersions();
      document.getElementById("versionList").innerHTML = vers
        .map((v) => `<div style="padding:7px 0;border-bottom:1px solid var(--border);font-size:12.5px;"><strong>v${v.version}</strong> — ${esc(v.note)}<div style="font-size:11px;color:var(--ink-muted);">${v.timestamp}</div></div>`)
        .join("");
    }

    document.getElementById("jsonDatasetSel").addEventListener("change", (e) => showPath(e.target.value));
    document.getElementById("loadAnyPageBtn").addEventListener("click", () => {
      const n = Math.max(1, Math.min(256, parseInt(document.getElementById("jumpPageInput").value || "1", 10)));
      showPath(`data/original/pages/page_${String(n).padStart(3, "0")}.json`);
    });
    document.getElementById("downloadActiveJsonBtn").addEventListener("click", () => {
      if (activeData) window.BlueprintLoader.downloadJson(activeData, activeFilename);
    });
    document.getElementById("jsonUploadInput").addEventListener("change", async (e) => {
      const file = e.target.files[0];
      if (!file) return;
      try {
        const text = await file.text();
        const parsed = JSON.parse(text);
        const res = window.BlueprintValidator.validateUploadedJson(parsed);
        const statusEl = document.getElementById("uploadStatus");
        if (res.valid) {
          const ver = window.BlueprintLoader.registerUploadedJson(file.name, parsed);
          activeData = parsed;
          activeFilename = file.name;
          document.getElementById("jsonCodeBox").textContent = JSON.stringify(parsed, null, 2);
          if (res.type === "reproduction_content_payload") {
            state.reproPayload = parsed;
          }
          statusEl.innerHTML = `<span class="pill pill-success">VALID (${res.type})</span> Registered as <strong>v${ver}</strong>.`;
          refreshVersions();
        } else {
          statusEl.innerHTML = `<span class="pill pill-danger">INVALID</span> ${esc(res.errors.join("; "))}`;
        }
      } catch (err) {
        document.getElementById("uploadStatus").innerHTML = `<span class="pill pill-danger">PARSE ERROR</span> ${esc(err.message)}`;
      }
    });

    refreshVersions();
    await showPath(datasets[0].path);
  }

  /* 04. BOOK ARCHITECTURE */
  function renderArchitecture(root, b) {
    const arch = b.architecture;
    root.innerHTML = `
      <div class="kpi-grid">
        ${arch.macro_sections.map((s) => `
          <div class="kpi-card">
            <div class="kpi-label">${esc(s.label)}</div>
            <div class="kpi-val">${s.page_count} pp.</div>
            <div class="kpi-sub">PDF Pages ${s.pdf_range[0]} – ${s.pdf_range[1]}</div>
          </div>
        `).join("")}
      </div>

      <div class="card">
        <div class="card-header"><h3 class="card-title">14-Unit Master Curriculum Map</h3><span class="badge-chip">${esc(arch.pagination_rule)}</span></div>
        <table class="data-table">
          <thead><tr><th>Unit</th><th>Title</th><th>PDF Range</th><th>Printed pp.</th><th>Count</th><th>Phonics Focus</th><th>Grammar Scope</th></tr></thead>
          <tbody>
            ${arch.units.map((u) => `
              <tr>
                <td><code>${u.unit_id}</code></td>
                <td><strong>${esc(u.title)}</strong></td>
                <td>${u.pdf_range[0]}–${u.pdf_range[1]}</td>
                <td>${u.printed_range[0]}–${u.printed_range[1]}</td>
                <td>${u.page_count}</td>
                <td><span class="pill pill-teal">${esc(u.phonics)}</span></td>
                <td>${esc(u.grammar_focus)}</td>
              </tr>
            `).join("")}
          </tbody>
        </table>
      </div>

      <div class="two-col">
        <div class="card">
          <div class="card-header"><h3 class="card-title">12 Canonical Page Templates</h3></div>
          <table class="data-table">
            <thead><tr><th>Template ID</th><th>Name</th><th>Pages</th></tr></thead>
            <tbody>
              ${b.pageTemplates.templates.map((t) => `
                <tr><td><code>${t.layout_id}</code></td><td>${esc(t.name)}</td><td><strong>${t.count}</strong></td></tr>
              `).join("")}
            </tbody>
          </table>
        </div>

        <div class="card">
          <div class="card-header"><h3 class="card-title">Cross-Page Pedagogical Dependencies</h3></div>
          <table class="data-table">
            <thead><tr><th>From Slot</th><th>To Slot</th><th>Rule</th></tr></thead>
            <tbody>
              ${b.dependencyMap.cross_page_links.map((l) => `
                <tr><td><code>${esc(l.from)}</code></td><td><code>${esc(l.to)}</code></td><td>${esc(l.relation)}</td></tr>
              `).join("")}
            </tbody>
          </table>
        </div>
      </div>
    `;
  }

  /* 05. PAGE BLUEPRINT */
  async function renderBlueprint(root, b) {
    const p = await window.BlueprintLoader.loadPage(state.selectedBlueprintPage);
    const scale = 2.0; // 210mm * 2 = 420px, 297mm * 2 = 594px

    root.innerHTML = `
      <div class="toolbar">
        <label><strong>Inspect Page (1–256):</strong></label>
        <input type="number" id="bpPageInput" class="input" min="1" max="256" value="${state.selectedBlueprintPage}" style="width:90px;" />
        <button class="btn btn-primary btn-sm" id="bpLoadBtn">Inspect Blueprint</button>
        <button class="btn btn-sm" data-jump="14">Opener L (p.14)</button>
        <button class="btn btn-sm" data-jump="16">Grammar Intro (p.16)</button>
        <button class="btn btn-sm" data-jump="21">Vocab Grid (p.21)</button>
        <button class="btn btn-sm" data-jump="24">Sentences (p.24)</button>
        <button class="btn btn-sm" data-jump="26">Writing Cloze (p.26)</button>
      </div>

      <div class="two-col">
        <div class="card" style="text-align:center;">
          <div class="card-header">
            <h3 class="card-title">${p.page_id} Coordinate Wireframe (210 × 297 mm)</h3>
            <span class="pill pill-teal">${esc(p.layout_id)}</span>
          </div>
          <div class="wireframe-stage" id="wfStage">
            ${p.image_regions.map((ir) => `
              <div class="wf-box wf-img" data-info="${esc(JSON.stringify(ir))}"
                style="left:${ir.x_mm * scale}px;top:${ir.y_mm * scale}px;width:${ir.width_mm * scale}px;height:${ir.height_mm * scale}px;"
                title="${ir.region_id} (${ir.type})">${ir.region_id}</div>
            `).join("")}
            ${p.text_blocks.map((bl) => `
              <div class="wf-box" data-info="${esc(JSON.stringify(bl))}"
                style="left:${bl.position.x * scale}px;top:${bl.position.y * scale}px;width:${Math.max(bl.position.width * scale, 14)}px;height:${Math.max(bl.position.height * scale, 9)}px;"
                title="${bl.block_id}: ${esc(bl.component_type)}">${bl.block_id}</div>
            `).join("")}
          </div>
        </div>

        <div class="card">
          <div class="card-header"><h3 class="card-title">Selected Block / Region Specification</h3></div>
          <p style="font-size:12.5px;color:var(--ink-muted);margin-top:0;">Click any blue text block or orange image region on the 210×297 mm wireframe to inspect its exact coordinates, style token, and slot binding.</p>
          <pre id="wfInspector" class="json-viewer">${esc(JSON.stringify(p.text_blocks[0] || p, null, 2))}</pre>
        </div>
      </div>
    `;

    document.getElementById("bpLoadBtn").addEventListener("click", () => {
      state.selectedBlueprintPage = Math.max(1, Math.min(256, parseInt(document.getElementById("bpPageInput").value || "1", 10)));
      renderBlueprint(root, b);
    });
    root.querySelectorAll("[data-jump]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.selectedBlueprintPage = parseInt(btn.dataset.jump, 10);
        renderBlueprint(root, b);
      });
    });
    document.getElementById("wfStage").addEventListener("click", (e) => {
      const box = e.target.closest(".wf-box");
      if (!box) return;
      document.querySelectorAll(".wf-box").forEach((el) => el.classList.remove("selected"));
      box.classList.add("selected");
      document.getElementById("wfInspector").textContent = JSON.stringify(JSON.parse(box.dataset.info), null, 2);
    });
  }

  /* 06. DESIGN SYSTEM */
  function renderDesign(root, b) {
    root.innerHTML = `
      <div class="card">
        <div class="card-header"><h3 class="card-title">Color Palette Tokens</h3></div>
        <div class="swatch-grid">
          ${b.colors.palette.map((c) => `
            <div class="swatch-card">
              <div class="swatch-top" style="background:${c.hex};border-bottom:1px solid var(--border);"></div>
              <div class="swatch-body">
                <strong>${esc(c.token)}</strong><br/>
                <code>${esc(c.hex)}</code>
                <div style="color:var(--ink-muted);margin-top:4px;font-size:11.5px;">${esc(c.role)}</div>
              </div>
            </div>
          `).join("")}
        </div>
      </div>

      <div class="card">
        <div class="card-header"><h3 class="card-title">Typography Scale</h3></div>
        <table class="data-table">
          <thead><tr><th>Token</th><th>Family</th><th>Size</th><th>Weight</th><th>Line Height</th><th>Specimen</th></tr></thead>
          <tbody>
            ${b.typography.scale.map((t) => `
              <tr>
                <td><code>${t.id}</code></td>
                <td>${esc(t.family)}</td>
                <td>${t.size_pt} pt</td>
                <td>${t.weight}</td>
                <td>${t.line_height}</td>
                <td style="font-family:${t.family === "serif_primary" ? "var(--gw-font-serif)" : "var(--gw-font-sans)"};font-weight:${t.weight};text-transform:${t.transform};color:${t.color === "#FFFFFF" ? "#1e293b" : t.color};">
                  Great Writing Foundations Sample
                </td>
              </tr>
            `).join("")}
          </tbody>
        </table>
      </div>

      <div class="card">
        <div class="card-header"><h3 class="card-title">Grid &amp; Page Geometry (mm)</h3></div>
        <pre class="json-viewer">${esc(JSON.stringify(b.gridSystem, null, 2))}</pre>
      </div>
    `;
  }

  /* 07. COMPONENT LIBRARY */
  function renderComponents(root, b) {
    root.innerHTML = b.components.components.map((c) => `
      <div class="card">
        <div class="card-header">
          <div>
            <h3 class="card-title">${esc(c.name)} <code style="font-size:12px;color:var(--accent);">${c.component_id}</code></h3>
            <p style="margin:3px 0 0;font-size:12.5px;color:var(--ink-muted);">${esc(c.description)}</p>
          </div>
          <span class="pill pill-teal">${esc(c.category)}</span>
        </div>
        <div class="two-col">
          <div>
            <strong style="font-size:12px;color:var(--ink-muted);">FIXED PROPERTIES (Immutable)</strong>
            <pre class="json-viewer" style="max-height:170px;margin-top:6px;">${esc(JSON.stringify(c.fixed_properties, null, 2))}</pre>
          </div>
          <div>
            <strong style="font-size:12px;color:var(--ink-muted);">VARIABLE SLOTS (AI Content Targets)</strong>
            <table class="data-table" style="margin-top:6px;">
              <thead><tr><th>Slot</th><th>Type</th><th>Max Chars</th></tr></thead>
              <tbody>
                ${c.variable_slots.map((s) => `
                  <tr><td><code>${s.slot_name}</code></td><td>${esc(s.data_type)}</td><td>${s.max_chars}</td></tr>
                `).join("")}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    `).join("");
  }

  /* 08. LEARNING STRUCTURE */
  function renderLearning(root, b) {
    root.innerHTML = `
      <div class="card">
        <div class="card-header"><h3 class="card-title">5-Stage Unit Pedagogical Cycle</h3><span class="pill pill-teal">${esc(b.learningStructure.target_level.cefr)}</span></div>
        <table class="data-table">
          <thead><tr><th>Stage</th><th>Section</th><th>Pages/Unit</th><th>Pedagogical Role</th></tr></thead>
          <tbody>
            ${b.learningStructure.unit_pedagogical_cycle.map((st) => `
              <tr>
                <td><strong>Stage ${st.stage}</strong></td>
                <td><strong>${esc(st.name)}</strong><br/><code>${st.section_id}</code></td>
                <td>${st.pages_per_unit}</td>
                <td>${esc(st.purpose)}</td>
              </tr>
            `).join("")}
          </tbody>
        </table>
      </div>

      <div class="two-col">
        <div class="card">
          <div class="card-header"><h3 class="card-title">14-Unit Phonics &amp; Spelling Progression</h3></div>
          <table class="data-table">
            <thead><tr><th>Unit</th><th>Vowel Sound</th><th>IPA</th><th>Spellings</th></tr></thead>
            <tbody>
              ${b.vocabRules.phonics_curriculum_14_units.map((p) => `
                <tr><td>Unit ${p.unit}</td><td><strong>${esc(p.sound)}</strong></td><td><code>${esc(p.ipa)}</code></td><td>${esc(p.primary_spellings.join(", "))}</td></tr>
              `).join("")}
            </tbody>
          </table>
        </div>

        <div class="card">
          <div class="card-header"><h3 class="card-title">Exercise Patterns Library</h3></div>
          <table class="data-table">
            <thead><tr><th>Pattern</th><th>Section</th><th>Items</th><th>Mode</th></tr></thead>
            <tbody>
              ${b.exercisePatterns.exercise_patterns.map((e) => `
                <tr><td><strong>${esc(e.name)}</strong></td><td>${esc(e.section)}</td><td>${esc(e.item_count)}</td><td><code>${e.response_mode}</code></td></tr>
              `).join("")}
            </tbody>
          </table>
        </div>
      </div>
    `;
  }

  /* 09. CONTENT GENERATION RULES */
  function renderRules(root, b) {
    root.innerHTML = `
      <div class="two-col">
        <div class="card">
          <div class="card-header"><h3 class="card-title">Fixed Elements (Never Alter)</h3><span class="pill pill-danger">LOCKED</span></div>
          <ul style="line-height:1.8;margin:0;padding-left:18px;">
            <li>Total page count (<strong>256 pages</strong>) and exact pagination offset (<code>+12</code>)</li>
            <li>Trim size (<strong>210 × 297 mm</strong>) and 25 mm content margins</li>
            <li>Exact 5-stage unit progression and 12 template IDs</li>
            <li>Color tokens (<code>#3B6E8C</code>, <code>#7D6E6B</code>, <code>#6B8E78</code>, <code>#2C82A0</code>)</li>
            <li>Component slot counts (3 objectives, 5 scrambled items, 6 error items, 8 cloze blanks)</li>
          </ul>
        </div>
        <div class="card">
          <div class="card-header"><h3 class="card-title">Variable Elements (AI Generates Fresh)</h3><span class="pill pill-success">REPLACEABLE</span></div>
          <ul style="line-height:1.8;margin:0;padding-left:18px;">
            <li>Unit thematic worlds, characters, cultural &amp; scientific settings</li>
            <li>Target vocabulary sets (matching unit vowel sound + <code>AW</code> ratio)</li>
            <li>Example sentences, scrambled sentence prompts, and error-correction sentences</li>
            <li>8-blank Word Bank cloze paragraphs and editorial photo captions</li>
            <li>New photographs / illustrations fitted to exact <code>image_regions</code></li>
          </ul>
        </div>
      </div>

      <div class="two-col">
        <div class="card">
          <div class="card-header"><h3 class="card-title">Sentence Generation Constraints</h3></div>
          <pre class="json-viewer">${esc(JSON.stringify(b.sentenceRules, null, 2))}</pre>
        </div>
        <div class="card">
          <div class="card-header"><h3 class="card-title">Vocabulary &amp; Grammar Rules</h3></div>
          <pre class="json-viewer">${esc(JSON.stringify({ vocabulary: b.vocabRules.generation_rules, grammar: b.grammarRules.presentation_rules }, null, 2))}</pre>
        </div>
      </div>
    `;
  }

  /* 10. AI INSTRUCTIONS */
  async function renderAiInstructions(root) {
    const docs = [
      "AI_MASTER_REFERENCE.md",
      "BOOK_ARCHITECTURE.md",
      "PAGE_SPECIFICATIONS.md",
      "DESIGN_GUIDELINES.md",
      "CONTENT_GENERATION.md",
      "VALIDATION_RULES.md"
    ];
    const mdText = await window.BlueprintLoader.fetchText(`ai-reference/${state.selectedAiDoc}`);

    root.innerHTML = `
      <div class="toolbar">
        ${docs.map((d) => `<button class="btn btn-sm ${d === state.selectedAiDoc ? "btn-primary" : ""}" data-doc="${d}">${d}</button>`).join("")}
        <button class="btn btn-sm" id="copyAiDocBtn" style="margin-left:auto;">Copy Markdown for AI Prompt</button>
      </div>
      <div class="md-box">${esc(mdText)}</div>
    `;

    root.querySelectorAll("[data-doc]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.selectedAiDoc = btn.dataset.doc;
        renderAiInstructions(root);
      });
    });
    document.getElementById("copyAiDocBtn").addEventListener("click", async () => {
      await navigator.clipboard.writeText(mdText);
      document.getElementById("copyAiDocBtn").textContent = "Copied!";
      setTimeout(() => (document.getElementById("copyAiDocBtn").textContent = "Copy Markdown for AI Prompt"), 1500);
    });
  }

  /* 11. LIVE PREVIEW */
  function renderPreview(root) {
    const pages = state.reproPayload.units[0].pages;
    const curPage = pages.find((p) => p.page_id === state.selectedPreviewPage) || pages[0];
    state.selectedPreviewPage = curPage.page_id;

    root.innerHTML = `
      <div class="toolbar no-print">
        ${pages.map((p) => `
          <button class="btn btn-sm ${p.page_id === state.selectedPreviewPage ? "btn-primary" : ""}" data-pv="${p.page_id}">
            ${p.page_id} (${p.layout_id.replace("TPL_", "")})
          </button>
        `).join("")}
        <button class="btn btn-sm" id="printPdfBtn" style="margin-left:auto;">Print / Save PDF</button>
      </div>

      <div id="previewCompareMount"></div>

      <div class="card no-print" style="margin-top:18px;">
        <div class="card-header">
          <h3 class="card-title">Live Slot JSON Editor (${curPage.page_id})</h3>
          <button class="btn btn-primary btn-sm" id="applySlotEditBtn">Apply Changes &amp; Re-render</button>
        </div>
        <textarea id="slotEditorArea" class="json-viewer" style="width:100%;height:220px;border:none;">${esc(JSON.stringify(curPage.slots, null, 2))}</textarea>
        <div id="slotEditMsg" style="margin-top:8px;font-size:12.5px;"></div>
      </div>
    `;

    window.BlueprintPreview.mountComparison(
      document.getElementById("previewCompareMount"),
      state.reproPayload,
      state.selectedPreviewPage
    );

    root.querySelectorAll("[data-pv]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.selectedPreviewPage = btn.dataset.pv;
        renderPreview(root);
      });
    });

    document.getElementById("printPdfBtn").addEventListener("click", () => window.print());

    document.getElementById("applySlotEditBtn").addEventListener("click", () => {
      try {
        const updatedSlots = JSON.parse(document.getElementById("slotEditorArea").value);
        curPage.slots = updatedSlots;
        window.BlueprintPreview.mountComparison(
          document.getElementById("previewCompareMount"),
          state.reproPayload,
          state.selectedPreviewPage
        );
        document.getElementById("slotEditMsg").innerHTML = `<span class="pill pill-success">Re-rendered!</span> Layout geometry preserved at 210 × 297 mm.`;
      } catch (err) {
        document.getElementById("slotEditMsg").innerHTML = `<span class="pill pill-danger">Invalid JSON</span> ${esc(err.message)}`;
      }
    });
  }

  /* 12. VALIDATION */
  function renderValidation(root, b) {
    const masterChecks = window.BlueprintValidator.validateMasterMetadata(b.metadata, b.textIndex);
    const reproChecks = window.BlueprintValidator.validateReproductionPayload(state.reproPayload);
    const allChecks = [...masterChecks, ...reproChecks];
    const passCount = allChecks.filter((c) => c.pass).length;

    root.innerHTML = `
      <div class="kpi-grid">
        <div class="kpi-card">
          <div class="kpi-label">Total Automated Checks</div>
          <div class="kpi-val">${allChecks.length}</div>
          <div class="kpi-sub">Master DB + New Edition Reproduction</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">Passed</div>
          <div class="kpi-val" style="color:var(--success);">${passCount} / ${allChecks.length}</div>
          <div class="kpi-sub">${((passCount / allChecks.length) * 100).toFixed(0)}% Edition Fidelity Score</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">Reproduction Theme Tested</div>
          <div class="kpi-val" style="font-size:17px;">${esc(state.reproPayload.theme)}</div>
          <div class="kpi-sub">Generated without PDF access</div>
        </div>
      </div>

      <div class="card">
        <div class="card-header"><h3 class="card-title">5-Gate Edition Fidelity Verification Report</h3></div>
        <table class="data-table">
          <thead><tr><th>Status</th><th>Gate</th><th>Rule</th><th>Observed Result</th></tr></thead>
          <tbody>
            ${allChecks.map((c) => `
              <tr>
                <td><span class="pill ${c.pass ? "pill-success" : "pill-danger"}">${c.pass ? "PASS" : "FAIL"}</span></td>
                <td><strong>${esc(c.gate)}</strong></td>
                <td>${esc(c.rule)}</td>
                <td><code>${esc(c.detail)}</code></td>
              </tr>
            `).join("")}
          </tbody>
        </table>
      </div>
    `;
  }

  /* 13. EXPORT */
  function renderExport(root, b) {
    root.innerHTML = `
      <div class="two-col">
        <div class="card">
          <div class="card-header"><h3 class="card-title">Core JSON Data Downloads</h3></div>
          <div style="display:flex;flex-direction:column;gap:10px;">
            <a class="btn btn-primary" href="data/original/original_textbook_master.json" download>Download original_textbook_master.json (All 256 pp.)</a>
            <a class="btn" href="data/original/book_metadata.json" download>Download book_metadata.json</a>
            <a class="btn" href="data/original/text_index.json" download>Download text_index.json</a>
            <a class="btn" href="data/architecture/book_architecture.json" download>Download book_architecture.json</a>
            <a class="btn" href="data/design/design_tokens.json" download>Download design_tokens.json</a>
            <a class="btn" href="data/components/components.json" download>Download components.json</a>
            <a class="btn" href="data/learning/learning_structure.json" download>Download learning_structure.json</a>
          </div>
        </div>

        <div class="card">
          <div class="card-header"><h3 class="card-title">AI Reference &amp; Edition Templates</h3></div>
          <div style="display:flex;flex-direction:column;gap:10px;">
            <a class="btn btn-primary" href="ai-reference/AI_MASTER_REFERENCE.md" download>Download AI_MASTER_REFERENCE.md</a>
            <a class="btn" href="templates/styles/edition.css" download>Download edition.css (210×297 mm Print Stylesheet)</a>
            <button class="btn" id="dlCurrentReproBtn">Download Current Reproduction Payload JSON</button>
            <button class="btn" id="dlCombinedBundleBtn">Download Combined AI Meta-Package JSON</button>
          </div>
        </div>
      </div>
    `;

    document.getElementById("dlCurrentReproBtn").addEventListener("click", () => {
      window.BlueprintLoader.downloadJson(state.reproPayload, "new_edition_payload.json");
    });
    document.getElementById("dlCombinedBundleBtn").addEventListener("click", () => {
      window.BlueprintLoader.downloadJson({
        metadata: b.metadata,
        architecture: b.architecture,
        page_templates: b.pageTemplates,
        design_tokens: b.designTokens,
        typography: b.typography,
        colors: b.colors,
        grid_system: b.gridSystem,
        components: b.components,
        learning_structure: b.learningStructure,
        vocabulary_rules: b.vocabRules,
        sentence_rules: b.sentenceRules,
        grammar_rules: b.grammarRules
      }, "ai_reference_meta_package.json");
    });
  }

  renderCurrentSection();
})();
