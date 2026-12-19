// Director del clip "El chicle de Santa Anna" (~44 s): Santa Anna en Nueva York, Thomas Adams y el chicle.
// Reglas del motor (motor/reglas.md): cámara siempre en movimiento que viaja a lo que nombra la voz,
// push-in a la cara en sustos e ideas, cortes sobre palabras clave, carteles cortos, bloom + grano.
import * as THREE from 'three';
import { clamp, lerp, ramp, smooth, smoother, rng } from './util.js';
import { ink, makeSky } from './world.js';
import * as W from './tampico_world.js';
import { Character } from './characters.js';

const WIDTH = 1080, HEIGHT = 1920;
const V = (x, y, z) => new THREE.Vector3(x, y, z);
// decorados, cada uno en su lugar del mundo
const MAP = V(0, 0, -3000), NY = V(0, 0, 0), JG = V(-2000, 0, 0);
const RM = V(400, 0, 0), WS = V(700, 0, 0), WH = V(1000, 0, 0), PH = V(1300, 0, 0), TD = V(1600, 0, 0);

const canvas2d = W.canvas2d, tex = W.tex, std = W.std, sh = W.sh;
const box = (w, h, d, mat, x, y, z) => { const m = sh(new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat)); m.position.set(x, y, z); return m; };
const cyl = (rt, rb, h, mat, x, y, z, seg = 16) => { const m = sh(new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), mat)); m.position.set(x, y, z); return m; };
const sph = (r, mat, x, y, z) => { const m = sh(new THREE.Mesh(new THREE.SphereGeometry(r, 18, 12), mat)); m.position.set(x, y, z); return m; };
function tube(pts, r, mat) { const c = new THREE.CatmullRomCurve3(pts); return sh(new THREE.Mesh(new THREE.TubeGeometry(c, Math.max(8, pts.length * 6), r, 6, false), mat)); }
const glow = (col, size, op = 1) => { const [c, g] = canvas2d(128, 128); const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.5)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), color: col, transparent: true, opacity: op, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, toneMapped: false })); s.scale.setScalar(size); return s; };
const plane = (w, h, map, opts = {}) => new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial(Object.assign({ map, roughness: 0.85 }, opts)));
const FONT = (px) => `900 ${px}px Montserrat, sans-serif`;

// ---------- texturas pintadas ----------
function plankCanvas(base = '#6e4a2c', w = 512) { const [c, g] = canvas2d(w, w); const r = rng(5); g.fillStyle = base; g.fillRect(0, 0, w, w); for (let y = 0; y < w; y += 32) { const l = 0.85 + r() * 0.3; g.fillStyle = `rgba(${l > 1 ? '255,230,200' : '30,18,8'},${Math.abs(l - 1) * 0.5})`; g.fillRect(0, y, w, 32); g.fillStyle = 'rgba(25,14,6,0.7)'; g.fillRect(0, y, w, 2); for (let x = (y * 3) % 200; x < w; x += 200 + r() * 90) g.fillRect(x, y, 2, 32); } for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(30,18,8,${r() * 0.12})`; g.fillRect(r() * w, r() * w, 20 + r() * 50, 1.5); } return c; }
function wallpaperCanvas(base, ink2) { const [c, g] = canvas2d(256, 256); g.fillStyle = base; g.fillRect(0, 0, 256, 256); g.fillStyle = ink2; for (let y = 0; y < 256; y += 64) for (let x = (y / 64) % 2 * 32; x < 256; x += 64) { g.beginPath(); g.ellipse(x + 16, y + 32, 9, 16, 0, 0, 7); g.fill(); g.beginPath(); g.arc(x + 16, y + 12, 5, 0, 7); g.fill(); } g.fillStyle = 'rgba(0,0,0,0.1)'; for (let x = 0; x < 256; x += 32) g.fillRect(x, 0, 2, 256); const r = rng(9); for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(90,70,40,${r() * 0.12})`; g.beginPath(); g.arc(r() * 256, r() * 256, 10 + r() * 30, 0, 7); g.fill(); } return c; }
function brickCanvas(base = '#9a4a32', w = 512) { const [c, g] = canvas2d(w, w); const r = rng(11); g.fillStyle = '#d8ccb4'; g.fillRect(0, 0, w, w); for (let y = 0, row = 0; y < w; y += 24, row++) for (let x = (row % 2) * -32; x < w; x += 64) { const l = 0.82 + r() * 0.3; const [R, G, B] = [parseInt(base.slice(1, 3), 16), parseInt(base.slice(3, 5), 16), parseInt(base.slice(5, 7), 16)].map((v) => Math.min(255, v * l)); g.fillStyle = `rgb(${R},${G},${B})`; g.fillRect(x + 2, y + 2, 60, 20); } return c; }
function cobbleCanvas() { const [c, g] = canvas2d(512, 512); const r = rng(4); g.fillStyle = '#4e4a48'; g.fillRect(0, 0, 512, 512); for (let y = 0; y < 512; y += 26) for (let x = (y / 26 % 2) * 18; x < 512; x += 36) { const l = 90 + r() * 50; g.fillStyle = `rgb(${l},${l * 0.96},${l * 0.92})`; g.beginPath(); g.roundRect(x + 2, y + 2, 32, 22, 8); g.fill(); } return c; }
function textCanvas(lines, w, h, bg, fg, opts = {}) { const [c, g] = canvas2d(w, h); if (bg) { g.fillStyle = bg; g.fillRect(0, 0, w, h); } g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle';
  lines.forEach(([t, size, y, col]) => { g.font = FONT(size); g.fillStyle = col || fg; g.fillText(t, w / 2, y); }); if (opts.border) { g.strokeStyle = opts.border; g.lineWidth = opts.bw || 12; g.strokeRect(10, 10, w - 20, h - 20); } return c; }

// ---------- mapa de 1848: México pierde la mitad del territorio ----------
const MW = 62, MH = 50, CWM = 2048, CHM = 1660;
const proj = (lon, lat) => [(lon + 125) / 55 * CWM, (49 - lat) / 37 * CHM];
const mapW = (lon, lat, y = 0) => { const [px, py] = proj(lon, lat); return MAP.clone().add(V((px / CWM - 0.5) * MW, y, (py / CHM - 0.5) * MH)); };
const BORDER = [[-117.1, 32.5], [-114.7, 32.7], [-111, 31.3], [-108.2, 31.3], [-108.2, 31.8], [-106.5, 31.8], [-104.5, 29.6], [-103, 29], [-101.4, 29.8], [-99.5, 27.5], [-97.2, 25.9]];
const MEX = [...BORDER, [-97.7, 22], [-96, 19], [-94.5, 18.2], [-91, 18.6], [-90.5, 21], [-87, 21.5], [-87.5, 18.4], [-88.9, 17.9], [-90.9, 17.8], [-91.4, 16.1], [-92.2, 14.5], [-94, 16], [-96.5, 15.7], [-100, 17], [-103, 18.3], [-105.5, 20.5], [-105.2, 22.5], [-106.5, 23.5], [-109.5, 26.5], [-112.2, 29.3], [-114.8, 31.6], [-114.5, 30], [-112.5, 27.5], [-110, 24], [-109.5, 23], [-111.5, 24.5], [-113.5, 27], [-115.8, 30]];
const LOST = [[-124.2, 42], [-109, 42], [-106, 40], [-106, 38], [-100, 37.5], [-100, 34.5], [-94.5, 33.6], [-93.8, 29.7], ...BORDER.slice().reverse(), [-118.5, 34], [-120.6, 34.6], [-122.5, 37.8], [-124, 40.5]];
const USA = [[-124.7, 49], [-70, 49], [-70, 43], [-70.5, 41.6], [-74, 40.6], [-76, 37], [-75.5, 35.2], [-78, 33.8], [-81, 31.5], [-80.1, 26], [-81.8, 26], [-83, 29], [-85, 29.7], [-89, 30.2], [-90, 29.2], [-93.8, 29.7], [-97.2, 25.9], ...BORDER.slice().reverse(), [-118.5, 34], [-120.6, 34.6], [-122.5, 37.8], [-124, 40.5], [-124.2, 42]];
const CAM = [[-92.2, 14.5], [-91.4, 16.1], [-90.9, 17.8], [-88.9, 17.9], [-88, 16], [-84, 15.8], [-83.2, 15], [-83.5, 12], [-85, 11], [-87, 13], [-90, 13.8]];
function polyPath(g, pts) { g.beginPath(); pts.forEach(([lo, la], i) => { const [x, y] = proj(lo, la); i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.closePath(); }
function mapCanvas(withLost) {
  const [c, g] = canvas2d(CWM, CHM); const r = rng(3);
  g.fillStyle = '#5aa6d6'; g.fillRect(0, 0, CWM, CHM);
  g.strokeStyle = 'rgba(255,255,255,0.25)'; g.lineWidth = 4; for (let i = 0; i < 60; i++) { const x = r() * CWM, y = r() * CHM; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + 20, y - 10, x + 40, y); g.quadraticCurveTo(x + 60, y + 10, x + 80, y); g.stroke(); }
  const land = (pts, col) => { polyPath(g, pts); g.fillStyle = col; g.fill(); g.lineWidth = 9; g.strokeStyle = '#2a1d24'; g.stroke(); };
  land(USA, '#ecd9a6'); land(CAM, '#c9d98a');
  if (withLost) land(LOST, '#7cc46a');
  land(MEX, '#7cc46a');
  // papel viejo: manchas
  for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(110,80,40,${r() * 0.06})`; g.beginPath(); g.arc(r() * CWM, r() * CHM, 20 + r() * 90, 0, 7); g.fill(); }
  g.font = FONT(64); g.textAlign = 'center'; g.fillStyle = '#2a1d24'; const [ux, uy] = proj(-92, 41); g.fillText('ESTADOS UNIDOS', ux, uy);
  const [mx, my] = proj(-102, 23.5); g.fillText('MÉXICO', mx, my);
  const dot = (lon, lat, txt, dx = 0) => { const [x, y] = proj(lon, lat); g.fillStyle = '#c8323b'; g.beginPath(); g.arc(x, y, 18, 0, 7); g.fill(); g.lineWidth = 6; g.strokeStyle = '#2a1d24'; g.stroke(); g.font = FONT(40); g.fillStyle = '#2a1d24'; g.fillText(txt, x + dx, y - 34); };
  dot(-74, 40.7, 'NUEVA YORK', -40); dot(-99.1, 19.4, 'CDMX');
  // marco
  g.strokeStyle = '#5a3a22'; g.lineWidth = 40; g.strokeRect(0, 0, CWM, CHM);
  return c;
}
function lostCanvas() { const [c, g] = canvas2d(CWM, CHM); polyPath(g, LOST); g.fillStyle = '#ecd9a6'; g.fill(); g.save(); g.clip(); g.strokeStyle = 'rgba(200,50,59,0.35)'; g.lineWidth = 10; for (let k = -CHM; k < CWM; k += 60) { g.beginPath(); g.moveTo(k, 0); g.lineTo(k + CHM, CHM); g.stroke(); } g.restore();
  polyPath(g, LOST); g.setLineDash([34, 22]); g.lineWidth = 16; g.strokeStyle = '#c8323b'; g.stroke(); g.setLineDash([]);
  return c; }
function makeMap(scene) {
  const g = new THREE.Group(); g.position.copy(MAP);
  const top = plane(MW, MH, tex(mapCanvas(true))); top.rotation.x = -Math.PI / 2; top.position.y = 0.02; top.receiveShadow = true; g.add(top);
  const lost = new THREE.Mesh(new THREE.PlaneGeometry(MW, MH), new THREE.MeshStandardMaterial({ map: tex(lostCanvas()), transparent: true, opacity: 0, roughness: 0.85, depthWrite: false }));
  lost.rotation.x = -Math.PI / 2; lost.position.y = 0.05; g.add(lost);
  const wood = std({ map: tex(plankCanvas('#5a3a22'), 4, 4) });
  g.add(box(MW + 3, 1.2, MH + 3, wood, 0, -0.6, 0));
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(600, 600), std({ color: '#3a2a20' })); floor.rotation.x = -Math.PI / 2; floor.position.y = -1.2; floor.receiveShadow = true; g.add(floor);
  scene.add(g); return { lost };
}

// ---------- calle de Nueva York, 1866 ----------
function makeNY(scene) {
  const g = new THREE.Group(); g.position.copy(NY);
  const road = new THREE.Mesh(new THREE.PlaneGeometry(220, 12), std({ map: tex(cobbleCanvas(), 40, 2.2), roughness: 0.9 })); road.rotation.x = -Math.PI / 2; road.position.set(0, 0.01, 0); road.receiveShadow = true; g.add(road);
  const walk = std({ map: tex(W.pavingCanvas(), 30, 1), roughness: 0.9 });
  g.add(box(220, 0.2, 4, walk, 0, 0.1, -8)); g.add(box(220, 0.2, 4, walk, 0, 0.1, 8));
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(800, 800), std({ color: '#5a5650' })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; g.add(ground);
  const cols = ['#8a4a36', '#a85a40', '#6e3a2c', '#b07a5a', '#7a5a4a', '#c9a07a', '#93503a'];
  let x = -100, k = 0;
  while (x < 100) { const w = 9 + (k * 7) % 6, h = 12 + (k * 5) % 7; for (const side of [-1, 1]) { const b = W.makeBuilding(w, h, 10, cols[(k + (side > 0 ? 3 : 0)) % cols.length], { floors: 4, seed: k + (side > 0 ? 40 : 0), shutter: ['#2a3a2a', '#3a2a22', '#22303a'][k % 3], trim: '#e8dcc4', roof: 'flat' });
      b.position.set(x + w / 2, 0.2, side * 15); b.rotation.y = side > 0 ? Math.PI : 0; g.add(b); } x += w + 0.4; k++; }
  // faroles de gas
  const iron = std({ color: '#1f2224', metalness: 0.5, roughness: 0.5 }); const lamps = [];
  for (let i = -5; i <= 5; i++) { const lp = new THREE.Group(); lp.add(cyl(0.07, 0.1, 3.6, iron, 0, 1.8, 0, 8)); lp.add(cyl(0.22, 0.12, 0.5, std({ color: '#f6e3a8', emissive: '#f0b050', emissiveIntensity: 0.6 }), 0, 3.85, 0, 6)); lp.add(cyl(0.26, 0.26, 0.06, iron, 0, 4.12, 0, 6)); lp.position.set(i * 14 + 5, 0.2, -6.4); g.add(lp); lamps.push(lp); }
  // carteles de tiendas
  [['DRY GOODS', -30], ['DRUGS', 12], ['HOTEL', 40]].forEach(([t, x2]) => { const s = plane(5, 1, tex(textCanvas([[t, 110, 128]], 1024, 256, '#2a1d14', '#f0d58c', { border: '#c9a24a' })), { roughness: 0.6 }); s.position.set(x2, 4.6, -9.85); g.add(s); });
  // carreta de mano y barriles
  const wood = std({ map: tex(plankCanvas('#7a5032'), 1, 1) });
  [[-6, -7.3], [-5.3, -7.1], [9, -7.2]].forEach(([x2, z]) => g.add(cyl(0.35, 0.3, 0.9, wood, x2, 0.65, z, 12)));
  ink(g, 0.02); scene.add(g); return { lamps };
}

// ---------- selva maya: el chicozapote y su resina ----------
function barkCanvas() { const [c, g] = canvas2d(512, 1024); const r = rng(8); g.fillStyle = '#6a4a34'; g.fillRect(0, 0, 512, 1024); for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '30,18,10' : '150,110,80'},${r() * 0.25})`; g.fillRect(r() * 512, r() * 1024, 3 + r() * 6, 30 + r() * 90); }
  // cortes en zigzag del chiclero, con la resina blanca escurriendo
  g.lineWidth = 16; for (let y = 120; y < 900; y += 110) { g.strokeStyle = '#3a2416'; g.beginPath(); g.moveTo(60, y); g.lineTo(256, y + 70); g.lineTo(452, y); g.stroke(); g.strokeStyle = '#f4efe2'; g.lineWidth = 8; g.beginPath(); g.moveTo(70, y + 6); g.lineTo(256, y + 72); g.lineTo(442, y + 6); g.stroke(); g.lineWidth = 16; }
  g.strokeStyle = '#f4efe2'; g.lineWidth = 10; g.beginPath(); g.moveTo(256, 190); g.lineTo(256, 1024); g.stroke(); return c; }
function makeJungle(scene) {
  const g = new THREE.Group(); g.position.copy(JG);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), std({ color: '#3d6b2e' })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; g.add(ground);
  const trunk = cyl(0.65, 0.85, 16, std({ map: tex(barkCanvas(), 2, 1), roughness: 0.95 }), 0, 8, 0, 20); g.add(trunk);
  const leaf = std({ color: '#2f6a2a', roughness: 0.8 }), leaf2 = std({ color: '#3f8a35', roughness: 0.8 });
  [[0, 17, 0, 5], [3, 15.5, 1, 3.6], [-3, 16, -1, 3.8], [1, 19.5, -1, 3.4], [-2, 14.5, 2, 3]].forEach(([x, y, z, r], i) => g.add(sph(r, i % 2 ? leaf : leaf2, x, y, z)));
  for (const [x, z, a] of [[0, 0, 0.5], [0, 0, 2.6], [0, 0, 4.4]]) { const br = tube([V(0, 12, 0), V(Math.cos(a) * 2, 14, Math.sin(a) * 2), V(Math.cos(a) * 3.5, 15.5, Math.sin(a) * 3.5)], 0.25, std({ color: '#5a3a26' })); g.add(br); }
  // cubeta de lata con resina al pie del tronco
  const tin = std({ color: '#9aa0a6', metalness: 0.6, roughness: 0.4 });
  const bucket = cyl(0.32, 0.26, 0.5, tin, 0.95, 0.25, 0.5, 16); g.add(bucket); const latex = cyl(0.3, 0.3, 0.02, std({ color: '#f4efe2', roughness: 0.3 }), 0.95, 0.47, 0.5, 16); g.add(latex);
  const drip = sph(0.06, std({ color: '#f4efe2', roughness: 0.2 }), 0, 1.2, 0.86); g.add(drip);
  const rr = rng(31);
  for (let i = 0; i < 26; i++) { const a = rr() * Math.PI * 2, d = 7 + rr() * 40; if (Math.hypot(Math.cos(a) * d - 3, Math.sin(a) * d - 8 - 4) < 9) continue; const p = W.makePalm(i + 50, 7 + rr() * 6); p.position.set(Math.cos(a) * d, 0, Math.sin(a) * d - 8); g.add(p); }
  for (let i = 0; i < 40; i++) { const a = rr() * Math.PI * 2, d = 3 + rr() * 26; if (Math.hypot(Math.cos(a) * d - 3, Math.sin(a) * d - 3 - 4) < 8) continue; const b = W.makeBush(i + 7, 1.2 + rr() * 1.8, ['#2f6a2a', '#3f8a35', '#4f9a3a'][i % 3]); b.position.set(Math.cos(a) * d, 0.6, Math.sin(a) * d - 3); g.add(b); }
  ink(g, 0.03); scene.add(g); return { drip, latex };
}

// ---------- cuartos (decorado interior genérico) ----------
function makeRoom(at, { w = 8, d = 7, h = 3.6, wall, floor, ceil = '#3a2c22', win = null }) {
  const g = new THREE.Group(); g.position.copy(at);
  const wm = std({ map: tex(wall, w / 2, h / 2), roughness: 0.95 }), wmS = std({ map: tex(wall, d / 2, h / 2), roughness: 0.95 });
  g.add(box(w, h, 0.2, wm, 0, h / 2, -d / 2)); g.add(box(0.2, h, d, wmS, -w / 2, h / 2, 0)); g.add(box(0.2, h, d, wmS, w / 2, h / 2, 0));
  g.add(box(w, 0.1, d, std({ map: tex(floor, w / 2, d / 2), roughness: 0.8 }), 0, -0.05, 0)); g.add(box(w, 0.1, d, std({ color: ceil }), 0, h + 0.05, 0));
  g.add(box(w, 0.35, 0.06, std({ color: '#3a2618' }), 0, 0.17, -d / 2 + 0.12));
  return g;
}
function windowPane(w, h, col1, col2) { const [c, g] = canvas2d(256, 256); const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, col1); gr.addColorStop(1, col2); g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  g.fillStyle = 'rgba(40,30,40,0.55)'; for (let i = 0; i < 6; i++) g.fillRect(i * 46 - 10, 120 + (i * 37) % 60, 40, 200); const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex(c), toneMapped: false })); return m; }
function addWindow(g, x, y, z, w, h, frame, c1, c2) { const pane = windowPane(w, h, c1, c2); pane.position.set(x, y, z + 0.11); g.add(pane); const fm = std({ color: frame });
  g.add(box(w + 0.2, 0.12, 0.12, fm, x, y + h / 2, z + 0.15)); g.add(box(w + 0.2, 0.12, 0.2, fm, x, y - h / 2, z + 0.15)); g.add(box(0.12, h, 0.12, fm, x - w / 2, y, z + 0.15)); g.add(box(0.12, h, 0.12, fm, x + w / 2, y, z + 0.15)); g.add(box(0.06, h, 0.08, fm, x, y, z + 0.15)); g.add(box(w, 0.06, 0.08, fm, x, y, z + 0.15)); return pane; }

function mxFlagCanvas() { const [c, g] = canvas2d(420, 240); ['#1f8a4c', '#f4f1e8', '#c8323b'].forEach((col, i) => { g.fillStyle = col; g.fillRect(i * 140, 0, 140, 240); }); g.fillStyle = '#7a5a2a'; g.beginPath(); g.ellipse(210, 120, 34, 40, 0, 0, 7); g.fill(); g.fillStyle = '#4a7a2a'; g.beginPath(); g.ellipse(210, 150, 46, 10, 0, 0, 7); g.fill(); return c; }
function chalkCanvas() { const [c] = canvas2d(1024, 640); return c; }
function drawChalk(c, k) { // k: cuánto del dibujo está trazado (0..4)
  const g = c.getContext('2d'); g.fillStyle = '#25392d'; g.fillRect(0, 0, 1024, 640); const r = rng(2); g.fillStyle = 'rgba(255,255,255,0.05)'; for (let i = 0; i < 80; i++) g.fillRect(r() * 1024, r() * 640, 60 + r() * 120, 3);
  g.strokeStyle = '#f1efe6'; g.fillStyle = '#f1efe6'; g.lineWidth = 9; g.lineCap = 'round'; g.textAlign = 'center'; g.font = FONT(58);
  const part = (i) => clamp(k - i);
  if (part(0) > 0) { g.globalAlpha = part(0); g.beginPath(); g.ellipse(150, 230, 90, 60, 0.2, 0, 7); g.stroke(); g.fillText('CHICLE', 150, 360); }
  if (part(1) > 0) { g.globalAlpha = part(1); g.beginPath(); g.moveTo(270, 230); g.lineTo(380, 230); g.lineTo(355, 205); g.moveTo(380, 230); g.lineTo(355, 255); g.stroke(); g.beginPath(); g.arc(500, 230, 85, 0, 7); g.stroke(); g.beginPath(); g.arc(500, 230, 35, 0, 7); g.stroke(); g.fillText('CAUCHO', 500, 360); g.font = FONT(44); g.fillText('BARATO', 500, 410); g.font = FONT(58); }
  if (part(2) > 0) { g.globalAlpha = part(2); g.beginPath(); g.moveTo(620, 230); g.lineTo(720, 230); g.lineTo(695, 205); g.moveTo(720, 230); g.lineTo(695, 255); g.stroke(); g.font = FONT(140); g.fillText('$$$', 860, 280); g.font = FONT(58); }
  if (part(3) > 0) { g.globalAlpha = part(3); for (let i = 0; i < 6; i++) { const x = 200 + i * 120, y = 520; g.beginPath(); g.arc(x, y - 50, 18, 0, 7); g.stroke(); g.beginPath(); g.moveTo(x, y - 32); g.lineTo(x, y + 10); g.moveTo(x - 20, y + 50); g.lineTo(x, y + 10); g.lineTo(x + 20, y + 50); g.moveTo(x + 18, y - 40); g.lineTo(x + 18, y - 90); g.stroke(); } g.fillText('→ MÉXICO', 920, 530); }
  g.globalAlpha = 1;
}
function makeExileRoom(scene) {
  const g = makeRoom(RM, { w: 8, d: 7, wall: wallpaperCanvas('#a8946c', 'rgba(90,60,40,0.22)'), floor: plankCanvas('#6a4a30') });
  const pane = addWindow(g, 2.2, 2.0, -3.5, 1.5, 1.7, '#4a3424', '#bcd2e6', '#e8ddc8');
  const wood = std({ map: tex(plankCanvas('#5a3a24'), 1, 1) });
  // bandera mexicana colgada y retrato enmarcado
  const flag = plane(2.1, 1.2, tex(mxFlagCanvas()), { side: THREE.DoubleSide }); flag.position.set(-1.2, 2.3, -3.38); g.add(flag);
  const [pc, pg] = canvas2d(256, 320); pg.fillStyle = '#3a4a5a'; pg.fillRect(0, 0, 256, 320); pg.fillStyle = '#f4efe6'; pg.beginPath(); pg.ellipse(128, 120, 60, 56, 0, 0, 7); pg.fill(); pg.fillStyle = '#24304f'; pg.beginPath(); pg.ellipse(128, 300, 100, 110, 0, 0, 7); pg.fill(); pg.fillStyle = '#e3b341'; pg.fillRect(40, 205, 50, 18); pg.fillRect(166, 205, 50, 18); pg.fillStyle = '#1d1a24'; pg.fillRect(100, 115, 16, 8); pg.fillRect(140, 115, 16, 8);
  const portrait = plane(0.9, 1.12, tex(pc)); portrait.position.set(0.8, 2.25, -3.37); g.add(portrait); g.add(box(1.06, 1.28, 0.06, std({ color: '#c9a24a', metalness: 0.5, roughness: 0.4 }), 0.8, 2.25, -3.41));
  // cama, mesita con vela, silla, baúl
  g.add(box(2.0, 0.45, 1.2, std({ color: '#d9cdb0' }), -2.7, 0.45, -2.6)); g.add(box(2.0, 0.25, 1.2, wood, -2.7, 0.15, -2.6)); g.add(box(0.1, 1.1, 1.2, wood, -3.7, 0.55, -2.6));
  g.add(box(0.7, 0.06, 0.5, wood, 2.9, 0.78, -2.6)); for (const [x, z] of [[2.6, -2.8], [3.2, -2.8], [2.6, -2.4], [3.2, -2.4]]) g.add(box(0.05, 0.78, 0.05, wood, x, 0.39, z));
  g.add(cyl(0.04, 0.04, 0.22, std({ color: '#f4efe2' }), 2.9, 0.92, -2.6, 8)); const flame = glow('#ffb35a', 0.35); flame.position.set(RM.x + 2.9, 1.07, -2.6); scene.add(flame);
  g.add(box(0.9, 0.55, 0.55, std({ map: tex(plankCanvas('#7a4a2a'), 1, 1) }), -0.6, 0.28, -3.0));
  const chair = new THREE.Group(); chair.add(box(0.5, 0.05, 0.5, wood, 0, 0.48, 0)); for (const [x, z] of [[-0.22, -0.22], [0.22, -0.22], [-0.22, 0.22], [0.22, 0.22]]) chair.add(box(0.05, 0.48, 0.05, wood, x, 0.24, z)); chair.add(box(0.5, 0.55, 0.05, wood, 0, 0.78, -0.23)); chair.position.set(2.0, 0, -1.4); g.add(chair);
  // pizarrón en caballete con el plan dibujado
  const cc = chalkCanvas(); drawChalk(cc, 0); const ct = tex(cc); const board = plane(2.4, 1.5, ct); board.position.set(-1.6, 1.55, -0.6); board.rotation.y = 0.55; g.add(board);
  const bf = box(2.55, 1.65, 0.05, wood, 0, 0, -0.04); board.add(bf); bf.castShadow = false;
  ink(g, 0.015); scene.add(g);
  return { pane, flame, chalk: cc, chalkT: ct, board, boardPos: RM.clone().add(V(-1.6, 1.55, -0.6)) };
}

// ---------- taller de Adams ----------
function makeWorkshop(scene) {
  const g = makeRoom(WS, { w: 9, d: 7, wall: brickCanvas('#8a4a32'), floor: plankCanvas('#5e4430') });
  addWindow(g, -2.6, 2.1, -3.5, 1.6, 1.4, '#3a2a1e', '#d8e4ee', '#f2e6cf');
  const wood = std({ map: tex(plankCanvas('#7a5032'), 1, 1) }), iron = std({ color: '#2a2a2e', metalness: 0.4, roughness: 0.5 });
  // mesa de trabajo
  g.add(box(3.4, 0.1, 1.0, wood, 0.6, 0.95, -2.6)); for (const [x, z] of [[-1.0, -3.0], [2.2, -3.0], [-1.0, -2.2], [2.2, -2.2]]) g.add(box(0.08, 0.95, 0.08, wood, x, 0.47, z));
  // repisas con frascos
  g.add(box(3.0, 0.06, 0.35, wood, 0.6, 2.3, -3.3)); const rr = rng(5); for (let i = 0; i < 10; i++) g.add(cyl(0.08, 0.08, 0.22 + rr() * 0.12, std({ color: ['#4a7a6a', '#8a5a2a', '#c9b48a', '#5a4a8a'][i % 4], roughness: 0.3 }), -0.7 + i * 0.28, 2.45, -3.3, 10));
  // estufa de hierro con olla humeante
  g.add(box(1.1, 0.8, 0.8, iron, 3.3, 0.4, -2.6)); g.add(cyl(0.1, 0.1, 2.8, iron, 3.5, 2.2, -2.9, 8));
  const pot = cyl(0.36, 0.3, 0.45, std({ color: '#7a7a84', metalness: 0.5, roughness: 0.4 }), 3.3, 1.03, -2.5, 18); g.add(pot);
  const goo = cyl(0.33, 0.33, 0.02, std({ color: '#a8916a', roughness: 0.35 }), 3.3, 1.2, -2.5, 18); g.add(goo);
  const fire = glow('#ff7a2a', 0.8, 0.8); fire.position.set(WS.x + 3.3, 0.35, -2.15); scene.add(fire);
  // objetos de prueba sobre la mesa: rueda con llanta, bota, pelota
  const wheel = new THREE.Group(); const rim = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.04, 8, 28), wood); wheel.add(rim);
  for (let i = 0; i < 8; i++) { const sp = box(0.03, 0.8, 0.03, wood, 0, 0, 0); sp.rotation.z = i * Math.PI / 8; wheel.add(sp); } wheel.add(cyl(0.08, 0.08, 0.1, wood, 0, 0, 0, 10)).children.at(-1).rotation.x = Math.PI / 2;
  const tire = new THREE.Mesh(new THREE.TorusGeometry(0.47, 0.07, 10, 32), std({ color: '#8a7a64', roughness: 0.5 })); wheel.add(tire);
  wheel.position.set(-0.4, 1.47, -2.6); g.add(wheel);
  const tDrip = sph(0.07, std({ color: '#8a7a64', roughness: 0.4 }), -0.4, 1.0, -2.55); g.add(tDrip);
  const boot = new THREE.Group(); const bm = std({ color: '#8a7a64', roughness: 0.5 }); boot.add(box(0.22, 0.5, 0.24, bm, 0, 0.25, 0)); boot.add(box(0.46, 0.14, 0.24, bm, 0.12, 0.07, 0)); boot.position.set(0.7, 1.0, -2.5); g.add(boot);
  const ball = sph(0.14, std({ color: '#8a7a64', roughness: 0.45 }), 1.6, 1.14, -2.5); g.add(ball);
  // cajones con resina
  const crate = std({ map: tex(textCanvas([['CHICLE', 64, 128, '#3a2416']], 256, 256, '#b8925a', '#3a2416', { border: '#6a4a2a', bw: 18 })) });
  [[-3.6, -2.8], [-3.0, -2.9], [-3.4, -2.2]].forEach(([x, z], i) => g.add(box(0.6, 0.6, 0.6, crate, x, 0.3 + (i === 1 ? 0 : 0), z)));
  ink(g, 0.012); scene.add(g);
  return { wheel, tire, tDrip, boot, ball, goo, fire, potPos: WS.clone().add(V(3.3, 1.2, -2.5)) };
}

// ---------- almacén lleno de resina (y luego de cajas ADAMS) ----------
function makeWarehouse(scene) {
  const g = makeRoom(WH, { w: 26, d: 30, h: 10, wall: brickCanvas('#7a4632'), floor: plankCanvas('#4e3a2a'), ceil: '#2a2018' });
  for (let i = -2; i <= 2; i++) addWindow(g, i * 5, 7.2, -15, 2.2, 2.2, '#2a2018', '#f2ead8', '#d8e4ee');
  const resin = std({ color: '#b39c76', roughness: 0.55 }); const blk = new THREE.BoxGeometry(0.7, 0.4, 0.5);
  const rr = rng(17); const N = 900; const im = new THREE.InstancedMesh(blk, resin, N); const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  for (let i = 0; i < N; i++) { const pile = i % 3; const cxp = [-7, 0, 7][pile], czp = [-8, -10, -7][pile]; const a = rr() * Math.PI * 2, rad = Math.sqrt(rr()) * 4.6; const hgt = (1 - rad / 4.8) * 5.2 * rr() ** 0.5;
    e.set((rr() - 0.5) * 0.6, rr() * 3, (rr() - 0.5) * 0.6); q.setFromEuler(e); const s = 0.8 + rr() * 0.5; m4.compose(V(cxp + Math.cos(a) * rad, 0.2 + hgt, czp + Math.sin(a) * rad), q, V(s, s, s)); im.setMatrixAt(i, m4); }
  im.castShadow = true; im.receiveShadow = true; g.add(im);
  const crate = std({ map: tex(textCanvas([['CHICLE', 64, 128, '#3a2416']], 256, 256, '#b8925a', '#3a2416', { border: '#6a4a2a', bw: 18 })) });
  for (let i = 0; i < 14; i++) g.add(box(0.9, 0.9, 0.9, crate, -10 + (i % 7) * 3.2 + rr(), 0.45 + Math.floor(i / 7) * 0.9, -2 - (i % 3)));
  // rincón de la fábrica: cajas ADAMS apiladas (para el final feliz)
  const adams = std({ map: tex(textCanvas([['ADAMS', 70, 100, '#8a1f24'], ['NEW YORK', 34, 160, '#2a1d14'], ['GUM', 34, 200, '#2a1d14']], 256, 256, '#f2e2b0', '#2a1d14', { border: '#8a1f24', bw: 14 })) });
  for (let i = 0; i < 24; i++) g.add(box(0.8, 0.8, 0.8, adams, 7 + (i % 6) * 0.85, 0.4 + Math.floor(i / 6) * 0.8, 6 - Math.floor(i / 12) * 0.9));
  const beams = []; for (let i = -2; i <= 2; i++) { const b = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 14), new THREE.MeshBasicMaterial({ color: '#fff1cf', transparent: true, opacity: 0.12, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })); b.position.set(WH.x + i * 5, 4.2, -9); b.rotation.x = 0.55; scene.add(b); beams.push(b); }
  const seat = box(0.9, 0.9, 0.9, crate, 0, 0.45, 2); g.add(seat);
  ink(g, 0.015); scene.add(g); return { beams };
}

// ---------- farmacia de 1869 ----------
function makePharmacy(scene) {
  const g = makeRoom(PH, { w: 10, d: 8, h: 4, wall: wallpaperCanvas('#d9c9a0', 'rgba(120,90,50,0.2)'), floor: (() => { const [c, x] = canvas2d(256, 256); for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { x.fillStyle = (i + j) % 2 ? '#2a2420' : '#efe6d2'; x.fillRect(i * 32, j * 32, 32, 32); } return c; })() });
  const wood = std({ map: tex(plankCanvas('#5a3420'), 1, 1) }), marble = std({ color: '#efeae0', roughness: 0.3 });
  // mostrador
  g.add(box(5.2, 1.0, 0.8, wood, 0.4, 0.5, -1.4)); g.add(box(5.4, 0.08, 0.95, marble, 0.4, 1.04, -1.4));
  // estantes con frascos de botica
  for (let k = 0; k < 3; k++) { g.add(box(6.4, 0.06, 0.4, wood, 0.4, 1.4 + k * 0.7, -3.8)); for (let i = 0; i < 14; i++) { const col = ['#4a7a9a', '#b8562a', '#4a8a5a', '#c9a24a', '#8a4a7a'][(i + k) % 5]; g.add(cyl(0.12, 0.12, 0.32, std({ color: col, roughness: 0.2, metalness: 0.1 }), -2.5 + i * 0.43, 1.6 + k * 0.7, -3.75, 12)); g.add(cyl(0.08, 0.08, 0.06, std({ color: '#2a2420' }), -2.5 + i * 0.43, 1.79 + k * 0.7, -3.75, 10)); } }
  const sign = plane(3.4, 0.7, tex(textCanvas([['FARMACIA', 120, 128]], 1024, 256, '#1f3a2a', '#f0d58c', { border: '#c9a24a' }))); sign.position.set(0.4, 3.55, -3.88); g.add(sign);
  // frascos de dulces de vidrio sobre el mostrador
  const glass = new THREE.MeshStandardMaterial({ color: '#dfeef2', transparent: true, opacity: 0.35, roughness: 0.05 });
  const jars = []; [[-1.2, '#ff7aa8'], [-0.4, '#f4efe2'], [0.4, '#ffd23f'], [1.2, '#7ad0ff']].forEach(([x, c], i) => { const jg = new THREE.Group(); jg.add(new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.18, 0.4, 16), glass)); const fill = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.22, 16), std({ color: c, roughness: 0.4 })); fill.position.y = -0.08; jg.add(fill); jg.add(cyl(0.12, 0.12, 0.06, std({ color: '#c9a24a', metalness: 0.5 }), 0, 0.23, 0, 12)); jg.position.set(PH.x + x, 1.29, -1.3); scene.add(jg); jars.push(jg); });
  // puerta con vidrio a la calle
  addWindow(g, -4.0, 1.6, -4.0, 1.3, 2.4, '#3a2618', '#d8e4ee', '#c9d6e0');
  ink(g, 0.012); scene.add(g); return { jars, counterY: 1.08 };
}

// ---------- tiendita mexicana de hoy ----------
function makeTiendita(scene) {
  const [wc, wx] = canvas2d(256, 256); wx.fillStyle = '#ff7eb6'; wx.fillRect(0, 0, 256, 256); wx.fillStyle = '#3fc1c9'; wx.fillRect(0, 170, 256, 86); wx.fillStyle = '#ffd23f'; wx.fillRect(0, 160, 256, 10);
  const [fc, fx] = canvas2d(256, 256); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { fx.fillStyle = (i + j) % 2 ? '#d9cfc0' : '#efe8dc'; fx.fillRect(i * 64, j * 64, 64, 64); }
  const g = makeRoom(TD, { w: 9, d: 7, h: 3.4, wall: wc, floor: fc, ceil: '#f4f1ea' });
  const metal = std({ color: '#d8dde2', metalness: 0.4, roughness: 0.4 }); const rr = rng(23);
  const pcol = ['#ff4d4d', '#ffd23f', '#3a7bd5', '#2ecc71', '#ff8c1a', '#9b59b6', '#f4f1ea', '#e84393'];
  for (let k = 0; k < 4; k++) { g.add(box(6.5, 0.05, 0.45, metal, 0, 0.6 + k * 0.6, -3.2)); for (let i = 0; i < 22; i++) { const h = 0.25 + rr() * 0.25; g.add(box(0.24, h, 0.3, std({ color: pcol[Math.floor(rr() * pcol.length)], roughness: 0.5 }), -3.0 + i * 0.29, 0.63 + k * 0.6 + h / 2, -3.2)); } }
  // bolsitas colgadas
  for (let i = 0; i < 10; i++) { const b = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.42), std({ color: pcol[i % pcol.length], side: THREE.DoubleSide, roughness: 0.3, metalness: 0.2 })); b.position.set(TD.x - 3.6 + i * 0.32, 2.75 - (i % 2) * 0.06, -2.2); scene.add(b); }
  const sign = plane(3.6, 0.7, tex(textCanvas([['ABARROTES', 110, 128]], 1024, 256, '#ffd23f', '#c8323b', { border: '#c8323b' }))); sign.position.set(0, 2.95, -3.38); g.add(sign);
  // mostrador con la cajita de chicles
  g.add(box(3.6, 1.0, 0.8, std({ color: '#3fc1c9' }), 0.6, 0.5, -1.2)); g.add(box(3.8, 0.06, 0.9, std({ color: '#f4f1ea', roughness: 0.4 }), 0.6, 1.03, -1.2));
  const label = textCanvas([['CHICLETS', 96, 110, '#ffffff'], ['ADAMS', 150, 260, '#c8323b']], 512, 360, '#ffd23f', '#ffffff', { border: '#c8323b', bw: 16 });
  const lt = tex(label); const boxM = [std({ color: '#ffd23f' }), std({ color: '#ffd23f' }), std({ color: '#ffd23f' }), std({ color: '#ffd23f' }), std({ map: lt, roughness: 0.4 }), std({ color: '#ffd23f' })];
  const display = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.42, 0.3), boxM); display.position.set(TD.x + 0.9, 1.27, -1.05); display.rotation.y = -0.15; display.castShadow = true; scene.add(display);
  const packs = []; for (let i = 0; i < 6; i++) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.03, 0.18), std({ color: ['#ffd23f', '#3fc1c9', '#ff7eb6'][i % 3] })); p.position.set(TD.x + 0.68 + (i % 3) * 0.12, 1.08, -0.84 + Math.floor(i / 3) * 0.08); scene.add(p); packs.push(p); }
  ink(g, 0.012); scene.add(g); return { display, displayPos: display.position.clone() };
}

// ---------- utilería ----------
function makeResin() { const m = sh(new THREE.Mesh(new THREE.DodecahedronGeometry(0.16, 0), std({ color: '#c2a87e', roughness: 0.45 }))); m.scale.set(1.5, 0.85, 1.1); return m; }
function makePenny() { const [c, g] = canvas2d(256, 256); const gr = g.createRadialGradient(110, 100, 20, 128, 128, 128); gr.addColorStop(0, '#f6b98a'); gr.addColorStop(1, '#a8582a'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); g.strokeStyle = '#7a3a1a'; g.lineWidth = 10; g.beginPath(); g.arc(128, 128, 110, 0, 7); g.stroke(); g.fillStyle = '#6a2e12'; g.font = FONT(110); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('1¢', 128, 132);
  const face = std({ map: tex(c), metalness: 0.5, roughness: 0.35 }); const m = new THREE.Group(); const rim = cyl(1, 1, 0.12, std({ color: '#b8683a', metalness: 0.6, roughness: 0.3 }), 0, 0, 0, 32); m.add(rim); const f = new THREE.Mesh(new THREE.CircleGeometry(0.99, 32), face); f.rotation.x = -Math.PI / 2; f.position.y = 0.061; m.add(f); return m; }

export async function setup({ timeline, env, scale = 1 }) {
  const RW = Math.round(WIDTH * scale), RH = Math.round(HEIGHT * scale);
  const glCanvas = document.createElement('canvas'); glCanvas.width = RW; glCanvas.height = RH;
  const renderer = new THREE.WebGLRenderer({ canvas: glCanvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(RW, RH, false);
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.1;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.outputColorSpace = THREE.SRGBColorSpace;
  const out = document.createElement('canvas'); out.width = RW; out.height = RH; document.body.appendChild(out); const octx = out.getContext('2d');
  const acc = document.createElement('canvas'); acc.width = RW; acc.height = RH; const actx = acc.getContext('2d');
  const small = document.createElement('canvas'); small.width = Math.round(RW / 4); small.height = Math.round(RH / 4); const sctx = small.getContext('2d');
  await document.fonts.load('900 100px Montserrat');

  const scene = new THREE.Scene(); const camera = new THREE.PerspectiveCamera(50, RW / RH, 0.05, 6000);
  const sky = makeSky(); scene.add(sky);
  const hemi = new THREE.HemisphereLight('#d6ebff', '#8a7a6f', 1.0); scene.add(hemi);
  const sun = new THREE.DirectionalLight('#fff0d2', 2.6); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.04;
  const sc = sun.shadow.camera; sc.left = -40; sc.right = 40; sc.top = 40; sc.bottom = -40; sc.near = 1; sc.far = 300; scene.add(sun, sun.target);
  const lamp = new THREE.PointLight('#ffc98a', 0, 14, 1.3); scene.add(lamp);
  const lamp2 = new THREE.PointLight('#ffe2b8', 0, 16, 1.2); scene.add(lamp2);

  const map = makeMap(scene); const ny = makeNY(scene); const jungle = makeJungle(scene); const room = makeExileRoom(scene);
  const shop = makeWorkshop(scene); const ware = makeWarehouse(scene); const pharm = makePharmacy(scene); const tienda = makeTiendita(scene);

  // personajes
  const SA = new Character({ jacket: '#24304f', shirt: '#f2efe6', tie: null, pants: '#24304f', shoes: '#1d1712', hair: '#c9c4ba', headR: 0.27, epaulettes: '#e3b341', sash: ['#1f8a4c', '#f2efe6', '#c8323b'], pegLeg: true, button: '#e3b341' });
  const AD = new Character({ jacket: '#6a4a35', shirt: '#efe8d8', tie: '#2a2a30', pants: '#4a4540', shoes: '#2a2018', hair: '#5a3a22', beard: '#5a3a22', apron: '#d9cdb0', headR: 0.26 });
  const ADR = new Character({ jacket: '#2a2a35', shirt: '#f4f1ea', tie: '#8a1f24', pants: '#2a2a35', shoes: '#1d1712', hair: '#5a3a22', beard: '#5a3a22', hat: 'top', headR: 0.26, button: '#c9a24a' });
  const GIRL = new Character({ scale: 0.72, jacket: '#5b8bd1', shirt: '#ffffff', tie: null, skirt: '#5b8bd1', pants: '#f2efe6', shoes: '#2a2018', hair: '#7a4a22', hairStyle: 'pigtails', bow: '#e2453c', headR: 0.28, button: '#ffffff' });
  const PHM = new Character({ gown: '#f4f2ec', pants: '#3a3a40', shoes: '#1d1712', hair: '#2a2420', mustache: true, glasses: true, headR: 0.25 });
  const KID = new Character({ scale: 0.74, jacket: '#ff5a8a', shirt: '#ff5a8a', tie: null, pants: '#3b5b9a', shoes: '#f4f1ea', hair: '#2a1a12', hairStyle: 'pigtails', bow: '#ffd23f', headR: 0.28, button: '#ff5a8a' });
  const SOL = [0, 1, 2, 3, 4].map((i) => new Character({ jacket: '#2c3f6e', shirt: '#f2efe6', tie: null, pants: '#e9e2d0', shoes: '#1d1712', hat: 'kepi', capColor: '#2c3f6e', belt: '#f2efe6', headR: 0.25 + (i % 2) * 0.01, mustache: i % 2 === 0, button: '#e3b341' }));
  const cast = [SA, AD, ADR, GIRL, PHM, KID, ...SOL]; for (const c of cast) scene.add(c.group);

  // utilería móvil
  const resinHand = makeResin(); scene.add(resinHand);
  const penny = makePenny(); penny.scale.setScalar(0.07); scene.add(penny);
  const coins = []; for (let i = 0; i < 40; i++) { const c = makePenny(); c.scale.setScalar(0.12); scene.add(c); coins.push(c); }
  const steam = []; for (let i = 0; i < 10; i++) { const s = glow('#ffffff', 0.5, 0); s.material.blending = THREE.NormalBlending; scene.add(s); steam.push(s); }
  const spark = []; for (let i = 0; i < 8; i++) { const s = glow('#ffe58a', 0.25, 0); scene.add(s); spark.push(s); }
  const moth = glow('#f4efe2', 0.12, 0); moth.material.blending = THREE.NormalBlending; scene.add(moth);
  const pathMat = new THREE.MeshStandardMaterial({ color: '#c8323b', roughness: 0.5 }); const pathDots = [];
  for (let i = 0; i < 40; i++) { const u = i / 39; const lon = lerp(-74, -99.1, u), lat = lerp(40.7, 19.4, u) + Math.sin(u * Math.PI) * 4; const d = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.08, 0.2), pathMat); d.position.copy(mapW(lon, lat, 0.08)); const n = mapW(lerp(-74, -99.1, u + 0.01), lerp(40.7, 19.4, u + 0.01) + Math.sin((u + 0.01) * Math.PI) * 4); d.lookAt(n.x, d.position.y, n.z); scene.add(d); pathDots.push(d); }

  // tiempos
  const L = Object.fromEntries(timeline.lines.map((l) => [l.id, l])); const DUR = timeline.duration;
  const wd = (id, w, nth = 0) => L[id].words.filter((x) => x.w.replace(/[¡¿.,!?:]/g, '').toLowerCase().startsWith(w))[nth].s;
  const blinkAt = (t, seed) => { const p = (t + seed * 1.37) % 3.1; return p < 0.12 ? Math.sin((p / 0.12) * Math.PI) : 0; };
  const T = {
    perd: wd('l01', 'perdió'), ny: wd('l01', 'se'), plan: wd('l01', 'plan'), poder: wd('l01', 'poder'), plan2: wd('l02', 'plan'), resina: wd('l02', 'resina'), selva: wd('l02', 'selva'),
    once: wd('l03', 'once'), exil: wd('l04', 'exiliado'), sin: wd('l04', 'sin'), eu: wd('l05', 'estados'), sust: wd('l05', 'sustituto'), caucho: wd('l05', 'caucho'),
    gan: wd('l06', 'ganancias'), ejer: wd('l06', 'ejército'), regr: wd('l06', 'regresar'), mex: wd('l06', 'méxico'), pasa: wd('l07', 'pasa'), thomas: wd('l07', 'thomas'),
    hierve: wd('l08', 'hierve'), mezcla: wd('l08', 'mezcla'), llantas: wd('l08', 'llantas'), botas: wd('l08', 'botas'), jug: wd('l08', 'juguetes'), nada: wd('l09', 'nada'),
    centavo1: wd('l10', 'centavo'), almacen: wd('l11', 'almacén'), farm: wd('l12', 'farmacia'), nina: wd('l12', 'niña'), cent2: wd('l12', 'centavo'), entiende: wd('l13', 'entiende'),
    nunca: wd('l14', 'nunca'), rico: wd('l15', 'rico'), chicle: wd('l16', 'chicle'), hoy: wd('l17', 'hoy'), chiclets: wd('l17', 'chiclets'), adams: wd('l17', 'adams'),
  };
  const S = {
    map: 0, ny: T.ny - 0.06, jungle: T.resina - 0.06, intro: L.l03.start - 0.1, eleven: T.once - 0.05, broke: L.l04.start - 0.08, idea: L.l05.start - 0.1, board: T.sust - 0.05,
    army: L.l06.start - 0.1, hand: L.l07.start - 0.1, adams: T.thomas - 0.05, boil: L.l08.start - 0.08, tire: T.llantas - 0.05, boot: T.botas - 0.05, toy: T.jug - 0.05,
    fail: L.l09.start - 0.08, leave: L.l10.start - 0.1, ware: L.l11.start - 0.1, pharm: L.l12.start - 0.1, girl: T.nina - 0.05, eureka: L.l13.start - 0.08,
    saEnd: L.l14.start - 0.1, rich: L.l15.start - 0.08, chicle: L.l16.start - 0.1, tienda: L.l17.start - 0.1, box: T.chiclets - 0.05, adamsBox: T.adams - 0.05,
  };
  const trans = { ny: 'whip', jungle: 'cut', intro: 'flash', eleven: 'punch', broke: 'cut', idea: 'whip', board: 'cut', army: 'whip', hand: 'whip', adams: 'punch', boil: 'cut', tire: 'cut', boot: 'cut', toy: 'cut',
    fail: 'punch', leave: 'whip', ware: 'cut', pharm: 'whip', girl: 'cut', eureka: 'punch', saEnd: 'flash', rich: 'whip', chicle: 'cut', tienda: 'flash', box: 'cut', adamsBox: 'punch' };

  // posiciones de personajes
  const P = {
    saMap: mapW(-104.5, 30.5), saNY: (t) => NY.clone().add(V(lerp(-6, -1.5, clamp((t - S.ny) / 2.2)), 0.2, -6.6)), saRoom: RM.clone().add(V(-0.1, 0, -2.2)), saBoard: RM.clone().add(V(0.4, 0, -0.9)),
    saArmy: mapW(-74.5, 41.2), saShop: WS.clone().add(V(-1.0, 0, -1.4)), adShop: WS.clone().add(V(0.4, 0, -1.6)), adPot: WS.clone().add(V(4.05, 0, -1.9)),
    adWare: WH.clone().add(V(0, 0.9, 2.0)), adPharm: PH.clone().add(V(-2.6, 0, 0.2)), girl: PH.clone().add(V(0.0, 0, -0.55)), phm: PH.clone().add(V(0.3, 0, -2.4)),
    saEnd: RM.clone().add(V(2.0, 0, -1.4)), adRich: WH.clone().add(V(9.2, 0, 8.2)), kid: TD.clone().add(V(0.2, 0, -0.35)),
  };
  const head = (p, h = 1.42) => p.clone().add(V(0, h, 0));

  // planos (la cámara siempre se mueve y viaja hacia lo que se nombra)
  const shotList = [
    ['map', (u) => ({ p: MAP.clone().add(V(lerp(-6, -3, u), lerp(50, 22, smooth(u)), lerp(42, 27, smooth(u)))), l: MAP.clone().add(V(lerp(-8, -9, u), lerp(0, 4, u), lerp(4, 0, u))), fov: 50 })],
    ['ny', (u, t) => { const sa = P.saNY(t); return { p: sa.clone().add(V(lerp(4, 2.4, u), lerp(1.5, 1.35, u), lerp(5, 3.0, u))), l: sa.clone().add(V(lerp(-1, 0, u), lerp(2.6, 1.2, smooth(u * 1.4)), 0)), fov: 52 }; }],
    ['jungle', (u) => ({ p: JG.clone().add(V(lerp(3.2, 2.6, u), lerp(1.3, 1.1, u), lerp(4.6, 3.4, u))), l: JG.clone().add(V(0.3, lerp(5.5, 1.0, smooth(u)), 0)), fov: 54 })],
    ['intro', (u) => ({ p: P.saRoom.clone().add(V(lerp(-0.6, 0.2, u), lerp(1.0, 1.2, u), lerp(3.8, 2.8, u))), l: head(P.saRoom, lerp(1.4, 1.5, u)), fov: 46 })],
    ['eleven', (u) => ({ p: P.saRoom.clone().add(V(0.25, 1.38, lerp(1.6, 1.25, smooth(u)))), l: head(P.saRoom, 1.36), fov: 42 })],
    ['broke', (u) => ({ p: P.saRoom.clone().add(V(lerp(1.8, 1.2, u), lerp(0.75, 0.85, u), lerp(3.6, 3.0, u))), l: head(P.saRoom, 1.0), fov: 54 })],
    ['idea', (u) => ({ p: P.saBoard.clone().add(V(lerp(1.2, 0.8, u), 1.5, lerp(3.6, 3.1, u))), l: room.boardPos.clone().lerp(head(P.saBoard), 0.5).add(V(0, -0.1, 0)), fov: 54 })],
    ['board', (u) => ({ p: room.boardPos.clone().add(V(lerp(0.95, 0.75, u), 0.05, lerp(1.55, 1.25, u))), l: room.boardPos.clone().add(V(lerp(0.0, 0.25, u), -0.05, 0)), fov: 46 })],
    ['army', (u, t) => { const k = ramp(t, T.regr - 0.1, T.mex + 0.4); return { p: P.saArmy.clone().add(V(lerp(3.5, 2, u) - k * 10, lerp(1.6, 2.2, u) + k * 42, lerp(4.5, 3.6, u) + k * 30)), l: P.saArmy.clone().add(V(-k * 15, lerp(1.0, 0.8, u) - k * 0.8, k * 10)), fov: 52 }; }],
    ['hand', (u) => ({ p: WS.clone().add(V(lerp(-0.6, -0.1, u), 1.45, lerp(2.2, 1.5, u))), l: WS.clone().add(V(-0.3, 1.2, -1.5)), fov: 50 })],
    ['adams', (u) => ({ p: P.adShop.clone().add(V(-0.25, 1.4, lerp(1.35, 1.1, smooth(u)))), l: head(P.adShop, 1.36), fov: 42 })],
    ['boil', (u, t) => ({ p: shop.potPos.clone().add(V(lerp(-2.1, -1.7, u), lerp(1.0, 0.85, u), lerp(2.5, 2.1, u))), l: shop.potPos.clone().add(V(0.35, 0.05, 0.1)), fov: 50 })],
    ['tire', (u) => ({ p: WS.clone().add(V(-0.4 + lerp(-0.5, -0.2, u), 1.5, -1.25)), l: WS.clone().add(V(-0.4, 1.35, -2.6)), fov: 46 })],
    ['boot', (u) => ({ p: WS.clone().add(V(0.75 + lerp(0.5, 0.3, u), 1.5, lerp(-1.0, -1.2, u))), l: WS.clone().add(V(0.75, 1.15, -2.5)), fov: 46 })],
    ['toy', (u) => ({ p: WS.clone().add(V(1.6 + lerp(-0.3, 0, u), 1.4, -1.45)), l: WS.clone().add(V(1.6, 1.2, -2.5)), fov: 46 })],
    ['fail', (u) => ({ p: P.adShop.clone().add(V(0.15, 1.38, lerp(1.25, 0.95, smooth(u)))), l: head(P.adShop, 1.34), fov: 42 })],
    ['leave', (u, t) => ({ p: NY.clone().add(V(lerp(-2, -3, u), 1.5, lerp(-2.5, -2.0, u))), l: NY.clone().add(V(lerp(4, 8, u), 1.4, -6.8)), fov: 50 })],
    ['ware', (u) => ({ p: P.adWare.clone().add(V(lerp(0.2, 1.5, smoother(u)), lerp(0.5, 4.5, smoother(u)), lerp(1.8, 10, smoother(u)))), l: WH.clone().add(V(0, lerp(1.5, 2.6, u), lerp(1.8, -6, smoother(u)))), fov: 52 })],
    ['pharm', (u) => ({ p: PH.clone().add(V(lerp(3.2, 2.4, u), 1.6, lerp(3.2, 2.4, u))), l: PH.clone().add(V(-0.8, 1.2, -1.2)), fov: 54 })],
    ['girl', (u, t) => { const k = ramp(t, T.cent2 - 0.25, T.cent2 + 0.1); return { p: P.girl.clone().add(V(lerp(1.5, 1.2, u), lerp(1.2, 1.25, u), lerp(1.3, 1.0, u) - k * 0.2)), l: P.girl.clone().add(V(-0.05, lerp(0.85, 0.95, k), -0.6)), fov: lerp(50, 44, k) }; }],
    ['eureka', (u) => ({ p: P.adPharm.clone().add(V(0.3, 1.4, lerp(1.5, 0.95, smooth(u)))), l: head(P.adPharm, 1.38), fov: 42 })],
    ['saEnd', (u) => ({ p: P.saEnd.clone().add(V(lerp(-1.6, -1.2, u), lerp(1.6, 1.3, u), lerp(2.4, 1.9, u))), l: P.saEnd.clone().add(V(0, 0.9, 0)), fov: 48 })],
    ['rich', (u) => ({ p: P.adRich.clone().add(V(lerp(-1.6, -1.0, u), lerp(1.0, 0.9, u), lerp(3.2, 2.6, u))), l: P.adRich.clone().add(V(0.4, lerp(1.4, 1.6, u), -1)), fov: 54 })],
    ['chicle', (u) => ({ p: WS.clone().add(V(-3.4 + lerp(0.8, 0.5, u), lerp(1.4, 1.1, u), -1.8)), l: WS.clone().add(V(-3.4, 0.65, -2.6)), fov: 46 })],
    ['tienda', (u) => ({ p: TD.clone().add(V(lerp(2.6, 1.8, u), lerp(1.4, 1.35, u), lerp(2.8, 2.0, u))), l: TD.clone().add(V(0.4, 1.1, -1.0)), fov: 54 })],
    ['box', (u) => ({ p: tienda.displayPos.clone().add(V(lerp(0.15, 0.08, u), lerp(0.25, 0.1, u), lerp(1.3, 0.95, smooth(u)))), l: tienda.displayPos.clone().add(V(0, 0.02, 0)), fov: 44 })],
    ['adamsBox', (u) => ({ p: tienda.displayPos.clone().add(V(0.05, 0.0, lerp(0.75, 0.62, smooth(u)))), l: tienda.displayPos.clone().add(V(0, -0.06, 0)), fov: 40 })],
  ];
  const shots = shotList.map(([id, cam]) => ({ id, t: S[id], cam, into: trans[id] || null })).sort((a, b) => a.t - b.t);
  const WIN = 0.15;
  function camAt(t) {
    let i = 0; while (i < shots.length - 1 && shots[i + 1].t <= t) i++;
    const a = shots[i].t, b = i + 1 < shots.length ? shots[i + 1].t : DUR; const u = clamp((t - a) / (b - a));
    const c = shots[i].cam(smoother(u) * 0.4 + u * 0.6, t); const into = shots[i].into, outof = i + 1 < shots.length ? shots[i + 1].into : null; const din = t - a, dout = b - t;
    const k = Math.max(0, 1 - din / 0.22); if (into === 'cut') c.fov *= 1 + 0.08 * k * k; if (into === 'punch') c.fov *= 1 + 0.35 * Math.pow(Math.max(0, 1 - din / 0.18), 2);
    let yaw = 0;
    if (outof === 'whip' && dout < WIN) yaw += Math.pow(1 - dout / WIN, 3) * 1.0;
    if (into === 'whip' && din < WIN) yaw -= Math.pow(1 - din / WIN, 3) * 1.0;
    if (into === 'flash' && din < 0.35) c.fov *= 1 + 0.18 * Math.pow(1 - din / 0.35, 2);
    if (yaw) { const dir = c.l.clone().sub(c.p); const len = dir.length(); dir.applyAxisAngle(V(0, 1, 0), yaw); c.l = c.p.clone().add(dir.setLength(len)); }
    return { ...c, shot: shots[i].id, din, u };
  }

  // subtítulos y carteles
  const chunks = [];
  for (const l of timeline.lines) { const ws = l.words.map((w) => ({ ...w })); for (let i = 0; i < ws.length;) { const a = ws[i], b = ws[i + 1]; const pair = b && a.w.length + b.w.length <= 12 && !/[.,:!?]$/.test(a.w); const words = pair ? [a, b] : [a]; i += words.length; chunks.push({ text: words.map((w) => w.w).join(' ').toUpperCase(), s: a.s, e: words[words.length - 1].e }); } }
  chunks.forEach((c, i) => { const n = chunks[i + 1]; c.end = n ? Math.min(n.s, c.e + 0.45) : c.e + 0.8; });
  const label = (txt, x, y, s, alpha, bg = 'rgba(15,12,20,0.85)') => { if (alpha <= 0) return; octx.save(); octx.globalAlpha = alpha; octx.font = `900 ${42 * s}px Montserrat`; const w = octx.measureText(txt).width + 44 * s, h = 70 * s; octx.fillStyle = bg; octx.beginPath(); octx.roundRect(x - w / 2, y - h / 2, w, h, h / 2); octx.fill(); octx.fillStyle = '#ffffff'; octx.textAlign = 'center'; octx.textBaseline = 'middle'; octx.fillText(txt, x, y + 2 * s); octx.restore(); };
  const bigText = (txt, x, y, size, alpha = 1, color = '#ffffff', rot = 0) => { if (alpha <= 0) return; octx.save(); octx.globalAlpha = alpha; octx.translate(x, y); octx.rotate(rot); octx.font = `900 ${size}px Montserrat`; octx.textAlign = 'center'; octx.textBaseline = 'middle'; octx.lineJoin = 'round'; octx.lineWidth = size * 0.17; octx.strokeStyle = '#0d0b10'; octx.shadowColor = 'rgba(0,0,0,0.45)'; octx.shadowBlur = 10 * scale; octx.shadowOffsetY = 3 * scale; octx.strokeText(txt, 0, 0); octx.shadowColor = 'transparent'; octx.fillStyle = color; octx.fillText(txt, 0, 0); octx.restore(); };
  const pop = (t, t0, k = 0.25) => 1 + k * Math.max(0, 1 - (t - t0) / 0.15) * (t >= t0 ? 1 : 0);

  // ambiente por lugar: cielo, luz del sol, luz interior y tinte de los personajes
  const LOOK = {
    map: { sky: ['#3a2a20', '#5a4030'], sun: 2.4, hemi: 0.9, lamp: 0, tint: '#ffffff', sunCol: '#ffe7c4' },
    ny: { sky: ['#7ea6d8', '#e9e2d6'], sun: 2.2, hemi: 1.0, lamp: 0, tint: '#ffffff', sunCol: '#ffe9c8' },
    jungle: { sky: ['#4f9a6a', '#cfe8c8'], sun: 2.4, hemi: 1.0, lamp: 0, tint: '#ffffff', sunCol: '#fff2c8' },
    room: { sky: ['#222', '#222'], sun: 0, hemi: 0.75, lamp: 9, tint: '#ffe9d0', sunCol: '#fff' },
    roomNight: { sky: ['#111', '#111'], sun: 0, hemi: 0.35, lamp: 10, tint: '#ffd9b0', sunCol: '#fff' },
    shop: { sky: ['#222', '#222'], sun: 0, hemi: 0.8, lamp: 10, tint: '#ffe9d0', sunCol: '#fff' },
    ware: { sky: ['#222', '#222'], sun: 0, hemi: 0.85, lamp: 14, tint: '#ffe6c8', sunCol: '#fff' },
    pharm: { sky: ['#222', '#222'], sun: 0, hemi: 0.9, lamp: 10, tint: '#fff0dc', sunCol: '#fff' },
    tienda: { sky: ['#222', '#222'], sun: 0, hemi: 1.25, lamp: 8, tint: '#ffffff', sunCol: '#fff' },
  };
  const placeOf = { map: 'map', army: 'map', ny: 'ny', leave: 'ny', jungle: 'jungle', intro: 'room', eleven: 'room', broke: 'room', idea: 'room', board: 'room', saEnd: 'roomNight',
    hand: 'shop', adams: 'shop', boil: 'shop', tire: 'shop', boot: 'shop', toy: 'shop', fail: 'shop', chicle: 'shop', ware: 'ware', rich: 'ware', pharm: 'pharm', girl: 'pharm', eureka: 'pharm', tienda: 'tienda', box: 'tienda', adamsBox: 'tienda' };
  const lampAt = { room: [RM, V(1.5, 3.0, -0.5), '#ffc98a'], roomNight: [RM, V(2.6, 1.6, -2.2), '#ffa94a'], shop: [WS, V(0.5, 3.0, 0.5), '#ffd29a'], ware: [WH, V(0, 7, 2), '#ffe6c0'], pharm: [PH, V(0.5, 3.4, 0.5), '#ffdca8'], tienda: [TD, V(0, 3.1, 0.5), '#f4f8ff'] };

  function renderScene(t) {
    const c = camAt(t); const id = c.shot; const place = placeOf[id]; const lk = LOOK[place];
    const su = sky.material.uniforms; su.top.value.set(lk.sky[0]); su.mid.value.set(lk.sky[1]); su.bottom.value.set(lk.sky[1]);
    sun.intensity = lk.sun; sun.color.set(lk.sunCol); hemi.intensity = lk.hemi;
    const la = lampAt[place]; if (la) { lamp.position.copy(la[0]).add(la[1]); lamp.color.set(la[2]); lamp.intensity = lk.lamp; lamp2.position.copy(c.p).add(V(0, 0.6, 0)); lamp2.intensity = lk.lamp * 0.35; } else { lamp.intensity = 0; lamp2.intensity = 0; }
    if (place === 'roomNight') { room.pane.material.color.set('#2a3a6a'); } else room.pane.material.color.set('#ffffff');
    room.flame.material.opacity = 0.8 + 0.2 * Math.sin(t * 23); room.flame.scale.setScalar(0.32 + 0.04 * Math.sin(t * 17));
    // mapa: la mitad norte cambia de color con "perdió"
    map.lost.material.opacity = ramp(t, T.perd - 0.05, T.perd + 0.35);
    const pk = id === 'army' ? clamp((t - T.regr + 0.1) / 1.0) : 0; pathDots.forEach((d, i) => { d.visible = id === 'army' && i / pathDots.length < pk; });
    // pizarrón: el dibujo se traza a medida que habla
    const chalkK = t < S.idea ? 0 : clamp((t - S.idea) / 0.5) + ramp(t, T.eu - 0.1, T.eu + 0.4) + ramp(t, T.caucho - 0.2, T.caucho + 0.3) + ramp(t, T.gan - 0.2, T.gan + 0.3);
    if (Math.abs(chalkK - (room.chalk.k ?? -1)) > 0.01) { drawChalk(room.chalk, chalkK); room.chalk.k = chalkK; room.chalkT.needsUpdate = true; }
    // taller: olla, vapor, llanta que se derrite, bota que se dobla, pelota que no rebota
    const stir = t > T.hierve ? 1 : 0; shop.goo.position.y = 1.2 + Math.sin(t * 9) * 0.008;
    steam.forEach((s, i) => { const a = ((t * 0.6 + i / steam.length) % 1); s.position.copy(shop.potPos).add(V(Math.sin(i * 7 + t) * 0.15, 0.1 + a * 1.2, Math.cos(i * 3) * 0.1)); s.material.opacity = (place === 'shop' ? 0.35 : 0) * Math.sin(a * Math.PI); s.scale.setScalar(0.3 + a * 0.6); });
    const melt = ramp(t, T.llantas + 0.1, T.llantas + 0.55); shop.tire.scale.set(1 + melt * 0.06, 1 - melt * 0.12, 1 + melt * 0.5); shop.tire.position.y = -melt * 0.05; shop.tDrip.position.y = 1.02 - melt * 0.0; shop.tDrip.scale.set(1, 1 + melt * 3, 1); shop.tDrip.visible = melt > 0.05;
    const droop = ramp(t, T.botas + 0.15, T.botas + 0.5); shop.boot.rotation.z = -droop * 0.9; shop.boot.scale.y = 1 - droop * 0.35;
    const bt = t - (T.jug + 0.05); const fall = clamp(bt / 0.32); const splat = bt > 0.32 ? smooth((bt - 0.32) / 0.08) : 0;
    shop.ball.position.set(1.6, lerp(1.8, 1.14, fall * fall) - splat * 0.08, -2.5); shop.ball.scale.set(1 + splat * 0.8, 1 - splat * 0.6, 1 + splat * 0.8);
    // almacén: rayos de luz que respiran
    ware.beams.forEach((b, i) => { b.material.opacity = 0.09 + 0.03 * Math.sin(t * 0.8 + i); });
    // monedas: caen en las ganancias (mapa) y en "rico" (almacén)
    const coinMode = id === 'army' && t < T.ejer + 0.2 ? 'army' : (id === 'rich' ? 'rich' : null);
    coins.forEach((cn, i) => { cn.visible = !!coinMode; if (!coinMode) return; const r = rng(i * 7 + 3); const t0 = coinMode === 'army' ? T.gan - 0.2 : S.rich; const ph = (t - t0) * 1.0 + r() * 1.5; const base = coinMode === 'army' ? P.saArmy : P.adRich;
      const y = 4.2 - ((ph * 2.2) % 4.4); cn.position.copy(base).add(V((r() - 0.5) * 3, Math.max(0.03, y), (r() - 0.5) * 2 + 0.3)); cn.rotation.set(t * (3 + r() * 4), r() * 6, t * 2); });
    // moneda de un centavo sobre el mostrador
    const pv = id === 'girl' && t > T.cent2 - 0.25; penny.visible = pv; if (pv) { const k = smooth((t - T.cent2 + 0.25) / 0.3); penny.position.copy(PH).add(V(lerp(-0.05, 0.25, k), pharm.counterY + 0.01 + (1 - k) * 0.25, -0.95)); penny.rotation.set(0, t * 0.5, (1 - k) * 1.2); }
    spark.forEach((s, i) => { const on = (id === 'eureka' && t > T.entiende) || (id === 'girl' && t > T.cent2); s.material.opacity = on ? Math.max(0, Math.sin(t * 9 + i * 1.7)) : 0;
      const base = id === 'eureka' ? head(P.adPharm, 1.85) : penny.position; s.position.copy(base).add(V(Math.cos(i * 0.8) * (id === 'eureka' ? 0.45 : 0.08), Math.sin(i * 1.3) * (id === 'eureka' ? 0.25 : 0.05), 0.1)); s.scale.setScalar(id === 'eureka' ? 0.22 : 0.06); });
    moth.material.opacity = id === 'broke' && t > T.sin ? 0.9 : 0; moth.position.copy(P.saRoom).add(V(0.35 + Math.sin(t * 7) * 0.2, 0.9 + (t - T.sin) * 0.6, 0.3 + Math.cos(t * 9) * 0.1)); moth.scale.set(0.12 * Math.abs(Math.sin(t * 30)) + 0.03, 0.08, 1);
    // gotita de resina que baja por el tronco
    jungle.drip.position.y = 1.9 - ((t * 0.25) % 0.9);
    // resina en la mano: la muestra Santa Anna en NY, la entrega en el taller
    resinHand.visible = false;
    // cámara con pulso de mano
    const hand2 = V(Math.sin(t * 0.9) * 0.012, Math.sin(t * 1.3 + 1) * 0.01, Math.cos(t * 0.7) * 0.012).multiplyScalar(place === 'map' || place === 'ny' || place === 'jungle' || place === 'ware' ? 4 : 1);
    camera.position.copy(c.p).add(hand2); camera.lookAt(c.l.clone().add(hand2)); camera.fov = c.fov; camera.updateProjectionMatrix(); sky.position.copy(camera.position);
    const focus = c.l.clone(); focus.y = 0; const sdir = V(30, 60, 40).normalize(); sun.target.position.copy(focus); sun.position.copy(focus).add(sdir.clone().multiplyScalar(90)); sun.target.updateMatrixWorld();
    // ---------- personajes ----------
    for (const ch of cast) ch.group.visible = false; SA.group.scale.setScalar(id === 'map' ? 7 : 1);
    const sunDir = place === 'map' || place === 'ny' || place === 'jungle' ? sdir : V(0.4, 1, 0.5).normalize();
    const show = (ch, st) => { ch.group.visible = true; ch.material.color.set(lk.tint); ch.update(Object.assign({ shadowK: place === 'map' || place === 'ny' ? 0.5 : 0.3, blink: blinkAt(t, cast.indexOf(ch)) }, st), camera, sunDir); };
    if (id === 'map') show(SA, { pos: P.saMap, shadowK: 0.8, lookAt: camera.position, arms: { L: { mode: 'rest' }, R: { mode: t > T.perd ? 'chin' : 'akimbo' } }, expr: t > T.perd + 0.2 ? { browUp: 0.8, brow: 0, open: 0.25, sweat: 0.6 } : { brow: 0.6, smirk: 1 } });
    if (id === 'ny') { const walking = t < S.ny + 2.2; const show2 = t > T.plan2 - 0.1; const sa = P.saNY(t);
      show(SA, { pos: sa, lookAt: camera.position, walking: walking ? 1 : 0, walkPhase: t * 7, arms: show2 ? { L: { mode: 'hold' }, R: { mode: 'hold' } } : (t > T.plan - 0.1 ? { L: { mode: 'rest' }, R: { mode: 'up' } } : { L: { mode: 'rest' }, R: { mode: 'rest' } }), expr: show2 ? { smile: 0.8, smirk: 1, browUp: 0.3 } : { brow: 0.5, smirk: 0.6 } });
      if (show2) { resinHand.visible = true; const toCam = camera.position.clone().sub(sa); toCam.y = 0; toCam.setLength(0.18); resinHand.position.copy(sa).add(V(0, 1.02, 0)).add(toCam); resinHand.rotation.set(0.2, t * 0.6, 0); } }
    if (id === 'intro' || id === 'eleven') show(SA, { pos: P.saRoom, lookAt: camera.position, arms: { L: { mode: 'akimbo' }, R: { mode: id === 'eleven' ? 'up' : 'akimbo' } }, expr: id === 'eleven' ? { smile: 1, happy: 0, wide: 0.2, browUp: 0.4, open: 0.5 } : { brow: 0.5, smirk: 1 }, lean: -0.05, bounce: id === 'eleven' ? Math.max(0, Math.sin((t - S.eleven) * 12)) * 0.02 : 0 });
    if (id === 'broke') show(SA, { pos: P.saRoom, lookAt: camera.position, arms: { L: { mode: 'shrug' }, R: { mode: 'shrug' } }, expr: { browUp: 1, open: 0, brow: 0 }, lean: 0.03 });
    if (id === 'idea' || id === 'board') show(SA, { pos: P.saBoard, lookAt: room.boardPos, arms: { L: { mode: 'akimbo' }, R: { mode: 'point', target: room.boardPos.clone().add(V(0.3, 0.1, 0.2)), amt: 1 } }, expr: { smile: 0.7, smirk: 1, browUp: 0.3 } });
    if (id === 'army') { show(SA, { pos: P.saArmy, lookAt: t > T.regr ? mapW(-99, 19) : camera.position, arms: t > T.regr ? { L: { mode: 'akimbo' }, R: { mode: 'point', target: mapW(-99, 19, 1.5), amt: 1 } } : { L: { mode: 'up' }, R: { mode: 'up' } }, expr: { smile: 1, happy: t < T.ejer ? 1 : 0, open: t < T.ejer ? 0.6 : 0.2 } });
      SOL.forEach((s, i) => { const app = ramp(t, T.ejer - 0.05 + i * 0.06, T.ejer + 0.15 + i * 0.06); if (app <= 0) return; const ofs = V(-1.1 - i * 0.75, 0, 0.8 + (i % 2) * 0.7); const p = P.saArmy.clone().add(ofs).add(V(-1, 0, 1).multiplyScalar(Math.max(0, t - T.ejer) * 0.6));
        s.group.scale.setScalar(app); show(s, { pos: p, lookAt: mapW(-99, 19), walking: 1, walkPhase: t * 8 + i, rifle: 'shoulder', arms: { L: { mode: 'rest' }, R: { mode: 'carry' } }, expr: { brow: 0.6 } }); }); }
    if (id === 'hand') { const k = smooth((t - S.hand - 0.4) / 1.2); const sa = P.saShop, ad = P.adShop; const mid = sa.clone().lerp(ad, lerp(0.25, 0.75, k)).add(V(0, 1.02, 0.25));
      resinHand.visible = true; resinHand.position.copy(mid); resinHand.rotation.set(0.3, t, 0);
      show(SA, { pos: sa, lookAt: ad, arms: { L: { mode: 'rest' }, R: { mode: 'reach', target: k < 0.6 ? mid : sa.clone().add(V(0.3, 1.0, 0.2)) } }, expr: { smile: 0.7, smirk: 1 } });
      show(AD, { pos: ad, lookAt: sa, arms: { L: { mode: 'reach', target: mid }, R: { mode: k > 0.4 ? 'reach' : 'rest', target: mid } }, expr: { browUp: 0.6, wide: 0.2 } }); }
    if (id === 'adams' || id === 'fail') show(AD, { pos: P.adShop, lookAt: camera.position, arms: id === 'fail' ? { L: { mode: 'up' }, R: { mode: 'up' } } : { L: { mode: 'akimbo' }, R: { mode: 'chin' } }, expr: id === 'fail' ? { brow: 1, open: 0.5, sweat: 0.6, wide: 0 } : { smirk: 1, browUp: 0.3 }, shake: id === 'fail' ? Math.sin(t * 40) * 0.3 * (1 - clamp((t - S.fail) / 0.5)) : 0 });
    if (id === 'boil') { const st = shop.potPos.clone().add(V(Math.cos(t * (t > T.mezcla ? 12 : 6)) * 0.15, 0.1, Math.sin(t * (t > T.mezcla ? 12 : 6)) * 0.12));
      show(AD, { pos: P.adPot, lookAt: shop.potPos, arms: { L: { mode: 'rest' }, R: { mode: 'reach', target: st } }, expr: { browUp: 0.2, smirk: 0.5, sweat: 0.3 } }); }
    if (id === 'leave') { const k = clamp((t - S.leave) / 1.6); const sa = NY.clone().add(V(lerp(0.5, 7, k), 0.2, -6.8));
      show(SA, { pos: sa, lookAt: sa.clone().add(V(5, 0, 0.3)), walking: 1, walkPhase: t * 5, arms: t > T.centavo1 - 0.1 ? { L: { mode: 'shrug' }, R: { mode: 'shrug' } } : { L: { mode: 'rest' }, R: { mode: 'rest' } }, expr: { browUp: 1, open: 0 }, lean: 0.06 }); }
    if (id === 'ware') show(AD, { pos: P.adWare, lookAt: camera.position, sit: 1, arms: { L: { mode: 'chin' }, R: { mode: 'lap' } }, expr: { browUp: 1, brow: 0, open: 0 } });
    if (id === 'pharm' || id === 'girl' || id === 'eureka') {
      show(PHM, { pos: P.phm, lookAt: P.girl, arms: { L: { mode: 'rest' }, R: id === 'girl' && t > T.cent2 ? { mode: 'reach', target: PH.clone().add(V(0.0, 1.15, -1.15)) } : { mode: 'akimbo' } }, expr: { smile: 0.6 } });
      show(GIRL, { pos: P.girl, lookAt: P.phm, arms: { L: { mode: 'rest' }, R: t > T.cent2 - 0.3 ? { mode: 'reach', target: PH.clone().add(V(0.2, 1.1, -0.95)) } : { mode: 'rest' } }, expr: { smile: 0.9 } });
      if (id !== 'girl') show(AD, { pos: P.adPharm, lookAt: id === 'eureka' ? camera.position : P.girl, arms: id === 'eureka' && t > T.entiende ? { L: { mode: 'rest' }, R: { mode: 'up' } } : { L: { mode: 'rest' }, R: { mode: 'chin' } },
        expr: id === 'eureka' ? (t > T.entiende + 0.25 ? { smile: 1, happy: 1, open: 0.6 } : { wide: 0.8, browUp: 1, open: 0.3 }) : { browUp: 0.4 }, bounce: id === 'eureka' && t > T.entiende + 0.25 ? Math.max(0, Math.sin((t - T.entiende) * 12)) * 0.03 : 0 }); }
    if (id === 'saEnd') show(SA, { pos: P.saEnd, lookAt: RM.clone().add(V(2.2, 1.6, -3.5)), sit: 1, sitDir: 1, arms: { L: { mode: 'lap' }, R: { mode: 'lap' } }, expr: { browUp: 1, open: 0 }, lean: 0.06, blink: 0.3 });
    if (id === 'rich') show(ADR, { pos: P.adRich, lookAt: camera.position, arms: { L: { mode: 'up' }, R: { mode: 'up' } }, expr: { smile: 1, happy: 1, open: 0.7 }, bounce: Math.max(0, Math.sin((t - S.rich) * 10)) * 0.04 });
    if (id === 'tienda') show(KID, { pos: P.kid, lookAt: tienda.displayPos, arms: { L: { mode: 'rest' }, R: t > T.hoy ? { mode: 'point', target: tienda.displayPos, amt: 0.8 } : { mode: 'rest' } }, expr: { smile: 1 } });
    renderer.render(scene, camera);
    return c;
  }

  const SHUTTER = 1 / 60; const cutTimes = shots.map((s) => s.t).filter((x) => x > 0);
  function frame(t) {
    const near = shots.find((s) => s.t > 0 && Math.abs(t - s.t) < 0.2 && (s.into === 'whip' || s.into === 'flash'));
    const K = near ? 6 : 3; const shutter = near ? SHUTTER * 1.8 : SHUTTER; let c;
    for (let k = 0; k < K; k++) { const tk = t - shutter / 2 + (shutter * k) / (K - 1); const tt = cutTimes.some((x) => { const s = shots.find((q) => q.t === x); return s.into !== 'whip' && t >= x && tk < x; }) ? t : tk;
      c = renderScene(tt); actx.globalAlpha = 1 / (k + 1); actx.drawImage(glCanvas, 0, 0); }
    actx.globalAlpha = 1; const id = c.shot;
    octx.filter = 'saturate(1.2) contrast(1.06)'; octx.drawImage(acc, 0, 0); octx.filter = 'none';
    sctx.filter = 'brightness(0.7) contrast(2.4) blur(6px)'; sctx.clearRect(0, 0, small.width, small.height); sctx.drawImage(acc, 0, 0, small.width, small.height); sctx.filter = 'none';
    octx.save(); octx.globalCompositeOperation = 'lighter'; octx.globalAlpha = 0.35; octx.drawImage(small, 0, 0, RW, RH); octx.restore();
    const vg = octx.createRadialGradient(RW / 2, RH / 2, RH * 0.3, RW / 2, RH / 2, RH * 0.75); vg.addColorStop(0, 'rgba(20,10,5,0)'); vg.addColorStop(1, `rgba(20,10,5,${id === 'saEnd' ? 0.7 : 0.38})`); octx.fillStyle = vg; octx.fillRect(0, 0, RW, RH);
    { const r = rng(Math.floor(t * 30) + 1); octx.save(); octx.globalAlpha = 0.045; for (let i = 0; i < 260; i++) { octx.fillStyle = r() < 0.5 ? '#fff' : '#000'; octx.fillRect(r() * RW, r() * RH, 2 * scale + 1, 2 * scale + 1); } octx.restore(); }
    const flashT = shots.filter((s) => s.into === 'flash').map((s) => s.t);
    const fl = Math.max(0, ...flashT.map((f) => 1 - Math.abs(t - f) / 0.14)); if (fl > 0) { octx.fillStyle = `rgba(255,246,225,${fl})`; octx.fillRect(0, 0, RW, RH); }
    // carteles
    const top = RH * 0.15;
    if (id === 'map') { bigText('1848', RW / 2, RH * 0.17, 150 * scale * pop(t, T.perd), ramp(t, T.perd - 0.05, T.perd + 0.1), '#ffd36b'); label('MÉXICO PIERDE LA MITAD DE SU TERRITORIO', RW / 2, RH * 0.17 + 115 * scale, scale * 0.85, ramp(t, T.perd + 0.3, T.perd + 0.5), 'rgba(178,34,52,0.92)'); }
    if (id === 'ny') label('NUEVA YORK · 1866', RW / 2, top, scale, ramp(t, S.ny + 0.2, S.ny + 0.4));
    if (id === 'jungle') label('RESINA DEL CHICOZAPOTE · SELVA MAYA', RW / 2, top, scale * 0.9, ramp(t, S.jungle + 0.2, S.jungle + 0.4), 'rgba(31,110,60,0.92)');
    if (id === 'intro') label('ANTONIO LÓPEZ DE SANTA ANNA', RW / 2, top, scale, ramp(t, S.intro + 0.25, S.intro + 0.45));
    if (id === 'eleven') { bigText('11', RW / 2, RH * 0.2, 230 * scale * pop(t, S.eleven + 0.05, 0.3), ramp(t, S.eleven, S.eleven + 0.08), '#ffd36b'); label('VECES PRESIDENTE', RW / 2, RH * 0.2 + 150 * scale, scale, ramp(t, S.eleven + 0.25, S.eleven + 0.4)); }
    if (id === 'broke') label('EXILIADO', RW / 2, top, scale, ramp(t, S.broke + 0.15, S.broke + 0.3), 'rgba(178,34,52,0.92)');
    if (id === 'board') label('SUSTITUTO DEL CAUCHO', RW / 2, top, scale, ramp(t, S.board + 0.2, S.board + 0.4));
    if (id === 'army') { const k = ramp(t, T.ejer - 0.05, T.ejer + 0.1); label('PLAN: VOLVER CON UN EJÉRCITO', RW / 2, top, scale * 0.9, k * (1 - ramp(t, T.regr - 0.1, T.regr))); label('DE VUELTA A MÉXICO', RW / 2, top, scale, ramp(t, T.mex - 0.1, T.mex + 0.1), 'rgba(31,110,60,0.92)'); }
    if (id === 'adams') label('THOMAS ADAMS · INVENTOR', RW / 2, top, scale, ramp(t, S.adams + 0.15, S.adams + 0.3));
    if (id === 'tire' || id === 'boot' || id === 'toy') { const k = (id === 'tire' ? T.llantas : id === 'boot' ? T.botas : T.jug); label(id === 'tire' ? 'LLANTAS' : id === 'boot' ? 'BOTAS' : 'JUGUETES', RW / 2, top, scale, ramp(t, k - 0.05, k + 0.08)); }
    if (id === 'fail') bigText('NADA SIRVE', RW / 2, RH * 0.22, 120 * scale * pop(t, T.nada, 0.4), ramp(t, T.nada - 0.04, T.nada + 0.06), '#ff4a4a', -0.12);
    if (id === 'leave') label('SIN UN CENTAVO', RW / 2, top, scale, ramp(t, T.centavo1 - 0.05, T.centavo1 + 0.1), 'rgba(178,34,52,0.92)');
    if (id === 'pharm') label('UNA FARMACIA · 1869', RW / 2, top, scale, ramp(t, S.pharm + 0.25, S.pharm + 0.45));
    if (id === 'girl') bigText('1¢', RW / 2, RH * 0.2, 170 * scale * pop(t, T.cent2), ramp(t, T.cent2 - 0.05, T.cent2 + 0.08), '#f6b98a');
    if (id === 'saEnd') label('MURIÓ POBRE EN 1876', RW / 2, top, scale, ramp(t, S.saEnd + 0.4, S.saEnd + 0.6));
    if (id === 'rich') label('ADAMS NEW YORK GUM · 1871', RW / 2, top, scale, ramp(t, S.rich + 0.2, S.rich + 0.4), 'rgba(138,31,36,0.92)');
    if (id === 'chicle') { bigText('CHICLE', RW / 2, RH * 0.2, 170 * scale * pop(t, T.chicle), ramp(t, T.chicle - 0.05, T.chicle + 0.08), '#f2e2b0'); label('DEL NÁHUATL «TZICTLI»', RW / 2, RH * 0.2 + 125 * scale, scale, ramp(t, T.chicle + 0.3, T.chicle + 0.5)); }
    if (id === 'tienda') label('HOY', RW / 2, top, scale * 1.2, ramp(t, T.hoy - 0.05, T.hoy + 0.1), 'rgba(200,50,59,0.92)');
    if (id === 'adamsBox') bigText('ADAMS', RW / 2, RH * 0.22, 190 * scale * pop(t, T.adams, 0.35), ramp(t, T.adams - 0.04, T.adams + 0.06), '#ffd23f');
    const fade = ramp(t, DUR - 0.5, DUR); if (fade > 0) { octx.fillStyle = `rgba(0,0,0,${fade})`; octx.fillRect(0, 0, RW, RH); }
    const ch = chunks.find((k) => t >= k.s - 0.03 && t < k.end);
    if (ch) { const age = t - ch.s; const p2 = 1 + 0.12 * Math.max(0, 1 - age / 0.1) * (age > 0 ? 1 : 0); bigText(ch.text, RW / 2, RH * 0.7, 62 * scale * p2); }
  }
  return { frame, canvas: out, duration: DUR, S };
}
