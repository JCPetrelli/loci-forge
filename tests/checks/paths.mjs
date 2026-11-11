// Glide paths: every step of the route (and a set of random jumps) is either
// a clear curve or an explicit cut; never a path through geometry.
export default async function (page, palace) {
  const r = await page.evaluate(async () => {
    const { planPath, curveClear } = await import('/src/glide.js');
    const { poses, viewBvh } = window.loci;
    const route = [];
    let bad = 0;
    let cuts = 0;
    let detours = 0;
    const pairs = [];
    for (let i = 1; i < poses.length; i++) pairs.push([i - 1, i]);
    for (let k = 0; k < 12; k++) pairs.push([(k * 7) % poses.length, (k * 11 + 3) % poses.length]);
    for (const [a, b] of pairs) {
      if (a === b) continue;
      const c = planPath(viewBvh, poses[a].eye, poses[b].eye);
      if (!c) { cuts++; route.push(`${a + 1}>${b + 1} cut`); continue; }
      if (!curveClear(viewBvh, c)) bad++;
      if (c.type === 'catmullrom' || c.isCatmullRomCurve3) { detours++; route.push(`${a + 1}>${b + 1} detour`); }
    }
    return { bad, cuts, detours, route };
  });
  console.log(`       paths ${palace}: ${r.detours} detours, ${r.cuts} cuts ${r.route.join(', ')}`);
  if (r.bad) throw new Error(`${r.bad} planned paths cross geometry`);
}
