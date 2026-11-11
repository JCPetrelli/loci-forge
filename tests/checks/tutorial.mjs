// The tutorial panel (Archive only) opens, renders its step and key chips,
// and moves between steps. Screenshots the first and a later step.
import { join } from 'node:path';

export default async function (page, palace, out) {
  const has = await page.evaluate(() => !!window.loci.tutorial);
  if (!has) return;
  const snap = async (name) => {
    await page.evaluate(() => {
      const { renderer, drift } = window.loci;
      drift.stop();
      renderer.setAnimationLoop(null);
      document.getElementById('overlay').classList.add('hidden');
      window.loci.player.place();
      window.loci.mannequin.root.visible = true;
      window.loci.post.forced = true;
      window.loci.post.render();
    });
    await page.waitForTimeout(800);
    await page.screenshot({ path: join(out, `${palace}-tutorial-${name}.png`) });
  };
  const r = await page.evaluate(() => {
    const t = window.loci.tutorial;
    t.startStep(0);
    if (!t.open) t.toggle();
    return { open: t.open, chips: document.querySelectorAll('#tutorial .tut-keys kbd').length, title: document.querySelector('#tutorial .tut-title')?.textContent };
  });
  if (!r.open || !r.chips || !r.title) throw new Error(`tutorial panel: ${JSON.stringify(r)}`);
  await snap('step1');
  await page.evaluate(() => window.loci.tutorial.startStep(3));
  await snap('step4');
  await page.evaluate(() => {
    const t = window.loci.tutorial;
    t.startStep(0);
    if (t.open) t.toggle();
    document.getElementById('overlay').classList.remove('hidden');
  });
}
