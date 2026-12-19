// Small helpers for the low-poly characters: flat-shaded shapes in the project palette.
import * as THREE from 'three';

// Palette from the logo (same as the 2D characters).
export const C = {
  navy: 0x14182b,
  blue: 0x2e3763,
  gold: 0xc9a24b,
  goldDark: 0x9a7a2e,
  red: 0xd1495b,
  cream: 0xe8e2cf,
  white: 0xf4f1e6,
  hair: 0xcfd2de,
  skin: 0xe8b88a,
  skinDark: 0xd29d70,
  ink: 0x14182b,
  brown: 0x6a4a3c,
  brownDark: 0x4a3328,
  violet: 0x3a2d52,
  violetDark: 0x2a2040,
  violetLight: 0x5b4a80,
};

export function mat(color, o = {}) {
  return new THREE.MeshStandardMaterial({ color, flatShading: true, roughness: 0.9, metalness: 0, ...o });
}

export const ico = (r, detail = 1) => new THREE.IcosahedronGeometry(r, detail);

// Adds one shape to a group. pos, rot (radians) and scl are [x, y, z] arrays.
export function part(parent, geo, color, pos = [0, 0, 0], rot = [0, 0, 0], scl = [1, 1, 1], o = {}) {
  const m = new THREE.Mesh(geo, mat(color, o));
  m.position.set(...pos);
  m.rotation.set(...rot);
  m.scale.set(...scl);
  m.castShadow = true;
  parent.add(m);
  return m;
}

// A tapered limb between two points (radius r1 at a, r2 at b).
export function limb(parent, a, b, r1, r2, color, seg = 6) {
  const A = new THREE.Vector3(...a);
  const B = new THREE.Vector3(...b);
  const len = A.distanceTo(B);
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r2, r1, len, seg), mat(color));
  m.position.copy(A).add(B).multiplyScalar(0.5);
  m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.clone().sub(A).normalize());
  m.castShadow = true;
  parent.add(m);
  return m;
}

// The Cipher Wheel from the logo: a ring, six spokes, a red gem and six pegs. Faces the front (+z).
export function wheel(parent, pos, R, tube, color = C.gold) {
  const w = new THREE.Group();
  w.position.set(...pos);
  part(w, new THREE.TorusGeometry(R, tube, 5, 14), color);
  for (let k = 0; k < 3; k++) {
    part(w, new THREE.BoxGeometry(tube * 1.4, R * 2, tube * 1.4), color, [0, 0, 0], [0, 0, (k * Math.PI) / 3]);
  }
  part(w, ico(R * 0.3, 1), C.red);
  for (let k = 0; k < 6; k++) {
    const a = (k * Math.PI) / 3 + Math.PI / 6;
    part(w, ico(tube * 1.6, 0), C.cream, [Math.cos(a) * R, Math.sin(a) * R, 0]);
  }
  parent.add(w);
  return w;
}

export function newFigure() {
  const g = new THREE.Group();
  g.userData.anim = [];
  return g;
}

// A grey stand-in for the Coder, only to compare height and width. The real Coder model comes later.
export function marker() {
  const g = newFigure();
  const o = { transparent: true, opacity: 0.45 };
  part(g, new THREE.CylinderGeometry(0.42, 0.6, 1.5, 8), 0x8a8fa8, [0, 0.95, 0], [0, 0, 0], [1, 1, 1], o);
  part(g, ico(0.52, 1), 0x8a8fa8, [0, 2.35, 0], [0, 0, 0], [1.04, 0.97, 1], o);
  return g;
}
