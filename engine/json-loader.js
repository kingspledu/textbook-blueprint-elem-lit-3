/**
 * engine/json-loader.js
 * Central data loader, cache, user-upload manager, and full-text search engine.
 */
window.BlueprintLoader = (function () {
  const cache = new Map();
  const customUploads = new Map();
  let versionHistory = [
    { version: "1.0.0", timestamp: new Date().toISOString(), note: "Initial full 256-page extraction & schema build" }
  ];

  async function fetchJson(path) {
    if (customUploads.has(path)) return customUploads.get(path);
    if (cache.has(path)) return cache.get(path);
    const res = await fetch(path);
    if (!res.ok) throw new Error(`Failed to load ${path} (${res.status})`);
    const data = await res.json();
    cache.set(path, data);
    return data;
  }

  async function fetchText(path) {
    if (cache.has(path)) return cache.get(path);
    const res = await fetch(path);
    if (!res.ok) throw new Error(`Failed to load ${path} (${res.status})`);
    const text = await res.text();
    cache.set(path, text);
    return text;
  }

  async function loadCoreBundle() {
    const [
      metadata,
      textIndex,
      architecture,
      pageTemplates,
      componentTree,
      dependencyMap,
      designTokens,
      typography,
      colors,
      gridSystem,
      styles,
      components,
      learningStructure,
      vocabRules,
      sentenceRules,
      grammarRules,
      exercisePatterns,
      sampleNewUnit
    ] = await Promise.all([
      fetchJson("data/original/book_metadata.json"),
      fetchJson("data/original/text_index.json"),
      fetchJson("data/architecture/book_architecture.json"),
      fetchJson("data/architecture/page_templates.json"),
      fetchJson("data/architecture/component_tree.json"),
      fetchJson("data/architecture/dependency_map.json"),
      fetchJson("data/design/design_tokens.json"),
      fetchJson("data/design/typography.json"),
      fetchJson("data/design/colors.json"),
      fetchJson("data/design/grid_system.json"),
      fetchJson("data/design/styles.json"),
      fetchJson("data/components/components.json"),
      fetchJson("data/learning/learning_structure.json"),
      fetchJson("data/learning/vocabulary_rules.json"),
      fetchJson("data/learning/sentence_rules.json"),
      fetchJson("data/learning/grammar_rules.json"),
      fetchJson("data/learning/exercise_patterns.json"),
      fetchJson("data/reproduction/sample_new_unit1.json")
    ]);
    return {
      metadata, textIndex, architecture, pageTemplates, componentTree, dependencyMap,
      designTokens, typography, colors, gridSystem, styles, components,
      learningStructure, vocabRules, sentenceRules, grammarRules, exercisePatterns,
      sampleNewUnit
    };
  }

  async function loadPage(pageNum) {
    const padded = String(pageNum).padStart(3, "0");
    return fetchJson(`data/original/pages/page_${padded}.json`);
  }

  async function loadUnit(unitId) {
    return fetchJson(`data/original/units/${unitId.toLowerCase()}.json`);
  }

  function registerUploadedJson(name, parsedObj) {
    customUploads.set(name, parsedObj);
    const vNum = `1.0.${versionHistory.length}`;
    versionHistory.unshift({
      version: vNum,
      timestamp: new Date().toISOString(),
      note: `Uploaded & validated custom JSON: ${name}`
    });
    return vNum;
  }

  function getVersions() {
    return versionHistory;
  }

  function searchIndex(textIndex, query, filters = {}) {
    const q = (query || "").trim().toLowerCase();
    return textIndex.pages.filter((p) => {
      if (filters.unitId && filters.unitId !== "ALL" && p.unit_id !== filters.unitId) return false;
      if (filters.pageType && filters.pageType !== "ALL" && p.page_type !== filters.pageType) return false;
      if (!q) return true;
      return (
        p.full_text.toLowerCase().includes(q) ||
        p.page_id.toLowerCase().includes(q) ||
        String(p.printed_page).toLowerCase() === q
      );
    });
  }

  function downloadJson(obj, filename) {
    const blob = new Blob([JSON.stringify(obj, null, 2)], { type: "application/json;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  }

  return {
    fetchJson,
    fetchText,
    loadCoreBundle,
    loadPage,
    loadUnit,
    registerUploadedJson,
    getVersions,
    searchIndex,
    downloadJson
  };
})();
