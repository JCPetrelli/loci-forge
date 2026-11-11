// Every locus gets a real viewing pose (no fallback), and each pose renders.
// Saves <palace>-pose-<n>.png for a few loci to eyeball framing.
import { join } from 'node:path';

export default async function (page, palace, out) {
  const info = await page.evaluate(() => window.loci.poses.map((p, i) => ({
    n: i + 1, fallback: !!p.fallback, why: p.why,
    d: +p.eye.distanceTo(p.target).toFixed(2),
  })));
  const bad = info.filter((p) => p.fallback).map((p) => p.n);
  if (bad.length) throw new Error(`no clear pose for loci ${bad.join(', ')}: ${JSON.stringify(info.filter((p) => p.fallback).map((p) => p.why))}`);
  for (const n of [1, 5, 8, 11, 13]) {
    if (n > info.length) continue;
    await page.evaluate((i) => {
      const { glide, poses, renderer, scene, camera, hints } = window.loci;
      window.loci.drift.stop();
      renderer.setAnimationLoop(null);
      document.getElementById('overlay').classList.add('hidden');
      if (hints) hints.visible = true;
      window.loci.mannequin.root.visible = false;
      glide.set(poses[i]);
      hints?.update(0);
      window.loci.post.forced = true;
      window.loci.post.render();
    }, n - 1);
    await page.waitForTimeout(700);
    await page.screenshot({ path: join(out, `${palace}-pose-${n}.png`) });
  }
  await page.evaluate(() => { document.getElementById('overlay').classList.remove('hidden'); window.loci.mannequin.root.visible = true; });
}
