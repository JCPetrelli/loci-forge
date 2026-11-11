// Runs first (a-): the title drift moves the camera and hides the mannequin.
import { join } from 'node:path';

export default async function (page, palace, out) {
  const a = await page.evaluate(() => window.loci.camera.position.toArray());
  await page.waitForTimeout(1500);
  const r = await page.evaluate(() => ({ b: window.loci.camera.position.toArray(), man: window.loci.mannequin.root.visible }));
  const moved = Math.hypot(...a.map((v, i) => v - r.b[i]));
  if (!(moved > 0.005)) throw new Error(`drift did not move the camera (${moved})`);
  if (r.man) throw new Error('mannequin visible on the title screen');
  await page.evaluate(() => { window.loci.post.forced = true; });
  await page.screenshot({ path: join(out, `${palace}-title.png`) });
}
