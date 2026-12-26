// Poses screenshots on the real GPU: node tests/shots.mjs <outdir> <palace> [locus ...]
// QUERY="&quality=low" shows what phones get.
// Saves <palace>-<n>.jpg for each locus's viewing pose (default: all).
import { mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { ready, withBrowser } from './lib.mjs';

const [out, palace, ...only] = process.argv.slice(2);
mkdirSync(out, { recursive: true });
await withBrowser(8792, async (browser, url) => {
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  page.on('console', (m) => { if (['error', 'warning'].includes(m.type()) || m.text().startsWith('post')) console.log(m.text()); });
  page.on('pageerror', (e) => console.log('ERR', String(e)));
  await page.goto(`${url}?palace=${palace}${process.env.QUERY ?? ''}`);
  await ready(page);
  await page.waitForTimeout(1500);
  console.log(await page.evaluate(() => {
    const gl = window.loci.renderer.getContext();
    const e = gl.getExtension('WEBGL_debug_renderer_info');
    return gl.getParameter(e.UNMASKED_RENDERER_WEBGL);
  }));
  await page.addStyleTag({ content: '#overlay,#loader,#hint,#gear,#sound,#veil{display:none!important}' });
  const count = await page.evaluate(() => window.loci.poses.length);
  const list = only.length ? only.map(Number) : Array.from({ length: count }, (_, i) => i + 1);
  for (const n of list) {
    const ms = await page.evaluate(async (i) => {
      const L = window.loci;
      L.drift.stop(); L.renderer.setAnimationLoop(null);
      L.mannequin.root.visible = false;
      if (L.hints) L.hints.visible = false;
      L.glide.set(L.poses[i]);
      L.post.forced = true;
      L.live?.update(1 / 60, 3.2);
      L.post.render();
      const gl = L.renderer.getContext();
      const px = new Uint8Array(4);
      gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
      const t = performance.now();
      for (let k = 0; k < 10; k++) { L.post.render(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); }
      return +((performance.now() - t) / 10).toFixed(1);
    }, n - 1);
    await page.screenshot({ path: join(out, `${palace}-${n}.jpg`), type: 'jpeg', quality: 88 });
    console.log(`${palace} ${n}: ${ms} ms/frame`);
  }
});
