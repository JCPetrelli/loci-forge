// Plays a whole 5-item run headlessly: setup, encode x5, break (skipped),
// recall x5 (answers correctly except locus 2), results. Saves screenshots.
import { join } from 'node:path';

export default async function (page, palace, out) {
  const shot = (name) => page.screenshot({ path: join(out, `${palace}-play-${name}.png`) });
  const view = () => page.evaluate(() => window.loci.play.view);
  const waitView = (v) => page.waitForFunction((x) => window.loci.play.view === x, v, { timeout: 20000 });
  await page.evaluate((p) => localStorage.removeItem(`loci-forge.play.${p}`), palace);
  await page.evaluate(() => { window.loci.post.forced = true; });
  await page.click('button[data-mode="play"]');
  // First time: the three explainer cards, then setup.
  await waitView('explainer');
  for (let k = 0; k < 3; k++) {
    await page.waitForTimeout(1800);
    await shot(`explainer-${k + 1}`);
    await page.keyboard.press('Space');
  }
  await waitView('setup');
  await page.waitForTimeout(400);
  await shot('setup');
  await page.click('[data-act="start"]');
  for (let i = 0; i < 5; i++) {
    await waitView('encode');
    if (i === 0) { await page.waitForTimeout(600); await shot('encode'); }
    await page.keyboard.press('Space');
  }
  await waitView('rest');
  await page.waitForTimeout(500);
  // Find two odd letters, and miss once.
  for (let k = 0; k < 2; k++) {
    const at = await page.evaluate(() => window.loci.play.odd.at);
    await page.click(`.odd-cell[data-value="${at}"]`);
  }
  const miss = await page.evaluate(() => (window.loci.play.odd.at + 1) % 16);
  await page.click(`.odd-cell[data-value="${miss}"]`);
  const found = await page.evaluate(() => window.loci.play.odd.found);
  if (found !== 2) throw new Error(`odd-one: found ${found}, expected 2`);
  await shot('rest');
  await page.keyboard.press('Space');
  for (let i = 0; i < 5; i++) {
    await waitView('recall');
    if (i === 3) {
      await page.keyboard.press('Digit0'); // "I don't remember"
      await page.waitForTimeout(300);
      await shot('recall-unknown');
      await page.waitForFunction(() => window.loci.play.view !== 'recall' || window.loci.play.data.answered === undefined, null, { timeout: 8000 });
      continue;
    }
    const pick = await page.evaluate((wrong) => {
      const { play } = window.loci;
      const answer = play.run.item;
      const c = play.data.choices;
      return c.indexOf(wrong ? c.find((x) => x !== answer) : answer) + 1;
    }, i === 1);
    await page.keyboard.press(`Digit${pick}`);
    if (i === 1) { await page.waitForTimeout(300); await shot('recall-wrong'); }
    await page.waitForFunction(() => window.loci.play.view !== 'recall' || window.loci.play.data.answered === undefined, null, { timeout: 8000 });
  }
  await waitView('results');
  const score = await page.evaluate(() => window.loci.play.run.score);
  await page.waitForTimeout(400);
  await shot('results');
  if (score !== 3) throw new Error(`expected 3 of 5, got ${score} (${await view()})`);
  await page.keyboard.press('Escape');
}
