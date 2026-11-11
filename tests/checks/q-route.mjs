// Learn the route: walk 5 empty loci, then answer the quiz (one wrong), and
// land on the summary with 4 of 5.
import { join } from 'node:path';

export default async function (page, palace, out) {
  if (await page.evaluate(() => window.loci.play.active)) await page.keyboard.press('Escape');
  await page.click('button[data-mode="play"]');
  await page.waitForFunction(() => window.loci.play.view === 'setup', null, { timeout: 8000 });
  await page.evaluate(() => { window.loci.play.settings.length = 5; window.loci.play.render(); });
  await page.click('[data-act="route"]');
  for (let i = 0; i < 5; i++) {
    await page.waitForFunction(() => window.loci.play.view === 'routeWalk', null, { timeout: 30000 });
    if (i === 4) { await page.waitForTimeout(500); await page.screenshot({ path: join(out, `${palace}-route-walk.png`) }); }
    await page.keyboard.press('Space');
  }
  for (let q = 0; q < 5; q++) {
    await page.waitForFunction(() => window.loci.play.view === 'routeQuiz' && window.loci.play.data.answered === undefined, null, { timeout: 30000 });
    const k = await page.evaluate((wrong) => {
      const { route, data } = window.loci.play;
      const truth = route.labels[route.asked];
      return data.choices.indexOf(wrong ? data.choices.find((c) => c !== truth) : truth) + 1;
    }, q === 2);
    if (q === 2) { await page.keyboard.press(`Digit${k}`); await page.waitForTimeout(700); await page.screenshot({ path: join(out, `${palace}-route-quiz.png`) }); }
    else await page.keyboard.press(`Digit${k}`);
  }
  await page.waitForFunction(() => window.loci.play.view === 'routeDone', null, { timeout: 30000 });
  const right = await page.evaluate(() => window.loci.play.route.right);
  if (right !== 4) throw new Error(`route quiz: ${right} right, expected 4`);
  await page.keyboard.press('Space');
  await page.waitForFunction(() => window.loci.play.view === 'setup');
  await page.keyboard.press('Escape');
}
