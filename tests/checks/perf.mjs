// Performance: startup steps stay quick, and a still Play screen is paced
// (fewer renders per second than a glide).
export default async function (page, palace) {
  const t = await page.evaluate(() => window.loci.timings);
  console.log(`       timings ${palace}: view BVH ${t.viewBvh} ms, poses ${t.poses} ms`);
  if (t.poses > 4000) throw new Error(`pose search too slow: ${t.poses} ms`);
  // Count renders over one second on the title (paced at 30 fps).
  const n = await page.evaluate(async () => {
    const { post } = window.loci;
    window.loci.startTitle();
    let count = 0;
    const orig = post.render.bind(post);
    post.render = () => { count++; orig(); };
    await new Promise((r) => setTimeout(r, 1000));
    post.render = orig;
    return count;
  });
  console.log(`       title renders/s ${palace}: ${n}`);
  if (n < 1) throw new Error(`title loop not running: ${n} renders in 1 s`);
  if (n > 34) throw new Error(`title not paced: ${n} renders in 1 s`);
}
