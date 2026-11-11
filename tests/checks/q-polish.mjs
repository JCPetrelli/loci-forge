// Polish: the phase title shows at the start of a run, and Esc mid-run asks
// before leaving (Keep going returns to the same screen).
import { join } from 'node:path';

export default async function (page, palace, out) {
  if (await page.evaluate(() => window.loci.play.active)) await page.keyboard.press('Escape');
  await page.click('button[data-mode="play"]');
  await page.waitForFunction(() => window.loci.play.view === 'setup', null, { timeout: 8000 });
  await page.click('[data-act="start"]');
  await page.waitForFunction(() => window.loci.play.view === 'phase', null, { timeout: 4000 });
  await page.waitForTimeout(700);
  await page.screenshot({ path: join(out, `${palace}-phase.png`) });
  await page.waitForFunction(() => window.loci.play.view === 'encode', null, { timeout: 20000 });
  await page.keyboard.press('Escape');
  await page.waitForFunction(() => window.loci.play.view === 'leave');
  await page.waitForTimeout(400);
  await page.screenshot({ path: join(out, `${palace}-leave.png`) });
  await page.click('[data-act="stay"]');
  await page.waitForFunction(() => window.loci.play.view === 'encode');
  await page.keyboard.press('Escape');
  await page.keyboard.press('Escape');
  await page.waitForFunction(() => !window.loci.play.active);
}
