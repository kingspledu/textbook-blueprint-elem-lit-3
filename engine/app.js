// engine/app.js — 13-Module Interactive AI Reference Portal Controller
import { BlueprintDataLoader } from "./json-loader.js";
import { BlueprintValidator } from "./validator.js";
import { TextbookRenderer } from "./renderer.js";
import { NEW_EDITION_PRESETS } from "./preview.js";

const loader = new BlueprintDataLoader();
const validator = new BlueprintValidator();
const renderer = new TextbookRenderer();

const state = {
  tab: "overview",
  data: null,
  selectedScanIndex: 27,
  orderMode: "canonical", // 'canonical' | 'scan'
  unitFilter: "ALL",
  searchQuery: "",
  showBboxes: false,
  selectedJsonPath: "data/original/book_metadata.json",
  selectedTemplateIdx: 2,
  selectedDocPath: "ai-reference/AI_MASTER_REFERENCE.md",
  previewPreset: "travel",
  previewLayout: "dialogue", // 'day_opener' | 'dialogue' | 'drill'
  customPkg: structuredClone(NEW_EDITION_PRESETS.travel),
  uploadStatus: null,
};

const TAB_TITLES = {
  overview: "01. Overview — 프로젝트 개요 및 전수 분석 현황",
  original: "02. Original Textbook — 101페이지 원문·스캔·블록 열람",
  json: "03. JSON Reference — 구조화 데이터 열람·업로드·검증",
  architecture: "04. Book Architecture — 교재 거시 구조 및 고정/가변 규칙",
  blueprint: "05. Page Blueprint — 11개 페이지 템플릿 설계도 (JIS B5)",
  design: "06. Design System — 실측 색상·타이포그래피·그리드·스타일",
  components: "07. Component Library — 14개 반복 컴포넌트 명세",
  learning: "08. Learning Structure — 5일 학습 사이클 및 교차 페이지 연계",
  rules: "09. Content Generation Rules — 슬롯 제한 및 AI 생성 규칙",
  "ai-docs": "10. AI Instructions — AI 독립 재현용 마스터 레퍼런스 문서",
  preview: "11. Live Preview — 원본 판본 vs 신규 콘텐츠 동일 판본 렌더링",
  validation: "12. Validation — 5-Gate 구조·디자인·콘텐츠·넘침 자동 검증",
  export: "13. Export — 전체 JSON · AI 레퍼런스 · JIS B5 PDF 출력",
};

function esc(s) {
  return String(s ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

function downloadFile(filename, content, mime = "application/json") {
  const blob = new Blob([content], { type: mime });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

async function init() {
  try {
    state.data = await loader.loadCoreDatasets();
    document.getElementById("status-pill").textContent = "101/101 Pages · 100% Digitized";
    bindNav();
    render();
  } catch (err) {
    document.getElementById("status-pill").className = "pill fail";
    document.getElementById("status-pill").textContent = "Load Error";
    document.getElementById("app-content").innerHTML = `<div class="card"><h3>데이터 로드 오류</h3><p>${esc(err.message)}</p><p>로컬 HTTP 서버로 실행해 주세요 (예: <code>python -m http.server 8765</code>).</p></div>`;
  }
}

function bindNav() {
  document.querySelectorAll("#nav-list .nav-item").forEach((el) => {
    el.addEventListener("click", () => {
      document.querySelectorAll("#nav-list .nav-item").forEach((x) => x.classList.remove("active"));
      el.classList.add("active");
      state.tab = el.dataset.tab;
      document.getElementById("page-title").textContent = TAB_TITLES[state.tab] || state.tab;
      render();
    });
  });
}

async function render() {
  const root = document.getElementById("app-content");
  switch (state.tab) {
    case "overview": renderOverview(root); break;
    case "original": renderOriginal(root); break;
    case "json": await renderJsonRef(root); break;
    case "architecture": renderArchitecture(root); break;
    case "blueprint": renderBlueprint(root); break;
    case "design": renderDesign(root); break;
    case "components": renderComponents(root); break;
    case "learning": renderLearning(root); break;
    case "rules": renderRules(root); break;
    case "ai-docs": await renderAiDocs(root); break;
    case "preview": renderPreview(root); break;
    case "validation": renderValidation(root); break;
    case "export": renderExport(root); break;
  }
}

// 01. OVERVIEW
function renderOverview(root) {
  const { metadata, bookArch } = state.data;
  const st = metadata.extraction_stats;
  const audit = metadata.pagination_audit;

  root.innerHTML = `
    <div class="grid-4">
      <div class="card">
        <div class="kpi-label">원본 PDF 전수 분석</div>
        <div class="kpi-val">${st.total_pages_transcribed} / 101</div>
        <div class="kpi-sub">완료율 ${st.completion_rate_pct}% · Gemini Direct Vision</div>
      </div>
      <div class="card">
        <div class="kpi-label">추출 원문 블록</div>
        <div class="kpi-val">${st.total_text_blocks.toLocaleString()}</div>
        <div class="kpi-sub">총 ${st.total_characters.toLocaleString()}자 · 원문 100% 보존</div>
      </div>
      <div class="card">
        <div class="kpi-label">시각 요소 / 템플릿</div>
        <div class="kpi-val">${st.total_visual_elements} / 11</div>
        <div class="kpi-sub">삽화·박스·배지 170개 · 표준 레이아웃 11종</div>
      </div>
      <div class="card">
        <div class="kpi-label">정규화 판본 규격</div>
        <div class="kpi-val">182 × 257 mm</div>
        <div class="kpi-sub">JIS B5 · 고유 논리 페이지 ${audit.unique_logical_pages}p 복원</div>
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <h3>원본 교재 서지 및 구성 정보</h3>
        <table class="data-table">
          <tbody>
            <tr><th>교재명</th><td><strong>${esc(metadata.book_title)}</strong></td></tr>
            <tr><th>출판사</th><td>${esc(metadata.publisher)}</td></tr>
            <tr><th>원본 파일</th><td><code>${esc(metadata.source_pdf.file_name)}</code> (${(metadata.source_pdf.file_size_bytes / 1048576).toFixed(1)} MB)</td></tr>
            <tr><th>수업 구성</th><td>${esc(metadata.coverage.course_duration)} · 단원당 ${metadata.coverage.days_per_unit}일</td></tr>
            <tr><th>수록 범위</th><td>${esc(metadata.coverage.units_covered.join(", "))}</td></tr>
            <tr><th>데이터 스키마</th><td>v${esc(st.schema_version)} · 8계층 메타구조 연결 완료</td></tr>
          </tbody>
        </table>
      </div>

      <div class="card">
        <h3>스캔 PDF 정밀 페이지네이션 감사 (Forensic Audit)</h3>
        <p style="font-size:13px; color:var(--muted); margin-top:0;">
          물리 스캔 순서와 실제 인쇄 쪽번호를 전수 대조하여 <strong>8쌍의 순서 뒤바뀜</strong>과 <strong>2건의 중복 스캔</strong>, <strong>1건의 누락 쪽번호</strong>를 자동 식별하고 정식 읽기 순서를 복원했습니다.
        </p>
        <table class="data-table">
          <thead><tr><th>유형</th><th>상세 내역</th></tr></thead>
          <tbody>
            <tr><td><span class="pill warn">순서 뒤바뀜 (8쌍)</span></td><td>${audit.swapped_scan_pairs.map((s) => `스캔 ${s.scan_a}↔${s.scan_b} (p.${s.printed_a}↔p.${s.printed_b})`).join(", ")}</td></tr>
            <tr><td><span class="pill warn">중복 스캔 (2건)</span></td><td>${audit.duplicate_scans.map((d) => `스캔 ${d.scan_index} (=스캔 ${d.duplicate_of} 중복)`).join(", ")}</td></tr>
            <tr><td><span class="pill fail">원본 누락</span></td><td>인쇄 쪽번호 p.42, 목차 Unit 4</td></tr>
            <tr><td><span class="pill">빈 페이지 / 가로스캔</span></td><td>빈 페이지: 스캔 ${audit.blank_pages.join(", ")} (스캔 59 가로 회전)</td></tr>
            <tr><td><span class="pill">필기 분리 보존</span></td><td>스캔 ${audit.pages_with_handwritten_annotations.join(", ")} (인쇄 원문과 완전 분리)</td></tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="card">
      <h3>단원별 구성 요약</h3>
      <table class="data-table">
        <thead><tr><th>섹션</th><th>Unit ID</th><th>스캔 범위</th><th>인쇄 쪽번호</th><th>교육적 역할</th></tr></thead>
        <tbody>
          ${bookArch.macro_structure.map((m) => `
            <tr>
              <td><strong>${esc(m.section)}</strong></td>
              <td><code>${esc(m.unit_id)}</code></td>
              <td>${esc(m.scan_range)}</td>
              <td>${esc(m.printed_range)}</td>
              <td>${esc(m.purpose)}</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    </div>
  `;
}

// 02. ORIGINAL TEXTBOOK
function renderOriginal(root) {
  const { master } = state.data;
  const pagesByScan = new Map(master.pages.map((p) => [p.scan_index, p]));

  let orderedPages = state.orderMode === "canonical"
    ? master.canonical_reading_order_scan_indices.map((sc) => pagesByScan.get(sc))
    : [...master.pages];

  if (state.unitFilter !== "ALL") {
    orderedPages = orderedPages.filter((p) => p.unit_id === state.unitFilter);
  }
  if (state.searchQuery.trim()) {
    const q = state.searchQuery.trim().toLowerCase();
    orderedPages = orderedPages.filter((p) =>
      p.page_id.toLowerCase().includes(q) ||
      String(p.printed_page_number || "").includes(q) ||
      p.page_type.toLowerCase().includes(q) ||
      p.text_blocks.some((b) => (b.normalized_text || "").toLowerCase().includes(q))
    );
  }

  const cur = pagesByScan.get(state.selectedScanIndex) || orderedPages[0] || master.pages[0];

  root.innerHTML = `
    <div class="card" style="display:flex; flex-wrap:wrap; gap:10px; align-items:center;">
      <input class="input" id="tb-search" style="flex:1; min-width:220px;" placeholder="전체 원문·어휘·문장·쪽번호 검색 (예: architect, Vancouver, Dialogue)..." value="${esc(state.searchQuery)}" />
      <select class="select" id="tb-unit">
        <option value="ALL" ${state.unitFilter==="ALL"?"selected":""}>전체 단원</option>
        <option value="FRONT_MATTER" ${state.unitFilter==="FRONT_MATTER"?"selected":""}>Front Matter</option>
        <option value="CONTENTS" ${state.unitFilter==="CONTENTS"?"selected":""}>Contents</option>
        <option value="UNIT_001" ${state.unitFilter==="UNIT_001"?"selected":""}>UNIT 1</option>
        <option value="UNIT_002" ${state.unitFilter==="UNIT_002"?"selected":""}>UNIT 2</option>
        <option value="UNIT_003" ${state.unitFilter==="UNIT_003"?"selected":""}>UNIT 3</option>
        <option value="BLANK" ${state.unitFilter==="BLANK"?"selected":""}>Blank</option>
      </select>
      <select class="select" id="tb-order">
        <option value="canonical" ${state.orderMode==="canonical"?"selected":""}>정식 도서 읽기 순서 (99p)</option>
        <option value="scan" ${state.orderMode==="scan"?"selected":""}>원본 스캔 파일 순서 (101p)</option>
      </select>
      <label style="font-size:13px; display:flex; align-items:center; gap:6px; cursor:pointer;">
        <input type="checkbox" id="tb-bbox" ${state.showBboxes?"checked":""} /> 좌표 오버레이
      </label>
    </div>

    <div class="tb-layout">
      <div class="page-list">
        ${orderedPages.map((p) => `
          <div class="page-row ${p.scan_index === cur.scan_index ? "active" : ""}" data-scan="${p.scan_index}">
            <div>
              <div><strong>${p.page_id}</strong> ${p.printed_page_number ? `<span style="color:var(--teal-dark)">(p.${p.printed_page_number})</span>` : ""}</div>
              <div style="font-size:11px; color:var(--muted);">${esc(p.unit_id)} · ${esc(p.page_type)}</div>
            </div>
            <div style="font-size:11px; color:var(--muted);">${p.text_blocks.length} blk</div>
          </div>
        `).join("") || `<div style="padding:16px; color:var(--muted);">검색 결과가 없습니다.</div>`}
      </div>

      <div>
        <div class="card">
          <h3>
            <span>${cur.page_id} · ${esc(cur.unit_id)} ${cur.day_number ? `· Day ${cur.day_number}` : ""} (${esc(cur.page_type)})</span>
            <span class="pill">${cur.layout_id}</span>
          </h3>
          <div style="display:flex; gap:10px; flex-wrap:wrap; margin-bottom:14px; font-size:12px; color:var(--muted);">
            <span>스캔 번호: <strong>#${cur.scan_index}</strong></span>
            <span>인쇄 쪽번호: <strong>${cur.printed_page_number ?? "없음"}</strong></span>
            <span>정식 읽기 순서: <strong>${cur.canonical_reading_order_index ?? "중복 제외"}</strong></span>
            ${cur.is_swapped_scan ? `<span class="pill warn">스캔 순서 뒤바뀜 보정됨</span>` : ""}
            ${cur.is_duplicate_scan ? `<span class="pill warn">중복 스캔 (원본 #${cur.duplicate_of_scan_index})</span>` : ""}
          </div>

          <div class="grid-2">
            <div>
              <div class="scan-stage">
                <img src="${esc(cur.source_asset.image_path)}" alt="${esc(cur.page_id)}" />
                ${state.showBboxes ? `
                  <div class="bbox-overlay">
                    ${cur.text_blocks.map((b) => {
                      const pos = b.position_pct || { x: 0, y: 0, w: 10, h: 4 };
                      return `<div class="bbox-rect" style="left:${pos.x}%; top:${pos.y}%; width:${pos.w}%; height:${pos.h}%;" title="${esc(b.block_id)}: ${esc(b.style_id)}">${esc(b.block_id)}</div>`;
                    }).join("")}
                  </div>
                ` : ""}
              </div>
              <p style="font-size:12px; color:var(--muted); margin-top:8px;">${esc(cur.layout_notes)}</p>
            </div>

            <div style="max-height:70vh; overflow-y:auto;">
              <h4 style="margin:0 0 8px; font-size:13px;">추출 텍스트 블록 (${cur.text_blocks.length}개)</h4>
              <table class="data-table">
                <thead><tr><th>ID / Style</th><th>원문 (Verbatim)</th><th>좌표 (mm)</th></tr></thead>
                <tbody>
                  ${cur.text_blocks.map((b) => `
                    <tr>
                      <td>
                        <code>${esc(b.block_id)}</code><br/>
                        <span style="font-size:10.5px; color:var(--teal-dark);">${esc(b.style_id)}</span>
                      </td>
                      <td style="white-space:pre-wrap;">${b.speaker ? `<strong>${esc(b.speaker)}:</strong> ` : ""}${esc(b.original_text)}</td>
                      <td style="font-size:11px; color:var(--muted); white-space:nowrap;">${b.position_mm.x}, ${b.position_mm.y}<br/>${b.position_mm.width}×${b.position_mm.height}</td>
                    </tr>
                  `).join("") || `<tr><td colspan="3" style="color:var(--muted);">빈 페이지 (인쇄 텍스트 없음)</td></tr>`}
                </tbody>
              </table>

              ${cur.visual_elements?.length ? `
                <h4 style="margin:14px 0 6px; font-size:13px;">시각 요소 (${cur.visual_elements.length}개)</h4>
                <ul style="font-size:12px; padding-left:18px; margin:0;">
                  ${cur.visual_elements.map((v) => `<li><strong>${esc(v.type)}</strong>: ${esc(v.description)}</li>`).join("")}
                </ul>
              ` : ""}

              ${cur.handwritten_annotations?.length ? `
                <h4 style="margin:14px 0 6px; font-size:13px; color:var(--warn);">분리된 학생 필기 메모</h4>
                <pre style="font-size:11.5px; background:var(--warn-bg); padding:8px; border-radius:6px;">${esc(JSON.stringify(cur.handwritten_annotations, null, 2))}</pre>
              ` : ""}
            </div>
          </div>
        </div>
      </div>
    </div>
  `;

  document.getElementById("tb-search").addEventListener("input", (e) => { state.searchQuery = e.target.value; renderOriginal(root); });
  document.getElementById("tb-unit").addEventListener("change", (e) => { state.unitFilter = e.target.value; renderOriginal(root); });
  document.getElementById("tb-order").addEventListener("change", (e) => { state.orderMode = e.target.value; renderOriginal(root); });
  document.getElementById("tb-bbox").addEventListener("change", (e) => { state.showBboxes = e.target.checked; renderOriginal(root); });
  root.querySelectorAll(".page-row").forEach((el) => {
    el.addEventListener("click", () => {
      state.selectedScanIndex = Number(el.dataset.scan);
      renderOriginal(root);
    });
  });
}

// 03. JSON REFERENCE
async function renderJsonRef(root) {
  const catalog = [
    "data/original/book_metadata.json",
    "data/original/original_textbook_master.json",
    "data/original/text_index.json",
    "data/original/units/unit_001.json",
    "data/original/units/unit_002.json",
    "data/original/pages/page_027.json",
    "data/original/pages/page_036.json",
    "data/original/pages/page_060.json",
    "data/architecture/book_architecture.json",
    "data/architecture/page_templates.json",
    "data/architecture/component_tree.json",
    "data/architecture/dependency_map.json",
    "data/design/design_tokens.json",
    "data/design/colors.json",
    "data/design/typography.json",
    "data/design/grid_system.json",
    "data/design/styles.json",
    "data/components/components.json",
    "data/components/component_schemas.json",
    "data/learning/learning_structure.json",
    "data/learning/vocabulary_rules.json",
    "data/learning/sentence_rules.json",
    "data/learning/grammar_rules.json",
    "data/learning/exercise_patterns.json",
    "data/schemas/original_textbook.schema.json",
    "data/schemas/page.schema.json",
    "data/schemas/component.schema.json",
    "data/schemas/content.schema.json",
  ];

  const obj = await loader.loadJSON(state.selectedJsonPath);
  const jsonStr = JSON.stringify(obj, null, 2);
  const previewStr = jsonStr.length > 60000 ? jsonStr.slice(0, 60000) + "\n\n... [Truncated in browser view — click Download for full file]" : jsonStr;

  root.innerHTML = `
    <div class="grid-2">
      <div class="card">
        <h3>JSON 파일 선택 및 다운로드</h3>
        <div style="display:flex; gap:10px; flex-wrap:wrap;">
          <select class="select" id="json-select" style="flex:1;">
            ${catalog.map((p) => `<option value="${p}" ${state.selectedJsonPath===p?"selected":""}>${p}</option>`).join("")}
          </select>
          <button class="btn primary" id="json-dl">다운로드</button>
          <button class="btn" id="json-copy">복사</button>
        </div>
        <p style="font-size:12px; color:var(--muted); margin:10px 0 0;">
          크기: ${(jsonStr.length / 1024).toFixed(1)} KB · UTF-8 Valid JSON
        </p>
      </div>

      <div class="card">
        <h3>사용자 JSON 업로드 및 스키마 검증</h3>
        <input type="file" id="json-upload" accept=".json" class="input" style="width:100%;" />
        <div id="upload-feedback" style="margin-top:10px; font-size:12.5px;">
          ${state.uploadStatus ? state.uploadStatus : `<span style="color:var(--muted);">Master / Page / New Edition JSON 파일을 업로드하면 즉시 구조 유효성을 검증합니다.</span>`}
        </div>
      </div>
    </div>

    <div class="card">
      <h3>${esc(state.selectedJsonPath)}</h3>
      <pre class="code-view">${esc(previewStr)}</pre>
    </div>
  `;

  document.getElementById("json-select").addEventListener("change", (e) => {
    state.selectedJsonPath = e.target.value;
    renderJsonRef(root);
  });
  document.getElementById("json-dl").addEventListener("click", () => {
    downloadFile(state.selectedJsonPath.split("/").pop(), jsonStr);
  });
  document.getElementById("json-copy").addEventListener("click", () => {
    navigator.clipboard.writeText(jsonStr);
  });
  document.getElementById("json-upload").addEventListener("change", async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    try {
      const text = await file.text();
      const parsed = JSON.parse(text);
      const res = validator.validateUploadedJSON(parsed);
      loader.registerUploadedJSON(file.name, parsed);
      state.uploadStatus = `<span class="pill ${res.valid ? "pass" : "fail"}">${res.valid ? "PASS" : "FAIL"}</span> <strong>${esc(file.name)}</strong> (${esc(res.type)}) ${res.errors.length ? "— " + esc(res.errors.join("; ")) : "— 스키마 검증 통과"}`;
      if (res.type === "NewTextbookContentPackage" && res.valid) {
        state.customPkg = parsed;
      }
      renderJsonRef(root);
    } catch (err) {
      state.uploadStatus = `<span class="pill fail">JSON PARSE ERROR</span> ${esc(err.message)}`;
      renderJsonRef(root);
    }
  });
}

// 04. BOOK ARCHITECTURE
function renderArchitecture(root) {
  const { bookArch } = state.data;
  const total = Object.values(bookArch.page_type_distribution).reduce((a, b) => a + b, 0);

  root.innerHTML = `
    <div class="card">
      <h3>단원 5일 교육 전개 사이클 (Audio-Lingual Progression)</h3>
      <div class="grid-3" style="grid-template-columns: repeat(5, 1fr);">
        ${bookArch.unit_pattern.standard_day_sequence.map((d) => `
          <div style="border:1px solid var(--border); border-top:4px solid var(--teal); border-radius:8px; padding:12px; background:#fbfefe;">
            <div style="font-weight:800; color:var(--teal-dark); margin-bottom:6px;">DAY ${d.day_offset}</div>
            <div style="font-size:12.5px; line-height:1.5;">${esc(d.role)}</div>
          </div>
        `).join("")}
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <h3>고정 요소 (Fixed — 판본 유지 필수)</h3>
        <ul style="font-size:13px; line-height:1.75; padding-left:18px; margin:0;">
          ${bookArch.fixed_vs_variable_contract.fixed_elements.map((x) => `<li>${esc(x)}</li>`).join("")}
        </ul>
      </div>
      <div class="card">
        <h3>가변 요소 (Variable — 신규 교재 생성 대상)</h3>
        <ul style="font-size:13px; line-height:1.75; padding-left:18px; margin:0;">
          ${bookArch.fixed_vs_variable_contract.variable_elements.map((x) => `<li>${esc(x)}</li>`).join("")}
        </ul>
      </div>
    </div>

    <div class="card">
      <h3>페이지 유형별 분포 (101페이지 전수 분류)</h3>
      ${Object.entries(bookArch.page_type_distribution).map(([k, v]) => `
        <div style="display:flex; align-items:center; gap:12px; margin-bottom:8px; font-size:13px;">
          <div style="width:170px; font-weight:600;"><code>${esc(k)}</code></div>
          <div style="flex:1; background:#eef4f4; border-radius:6px; height:18px; overflow:hidden;">
            <div style="width:${(v/total*100).toFixed(1)}%; background:var(--teal); height:100%;"></div>
          </div>
          <div style="width:70px; text-align:right; color:var(--muted);">${v}p (${(v/total*100).toFixed(1)}%)</div>
        </div>
      `).join("")}
    </div>
  `;
}

// 05. PAGE BLUEPRINT
function renderBlueprint(root) {
  const { pageTemplates } = state.data;
  const tpl = pageTemplates.templates[state.selectedTemplateIdx] || pageTemplates.templates[0];

  root.innerHTML = `
    <div class="card" style="display:flex; gap:8px; flex-wrap:wrap;">
      ${pageTemplates.templates.map((t, i) => `
        <button class="btn ${i===state.selectedTemplateIdx?"primary":""}" data-tidx="${i}">${esc(t.layout_id)} (${t.count_in_source})</button>
      `).join("")}
    </div>

    <div class="grid-2">
      <div class="card">
        <h3>${esc(tpl.layout_id)} — JIS B5 영역 설계도 (182 × 257 mm)</h3>
        <div class="wireframe-page">
          ${tpl.zones.map((z) => {
            const topPct = (z.y_mm[0] / 257) * 100;
            const hPct = ((z.y_mm[1] - z.y_mm[0]) / 257) * 100;
            return `<div class="wireframe-zone" style="top:${topPct.toFixed(1)}%; height:${hPct.toFixed(1)}%;">
              <strong>${esc(z.zone)}</strong> (${z.y_mm[0]}–${z.y_mm[1]}mm)
            </div>`;
          }).join("")}
        </div>
      </div>

      <div class="card">
        <h3>슬롯 및 영역 상세 명세</h3>
        <table class="data-table">
          <thead><tr><th>영역 (Zone)</th><th>Y 좌표 (mm)</th><th>포함 슬롯 (Slots)</th></tr></thead>
          <tbody>
            ${tpl.zones.map((z) => `
              <tr>
                <td><strong>${esc(z.zone)}</strong></td>
                <td>${z.y_mm[0]} – ${z.y_mm[1]} mm</td>
                <td>${z.slots.map((s) => `<code>${esc(s)}</code>`).join("<br/>")}</td>
              </tr>
            `).join("")}
          </tbody>
        </table>
        ${tpl.fixed_counts ? `<pre class="code-view" style="margin-top:14px; max-height:180px;">${esc(JSON.stringify(tpl.fixed_counts, null, 2))}</pre>` : ""}
      </div>
    </div>
  `;

  root.querySelectorAll("[data-tidx]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.selectedTemplateIdx = Number(btn.dataset.tidx);
      renderBlueprint(root);
    });
  });
}

// 06. DESIGN SYSTEM
function renderDesign(root) {
  const { colors, typography, gridSystem, styles } = state.data;
  root.innerHTML = `
    <div class="card">
      <h3>실측 브랜드 컬러 팔레트 (클릭하여 HEX 복사)</h3>
      <div class="swatch-grid">
        ${Object.entries(colors.tokens).map(([k, v]) => `
          <div class="swatch" onclick="navigator.clipboard.writeText('${v.hex}')">
            <div class="swatch-color" style="background:${v.hex}; border-bottom:1px solid #e5ecec;"></div>
            <div class="swatch-info">
              <div><strong>${esc(k)}</strong> · <code>${esc(v.hex)}</code></div>
              <div style="color:var(--muted); margin-top:4px;">${esc(v.usage)}</div>
            </div>
          </div>
        `).join("")}
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <h3>타이포그래피 스케일</h3>
        <table class="data-table">
          <thead><tr><th>토큰</th><th>크기 / 굵기</th><th>행간</th></tr></thead>
          <tbody>
            ${Object.entries(typography.scale_pt).map(([k, v]) => `
              <tr><td><code>${esc(k)}</code></td><td>${v.size_pt}pt / ${v.weight}</td><td>${v.line_height}</td></tr>
            `).join("")}
          </tbody>
        </table>
      </div>
      <div class="card">
        <h3>그리드 및 판형 규격</h3>
        <pre class="code-view" style="max-height:360px;">${esc(JSON.stringify(gridSystem, null, 2))}</pre>
      </div>
    </div>

    <div class="card">
      <h3>24개 STYLE_* 정의 (styles.json)</h3>
      <table class="data-table">
        <thead><tr><th>Style ID</th><th>Font</th><th>Size</th><th>Color</th><th>Extra</th></tr></thead>
        <tbody>
          ${Object.entries(styles.styles).map(([k, v]) => `
            <tr>
              <td><code>${esc(k)}</code></td>
              <td>${esc(v.font)}</td>
              <td>${v.size_pt}pt (${v.weight})</td>
              <td><span style="display:inline-block;width:12px;height:12px;border-radius:3px;background:${v.color};vertical-align:middle;margin-right:5px;border:1px solid #ccc;"></span><code>${esc(v.color)}</code></td>
              <td style="font-size:12px;color:var(--muted);">${esc(v.style || v.transform || v.decoration || v.background || "-")}</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    </div>
  `;
}

// 07. COMPONENT LIBRARY
function renderComponents(root) {
  const { components, componentSchemas } = state.data;
  root.innerHTML = `
    <div class="grid-2">
      ${components.components.map((c) => `
        <div class="card">
          <h3><span>${esc(c.name)}</span><code>${esc(c.component_id)}</code></h3>
          <div style="font-size:12.5px; margin-bottom:8px;"><strong>고정 규칙:</strong> ${c.fixed.map(esc).join(" · ")}</div>
          <div style="font-size:12.5px; color:var(--teal-dark);"><strong>가변 슬롯:</strong> ${c.variable.map((v) => `<code>${esc(v)}</code>`).join(", ")}</div>
          ${componentSchemas.slot_constraints[c.component_id] ? `<pre class="code-view" style="margin-top:10px; max-height:110px;">${esc(JSON.stringify(componentSchemas.slot_constraints[c.component_id], null, 2))}</pre>` : ""}
        </div>
      `).join("")}
    </div>
  `;
}

// 08. LEARNING STRUCTURE
function renderLearning(root) {
  const { learningStructure, grammarRules, exercisePatterns, dependencyMap } = state.data;
  root.innerHTML = `
    <div class="grid-2">
      <div class="card">
        <h3>교육 방법론: ${esc(learningStructure.methodology)}</h3>
        <ol style="font-size:13.5px; line-height:1.8; padding-left:20px;">
          ${learningStructure.daily_progression.map((s) => `<li>${esc(s)}</li>`).join("")}
        </ol>
        <h4>단원별 난이도 전개</h4>
        <p style="font-size:13px;"><strong>UNIT 1:</strong> ${esc(learningStructure.difficulty_progression.UNIT_001)}</p>
        <p style="font-size:13px;"><strong>UNIT 2:</strong> ${esc(learningStructure.difficulty_progression.UNIT_002)}</p>
      </div>

      <div class="card">
        <h3>교차 페이지 데이터 연계 (Dependency Map)</h3>
        ${dependencyMap.cross_page_dependencies.map((d) => `
          <div style="border-left:3px solid var(--teal); padding:8px 12px; margin-bottom:10px; background:#f8fbfb;">
            <strong>${esc(d.rule_id)} · ${esc(d.name)}</strong>
            <div style="font-size:12.5px; color:var(--muted); margin-top:4px;">${esc(d.description)}</div>
          </div>
        `).join("")}
      </div>
    </div>

    <div class="card">
      <h3>연습문제 및 활동 패턴 (8종)</h3>
      <table class="data-table">
        <thead><tr><th>유형</th><th>편집 및 학습 구조</th></tr></thead>
        <tbody>
          ${exercisePatterns.patterns.map((p) => `<tr><td><strong>${esc(p.type)}</strong></td><td>${esc(p.structure)}</td></tr>`).join("")}
        </tbody>
      </table>
    </div>
  `;
}

// 09. CONTENT GENERATION RULES
function renderRules(root) {
  const { vocabRules, sentenceRules, componentSchemas } = state.data;
  const aiPrompt = `You are generating a brand-new Level 1 English textbook unit using the SDA Textbook Blueprint (JIS B5, 182x257mm).
DO NOT change layout or design. Output ONLY valid JSON matching data/schemas/content.schema.json:
- day_opener.essential_expressions: 2 to 5 patterns (<= 85 chars each)
- day_opener.key_words: EXACTLY 10 words in strict A-Z alphabetical order, each with 1 example sentence (<= 75 chars)
- dialogue.turns: 10 to 14 alternating turns between 2 speakers (<= 110 chars each)
- drill.cues: 6 to 20 numbered substitution cues
Theme: [INSERT NEW THEME HERE]`;

  root.innerHTML = `
    <div class="grid-2">
      <div class="card">
        <h3>어휘 생성 규칙 (vocabulary_rules.json)</h3>
        <pre class="code-view">${esc(JSON.stringify(vocabRules, null, 2))}</pre>
      </div>
      <div class="card">
        <h3>문장 및 넘침 방지 규칙 (sentence_rules.json)</h3>
        <pre class="code-view">${esc(JSON.stringify(sentenceRules, null, 2))}</pre>
      </div>
    </div>

    <div class="card">
      <h3>
        <span>AI 신규 교재 생성용 프롬프트 템플릿</span>
        <button class="btn primary" id="copy-ai-prompt">프롬프트 복사</button>
      </h3>
      <pre class="code-view">${esc(aiPrompt)}</pre>
    </div>
  `;
  document.getElementById("copy-ai-prompt").addEventListener("click", () => navigator.clipboard.writeText(aiPrompt));
}

// 10. AI INSTRUCTIONS
async function renderAiDocs(root) {
  const docs = [
    "ai-reference/AI_MASTER_REFERENCE.md",
    "ai-reference/BOOK_ARCHITECTURE.md",
    "ai-reference/PAGE_SPECIFICATIONS.md",
    "ai-reference/DESIGN_GUIDELINES.md",
    "ai-reference/CONTENT_GENERATION.md",
    "ai-reference/VALIDATION_RULES.md",
  ];
  const md = await loader.loadText(state.selectedDocPath);

  root.innerHTML = `
    <div class="card" style="display:flex; gap:8px; flex-wrap:wrap; align-items:center;">
      ${docs.map((d) => `<button class="btn ${state.selectedDocPath===d?"primary":""}" data-doc="${d}">${d.split("/").pop()}</button>`).join("")}
      <button class="btn" id="copy-doc" style="margin-left:auto;">문서 전체 복사</button>
    </div>
    <div class="card md-body">
      <pre style="white-space:pre-wrap; font-family:inherit; background:transparent; padding:0; margin:0;">${esc(md)}</pre>
    </div>
  `;
  root.querySelectorAll("[data-doc]").forEach((b) => {
    b.addEventListener("click", () => { state.selectedDocPath = b.dataset.doc; renderAiDocs(root); });
  });
  document.getElementById("copy-doc").addEventListener("click", () => navigator.clipboard.writeText(md));
}

// 11. LIVE PREVIEW (Original vs. New Edition Side-by-Side)
function renderPreview(root) {
  const layoutMap = {
    day_opener: { origScan: 36, label: "Day Opener (p.36 기준)", render: () => renderer.renderDayOpener(state.customPkg, 36) },
    dialogue: { origScan: 27, label: "Dialogue (p.27 기준)", render: () => renderer.renderDialogue(state.customPkg, 27) },
    drill: { origScan: 28, label: "Substitution Drill (p.28 기준)", render: () => renderer.renderDrill(state.customPkg, 28) },
  };
  const cfg = layoutMap[state.previewLayout];
  const checks = validator.validateNewEditionPackage(state.customPkg);
  const allPass = checks.every((c) => c.pass);

  root.innerHTML = `
    <div class="card" style="display:flex; flex-wrap:wrap; gap:10px; align-items:center;">
      <select class="select" id="pv-preset">
        <option value="travel" ${state.previewPreset==="travel"?"selected":""}>신규 테마 1: Global Airport & Travel</option>
        <option value="cafe" ${state.previewPreset==="cafe"?"selected":""}>신규 테마 2: Neighborhood Cafe & Work</option>
      </select>
      <select class="select" id="pv-layout">
        <option value="day_opener" ${state.previewLayout==="day_opener"?"selected":""}>Day Opener 비교 (원본 p.36)</option>
        <option value="dialogue" ${state.previewLayout==="dialogue"?"selected":""}>Dialogue 비교 (원본 p.27)</option>
        <option value="drill" ${state.previewLayout==="drill"?"selected":""}>Substitution Drill 비교 (원본 p.28)</option>
      </select>
      <span class="pill ${allPass ? "pass" : "fail"}">${allPass ? "규격 검증 PASS" : "규격 위반 감지"}</span>
      <button class="btn primary" id="pv-print" style="margin-left:auto;">JIS B5 PDF 인쇄 / 출력</button>
    </div>

    <div class="preview-compare">
      <div class="card">
        <h3>원본 판본 스캔 (${esc(cfg.label)})</h3>
        <div class="preview-scaler" style="display:flex; align-items:center; justify-content:center;">
          <img src="assets/original_pages/page_${String(cfg.origScan).padStart(3,"0")}.png" style="max-height:100%; max-width:100%; border-radius:4px; box-shadow:0 6px 18px rgba(0,0,0,0.12);" />
        </div>
      </div>

      <div class="card">
        <h3>신규 콘텐츠 동일 판본 렌더링 (182 × 257 mm)</h3>
        <div class="preview-scaler" id="live-render-box">${cfg.render()}</div>
      </div>
    </div>

    <div class="card">
      <h3>
        <span>신규 콘텐츠 JSON 실시간 편집 (수정 후 적용 클릭)</span>
        <button class="btn primary" id="pv-apply">편집 내용 적용</button>
      </h3>
      <textarea class="textarea" id="pv-json-editor" rows="14">${esc(JSON.stringify(state.customPkg, null, 2))}</textarea>
      <div id="pv-edit-err" style="color:var(--fail); font-size:12px; margin-top:6px;"></div>
    </div>
  `;

  document.getElementById("pv-preset").addEventListener("change", (e) => {
    state.previewPreset = e.target.value;
    state.customPkg = structuredClone(NEW_EDITION_PRESETS[state.previewPreset]);
    renderPreview(root);
  });
  document.getElementById("pv-layout").addEventListener("change", (e) => {
    state.previewLayout = e.target.value;
    renderPreview(root);
  });
  document.getElementById("pv-apply").addEventListener("click", () => {
    try {
      state.customPkg = JSON.parse(document.getElementById("pv-json-editor").value);
      renderPreview(root);
    } catch (err) {
      document.getElementById("pv-edit-err").textContent = "JSON 문법 오류: " + err.message;
    }
  });
  document.getElementById("pv-print").addEventListener("click", () => {
    const stage = document.getElementById("print-stage");
    stage.innerHTML =
      renderer.renderDayOpener(state.customPkg, 36) +
      renderer.renderDialogue(state.customPkg, 27) +
      renderer.renderDrill(state.customPkg, 28);
    stage.style.display = "block";
    window.print();
    stage.style.display = "none";
  });
}

// 12. VALIDATION
function renderValidation(root) {
  const origChecks = validator.validateOriginalArchive(state.data.master);
  const newChecks = validator.validateNewEditionPackage(state.customPkg);

  const renderTable = (rows) => `
    <table class="data-table">
      <thead><tr><th>Gate</th><th>검증 항목</th><th>상태</th><th>상세 결과</th></tr></thead>
      <tbody>
        ${rows.map((r) => `
          <tr>
            <td><strong>${esc(r.gate)}</strong></td>
            <td>${esc(r.name)}</td>
            <td><span class="pill ${r.pass ? "pass" : "fail"}">${r.pass ? "PASS" : "FAIL"}</span></td>
            <td style="color:var(--muted);">${esc(r.detail)}</td>
          </tr>
        `).join("")}
      </tbody>
    </table>
  `;

  root.innerHTML = `
    <div class="card">
      <h3>A. 원본 교재 JSON 아카이브 검증 (101 Pages)</h3>
      ${renderTable(origChecks)}
    </div>
    <div class="card">
      <h3>B. 신규 교재 콘텐츠 패키지 판본 규격 검증 (${esc(state.customPkg.theme)})</h3>
      ${renderTable(newChecks)}
    </div>
  `;
}

// 13. EXPORT
function renderExport(root) {
  const exportsList = [
    { name: "original_textbook_master.json", path: "data/original/original_textbook_master.json", desc: "101페이지 전체 원문 통합 마스터 JSON" },
    { name: "book_metadata.json", path: "data/original/book_metadata.json", desc: "서지 정보 및 스캔 페이지네이션 감사 리포트" },
    { name: "text_index.json", path: "data/original/text_index.json", desc: "1,580 블록 / 1,567 토큰 원문 검색 인덱스" },
    { name: "book_architecture.json", path: "data/architecture/book_architecture.json", desc: "거시 구조 및 고정/가변 요소 계약" },
    { name: "page_templates.json", path: "data/architecture/page_templates.json", desc: "11개 표준 페이지 템플릿 mm 설계도" },
    { name: "design_tokens.json", path: "data/design/design_tokens.json", desc: "실측 색상·타이포그래피·JIS B5 그리드 토큰" },
    { name: "components.json", path: "data/components/components.json", desc: "14개 교재 컴포넌트 라이브러리 명세" },
    { name: "AI_MASTER_REFERENCE.md", path: "ai-reference/AI_MASTER_REFERENCE.md", desc: "AI 독립 교재 재현 마스터 지침서", text: true },
  ];

  root.innerHTML = `
    <div class="card">
      <h3>AI 레퍼런스 패키지 및 JSON 데이터 내보내기</h3>
      <table class="data-table">
        <thead><tr><th>파일명</th><th>설명</th><th>작업</th></tr></thead>
        <tbody>
          ${exportsList.map((x, i) => `
            <tr>
              <td><code>${esc(x.name)}</code></td>
              <td>${esc(x.desc)}</td>
              <td><button class="btn primary" data-exp="${i}">다운로드</button></td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    </div>

    <div class="card">
      <h3>현재 편집 중인 신규 교재 콘텐츠 내보내기</h3>
      <div style="display:flex; gap:10px;">
        <button class="btn primary" id="exp-new-json">신규 콘텐츠 JSON 다운로드</button>
        <button class="btn" id="exp-print-pdf">신규 3페이지 샘플 JIS B5 PDF 인쇄</button>
      </div>
    </div>
  `;

  root.querySelectorAll("[data-exp]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const item = exportsList[Number(btn.dataset.exp)];
      if (item.text) {
        const txt = await loader.loadText(item.path);
        downloadFile(item.name, txt, "text/markdown");
      } else {
        const obj = await loader.loadJSON(item.path);
        downloadFile(item.name, JSON.stringify(obj, null, 2));
      }
    });
  });

  document.getElementById("exp-new-json").addEventListener("click", () => {
    downloadFile("new_edition_content.json", JSON.stringify(state.customPkg, null, 2));
  });
  document.getElementById("exp-print-pdf").addEventListener("click", () => {
    const stage = document.getElementById("print-stage");
    stage.innerHTML =
      renderer.renderDayOpener(state.customPkg, 36) +
      renderer.renderDialogue(state.customPkg, 27) +
      renderer.renderDrill(state.customPkg, 28);
    stage.style.display = "block";
    window.print();
    stage.style.display = "none";
  });
}

init();
