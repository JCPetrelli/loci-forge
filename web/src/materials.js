// Materials for baked palaces. Blender bakes only the light (light_<i>.webp,
// HDR stored against a range) and the direction it comes from (dir_<i>.webp);
// colour, bumps and gloss come from small tiling textures. Reflections come
// from a probe rendered inside the palace once at load.
//
// Mesh extras written by the exporter: loci_mat (recipe name in palace.json),
// loci_light (lightmap index), loci_foliage, loci_collider, loci_nocollide.
import * as THREE from 'three';
import { loadTexture } from './quality.js';

// Shared by every material; live.js moves the time.
export const shared = {
  uTime: { value: 0 },
  uWind: { value: 1 },
  uNoise: { value: null },
  uProbe: { value: new THREE.Vector3() },
  uBoxMin: { value: new THREE.Vector3() },
  uBoxMax: { value: new THREE.Vector3() },
  uHaze: { value: new THREE.Vector3() }, // the fog, for shaders that draw their own
  uHazeRange: { value: new THREE.Vector2(1e5, 2e5) },
  uCaustic: { value: new THREE.Vector4(0, 1, 0, 0) }, // strength, scale, sun slant x and z (under water)
  uLightRef: { value: 1 }, // light level at which reflections reach full strength
};

// A Blender box [x0, y0, z0, x1, y1, z1] as three.js corners.
export function boxOf(box, fromBlender) {
  const a = fromBlender(box.slice(0, 3));
  const b = fromBlender(box.slice(3));
  return { min: a.clone().min(b), max: a.clone().max(b) };
}

// A small tiling noise texture: slow variation that hides texture repeats.
function noiseTexture() {
  const n = 128;
  const data = new Uint8Array(n * n * 4);
  const layer = (cells, seed) => {
    const g = new Float32Array(cells * cells);
    let s = seed;
    for (let i = 0; i < g.length; i++) { s = (s * 16807) % 2147483647; g[i] = s / 2147483647; }
    return (x, y) => {
      const u = (x / n) * cells; const v = (y / n) * cells;
      const i = Math.floor(u); const j = Math.floor(v);
      const f = (t) => t * t * (3 - 2 * t);
      const a = f(u - i); const b = f(v - j);
      const at = (p, q) => g[((q % cells) * cells) + (p % cells)];
      return (at(i, j) * (1 - a) + at(i + 1, j) * a) * (1 - b) + (at(i, j + 1) * (1 - a) + at(i + 1, j + 1) * a) * b;
    };
  };
  const octaves = [layer(6, 11), layer(13, 23), layer(29, 37), layer(61, 53)];
  for (let y = 0; y < n; y++) {
    for (let x = 0; x < n; x++) {
      const v = octaves[0](x, y) * 0.46 + octaves[1](x, y) * 0.28 + octaves[2](x, y) * 0.16 + octaves[3](x, y) * 0.1;
      const k = (y * n + x) * 4;
      data[k] = Math.min(255, Math.max(0, (v - 0.5) * 1.9 * 255 + 127));
      data[k + 1] = octaves[2](x, y) * 255;
      data[k + 2] = octaves[3](x, y) * 255;
      data[k + 3] = 255;
    }
  }
  const t = new THREE.DataTexture(data, n, n);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.magFilter = THREE.LinearFilter;
  t.generateMipmaps = true;
  t.needsUpdate = true;
  return t;
}

const PARS = /* glsl */`
  varying vec3 vLociPos;
  varying vec2 vLociUv;
  uniform sampler2D uNoise;
  uniform float uMacro, uLightRef;
  #ifdef LOCI_CAUSTIC
    uniform vec4 uCaustic;
    uniform float uTime;
    float lociRipple(vec2 p, float t) { // bright lines where two sheets of noise cross their middle
      float a = texture2D(uNoise, p * 0.13 + vec2(t * 0.011, t * 0.007)).g + 0.5 * texture2D(uNoise, p * 0.21 - t * 0.012).b;
      float b = texture2D(uNoise, p.yx * 0.12 - vec2(t * 0.009, -t * 0.012)).g + 0.5 * texture2D(uNoise, p.yx * 0.23 + t * 0.01).b;
      return pow(1.0 - min(1.0, abs(a - b) * 2.6), 5.0);
    }
  #endif
  uniform vec3 uProbe, uBoxMin, uBoxMax;
  #ifdef LOCI_DIR
    uniform sampler2D uDirMap;
  #endif
  #ifdef LOCI_BLEND
    uniform sampler2D uBlendMap;
    uniform sampler2D uBlendNormal;
    uniform vec3 uBlendTint;
    uniform vec4 uBlend; // metres per tile, amount, up, sharpness
    uniform vec2 uBlend2; // roughness, noise scale
  #endif
  float lociMask = 0.0;
  float lociAo = 1.0;
  float lociNoise(vec3 p) {
    return texture2D(uNoise, p.xz * 0.11 + p.y * 0.073).r * 0.6 + texture2D(uNoise, p.zy * 0.17 + p.x * 0.05 + 0.37).r * 0.4;
  }
`;

const MAP = /* glsl */`
  #ifdef USE_MAP
    diffuseColor *= texture2D(map, vMapUv);
  #endif
  float lociVar = lociNoise(vLociPos);
  diffuseColor.rgb *= 1.0 + uMacro * (lociVar - 0.5) * 2.0;
  #ifdef LOCI_BLEND
    float lociFacing = inverseTransformDirection(normalize(vNormal), viewMatrix).y;
    float bn = lociNoise(vLociPos * uBlend2.y + 3.1);
    float want = mix(1.0, smoothstep(0.35, 0.8, lociFacing), uBlend.z);
    lociMask = smoothstep(0.5 - uBlend.w, 0.5 + uBlend.w, bn * 0.7 + (uBlend.y * want - 0.5) + 0.15) * step(0.001, want);
    vec2 bUv = mix(vLociUv, vLociPos.xz, step(0.5, uBlend.z)) / uBlend.x;
    vec3 bCol = texture2D(uBlendMap, bUv).rgb * uBlendTint;
    diffuseColor.rgb = mix(diffuseColor.rgb, bCol, lociMask);
  #endif
`;

const ROUGH = /* glsl */`
  float roughnessFactor = roughness;
  float lociMetal = 1.0;
  #ifdef USE_ROUGHNESSMAP
    vec4 lociArm = texture2D(roughnessMap, vRoughnessMapUv);
    roughnessFactor *= lociArm.g;
    #ifndef LOCI_ROUGH_ONLY // some models ship a grey roughness map, not occlusion/roughness/metal
      lociMetal = lociArm.b;
      lociAo = lociArm.r;
    #endif
  #endif
  roughnessFactor = clamp(roughnessFactor * (1.0 + uMacro * (0.5 - lociVar)), 0.03, 1.0);
  #ifdef LOCI_BLEND
    roughnessFactor = mix(roughnessFactor, uBlend2.x, lociMask);
  #endif
`;

const METAL = /* glsl */`
  float metalnessFactor = metalness;
  #ifdef LOCI_METALMAP
    metalnessFactor = lociMetal;
  #endif
  #ifdef LOCI_BLEND
    metalnessFactor *= 1.0 - lociMask;
  #endif
`;

const NORMAL = /* glsl */`
  #ifdef USE_NORMALMAP_TANGENTSPACE
    vec3 mapN = texture2D(normalMap, vNormalMapUv).xyz * 2.0 - 1.0;
    #ifdef LOCI_BLEND
      mapN = mix(mapN, texture2D(uBlendNormal, bUv).xyz * 2.0 - 1.0, lociMask);
    #endif
    mapN.xy *= normalScale;
    normal = normalize(tbn * mapN);
  #endif
`;

const LIGHT = /* glsl */`
  vec3 lociLight = vec3(0.0);
  #ifdef USE_LIGHTMAP
    lociLight = texture2D(lightMap, vLightMapUv).rgb * lightMapIntensity;
    #ifdef LOCI_DIR
      vec3 lociD = texture2D(uDirMap, vLightMapUv).xyz * 2.0 - 1.0;
      vec3 lociBend = inverseTransformDirection(normal, viewMatrix) - inverseTransformDirection(nonPerturbedNormal, viewMatrix);
      lociLight *= clamp(1.0 + dot(lociD, lociBend) * 1.7, 0.2, 2.6);
    #endif
    #ifdef LOCI_CAUSTIC
      float lociUp = smoothstep(-0.2, 0.7, inverseTransformDirection(normal, viewMatrix).y);
      float lociSun = smoothstep(0.35, 1.3, dot(lociLight, vec3(0.3, 0.59, 0.11)));
      vec2 lociAt = (vLociPos.xz - uCaustic.zw * vLociPos.y) * uCaustic.y;
      lociLight *= 1.0 + uCaustic.x * lociUp * lociSun * (2.4 * lociRipple(lociAt, uTime * 2.2) - 0.45);
    #endif
    lociLight *= mix(1.0, lociAo, 0.85);
    irradiance += lociLight * PI;
  #endif
  #ifdef USE_ENVMAP
    float lociShine = mix(1.0, lociAo, 0.6);
    #ifdef USE_LIGHTMAP // dark corners reflect less; glass has no lightmap and always shines
      lociShine *= mix(0.12, 1.0, smoothstep(0.0, uLightRef, dot(lociLight, vec3(0.3, 0.59, 0.11))));
    #endif
    radiance += getIBLRadiance(geometryViewDir, geometryNormal, material.roughness) * lociShine;
  #endif
`;

// Reflections meet the room's walls instead of floating at infinity.
const BOXED = THREE.ShaderChunk.envmap_physical_pars_fragment.replace(
  'vec4 envMapColor = textureCubeUV( envMap, envMapRotation * reflectVec, roughness );',
  `#ifdef LOCI_BOX
     vec3 lociT = max((uBoxMax - vLociPos) / reflectVec, (uBoxMin - vLociPos) / reflectVec);
     reflectVec = normalize(vLociPos + reflectVec * max(0.0, min(min(lociT.x, lociT.y), lociT.z)) - uProbe);
   #endif
   vec4 envMapColor = textureCubeUV( envMap, envMapRotation * reflectVec, roughness );`,
);

function patch(mat, uniforms, defines) {
  mat.defines = { ...mat.defines, ...defines };
  mat.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, shared, uniforms);
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vLociPos;\nvarying vec2 vLociUv;')
      .replace('#include <project_vertex>', `#include <project_vertex>
        vLociPos = (modelMatrix * vec4(transformed, 1.0)).xyz;
        #if defined(USE_MAP) || defined(USE_UV) || defined(USE_LIGHTMAP)
          vLociUv = uv;
        #endif`);
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <envmap_physical_pars_fragment>', `${PARS}\n${BOXED}`)
      .replace('#include <map_fragment>', MAP)
      .replace('#include <roughnessmap_fragment>', ROUGH)
      .replace('#include <metalnessmap_fragment>', METAL)
      .replace('#include <normal_fragment_maps>', NORMAL)
      .replace('#include <lights_fragment_maps>', LIGHT);
    if (defines.LOCI_GLASS) {
      shader.fragmentShader = shader.fragmentShader.replace('#include <opaque_fragment>', `
        float lociF = pow(1.0 - saturate(dot(normal, normalize(vViewPosition))), 4.0);
        diffuseColor.a = clamp(opacity + lociF * 0.5 + max3(totalSpecular) * 0.5, 0.0, 0.95);
        #include <opaque_fragment>`);
    }
  };
  mat.customProgramCacheKey = () => `loci:${Object.keys(defines).sort().join()}`;
  return mat;
}

export class Materials {
  constructor(info, base, quality) {
    this.info = info;
    this.base = base;
    this.quality = quality;
    this.cache = new Map();
    this.images = new Map();
    this.all = [];
    shared.uNoise.value ??= noiseTexture();
  }

  // Fetch every texture the palace names. `onStep(done, total)` for the loader.
  async load(version, onStep) {
    const { info, base, quality: q } = this;
    const jobs = [];
    const want = (key, url, options) => {
      if (this.images.has(key)) return;
      this.images.set(key, null);
      jobs.push(loadTexture(url, options).then((t) => { this.images.set(key, t); }));
    };
    (info.lights ?? []).forEach((l, i) => {
      const folder = l.small ? q.lights : ''; // a half-size copy, when the exporter made one
      want(`light${i}`, `${base}${folder}light_${i}.webp${version}`, { srgb: true });
      if (l.dir && q.direction) want(`dir${i}`, `${base}dir_${i}.webp${version}`, {});
    });
    const tiles = (spec) => {
      for (const k of spec?.maps ?? []) {
        if (q.plain && k !== 'd') continue;
        want(`${spec.asset}_${k}`, `assets/tex/${q.textures}${spec.asset}_${k}.webp${spec.v ? `?v=${spec.v}` : ''}`, { srgb: k === 'd', repeat: !spec.clamp, anisotropy: q.anisotropy });
      }
      if (spec?.blend && !q.plain) tiles(spec.blend);
    };
    Object.values(info.materials ?? {}).forEach(tiles);
    let done = 0;
    await Promise.all(jobs.map((j) => j.then(() => onStep?.(++done, jobs.length))));
  }

  // The same image at another scale: a clone shares the upload.
  tile(spec, k) {
    const image = this.images.get(`${spec.asset}_${k}`);
    if (!image) return null;
    const t = image.clone();
    t.repeat.setScalar(1 / (spec.scale || 1));
    t.needsUpdate = true;
    return t;
  }

  for(name, light) {
    const key = `${name}|${light}`;
    if (!this.cache.has(key)) this.cache.set(key, this.make(this.info.materials[name] ?? {}, light));
    return this.cache.get(key);
  }

  // Without a GPU: baked light times texture, no bumps, gloss or reflections.
  plain(spec, light, tint) {
    const mat = new THREE.MeshBasicMaterial({ color: tint, side: THREE.DoubleSide });
    if (spec.glass) return Object.assign(mat, { transparent: true, opacity: spec.opacity ?? 0.15, depthWrite: false });
    if (spec.emission) {
      mat.color.setRGB(...spec.emission, THREE.LinearSRGBColorSpace).multiplyScalar(spec.strength ?? 1);
      return mat;
    }
    mat.color.multiplyScalar(2);
    mat.vertexColors = true;
    mat.map = this.tile(spec, 'd');
    const map = light !== undefined && this.images.get(`light${light}`);
    if (map) {
      map.channel = 1;
      mat.lightMap = map;
      mat.lightMapIntensity = this.info.lights[light].range * Math.PI; // three divides by pi here
    }
    return mat;
  }

  make(spec, light) {
    const tint = new THREE.Color().setRGB(...(spec.tint ?? [1, 1, 1]), THREE.LinearSRGBColorSpace);
    if (this.quality.plain) return this.plain(spec, light, tint);
    if (spec.glass) {
      const mat = patch(new THREE.MeshStandardMaterial({
        color: tint, roughness: spec.rough ?? 0.05, metalness: 0, transparent: true, opacity: spec.opacity ?? 0.15,
        depthWrite: false, side: THREE.DoubleSide,
      }), { uMacro: { value: 0 } }, { LOCI_GLASS: 1, ...this.sceneDefines() });
      this.all.push(mat);
      return mat;
    }
    const mat = new THREE.MeshStandardMaterial({
      color: tint.multiplyScalar(2), // part tints are stored halved
      vertexColors: true,
      map: this.tile(spec, 'd'),
      normalMap: this.tile(spec, 'n'),
      roughnessMap: this.tile(spec, 'r'),
      roughness: spec.rough ?? 0.7,
      metalness: spec.metal ?? 0,
      side: THREE.DoubleSide,
    });
    // Green points up the image, v runs down it (as glTF does), and there are no tangents: flip it.
    mat.normalScale.set(spec.normal ?? 1, -(spec.normal ?? 1));
    if (spec.emission) {
      mat.emissive.setRGB(...spec.emission, THREE.LinearSRGBColorSpace);
      mat.emissiveIntensity = spec.strength ?? 1;
    }
    const defines = { ...this.sceneDefines() };
    const uniforms = { uMacro: { value: spec.macro ?? 0.15 } };
    if (spec.roughOnly) defines.LOCI_ROUGH_ONLY = 1;
    else if (spec.asset && spec.metal === undefined && spec.maps?.includes('r')) defines.LOCI_METALMAP = 1;
    const map = light !== undefined && this.images.get(`light${light}`);
    if (map) {
      map.channel = 1;
      mat.lightMap = map;
      mat.lightMapIntensity = this.info.lights[light].range;
      const dir = this.images.get(`dir${light}`);
      if (dir) { defines.LOCI_DIR = 1; uniforms.uDirMap = { value: dir }; }
    }
    if (spec.blend) {
      const b = spec.blend;
      defines.LOCI_BLEND = 1;
      Object.assign(uniforms, {
        uBlendMap: { value: this.images.get(`${b.asset}_d`) },
        uBlendNormal: { value: this.images.get(`${b.asset}_n`) },
        uBlendTint: { value: new THREE.Vector3(...(b.tint ?? [1, 1, 1])) },
        uBlend: { value: new THREE.Vector4(b.scale ?? 1, b.amount ?? 0.5, b.up ?? 0, b.sharp ?? 0.12) },
        uBlend2: { value: new THREE.Vector2(b.rough ?? 0.85, b.noise ?? 1) },
      });
    }
    this.all.push(mat);
    return patch(mat, uniforms, defines);
  }

  // Shader switches that hold for the whole palace.
  sceneDefines() {
    const scene = this.info.scene ?? {};
    return { ...(scene.probe?.box && { LOCI_BOX: 1 }), ...(scene.live?.caustics && { LOCI_CAUSTIC: 1 }) };
  }

  // Leaves: light and colour are on the vertices; alpha says how far the wind moves them.
  foliage() {
    const range = this.info.scene?.foliageRange ?? 1;
    const mat = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide });
    mat.color.setScalar(range);
    mat.onBeforeCompile = (shader) => {
      Object.assign(shader.uniforms, shared);
      shader.vertexShader = shader.vertexShader
        .replace('#include <common>', '#include <common>\nuniform float uTime, uWind;')
        .replace('#include <begin_vertex>', `#include <begin_vertex>
          #ifdef USE_COLOR_ALPHA
            float gust = 0.6 + 0.4 * sin(uTime * 0.35 + position.x * 0.2);
            float k = color.a * uWind * gust;
            transformed.x += k * (sin(uTime * 1.3 + position.x * 0.9 + position.z * 0.7) * 0.05 + sin(uTime * 3.7 + position.y * 4.0 + position.z * 3.0) * 0.012);
            transformed.z += k * (cos(uTime * 1.1 + position.z * 0.8 + position.y * 0.5) * 0.04 + cos(uTime * 4.1 + position.x * 5.0) * 0.012);
            transformed.y += k * sin(uTime * 2.3 + position.x * 2.0 + position.z * 2.0) * 0.015;
          #endif`);
    };
    return mat;
  }

  // Dress the exported meshes. Returns the ones you can bump into.
  apply(root) {
    const colliders = [];
    root.traverse((obj) => {
      if (!obj.isMesh) return;
      const u = { ...obj.parent?.userData, ...obj.userData };
      obj.userData = u;
      if (u.loci_collider) { obj.visible = false; colliders.push(obj); return; }
      if (u.loci_foliage) { obj.material = this.foliage(); return; }
      obj.material = this.for(u.loci_mat, u.loci_light);
      if (obj.material.transparent) obj.renderOrder = 1;
      if (!u.loci_nocollide) colliders.push(obj);
    });
    return colliders;
  }

  // Render the palace into a cube from the probe point, then let everything
  // (the mannequin too) reflect it.
  probe(renderer, scene, fromBlender) {
    const p = this.info.scene?.probe ?? { at: [0, 0, 2] };
    const at = fromBlender(p.at);
    shared.uProbe.value.copy(at);
    if (p.box) {
      const { min, max } = boxOf(p.box, fromBlender);
      shared.uBoxMin.value.copy(min);
      shared.uBoxMax.value.copy(max);
    }
    const lights = this.info.lights ?? [];
    shared.uLightRef.value = (lights.reduce((s, l) => s + l.mean, 0) / Math.max(1, lights.length)) * (p.ref ?? 0.8);
    const target = new THREE.WebGLCubeRenderTarget(this.quality.probe, { type: THREE.HalfFloatType, generateMipmaps: false });
    const cube = new THREE.CubeCamera(0.05, 300, target);
    cube.position.copy(at);
    scene.add(cube);
    const tone = renderer.toneMapping;
    renderer.toneMapping = THREE.NoToneMapping;
    cube.update(renderer, scene);
    renderer.toneMapping = tone;
    scene.remove(cube);
    const pmrem = new THREE.PMREMGenerator(renderer);
    this.env = pmrem.fromCubemap(target.texture).texture;
    pmrem.dispose();
    target.dispose();
    scene.environment = this.env;
    scene.environmentIntensity = p.strength ?? 1;
    for (const m of this.all) { m.envMap = this.env; m.envMapIntensity = p.strength ?? 1; m.needsUpdate = true; }
  }
}
