// Headless smoke test: serves web/, loads each palace in headless Chromium,
// fails on console errors, and saves a screenshot per palace to tests/out/.
//   node tests/smoke.mjs [palace ...]   (default: archive garden)
// Extra checks can be added as files in tests/checks/*.mjs exporting
// `default async (page, palace) => void` (throw to fail).
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdirSync, readdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const root = dirname(here);
const out = join(here, 'out');
mkdirSync(out, { recursive: true });
const PORT = 8791;
const palaces = process.argv.slice(2).length ? process.argv.slice(2) : ['archive', 'garden'];

const server = spawn('python3', [join(root, 'scripts/serve_web.py'), String(PORT)], { stdio: 'ignore' });
await new Promise((r) => setTimeout(r, 800));

const checksDir = join(here, 'checks');
let checks = [];
try {
  checks = readdirSync(checksDir).filter((f) => f.endsWith('.mjs')).sort();
} catch { /* none */ }

const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
let failed = 0;
try {
  for (const palace of palaces) {
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
    const errors = [];
    page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
    page.on('pageerror', (e) => errors.push(String(e)));
    // Optional files (a palace without a tutorial) may 404; anything else may not.
    const OPTIONAL = /tutorial\.json/;
    page.on('response', (r) => { if (r.status() >= 400 && !OPTIONAL.test(r.url())) errors.push(`${r.status()} ${r.url()}`); });
    await page.goto(`http://localhost:${PORT}/?palace=${palace}`);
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
} finally {
  await browser.close();
  server.kill();
}
process.exit(failed ? 1 : 0);
