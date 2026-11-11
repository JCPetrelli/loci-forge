// Sound wakes on a gesture, mutes and unmutes (with M too), and is remembered.
export default async function (page) {
  const r = await page.evaluate(async () => {
    const { sound } = window.loci;
    document.getElementById('sound').click();
    const afterClick = { ctx: !!sound.ctx, on: sound.on };
    window.dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyM' }));
    const afterM = sound.on;
    const stored = localStorage.getItem('loci-forge.sound');
    sound.right(); sound.arrive(3); // must not throw
    window.dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyM' }));
    return { afterClick, afterM, stored, final: sound.on, cls: document.getElementById('sound').className };
  });
  // Starts on, the click toggles off, M toggles on, M again off.
  if (!r.afterClick.ctx) throw new Error('no AudioContext after click');
  if (r.afterClick.on !== false || r.afterM !== true || r.stored !== 'on' || r.final !== false || r.cls !== 'off') {
    throw new Error(`sound toggles wrong: ${JSON.stringify(r)}`);
  }
  await page.evaluate(() => { localStorage.removeItem('loci-forge.sound'); window.loci.sound.setOn(false); });
}
