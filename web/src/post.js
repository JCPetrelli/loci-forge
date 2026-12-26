// Post-processing: the scene is drawn in HDR with real anti-aliasing, bright
// spots bloom, AgX maps the result to the screen, then a light grade, vignette
// and fine grain per palace. It lowers its resolution, then switches itself
// off, if frames get slow, and keeps the grain still under reduced motion.
import * as THREE from 'three';
import { reducedMotion } from './settings.js';
// A palace's own values come from palace.json (scene.grade), set by its build script.
const GRADE = { bloom: 0.25, threshold: 1.1, radius: 0.6, vignette: 0.35, lift: [0, 0, 0], gain: [1, 1, 1], sat: 1.12, contrast: 1.08 };

const VERT = 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';

const pass = (uniforms, fragmentShader, extra = {}) => new THREE.ShaderMaterial({
  uniforms, vertexShader: VERT, fragmentShader, depthTest: false, depthWrite: false, toneMapped: false, ...extra,
});

// Halve an image with a soft 13-tap filter; the first step keeps only bright light.
const downMaterial = () => pass({ map: { value: null }, texel: { value: new THREE.Vector2() }, threshold: { value: -1 } }, /* glsl */`
  uniform sampler2D map; uniform vec2 texel; uniform float threshold; varying vec2 vUv;
  vec3 at(float x, float y) { vec3 c = texture2D(map, vUv + texel * vec2(x, y)).rgb; return c.r >= 0.0 && c.g >= 0.0 && c.b >= 0.0 ? min(c, vec3(40.0)) : vec3(0.0); }
  void main() {
    vec3 c = at(0., 0.) * 0.125 + (at(-2., -2.) + at(2., -2.) + at(-2., 2.) + at(2., 2.)) * 0.03125
      + (at(0., -2.) + at(-2., 0.) + at(2., 0.) + at(0., 2.)) * 0.0625 + (at(-1., -1.) + at(1., -1.) + at(-1., 1.) + at(1., 1.)) * 0.125;
    if (threshold > 0.0) { float l = max(c.r, max(c.g, c.b)); c *= smoothstep(threshold * 0.7, threshold * 1.6, l); }
    gl_FragColor = vec4(c, 1.0);
  }`);

// Grow the smaller image back over the larger one.
const upMaterial = () => pass({ map: { value: null }, texel: { value: new THREE.Vector2() }, amount: { value: 1 } }, /* glsl */`
  uniform sampler2D map; uniform vec2 texel; uniform float amount; varying vec2 vUv;
  vec3 at(float x, float y) { return texture2D(map, vUv + texel * vec2(x, y)).rgb; }
  void main() {
    vec3 c = at(0., 0.) * 4.0 + (at(-1., 0.) + at(1., 0.) + at(0., -1.) + at(0., 1.)) * 2.0 + at(-1., -1.) + at(1., -1.) + at(-1., 1.) + at(1., 1.);
    gl_FragColor = vec4(c / 16.0 * amount, 1.0);
  }`, { blending: THREE.AdditiveBlending, transparent: true });

// Bloom, tone mapping, grade, vignette and grain in one go, straight to the screen.
const finishMaterial = (g) => pass({
  map: { value: null },
  glow: { value: null },
  bloom: { value: g.bloom },
  time: { value: 0 },
  vignette: { value: g.vignette },
  grain: { value: 0.02 },
  lift: { value: new THREE.Vector3(...g.lift) },
  gain: { value: new THREE.Vector3(...g.gain) },
  sat: { value: g.sat },
  contrast: { value: g.contrast },
  aspect: { value: 1 },
}, /* glsl */`
  uniform sampler2D map, glow;
  uniform float bloom, time, vignette, grain, sat, contrast, aspect;
  uniform vec3 lift, gain;
  varying vec2 vUv;
  float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
  void main() {
    gl_FragColor = vec4(texture2D(map, vUv).rgb + texture2D(glow, vUv).rgb * bloom, 1.0);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    vec3 c = clamp(gl_FragColor.rgb, 0.0, 1.0);
    vec3 col = c * gain + lift * (1.0 - c);
    col = mix(col, col * col * (3.0 - 2.0 * col), (contrast - 1.0) * 2.0);
    float l = dot(col, vec3(0.2126, 0.7152, 0.0722));
    col = mix(vec3(l), col, sat);
    vec2 d = (vUv - 0.5) * vec2(aspect, 1.0);
    col *= 1.0 - vignette * smoothstep(0.35, 1.05, length(d));
    col += (hash(vUv * 1024.0 + fract(time) * 37.0) - 0.5) * grain;
    gl_FragColor = vec4(col, 1.0);
  }`, { toneMapped: true });

const LEVELS = 6;

export class Post {
  constructor(renderer, scene, camera, grade = {}, quality = {}) {
    this.renderer = renderer;
    this.scene = scene;
    this.camera = camera;
    this.enabled = true;
    this.grade = { ...GRADE, ...grade };
    this.target = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: quality.samples ?? 4 });
    this.levels = Array.from({ length: LEVELS }, () => new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, depthBuffer: false }));
    this.down = downMaterial();
    this.up = upMaterial();
    this.finish = finishMaterial(this.grade);
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2));
    this.quad.frustumCulled = false;
    this.flat = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.slow = 0;
    this.last = 0;
    this.fullRate = true; // set by the loops: false while frames are paced
    this.setSize();
    addEventListener('resize', () => this.setSize());
    if (quality.effects === false) this.turnOff();
  }

  // Retina adds little over 4x MSAA and film grain: cap at 1.5.
  setSize() {
    if (!this.enabled) return;
    const ratio = Math.min(this.renderer.getPixelRatio(), this.lowRes ? 1 : 1.5);
    let w = Math.max(2, Math.floor(innerWidth * ratio));
    let h = Math.max(2, Math.floor(innerHeight * ratio));
    this.target.setSize(w, h);
    for (const t of this.levels) { w = Math.max(1, w >> 1); h = Math.max(1, h >> 1); t.setSize(w, h); }
    this.finish.uniforms.aspect.value = innerWidth / innerHeight;
  }

  // Height in pixels of what the scene is drawn into.
  get height() { return this.enabled ? this.target.height : this.renderer.domElement.height; }

  // For good: a machine this slow needs the memory back.
  turnOff() {
    this.enabled = false;
    for (const t of [this.target, ...this.levels]) t.dispose();
  }

  draw(material, target) {
    this.quad.material = material;
    this.renderer.setRenderTarget(target);
    this.renderer.render(this.quad, this.flat);
  }

  compose() {
    const { renderer, levels, down, up } = this;
    const reset = renderer.autoClear;
    renderer.setRenderTarget(this.target);
    renderer.autoClear = true;
    renderer.render(this.scene, this.camera);
    renderer.autoClear = false;
    let from = this.target;
    for (const [i, level] of levels.entries()) {
      down.uniforms.map.value = from.texture;
      down.uniforms.texel.value.set(1 / from.width, 1 / from.height);
      down.uniforms.threshold.value = i ? -1 : this.grade.threshold;
      this.draw(down, level);
      from = level;
    }
    for (let i = levels.length - 1; i > 0; i--) {
      up.uniforms.map.value = levels[i].texture;
      up.uniforms.texel.value.set(1 / levels[i].width, 1 / levels[i].height);
      up.uniforms.amount.value = this.grade.radius;
      this.draw(up, levels[i - 1]);
    }
    this.finish.uniforms.map.value = this.target.texture;
    this.finish.uniforms.glow.value = levels[0].texture;
    this.draw(this.finish, null);
    renderer.autoClear = reset;
  }

  render() {
    if (!this.enabled) return this.renderer.render(this.scene, this.camera);
    const now = performance.now();
    // Frames slower than ~30 fps for two seconds count as slow, but only while
    // the loop is meant to run at full rate (paced idle frames are slow on purpose).
    const dt = now - this.last;
    this.last = now;
    if (this.fullRate && dt > 34 && dt < 3000) this.slow += dt; // longer: the tab was asleep
    else if (this.fullRate) this.slow = Math.max(0, this.slow - dt);
    // Slow frames: first drop to 1× resolution, then turn the effects off.
    if (this.slow > 2000 && !this.forced) {
      this.slow = 0;
      this.onSlow?.();
      if (!this.lowRes) { this.lowRes = true; this.renderer.setPixelRatio(1); this.setSize(); console.info('post: 1x resolution (slow frames)'); }
      else { this.turnOff(); console.info('post: off (slow frames)'); return this.render(); }
    }
    if (!reducedMotion()) this.finish.uniforms.time.value = now / 1000;
    this.compose();
  }
}
