// Shared by the effects in live.js and creatures.js: one small shape drawn many
// times, each copy with its own random numbers.
import * as THREE from 'three';

// The end of every effect's fragment shader.
export const OUT = `
  #include <tonemapping_fragment>
  #include <colorspace_fragment>`;

// One repeatable stream of random numbers for everything that moves.
export const rnd = (() => { let s = 7; return () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; })();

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

// Distance fade into the palace's fog, for shaders that draw their own colour.
export const HAZE = `
  uniform vec3 uHaze;
  uniform vec2 uHazeRange;
  float haze(float far) { return smoothstep(uHazeRange.x, uHazeRange.y, far); }`;
