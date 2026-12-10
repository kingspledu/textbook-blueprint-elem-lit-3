const STATE = {
  master: null,
  validation: null,
  genLesson: null,
  page006: null,
  page007: null,
  characters: null,
  pipeline: null,
  currentView: 'overview',
  selectedLessonId: 'W01D01',
  selectedPageIdx: 6,
};

const TITLES = {
  overview: '01. Overview — 프로젝트 개요 및 분석 범위',
  'source-pdf': '02. Source PDF — 71페이지 원본 스캔 및 쪽수 매핑',
  architecture: '03. Book Architecture — 4주 × 5일 학습 구조',
  lessons: '04. Lesson Library — 20개 지문·노트 라이브러리',
  blueprint: '05. Page Blueprint — 페이지 템플릿 및 정규화 좌표',
  components: '06. Component Library — 23종 재사용 컴포넌트',
  design: '07. Design System — 색상·서체·판면 기하',
  'original-json': '08. Original Text JSON — 원문 전체 검색 및 JSON 뷰어',
  answers: '09. Answer Key — 20개 지문 정답·도움말 및 쉬어가기 4종',
  generation: '10. Content Generation — 신규 콘텐츠 슬롯 편집·검증',
  preview: '11. Live Preview — 원본 대비 재현·신규 콘텐츠 미리보기',
  validation: '12. Validation — 71페이지·20레슨 자동 검증 보고서',
  export: '13. Export & AI Links — 전체 리소스 다운로드 및 AI 참조 경로',
  'visual-pipeline': '14. Character & Illustration — 실사 고정 캐릭터 일관성 & 2×2 삽화 파이프라인',
};

const esc = (s) => String(s ?? '').replace(/[&<>"']/g, m => ({ '&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;' }[m]));

async function init() {
  try {
    const [master, validation, genLesson, p6, p7, characters, pipeline] = await Promise.all([
      fetch('source/original_textbook_master.json').then(r => r.json()),
      fetch('reports/validation_report.json').then(r => r.json()),
      fetch('generated/lessons/GEN_W01D01_desert.json').then(r => r.json()),
      fetch('source/pages/page_pdf_006.json').then(r => r.json()),
      fetch('source/pages/page_pdf_007.json').then(r => r.json()),
      fetch('design/characters.json').then(r => r.json()),
      fetch('design/illustration_pipeline.json').then(r => r.json()),
    ]);
    STATE.master = master;
    STATE.validation = validation;
    STATE.genLesson = genLesson;
    STATE.page006 = p6;
    STATE.page007 = p7;
    STATE.characters = characters;
    STATE.pipeline = pipeline;

    document.getElementById('navStatus').textContent =
      `${validation.schema_pass}/${validation.schema_pass + validation.schema_fail} PASS`;

    document.querySelectorAll('.nav-item').forEach(btn => {
      btn.addEventListener('click', () => switchView(btn.dataset.view));
    });
    const oneshotBtn = document.getElementById('btnCopyOneshot');
    if (oneshotBtn) {
      oneshotBtn.addEventListener('click', async () => {
        const txt = await fetch('AI_ONESHOT_PROMPT.md').then(r => r.text());
        await navigator.clipboard.writeText(txt);
        alert('외부 AI 에이전트용 원샷 재현 프롬프트(AI_ONESHOT_PROMPT.md)가 복사되었습니다!');
      });
    }
    switchView('overview');
  } catch (err) {
    document.getElementById('contentArea').innerHTML =
      `<div class="alert-warn">데이터 로드 오류: ${esc(err.message)} (로컬에서는 HTTP 서버 또는 GitHub Pages에서 열어주세요.)</div>`;
  }
}

function switchView(view) {
  STATE.currentView = view;
  document.querySelectorAll('.nav-item').forEach(b => b.classList.toggle('active', b.dataset.view === view));
  document.getElementById('viewTitle').textContent = TITLES[view] || view;
  const el = document.getElementById('contentArea');
  const renderers = {
    overview: renderOverview,
    'source-pdf': renderSourcePdf,
    architecture: renderArchitecture,
    lessons: renderLessons,
    blueprint: renderBlueprint,
    components: renderComponents,
    design: renderDesign,
    'original-json': renderOriginalJson,
    answers: renderAnswers,
    generation: renderGeneration,
    preview: renderPreview,
    validation: renderValidation,
    export: renderExport,
    'visual-pipeline': renderVisualPipeline,
  };
  el.innerHTML = '';
  (renderers[view] || renderOverview)(el);
}

function renderOverview(el) {
  const m = STATE.master;
  const v = STATE.validation;
  el.innerHTML = `
    <div class="alert-warn">
      <b>누락 구간 안내:</b> 원본 PDF(71페이지)에는 책 인쇄 <b>9~44쪽 본문(기초·연습 영역)</b>이 포함되어 있지 않습니다.
      명세 원칙에 따라 누락 구간은 임의 복원하지 않고, 실제 확인된 <b>표지·차례·8쪽 학습안내·실전 1~4주(45~92쪽)·정답과 해설(93~111쪽)</b>만 정밀 구조화했습니다.
    </div>
    <div class="grid grid-4" style="margin-bottom:18px;">
      <div class="card"><div class="kpi-num">${v.total_pdf_pages}p</div><div class="kpi-label">원본 PDF 전수 매핑</div></div>
      <div class="card"><div class="kpi-num">${v.total_lessons}개</div><div class="kpi-label">실전 지문·노트 쌍 (4주 × 5일)</div></div>
      <div class="card"><div class="kpi-num">${v.total_breaks}종</div><div class="kpi-label">주차별 쉬어가기 활동</div></div>
      <div class="card"><div class="kpi-num" style="color:#166534;">${v.schema_pass} PASS</div><div class="kpi-label">JSON Schema &amp; 정합성 검증 (FAIL ${v.schema_fail})</div></div>
    </div>
    <div class="grid grid-2">
      <div class="card">
        <h2>교재 판본 메타데이터</h2>
        <table class="data-table">
          <tr><th>교재명</th><td>${esc(m.manifest.title)} (${esc(m.manifest.edition_label)})</td></tr>
          <tr><th>대상 학년</th><td>${esc(m.manifest.target_grade_label)}</td></tr>
          <tr><th>출판 브랜드</th><td>${esc(m.manifest.publisher_brand)}</td></tr>
          <tr><th>판면 규격</th><td>566.4 × 835.4pt (약 199.8 × 294.7mm, 비율 0.678)</td></tr>
          <tr><th>핵심 원칙</th><td><b>페이지 구조는 고정하고, 콘텐츠는 슬롯 단위로 교체한다.</b></td></tr>
        </table>
      </div>
      <div class="card">
        <h2>원본 관찰 특이사항 (데이터 보존)</h2>
        <ul style="padding-left:18px;font-size:13px;display:flex;flex-direction:column;gap:8px;">
          <li><b>W02D03 (62쪽) 제목 불일치:</b> 차례는 <code>소중한 국가유산, 보물과 국보</code>, 본문은 <code>소중한 문화유산, 보물과 국보</code> → 양쪽 값을 모두 보존(<code>title_mismatch: true</code>).</li>
          <li><b>46쪽(PDF 6쪽) 주석 레이어:</b> 노란 형광펜·녹색 원형·붉은 라벨 및 1일차 전용 <code>학습 길잡이</code> 프레임을 <code>annotations/scan_annotations.json</code>에 분리 기록.</li>
          <li><b>3~4주차 한 문장 정리하기 진화:</b> 1~2주차 음절 칸 빈칸 채우기에서 3~4주차 앞부분 제시 + 자유 서술형으로 난이도 상승 구조 반영.</li>
        </ul>
      </div>
    </div>
  `;
}

function renderSourcePdf(el) {
  const pages = STATE.master.page_map.pages;
  el.innerHTML = `
    <div class="filter-bar">
      <select id="pdfTypeFilter">
        <option value="ALL">전체 페이지 유형 (71p)</option>
        <option value="COVER">COVER (1)</option>
        <option value="TABLE_OF_CONTENTS">TABLE_OF_CONTENTS (2)</option>
        <option value="INTRODUCTION">INTRODUCTION (1)</option>
        <option value="WEEK_DIVIDER">WEEK_DIVIDER (4)</option>
        <option value="READING_PASSAGE">READING_PASSAGE (20)</option>
        <option value="NOTE_SUMMARY_WORKSHEET">NOTE_SUMMARY_WORKSHEET (20)</option>
        <option value="WEEKLY_BREAK_ACTIVITY">WEEKLY_BREAK_ACTIVITY (4)</option>
        <option value="ANSWER_COVER">ANSWER_COVER (1)</option>
        <option value="ANSWER_EXPLANATION">ANSWER_EXPLANATION (18)</option>
      </select>
      <span id="pdfCountInfo" style="font-size:12.5px;color:var(--muted);"></span>
    </div>
    <div id="pdfGrid" class="page-thumb-grid"></div>
  `;
  const draw = () => {
    const val = document.getElementById('pdfTypeFilter').value;
    const list = val === 'ALL' ? pages : pages.filter(p => p.page_type === val);
    document.getElementById('pdfCountInfo').textContent = `${list.length}개 페이지 표시 중`;
    document.getElementById('pdfGrid').innerHTML = list.map(p => `
      <div class="page-thumb" onclick="window.open('assets/web_page_previews/page_pdf_${String(p.pdf_page_index).padStart(3,'0')}.jpg','_blank')">
        <img loading="lazy" src="assets/web_page_previews/page_pdf_${String(p.pdf_page_index).padStart(3,'0')}.jpg" alt="${esc(p.page_id)}" />
        <div class="page-thumb-meta">
          <div><b>PDF ${p.pdf_page_index}</b> · ${p.printed_page_number ? p.printed_page_number + '쪽' : '쪽수 미표기'}</div>
          <div style="color:var(--muted);font-size:10.5px;">${esc(p.page_type)} ${p.lesson_id ? '· ' + p.lesson_id : ''}</div>
        </div>
      </div>
    `).join('');
  };
  document.getElementById('pdfTypeFilter').addEventListener('change', draw);
  draw();
}

function renderArchitecture(el) {
  const ws = STATE.master.architecture.week_structure;
  const ba = STATE.master.architecture.book_architecture;
  const genreRows = Object.entries(ba.genre_distribution_in_practice)
    .map(([g, c]) => `<span class="pill pill-blue" style="margin:3px;">${esc(g)} ${c}편</span>`).join('');
  el.innerHTML = `
    <div class="card" style="margin-bottom:16px;">
      <h2>실전 영역 반복 공식 (48쪽)</h2>
      <div style="background:var(--blue-soft);padding:12px 16px;border-radius:8px;font-weight:700;color:#1e40af;margin-bottom:12px;">
        주간 안내 1쪽 + (지문 1쪽 + 노트 정리 1쪽) × 5일 + 쉬어가기 1쪽 = 12쪽 / 주 × 4주 = 48쪽 (책 45~92쪽)
      </div>
      <div><b>실전 20편 글의 종류 분포:</b> ${genreRows}</div>
    </div>
    <div class="grid grid-2">
      ${ws.weeks.map(w => `
        <div class="card">
          <h2>실전 ${w.week_number}주 (책 ${w.divider_page.printed_page_number}~${w.break_page.printed_page_number}쪽)</h2>
          <table class="data-table">
            <thead><tr><th>일차</th><th>지문 제목</th><th>장르/교과</th><th>쪽수</th></tr></thead>
            <tbody>
              ${w.lessons.map(l => `
                <tr>
                  <td><b>${l.day}일차</b></td>
                  <td>${esc(l.body_title)} ${l.title_mismatch ? '<span class="pill pill-warn">차례표기상이</span>' : ''}</td>
                  <td>${esc(l.genre)} · ${esc(l.subject)} ${esc(l.grade_term)}</td>
                  <td>${l.passage_printed}~${l.worksheet_printed}</td>
                </tr>
              `).join('')}
              <tr style="background:#fffbeb;">
                <td><b>쉬어가기</b></td>
                <td colspan="2">${esc(w.break_page.activity_title)}</td>
                <td>${w.break_page.printed_page_number}</td>
              </tr>
            </tbody>
          </table>
        </div>
      `).join('')}
    </div>
  `;
}

function renderLessons(el) {
  const lessons = Object.values(STATE.master.lessons);
  el.innerHTML = `
    <div class="filter-bar">
      <select id="lessonWeek"><option value="ALL">전체 주차</option><option value="1">1주</option><option value="2">2주</option><option value="3">3주</option><option value="4">4주</option></select>
      <select id="lessonGenre"><option value="ALL">전체 장르</option>${[...new Set(lessons.map(l=>l.genre))].map(g=>`<option value="${esc(g)}">${esc(g)}</option>`).join('')}</select>
      <input id="lessonSearch" class="input" placeholder="제목·어휘·본문 검색..." />
    </div>
    <div class="grid grid-2">
      <div class="card" style="max-height:700px;overflow-y:auto;">
        <table class="data-table">
          <thead><tr><th>ID</th><th>제목</th><th>장르/교과</th><th>문단</th><th>도식</th></tr></thead>
          <tbody id="lessonTbody"></tbody>
        </table>
      </div>
      <div class="card" id="lessonDetail" style="max-height:700px;overflow-y:auto;"></div>
    </div>
  `;
  const showDetail = (lid) => {
    STATE.selectedLessonId = lid;
    const l = STATE.master.lessons[lid];
    const a = STATE.master.answer_key.lesson_answers[lid];
    document.getElementById('lessonDetail').innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
        <h2>${esc(lid)} · ${esc(l.title.body_title)}</h2>
        <span class="pill pill-blue">${esc(l.genre)} | ${esc(l.subject)} ${esc(l.grade_term)}</span>
      </div>
      <div style="font-size:12px;color:var(--muted);margin-bottom:10px;">
        지문 ${l.pages.passage}쪽 (PDF ${l.pages.passage_pdf}) · 노트 ${l.pages.worksheet}쪽 (PDF ${l.pages.worksheet_pdf}) · 도식: <b>${esc(l.learning_data.summary_organizer.type)}</b>
      </div>
      <h3>지문 본문 (${l.passage_structure.paragraph_count}문단)</h3>
      <div style="background:#f8fafc;padding:10px 12px;border-radius:8px;font-size:12.5px;margin-bottom:12px;">
        ${l.passage_structure.paragraphs.map(p => `<p style="margin-bottom:6px;"><span class="live-pill">${esc(p.label)}</span> ${esc(p.verified_text)}</p>`).join('')}
      </div>
      <h3>낱말 풀이 (${l.passage_structure.glossary_slots.length}개)</h3>
      <ul style="padding-left:18px;font-size:12.5px;margin-bottom:12px;">
        ${l.passage_structure.glossary_slots.map(g => `<li><b>${esc(g.term)}</b>: ${esc(g.definition)}</li>`).join('')}
      </ul>
      <h3>한 문장 정리하기 정답</h3>
      <div style="background:var(--yellow-soft);padding:10px 12px;border-radius:8px;font-size:12.5px;margin-bottom:12px;">
        ${esc(l.learning_data.one_sentence_summary.answer || a.one_sentence_answer.full_sentence)}
      </div>
      <div style="display:flex;gap:8px;">
        <button class="btn btn-sm btn-primary" onclick="STATE.selectedLessonId='${lid}';switchView('preview')">Live Preview로 보기</button>
        <a class="btn btn-sm" href="source/lessons/${lid}.json" download>${lid}.json 다운로드</a>
      </div>
    `;
  };
  const drawList = () => {
    const w = document.getElementById('lessonWeek').value;
    const g = document.getElementById('lessonGenre').value;
    const q = document.getElementById('lessonSearch').value.trim();
    const list = lessons.filter(l =>
      (w === 'ALL' || String(l.week) === w) &&
      (g === 'ALL' || l.genre === g) &&
      (!q || JSON.stringify(l).includes(q))
    );
    document.getElementById('lessonTbody').innerHTML = list.map(l => `
      <tr style="cursor:pointer;" onclick="window._pickLesson('${l.lesson_id}')">
        <td><b>${l.lesson_id}</b></td>
        <td>${esc(l.title.body_title)}</td>
        <td>${esc(l.genre)} · ${esc(l.subject)}</td>
        <td>${l.passage_structure.paragraph_count}</td>
        <td><code>${esc(l.learning_data.summary_organizer.type)}</code></td>
      </tr>
    `).join('');
  };
  window._pickLesson = showDetail;
  ['lessonWeek','lessonGenre','lessonSearch'].forEach(id => document.getElementById(id).addEventListener('input', drawList));
  drawList();
  showDetail(STATE.selectedLessonId);
}

function renderBlueprint(el) {
  const tpls = STATE.master.architecture.page_templates.templates;
  const renderBbox = (pObj, imgUrl) => `
    <div class="bbox-stage">
      <img src="${imgUrl}" />
      ${pObj.layout.blocks.map(b => `
        <div class="bbox-rect" style="left:${b.bbox.x*100}%;top:${b.bbox.y*100}%;width:${b.bbox.width*100}%;height:${b.bbox.height*100}%;">
          <div class="bbox-label">${esc(b.block_id)} (${b.reading_order})</div>
        </div>
      `).join('')}
    </div>
  `;
  el.innerHTML = `
    <div class="grid grid-2" style="margin-bottom:18px;">
      <div class="card"><h2>46쪽(READING_PASSAGE) 정규화 좌표 오버레이</h2>${renderBbox(STATE.page006, 'assets/web_page_previews/page_pdf_006.jpg')}</div>
      <div class="card"><h2>47쪽(NOTE_SUMMARY_WORKSHEET) 정규화 좌표 오버레이</h2>${renderBbox(STATE.page007, 'assets/web_page_previews/page_pdf_007.jpg')}</div>
    </div>
    <div class="card">
      <h2>페이지 템플릿 12종 명세</h2>
      <table class="data-table">
        <thead><tr><th>Template ID</th><th>Page Type</th><th>설명</th><th>필수 컴포넌트</th></tr></thead>
        <tbody>
          ${tpls.map(t => `
            <tr>
              <td><code>${esc(t.template_id)}</code></td>
              <td><span class="pill pill-blue">${esc(t.page_type)}</span></td>
              <td>${esc(t.description)}</td>
              <td style="font-size:11.5px;">${t.required_components.map(c=>`<code>${c}</code>`).join(', ')}</td>
            </tr>
          `).join('')}
        </tbody>
      </table>
    </div>
  `;
}

function renderComponents(el) {
  const comps = STATE.master.architecture.component_library.components;
  el.innerHTML = `
    <div class="card" style="margin-bottom:16px;">
      <h2>핵심 컴포넌트 라이브 스페시멘</h2>
      <div style="display:flex;flex-wrap:wrap;gap:14px;align-items:center;padding:8px 0;">
        <span style="background:#6E9CD0;color:#fff;padding:6px 14px;font-weight:800;border-radius:4px;">1일차 실전</span>
        <span style="background:#8EB2E5;color:#fff;padding:3px 12px;border-radius:999px;font-size:12px;font-weight:700;">설명문 | 과학 4-1</span>
        <span class="live-pill">1문단</span>
        <span style="background:#BDE4F7;color:#2B5E86;border-left:5px solid #74B4DF;padding:4px 12px;font-weight:800;font-size:12.5px;">중심 내용 찾기</span>
        <span>음절 칸: <span class="live-syl"></span><span class="live-syl"></span><span class="live-syl"></span></span>
        <span style="background:#C2AE87;color:#fff;padding:3px 10px;border-radius:999px;font-size:11.5px;font-weight:700;">낱말 풀이</span>
        <span style="background:#ED874E;color:#fff;padding:4px 12px;border-radius:4px;font-weight:800;font-size:12.5px;">정답과 해설</span>
      </div>
    </div>
    <div class="card">
      <h2>컴포넌트 라이브러리 (총 ${comps.length}종)</h2>
      <table class="data-table">
        <thead><tr><th>Component ID</th><th>Type</th><th>필수</th><th>허용 페이지 유형</th><th>Style ID</th></tr></thead>
        <tbody>
          ${comps.map(c => `
            <tr>
              <td><code>${esc(c.component_id)}</code></td>
              <td>${esc(c.component_type)}</td>
              <td>${c.required ? '<span class="pill-pass">필수</span>' : '<span class="pill pill-warn">선택</span>'}</td>
              <td style="font-size:11.5px;">${c.allowed_page_types.join(', ')}</td>
              <td><code>${esc(c.style_id)}</code></td>
            </tr>
          `).join('')}
        </tbody>
      </table>
    </div>
  `;
}

function renderDesign(el) {
  const colors = STATE.master.design.colors.tokens;
  const typo = STATE.master.design.typography.roles;
  el.innerHTML = `
    <div class="card" style="margin-bottom:16px;">
      <h2>색상 토큰 (150 DPI 스캔 샘플링 + 보정 HEX — 클릭 시 복사)</h2>
      <div class="swatch-grid">
        ${Object.entries(colors).map(([k, v]) => `
          <div class="swatch-card" onclick="navigator.clipboard.writeText('${v.normalized_hex}');alert('복사됨: ${v.normalized_hex}')">
            <div class="swatch-color" style="background:${v.normalized_hex};"></div>
            <div class="swatch-info">
              <div><b>${esc(k)}</b></div>
              <div><code>${v.normalized_hex}</code> (원본 ${v.sampled_hex})</div>
              <div style="color:var(--muted);margin-top:2px;">${esc(v.usage)}</div>
            </div>
          </div>
        `).join('')}
      </div>
    </div>
    <div class="card">
      <h2>타이포그래피 역할 명세</h2>
      <table class="data-table">
        <thead><tr><th>역할 토큰</th><th>크기(pt)</th><th>굵기</th><th>행간</th><th>용도</th></tr></thead>
        <tbody>
          ${Object.entries(typo).map(([k, v]) => `
            <tr><td><code>${esc(k)}</code></td><td>${v.size_pt}pt</td><td>${v.weight}</td><td>${v.line_height}</td><td>${esc(v.usage)}</td></tr>
          `).join('')}
        </tbody>
      </table>
    </div>
  `;
}

function renderOriginalJson(el) {
  const lessons = STATE.master.lessons;
  el.innerHTML = `
    <div class="filter-bar">
      <select id="jsonTarget">
        <option value="MASTER_SUMMARY">통합 마스터 요약</option>
        ${Object.keys(lessons).map(id => `<option value="${id}">${id} — ${esc(lessons[id].title.body_title)}</option>`).join('')}
        <option value="W01_break">W01_break — 쉬어가기 1주</option>
        <option value="W02_break">W02_break — 쉬어가기 2주</option>
        <option value="W03_break">W03_break — 쉬어가기 3주</option>
        <option value="W04_break">W04_break — 쉬어가기 4주</option>
      </select>
      <input id="jsonSearch" class="input" placeholder="전체 20개 레슨 원문 키워드 검색..." />
      <button class="btn btn-sm" id="btnCopyJson">JSON 복사</button>
    </div>
    <div id="jsonSearchHits" style="margin-bottom:12px;"></div>
    <pre class="json-view" id="jsonPre"></pre>
  `;
  const render = () => {
    const k = document.getElementById('jsonTarget').value;
    let obj;
    if (k === 'MASTER_SUMMARY') obj = { book_id: STATE.master.book_id, validation_summary: STATE.master.validation_summary, manifest: STATE.master.manifest };
    else if (k.endsWith('_break')) obj = STATE.master.weekly_breaks[k.split('_')[0]];
    else obj = lessons[k];
    document.getElementById('jsonPre').textContent = JSON.stringify(obj, null, 2);
  };
  document.getElementById('jsonTarget').addEventListener('change', render);
  document.getElementById('btnCopyJson').addEventListener('click', () => {
    navigator.clipboard.writeText(document.getElementById('jsonPre').textContent);
    alert('JSON이 클립보드에 복사되었습니다.');
  });
  document.getElementById('jsonSearch').addEventListener('input', (e) => {
    const q = e.target.value.trim();
    const box = document.getElementById('jsonSearchHits');
    if (!q) { box.innerHTML = ''; return; }
    const hits = Object.values(lessons).filter(l => JSON.stringify(l).includes(q));
    box.innerHTML = `<div class="card"><b>"${esc(q)}" 검색 결과 (${hits.length}건):</b> ${hits.map(h => `<button class="btn btn-sm" style="margin:3px;" onclick="document.getElementById('jsonTarget').value='${h.lesson_id}';document.getElementById('jsonTarget').dispatchEvent(new Event('change'))">${h.lesson_id} ${esc(h.title.body_title)}</button>`).join('')}</div>`;
  });
  render();
}

function renderAnswers(el) {
  const ans = Object.values(STATE.master.answer_key.lesson_answers);
  const brks = STATE.master.weekly_breaks;
  el.innerHTML = `
    <div class="card" style="margin-bottom:16px;">
      <h2>주차별 쉬어가기 정답 (4종)</h2>
      <div class="grid grid-2">
        ${Object.entries(brks).map(([wk, b]) => `
          <div style="background:#fffbeb;border:1px solid #fde68a;border-radius:8px;padding:12px;">
            <h3>${wk} · ${esc(b.activity_title)} (${b.printed_page_number || ''}쪽)</h3>
            <div style="font-size:12px;color:#555;">${esc(b.instructions || b.instruction || '')}</div>
          </div>
        `).join('')}
      </div>
    </div>
    <div class="grid grid-2">
      ${ans.map(a => `
        <div class="card">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
            <h3><span class="pill pill-blue">${a.lesson_id}</span> ${esc(a.passage_title)}</h3>
            <span style="font-size:11.5px;color:var(--muted);">해설 ${a.source_answer_printed_page}쪽</span>
          </div>
          <div style="background:var(--yellow-soft);padding:8px 10px;border-radius:6px;font-size:12.5px;margin-bottom:8px;">
            <b>한 문장 정리:</b> ${esc(a.one_sentence_answer.full_sentence)}
          </div>
          <div style="font-size:12px;color:#475569;">
            ${typeof a.help_text === 'object' && a.help_text ? Object.entries(a.help_text).map(([k,v])=>`<div style="margin-bottom:4px;"><b>• ${esc(k)}:</b> ${esc(v)}</div>`).join('') : esc(a.help_text)}
          </div>
        </div>
      `).join('')}
    </div>
  `;
}

function renderGeneration(el) {
  el.innerHTML = `
    <div class="card" style="margin-bottom:16px;">
      <h2>신규 콘텐츠 슬롯 편집 및 실시간 정합성 검증 (원본 <code>source/</code>와 완전 분리)</h2>
      <p style="font-size:13px;color:var(--muted);margin-bottom:12px;">
        아래 JSON은 Phase 7 검증용 신규 지문(<code>generated/lessons/GEN_W01D01_desert.json</code>)입니다. 내용을 수정하고 <b>검증 및 Live Preview 반영</b>을 누르면 음절 칸 수·문단 수 정합성을 즉시 검사하고 고정 템플릿 미리보기에 반영합니다.
      </p>
      <textarea id="genEditor" style="width:100%;height:380px;font-family:Consolas,monospace;font-size:12px;">${esc(JSON.stringify(STATE.genLesson, null, 2))}</textarea>
      <div style="margin-top:10px;display:flex;gap:8px;align-items:center;">
        <button class="btn btn-primary" id="btnApplyGen">검증 및 Live Preview 반영</button>
        <a class="btn" href="generated/pages/GEN_W01D01_desert.pdf" target="_blank">신규 교체 테스트 PDF 열기</a>
        <span id="genMsg" style="font-size:12.5px;font-weight:700;"></span>
      </div>
    </div>
  `;
  document.getElementById('btnApplyGen').addEventListener('click', () => {
    try {
      const parsed = JSON.parse(document.getElementById('genEditor').value);
      const pCount = parsed.passage_structure.paragraph_count;
      if (parsed.passage_structure.paragraphs.length !== pCount) throw new Error('paragraph_count와 paragraphs 길이가 다릅니다.');
      if (parsed.learning_data.paragraph_analysis.length !== pCount) throw new Error('문단 수와 중심 내용 찾기 표 행 수가 다릅니다.');
      for (const seg of (parsed.learning_data.one_sentence_summary.segments || [])) {
        if (seg.type === 'syllable_blank' && seg.answer.replace(/\s/g,'').length !== seg.syllable_count) {
          throw new Error(`한 문장 정리 빈칸 음절 수 불일치: "${seg.answer}" vs ${seg.syllable_count}칸`);
        }
      }
      STATE.genLesson = parsed;
      document.getElementById('genMsg').style.color = '#166534';
      document.getElementById('genMsg').textContent = 'PASS — 정합성 검증 통과! Live Preview에 반영되었습니다.';
    } catch (err) {
      document.getElementById('genMsg').style.color = '#b91c1c';
      document.getElementById('genMsg').textContent = 'FAIL — ' + err.message;
    }
  });
}

function renderPreview(el) {
  const lessons = STATE.master.lessons;
  el.innerHTML = `
    <div class="filter-bar">
      <select id="prevSelect">
        <option value="GEN">★ 신규 교체 테스트 — ${esc(STATE.genLesson.title.body_title)}</option>
        ${Object.keys(lessons).map(id => `<option value="${id}" ${id===STATE.selectedLessonId?'selected':''}>${id} — ${esc(lessons[id].title.body_title)}</option>`).join('')}
      </select>
      <a class="btn btn-sm" href="reports/compare_p046.png" target="_blank">46쪽 정밀 비교 PNG</a>
      <a class="btn btn-sm" href="reports/compare_p047.png" target="_blank">47쪽 정밀 비교 PNG</a>
      <a class="btn btn-sm btn-primary" href="reports/repro_complete_showcase.pdf" target="_blank">전 9종 템플릿 쇼케이스 PDF (14p)</a>
      <a class="btn btn-sm" href="reports/repro_week01_sample.pdf" target="_blank">1주차 13p 재현 PDF</a>
    </div>
    <div id="prevStage" class="preview-split"></div>
  `;
  const draw = () => {
    const val = document.getElementById('prevSelect').value;
    const isGen = val === 'GEN';
    const l = isGen ? STATE.genLesson : lessons[val];
    const origPdfIdx = isGen ? 6 : l.pages.passage_pdf;
    document.getElementById('prevStage').innerHTML = `
      <div class="sheet-wrap">
        <div style="font-size:12px;font-weight:700;margin-bottom:8px;">원본 스캔 참조 (${isGen ? '46쪽 기준 템플릿' : l.pages.passage + '쪽 / PDF ' + origPdfIdx})</div>
        <img class="sheet-img" src="assets/web_page_previews/page_pdf_${String(origPdfIdx).padStart(3,'0')}.jpg" />
      </div>
      <div class="sheet-wrap">
        <div style="font-size:12px;font-weight:700;margin-bottom:8px;">고정 템플릿 라이브 렌더링 (${isGen ? '신규 콘텐츠 슬롯' : l.lesson_id})</div>
        <div class="live-sheet">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
            <span style="background:#6E9CD0;color:#fff;padding:4px 10px;font-weight:800;border-radius:4px;">${l.day}일차 실전</span>
            <span style="background:#8EB2E5;color:#fff;padding:2px 10px;border-radius:999px;font-size:10.5px;font-weight:700;">${esc(l.genre)} | ${esc(l.subject)} ${esc(l.grade_term)}</span>
          </div>
          <h2 style="text-align:center;font-size:16px;margin-bottom:12px;">${esc(l.title.body_title)}</h2>
          ${l.passage_structure.paragraphs.map(p => `<p style="margin-bottom:8px;line-height:1.8;"><span class="live-pill">${esc(p.label)}</span> ${esc(p.verified_text)}</p>`).join('')}
          <div style="margin-top:12px;background:#FCFBF2;padding:8px 10px;border-radius:6px;font-size:10.5px;">
            <div style="font-weight:800;color:#B34B3B;margin-bottom:3px;">낱말 풀이</div>
            ${l.passage_structure.glossary_slots.map(g => `<div><b>${esc(g.term)}</b> ${esc(g.definition)}</div>`).join('')}
          </div>
          <hr style="margin:14px 0;border:none;border-top:1px dashed #cbd5e1;" />
          <div style="background:#FDF1CE;padding:9px 11px;border-radius:6px;font-size:11.5px;">
            <div style="font-weight:800;color:#2B5E86;margin-bottom:4px;">한 문장 정리하기</div>
            ${l.learning_data.one_sentence_summary.segments
              ? l.learning_data.one_sentence_summary.segments.map(s => s.type==='syllable_blank' ? '<span class="live-syl"></span>'.repeat(s.syllable_count) : esc(s.value)).join('')
              : esc(l.learning_data.one_sentence_summary.prefix || '') + ' ______________________'}
          </div>
        </div>
      </div>
    `;
  };
  document.getElementById('prevSelect').addEventListener('change', draw);
  draw();
}

function renderValidation(el) {
  const v = STATE.validation;
  el.innerHTML = `
    <div class="grid grid-4" style="margin-bottom:16px;">
      <div class="card"><div class="kpi-num" style="color:#166534;">${v.schema_pass}</div><div class="kpi-label">JSON Schema PASS</div></div>
      <div class="card"><div class="kpi-num" style="color:${v.schema_fail?'#b91c1c':'#166534'};">${v.schema_fail}</div><div class="kpi-label">JSON Schema FAIL</div></div>
      <div class="card"><div class="kpi-num">${v.total_pdf_pages}/71</div><div class="kpi-label">PDF 페이지 커버리지</div></div>
      <div class="card"><div class="kpi-num">${v.total_lessons}/20</div><div class="kpi-label">실전 레슨 검증 완료</div></div>
    </div>
    <div class="card">
      <h2>20개 학습 단위 정합성 검증표</h2>
      <table class="data-table">
        <thead><tr><th>Lesson ID</th><th>지문 제목</th><th>장르/교과</th><th>문단</th><th>낱말</th><th>도식 유형</th><th>표 일치</th><th>정답 연결</th></tr></thead>
        <tbody>
          ${v.lesson_checks.map(c => `
            <tr>
              <td><b>${c.lesson_id}</b></td>
              <td>${esc(c.title)} ${c.title_mismatch ? '<span class="pill pill-warn">차례상이</span>' : ''}</td>
              <td>${esc(c.genre)} · ${esc(c.subject)}</td>
              <td>${c.paragraph_count}</td>
              <td>${c.glossary_count}</td>
              <td><code>${esc(c.organizer_type)}</code></td>
              <td><span class="pill-pass">${c.paragraph_table_match ? 'PASS' : 'FAIL'}</span></td>
              <td><span class="pill-pass">${c.answer_linked ? 'PASS' : 'FAIL'}</span></td>
            </tr>
          `).join('')}
        </tbody>
      </table>
    </div>
  `;
}

function renderExport(el) {
  const files = [
    ['통합 원문 마스터 JSON (71p + 20레슨 + 정답 + 디자인)', 'source/original_textbook_master.json'],
    ['정답과 해설 통합 JSON', 'source/answer_key/answer_master.json'],
    ['71페이지 매핑 JSON', 'source/page_map.json'],
    ['원본 범위 명세 JSON', 'source/source_manifest.json'],
    ['4주 × 5일 학습 구조 JSON', 'architecture/week_structure.json'],
    ['페이지 템플릿 12종 JSON', 'architecture/page_templates.json'],
    ['컴포넌트 라이브러리 23종 JSON', 'architecture/component_library.json'],
    ['색상 토큰 JSON', 'design/colors.json'],
    ['타이포그래피 역할 JSON', 'design/typography.json'],
    ['페이지 기하 JSON', 'design/page_geometry.json'],
    ['스캔 주석 레이어 JSON', 'annotations/scan_annotations.json'],
    ['전수 검증 보고서 JSON', 'reports/validation_report.json'],
    ['원본 판본 분석 블루프린트 명세서 전문', 'TEXTBOOK_BLUEPRINT_SPEC.md'],
    ['AI 마스터 레퍼런스 문서', 'AI_MASTER_REFERENCE.md'],
    ['외부 AI 원샷 재현 프롬프트', 'AI_ONESHOT_PROMPT.md'],
    ['레퍼런스 — 책 전체 구조 (BOOK_ARCHITECTURE)', 'BOOK_ARCHITECTURE.md'],
    ['레퍼런스 — 페이지 명세 (PAGE_SPECIFICATIONS)', 'PAGE_SPECIFICATIONS.md'],
    ['레퍼런스 — 컴포넌트 라이브러리 (COMPONENT_LIBRARY)', 'COMPONENT_LIBRARY.md'],
    ['레퍼런스 — 디자인 가이드라인 (DESIGN_GUIDELINES)', 'DESIGN_GUIDELINES.md'],
    ['레퍼런스 — 콘텐츠 생성 규칙 (CONTENT_GENERATION)', 'CONTENT_GENERATION.md'],
    ['레퍼런스 — 검증 규칙 (VALIDATION_RULES)', 'VALIDATION_RULES.md'],
    ['전 9종 페이지·도식별 SVG 통합 쇼케이스 PDF (14p)', 'reports/repro_complete_showcase.pdf'],
    ['46~47쪽 원본 재현 PDF', 'reports/repro_W01D01.pdf'],
    ['1주차 13페이지 통합 재현 PDF', 'reports/repro_week01_sample.pdf'],
    ['신규 콘텐츠 교체 테스트 PDF (사막 동물)', 'generated/pages/GEN_W01D01_desert.pdf'],
    ['28장면-슬롯 1:1 매니페스트 JSON', 'assets/illustrations_manifest.json'],
    ['JSON Schema — Lesson', 'schemas/lesson.schema.json'],
    ['JSON Schema — Page', 'schemas/page.schema.json'],
    ['JSON Schema — Answer', 'schemas/answer.schema.json'],
    ['JSON Schema — Asset', 'schemas/asset.schema.json'],
    ['통합 9종 템플릿 렌더링 엔진 (Python)', 'engine/full_book_renderer.py'],
    ['46~47쪽 정밀 렌더러 & 비교기 (Python)', 'engine/layout_renderer.py'],
    ['스키마·교육 정합성 검증기 (Python)', 'engine/content_validator.py'],
    ['캐릭터 일관성 메타페이지 (본 교재 전용 HTML)', 'character-consistency.html'],
    ['실사 고정 8인 캐릭터 바이블 JSON', 'design/characters.json'],
    ['2×2 삽화 생성 파이프라인(7시트·28장면) JSON', 'design/illustration_pipeline.json'],
    ['2×2 + 14% 워터마크 여백 Pillow 자동 크롭 스크립트', 'engine/crop_2x2_sheets.py'],
    ['Aside Google Flow 6탭 순환·자동 우회 스크립트', 'engine/aside_flow_6tab_pipeline.js'],
  ];
  el.innerHTML = `
    <div class="card">
      <h2>전체 재현 리소스 다운로드 및 AI 직접 참조 URL</h2>
      <p style="font-size:13px;color:var(--muted);margin-bottom:14px;">
        외부 AI 에이전트는 아래 파일 URL(특히 <code>AI_MASTER_REFERENCE.md</code>와 <code>source/original_textbook_master.json</code>)만 읽어도 원본 PDF 없이 동일 규격의 신규 교재를 생성할 수 있습니다.
      </p>
      <table class="data-table">
        <thead><tr><th>리소스 설명</th><th>경로</th><th>작업</th></tr></thead>
        <tbody>
          ${files.map(([label, path]) => `
            <tr>
              <td><b>${esc(label)}</b></td>
              <td><code>${esc(path)}</code></td>
              <td>
                <a class="btn btn-sm" href="${path}" target="_blank">열기</a>
                <a class="btn btn-sm btn-primary" href="${path}" download>다운로드</a>
              </td>
            </tr>
          `).join('')}
        </tbody>
      </table>
    </div>
  `;
}

function build2x2SheetPrompt(sheet) {
  const charMap = Object.fromEntries(STATE.characters.characters.map(c => [c.character_id, `${c.name_en} (${c.prompt_token})`]));
  const expand = (txt) => txt.replace(/CHAR_[A-Z]+/g, m => charMap[m] || m);
  const spec = STATE.pipeline.canvas_spec;
  const pText = sheet.panels.map(p => `Panel ${p.panel} (${p.scene_id}, ${p.source_ref}): ${expand(p.prompt)}`).join('\n');
  return `16:9 widescreen image (${spec.resolution_px}). Place a clean 2x2 grid of 4 distinct scenes strictly inside the LEFT ${spec.active_grid_width_pct}% of the canvas separated by thin crisp pure white (#FFFFFF) gutters, and leave the RIGHT ${spec.right_watermark_margin_pct}% of the canvas as a completely blank pure white (#FFFFFF) vertical margin for watermark isolation.\nStyle Lock: ${spec.style_lock}\n${pText}`;
}

function renderVisualPipeline(el) {
  const chars = STATE.characters.characters;
  const pipe = STATE.pipeline;
  window._copySheetPrompt = (sid) => {
    const sh = pipe.sheets.find(s => s.sheet_id === sid);
    navigator.clipboard.writeText(build2x2SheetPrompt(sh));
    alert(`${sid} (2×2 + 우측 14% 여백) 영문 프롬프트가 복사되었습니다.`);
  };
  el.innerHTML = `
    <div class="grid grid-3" style="margin-bottom:16px;">
      <div class="card" style="border-color:#2563eb;background:#eff6ff;">
        <h3>본 교재 캐릭터 일관성 메타페이지</h3>
        <p style="font-size:12.5px;color:#334155;margin-bottom:10px;">실사 35mm 고정 8인 캐스트 · 16:9 단독 턴어라운드 시트 · cm 키 비교 라인업</p>
        <a class="btn btn-sm btn-primary" href="character-consistency.html">캐릭터 일관성 페이지 열기 ↗</a>
      </div>
      <div class="card">
        <h3>상위 메타: 캐릭터 일관성 (실사 고정)</h3>
        <p style="font-size:12.5px;color:var(--muted);margin-bottom:10px;">5단계 제작 파이프라인 · 단독 16:9 시트 · 키 비교 라인업 기준 규격</p>
        <a class="btn btn-sm" href="https://kingspledu.github.io/character-consistency-meta/" target="_blank">character-consistency-meta ↗</a>
      </div>
      <div class="card">
        <h3>상위 메타: 삽화 생성 파이프라인</h3>
        <p style="font-size:12.5px;color:var(--muted);margin-bottom:10px;">2×2 시트 + 우측 14% 순백 워터마크 여백 · Pillow 4분할 자동 크롭</p>
        <a class="btn btn-sm" href="https://kingspledu.github.io/reading-illustration-pipeline-meta/" target="_blank">reading-illustration-pipeline-meta ↗</a>
      </div>
    </div>

    <div class="card" style="margin-bottom:16px;">
      <h2>전체 8인 키 비교 라인업 (실사 35mm 스튜디오 생성 완료)</h2>
      <a href="character-consistency.html"><img src="assets/characters/HEIGHT_LINEUP_8.jpg" style="width:100%;border-radius:8px;border:1px solid var(--border);margin-bottom:12px;" alt="8인 키 비교 라인업" /></a>
      <table class="data-table">
        <thead><tr><th>ID</th><th>이름 / 역할</th><th>연령</th><th>신장</th><th>시트 상태</th></tr></thead>
        <tbody>
          ${chars.map(c => `
            <tr>
              <td><code>${esc(c.character_id)}</code></td>
              <td><b>${esc(c.name_ko)}</b><div style="font-size:11.5px;color:var(--muted);">${esc(c.role)}</div></td>
              <td>${esc(c.age)}</td>
              <td><span class="pill pill-blue">${c.height_cm}cm</span></td>
              <td>${c.sheet_status==='generated' ? '<span class="pill-pass">16:9 시트 완료</span>' : '<span class="pill pill-warn">라인업 프리뷰</span>'}</td>
            </tr>
          `).join('')}
        </tbody>
      </table>
    </div>

    <div class="card" style="margin-bottom:16px;">
      <h2>자동 4분할 크롭 완료된 실사 삽화 (28/28장면 100% 완료 · Aside Google Flow 6탭 순환 + 2×2 우측 14% 워터마크 격리)</h2>
      <p style="font-size:12.5px;color:var(--muted);margin-bottom:10px;">
        Aside에 열려 있는 Google Flow 6개 탭을 순환(1→2→…→6)하며 16:9 캔버스 좌측 86%(2×2) + 우측 14% 순백(#FFFFFF) 여백으로 생성하고, 제한 발생 시 10분 쿨다운 후 다음 정상 탭으로 자동 우회했습니다. 생성 완료 후 <code>engine/crop_2x2_sheets.py</code>로 우측 워터마크 여백을 자동 절단해 워터마크 침범 0%의 28장면으로 정제했습니다.
      </p>
      <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:10px;">
        ${Array.from({length:28}, (_,i) => 'S' + String(i+1).padStart(3,'0')).map(sid => `
          <a href="assets/illustrations/${sid}.png" target="_blank" style="text-decoration:none;color:inherit;border:1px solid var(--border);border-radius:7px;overflow:hidden;background:#fff;">
            <img loading="lazy" src="assets/illustrations/${sid}.png" style="width:100%;aspect-ratio:16/10;object-fit:cover;display:block;" alt="${sid}" />
            <div style="padding:5px 8px;font-size:11px;font-weight:700;">${sid}.png</div>
          </a>
        `).join('')}
      </div>
    </div>

    <div class="card">
      <h2>2×2 + 우측 14% 워터마크 격리 삽화 시트 배치 (총 ${pipe.sheets.length}시트 · 28장면)</h2>
      <p style="font-size:12.5px;color:var(--muted);margin-bottom:12px;">
        각 시트의 프롬프트 복사 버튼을 누르면 <code>CHAR_*</code> 토큰이 실사 고정 영문 외형·의상·신장 토큰으로 자동 치환되어 16:9 2×2(좌 86% + 우 14% 순백 여백) 프롬프트로 복사됩니다. 생성 후 <code>engine/crop_2x2_sheets.py</code>로 4분할 크롭합니다.
      </p>
      <div class="grid grid-2">
        ${pipe.sheets.map(sh => `
          <div style="border:1px solid var(--border);border-radius:8px;padding:14px;background:#f8fafc;">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
              <div><b>${esc(sh.sheet_id)}</b> · ${esc(sh.category)}</div>
              <button class="btn btn-sm btn-primary" onclick="window._copySheetPrompt('${sh.sheet_id}')">2×2 프롬프트 복사</button>
            </div>
            <ul style="padding-left:18px;font-size:12px;color:#334155;">
              ${sh.panels.map(p => `<li style="margin-bottom:4px;"><b>P${p.panel} [${p.scene_id}]</b> (${esc(p.source_ref)}): ${esc(p.prompt)}</li>`).join('')}
            </ul>
          </div>
        `).join('')}
      </div>
    </div>
  `;
}

init();
