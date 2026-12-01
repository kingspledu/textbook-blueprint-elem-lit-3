// engine/json-loader.js — Central Data Loader & Cache for Textbook Blueprint
export class BlueprintDataLoader {
  constructor() {
    this.cache = new Map();
    this.customUploads = new Map();
  }

  async loadJSON(path) {
    if (this.customUploads.has(path)) {
      return this.customUploads.get(path);
    }
    if (this.cache.has(path)) {
      return this.cache.get(path);
    }
    const res = await fetch(path);
    if (!res.ok) throw new Error(`Failed to load ${path} (${res.status})`);
    const data = await res.json();
    this.cache.set(path, data);
    return data;
  }

  async loadText(path) {
    if (this.cache.has(path)) return this.cache.get(path);
    const res = await fetch(path);
    if (!res.ok) throw new Error(`Failed to load ${path} (${res.status})`);
    const text = await res.text();
    this.cache.set(path, text);
    return text;
  }

  registerUploadedJSON(name, parsedObj) {
    this.customUploads.set(name, parsedObj);
    return { name, registeredAt: new Date().toISOString() };
  }

  async loadCoreDatasets() {
    const [
      metadata,
      master,
      textIndex,
      bookArch,
      pageTemplates,
      dependencyMap,
      colors,
      typography,
      gridSystem,
      styles,
      components,
      componentSchemas,
      learningStructure,
      vocabRules,
      sentenceRules,
      grammarRules,
      exercisePatterns,
    ] = await Promise.all([
      this.loadJSON("data/original/book_metadata.json"),
      this.loadJSON("data/original/original_textbook_master.json"),
      this.loadJSON("data/original/text_index.json"),
      this.loadJSON("data/architecture/book_architecture.json"),
      this.loadJSON("data/architecture/page_templates.json"),
      this.loadJSON("data/architecture/dependency_map.json"),
      this.loadJSON("data/design/colors.json"),
      this.loadJSON("data/design/typography.json"),
      this.loadJSON("data/design/grid_system.json"),
      this.loadJSON("data/design/styles.json"),
      this.loadJSON("data/components/components.json"),
      this.loadJSON("data/components/component_schemas.json"),
      this.loadJSON("data/learning/learning_structure.json"),
      this.loadJSON("data/learning/vocabulary_rules.json"),
      this.loadJSON("data/learning/sentence_rules.json"),
      this.loadJSON("data/learning/grammar_rules.json"),
      this.loadJSON("data/learning/exercise_patterns.json"),
    ]);

    return {
      metadata,
      master,
      textIndex,
      bookArch,
      pageTemplates,
      dependencyMap,
      colors,
      typography,
      gridSystem,
      styles,
      components,
      componentSchemas,
      learningStructure,
      vocabRules,
      sentenceRules,
      grammarRules,
      exercisePatterns,
    };
  }
}
