// Everything that moves in a palace: sky, water, flames, dust, snow, petals,
// koi, smoke, shafts of light and the animals in creatures.js. A palace asks for them in palace.json
// (scene.live, written by its build script, Blender coordinates).
// Under reduced motion they hold still.
import * as THREE from 'three';
import { boxOf, shared } from './materials.js';
import { makeSky } from './sky.js';
import { makeWater } from './water.js';
import { birds, jellies, shoal } from './creatures.js';
import { reducedMotion } from './settings.js';

export const OUT = `
  #include <tonemapping_fragment>
  #include <colorspace_fragment>`;

const rnd = (() => { let s = 7; return () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; })();

// Four random numbers for each of `count` copies.
export const seeds = (count) => Float32Array.from({ length: count * 4 }, rnd);

// `shape` drawn once per four numbers in `data`, which the shader reads as `name`.
export function instanced(shape, name, data) {
  const g = new THREE.InstancedBufferGeometry();
  g.index = shape.index;
  g.attributes = { ...shape.attributes, [name]: new THREE.InstancedBufferAttribute(data, 4) };
  g.instanceCount = data.length / 4;
  return g;
}

// Specks in a box, wrapped round the camera when `follow` is set (snow).
function particles({ count, box, colour, size, fall = 0, drift = 0.2, follow = false, opacity = 1, twinkle = 0, dry = [] }, fromBlender, px) {
  const { min: lo, max } = boxOf(box, fromBlender);
  const span = max.clone().sub(lo);
  const pos = new Float32Array(count * 3);
  const seed = new Float32Array(count);
  for (let i = 0; i < count; i++) {
    pos.set([rnd() * span.x, rnd() * span.y, rnd() * span.z], i * 3);
    seed[i] = rnd();
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('seed', new THREE.BufferAttribute(seed, 1));
  // Sheltered boxes [x0, y0, z0, x1, y1, z1] where nothing falls.
  const shelter = dry.map((d) => boxOf(d, fromBlender));
  const mat = new THREE.ShaderMaterial({
    defines: { DRY: dry.length },
    transparent: true, depthWrite: false, blending: follow ? THREE.NormalBlending : THREE.AdditiveBlending,
    uniforms: {
      uTime: shared.uTime, lo: { value: lo }, span: { value: span }, colour: { value: new THREE.Vector3(...colour) },
      size: { value: size }, fall: { value: fall }, drift: { value: drift }, follow: { value: follow ? 1 : 0 },
      opacity: { value: opacity }, twinkle: { value: twinkle }, px,
      dryLo: { value: shelter.map((d) => d.min) }, dryHi: { value: shelter.map((d) => d.max) },
    },
    vertexShader: /* glsl */`
      attribute float seed;
      uniform float uTime, size, fall, drift, follow, twinkle, px;
      uniform vec3 lo, span;
      #if DRY > 0
        uniform vec3 dryLo[DRY], dryHi[DRY];
      #endif
      varying float vA;
      void main() {
        vec3 p = position;
        float t = uTime * (0.7 + 0.6 * seed);
        p.y -= t * fall;
        p.x += sin(t * 0.7 + seed * 40.0) * drift + t * drift * 0.4;
        p.z += cos(t * 0.5 + seed * 70.0) * drift;
        vec3 origin = lo + follow * vec3(cameraPosition.x, 0.0, cameraPosition.z);
        p = mod(p - follow * vec3(cameraPosition.x, 0.0, cameraPosition.z), span) + origin;
        vec4 v = viewMatrix * vec4(p, 1.0);
        gl_Position = projectionMatrix * v;
        gl_PointSize = max(1.0, size * (0.5 + seed) * px / -v.z);
        vA = smoothstep(0.25, 1.2, -v.z) * mix(1.0, 0.5 + 0.5 * sin(uTime * 1.5 + seed * 60.0), twinkle);
        #if DRY > 0
          for (int i = 0; i < DRY; i++) if (all(greaterThan(p, dryLo[i])) && all(lessThan(p, dryHi[i]))) vA = 0.0;
        #endif
      }`,
    fragmentShader: /* glsl */`
      uniform vec3 colour; uniform float opacity; varying float vA;
      void main() {
        float d = length(gl_PointCoord - 0.5);
        gl_FragColor = vec4(colour, vA * opacity * smoothstep(0.5, 0.12, d));${OUT}
      }`,
  });
  const points = new THREE.Points(g, mat);
  points.frustumCulled = false;
  points.renderOrder = 4;
  return points;
}

// Candle and stove flames: cards that always face you, shaped by the shader.
function flames(list, fromBlender) {
  const at = new Float32Array(list.length * 4);
  list.forEach(([x, y, z, s], i) => { const p = fromBlender([x, y, z]); at.set([p.x, p.y, p.z, s], i * 4); });
  const g = instanced(new THREE.PlaneGeometry(1, 1).translate(0, 0.5, 0), 'at', at);
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    uniforms: { uTime: shared.uTime },
    vertexShader: /* glsl */`
      attribute vec4 at; uniform float uTime; varying vec2 vUv; varying float vS;
      void main() {
        vUv = uv; vS = fract(at.x * 7.3 + at.z * 3.1);
        vec3 right = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]);
        float sway = sin(uTime * 5.0 + vS * 30.0) * 0.08 * uv.y * uv.y;
        vec3 p = at.xyz + right * (position.x * 0.5 + sway) * at.w + vec3(0.0, position.y * at.w * (1.0 + 0.07 * sin(uTime * 9.0 + vS * 50.0)), 0.0);
        gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.0);
      }`,
    fragmentShader: /* glsl */`
      varying vec2 vUv; varying float vS; uniform float uTime;
      void main() {
        vec2 p = vec2((vUv.x - 0.5) * 2.0, vUv.y);
        float w = 0.62 * pow(max(0.0, p.y), 0.42) * pow(max(0.0, 1.0 - p.y), 0.75) * 1.5;
        float body = smoothstep(w, w * 0.35, abs(p.x));
        float core = smoothstep(w * 0.55, 0.0, abs(p.x)) * smoothstep(0.02, 0.25, p.y) * smoothstep(0.8, 0.3, p.y);
        vec3 c = mix(vec3(1.0, 0.32, 0.05), vec3(1.0, 0.78, 0.36), core) * (3.0 + 7.0 * core);
        c += vec3(0.05, 0.12, 0.6) * smoothstep(0.2, 0.0, p.y);
        float a = body * (0.92 + 0.08 * sin(uTime * 13.0 + vS * 20.0));
        gl_FragColor = vec4(c, a);${OUT}
      }`,
  });
  const m = new THREE.Mesh(g, mat);
  m.frustumCulled = false;
  m.renderOrder = 5;
  return m;
}

// A shaft of light: thin see-through sheets inside the window's outline, swept
// along the sun. Many faint sheets with soft edges read as lit, dusty air.
function shaft({ corners, along, colour, strength = 0.12, sheets = 7 }, fromBlender) {
  const [a, b, c, d] = corners.map(fromBlender); // round the outline
  const sweep = fromBlender(along);
  const pos = [];
  const uv = [];
  const index = [];
  const sheet = (p, q) => {
    const k = pos.length / 3;
    for (const [v, s, t] of [[p, 0, 0], [q, 1, 0], [q.clone().add(sweep), 1, 1], [p.clone().add(sweep), 0, 1]]) { pos.push(v.x, v.y, v.z); uv.push(s, t); }
    index.push(k, k + 1, k + 2, k, k + 2, k + 3);
  };
  for (let i = 0; i < sheets; i++) {
    const t = (i + 0.5) / sheets;
    sheet(a.clone().lerp(b, t), d.clone().lerp(c, t));
    sheet(a.clone().lerp(d, t), b.clone().lerp(c, t));
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(index);
  g.computeVertexNormals();
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
    uniforms: { ...shared, colour: { value: new THREE.Vector3(...colour).multiplyScalar(strength / sheets) } },
    vertexShader: /* glsl */`
      varying vec2 vUv; varying vec3 vP, vN;
      void main() { vUv = uv; vP = position; vN = normal; gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.0); }`,
    fragmentShader: /* glsl */`
      varying vec2 vUv; varying vec3 vP, vN; uniform vec3 colour; uniform float uTime; uniform sampler2D uNoise;
      void main() {
        vec3 v = cameraPosition - vP;
        float far = length(v);
        float face = abs(dot(normalize(vN), v / max(far, 0.01)));
        float dust = texture2D(uNoise, vP.xy * 0.13 + vec2(uTime * 0.004, 0.0)).r * 0.8 + texture2D(uNoise, vP.zy * 0.29 - uTime * 0.003).r * 0.7;
        float edge = smoothstep(0.0, 0.3, vUv.x) * smoothstep(1.0, 0.7, vUv.x);
        float along = clamp(1.0 - vUv.y, 0.0, 1.0);
        float a = along * sqrt(along) * smoothstep(0.0, 0.03, vUv.y) * edge * smoothstep(0.05, 0.6, face) * dust * smoothstep(0.4, 3.0, far);
        gl_FragColor = vec4(colour, clamp(a, 0.0, 4.0));${OUT}
      }`,
  });
  const m = new THREE.Mesh(g, mat);
  m.renderOrder = 3;
  return m;
}

// Falling petals: tumbling flat ovals.
function petals({ count, box, colour, size = 0.035, fall = 0.35 }, fromBlender) {
  const g = instanced(new THREE.CircleGeometry(1, 6), 'seed', seeds(count));
  const { min: lo, max } = boxOf(box, fromBlender);
  const mat = new THREE.ShaderMaterial({
    side: THREE.DoubleSide,
    uniforms: { uTime: shared.uTime, lo: { value: lo }, span: { value: max.clone().sub(lo) }, colour: { value: new THREE.Vector3(...colour) }, size: { value: size }, fall: { value: fall } },
    vertexShader: /* glsl */`
      attribute vec4 seed; uniform float uTime, size, fall; uniform vec3 lo, span; varying float vL;
      void main() {
        float t = uTime * (0.6 + 0.7 * seed.w);
        vec3 p = seed.xyz * span;
        p.y -= t * fall; p.x += sin(t * 0.9 + seed.w * 40.0) * 0.5 + t * 0.12; p.z += cos(t * 0.7 + seed.x * 40.0) * 0.4;
        p = mod(p, span) + lo;
        float r1 = t * 2.1 + seed.y * 6.3, r2 = t * 1.3 + seed.z * 6.3;
        vec3 q = position * vec3(1.0, 0.7, 1.0) * size;
        q = vec3(q.x, q.y * cos(r1), q.y * sin(r1));
        q = vec3(q.x * cos(r2) + q.z * sin(r2), q.y, -q.x * sin(r2) + q.z * cos(r2));
        vL = 0.7 + 0.5 * abs(cos(r1)) + 0.2 * seed.x;
        gl_Position = projectionMatrix * viewMatrix * vec4(p + q, 1.0);
      }`,
    fragmentShader: `uniform vec3 colour; varying float vL; void main() { gl_FragColor = vec4(colour * vL, 1.0);${OUT} }`,
  });
  const m = new THREE.Mesh(g, mat);
  m.frustumCulled = false;
  return m;
}

// Koi: one lathe-like body, swum round lazy loops by the vertex shader.
function koi({ count, rx, ry, z, light }) {
  const rings = 14;
  const around = 8;
  const pos = [];
  const index = [];
  const width = (t) => 0.115 * Math.sin(Math.PI * Math.min(1, t * 1.08 + 0.05)) ** 0.7 * (1 - 0.55 * t);
  for (let i = 0; i <= rings; i++) {
    const t = i / rings;
    const w = width(t);
    for (let j = 0; j < around; j++) {
      const a = (j / around) * Math.PI * 2;
      pos.push(0.5 - t * 0.85, Math.sin(a) * w * 0.85, Math.cos(a) * w);
    }
  }
  for (let i = 0; i < rings; i++) for (let j = 0; j < around; j++) {
    const a = i * around + j; const b = i * around + ((j + 1) % around);
    index.push(a, b, a + around, b, b + around, a + around);
  }
  const fin = (pts) => { const k = pos.length / 3; pts.forEach((p) => pos.push(...p)); for (let i = 1; i < pts.length - 1; i++) index.push(k, k + i, k + i + 1); };
  fin([[-0.3, 0, 0], [-0.62, 0.02, 0.17], [-0.52, 0, 0], [-0.62, 0.02, -0.17]]); // tail
  fin([[0.24, -0.02, 0.09], [0.1, -0.03, 0.26], [0.1, -0.02, 0.1]]);
  fin([[0.24, -0.02, -0.09], [0.1, -0.03, -0.26], [0.1, -0.02, -0.1]]);
  const body = new THREE.BufferGeometry();
  body.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  body.setIndex(index);
  const g = instanced(body, 'seed', seeds(count));
  const mat = new THREE.ShaderMaterial({
    side: THREE.DoubleSide,
    uniforms: { ...shared, r: { value: new THREE.Vector3(rx, ry, z) }, light: { value: new THREE.Vector3(...(light ?? [1, 1, 1])) } },
    vertexShader: /* glsl */`
      attribute vec4 seed; uniform float uTime; uniform vec3 r; varying vec3 vP; varying float vS;
      vec2 path(float t) {
        float k = 0.35 + 0.55 * seed.x;
        return vec2(cos(t) * r.x * k + 0.35 * sin(t * 2.7 + seed.y * 6.0), sin(t) * r.y * k + 0.3 * cos(t * 2.1 + seed.z * 6.0));
      }
      void main() {
        vP = position; vS = seed.w;
        float dir = seed.y > 0.4 ? 1.0 : -1.0;
        float t = dir * uTime * (0.05 + 0.05 * seed.z) + seed.w * 6.283;
        vec2 c = path(t), f = normalize(path(t + dir * 0.03) - c);
        vec3 p = position * (0.55 + 0.4 * seed.z);
        p.z += sin(uTime * (3.0 + 2.0 * seed.x) + position.x * 7.0 + seed.w * 20.0) * 0.045 * (0.6 - position.x);
        vec3 w = vec3(c.x + p.x * f.x - p.z * f.y, r.z - 0.05 * seed.x + p.y, c.y + p.x * f.y + p.z * f.x);
        gl_Position = projectionMatrix * viewMatrix * vec4(w, 1.0);
      }`,
    fragmentShader: /* glsl */`
      uniform vec3 light; uniform sampler2D uNoise; varying vec3 vP; varying float vS;
      void main() {
        float patch1 = smoothstep(0.46, 0.54, texture2D(uNoise, vP.xz * 0.9 + vS * 7.0).r);
        vec3 a = vS > 0.75 ? vec3(0.9, 0.55, 0.12) : vec3(0.93, 0.9, 0.84);
        vec3 b = vS > 0.35 ? vec3(0.92, 0.22, 0.03) : vec3(0.06, 0.05, 0.05);
        gl_FragColor = vec4(mix(a, b, patch1) * light * (0.6 + 3.0 * max(vP.y, 0.0)), 1.0);${OUT}
      }`,
  });
  const m = new THREE.Mesh(g, mat);
  m.frustumCulled = false;
  return m;
}

// Chimney smoke or steam: soft cards that rise, grow and fade.
function smoke({ at, count = 26, rise = 0.6, spread = 0.5, size = 0.6, colour, opacity = 0.35, drift = [0.2, 0, 0], life = 6 }, fromBlender) {
  const g = instanced(new THREE.PlaneGeometry(1, 1), 'seed', seeds(count));
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false,
    uniforms: {
      ...shared, at: { value: fromBlender(at) }, colour: { value: new THREE.Vector3(...colour) }, drift: { value: fromBlender(drift) },
      p: { value: new THREE.Vector4(rise, spread, size, opacity) }, life: { value: life },
    },
    vertexShader: /* glsl */`
      attribute vec4 seed; uniform float uTime, life; uniform vec3 at, drift; uniform vec4 p; varying vec2 vUv; varying float vA, vS;
      void main() {
        vUv = uv; vS = seed.w;
        float t = fract(uTime / life + seed.x);
        vec3 c = at + vec3(0.0, p.x * life * t, 0.0) + drift * life * t * t + (seed.yzw - 0.5) * p.y * t * 2.0 * vec3(1.0, 0.3, 1.0);
        vA = smoothstep(0.0, 0.12, t) * (1.0 - t) * p.w;
        float s = p.z * (0.35 + 1.8 * t), r = seed.y * 6.3 + t * (seed.z - 0.5) * 2.0;
        vec2 q = mat2(cos(r), sin(r), -sin(r), cos(r)) * position.xy * s;
        vec4 v = viewMatrix * vec4(c, 1.0);
        v.xy += q;
        gl_Position = projectionMatrix * v;
      }`,
    fragmentShader: /* glsl */`
      varying vec2 vUv; varying float vA, vS; uniform vec3 colour; uniform sampler2D uNoise;
      void main() {
        float d = length(vUv - 0.5) * 2.0;
        float n = texture2D(uNoise, vUv * 0.5 + vS * 3.0).r;
        gl_FragColor = vec4(colour, vA * smoothstep(1.0, 0.1, d + (n - 0.5) * 0.7));${OUT}
      }`,
  });
  const m = new THREE.Mesh(g, mat);
  m.frustumCulled = false;
  m.renderOrder = 4;
  return m;
}

// Coloured bulbs that fade in and out one by one.
function bulbs(list, fromBlender, px) {
  const pos = []; const col = []; const seed = [];
  for (const [x, y, z, r, g, b] of list) { const p = fromBlender([x, y, z]); pos.push(p.x, p.y, p.z); col.push(r, g, b); seed.push(rnd()); }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('tone', new THREE.Float32BufferAttribute(col, 3));
  geo.setAttribute('seed', new THREE.Float32BufferAttribute(seed, 1));
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: { uTime: shared.uTime, px },
    vertexShader: /* glsl */`
      attribute vec3 tone; attribute float seed; uniform float uTime, px; varying vec3 vC;
      void main() {
        vec4 v = viewMatrix * vec4(position, 1.0);
        v.z += 0.06;
        gl_Position = projectionMatrix * v;
        gl_PointSize = 0.15 * px / -v.z;
        vC = tone * (0.55 + 0.45 * sin(uTime * (0.8 + seed) + seed * 40.0));
      }`,
    fragmentShader: /* glsl */`
      varying vec3 vC;
      void main() {
        float d = length(gl_PointCoord - 0.5) * 2.0;
        gl_FragColor = vec4(vC * (smoothstep(0.28, 0.2, d) * 9.0 + pow(max(0.0, 1.0 - d), 3.0) * 1.4), 1.0);${OUT}
      }`,
  });
  const points = new THREE.Points(geo, mat);
  points.frustumCulled = false;
  points.renderOrder = 4;
  return points;
}

export class Live {
  constructor(scene, spec = {}, fromBlender, quality, camera) {
    this.camera = camera;
    this.px = { value: 800 };
    this.pixels = () => innerHeight; // height of the picture being drawn; main.js asks Post
    this.group = new THREE.Group();
    const add = (o) => { this.group.add(o); return o; };
    const some = (p) => ({ ...p, count: Math.ceil(p.count * quality.particles) });
    const live = spec.live ?? {};
    if (spec.sky) this.sky = add(makeSky(spec.sky, fromBlender));
    if (live.koi) add(koi(live.koi));
    for (const w of live.water ?? []) (this.waters ??= []).push(add(makeWater(w, fromBlender, quality)));
    if (live.flames?.length) add(flames(live.flames, fromBlender));
    for (const s of live.shafts ?? []) add(shaft(s, fromBlender));
    for (const p of live.particles ?? []) add(particles(some(p), fromBlender, this.px));
    for (const p of live.petals ?? []) add(petals(some(p), fromBlender));
    for (const s of live.smoke ?? []) add(smoke(s, fromBlender));
    for (const b of live.birds ?? []) add(birds(b, fromBlender));
    for (const s of live.shoals ?? []) add(shoal(some(s), fromBlender));
    for (const j of live.jellies ?? []) add(jellies(j, fromBlender));
    if (live.bulbs) add(bulbs(live.bulbs, fromBlender, this.px));
    shared.uWind.value = live.wind ?? 1;
    if (live.caustics) {
      const { strength, scale, sun } = live.caustics;
      const s = fromBlender(sun);
      shared.uCaustic.value.set(strength, scale, s.x / s.y, s.z / s.y);
    }
    scene.add(this.group);
    this.time = 40; // start mid-breeze, particles spread out
  }

  // Give up real reflections when frames get slow.
  simplify() { for (const w of this.waters ?? []) w.mirror = false; }

  update(dt) {
    if (!reducedMotion()) this.time += dt;
    shared.uTime.value = this.time;
    this.px.value = this.pixels() / (2 * Math.tan(THREE.MathUtils.degToRad(this.camera.fov / 2)));
  }
}
