// Headless smoke test: serves web/, loads each palace in headless Chromium,
// fails on console errors, and saves a screenshot per palace to tests/out/.
//   node tests/smoke.mjs [palace ...]   (default: all)
// PORT=8801 lets several run side by side; SOFTWARE=1 draws without the GPU
// (slow, and the page then picks its low quality).
// Extra checks can be added as files in tests/checks/*.mjs exporting
// `default async (page, palace) => void` (throw to fail).
import { mkdirSync, readdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { chosen, withBrowser } from './lib.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const out = join(here, 'out');
mkdirSync(out, { recursive: true });

const checksDir = join(here, 'checks');
let checks = [];
try {
  checks = readdirSync(checksDir).filter((f) => f.endsWith('.mjs')).sort();
} catch { /* none */ }

let failed = 0;
await withBrowser(8791, async (browser, url) => {
  for (const palace of await chosen(process.argv.slice(2))) {
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
    const errors = [];
    page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
    page.on('pageerror', (e) => errors.push(String(e)));
    // Optional files (a palace without a tutorial) may 404; anything else may not.
    const OPTIONAL = /tutorial\.json/;
    page.on('response', (r) => { if (r.status() >= 400 && !OPTIONAL.test(r.url())) errors.push(`${r.status()} ${r.url()}`); });
    await page.goto(`${url}?palace=${palace}`);
    try {
      await page.waitForFunction(() => window.loci?.player, null, { timeout: 90000 });
    } catch {
      errors.push('palace never became ready');
    }
    await page.waitForTimeout(500);
    await page.screenshot({ path: join(out, `${palace}-menu.png`) });
    for (const f of checks) {
      try {
        const mod = await import(pathToFileURL(join(checksDir, f)));
        await mod.default(page, palace, out);
        console.log(`  ok   ${palace} ${f}`);
      } catch (e) {
        errors.push(`${f}: ${e.message}`);
      }
    }
    const real = errors.filter((e) => !/GPU stall|WebGL-|swiftshader|Failed to load resource/i.test(e));
    if (real.length) { failed++; console.log(`FAIL ${palace}\n  ${real.join('\n  ')}`); }
    else console.log(`PASS ${palace}`);
    await page.close();
  }
});
process.exit(failed ? 1 : 0);
