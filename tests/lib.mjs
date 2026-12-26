// What every test script needs: the web server, a browser on the right GPU,
// and a palace opened far enough to work with.
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

export const root = dirname(dirname(fileURLToPath(import.meta.url)));

// The palaces named on the command line, or all of them.
export async function chosen(args) {
  if (args.length) return args;
  const source = readFileSync(join(root, 'web/src/palaces.js'), 'utf8');
  const { PALACES } = await import(`data:text/javascript,${encodeURIComponent(source)}`);
  return PALACES.map((p) => p.id);
}

// Runs `fn(browser, url)`, with the server up. PORT picks the port, so several
// scripts can run side by side; SOFTWARE=1 draws without the GPU (slow, and
// the page then picks its low quality).
export async function withBrowser(port, fn) {
  const at = Number(process.env.PORT ?? port);
  const url = `http://localhost:${at}/`;
  const server = spawn('python3', [join(root, 'scripts/serve_web.py'), String(at)], { stdio: 'ignore' });
  let browser;
  try {
    for (let i = 0; ; i++) {
      if (server.exitCode !== null) throw new Error(`the server stopped: is port ${at} in use?`);
      if (await fetch(url).then((r) => r.ok, () => false)) break;
      if (i > 50) throw new Error('the server never answered');
      await new Promise((r) => setTimeout(r, 100));
    }
    browser = await chromium.launch({
      channel: 'chromium',
      args: process.env.SOFTWARE || process.platform !== 'darwin'
        ? ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
        : ['--use-angle=metal', '--ignore-gpu-blocklist'],
    });
    return await fn(browser, url);
  } finally {
    await browser?.close();
    server.kill();
  }
}

// Resolves once the whole page is set up (Play is the last part to be made).
export const ready = (page) => page.waitForFunction(() => window.loci?.play !== undefined, null, { timeout: 90000 });
