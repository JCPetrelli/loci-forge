// Review schedule: keep -> due after a day -> a review run (recall only) ->
// next review a week out. Also the title screen shows the due review.
import { join } from 'node:path';

export default async function (page, palace, out) {
  const unit = await page.evaluate(async () => {
    const R = await import('/src/game/reviews.js');
    const data = {};
    const run = { deck: { id: 'animals', name: 'Animals' }, items: ['owl', 'goat', 'bee', 'fox', 'bat'], mode: { order: 'forward', typed: false } };
    const t0 = 1_000_000_000_000;
    const id = R.keep(data, run, t0);
    const out = [R.due(data, t0 + R.DAY - 1).length, R.due(data, t0 + R.DAY).length];
    const c = R.complete(data, id, 5, t0 + R.DAY);
    out.push(c.next.days, R.due(data, t0 + 2 * R.DAY).length, R.due(data, t0 + 8 * R.DAY).length);
    return out;
  });
  if (unit.join() !== '0,1,7,0,1') throw new Error(`schedule: ${unit}`);

  // Seed a list kept two days ago in this palace and review it from the title.
  if (await page.evaluate(() => window.loci.play.active)) await page.keyboard.press('Escape');
  const items = await page.evaluate(async () => {
    const R = await import('/src/game/reviews.js');
    const { play } = window.loci;
    const run = { deck: { id: 'animals', name: 'Animals' }, items: ['owl', 'goat', 'bee', 'fox', 'bat'], mode: { order: 'forward', typed: false } };
    R.keep(play.progress.data, run, Date.now() - 2 * R.DAY);
    play.progress.save();
    await window.loci.refreshReviews();
    window.loci.post.forced = true;
    return run.items;
  });
  await page.evaluate(() => { document.getElementById('overlay').classList.remove('hidden'); window.loci.menuRender(); });
  await page.waitForSelector('button.mode.review', { timeout: 5000 });
  await page.waitForTimeout(500);
  await page.screenshot({ path: join(out, `${palace}-title-review.png`) });
  await page.click('button.mode.review');
  await page.waitForFunction(() => window.loci.play.view === 'reviewIntro', null, { timeout: 8000 });
  await page.keyboard.press('Space');
  for (let i = 0; i < 5; i++) {
    await page.waitForFunction(() => window.loci.play.view === 'recall', null, { timeout: 20000 });
    const k = await page.evaluate(() => window.loci.play.data.choices.indexOf(window.loci.play.run.item) + 1);
    await page.keyboard.press(`Digit${k}`);
    await page.waitForFunction(() => window.loci.play.view !== 'recall' || window.loci.play.data.answered === undefined, null, { timeout: 8000 });
  }
  await page.waitForFunction(() => window.loci.play.view === 'results', null, { timeout: 8000 });
  await page.waitForTimeout(400);
  await page.screenshot({ path: join(out, `${palace}-review-results.png`) });
  const r = await page.evaluate(() => ({ items: window.loci.play.run.items, next: window.loci.play.data.review?.next?.days }));
  if (r.items.join() !== items.join() || r.next !== 7) throw new Error(`review run: ${JSON.stringify(r)}`);
  await page.keyboard.press('Escape');
}
