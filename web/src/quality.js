// How much the machine should draw. "low": phones, software rendering, or
// ?quality=low; it uses half-size textures and skips the costly extras.
import * as THREE from 'three';

const SOFTWARE = /swiftshader|llvmpipe|software/i;

export function pickQuality(renderer, params) {
  const asked = params.get('quality');
  const gl = renderer.getContext();
  const info = gl.getExtension('WEBGL_debug_renderer_info');
  const gpu = info ? gl.getParameter(info.UNMASKED_RENDERER_WEBGL) : '';
  const software = SOFTWARE.test(gpu);
  const touch = matchMedia('(pointer: coarse)').matches && !matchMedia('(pointer: fine)').matches;
  const low = asked ? asked === 'low' : software || touch;
  return {
    low,
    software,
    textures: low ? 's/' : '', // folder of the half-size copies
    plain: software, // baked light times texture, nothing more
    effects: !software, // post-processing (post.js)
    direction: !low, // bump detail in the baked light
    mirror: !low, // real reflections on water
    samples: low ? (software ? 0 : 2) : 4, // MSAA
    lights: low || (navigator.deviceMemory ?? 8) < 8 ? 's/' : '', // the same for the baked light
    probe: low ? 128 : 256,
    particles: low ? 0.35 : 1,
    pixelRatio: software ? 0.6 : low ? 1.5 : 2,
    anisotropy: low ? 2 : Math.min(8, renderer.capabilities.getMaxAnisotropy()),
  };
}

// An image as a texture, laid out the way glTF expects (first row on top).
export async function loadTexture(url, { srgb = false, repeat = false, anisotropy = 1 } = {}) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`${res.status} ${url}`);
  const blob = await res.blob();
  const options = { imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' };
  const bitmap = await createImageBitmap(blob, options);
  const t = new THREE.Texture(bitmap);
  t.flipY = false;
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  t.wrapS = t.wrapT = repeat ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping;
  t.anisotropy = anisotropy;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.needsUpdate = true;
  return t;
}
