// Generated sound, no files: a quiet room tone per palace and soft bell
// chimes for game events. The browser only allows audio after a click or key,
// so nothing plays until then. Muting is remembered.
import { PALACES } from './palaces.js';

const KEY = 'loci-forge.sound';
const PENTA = [0, 2, 4, 7, 9]; // semitones of a major pentatonic

const hz = (semitones, base = 440) => base * 2 ** (semitones / 12);

export class Sound {
  constructor(palace) {
    this.palace = palace;
    this.ctx = null;
    let saved = null;
    try { saved = localStorage.getItem(KEY); } catch { /* storage off */ }
    this.on = saved !== 'off';
    this.volume = 0.8;
  }

  // Create the audio graph on the first user gesture.
  wake() {
    if (this.ctx) { if (this.ctx.state === 'suspended') this.ctx.resume(); return; }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    const ctx = this.ctx = new AC();
    this.master = ctx.createGain();
    this.master.gain.value = 0;
    this.master.connect(ctx.destination);
    // A short, dark reverb shared by everything, so chimes sit in the room.
    this.verb = ctx.createConvolver();
    this.verb.buffer = this.impulse(2.6);
    const wet = ctx.createGain();
    wet.gain.value = 0.35;
    this.verb.connect(wet).connect(this.master);
    this.bus = ctx.createGain();
    this.bus.connect(this.master);
    this.bus.connect(this.verb);
    this.ambience();
    this.setOn(this.on);
  }

  setOn(on) {
    this.on = on;
    try { localStorage.setItem(KEY, on ? 'on' : 'off'); } catch { /* storage off */ }
    if (!this.ctx) return;
    const t = this.ctx.currentTime;
    this.master.gain.cancelScheduledValues(t);
    this.master.gain.setTargetAtTime(on ? 1.1 * this.volume : 0, t, on ? 1.2 : 0.15);
  }

  setVolume(v) {
    this.volume = v;
    this.setOn(this.on);
  }

  toggle() { this.setOn(!this.on); return this.on; }

  impulse(seconds) {
    const ctx = this.ctx;
    const len = Math.floor(ctx.sampleRate * seconds);
    const buf = ctx.createBuffer(2, len, ctx.sampleRate);
    for (let ch = 0; ch < 2; ch++) {
      const d = buf.getChannelData(ch);
      for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / len) ** 3;
    }
    return buf;
  }

  noise(seconds = 4) {
    const ctx = this.ctx;
    const buf = ctx.createBuffer(1, ctx.sampleRate * seconds, ctx.sampleRate);
    const d = buf.getChannelData(0);
    let last = 0;
    for (let i = 0; i < d.length; i++) { last = (last + 0.02 * (Math.random() * 2 - 1)) / 1.02; d[i] = last * 3.5; } // brown-ish
    const src = ctx.createBufferSource();
    src.buffer = buf;
    src.loop = true;
    return src;
  }

  lfo(target, rate, depth) {
    const o = this.ctx.createOscillator();
    const g = this.ctx.createGain();
    o.frequency.value = rate;
    g.gain.value = depth;
    o.connect(g).connect(target);
    o.start();
  }

  ambience() {
    const ctx = this.ctx;
    const { sound: mood } = PALACES.find((p) => p.id === this.palace) ?? PALACES[0];
    const room = ctx.createGain();
    room.gain.value = 0.0;
    room.gain.setTargetAtTime(1, ctx.currentTime, 3);
    room.connect(this.master);
    // Room tone: filtered noise breathing slowly.
    const n = this.noise();
    const lp = ctx.createBiquadFilter();
    lp.type = 'lowpass';
    lp.frequency.value = mood.cutoff;
    const ng = ctx.createGain();
    ng.gain.value = mood.level;
    n.connect(lp).connect(ng).connect(room);
    this.lfo(lp.frequency, 0.05, mood.sweep);
    this.lfo(ng.gain, 0.08, 0.015);
    n.start();
    for (const layer of mood.layers) this[layer](room);
  }

  // A warm, almost subliminal drone: A1 and E2, gently detuned.
  drone(room) {
    const ctx = this.ctx;
    for (const [f, det] of [[55, -4], [82.4, 3], [110, 6]]) {
      const o = ctx.createOscillator();
      o.type = 'triangle';
      o.frequency.value = f;
      o.detune.value = det;
      const g = ctx.createGain();
      g.gain.value = 0.012;
      const f2 = ctx.createBiquadFilter();
      f2.type = 'lowpass';
      f2.frequency.value = 260;
      o.connect(f2).connect(g).connect(room);
      this.lfo(g.gain, 0.03 + Math.random() * 0.04, 0.006);
      o.start();
    }
  }

  windChimes() {
    const next = () => {
      if (!this.ctx) return;
      if (this.on) this.bell(hz(PENTA[Math.floor(Math.random() * 5)] + 12 * Math.floor(Math.random() * 2), 880), 0.025, 3.5);
      setTimeout(next, 2500 + Math.random() * 7000);
    };
    setTimeout(next, 4000);
  }

  // Small waves against a wall: filtered noise that swells and draws back.
  waves(room) {
    const ctx = this.ctx;
    for (const [frequency, level, rate] of [[520, 0.11, 0.13], [1500, 0.035, 0.21]]) {
      const wash = this.noise(3);
      const low = ctx.createBiquadFilter();
      low.type = 'lowpass';
      low.frequency.value = frequency;
      const g = ctx.createGain();
      g.gain.value = level;
      wash.connect(low).connect(g).connect(room);
      this.lfo(g.gain, rate, level * 0.85);
      wash.start();
    }
  }

  // Now and then a short sound: `play(context, time)` every `least` to `most` ms.
  sometimes(least, most, play) {
    const next = () => {
      if (!this.ctx) return;
      if (this.on) play(this.ctx, this.ctx.currentTime);
      setTimeout(next, least + Math.random() * (most - least));
    };
    setTimeout(next, least);
  }

  // A gull or two, a long way off.
  gulls() {
    this.sometimes(7000, 21000, (ctx, start) => {
      const pitch = 900 + Math.random() * 350;
      const cries = 2 + Math.floor(Math.random() * 4);
      for (let i = 0; i < cries; i++) {
        const t = start + i * 0.34;
        const o = ctx.createOscillator();
        o.type = 'triangle';
        o.frequency.setValueAtTime(pitch * 0.8, t);
        o.frequency.exponentialRampToValueAtTime(pitch * 1.35, t + 0.07);
        o.frequency.exponentialRampToValueAtTime(pitch * 0.75, t + 0.28);
        const g = ctx.createGain();
        g.gain.setValueAtTime(0, t);
        g.gain.linearRampToValueAtTime(0.009, t + 0.05);
        g.gain.exponentialRampToValueAtTime(0.0001, t + 0.3);
        o.connect(g).connect(this.verb);
        o.start(t);
        o.stop(t + 0.35);
      }
    });
  }

  // Bubbles: quick rising blips in a run.
  bubbles() {
    this.sometimes(2500, 9000, (ctx, start) => {
      let t = start;
      for (let i = 3 + Math.floor(Math.random() * 7); i > 0; i--) {
        const f = 260 + Math.random() * 520;
        const o = ctx.createOscillator();
        o.frequency.setValueAtTime(f, t);
        o.frequency.exponentialRampToValueAtTime(f * 1.9, t + 0.07);
        const g = ctx.createGain();
        g.gain.setValueAtTime(0.012, t);
        g.gain.exponentialRampToValueAtTime(0.0001, t + 0.09);
        o.connect(g).connect(this.verb);
        o.start(t);
        o.stop(t + 0.1);
        t += 0.05 + Math.random() * 0.13;
      }
    });
  }

  // The deep: two low notes sliding past each other, and a groan of timbers.
  deep(room) {
    const ctx = this.ctx;
    for (const [f, level, rate] of [[49, 0.05, 0.05], [73.5, 0.026, 0.083]]) {
      const o = ctx.createOscillator();
      o.frequency.value = f;
      const g = ctx.createGain();
      g.gain.value = level;
      o.connect(g).connect(room);
      this.lfo(g.gain, rate, level * 0.6);
      o.start();
    }
    this.sometimes(14000, 38000, (c, t) => {
      const o = c.createOscillator();
      o.type = 'sawtooth';
      o.frequency.setValueAtTime(82, t);
      o.frequency.linearRampToValueAtTime(64 + Math.random() * 30, t + 1.6);
      const low = c.createBiquadFilter();
      low.type = 'bandpass';
      low.frequency.value = 260;
      low.Q.value = 5;
      const g = c.createGain();
      g.gain.setValueAtTime(0, t);
      g.gain.linearRampToValueAtTime(0.018, t + 0.5);
      g.gain.exponentialRampToValueAtTime(0.0001, t + 1.9);
      o.connect(low).connect(g).connect(this.verb);
      o.start(t);
      o.stop(t + 2);
    });
  }

  // Steam sighing slowly out of a locomotive at rest.
  idlingEngine(room) {
    const ctx = this.ctx;
    const hiss = this.noise(3);
    const band = ctx.createBiquadFilter();
    band.type = 'bandpass';
    band.frequency.value = 2400;
    band.Q.value = 0.5;
    const g = ctx.createGain();
    g.gain.value = 0.05;
    hiss.connect(band).connect(g).connect(room);
    this.lfo(g.gain, 0.42, 0.045);
    hiss.start();
  }

  // Now and then, a train somewhere down the valley.
  farWhistle() {
    const next = () => {
      if (!this.ctx) return;
      if (this.on) {
        const ctx = this.ctx;
        const t = ctx.currentTime;
        for (const f of [392, 466, 587]) {
          const o = ctx.createOscillator();
          o.frequency.setValueAtTime(f * 0.97, t);
          o.frequency.linearRampToValueAtTime(f, t + 0.25);
          const g = ctx.createGain();
          g.gain.setValueAtTime(0, t);
          g.gain.linearRampToValueAtTime(0.006, t + 0.3);
          g.gain.setValueAtTime(0.006, t + 1.4);
          g.gain.exponentialRampToValueAtTime(0.0001, t + 2.6);
          o.connect(g).connect(this.verb);
          o.start(t);
          o.stop(t + 2.7);
        }
      }
      setTimeout(next, 45000 + Math.random() * 60000);
    };
    setTimeout(next, 14000);
  }

  // A soft bell: a sine with an inharmonic partial and an exponential tail.
  bell(freq, gain = 0.08, decay = 2.2, when = 0) {
    if (!this.ctx || !this.on) return;
    const ctx = this.ctx;
    const t = ctx.currentTime + when;
    for (const [mult, g] of [[1, 1], [2.76, 0.35], [5.4, 0.12]]) {
      const o = ctx.createOscillator();
      o.frequency.value = freq * mult;
      const e = ctx.createGain();
      e.gain.setValueAtTime(0, t);
      e.gain.linearRampToValueAtTime(gain * g, t + 0.008);
      e.gain.exponentialRampToValueAtTime(0.0001, t + decay / mult ** 0.5);
      o.connect(e).connect(this.bus);
      o.start(t);
      o.stop(t + decay + 0.1);
    }
  }

  // Game events.
  arrive(n = 1) { this.bell(hz(PENTA[(n - 1) % 5], 523.25), 0.05, 2.4); }
  right() { this.bell(659.25, 0.06, 1.8); this.bell(987.77, 0.05, 2.2, 0.12); }
  wrong() { this.bell(196, 0.05, 1.6); }
  unlock() { [0, 4, 7, 12].forEach((s, i) => this.bell(hz(s, 523.25), 0.05, 2.6, i * 0.14)); }
  tick() { this.bell(1318.5, 0.015, 0.4); }
}
