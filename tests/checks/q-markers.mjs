// Marker styles: with "glow", the current locus shows only its halo during
// encode; with "none", nothing shows.
import { join } from 'node:path';

export default async function (page, palace, out) {
  if (await page.evaluate(() => window.loci.play.active)) await page.keyboard.press('Escape');
  await page.click('button[data-mode="play"]');
  await page.waitForFunction(() => window.loci.play.view === 'setup', null, { timeout: 8000 });
  for (const style of ['glow', 'none']) {
    await page.click(`[data-act="markers"][data-value="${style}"]`);
    await page.click('[data-act="start"]');
    await page.waitForFunction(() => window.loci.play.view === 'encode', null, { timeout: 60000 });
    await page.waitForTimeout(600);
    const r = await page.evaluate(() => {
      const { hints } = window.loci;
      hints.update(performance.now() / 1000);
      const m = hints.markers[hints.focus - 1];
      return { all: hints.visible, shown: m.visible, glow: m.userData.glow.visible, badge: m.userData.front.visible };
    });
    if (style === 'glow') await page.screenshot({ path: join(out, `${palace}-markers-glow.png`) });
    const ok = style === 'glow' ? !r.all && r.shown && r.glow && !r.badge : !r.all && !r.shown;
    if (!ok) throw new Error(`markers ${style}: ${JSON.stringify(r)}`);
    await page.keyboard.press('Escape');
    await page.keyboard.press('Escape');
    await page.waitForFunction(() => !window.loci.play.active);
    await page.click('button[data-mode="play"]');
    await page.waitForFunction(() => window.loci.play.view === 'setup', null, { timeout: 8000 });
  }
  await page.click('[data-act="markers"][data-value="numbers"]');
  await page.keyboard.press('Escape');
}
