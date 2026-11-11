// Plays a whole 5-item run headlessly: setup, encode x5, break (skipped),
// recall x5 (answers correctly except locus 2), results. Saves screenshots.
import { join } from 'node:path';

export default async function (page, palace, out) {
  const shot = (name) => page.screenshot({ path: join(out, `${palace}-play-${name}.png`) });
  const view = () => page.evaluate(() => window.loci.play.view);
  const waitView = (v) => page.waitForFunction((x) => window.loci.play.view === x, v, { timeout: 20000 });
  await page.click('button[data-mode="play"]');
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
  await shot('rest');
  await page.keyboard.press('Space');
  for (let i = 0; i < 5; i++) {
    await waitView('recall');
    const pick = await page.evaluate((wrong) => {
      const { play } = window.loci;
      const answer = play.run.item;
      const c = play.data.choices;
      return c.indexOf(wrong ? c.find((x) => x !== answer) : answer) + 1;
    }, i === 1);
    await page.keyboard.press(`Digit${pick}`);
    if (i === 1) { await page.waitForTimeout(300); await shot('recall-wrong'); }
    await page.waitForFunction(() => window.loci.play.view !== 'recall' || !window.loci.play.data.answered, null, { timeout: 8000 });
  }
  await waitView('results');
  const score = await page.evaluate(() => window.loci.play.run.score);
  await page.waitForTimeout(400);
  await shot('results');
  if (score !== 4) throw new Error(`expected 4 of 5, got ${score} (${await view()})`);
  await page.keyboard.press('Escape');
}
