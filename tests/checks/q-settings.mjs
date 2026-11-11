// Settings: the gear opens the panel; the lens slider changes the camera's
// field of view; Reduced motion sets the body class; reset asks first.
import { join } from 'node:path';

export default async function (page, palace, out) {
  if (await page.evaluate(() => window.loci.play.active)) await page.keyboard.press('Escape');
  await page.click('#gear');
  await page.waitForSelector('#settings:not([hidden])');
  const fov0 = await page.evaluate(() => window.loci.camera.fov);
  await page.evaluate(() => {
    const r = document.querySelector('#settings input[data-set="lens"]');
    r.value = '30';
    r.dispatchEvent(new Event('input', { bubbles: true }));
  });
  const fov1 = await page.evaluate(() => window.loci.camera.fov);
  if (!(fov1 < fov0)) throw new Error(`lens 30 should narrow the view: ${fov0} -> ${fov1}`);
  await page.click('#settings [data-set="motion"][data-value="reduce"]');
  if (!(await page.evaluate(() => document.body.classList.contains('reduce-motion')))) throw new Error('reduce-motion class missing');
  await page.click('#settings [data-reset="ask"]');
  await page.waitForSelector('#settings [data-reset="yes"]');
  await page.waitForTimeout(300);
  await page.screenshot({ path: join(out, `${palace}-settings.png`) });
  await page.click('#settings [data-reset="no"]');
  // Put things back for the checks after this one.
  await page.click('#settings [data-set="motion"][data-value="system"]');
  await page.evaluate(() => {
    const r = document.querySelector('#settings input[data-set="lens"]');
    r.value = String(window.loci.player.s?.lens ?? 18);
    r.dispatchEvent(new Event('input', { bubbles: true }));
    localStorage.removeItem('loci-forge.settings');
  });
  await page.keyboard.press('Escape');
  if (await page.evaluate(() => !document.getElementById('settings').hidden)) throw new Error('Esc did not close settings');
}
