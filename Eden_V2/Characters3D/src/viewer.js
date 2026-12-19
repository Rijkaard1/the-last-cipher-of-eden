// Shows the design options as rotatable 3D figures, a line-up for size comparison, and the subtitle preview.
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { DESIGNS, META, marker } from 'designs';
import { initSubtitles } from './subtitles.js';

const stages = [];

function makeStage(host, { wide = false, autoRotate = true } = {}) {
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  host.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 100);
  const cam = META.camera || {};
  const dist = wide ? 21 : cam.dist || 9.6;
  const ty = wide ? 1.85 : cam.targetY || 1.85;
  camera.position.set(0, ty + 0.75, dist);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(0, ty, 0);
  controls.enablePan = false;
  controls.enableDamping = true;
  controls.minDistance = wide ? 10 : Math.min(6, dist - 2);
  controls.maxDistance = dist + 5;
  controls.maxPolarAngle = Math.PI * 0.56;
  controls.autoRotate = autoRotate;
  controls.autoRotateSpeed = 2.2;

  scene.add(new THREE.HemisphereLight(0xdfe6ff, 0x8a93c4, 1.4));
  const sun = new THREE.DirectionalLight(0xfff1d6, 2.4);
  sun.position.set(4, 9, 7);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  const s = wide ? 12 : 4;
  Object.assign(sun.shadow.camera, { left: -s, right: s, top: s, bottom: -s, near: 1, far: 30 });
  scene.add(sun);
  const rim = new THREE.DirectionalLight(0x8aa0ff, 1.1);
  rim.position.set(-6, 4, -6);
  scene.add(rim);

  const floorR = META.floor || 2.3;
  const floor = new THREE.Mesh(
    wide ? new THREE.BoxGeometry(16, 0.12, 3.4) : new THREE.CylinderGeometry(floorR, floorR + 0.1, 0.12, 28),
    new THREE.MeshStandardMaterial({ color: 0x2e3763, flatShading: true, roughness: 1 }));
  floor.position.y = -0.06;
  floor.receiveShadow = true;
  scene.add(floor);
  if (!wide) {
    const ring = new THREE.Mesh(new THREE.RingGeometry(floorR - 0.25, floorR - 0.05, 28),
      new THREE.MeshStandardMaterial({ color: 0xc9a24b, flatShading: true }));
    ring.rotation.x = -Math.PI / 2;
    ring.position.y = 0.01;
    scene.add(ring);
  }

  const st = { host, renderer, scene, camera, controls, items: [], visible: true, dist, ty };
  const resize = () => {
    const w = host.clientWidth, h = host.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  };
  new ResizeObserver(resize).observe(host);
  resize();
  new IntersectionObserver((e) => { st.visible = e[0].isIntersecting; }).observe(host);
  stages.push(st);
  return st;
}

function setView(st, deg) {
  const a = (deg * Math.PI) / 180;
  st.camera.position.set(Math.sin(a) * st.dist, st.ty + 0.75, Math.cos(a) * st.dist);
  st.controls.autoRotate = false;
  st.controls.update();
}

function setWire(st, on) {
  st.scene.traverse((o) => { if (o.isMesh) o.material.wireframe = on; });
}

const el = (tag, cls, html) => {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (html !== undefined) e.innerHTML = html;
  return e;
};

document.getElementById('heading').textContent = META.heading;
document.getElementById('intro').textContent = META.intro;

// ---- the design cards
const grid = document.getElementById('grid');
DESIGNS.forEach((d, n) => {
  const card = el('div', 'card');
  const chosen = META.chosen === n + 1;
  if (chosen) card.classList.add('chosen');
  card.append(el('div', 'num', 'DESIGN ' + (n + 1) + (chosen ? ' <span class="badge">CHOSEN</span>' : '')));
  const host = el('div', 'stage');
  card.append(host);
  card.append(el('h2', '', d.name));
  card.append(el('p', '', d.text));
  const row = el('div', 'btns');
  card.append(row);
  grid.append(card);

  if (window.REF_IMG) host.insertAdjacentHTML('beforeend', '<div class="ref"><img src="' + window.REF_IMG + '">2D design, version 1</div>');
  const st = makeStage(host);
  const fig = d.build();
  st.scene.add(fig);
  st.items.push(fig);

  const mk = (label, fn) => { const b = el('button', '', label); b.onclick = () => fn(b); row.append(b); return b; };
  mk('Front', () => setView(st, 0));
  mk('Side', () => setView(st, 90));
  mk('Back', () => setView(st, 180));
  mk('Turn: on', (b) => { st.controls.autoRotate = !st.controls.autoRotate; b.textContent = 'Turn: ' + (st.controls.autoRotate ? 'on' : 'off'); });
  let wire = false;
  mk('Wireframe', () => { wire = !wire; setWire(st, wire); });
});

// ---- line-up
const lineHost = document.getElementById('lineup');
const ls = makeStage(lineHost, { wide: true, autoRotate: false });
const xs = [-6.4, -3.2, 0, 3.2, 6.4];
const m = marker();
m.position.x = xs[0] - 0.4;
ls.scene.add(m);
DESIGNS.forEach((d, n) => {
  const f = d.build();
  f.position.x = xs[n + 1];
  ls.scene.add(f);
  ls.items.push(f);
});
ls.camera.position.set(0, 3.0, 17.5);
ls.controls.target.set(0, 1.6, 0);
ls.dist = 17.5;

// ---- labels, subtitles, footer
const labels = ['Coder (size marker)', ...DESIGNS.map((d, n) => 'Design ' + (n + 1))];
document.getElementById('labels').innerHTML = labels.map((l) => '<span>' + l + '</span>').join('');
if (META.dialogue) {
  initSubtitles(document.getElementById('subs'), META.dialogue);
  if (META.chosenStyle) {
    const b = document.querySelector('#subs .tabs button[data-style="' + META.chosenStyle + '"]');
    b.insertAdjacentHTML('beforeend', ' <span class="badge">CHOSEN</span>');
  }
} else {
  document.getElementById('subsection').remove();
}
document.getElementById('foot').textContent = META.foot;

// ---- portrait mode (#portrait): only the chosen design, front view, still. Used to make pictures for documents.
if (location.hash.startsWith('#portrait')) {
  document.body.classList.add('portrait');
  const i = (parseInt(location.hash.slice(9), 10) || META.chosen || 1) - 1;
  const st = stages[i];
  st.controls.autoRotate = false;
  setView(st, 0);
  document.querySelectorAll('.card')[i].classList.add('pick');
}

// ---- loop
const clock = new THREE.Clock();
function frame() {
  requestAnimationFrame(frame);
  const t = clock.getElapsedTime();
  for (const st of stages) {
    if (!st.visible) continue;
    for (const f of st.items) {
      f.userData.anim.forEach((a) => a(t));
      f.position.y = Math.sin(t * 1.6 + f.position.x) * 0.03;
    }
    st.controls.update();
    st.renderer.render(st.scene, st.camera);
  }
}
frame();
