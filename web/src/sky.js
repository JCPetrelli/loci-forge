// The sky: a dome drawn by a shader. Day has a sun glow and soft clouds,
// dusk has stars and a moon; both can carry ridges of hills on the horizon.
import * as THREE from 'three';
import { shared } from './materials.js';

const V = (a) => new THREE.Vector3(...a);

export function makeSky(spec, fromBlender) {
  const sun = fromBlender(spec.sun ?? [0, 0, 1]).normalize();
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    fog: false,
    uniforms: {
      ...shared,
      zenith: { value: V(spec.zenith) },
      horizon: { value: V(spec.horizon) },
      glow: { value: V(spec.glow ?? [0, 0, 0]) },
      disk: { value: V(spec.disk ?? [0, 0, 0]) },
      diskSize: { value: Math.cos(THREE.MathUtils.degToRad(spec.diskSize ?? 1.2)) },
      sun: { value: sun },
      clouds: { value: spec.clouds ?? 0 },
      cloudColour: { value: V(spec.cloudColour ?? [1, 1, 1]) },
      stars: { value: spec.stars ?? 0 },
      hills: { value: spec.hills ?? 0 },
      hillNear: { value: V(spec.hillNear ?? [0.1, 0.1, 0.1]) },
      hillFar: { value: V(spec.hillFar ?? [0.3, 0.3, 0.3]) },
      trees: { value: spec.trees ?? 1 }, // a tooth of tree tops on the near ridge
      snowLine: { value: spec.snowLine ?? 0 },
    },
    vertexShader: /* glsl */`
      varying vec3 vDir;
      void main() {
        vDir = position;
        vec4 p = projectionMatrix * mat4(mat3(modelViewMatrix)) * vec4(position, 1.0);
        gl_Position = p.xyww * vec4(1.0, 1.0, 0.99999, 1.0);
      }`,
    fragmentShader: /* glsl */`
      varying vec3 vDir;
      uniform float uTime, diskSize, clouds, stars, hills, trees, snowLine;
      uniform sampler2D uNoise;
      uniform vec3 zenith, horizon, glow, disk, sun, cloudColour, hillNear, hillFar;
      float n(vec2 p) { return texture2D(uNoise, p).r; }
      // For things that go round the horizon: a fixed level, as the angle jumps
      // back to its start in the west. Angles may only be scaled by eighths.
      float n0(vec2 p) { return textureLod(uNoise, p, 0.0).r; }
      float ridge(float a, float seed, float rough) {
        return n0(vec2(a * 0.125 + seed, seed)) * 0.6 + n0(vec2(a * 0.375 + seed, seed * 1.7)) * 0.28 + n0(vec2(a * 0.875 + seed, seed * 2.3)) * rough;
      }
      void main() {
        vec3 d = normalize(vDir);
        float h = max(d.y, 0.0);
        vec3 col = mix(horizon, zenith, pow(h, 0.55));
        float s = max(dot(d, sun), 0.0);
        col += glow * (pow(s, 6.0) * 0.35 + pow(s, 48.0) * 0.6) ;
        if (stars > 0.0) {
          vec3 q = floor(d * 190.0);
          float r = fract(sin(dot(q, vec3(12.99, 78.23, 37.72))) * 43758.55);
          vec3 f = fract(d * 190.0) - 0.5;
          col += stars * step(0.9975, r) * smoothstep(0.45, 0.05, length(f)) * (0.6 + 0.4 * sin(uTime * 2.0 + r * 900.0)) * smoothstep(0.08, 0.5, h);
        }
        if (clouds > 0.0 && d.y > 0.01) {
          vec2 p = d.xz / (d.y + 0.18) * 0.09 + uTime * 0.0006;
          float c = n(p) * 0.55 + n(p * 2.3 + 0.2) * 0.3 + n(p * 5.1) * 0.15;
          c = smoothstep(1.0 - clouds, 1.0 - clouds + 0.42, c) * smoothstep(0.01, 0.2, d.y);
          col = mix(col, cloudColour * (0.8 + 0.5 * pow(s, 3.0)), c * 0.85);
        }
        float moon = smoothstep(diskSize, mix(diskSize, 1.0, 0.25), dot(d, sun));
        vec3 side = d - sun * dot(d, sun);
        col += disk * moon * (0.78 + 0.3 * n(side.xy * 9.0 + side.z * 5.0));
        if (hills > 0.0) {
          float a = atan(d.z, d.x);
          a = a * 1.2732395; // wraps: 8 units round
          float e = d.y / max(length(d.xz), 1e-3);
          float far = 0.03 + hills * ridge(a, 0.13, 0.14);
          float tree = a * 46.0; // tree tops: a tooth of random height each
          float tooth = (1.0 - abs(fract(tree) * 2.0 - 1.0)) * (0.35 + 0.65 * n0(vec2(floor(tree) * 137.0 / 368.0, 0.71)));
          float near = 0.01 + hills * 0.5 * ridge(a + 3.3, 0.57, 0.08) + 0.014 * trees * tooth;
          float snow = n0(vec2(a * 2.25 + e * 2.1, e * 1.7)) * 0.6 + n0(vec2(a * 5.125 - e * 6.0, e * 3.0)) * 0.4;
          vec3 fc = mix(hillFar * 0.5, hillFar, smoothstep(0.38, 0.6, snow + snowLine * e * 2.0));
          col = mix(col, mix(fc, horizon, 0.35), smoothstep(far + 0.004, far - 0.004, e));
          vec3 nc = mix(hillNear * 0.45, hillNear, smoothstep(0.25, 0.8, textureLod(uNoise, vec2(a * 17.0, e * 4.0), 1.5).r * 0.6 * trees + n0(vec2(a * 3.0, e * 5.0)) * (1.0 - 0.6 * trees)));
          col = mix(col, mix(nc, horizon, 0.12), smoothstep(near + 0.004, near - 0.004, e));
        }
        gl_FragColor = vec4(col, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  });
  const dome = new THREE.Mesh(new THREE.SphereGeometry(100, 48, 32), mat);
  dome.frustumCulled = false;
  dome.renderOrder = -10;
  return dome;
}
