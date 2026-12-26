// Still water with real reflections: the scene mirrored in the surface, bent by
// slow ripples, over a dark see-through bottom. On low quality it reflects
// the sky colour only.
import * as THREE from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { shared } from './materials.js';

const vertexShader = /* glsl */`
  uniform mat4 textureMatrix;
  varying vec4 vProj;
  varying vec3 vPos;
  void main() {
    vProj = textureMatrix * vec4(position, 1.0);
    vPos = (modelMatrix * vec4(position, 1.0)).xyz;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  }`;

const fragmentShader = /* glsl */`
  uniform vec3 color, sky, sunDir, sunColor;
  uniform sampler2D tDiffuse, uNoise;
  uniform float uTime, mirror, ripple, tint;
  varying vec4 vProj;
  varying vec3 vPos;
  float h(vec2 p) {
    return texture2D(uNoise, p * 0.21 + uTime * vec2(0.006, 0.004)).r + texture2D(uNoise, p * 0.47 - uTime * vec2(0.009, -0.007)).r * 0.6
      + texture2D(uNoise, p * 1.3 + uTime * vec2(-0.02, 0.016)).r * 0.16;
  }
  void main() {
    vec2 p = vPos.xz;
    float e = 0.05;
    vec3 n = normalize(vec3((h(p - vec2(e, 0.0)) - h(p + vec2(e, 0.0))) * ripple, 1.0, (h(p - vec2(0.0, e)) - h(p + vec2(0.0, e))) * ripple));
    vec3 v = normalize(cameraPosition - vPos);
    float f = 0.03 + 0.97 * pow(1.0 - max(dot(v, n), 0.0), 5.0);
    vec4 q = vProj;
    q.xy += n.xz * q.w * 0.35;
    vec3 r = mix(sky, texture2DProj(tDiffuse, q).rgb, mirror);
    float s = pow(max(dot(reflect(-v, n), sunDir), 0.0), 420.0);
    float a = clamp(f * 1.15 + tint, 0.0, 1.0);
    gl_FragColor = vec4(mix(color, r, clamp(f * 1.6 + 0.06, 0.0, 1.0)) + sunColor * s, clamp(a + s, 0.0, 1.0));
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }`;

// spec: outline [[x, y] ...] in Blender coordinates, z, colour, sky, sun, sunColour.
export function makeWater(spec, fromBlender, quality) {
  const shape = new THREE.Shape(spec.outline.map(([x, y]) => new THREE.Vector2(x, y)));
  const geometry = new THREE.ShapeGeometry(shape);
  const shader = {
    name: 'LociWater',
    vertexShader,
    fragmentShader,
    uniforms: {
      color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null },
      sky: { value: new THREE.Vector3() }, sunDir: { value: new THREE.Vector3() }, sunColor: { value: new THREE.Vector3() },
      mirror: { value: quality.mirror ? 1 : 0 }, ripple: { value: spec.ripple ?? 0.25 }, tint: { value: spec.tint ?? 0.45 },
      uTime: { value: 0 }, uNoise: { value: null },
    },
  };
  const size = 768;
  const water = new Reflector(geometry, { shader, textureWidth: size, textureHeight: size, clipBias: 0.002, multisample: 2 });
  const u = water.material.uniforms;
  u.uTime = shared.uTime;
  u.uNoise = shared.uNoise;
  u.color.value = new THREE.Vector3(...spec.colour);
  u.sky.value.set(...(spec.sky ?? [0.4, 0.5, 0.6]));
  u.sunDir.value.copy(fromBlender(spec.sun ?? [0, 0, 1])).normalize();
  u.sunColor.value.set(...(spec.sunColour ?? [0, 0, 0]));
  water.material.transparent = true;
  water.material.depthWrite = false;
  water.rotation.x = -Math.PI / 2;
  water.position.y = spec.z;
  water.renderOrder = 0.5;
  const mirror = water.onBeforeRender;
  water.mirror = quality.mirror;
  // The Reflector draws the scene again for each view of it: skip that when it
  // is off, and never mirror inside a mirror or the probe.
  water.onBeforeRender = function (renderer, scene, camera) {
    u.mirror.value = this.mirror && camera.isPerspectiveCamera && camera.userData.main ? 1 : 0;
    if (u.mirror.value) {
      const tone = renderer.toneMapping;
      renderer.toneMapping = THREE.NoToneMapping;
      mirror.call(this, renderer, scene, camera);
      renderer.toneMapping = tone;
    }
  };
  return water;
}
