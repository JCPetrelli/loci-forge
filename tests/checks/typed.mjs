// The forgiving matcher, then a typed backwards run: types each word (one with
// a typo, one plural, one wrong) and expects 4 of 5 in reverse locus order.
import { join } from 'node:path';

export default async function (page, palace, out) {
  const m = await page.evaluate(async () => {
    const { matches } = await import('/src/game/match.js');
    return [matches('The Umbrella', 'umbrella'), matches('umbrela', 'umbrella'), matches('tomato', 'tomatoes'),
      matches('cat', 'bat'), matches('', 'key'), matches('watering cans', 'watering can')];
  });
  if (JSON.stringify(m) !== JSON.stringify([true, true, true, false, false, true])) throw new Error(`matcher: ${m}`);

  const waitView = (v) => page.waitForFunction((x) => window.loci.play.view === x, v, { timeout: 20000 });
  await page.evaluate(() => { window.loci.post.forced = true; });
  if (await page.evaluate(() => window.loci.play.active)) await page.keyboard.press('Escape');
  await page.click('button[data-mode="play"]');
  await waitView('setup');
  await page.click('[data-act="order"][data-value="backward"]');
  await page.click('[data-act="typed"][data-value="type"]');
  await page.click('[data-act="length"][data-value="5"]');
  await page.click('[data-act="start"]');
  for (let i = 0; i < 5; i++) { await waitView('encode'); await page.keyboard.press('Space'); }
  await waitView('rest');
  await page.keyboard.press('Space');
  const seen = [];
  for (let i = 0; i < 5; i++) {
    await waitView('recall');
    await page.waitForSelector('#typed');
    const { item, locus } = await page.evaluate(() => ({ item: window.loci.play.run.item, locus: window.loci.play.run.locus }));
    seen.push(locus);
    const text = i === 0 ? item.toUpperCase() : i === 1 ? item.slice(0, -1) + (item.length >= 5 ? 'x' : '') : i === 2 ? 'zzzz' : item;
    await page.fill('#typed', text);
    if (i === 0) await page.screenshot({ path: join(out, `${palace}-play-typed.png`) });
    await page.keyboard.press('Enter');
    await page.waitForFunction(() => window.loci.play.view !== 'recall' || window.loci.play.data.answered === undefined, null, { timeout: 8000 });
  }
  await waitView('results');
  const r = await page.evaluate(() => ({ score: window.loci.play.run.score, items: window.loci.play.run.items }));
  if (seen.join() !== '4,3,2,1,0') throw new Error(`backward order wrong: ${seen}`);
  // Item 2 (i===1) may be short (<5 letters, no typo allowed): then it was typed shorter and counts wrong.
  const expected = r.items[3].length >= 5 ? 4 : 3;
  if (r.score !== expected) throw new Error(`typed score ${r.score}, expected ${expected}`);
  await page.screenshot({ path: join(out, `${palace}-play-typed-results.png`) });
  await page.keyboard.press('Escape');
}
