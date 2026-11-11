// The ladder: a perfect 5 unlocks 10, a non-perfect run unlocks nothing,
// bests only go up, and the setup screen shows 10 locked at first.
export default async function (page, palace) {
  const r = await page.evaluate(async (palace) => {
    const { Progress } = await import('/src/game/progress.js');
    localStorage.removeItem(`loci-forge.play.test-${palace}`);
    const p = new Progress(`test-${palace}`, 15);
    const run = (length, score) => ({
      length, score, perfect: score === length, deck: { id: 'things' },
      items: Array.from({ length }, (_, i) => `x${i}`),
      answers: Array.from({ length }, (_, i) => (i < score ? `x${i}` : null)),
      times: new Array(length).fill(1000),
    });
    const out = [];
    out.push(p.isUnlocked(10));
    out.push(p.record(run(5, 4)).unlocked);
    out.push(p.record(run(5, 5)).unlocked);
    out.push(p.record(run(5, 3)).newBest, p.best(5));
    out.push(new Progress(`test-${palace}`, 15).isUnlocked(10), p.data.runs.length);
    localStorage.removeItem(`loci-forge.play.test-${palace}`);
    return out;
  }, palace);
  const want = [false, null, 10, false, 5, true, 3];
  if (JSON.stringify(r) !== JSON.stringify(want)) throw new Error(`ladder: got ${JSON.stringify(r)}, want ${JSON.stringify(want)}`);
}
