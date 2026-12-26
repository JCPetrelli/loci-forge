// Walks every palace on foot, with the player's real physics: from the spawn
// to each locus in order (stairs and footbridge included), then through each
// door with E, checking that the next palace opens at the right spot.
//   node tests/walk.mjs [palace ...]
import { chosen, ready, withBrowser } from './lib.mjs';
import { REACH } from '../web/src/portals.js';

let failed = 0;
const fail = (m) => { failed++; console.log(`  FAIL ${m}`); };

for (const palace of await chosen(process.argv.slice(2))) await withBrowser(8795, async (browser, url) => {
  const page = await browser.newPage({ viewport: { width: 960, height: 600 } });
  page.on('pageerror', (e) => fail(`${palace}: ${e}`));
  await page.goto(`${url}?palace=${palace}`);
  await ready(page);
  const info = await page.evaluate(async (p) => (await fetch(`assets/${p}/loci.json`)).json(), palace);
  const report = await page.evaluate(async (loci) => {
    const { player, poses } = window.loci;
    const keys = { f: 0, r: 0 };
    const REACH = 2.2; // what the tutorial asks for
    const none = { look: { x: 0, y: 0 }, wheel: 0, pressed: new Set() };
    const input = { consume: () => none, axis: () => ({ x: keys.r, y: keys.f }), running: () => true };
    const flat = (t) => Math.hypot(t[0] - player.pos.x, -t[1] - player.pos.z);
    // Head for a point; on a snag, sidestep and try again.
    const go = (t, reach) => {
      let best = Infinity;
      let since = 0;
      let side = 1;
      for (let i = 0; i < 60 * 40; i++) {
        const d = flat(t);
        if (d < reach) return true;
        if (d < best - 0.05) { best = d; since = 0; } else since++;
        let turn = 0;
        if (since > 20) {
          const k = Math.floor((since - 20) / 45);
          if ((since - 20) % 45 === 0) side = -side;
          turn = side * Math.min(2.4, 0.9 + k * 0.25);
          if (since > 1500) return false;
          if ((since - 20) % 45 === 44) best = d + 0.3;
        }
        player.yaw = Math.atan2(player.pos.x - t[0], player.pos.z + t[1]) + turn;
        keys.f = 1;
        player.update(1 / 60, input);
      }
      return false;
    };
    const out = [];
    for (let n = 1; n <= loci.length; n++) {
      const at = loci[n - 1].at;
      for (const w of loci[n - 1].via ?? []) if (!go(w, 0.45)) out.push(`${n}: stuck on the way at ${player.pos.toArray().map((v) => v.toFixed(1))}`);
      const eye = poses[n - 1]?.eye;
      const ok = flat(at) < REACH || go(at, REACH) || (eye && go([eye.x, -eye.z], 0.6) && go(at, REACH));
      const up = at[2] - player.pos.y;
      if (!ok || up < -0.6 || up > 5) out.push(`${n} ${loci[n - 1].label}: not reached, at ${player.pos.toArray().map((v) => v.toFixed(1))}`);
    }
    return out;
  }, info.loci);
  if (report.length) fail(`${palace}: ${report.join('; ')}`);
  else console.log(`  ok   ${palace}: walked all ${info.loci.length} loci`);

  for (const p of info.portals) {
    // Whoever comes through a door should be able to turn round and go back.
    const door = info.loci[p.locus - 1].at;
    const off = Math.hypot(door[0] - p.arrive[0], door[1] - p.arrive[1]);
    if (off >= (p.reach ?? REACH)) { fail(`${palace} -> ${p.to}: you arrive ${off.toFixed(1)} m from the door, out of its reach`); continue; }
    await page.goto(`${url}?palace=${palace}`);
    await ready(page);
    await page.locator('[data-mode="walk"]').click();
    await page.waitForTimeout(400);
    await page.evaluate((a) => { const { player } = window.loci; player.pos.set(a[0], a[2] + 0.05, -a[1]); }, p.arrive);
    await page.waitForTimeout(400);
    await page.keyboard.press('KeyE');
    try {
      await page.waitForURL(new RegExp(`palace=${p.to}&from=${palace}`), { timeout: 8000 });
      await ready(page);
      const back = await page.evaluate(async ({ to, from }) => {
        const l = await (await fetch(`assets/${to}/loci.json`)).json();
        const a = l.portals.find((q) => q.to === from).arrive;
        const { pos } = window.loci.player;
        return Math.hypot(pos.x - a[0], pos.z + a[1]);
      }, { to: p.to, from: palace });
      if (back > 1) fail(`${palace} -> ${p.to}: arrived ${back.toFixed(1)} m away from the door`);
      else console.log(`  ok   ${palace} -> ${p.to} through locus ${p.locus}`);
    } catch (e) {
      fail(`${palace} -> ${p.to}: ${String(e.message).split('\n')[0]}`);
    }
  }
});
process.exit(failed ? 1 : 0);
