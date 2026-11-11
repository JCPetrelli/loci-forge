// Stats maths on a fixed history, then the stats view renders after the
// earlier checks' runs (bars for every locus).
import { join } from 'node:path';

export default async function (page, palace, out) {
  const s = await page.evaluate(async () => {
    const { stats } = await import('/src/game/stats.js');
    const loci = [{ label: 'a' }, { label: 'b' }, { label: 'c' }];
    const now = new Date('2026-11-11T10:00:00').getTime();
    const day = 86400000;
    const runs = [
      { at: now - 2 * day, right: [true, false, true], ms: [1000, 3000, 1000] },
      { at: now - day, right: [true, false, true], ms: [1000, 3000, 1000] },
      { at: now, right: [true, true, true], ms: [1000, 1000, 1000] },
    ];
    const r = stats({ runs }, loci, now);
    return [r.runs, r.recalled, Math.round(r.accuracy * 100), r.bestStreak, r.dayStreak, r.weakest.map((w) => w.label).join()];
  });
  if (s.join('|') !== '3|7|78|3|3|b') throw new Error(`stats: ${s.join('|')}`);

  if (await page.evaluate(() => window.loci.play.active)) await page.keyboard.press('Escape');
  await page.click('button[data-mode="play"]');
  await page.waitForFunction(() => window.loci.play.view === 'setup', null, { timeout: 8000 });
  await page.click('[data-act="stats"]');
  await page.waitForSelector('.bars .bar-col');
  const cols = await page.locator('.bars .bar-col').count();
  if (cols !== 15) throw new Error(`stats bars: ${cols}`);
  await page.waitForTimeout(500);
  await page.screenshot({ path: join(out, `${palace}-stats.png`) });
  await page.keyboard.press('Escape');
}
