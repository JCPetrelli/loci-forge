// Things that swim and fly: gulls, shoals of fish and jellyfish. Each kind is
// one small shape drawn many times, moved by its vertex shader.
import * as THREE from 'three';
import { OUT, instanced, seeds } from './live.js';
import { shared } from './materials.js';

function creatures(shape, count, uniforms, vertexShader, fragmentShader, options) {
  const mat = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { ...shared, ...uniforms }, vertexShader, fragmentShader, ...options });
  const mesh = new THREE.Mesh(instanced(shape, 'seed', seeds(count)), mat);
  mesh.frustumCulled = false;
  return mesh;
}

// A flat shape from [x, y, z] corners and triangles.
function flat(points, triangles) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(points.flat(), 3));
  g.setIndex(triangles.flat());
  return g;
}

const colourOf = (c) => ({ value: new THREE.Vector3(...c) });

// Gulls circling: long glides, a few wing beats now and then.
export function birds({ count, at, radius, size = 0.6, speed = 0.25, colour }, fromBlender) {
  const shape = flat([
    [0.42, 0, 0], [0.1, 0.02, 0.07], [0.1, 0.02, -0.07], [-0.3, 0, 0.03], [-0.3, 0, -0.03], [-0.46, 0, 0.09], [-0.46, 0, -0.09],
    [0.14, 0.02, 0.05], [-0.1, 0.02, 0.05], [0.2, 0.02, 0.55], [-0.02, 0.02, 0.55], [-0.14, 0, 1.2],
    [0.14, 0.02, -0.05], [-0.1, 0.02, -0.05], [0.2, 0.02, -0.55], [-0.02, 0.02, -0.55], [-0.14, 0, -1.2],
  ], [[0, 1, 2], [1, 3, 2], [2, 3, 4], [3, 5, 4], [4, 5, 6], [7, 9, 8], [8, 9, 10], [9, 11, 10], [12, 13, 14], [13, 15, 14], [14, 15, 16]]);
  return creatures(shape, count, { at: { value: fromBlender(at) }, p: { value: new THREE.Vector3(radius, size, speed) }, colour: colourOf(colour) }, /* glsl */`
    attribute vec4 seed; uniform float uTime; uniform vec3 at, p; varying float vTip, vLift;
    vec3 way(float t) {
      float r = p.x * (0.45 + 0.75 * seed.x);
      return vec3(cos(t) * r + sin(t * 0.37 + seed.y * 6.0) * r * 0.4, sin(t * 0.7 + seed.z * 9.0) * 1.6 + seed.y * 5.0, sin(t) * r + cos(t * 0.29) * r * 0.3);
    }
    void main() {
      float dir = seed.w > 0.5 ? 1.0 : -1.0;
      float t = dir * uTime * p.z * (0.8 + 0.4 * seed.z) + seed.w * 40.0;
      vec3 c = way(t), f = normalize(way(t + dir * 0.02) - c);
      vec3 side = normalize(cross(f, vec3(0.0, 1.0, 0.0)));
      float bank = dir * 0.35;
      vec3 up = normalize(cross(side, f) + side * bank);
      side = normalize(cross(f, up));
      float beat = smoothstep(0.2, 0.7, sin(uTime * 0.5 + seed.y * 30.0));
      float span = abs(position.z);
      float flap = sin(uTime * 7.5 + seed.x * 20.0) * beat * 0.75 + 0.16;
      float lift = span * flap * (1.0 + 0.4 * span) - 0.16 * span * span;
      vTip = smoothstep(0.85, 1.05, span); vLift = up.y;
      vec3 q = at + c + (f * position.x + side * position.z + up * (position.y + lift)) * p.y;
      gl_Position = projectionMatrix * viewMatrix * vec4(q, 1.0);
    }`, /* glsl */`
    uniform vec3 colour; varying float vTip, vLift;
    void main() { gl_FragColor = vec4(colour * mix(1.0, 0.12, vTip) * (gl_FrontFacing ? 1.0 : 0.72), 1.0);${OUT} }`);
}

// A shoal: many small fish on one winding path, each a little off it.
// `box` [x0, y0, z0, x1, y1, z1] is where the path winds.
export function shoal({ count, box, size = 0.16, speed = 0.16, spread = 0.8, colour, belly }, fromBlender) {
  const shape = flat([
    [0.5, 0, 0], [0.15, 0.17, 0.05], [0.15, 0.17, -0.05], [0.15, -0.17, 0.03], [0.15, -0.17, -0.03], [-0.32, 0.03, 0], [-0.32, -0.03, 0], [-0.55, 0.17, 0], [-0.46, 0, 0], [-0.55, -0.17, 0],
  ], [[0, 1, 3], [1, 5, 3], [3, 5, 6], [0, 4, 2], [2, 4, 5], [4, 6, 5], [0, 2, 1], [1, 2, 5], [5, 7, 8], [6, 8, 9], [5, 8, 6]]);
  const a = fromBlender(box.slice(0, 3)); const b = fromBlender(box.slice(3));
  const mid = a.clone().add(b).multiplyScalar(0.5); const half = b.clone().sub(a).multiplyScalar(0.5);
  half.set(Math.abs(half.x), Math.abs(half.y), Math.abs(half.z));
  return creatures(shape, count, { mid: { value: mid }, half_: { value: half }, p: { value: new THREE.Vector4(size, speed, spread, 0) }, colour: colourOf(colour), belly: colourOf(belly ?? colour) }, /* glsl */`
    attribute vec4 seed; uniform float uTime; uniform vec3 mid, half_; uniform vec4 p; varying float vUp, vSide; varying float vFar;
    vec3 way(float t) { return mid + half_ * vec3(sin(t), sin(t * 1.7 + 1.0) * 0.8, sin(t * 2.0 + 0.6)); }
    void main() {
      float t = uTime * p.y - seed.w * 0.55;
      vec3 c = way(t), f = normalize(way(t + 0.02) - c);
      vec3 off = (seed.xyz - 0.5) * 2.0;
      off *= p.z * (0.55 + 0.45 * sin(uTime * 0.4 + seed.w * 5.0));
      off += 0.08 * vec3(sin(uTime * 1.3 + seed.x * 30.0), sin(uTime * 1.1 + seed.y * 30.0), cos(uTime * 1.2 + seed.z * 30.0));
      vec3 side = normalize(cross(f, vec3(0.0, 1.0, 0.0))), up = cross(side, f);
      vec3 s = position * p.x * (0.7 + 0.6 * seed.y);
      s.z += sin(uTime * (9.0 + 4.0 * seed.x) + position.x * 5.0 + seed.w * 40.0) * 0.12 * p.x * (0.5 - position.x);
      vec3 q = c + off + f * s.x + up * s.y + side * s.z;
      vUp = position.y; vSide = seed.x; vFar = distance(q, cameraPosition);
      gl_Position = projectionMatrix * viewMatrix * vec4(q, 1.0);
    }`, /* glsl */`
    uniform vec3 colour, belly; varying float vUp, vSide, vFar; uniform vec3 uHaze; uniform vec2 uHazeRange;
    void main() {
      vec3 c = mix(belly, colour, smoothstep(-0.08, 0.1, vUp)) * (0.75 + 0.5 * vSide);
      gl_FragColor = vec4(mix(c, uHaze, smoothstep(uHazeRange.x, uHazeRange.y, vFar)), 1.0);${OUT}
    }`);
}

// Jellyfish: a pulsing bell with trailing arms, glowing a little.
export function jellies({ count, box, size = 0.4, colour }, fromBlender) {
  const points = []; const triangles = [];
  const rings = 7; const around = 18;
  for (let i = 0; i <= rings; i++) {
    const t = (i / rings) * 1.75;
    for (let j = 0; j < around; j++) {
      const a = (j / around) * Math.PI * 2;
      const r = Math.sin(t) * (1 + (i === rings ? 0.06 * Math.cos(a * 9) : 0));
      points.push([Math.cos(a) * r, Math.cos(t) * 0.8, Math.sin(a) * r]);
    }
  }
  for (let i = 0; i < rings; i++) for (let j = 0; j < around; j++) {
    const a = i * around + j; const b = i * around + ((j + 1) % around);
    triangles.push([a, b, a + around], [b, b + around, a + around]);
  }
  const strands = 12; const parts = 10;
  for (let k = 0; k < strands; k++) {
    const a = (k / strands) * Math.PI * 2; const inner = k % 3 === 0;
    const r = inner ? 0.2 : 0.86; const w = inner ? 0.09 : 0.018; const len = inner ? 2.2 : 3.4;
    const base = points.length;
    for (let i = 0; i <= parts; i++) {
      const t = i / parts;
      for (const s of [-1, 1]) points.push([Math.cos(a) * r - Math.sin(a) * w * s * (1 - 0.7 * t), -0.1 - t * len, Math.sin(a) * r + Math.cos(a) * w * s * (1 - 0.7 * t)]);
      if (i < parts) { const q = base + i * 2; triangles.push([q, q + 1, q + 2], [q + 1, q + 3, q + 2]); }
    }
  }
  const a = fromBlender(box.slice(0, 3)); const b = fromBlender(box.slice(3));
  const lo = a.clone().min(b); const span = a.clone().max(b).sub(lo);
  const mesh = creatures(flat(points, triangles), count, { lo: { value: lo }, span: { value: span }, size: { value: size }, colour: colourOf(colour) }, /* glsl */`
    attribute vec4 seed; uniform float uTime, size; uniform vec3 lo, span; varying float vRim, vDown, vFar, vTone;
    void main() {
      float s = size * (0.6 + 0.8 * seed.x), t = uTime * (0.9 + 0.5 * seed.y) + seed.w * 20.0;
      float beat = pow(0.5 + 0.5 * sin(t), 2.0);
      vec3 q = position;
      float low = clamp(-q.y, 0.0, 4.0);
      if (q.y > -0.15) { q.xz *= 1.0 - 0.24 * beat * smoothstep(0.8, -0.15, q.y); q.y *= 1.0 + 0.14 * beat; }
      else { q.xz *= 1.0 - 0.2 * beat; q.x += sin(t * 0.7 - low * 1.6 + position.z * 3.0) * 0.16 * low; q.z += cos(t * 0.6 - low * 1.4 + position.x * 3.0) * 0.14 * low; }
      vec3 c = lo + span * vec3(fract(seed.x + 0.02 * sin(uTime * 0.05 + seed.y * 9.0)), 0.5 + 0.42 * sin(uTime * 0.09 + seed.z * 20.0) , fract(seed.z + 0.02 * cos(uTime * 0.04 + seed.w * 9.0)));
      c.y += 0.1 * beat * s;
      q = c + q * s;
      vRim = smoothstep(0.55, -0.12, position.y); vDown = smoothstep(0.1, 3.4, low); vTone = seed.y; vFar = distance(q, cameraPosition);
      gl_Position = projectionMatrix * viewMatrix * vec4(q, 1.0);
    }`, /* glsl */`
    uniform vec3 colour; varying float vRim, vDown, vFar, vTone; uniform vec2 uHazeRange;
    void main() {
      vec3 c = mix(colour, colour.brg, vTone * 0.45) * (0.45 + 1.1 * vRim);
      gl_FragColor = vec4(c, (0.2 + 0.4 * vRim) * (1.0 - vDown) * (1.0 - smoothstep(uHazeRange.x, uHazeRange.y, vFar)));${OUT}
    }`, { transparent: true, depthWrite: false });
  mesh.renderOrder = 4;
  return mesh;
}
