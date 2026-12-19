// Mundo 3D de 1914: Golfo de México pintado (agua turquesa), puerto petrolero de Tampico,
// malecón de Veracruz, Escuela Naval, fuerte de San Juan de Ulúa, cañonero USS Dolphin,
// acorazados, el vapor alemán Ypiranga, Palacio Nacional y Casa Blanca.
// Todo hecho con código: geometría simple + texturas pintadas en canvas + contorno de tinta.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { rng, noiseCanvas } from './util.js';
import { ink, grassTile, toonGradient, crownGeo } from './world.js';

export const canvas2d = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
export const tex = (c, rx = 1, ry = 1) => { const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
export const sh = (m) => { m.castShadow = true; m.receiveShadow = true; return m; };
export const std = (o) => new THREE.MeshStandardMaterial(Object.assign({ roughness: 0.75 }, o));
const toon = (color) => new THREE.MeshToonMaterial({ color, gradientMap: toonGradient() });
export const LAND_Y = 1.6;
export { makeGunboat, makeBattleship, makeSteamer, makeBoat, makeBuilding, makePalace, makeWhiteHouse, makeNavalSchool, makeFort, loftHull } from './tampico_models.js';

// ---------- agua del Golfo ----------
function waveNormalCanvas(N = 256) {
  const [c, g] = canvas2d(N, N); const img = g.createImageData(N, N); const r = rng(8);
  const waves = []; for (let i = 0; i < 9; i++) waves.push([1 + Math.floor(r() * 5), Math.floor(r() * 7) - 3, r() * 6.28, 0.5 + r()]);
  const h = (x, y) => waves.reduce((s, [kx, ky, p, a]) => s + a * Math.sin((kx * x + ky * y) / N * 6.2832 + p), 0);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const dx = h(x + 1, y) - h(x - 1, y), dy = h(x, y + 1) - h(x, y - 1); const k = 0.9;
    const nx = -dx * k, ny = -dy * k, nz = 1, l = Math.hypot(nx, ny, nz); const i = (y * N + x) * 4;
    img.data[i] = (nx / l * 0.5 + 0.5) * 255; img.data[i + 1] = (ny / l * 0.5 + 0.5) * 255; img.data[i + 2] = (nz / l * 0.5 + 0.5) * 255; img.data[i + 3] = 255;
  }
  g.putImageData(img, 0, 0); return c;
}
export function makeSea(scene) {
  const n1 = new THREE.CanvasTexture(waveNormalCanvas()); n1.wrapS = n1.wrapT = THREE.RepeatWrapping; n1.repeat.set(220, 220);
  const mat = new THREE.MeshStandardMaterial({ color: '#1f9bb0', roughness: 0.16, metalness: 0.05, normalMap: n1, normalScale: new THREE.Vector2(0.55, 0.55) });
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(5000, 5000), mat); sea.rotation.x = -Math.PI / 2; sea.receiveShadow = true; scene.add(sea);
  // espuma pegada al malecón
  const [c, g] = canvas2d(512, 64); const r = rng(5);
  for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(255,255,255,${0.2 + r() * 0.5})`; g.beginPath(); g.ellipse(r() * 512, 8 + Math.pow(r(), 2) * 50, 2 + r() * 8, 1 + r() * 3, 0, 0, 7); g.fill(); }
  const foam = new THREE.Mesh(new THREE.PlaneGeometry(2800, 5), new THREE.MeshBasicMaterial({ map: tex(c, 120, 1), transparent: true, depthWrite: false, opacity: 0.8 }));
  foam.rotation.x = -Math.PI / 2; foam.position.set(0, 0.06, 2.4); scene.add(foam);
  return { update: (t) => { n1.offset.set(t * 0.012, t * 0.007); foam.material.map.offset.x = Math.sin(t * 0.6) * 0.004; foam.material.opacity = 0.65 + Math.sin(t * 1.7) * 0.15; } };
}

// ---------- tierra firme ----------
export function pavingCanvas() {
  const [c, g] = canvas2d(512, 512); const r = rng(31);
  g.fillStyle = '#d7c39a'; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 512; y += 32) for (let x = (y / 32) % 2 * 24; x < 512; x += 48) {
    const l = 0.88 + r() * 0.16; g.fillStyle = `rgb(${(215 * l) | 0},${(195 * l) | 0},${(154 * l) | 0})`; g.fillRect(x + 1.5, y + 1.5, 45, 29);
  }
  for (let i = 0; i < 2500; i++) { g.fillStyle = `rgba(90,70,40,${r() * 0.12})`; g.fillRect(r() * 512, r() * 512, 2, 2); }
  return c;
}
export function stoneCanvas(base = '#b9ab8e', seed = 3) {
  const [c, g] = canvas2d(512, 512); const r = rng(seed);
  g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 512; y += 42) for (let x = (y / 42) % 2 * 40; x < 512; x += 80) {
    const l = 0.85 + r() * 0.25; g.fillStyle = `rgba(${(255 * l) | 0},${(245 * l) | 0},${(220 * l) | 0},0.18)`; g.fillRect(x + 2, y + 2, 76, 38);
    g.strokeStyle = 'rgba(70,60,45,0.45)'; g.lineWidth = 2.5; g.strokeRect(x + 1, y + 1, 78, 40);
  }
  for (let i = 0; i < 4000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '40,35,30' : '255,250,235'},${r() * 0.12})`; g.fillRect(r() * 512, r() * 512, 2 + r() * 3, 2); }
  return c;
}
export function makeLand(scene) {
  const grp = new THREE.Group();
  const pave = sh(new THREE.Mesh(new THREE.PlaneGeometry(2800, 70), std({ map: tex(pavingCanvas(), 260, 7), roughness: 0.9 })));
  pave.rotation.x = -Math.PI / 2; pave.position.set(0, LAND_Y, -35); grp.add(pave);
  const gt = grassTile(); const gtex = gt.isTexture ? gt : tex(gt);
  gtex.wrapS = gtex.wrapT = THREE.RepeatWrapping; gtex.repeat.set(300, 100);
  const grass = sh(new THREE.Mesh(new THREE.PlaneGeometry(2800, 1000), std({ map: gtex, color: '#c9e6a0', roughness: 0.95 })));
  grass.rotation.x = -Math.PI / 2; grass.position.set(0, LAND_Y - 0.01, -570); grp.add(grass);
  // muro del malecón
  const wall = sh(new THREE.Mesh(new THREE.BoxGeometry(2800, LAND_Y + 3, 1.6), std({ map: tex(stoneCanvas('#a89a80'), 600, 1.2) })));
  wall.position.set(0, (LAND_Y - 3) / 2, -0.8); grp.add(wall);
  const cap = sh(new THREE.Mesh(new THREE.BoxGeometry(2800, 0.3, 2.0), std({ color: '#e5dcc6' }))); cap.position.set(0, LAND_Y + 0.1, -0.7); grp.add(cap);
  // bolardos
  const bol = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.22, 0.28, 0.7, 10), std({ color: '#2b2b30', roughness: 0.5 }), 200);
  for (let i = 0; i < 200; i++) { const x = -1400 + i * 14 + 7; const m = new THREE.Matrix4().makeTranslation(Math.abs(x) < 10 || Math.abs(x - 600) < 10 ? 9999 : x, LAND_Y + 0.35, -0.6); bol.setMatrixAt(i, m); }
  bol.castShadow = true; grp.add(bol);
  scene.add(grp); return grp;
}

// ---------- muelle de madera ----------
export function woodCanvas() { const c = noiseCanvas(256, 256, '#9a6c3e', 3000, 7, 0.16); const g = c.getContext('2d'); for (let y = 0; y < 256; y += 32) { g.fillStyle = 'rgba(50,30,12,0.55)'; g.fillRect(0, y, 256, 2.5); } return c; }
export function makePier(len = 18, wid = 4.5) {
  const g = new THREE.Group(); const wood = std({ map: tex(woodCanvas(), 1, len / 4) });
  const deck = sh(new THREE.Mesh(new THREE.BoxGeometry(wid, 0.35, len), wood)); deck.position.set(0, LAND_Y - 0.1, len / 2); g.add(deck);
  const pg = new THREE.CylinderGeometry(0.22, 0.22, LAND_Y + 2.5, 8), pm = std({ color: '#5e4128' });
  for (let z = 1.5; z < len; z += 3) for (const x of [-wid / 2 + 0.2, wid / 2 - 0.2]) { const p = sh(new THREE.Mesh(pg, pm)); p.position.set(x, (LAND_Y - 2.5) / 2 + 0.3, z); g.add(p); }
  for (const x of [-wid / 2 + 0.2, wid / 2 - 0.2]) { const b = sh(new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.2, 0.6, 8), std({ color: '#2b2b30' }))); b.position.set(x, LAND_Y + 0.35, len - 0.6); g.add(b); }
  ink(g, 0.02); return g;
}

// ---------- banderas que ondean ----------
function flagCanvas(kind) {
  const [c, g] = canvas2d(512, 300);
  if (kind === 'mx') {
    ['#0a7a3f', '#ffffff', '#c8102e'].forEach((col, i) => { g.fillStyle = col; g.fillRect(i * 512 / 3, 0, 512 / 3 + 1, 300); });
    g.fillStyle = '#6b4a22'; g.beginPath(); g.ellipse(256, 150, 34, 46, 0, 0, 7); g.fill(); g.fillStyle = '#3d7d2e'; g.beginPath(); g.ellipse(256, 196, 46, 10, 0, 0, 7); g.fill();
    g.fillStyle = '#4a3116'; g.beginPath(); g.ellipse(240, 115, 12, 14, 0, 0, 7); g.fill();
  } else if (kind === 'us') {
    for (let i = 0; i < 13; i++) { g.fillStyle = i % 2 ? '#ffffff' : '#b22234'; g.fillRect(0, i * 300 / 13, 512, 300 / 13 + 1); }
    g.fillStyle = '#3c3b6e'; g.fillRect(0, 0, 205, 300 * 7 / 13);
    g.fillStyle = '#ffffff'; for (let r = 0; r < 6; r++) for (let k = 0; k < 8; k++) { g.beginPath(); g.arc(14 + k * 25, 13 + r * 25, 5, 0, 7); g.fill(); }
  } else if (kind === 'de') {
    ['#111111', '#ffffff', '#d81e05'].forEach((col, i) => { g.fillStyle = col; g.fillRect(0, i * 100, 512, 101); });
  }
  return c;
}
export function makeFlag(kind, w = 3, h = 1.8, pole = 8) {
  const grp = new THREE.Group();
  const p = sh(new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.1, pole, 8), std({ color: '#e8e4da' }))); p.position.y = pole / 2; grp.add(p);
  const ball = new THREE.Mesh(new THREE.SphereGeometry(0.16, 10, 8), std({ color: '#d6ad3a', metalness: 0.5, roughness: 0.4 })); ball.position.y = pole + 0.1; grp.add(ball);
  const geo = new THREE.PlaneGeometry(w, h, 20, 8); geo.translate(w / 2, 0, 0);
  const base = geo.attributes.position.array.slice();
  const cloth = new THREE.Mesh(geo, std({ map: tex(flagCanvas(kind)), side: THREE.DoubleSide, roughness: 0.9 }));
  cloth.position.y = pole - h / 2 - 0.15; cloth.castShadow = true; grp.add(cloth);
  grp.userData.update = (t, wind = 1) => {
    const a = geo.attributes.position.array;
    for (let i = 0; i < a.length; i += 3) { const x = base[i], y = base[i + 1]; const k = x / w;
      a[i + 2] = Math.sin(x * 2.2 - t * 7 * wind + y * 0.6) * 0.22 * k * wind + Math.sin(x * 4.1 - t * 11) * 0.06 * k;
      a[i + 1] = y - k * k * 0.15 * (1.2 - wind); }
    geo.attributes.position.needsUpdate = true; geo.computeVertexNormals();
  };
  grp.userData.cloth = cloth; return grp;
}

const boxM = (w, h, d, mat, x, y, z) => { const m = sh(new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat)); m.position.set(x, y, z); return m; };
const cylM = (rt, rb, h, mat, x, y, z, seg = 14) => { const m = sh(new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), mat)); m.position.set(x, y, z); return m; };
export function windowsCanvas(base, rows = 1, cols = 8, win = '#2b3440') {
  const [c, g] = canvas2d(512, 128 * rows); g.fillStyle = base; g.fillRect(0, 0, 512, 128 * rows);
  for (let r = 0; r < rows; r++) for (let k = 0; k < cols; k++) { g.fillStyle = win; g.fillRect(14 + k * (512 / cols), 30 + r * 128, 512 / cols - 28, 52); g.fillStyle = 'rgba(255,255,255,0.35)'; g.fillRect(14 + k * (512 / cols), 30 + r * 128, 512 / cols - 28, 6); }
  return c;
}
function tankCanvas() { const [c, g] = canvas2d(512, 256); g.fillStyle = '#e9e6df'; g.fillRect(0, 0, 512, 256); for (let y = 0; y < 256; y += 42) { g.fillStyle = 'rgba(0,0,0,0.12)'; g.fillRect(0, y, 512, 3); } for (let i = 0; i < 300; i++) { g.fillStyle = 'rgba(110,80,50,0.07)'; g.fillRect(Math.random() * 512, 0, 3, 256 * Math.random()); } g.strokeStyle = '#3b3f44'; g.lineWidth = 5; g.beginPath(); for (let k = 0; k < 6; k++) { g.moveTo(k * 90, 256); g.lineTo(k * 90 + 70, 0); } g.stroke(); return c; }
export function makeOilTank(r = 9, h = 11) {
  const g = new THREE.Group(); const m = std({ map: tex(tankCanvas(), 2, 1), roughness: 0.6 });
  g.add(cylM(r, r, h, m, 0, h / 2, 0, 28)); const top = sh(new THREE.Mesh(new THREE.ConeGeometry(r * 1.02, 1.6, 28), std({ color: '#cfccc4' }))); top.position.y = h + 0.8; g.add(top);
  ink(g, 0.03); return g;
}
// bodega con techo a dos aguas
function tinCanvas(col) { const [c, g] = canvas2d(256, 256); g.fillStyle = col; g.fillRect(0, 0, 256, 256); for (let x = 0; x < 256; x += 12) { g.fillStyle = 'rgba(0,0,0,0.18)'; g.fillRect(x, 0, 4, 256); g.fillStyle = 'rgba(255,255,255,0.15)'; g.fillRect(x + 5, 0, 2, 256); } for (let i = 0; i < 60; i++) { g.fillStyle = 'rgba(140,70,30,0.18)'; g.fillRect(Math.random() * 256, Math.random() * 256, 6, 18); } return c; }
export function makeWarehouse(w = 22, h = 7, d = 14, col = '#a9b9b3') {
  const g = new THREE.Group(); const wall = std({ map: tex(tinCanvas(col), w / 6, h / 6) });
  g.add(boxM(w, h, d, wall, 0, h / 2, 0));
  const roofShape = new THREE.Shape(); roofShape.moveTo(-d / 2 - 0.6, 0); roofShape.lineTo(d / 2 + 0.6, 0); roofShape.lineTo(0, 3.5); roofShape.closePath();
  const roof = sh(new THREE.Mesh(new THREE.ExtrudeGeometry(roofShape, { depth: w + 1, bevelEnabled: false }), std({ map: tex(tinCanvas('#9a4a32'), 4, 2) }))); roof.rotation.y = Math.PI / 2; roof.position.set(-w / 2 - 0.5, h, 0); g.add(roof);
  g.add(boxM(5, 4.5, 0.2, std({ color: '#3b3127' }), 0, 2.25, d / 2 + 0.05));
  ink(g, 0.03); return g;
}
// letrero "ZONA MILITAR"
export function makeSign(text = 'ZONA MILITAR', sub = 'PROHIBIDO EL PASO') {
  const g = new THREE.Group(); const [c, x] = canvas2d(512, 300);
  x.fillStyle = '#f4efe2'; x.fillRect(0, 0, 512, 300); x.strokeStyle = '#b8262a'; x.lineWidth = 22; x.strokeRect(11, 11, 490, 278);
  x.fillStyle = '#b8262a'; x.font = '900 70px Montserrat, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(text, 256, 120);
  x.fillStyle = '#1d1a16'; x.font = '900 34px Montserrat, sans-serif'; x.fillText(sub, 256, 210);
  const board = sh(new THREE.Mesh(new THREE.BoxGeometry(2.4, 1.4, 0.1), [std({ color: '#ddd' }), std({ color: '#ddd' }), std({ color: '#ddd' }), std({ color: '#ddd' }), std({ map: tex(c) }), std({ color: '#ddd' })]));
  board.position.y = 2.2; g.add(board);
  for (const s of [-1, 1]) g.add(cylM(0.06, 0.06, 2.2, std({ color: '#5e4128' }), s * 0.9, 1.1, -0.06, 6));
  ink(g, 0.012); return g;
}
// cerca de alambre con postes (zona militar)
export function makeFence(len = 30) {
  const g = new THREE.Group(); const pm = std({ color: '#6b4a2b' });
  for (let x = 0; x <= len; x += 3) g.add(cylM(0.07, 0.08, 1.6, pm, x, 0.8, 0, 6));
  for (const y of [0.5, 0.95, 1.4]) { const w = cylM(0.015, 0.015, len, std({ color: '#55585c' }), len / 2, y, 0, 4); w.rotation.z = Math.PI / 2; g.add(w); }
  ink(g, 0.01); return g;
}
export function makeCannon() {
  const g = new THREE.Group(); const iron = std({ color: '#2f3236', metalness: 0.5, roughness: 0.45 }), wood = std({ color: '#6b4a2b' });
  g.add(boxM(1.4, 0.7, 2.2, wood, 0, 0.6, 0));
  for (const s of [-1, 1]) { const w = cylM(0.55, 0.55, 0.2, wood, s * 0.8, 0.55, 0.4, 14); w.rotation.z = Math.PI / 2; g.add(w); }
  const barrel = new THREE.Group(); const b = cylM(0.28, 0.38, 3.0, iron, 0, 0, 1.2, 14); b.rotation.x = Math.PI / 2; barrel.add(b);
  { const ring = cylM(0.34, 0.34, 0.3, iron, 0, 0, 2.6, 14); ring.rotation.x = Math.PI / 2; barrel.add(ring); } barrel.position.y = 1.1; g.add(barrel);
  ink(g, 0.015); g.userData = { barrel, muzzle: new THREE.Vector3(0, 1.1, 2.9) }; return g;
}

// ---------- vegetación tropical ----------
function frondCanvas() { const [c, g] = canvas2d(256, 64); g.strokeStyle = '#2f6e2a'; g.lineWidth = 5; g.beginPath(); g.moveTo(0, 32); g.lineTo(256, 32); g.stroke(); for (let x = 6; x < 250; x += 7) { const l = 30 * Math.sin(x / 256 * Math.PI) + 4; g.strokeStyle = x % 14 ? '#4f9a35' : '#3e852b'; g.lineWidth = 5; g.beginPath(); g.moveTo(x, 32); g.lineTo(x + 12, 32 - l); g.moveTo(x, 32); g.lineTo(x + 12, 32 + l); g.stroke(); } return c; }
let FROND;
export function makePalm(seed = 1, h = 9) {
  const r = rng(seed); const g = new THREE.Group();
  const lean = (r() - 0.5) * 2.4; const pts = []; for (let i = 0; i <= 6; i++) { const u = i / 6; pts.push(new THREE.Vector3(lean * u * u, u * h, lean * 0.3 * u * u)); }
  const curve = new THREE.CatmullRomCurve3(pts); const trunk = sh(new THREE.Mesh(new THREE.TubeGeometry(curve, 16, 0.26, 8), toon('#8a6a45'))); g.add(trunk);
  if (!FROND) { const t = tex(frondCanvas()); FROND = new THREE.MeshToonMaterial({ map: t, gradientMap: toonGradient(), alphaTest: 0.5, transparent: false, side: THREE.DoubleSide }); const ac = frondCanvas(); FROND.alphaMap = new THREE.CanvasTexture(ac); }
  const top = curve.getPoint(1);
  for (let i = 0; i < 9; i++) {
    const geo = new THREE.PlaneGeometry(5, 1.3, 10, 1); geo.translate(2.5, 0, 0); const p = geo.attributes.position;
    for (let k = 0; k < p.count; k++) { const x = p.getX(k); p.setY(k, p.getY(k) * 0.2 - 0.09 * x * x); p.setZ(k, p.getY(k) * 4); }
    geo.computeVertexNormals(); const f = new THREE.Mesh(geo, FROND); f.castShadow = true;
    f.position.copy(top); f.rotation.y = (i / 9) * Math.PI * 2 + r() * 0.3; f.rotation.z = 0.35 + r() * 0.3; g.add(f);
  }
  const coco = toon('#5a4a22'); for (let i = 0; i < 3; i++) { const c = new THREE.Mesh(new THREE.SphereGeometry(0.28, 8, 6), coco); c.position.copy(top).add(new THREE.Vector3(Math.cos(i * 2) * 0.35, -0.35, Math.sin(i * 2) * 0.35)); g.add(c); }
  return g;
}
export function makeBush(seed = 3, s = 1.5, col = '#3f8a35') {
  const m = new THREE.Mesh(crownGeo('oak', seed), new THREE.MeshToonMaterial({ color: col, gradientMap: toonGradient() })); m.scale.setScalar(s); m.castShadow = true; ink(m, 0.02); return m;
}

// ---------- efectos ----------
function puffTex(col) { const [c, g] = canvas2d(64, 64); const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, `rgba(${col},0.95)`); gr.addColorStop(0.6, `rgba(${col},0.5)`); gr.addColorStop(1, `rgba(${col},0)`); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); }
// humo de cañonazo: nube blanca que sale hacia adelante y se expande
export function makeGunSmoke(n = 14, col = '240,238,232') {
  const t = puffTex(col); const grp = new THREE.Group(); const r = rng(n * 7);
  for (let i = 0; i < n; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false, opacity: 0 })); s.userData = { v: 0.4 + r(), a: (r() - 0.5) * 0.9, up: r() }; grp.add(s); }
  const flash = new THREE.Sprite(new THREE.SpriteMaterial({ map: puffTex('255,210,120'), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0, toneMapped: false })); grp.add(flash);
  grp.userData.update = (age, at, dir, size = 1) => {
    const right = new THREE.Vector3(dir.z, 0, -dir.x);
    grp.children.forEach((s) => { if (s === flash) return; const u = Math.max(0, age); const d = (1 - Math.exp(-u * 3)) * 6 * s.userData.v * size;
      s.position.copy(at).addScaledVector(dir, d).addScaledVector(right, s.userData.a * d * 0.6); s.position.y += s.userData.up * 2.2 * size * (1 - Math.exp(-u)) + u * 0.6;
      const sz = (1.4 + u * 5 * s.userData.v) * size; s.scale.set(sz, sz, 1); s.material.opacity = age > 0 ? Math.max(0, 0.9 * (1 - u / 3.2)) : 0; });
    flash.position.copy(at).addScaledVector(dir, 0.8 * size); const f = age > 0 && age < 0.12 ? 1 - age / 0.12 : 0; flash.scale.set(4 * size, 4 * size, 1); flash.material.opacity = f;
  };
  return grp;
}
// humo continuo de chimenea
export function makeFunnelSmoke(n = 18) {
  const t = puffTex('70,66,62'); const grp = new THREE.Group();
  for (let i = 0; i < n; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false })); s.userData.k = i / n; grp.add(s); }
  grp.userData.update = (time, top, wind = new THREE.Vector3(-1, 0, 0.2), size = 1) => {
    grp.children.forEach((s) => { const u = (s.userData.k + time * 0.18) % 1; s.position.copy(top).addScaledVector(wind, u * 26 * size); s.position.y += u * 9 * size + Math.sin(u * 9 + s.userData.k * 30) * 0.6;
      const sz = (2 + u * 9) * size; s.scale.set(sz, sz, 1); s.material.opacity = 0.55 * Math.sin(Math.min(1, u * 1.2) * Math.PI) * (1 - u * 0.4); });
  };
  return grp;
}
// moneda de un peso (gancho del inicio)
export function makeCoin() {
  const [c, g] = canvas2d(512, 512); const gr = g.createRadialGradient(220, 200, 40, 256, 256, 256); gr.addColorStop(0, '#fff2b0'); gr.addColorStop(0.6, '#e2b84a'); gr.addColorStop(1, '#a87a1e'); g.fillStyle = gr; g.fillRect(0, 0, 512, 512);
  g.strokeStyle = '#8a6216'; g.lineWidth = 16; g.beginPath(); g.arc(256, 256, 220, 0, 7); g.stroke(); g.lineWidth = 6; g.beginPath(); g.arc(256, 256, 190, 0, 7); g.stroke();
  g.fillStyle = '#7a5410'; g.font = '900 210px Montserrat, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('$1', 256, 250);
  g.font = '900 44px Montserrat, sans-serif'; g.fillText('UN PESO', 256, 400); g.fillText('1914', 256, 112);
  const face = new THREE.MeshStandardMaterial({ map: tex(c), metalness: 0.45, roughness: 0.35 }); const edge = new THREE.MeshStandardMaterial({ color: '#c8992e', metalness: 0.8, roughness: 0.3 });
  const m = new THREE.Group(); const rim = new THREE.CylinderGeometry(1, 1, 0.14, 48, 1, true); rim.rotateX(Math.PI / 2); m.add(new THREE.Mesh(rim, edge));
  for (const k of [1, -1]) { const f = new THREE.Mesh(new THREE.CircleGeometry(1, 48), face); f.position.z = 0.07 * k; if (k < 0) f.rotation.y = Math.PI; m.add(f); }
  return m;
}
