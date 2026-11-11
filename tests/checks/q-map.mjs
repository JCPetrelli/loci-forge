// Map round after a run: place items (two swapped on purpose), check, expect
// N-2 right; dots sit inside the plate.
import { join } from 'node:path';

export default async function (page, palace, out) {
  if (await page.evaluate(() => window.loci.play.active)) await page.keyboard.press('Escape');
  await page.click('button[data-mode="play"]');
  await page.waitForFunction(() => window.loci.play.view === 'setup', null, { timeout: 8000 });
  await page.click('[data-act="order"][data-value="forward"]');
  await page.click('[data-act="typed"][data-value="choose"]');
  await page.click('[data-act="start"]');
  for (let i = 0; i < 5; i++) { await page.waitForFunction(() => window.loci.play.view === 'encode', null, { timeout: 20000 }); await page.keyboard.press('Space'); }
  await page.waitForFunction(() => window.loci.play.view === 'rest');
  await page.keyboard.press('Space');
  for (let i = 0; i < 5; i++) {
    await page.waitForFunction(() => window.loci.play.view === 'recall' && window.loci.play.data.answered === undefined, null, { timeout: 20000 });
    await page.keyboard.press('Digit0');
  }
  await page.waitForFunction(() => window.loci.play.view === 'results', null, { timeout: 20000 });
  await page.click('[data-act="map"]');
  const items = await page.evaluate(() => window.loci.play.map.items);
  const order = items.slice();
  [order[0], order[1]] = [order[1], order[0]];
  for (let i = 0; i < order.length; i++) {
    await page.click(`.chip-word[data-value="${order[i]}"]`);
    await page.click(`.map-dot[data-value="${i}"]`);
  }
  await page.waitForTimeout(300);
  await page.screenshot({ path: join(out, `${palace}-map.png`) });
  await page.click('[data-act="map-check"]');
  const score = await page.evaluate(() => window.loci.play.map.score);
  await page.waitForTimeout(300);
  await page.screenshot({ path: join(out, `${palace}-map-checked.png`) });
  if (score !== items.length - 2) throw new Error(`map score ${score}, expected ${items.length - 2}`);
  await page.click('[data-act="map-done"]');
  await page.waitForFunction(() => window.loci.play.view === 'results');
  await page.keyboard.press('Escape');
}
