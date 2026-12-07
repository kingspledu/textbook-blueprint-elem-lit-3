/**
 * Aside Google Flow 6-Tab Round-Robin & Auto-Bypass Pipeline
 * Reference:
 *  - https://kingspledu.github.io/character-consistency-meta/
 *  - https://kingspledu.github.io/reading-illustration-pipeline-meta/
 *
 * Designed for execution inside Aside Browser MCP (`aside:repl`).
 * - Rotates across 6 open Google Flow tabs (1 -> 2 -> 3 -> 4 -> 5 -> 6)
 * - Random jitter 2.5~4.2s between dispatches
 * - Monitors ONLY top tile `[role="group"]` (index 0) to prevent virtual-scroll false positives
 * - On Rate Limit / Failure, puts that tab on 10-minute cooldown and immediately retries on the next healthy tab
 */

async function sendFlowPrompt(p, promptText) {
  const tb = p.locator('div[role="textbox"][contenteditable="true"]').first();
  await tb.click();
  await p.keyboard.press('Control+A');
  await p.keyboard.press('Backspace');
  await tb.fill(promptText);
  await sleep(600);
  const startBtn = p.locator('button[aria-label="Start generation"], button[aria-label="생성 시작"]').first();
  await startBtn.click();
}

async function getTopTileInfo(p) {
  return await p.evaluate(() => {
    const g = document.querySelector('[role="group"]');
    if (!g) return { imgSrc: null, failed: false };
    const img = g.querySelector('img');
    const txt = g.innerText || '';
    return {
      imgSrc: (img && img.naturalWidth > 200) ? img.src : null,
      failed: /Failed|실패|unusual activity|limit/i.test(txt),
    };
  });
}

async function runFlow6TabWave(jobs, flowPages, outDir) {
  const tabCooldownUntil = flowPages.map(() => 0);
  const active = [];
  let rrCursor = 0;

  for (const job of jobs) {
    let chosen = -1;
    const now = Date.now();
    for (let k = 0; k < flowPages.length; k++) {
      const cand = (rrCursor + k) % flowPages.length;
      if (tabCooldownUntil[cand] <= now && !active.some(a => a.tabIdx === cand)) {
        chosen = cand;
        rrCursor = (cand + 1) % flowPages.length;
        break;
      }
    }
    if (chosen === -1) continue;
    const p = flowPages[chosen];
    const before = await getTopTileInfo(p);
    await sendFlowPrompt(p, job.prompt);
    active.push({ job, tabIdx: chosen, beforeSrc: before.imgSrc, startedAt: Date.now() });
    await sleep(2500 + Math.floor(Math.random() * 1700));
  }

  const results = [];
  const deadline = Date.now() + 95000;
  const pending = new Set(active.map((_, i) => i));

  while (pending.size > 0 && Date.now() < deadline) {
    await sleep(3000);
    for (const idx of [...pending]) {
      const item = active[idx];
      const info = await getTopTileInfo(flowPages[item.tabIdx]);
      if (info.failed) {
        tabCooldownUntil[item.tabIdx] = Date.now() + 10 * 60 * 1000;
        results.push({ id: item.job.id, status: 'RATE_LIMITED_COOLDOWN', tabIdx: item.tabIdx });
        pending.delete(idx);
      } else if (info.imgSrc && info.imgSrc !== item.beforeSrc) {
        const res = await fetch(info.imgSrc);
        const buf = Buffer.from(await res.arrayBuffer());
        const outPath = path.join(outDir, `${item.job.id}.png`);
        await fs.writeFile(outPath, buf);
        results.push({ id: item.job.id, status: 'SAVED', path: outPath, tabIdx: item.tabIdx });
        pending.delete(idx);
      }
    }
  }
  return results;
}
