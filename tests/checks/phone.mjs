// Phone: a 390×844 touch context. Title, explainer, setup, encode, recall and
// results must fit with no horizontal scroll; Play works by taps alone.
import { join } from 'node:path';

export default async function (page, palace, out) {
  if (palace !== 'archive') return; // one palace is enough for layout
  const ctx = await page.context().browser().newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 });
  const p = await ctx.newPage();
  const errors = [];
  p.on('pageerror', (e) => errors.push(String(e)));
  try {
    await p.goto(page.url());
    await p.waitForFunction(() => window.loci?.play, null, { timeout: 90000 });
    await p.evaluate(() => { window.loci.post.forced = true; });
    await p.waitForTimeout(600);
    const shot = (n) => p.screenshot({ path: join(out, `phone-${n}.png`) });
    const wide = () => p.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1);
    await shot('title');
    if (await wide()) throw new Error('title scrolls sideways');
    await p.tap('button[data-mode="play"]');
    await p.waitForFunction(() => window.loci.play.view === 'explainer');
    await p.waitForTimeout(1600);
    await shot('explainer');
    for (let k = 0; k < 3; k++) { await p.tap('#play .explainer .primary'); await p.waitForTimeout(200); }
    await p.waitForFunction(() => window.loci.play.view === 'setup');
    await p.waitForTimeout(500);
    await shot('setup');
    if (await wide()) throw new Error('setup scrolls sideways');
    await p.tap('[data-act="start"]');
    await p.waitForFunction(() => window.loci.play.view === 'encode', null, { timeout: 60000 });
    await p.waitForTimeout(600);
    await shot('encode');
    for (let i = 0; i < 5; i++) {
      await p.waitForFunction(() => window.loci.play.view === 'encode', null, { timeout: 60000 });
      await p.tap('[data-act="next"]');
    }
    await p.waitForFunction(() => window.loci.play.view === 'rest');
    await p.waitForTimeout(500);
    await shot('rest');
    await p.tap('[data-act="skip"]');
    for (let i = 0; i < 5; i++) {
      await p.waitForFunction(() => window.loci.play.view === 'recall' && window.loci.play.data.answered === undefined, null, { timeout: 60000 });
      if (i === 0) { await p.waitForTimeout(500); await shot('recall'); }
      await p.tap('.choice >> nth=0');
    }
    await p.waitForFunction(() => window.loci.play.view === 'results', null, { timeout: 60000 });
    await p.waitForTimeout(500);
    await shot('results');
    if (await wide()) throw new Error('results scroll sideways');
    if (errors.length) throw new Error(errors.join('; '));
  } finally {
    await ctx.close();
  }
}
