// Mundo 3D de 1914: Golfo de México pintado (agua turquesa), puerto petrolero de Tampico,
// malecón de Veracruz, Escuela Naval, fuerte de San Juan de Ulúa, cañonero USS Dolphin,
// acorazados, el vapor alemán Ypiranga, Palacio Nacional y Casa Blanca.
// Todo hecho con código: geometría simple + texturas pintadas en canvas + contorno de tinta.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { rng, noiseCanvas } from './util.js';
import { ink, grassTile, toonGradient, crownGeo } from './world.js';

const canvas2d = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const tex = (c, rx = 1, ry = 1) => { const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const sh = (m) => { m.castShadow = true; m.receiveShadow = true; return m; };
const std = (o) => new THREE.MeshStandardMaterial(Object.assign({ roughness: 0.75 }, o));
const toon = (color) => new THREE.MeshToonMaterial({ color, gradientMap: toonGradient() });
export const LAND_Y = 1.6;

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
function pavingCanvas() {
  const [c, g] = canvas2d(512, 512); const r = rng(31);
  g.fillStyle = '#d7c39a'; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 512; y += 32) for (let x = (y / 32) % 2 * 24; x < 512; x += 48) {
    const l = 0.88 + r() * 0.16; g.fillStyle = `rgb(${(215 * l) | 0},${(195 * l) | 0},${(154 * l) | 0})`; g.fillRect(x + 1.5, y + 1.5, 45, 29);
  }
  for (let i = 0; i < 2500; i++) { g.fillStyle = `rgba(90,70,40,${r() * 0.12})`; g.fillRect(r() * 512, r() * 512, 2, 2); }
  return c;
}
function stoneCanvas(base = '#b9ab8e', seed = 3) {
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
function woodCanvas() { const c = noiseCanvas(256, 256, '#9a6c3e', 3000, 7, 0.16); const g = c.getContext('2d'); for (let y = 0; y < 256; y += 32) { g.fillStyle = 'rgba(50,30,12,0.55)'; g.fillRect(0, y, 256, 2.5); } return c; }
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

// ---------- cascos de barco ----------
function hullGeom(L, B, H, bow = 0.28, stern = 0.12) {
  const s = new THREE.Shape(); const hb = B / 2, xb = L / 2 - L * bow, xs = -L / 2 + L * stern;
  s.moveTo(-L / 2, -hb * 0.7); s.quadraticCurveTo(-L / 2, -hb, xs, -hb); s.lineTo(xb, -hb); s.quadraticCurveTo(L / 2 - L * bow * 0.25, -hb * 0.85, L / 2, 0);
  s.quadraticCurveTo(L / 2 - L * bow * 0.25, hb * 0.85, xb, hb); s.lineTo(xs, hb); s.quadraticCurveTo(-L / 2, hb, -L / 2, hb * 0.7); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: H, bevelEnabled: false, curveSegments: 10 }); g.rotateX(-Math.PI / 2); return g;
}
function hullCanvas(top, bottom, stripe, portholes = 0) {
  const [c, g] = canvas2d(1024, 128); g.fillStyle = top; g.fillRect(0, 0, 1024, 128);
  g.fillStyle = bottom; g.fillRect(0, 96, 1024, 32); if (stripe) { g.fillStyle = stripe; g.fillRect(0, 10, 1024, 6); }
  for (let i = 0; i < portholes; i++) { g.fillStyle = '#20242a'; g.beginPath(); g.arc(30 + i * (980 / portholes), 46, 4.5, 0, 7); g.fill(); }
  g.fillStyle = 'rgba(0,0,0,0.08)'; for (let i = 0; i < 40; i++) g.fillRect(i * 26, 0, 1.5, 96);
  return c;
}
function makeHull(L, B, H, draft, colors) {
  const geo = hullGeom(L, B, H, colors.bow, colors.stern);
  const side = std({ map: tex(hullCanvas(colors.hull, colors.boot || '#8a2a1f', colors.stripe, colors.ports || 0), 1, 1), roughness: 0.55 });
  // el UV lateral de ExtrudeGeometry va por longitud recorrida: se reasigna para pintar por altura
  const pos = geo.attributes.position, uv = geo.attributes.uv;
  for (let i = 0; i < uv.count; i++) uv.setXY(i, (pos.getX(i) / L + 0.5) * 3, pos.getY(i) / H);
  const deck = std({ color: colors.deck || '#b48a58', roughness: 0.9 });
  const m = sh(new THREE.Mesh(geo, [deck, side])); m.position.y = -draft; return m;
}
const boxM = (w, h, d, mat, x, y, z) => { const m = sh(new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat)); m.position.set(x, y, z); return m; };
const cylM = (rt, rb, h, mat, x, y, z, seg = 14) => { const m = sh(new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), mat)); m.position.set(x, y, z); return m; };
function windowsCanvas(base, rows = 1, cols = 8, win = '#2b3440') {
  const [c, g] = canvas2d(512, 128 * rows); g.fillStyle = base; g.fillRect(0, 0, 512, 128 * rows);
  for (let r = 0; r < rows; r++) for (let k = 0; k < cols; k++) { g.fillStyle = win; g.fillRect(14 + k * (512 / cols), 30 + r * 128, 512 / cols - 28, 52); g.fillStyle = 'rgba(255,255,255,0.35)'; g.fillRect(14 + k * (512 / cols), 30 + r * 128, 512 / cols - 28, 6); }
  return c;
}
function funnel(r, h, col, topCol, x, y, z) {
  const g = new THREE.Group(); g.add(cylM(r, r * 1.05, h, std({ color: col, roughness: 0.6 }), 0, h / 2, 0, 18));
  g.add(cylM(r * 1.02, r * 1.02, h * 0.18, std({ color: topCol, roughness: 0.6 }), 0, h * 0.91, 0, 18));
  g.position.set(x, y, z); g.userData.top = new THREE.Vector3(x, y + h, z); return g;
}
function mast(h, x, y, z, col = '#c9b48a') {
  const g = new THREE.Group(); g.add(cylM(0.18, 0.3, h, std({ color: col }), 0, h / 2, 0, 8));
  { const yard = cylM(0.08, 0.08, h * 0.35, std({ color: col }), 0, h * 0.78, 0, 6); yard.rotation.x = Math.PI / 2; g.add(yard); } g.position.set(x, y, z); return g;
}

// USS Dolphin: casco blanco, superestructura color ante, una chimenea y dos palos
export function makeGunboat() {
  const g = new THREE.Group(); const L = 64, B = 10, H = 7.5, draft = 3.2; const deckY = H - draft;
  g.add(makeHull(L, B, H, draft, { hull: '#f4f1e8', boot: '#8a2a1f', stripe: '#c9a43a', ports: 14, deck: '#c49a66', bow: 0.25, stern: 0.1 }));
  const buff = std({ color: '#d9bd83' }), white = std({ color: '#f4f1e8' });
  const cabin = boxM(20, 2.6, 7, std({ map: tex(windowsCanvas('#f4f1e8', 1, 10), 1, 1) }), -4, deckY + 1.3, 0); g.add(cabin);
  g.add(boxM(8, 2.4, 5.6, std({ map: tex(windowsCanvas('#f4f1e8', 1, 5), 1, 1) }), 6, deckY + 3.8, 0));
  g.add(boxM(9.5, 0.25, 7, white, 6, deckY + 5.1, 0)); // puente
  const f = funnel(1.5, 9, '#d9bd83', '#1d1d1f', -2, deckY + 2.6, 0); g.add(f);
  g.add(mast(22, 14, deckY, 0)); g.add(mast(18, -20, deckY, 0));
  // cañones de cubierta
  for (const [x, z] of [[22, 0], [-26, 0], [2, 4.2], [2, -4.2]]) { const gun = new THREE.Group(); gun.add(cylM(0.9, 1.1, 0.9, std({ color: '#8c8f93', metalness: 0.4, roughness: 0.4 }), 0, 0.45, 0)); const b = cylM(0.18, 0.24, 4, std({ color: '#3b3f44', metalness: 0.5, roughness: 0.4 }), 1.8, 1.0, 0, 10); b.rotation.z = Math.PI / 2; gun.add(b); gun.position.set(x, deckY, z); if (x < 0) gun.rotation.y = Math.PI; g.add(gun); }
  // barandas
  const rail = std({ color: '#f4f1e8' });
  for (const z of [-B / 2 + 0.25, B / 2 - 0.25]) g.add(boxM(L * 0.7, 0.9, 0.12, rail, -2, deckY + 0.45, z));
  ink(g, 0.035);
  const flag = makeFlag('us', 4.2, 2.6, 7); flag.position.set(-L / 2 + 2, deckY, 0); g.add(flag);
  g.userData = { deckY, funnels: [f.userData.top], flag, L };
  return g;
}

// acorazado de 1914: gris, dos mástiles de jaula, dos chimeneas y torres dobles
function cageCanvas() { const [c, g] = canvas2d(256, 512); g.strokeStyle = '#7d8890'; g.lineWidth = 7; for (let i = -16; i < 32; i++) { g.beginPath(); g.moveTo(i * 24, 0); g.lineTo(i * 24 + 256, 512); g.stroke(); g.beginPath(); g.moveTo(i * 24 + 256, 0); g.lineTo(i * 24, 512); g.stroke(); } for (let y = 0; y < 512; y += 64) { g.fillRect(0, y, 256, 6); } return c; }
let CAGE;
function cageMast(h, x, y, z) {
  if (!CAGE) CAGE = new THREE.MeshStandardMaterial({ map: tex(cageCanvas()), alphaMap: null, transparent: false, alphaTest: 0.5, side: THREE.DoubleSide, color: '#ffffff' });
  const c = cageCanvas(); const t = tex(c); const mat = new THREE.MeshStandardMaterial({ color: '#8b959c', alphaMap: t, alphaTest: 0.4, side: THREE.DoubleSide, transparent: false });
  t.colorSpace = THREE.NoColorSpace;
  const pts = []; for (let i = 0; i <= 10; i++) { const u = i / 10; pts.push(new THREE.Vector2(2.2 - Math.sin(u * Math.PI) * 0.9 - u * 0.4, u * h)); }
  const m = new THREE.Mesh(new THREE.LatheGeometry(pts, 20), mat); m.castShadow = true; m.userData.noInk = true;
  const g = new THREE.Group(); g.add(m); g.add(cylM(2.4, 2.4, 1.8, std({ color: '#8b959c' }), 0, h + 0.9, 0)); g.position.set(x, y, z); return g;
}
function turret(x, y, z, rot = 0) {
  const g = new THREE.Group(); const gray = std({ color: '#8b959c', roughness: 0.6 });
  g.add(cylM(4.2, 4.6, 3, gray, 0, 1.5, 0, 20)); g.add(boxM(6, 2.6, 6.5, gray, 0, 2.2, 0));
  for (const s of [-1, 1]) { const b = cylM(0.42, 0.55, 12, std({ color: '#5d656b', roughness: 0.5 }), 8, 2.3, s * 1.4, 12); b.rotation.z = Math.PI / 2; g.add(b); }
  g.position.set(x, y, z); g.rotation.y = rot; return g;
}
export function makeBattleship(seed = 1) {
  const g = new THREE.Group(); const L = 150, B = 26, H = 13, draft = 7.5, deckY = H - draft; const gray = std({ color: '#8b959c', roughness: 0.6 });
  g.add(makeHull(L, B, H, draft, { hull: '#8b959c', boot: '#5a2a24', ports: 26, deck: '#a7926e', bow: 0.24, stern: 0.12 }));
  g.add(boxM(46, 5, 15, std({ map: tex(windowsCanvas('#8b959c', 1, 12, '#3a4046'), 1, 1) }), -4, deckY + 2.5, 0));
  g.add(boxM(12, 4, 10, gray, 16, deckY + 7, 0));
  const f1 = funnel(2.6, 13, '#8b959c', '#2b2e33', 2, deckY + 5, 0); const f2 = funnel(2.6, 13, '#8b959c', '#2b2e33', -12, deckY + 5, 0); g.add(f1, f2);
  g.add(cageMast(30, 22, deckY + 5, 0)); g.add(cageMast(28, -24, deckY + 5, 0));
  for (const [x, r] of [[48, 0], [34, 0], [-40, Math.PI], [-54, Math.PI]]) g.add(turret(x, deckY + (Math.abs(x) < 40 ? 2.2 : 0), 0, r));
  ink(g, 0.05);
  const flag = makeFlag('us', 5, 3, 8); flag.position.set(-L / 2 + 3, deckY, 0); g.add(flag);
  g.userData = { deckY, funnels: [f1.userData.top, f2.userData.top], flag, L };
  return g;
}

// vapor alemán Ypiranga (Hamburg-Amerika): casco negro, superestructura blanca, chimenea ante con tope negro
function crateCanvas() { const [c, g] = canvas2d(256, 256); g.fillStyle = '#b48a52'; g.fillRect(0, 0, 256, 256); g.strokeStyle = '#6b4a24'; g.lineWidth = 14; g.strokeRect(7, 7, 242, 242); g.beginPath(); g.moveTo(7, 7); g.lineTo(249, 249); g.stroke(); g.fillStyle = '#1c1a16'; g.font = '900 54px Montserrat, sans-serif'; g.textAlign = 'center'; g.fillText('ARMAS', 128, 150); return c; }
export function makeSteamer() {
  const g = new THREE.Group(); const L = 110, B = 15, H = 10, draft = 5, deckY = H - draft;
  g.add(makeHull(L, B, H, draft, { hull: '#17181b', boot: '#8a2a1f', stripe: '#d9c38a', ports: 20, deck: '#b48a58', bow: 0.22, stern: 0.1 }));
  g.add(boxM(30, 4, 12, std({ map: tex(windowsCanvas('#f2efe6', 1, 12), 1, 1) }), 0, deckY + 2, 0));
  g.add(boxM(18, 3, 10, std({ map: tex(windowsCanvas('#f2efe6', 1, 7), 1, 1) }), 3, deckY + 5.5, 0));
  const f = funnel(2.4, 11, '#d9b979', '#111111', -2, deckY + 7, 0); g.add(f);
  g.add(mast(26, 32, deckY, 0, '#d9c38a')); g.add(mast(24, -34, deckY, 0, '#d9c38a'));
  const crate = std({ map: tex(crateCanvas()) }); const cg = new THREE.BoxGeometry(2.4, 2.4, 2.4); const r = rng(9);
  for (let i = 0; i < 26; i++) { const m = sh(new THREE.Mesh(cg, crate)); const fwd = i < 14; const k = fwd ? i : i - 14;
    m.position.set((fwd ? 24 : -26) + (k % 4) * 2.6 - 4, deckY + 1.2 + Math.floor(k / 8) * 2.4, ((Math.floor(k / 4) % 2) ? 1.4 : -1.4) + (r() - 0.5) * 0.3); m.rotation.y = (r() - 0.5) * 0.2; g.add(m); }
  ink(g, 0.04);
  const flag = makeFlag('de', 4.5, 2.7, 7); flag.position.set(-L / 2 + 2, deckY, 0); g.add(flag);
  g.userData = { deckY, funnels: [f.userData.top], flag, L };
  return g;
}

// bote ballenero (los marineros) y lancha de desembarco
export function makeBoat(color = '#f4f1e8', L = 8.5) {
  const g = new THREE.Group(); const B = 2.3, H = 1.2, draft = 0.45;
  g.add(makeHull(L, B, H, draft, { hull: color, boot: '#3b3f44', deck: '#9a6c3e', bow: 0.35, stern: 0.25 }));
  const wood = std({ color: '#9a6c3e' });
  for (let i = -2; i <= 2; i++) g.add(boxM(0.35, 0.12, B - 0.3, wood, i * 1.3, H - draft - 0.35, 0));
  const oars = new THREE.Group();
  for (let i = -1; i <= 1; i++) for (const s of [-1, 1]) { const o = new THREE.Group(); const sh2 = cylM(0.05, 0.05, 4.2, wood, 0, 0, 0, 6); sh2.rotation.x = Math.PI / 2; o.add(sh2); const bl = boxM(0.5, 0.05, 0.9, wood, 0, 0, 2.2); o.add(bl); o.position.set(i * 1.3, H - draft - 0.1, s * (B / 2)); o.userData.side = s; if (s < 0) o.rotation.y = Math.PI; oars.add(o); }
  g.add(oars); ink(g, 0.018);
  g.userData = { deckY: H - draft - 0.3, oars, L };
  g.userData.row = (t, amt = 1) => oars.children.forEach((o) => { const p = t * 5; o.rotation.z = Math.sin(p) * 0.35 * amt * o.userData.side; o.rotation.x = (Math.cos(p) * 0.25 - 0.25) * amt * o.userData.side; });
  return g;
}

// ---------- edificios ----------
function facadeCanvas(base, opts = {}) {
  const [c, g] = canvas2d(512, 512); const r = rng(opts.seed || 1);
  g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 30; i++) { const x = r() * 512, y = r() * 512, s = 30 + r() * 100; const gr = g.createRadialGradient(x, y, 0, x, y, s); gr.addColorStop(0, `rgba(${r() < 0.5 ? '255,255,240' : '90,70,50'},0.08)`); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, 512, 512); }
  const floors = opts.floors || 2, cols = opts.cols || 4, fh = 512 / floors;
  g.fillStyle = opts.trim || '#f4efe2'; g.fillRect(0, 0, 512, 22); for (let f = 1; f < floors; f++) g.fillRect(0, f * fh - 6, 512, 10);
  for (let f = 0; f < floors; f++) for (let k = 0; k < cols; k++) {
    const w = 512 / cols * 0.42, x = (k + 0.5) * 512 / cols - w / 2, y = f * fh + fh * 0.22, h = fh * 0.6;
    g.fillStyle = opts.trim || '#f4efe2'; g.fillRect(x - 8, y - 8, w + 16, h + 12);
    g.fillStyle = '#2a2622'; g.beginPath(); g.moveTo(x, y + h); g.lineTo(x, y + w / 2); g.arc(x + w / 2, y + w / 2, w / 2, Math.PI, 0); g.lineTo(x + w, y + h); g.fill();
    g.fillStyle = opts.shutter || '#2f6f6a'; g.fillRect(x + 3, y + w / 2, w / 2 - 4, h - w / 2); g.fillRect(x + w / 2 + 1, y + w / 2, w / 2 - 4, h - w / 2);
    g.strokeStyle = 'rgba(0,0,0,0.3)'; g.lineWidth = 2; for (let yy = y + w / 2 + 8; yy < y + h; yy += 9) { g.beginPath(); g.moveTo(x + 3, yy); g.lineTo(x + w - 3, yy); g.stroke(); }
    if (f < floors - 1 && opts.balcony !== false) { g.fillStyle = '#2b2622'; g.fillRect(x - 14, y + h + 2, w + 28, 7); for (let b = x - 12; b < x + w + 14; b += 9) g.fillRect(b, y + h - 26, 3, 28); g.fillRect(x - 14, y + h - 28, w + 28, 4); }
  }
  if (opts.sign) { g.fillStyle = '#f4efe2'; g.fillRect(40, 30, 432, 70); g.strokeStyle = '#2a2622'; g.lineWidth = 5; g.strokeRect(40, 30, 432, 70); g.fillStyle = '#1d1a16'; g.font = `900 ${opts.signSize || 44}px Montserrat, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(opts.sign, 256, 67); }
  return c;
}
export function makeBuilding(w, h, d, base, opts = {}) {
  const g = new THREE.Group(); const front = std({ map: tex(facadeCanvas(base, opts), opts.rx || Math.max(1, Math.round(w / 12)), 1) });
  const side = std({ map: tex(facadeCanvas(base, { ...opts, sign: null, seed: (opts.seed || 1) + 7 }), Math.max(1, Math.round(d / 12)), 1) });
  const roof = std({ color: opts.roof || '#cdbf9f' });
  const b = sh(new THREE.Mesh(new THREE.BoxGeometry(w, h, d), [side, side, roof, roof, front, side])); b.position.y = h / 2; g.add(b);
  g.add(boxM(w + 0.6, 0.6, d + 0.6, std({ color: opts.trim || '#f4efe2' }), 0, h + 0.3, 0));
  if (opts.tower) { const tw = opts.tower; const t = sh(new THREE.Mesh(new THREE.BoxGeometry(tw, tw * 1.6, tw), [side, side, roof, roof, front, side])); t.position.set(0, h + tw * 0.8, d / 2 - tw / 2); g.add(t);
    const dome = sh(new THREE.Mesh(new THREE.SphereGeometry(tw * 0.55, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), std({ color: opts.domeColor || '#d9a441' }))); dome.position.set(0, h + tw * 1.6, d / 2 - tw / 2); g.add(dome); }
  ink(g, 0.03); return g;
}
// Palacio Nacional: fachada larga de tezontle rojo con ventanas de cantera
export function makePalace() {
  const g = makeBuilding(130, 18, 24, '#9e3b2b', { floors: 3, cols: 5, trim: '#e8dcc0', shutter: '#5c3a22', seed: 4, rx: 10, roof: '#8b7e66', tower: 10, domeColor: '#e8dcc0' });
  const flag = makeFlag('mx', 7, 4.2, 14); flag.position.set(0, 18 + 16, 7); g.add(flag); g.userData.flag = flag; return g;
}
// Casa Blanca: pórtico de columnas con frontón
export function makeWhiteHouse() {
  const g = makeBuilding(56, 16, 26, '#f6f4ee', { floors: 2, cols: 4, trim: '#ffffff', shutter: '#3a4450', seed: 9, rx: 4, roof: '#c9c6bd', balcony: false });
  const white = std({ color: '#fbfaf6' });
  for (let i = 0; i < 6; i++) g.add(cylM(0.8, 0.9, 14, white, -11 + i * 4.4, 7, 17, 16));
  g.add(boxM(26, 1.4, 8, white, 0, 14.7, 15));
  const tri = new THREE.Shape(); tri.moveTo(-13.5, 0); tri.lineTo(13.5, 0); tri.lineTo(0, 5); tri.closePath();
  const ped = sh(new THREE.Mesh(new THREE.ExtrudeGeometry(tri, { depth: 7.5, bevelEnabled: false }), white)); ped.position.set(0, 15.4, 11.2); g.add(ped);
  g.add(boxM(30, 0.6, 12, std({ color: '#e5e1d6' }), 0, 0.3, 17));
  ink(g, 0.03);
  const flag = makeFlag('us', 6, 3.6, 10); flag.position.set(0, 16.6, 0); g.add(flag); g.userData.flag = flag; return g;
}
// Escuela Naval de Veracruz con letrero
export function makeNavalSchool() {
  const g = makeBuilding(46, 13, 22, '#efe2c4', { floors: 2, cols: 4, trim: '#ffffff', shutter: '#2c4a6e', seed: 12, rx: 4, tower: 8, domeColor: '#d6ad3a' });
  const [c, x] = canvas2d(1024, 160); x.fillStyle = '#1f3552'; x.fillRect(0, 0, 1024, 160); x.strokeStyle = '#d6ad3a'; x.lineWidth = 10; x.strokeRect(6, 6, 1012, 148);
  x.fillStyle = '#ffffff'; x.font = '900 84px Montserrat, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('ESCUELA NAVAL', 512, 86);
  const sign = new THREE.Mesh(new THREE.PlaneGeometry(22, 3.4), new THREE.MeshStandardMaterial({ map: tex(c), roughness: 0.6 })); sign.position.set(0, 9.2, 11.06); g.add(sign);
  const flag = makeFlag('mx', 5, 3, 9); flag.position.set(18, 13.6, 6); g.add(flag); g.userData.flag = flag; return g;
}
// tanques de petróleo de Tampico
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
// fuerte de San Juan de Ulúa: muros de piedra coralina sobre su islote, con baterías hacia el mar
export function makeFort() {
  const g = new THREE.Group(); const stone = std({ map: tex(stoneCanvas('#a39a86', 11), 10, 1.4) }); const stoneS = std({ map: tex(stoneCanvas('#a39a86', 12), 3, 1.4) });
  const islet = sh(new THREE.Mesh(new THREE.CylinderGeometry(70, 76, 3, 36), std({ color: '#c9b98f' }))); islet.position.y = 0.6; g.add(islet);
  const W = 80, D = 60, H = 9;
  g.add(boxM(W, H, 3, stone, 0, H / 2, D / 2)); g.add(boxM(W, H, 3, stone, 0, H / 2, -D / 2)); g.add(boxM(3, H, D, stoneS, W / 2, H / 2, 0)); g.add(boxM(3, H, D, stoneS, -W / 2, H / 2, 0));
  for (const [x, z] of [[W / 2, D / 2], [-W / 2, D / 2], [W / 2, -D / 2], [-W / 2, -D / 2]]) { const b = boxM(12, H + 1, 12, stoneS, x, (H + 1) / 2, z); b.rotation.y = Math.PI / 4; g.add(b); }
  const yard = sh(new THREE.Mesh(new THREE.BoxGeometry(W, 0.4, D), std({ map: tex(pavingCanvas(), 12, 9) }))); yard.position.y = H - 1.2; g.add(yard);
  // almenas en el muro del frente
  const gunX = [0, 1, 2, 3, 4, 5].map((i) => -32.5 + i * 13);
  g.add(boxM(W, 0.55, 0.8, stone, 0, H + 0.27, D / 2 + 1.1)); // parapeto bajo: los cañones asoman por encima
  const tower = makeBuilding(10, 8, 10, '#c9bda3', { floors: 1, cols: 2, trim: '#e8dcc0', shutter: '#4a3a2a', seed: 15, balcony: false }); tower.position.set(-18, H - 1, -10); g.add(tower);
  ink(g, 0.04);
  // cañones asomados entre las almenas
  const cannons = [];
  for (let i = 0; i < 6; i++) { const c = makeCannon(); c.position.set(gunX[i], H, D / 2 - 0.7); g.add(c); cannons.push(c); }
  const flag = makeFlag('mx', 6, 3.6, 12); flag.position.set(W / 2 - 6, H - 1, D / 2 - 6); g.add(flag);
  g.userData = { cannons, flag, topY: H - 1, front: D / 2 };
  return g;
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
