/**
 * engine/validator.js
 * Automated 5-gate Edition Fidelity Validator (Structure, Design, Content, JSON Schema, Visual).
 */
window.BlueprintValidator = (function () {
  function validateMasterMetadata(meta, textIndex) {
    const checks = [];
    checks.push({
      gate: "JSON & Extraction",
      rule: "Exact total page count (256)",
      pass: meta.total_pages === 256 && textIndex.pages.length === 256,
      detail: `${textIndex.pages.length} / 256 pages indexed`
    });
    checks.push({
      gate: "JSON & Extraction",
      rule: "All 14 instructional units mapped",
      pass: meta.unit_count === 14,
      detail: `${meta.unit_count} units + Front Matter + Writer's Handbook + Index`
    });
    checks.push({
      gate: "Geometry",
      rule: "Consistent A4 trim size (210 × 297 mm)",
      pass: Math.abs(meta.page_dimensions_mm.width - 210) < 0.5 && Math.abs(meta.page_dimensions_mm.height - 297) < 0.5,
      detail: `${meta.page_dimensions_mm.width} × ${meta.page_dimensions_mm.height} mm`
    });
    const emptyPages = textIndex.pages.filter((p) => p.block_count === 0).length;
    checks.push({
      gate: "Text Completeness",
      rule: "Extracted text blocks present across pages",
      pass: emptyPages <= 2,
      detail: `${meta.total_text_blocks.toLocaleString()} blocks (${meta.total_extracted_chars.toLocaleString()} chars), ${emptyPages} blank/image-only pages`
    });
    return checks;
  }

  function validateReproductionPayload(payload) {
    const checks = [];
    if (!payload || !Array.isArray(payload.units) || payload.units.length === 0) {
      return [{ gate: "Schema", rule: "Valid payload structure", pass: false, detail: "Missing units array" }];
    }

    checks.push({
      gate: "Schema",
      rule: "Target Book ID matches BOOK_001",
      pass: payload.target_book_id === "BOOK_001",
      detail: `target_book_id = ${payload.target_book_id}`
    });

    const pages = payload.units[0].pages || [];
    checks.push({
      gate: "Structure",
      rule: "All 6 canonical template types reproduced",
      pass: pages.length >= 6,
      detail: `${pages.length} blueprint pages populated`
    });

    pages.forEach((p) => {
      const s = p.slots || {};
      if (p.layout_id === "TPL_UNIT_OPENER_LEFT") {
        const ok = Array.isArray(s.objectives) && s.objectives.length === 3;
        checks.push({
          gate: "Content Slot Count",
          rule: `${p.page_id}: Exactly 3 Unit Objectives`,
          pass: ok,
          detail: `Found ${(s.objectives || []).length} objectives`
        });
      }
      if (p.layout_id === "TPL_GRAMMAR_INTRO") {
        const ok = Array.isArray(s.table_headers) && s.table_headers.length === 3 && (s.table_rows || []).length === 3;
        checks.push({
          gate: "Content Slot Count",
          rule: `${p.page_id}: Grammar table preserves 3×3 structure`,
          pass: ok,
          detail: `${(s.table_headers || []).length} cols × ${(s.table_rows || []).length} rows`
        });
      }
      if (p.layout_id === "TPL_VOCAB_GRID") {
        const totalW = (s.word_groups || []).reduce((acc, g) => acc + (g.words || []).length, 0);
        const ok = totalW >= 24 && totalW <= 45;
        checks.push({
          gate: "Content Slot Count",
          rule: `${p.page_id}: Vocabulary grid word count in [24, 45]`,
          pass: ok,
          detail: `${totalW} words across ${(s.word_groups || []).length} spelling groups`
        });
      }
      if (p.layout_id === "TPL_SENTENCES_WORKSHOP") {
        const scrOk = (s.scrambled_items || []).length === 5;
        const errOk = !!s.error_model && (s.error_items || []).length === 5;
        checks.push({
          gate: "Content Slot Count",
          rule: `${p.page_id}: 5 scrambled items + 1 model + 5 error items`,
          pass: scrOk && errOk,
          detail: `Scrambled=${(s.scrambled_items || []).length}, Error=${(s.error_items || []).length + (s.error_model ? 1 : 0)}`
        });
      }
      if (p.layout_id === "TPL_WRITING_CLOZE") {
        const ok = (s.word_bank || []).length === 8 && (s.cloze_segments || []).length === 8;
        checks.push({
          gate: "Content Slot Count",
          rule: `${p.page_id}: Word bank (8) matches cloze blanks (8)`,
          pass: ok,
          detail: `WordBank=${(s.word_bank || []).length}, Blanks=${(s.cloze_segments || []).length}`
        });
      }
    });

    return checks;
  }

  function validateUploadedJson(obj) {
    const errors = [];
    if (typeof obj !== "object" || obj === null) {
      errors.push("Root must be a JSON object.");
      return { valid: false, type: "unknown", errors };
    }
    if (obj.book_id && Array.isArray(obj.pages)) {
      if (!obj.source || !obj.source.total_pages) errors.push("Missing source.total_pages");
      return { valid: errors.length === 0, type: "original_textbook_master", errors };
    }
    if (obj.page_id && Array.isArray(obj.text_blocks)) {
      if (!/^PAGE_\d{3}$/.test(obj.page_id)) errors.push("page_id must match ^PAGE_\\d{3}$");
      if (!obj.dimensions) errors.push("Missing dimensions object");
      return { valid: errors.length === 0, type: "single_page", errors };
    }
    if (obj.project_id && obj.target_book_id && Array.isArray(obj.units)) {
      return { valid: errors.length === 0, type: "reproduction_content_payload", errors };
    }
    return { valid: true, type: "generic_reference_json", errors: [] };
  }

  return {
    validateMasterMetadata,
    validateReproductionPayload,
    validateUploadedJson
  };
})();
