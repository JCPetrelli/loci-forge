// Cut one big mesh into square cells that share its vertices, so the renderer
// can skip the ones out of view. Leaves come as a single mesh; whole gardens of
// them behind your back would otherwise be drawn every frame.
import * as THREE from 'three';

export function splitCells(mesh, size = 8, sway = 0.15) {
  const { index, attributes } = mesh.geometry;
  const at = attributes.position;
  const cells = new Map();
  for (let i = 0; i < index.count; i += 3) {
    const a = index.getX(i);
    const key = `${Math.floor(at.getX(a) / size)},${Math.floor(at.getZ(a) / size)}`;
    if (!cells.has(key)) cells.set(key, []);
    cells.get(key).push(a, index.getX(i + 1), index.getX(i + 2));
  }
  const p = new THREE.Vector3();
  for (const list of cells.values()) {
    const g = new THREE.BufferGeometry();
    g.attributes = attributes;
    g.setIndex(new THREE.BufferAttribute(new Uint32Array(list), 1));
    const box = new THREE.Box3();
    for (const i of list) box.expandByPoint(p.fromBufferAttribute(at, i));
    g.boundingBox = box.expandByScalar(sway); // room for the wind
    g.boundingSphere = box.getBoundingSphere(new THREE.Sphere());
    const part = new THREE.Mesh(g, mesh.material);
    part.userData = mesh.userData;
    mesh.add(part);
  }
  // The mesh itself stays as their parent and draws nothing.
  mesh.geometry = new THREE.BufferGeometry();
}
