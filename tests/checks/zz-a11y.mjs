// Accessibility: axe-core on the title, setup, encode and recall screens.
// Fails on serious or critical violations. Runs last (zz-).
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const AXE = readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');

async function audit(page, where) {
  await page.addScriptTag({ content: AXE });
  const res = await page.evaluate(async () => {
    const r = await window.axe.run(document, { resultTypes: ['violations'] });
    return r.violations.filter((v) => ['serious', 'critical'].includes(v.impact))
      .map((v) => `${v.id} (${v.nodes.length}): ${v.nodes.slice(0, 2).map((n) => n.target.join(' ')).join(' | ')}`);
  });
  return res.map((r) => `[${where}] ${r}`);
}

export default async function (page, palace) {
  if (palace !== 'archive') return;
  const found = [];
  if (await page.evaluate(() => window.loci.play.active)) await page.keyboard.press('Escape');
  await page.evaluate(() => { document.getElementById('overlay').classList.remove('hidden'); window.loci.menuRender(); });
  await page.waitForTimeout(800);
  found.push(...await audit(page, 'title'));
  await page.click('button[data-mode="play"]');
  await page.waitForFunction(() => ['setup', 'explainer'].includes(window.loci.play.view));
  await page.waitForTimeout(600);
  found.push(...await audit(page, 'setup'));
  await page.evaluate(() => window.loci.play.show('setup'));
  await page.click('[data-act="start"]');
  await page.waitForFunction(() => window.loci.play.view === 'encode', null, { timeout: 20000 });
  await page.waitForTimeout(600);
  found.push(...await audit(page, 'encode'));
  const live = await page.evaluate(() => document.getElementById('sr-live')?.textContent ?? '');
  if (!/Place 1/.test(live)) found.push(`[encode] live region says "${live}"`);
  for (let i = 0; i < 5; i++) {
    await page.waitForFunction(() => window.loci.play.view === 'encode', null, { timeout: 20000 });
    await page.keyboard.press('Space');
  }
  await page.waitForFunction(() => window.loci.play.view === 'rest');
  await page.waitForTimeout(500);
  found.push(...await audit(page, 'rest'));
  await page.keyboard.press('Space');
  await page.waitForFunction(() => window.loci.play.view === 'recall', null, { timeout: 20000 });
  await page.waitForTimeout(600);
  found.push(...await audit(page, 'recall'));
  await page.keyboard.press('Escape');
  if (found.length) throw new Error(`\n    ${found.join('\n    ')}`);
}
