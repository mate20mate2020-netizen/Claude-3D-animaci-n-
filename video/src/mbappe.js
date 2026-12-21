// Director del short de fantasía "¿Y si Mbappé hubiera sido el rey de la antigua Francia?" (~45 s).
// Mismas reglas del motor: cámara siempre en movimiento, push-in en remates, cortes sobre palabras clave, carteles cortos.
import * as THREE from 'three';
import { clamp, lerp, ramp, smooth, smoother, rng } from './util.js';
import { ink, makeSky } from './world.js';
import * as W from './tampico_world.js';
import { Character } from './characters.js';

const WIDTH = 1080, HEIGHT = 1920;
const V = (x, y, z) => new THREE.Vector3(x, y, z);
// decorados, cada uno en su lugar del mundo
const STR = V(0, 0, 0), GAL = V(400, 0, 0), PLZ = V(800, 0, 0), BAS = V(1200, 0, 0), STA = V(1600, 0, 0), CTY = V(-1500, 0, 0), MAP = V(0, 0, -3000);

const canvas2d = W.canvas2d, tex = W.tex, std = W.std, sh = W.sh;
const box = (w, h, d, mat, x, y, z) => { const m = sh(new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat)); m.position.set(x, y, z); return m; };
const cyl = (rt, rb, h, mat, x, y, z, seg = 16) => { const m = sh(new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), mat)); m.position.set(x, y, z); return m; };
const sph = (r, mat, x, y, z) => { const m = sh(new THREE.Mesh(new THREE.SphereGeometry(r, 18, 12), mat)); m.position.set(x, y, z); return m; };
const glow = (col, size, op = 1) => { const [c, g] = canvas2d(128, 128); const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.5)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), color: col, transparent: true, opacity: op, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, toneMapped: false })); s.scale.setScalar(size); return s; };
const plane = (w, h, map, opts = {}) => new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial(Object.assign({ map, roughness: 0.85 }, opts)));
const FONT = (px) => `900 ${px}px Montserrat, sans-serif`;
const TRI = ['#2a4ea8', '#f4f1e8', '#c8323b'];

// ---------- texturas pintadas ----------
function parquetCanvas() { const [c, g] = canvas2d(512, 512); const r = rng(5); for (let y = 0; y < 512; y += 64) for (let x = 0; x < 512; x += 64) { const l = 0.85 + r() * 0.25; g.fillStyle = `rgb(${150 * l},${100 * l},${58 * l})`; g.fillRect(x, y, 64, 64); g.strokeStyle = 'rgba(40,20,8,0.5)'; g.lineWidth = 2; for (let k = 0; k < 64; k += 16) { g.beginPath(); if ((x + y) / 64 % 2) { g.moveTo(x + k, y); g.lineTo(x + k, y + 64); } else { g.moveTo(x, y + k); g.lineTo(x + 64, y + k); } g.stroke(); } } return c; }
function cobbleCanvas() { const [c, g] = canvas2d(512, 512); const r = rng(4); g.fillStyle = '#5e5850'; g.fillRect(0, 0, 512, 512); for (let y = 0; y < 512; y += 26) for (let x = (y / 26 % 2) * 18; x < 512; x += 36) { const l = 110 + r() * 50; g.fillStyle = `rgb(${l},${l * 0.95},${l * 0.88})`; g.beginPath(); g.roundRect(x + 2, y + 2, 32, 22, 8); g.fill(); } return c; }
function textCanvas(lines, w, h, bg, fg, opts = {}) { const [c, g] = canvas2d(w, h); if (bg) { g.fillStyle = bg; g.fillRect(0, 0, w, h); } g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle';
  lines.forEach(([t, size, y, col]) => { g.font = FONT(size); g.fillStyle = col || fg; g.fillText(t, w / 2, y); }); if (opts.border) { g.strokeStyle = opts.border; g.lineWidth = opts.bw || 12; g.strokeRect(10, 10, w - 20, h - 20); } return c; }
function flagCanvas() { const [c, g] = canvas2d(300, 200); TRI.forEach((col, i) => { g.fillStyle = col; g.fillRect(i * 100, 0, 100, 200); }); return c; }
function ballCanvas() { const [c, g] = canvas2d(256, 128); g.fillStyle = '#f7f5ef'; g.fillRect(0, 0, 256, 128); g.fillStyle = '#1d1a24'; const r = rng(3);
  for (let i = 0; i < 14; i++) { const x = (i % 7) * 37 + (i > 6 ? 18 : 0), y = i > 6 ? 90 : 38; g.beginPath(); for (let k = 0; k < 5; k++) { const a = k / 5 * Math.PI * 2 + r(); g.lineTo(x + Math.cos(a) * 12, y + Math.sin(a) * 12); } g.fill(); } return c; }
function stoneWall(base = '#9a948a', seed = 3) { return W.stoneCanvas(base, seed); }

// ---------- calle de París, 1789 ----------
function makeStreet(scene) {
  const g = new THREE.Group(); g.position.copy(STR);
  const road = new THREE.Mesh(new THREE.PlaneGeometry(240, 14), std({ map: tex(cobbleCanvas(), 44, 2.6), roughness: 0.9 })); road.rotation.x = -Math.PI / 2; road.position.y = 0.01; road.receiveShadow = true; g.add(road);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(800, 800), std({ color: '#6a6458' })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; g.add(ground);
  const walk = std({ map: tex(W.pavingCanvas(), 30, 1), roughness: 0.9 }); g.add(box(240, 0.2, 3, walk, 0, 0.1, -8.5)); g.add(box(240, 0.2, 3, walk, 0, 0.1, 8.5));
  const cols = ['#e3d6b8', '#d6c4a0', '#ebe0c8', '#cbb894', '#e8d2b0', '#d9cbb0'];
  let x = -110, k = 0;
  while (x < 110) { const w = 10 + (k * 7) % 6, h = 13 + (k * 5) % 6; for (const side of [-1, 1]) { const b = W.makeBuilding(w, h, 10, cols[(k + (side > 0 ? 2 : 0)) % cols.length], { floors: 4, seed: k + (side > 0 ? 40 : 0), shutter: ['#4a5a6a', '#3a4a5a', '#5a6a72'][k % 3], trim: '#f4efe2', roof: '#5e6470', bay: 3.6 });
      b.position.set(x + w / 2, 0.2, side * 15); b.rotation.y = side > 0 ? Math.PI : 0; g.add(b); } x += w + 0.4; k++; }
  // guirnaldas tricolor de lado a lado
  const fm = TRI.map((c) => new THREE.MeshStandardMaterial({ color: c, side: THREE.DoubleSide, roughness: 0.8 })); const rope = std({ color: '#3a2a20' });
  for (let bx = -60; bx <= 60; bx += 12) { const pts = []; for (let i = 0; i <= 12; i++) { const z = -9.5 + i * 19 / 12; pts.push(V(bx, 9.2 - Math.sin(i / 12 * Math.PI) * 1.6, z)); }
    g.add(sh(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, 0.03, 4, false), rope)));
    for (let i = 1; i < 12; i++) { const tri = new THREE.Mesh(new THREE.BufferGeometry().setFromPoints([V(0, 0, -0.35), V(0, 0, 0.35), V(0, -0.7, 0)]), fm[i % 3]); tri.position.copy(pts[i]); g.add(tri); } }
  // banderas grandes en fachadas
  for (const bx of [-24, 18, 46]) { const f = plane(3, 2, tex(flagCanvas()), { side: THREE.DoubleSide }); f.position.set(bx, 8, -9.8); g.add(f); }
  // barriles y carro de heno
  const wood = std({ color: '#7a5032' }); [[-8, -7.2], [-7.3, -7.0], [12, 7.2]].forEach(([x2, z]) => g.add(cyl(0.35, 0.3, 0.9, wood, x2, 0.65, z, 12)));
  ink(g, 0.02); scene.add(g);
}

// ---------- Galería de los Espejos (trono, banquete, huida) ----------
function louisCanvas() { const [c, g] = canvas2d(300, 380); g.fillStyle = '#4a3a5a'; g.fillRect(0, 0, 300, 380); g.fillStyle = '#ecebf2'; g.beginPath(); g.ellipse(150, 150, 95, 90, 0, 0, 7); g.fill(); // peluca
  for (const k of [-1, 1]) { g.beginPath(); g.ellipse(150 + k * 80, 175, 26, 22, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(150 + k * 80, 215, 26, 22, 0, 0, 7); g.fill(); }
  g.fillStyle = '#fbf7f0'; g.beginPath(); g.ellipse(150, 170, 62, 60, 0, 0, 7); g.fill(); g.fillStyle = '#24182a'; g.fillRect(122, 160, 14, 8); g.fillRect(164, 160, 14, 8); g.fillRect(135, 198, 30, 5);
  g.fillStyle = '#2a4ea8'; g.beginPath(); g.ellipse(150, 360, 130, 110, 0, 0, 7); g.fill(); g.fillStyle = '#e3b341'; g.fillRect(60, 300, 180, 14);
  g.font = FONT(30); g.fillStyle = '#f2d58a'; g.textAlign = 'center'; g.fillText('LOUIS XVI', 150, 40); return c; }
function xCanvas() { const [c, g] = canvas2d(256, 256); g.strokeStyle = '#e23a3a'; g.lineWidth = 34; g.lineCap = 'round'; g.beginPath(); g.moveTo(30, 30); g.lineTo(226, 226); g.moveTo(226, 30); g.lineTo(30, 226); g.stroke(); return c; }
function decreeCanvas() { const [c, g] = canvas2d(720, 960); const gr = g.createLinearGradient(0, 0, 720, 960); gr.addColorStop(0, '#f4e6c4'); gr.addColorStop(1, '#e2cc9a'); g.fillStyle = gr; g.fillRect(0, 0, 720, 960); const r = rng(6);
  for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(120,80,30,${r() * 0.08})`; g.beginPath(); g.arc(r() * 720, r() * 960, 20 + r() * 80, 0, 7); g.fill(); }
  g.textAlign = 'center'; g.fillStyle = '#3a2416'; g.font = '700 italic 44px Georgia, serif'; g.fillText('Décret Royal', 360, 110); g.font = FONT(62); g.fillText('DECRETO Nº 1', 360, 190);
  g.font = '700 italic 40px Georgia, serif'; g.fillText('Todo francés debe correr', 360, 300); g.font = FONT(150); g.fillStyle = '#8a1f24'; g.fillText('100 M', 360, 450);
  g.font = '700 italic 40px Georgia, serif'; g.fillStyle = '#3a2416'; g.fillText('en menos de', 360, 540); g.font = FONT(150); g.fillStyle = '#8a1f24'; g.fillText('11 S', 360, 690);
  g.font = '700 italic 34px Georgia, serif'; g.fillStyle = '#3a2416'; g.fillText('— Kylian, Rey de Francia', 360, 790); return c; }
function makeGallery(scene) {
  const g = new THREE.Group(); g.position.copy(GAL); const Wd = 10, D = 44, H = 7;
  const gold = std({ color: '#d9ae4a', metalness: 0.6, roughness: 0.35 }), cream = std({ color: '#efe3c6', roughness: 0.8 });
  g.add(box(Wd, 0.1, D, std({ map: tex(parquetCanvas(), 4, 16), roughness: 0.5 }), 0, -0.05, 0));
  const ceil = (() => { const [c, x] = canvas2d(512, 512); x.fillStyle = '#e8d8b0'; x.fillRect(0, 0, 512, 512); x.strokeStyle = '#c9a24a'; x.lineWidth = 14; for (let i = 0; i < 4; i++) x.strokeRect(20 + i * 6, 20 + i * 6, 472 - i * 12, 472 - i * 12); x.fillStyle = '#9ac0e0'; x.beginPath(); x.ellipse(256, 256, 170, 120, 0, 0, 7); x.fill(); x.fillStyle = '#f4efe6'; for (let i = 0; i < 6; i++) { x.beginPath(); x.ellipse(170 + i * 35, 230 + (i % 2) * 40, 40, 20, 0, 0, 7); x.fill(); } return c; })();
  g.add(box(Wd, 0.1, D, std({ map: tex(ceil, 1, 4), roughness: 0.9 }), 0, H + 0.05, 0));
  g.add(box(Wd, H, 0.2, cream, 0, H / 2, -D / 2)); g.add(box(Wd, H, 0.2, cream, 0, H / 2, D / 2));
  g.add(box(0.2, H, D, cream, -Wd / 2, H / 2, 0)); g.add(box(0.2, H, D, cream, Wd / 2, H / 2, 0));
  // alfombra roja
  const carpet = (() => { const [c, x] = canvas2d(128, 512); x.fillStyle = '#9e1f2a'; x.fillRect(0, 0, 128, 512); x.fillStyle = '#e3b341'; x.fillRect(6, 0, 8, 512); x.fillRect(114, 0, 8, 512); return c; })();
  const cp = plane(2.6, D - 2, tex(carpet, 1, 6)); cp.rotation.x = -Math.PI / 2; cp.position.set(0, 0.012, 1); cp.receiveShadow = true; g.add(cp);
  // espejos en arcos (pared izquierda) y ventanales (pared derecha)
  const mirror = std({ color: '#d9e4ec', metalness: 0.3, roughness: 0.08, emissive: '#8a9aa8', emissiveIntensity: 0.35 });
  const skyC = (() => { const [c, x] = canvas2d(128, 256); const gr = x.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#9cc6ee'); gr.addColorStop(1, '#f4ecd8'); x.fillStyle = gr; x.fillRect(0, 0, 128, 256); x.fillStyle = '#6a9a5a'; x.fillRect(0, 200, 128, 56); return c; })();
  const skyMat = new THREE.MeshBasicMaterial({ map: tex(skyC), toneMapped: false });
  for (let z = -16; z <= 18; z += 5) {
    const m = box(0.05, 3.8, 2.2, mirror, -Wd / 2 + 0.13, 2.6, z); g.add(m); g.add(box(0.12, 4.1, 0.18, gold, -Wd / 2 + 0.15, 2.6, z - 1.15)); g.add(box(0.12, 4.1, 0.18, gold, -Wd / 2 + 0.15, 2.6, z + 1.15)); g.add(box(0.12, 0.2, 2.5, gold, -Wd / 2 + 0.15, 4.6, z));
    for (let k = -1; k <= 1; k += 2) { const ln = box(0.02, 3.8, 0.03, gold, -Wd / 2 + 0.17, 2.6, z + k * 0.37); g.add(ln); }
    const win = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 3.8), skyMat); win.rotation.y = -Math.PI / 2; win.position.set(Wd / 2 - 0.12, 2.6, z); g.add(win);
    g.add(box(0.12, 4.1, 0.18, gold, Wd / 2 - 0.15, 2.6, z - 1.15)); g.add(box(0.12, 4.1, 0.18, gold, Wd / 2 - 0.15, 2.6, z + 1.15)); g.add(box(0.12, 0.2, 2.5, gold, Wd / 2 - 0.15, 4.6, z)); g.add(box(0.08, 3.8, 0.06, gold, Wd / 2 - 0.15, 2.6, z));
    // pilastras doradas entre arcos
    for (const sx of [-1, 1]) g.add(box(0.25, H, 0.5, gold, sx * (Wd / 2 - 0.2), H / 2, z + 2.5));
  }
  g.add(box(Wd, 0.3, 0.3, gold, 0, H - 0.2, -D / 2 + 0.2));
  // arañas de cristal
  const chand = [];
  for (let z = -15; z <= 15; z += 6) { const ring = new THREE.Mesh(new THREE.TorusGeometry(0.6, 0.05, 8, 24), gold); ring.rotation.x = Math.PI / 2; ring.position.set(0, 5.4, z); g.add(ring); g.add(cyl(0.02, 0.02, 1.4, gold, 0, 6.3, z, 6));
    const s = glow('#ffe2a0', 2.2, 0.85); s.position.set(GAL.x, 5.35, z); scene.add(s); chand.push(s); }
  // trono sobre tarima con dosel
  const velvet = std({ color: '#b3202c', roughness: 0.7 }), blue = std({ color: '#23408e', roughness: 0.7 });
  g.add(box(4.5, 0.2, 3, velvet, 0, 0.1, -19.8)); g.add(box(3.6, 0.2, 2.4, velvet, 0, 0.3, -20.1));
  g.add(box(1.1, 0.12, 0.9, velvet, 0, 0.85, -20.1)); g.add(box(1.25, 0.45, 1.0, gold, 0, 0.6, -20.1));
  g.add(box(1.2, 2.0, 0.18, gold, 0, 1.85, -20.55)); g.add(box(0.95, 1.7, 0.06, velvet, 0, 1.85, -20.44));
  for (const sx of [-1, 1]) { g.add(box(0.14, 0.45, 0.9, gold, sx * 0.62, 1.1, -20.1)); g.add(sph(0.1, gold, sx * 0.6, 2.95, -20.55)); }
  g.add(sph(0.16, gold, 0, 2.95, -20.55));
  g.add(box(3.4, 0.4, 1.6, blue, 0, 5.4, -21.1)); for (const sx of [-1, 1]) { const cur = box(0.3, 4.6, 0.3, blue, sx * 1.6, 3.2, -21.4); g.add(cur); }
  const fleur = (() => { const [c, x] = canvas2d(256, 64); x.fillStyle = '#23408e'; x.fillRect(0, 0, 256, 64); x.fillStyle = '#e3b341'; x.font = FONT(44); x.textAlign = 'center'; for (let i = 0; i < 4; i++) x.fillText('⚜', 32 + i * 64, 48); return c; })();
  const fr = plane(3.4, 0.4, tex(fleur)); fr.position.set(0, 5.4, -20.29); g.add(fr);
  // retrato de Luis XVI (luego tachado)
  const lp = plane(1.5, 1.9, tex(louisCanvas())); lp.position.set(-3.0, 3.3, -21.88); g.add(lp); g.add(box(1.7, 2.1, 0.06, gold, -3.0, 3.3, -21.93));
  const xm = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.5), new THREE.MeshBasicMaterial({ map: tex(xCanvas()), transparent: true, opacity: 0, depthWrite: false, toneMapped: false })); xm.position.set(GAL.x - 3.0, 3.3, -21.84); scene.add(xm);
  // mesa del banquete
  const cloth = std({ color: '#f6f2e8', roughness: 0.8 }); g.add(box(1.8, 0.08, 12, cloth, -2.2, 0.8, 8)); g.add(box(1.82, 0.45, 12.02, cloth, -2.2, 0.58, 8));
  const silver = std({ color: '#d8dde2', metalness: 0.7, roughness: 0.25 }); const rr = rng(9);
  const goblets = [];
  for (let z = 3; z <= 13; z += 1.1) { g.add(cyl(0.22, 0.2, 0.04, silver, -2.2 + (rr() - 0.5) * 0.6, 0.86, z, 16));
    for (const sx of [-0.65, 0.65]) { const gb = new THREE.Group(); gb.add(cyl(0.05, 0.02, 0.14, gold, 0, 0.07, 0, 10)); gb.add(cyl(0.012, 0.012, 0.1, gold, 0, -0.05, 0, 6)); gb.add(cyl(0.045, 0.045, 0.02, std({ color: '#3ad0ff', emissive: '#1a90c0', emissiveIntensity: 0.6 }), 0, 0.12, 0, 10)); gb.position.set(-2.2 + sx, 0.94, z + 0.3); g.add(gb); goblets.push(gb); } }
  for (const z of [5, 9, 12]) { g.add(sph(0.22, std({ color: '#b8702a', roughness: 0.5 }), -2.2, 0.98, z)); g.add(cyl(0.1, 0.12, 0.4, gold, -2.2, 1.04, z + 1.3, 10)); }
  for (const z of [4, 8, 12]) for (const sx of [-1, 1]) { const ch = new THREE.Group(); ch.add(box(0.5, 0.06, 0.5, velvet, 0, 0.48, 0)); ch.add(box(0.5, 0.7, 0.06, gold, 0, 0.85, -0.23 * 1)); for (const [a, b] of [[-0.2, -0.2], [0.2, -0.2], [-0.2, 0.2], [0.2, 0.2]]) ch.add(box(0.04, 0.48, 0.04, gold, a, 0.24, b)); ch.position.set(-2.2 + sx * 1.25, 0, z); ch.rotation.y = sx > 0 ? -Math.PI / 2 : Math.PI / 2; g.add(ch); }
  // pergamino del decreto (flota frente al trono)
  const scroll = new THREE.Group(); const dc = plane(1.2, 1.6, tex(decreeCanvas()), { side: THREE.DoubleSide, roughness: 0.9 }); dc.geometry.translate(0, -0.8, 0); scroll.add(dc);
  const rodT = cyl(0.06, 0.06, 1.35, std({ color: '#c9a24a', metalness: 0.4 }), 0, 0, 0.02, 12); rodT.rotation.z = Math.PI / 2; scroll.add(rodT);
  const rodB = cyl(0.07, 0.07, 1.35, std({ color: '#e8d6a8' }), 0, -1.6, 0.02, 12); rodB.rotation.z = Math.PI / 2; scroll.add(rodB);
  const seal = new THREE.Mesh(new THREE.CircleGeometry(0.13, 24), std({ color: '#b3202c', roughness: 0.4 })); seal.position.set(0.38, -1.42, 0.02); scroll.add(seal);
  scroll.position.set(GAL.x, 2.6, 6); scene.add(scroll);
  ink(g, 0.012); scene.add(g);
  return { chand, xm, scroll, dc, rodB, seal, goblets, throne: GAL.clone().add(V(0, 0.4, -19.85)) };
}

// ---------- plaza: guillotina que se vuelve arco de fútbol ----------
function netCanvas() { const [c, g] = canvas2d(256, 256); g.strokeStyle = 'rgba(255,255,255,0.9)'; g.lineWidth = 3; for (let i = 0; i <= 256; i += 21) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 256); g.moveTo(0, i); g.lineTo(256, i); g.stroke(); } return c; }
function makeGoal(w = 4.2, h = 2.2, d = 1.4) { const g = new THREE.Group(); const post = std({ color: '#f6f4ee', roughness: 0.5 });
  for (const sx of [-1, 1]) g.add(cyl(0.07, 0.07, h, post, sx * w / 2, h / 2, 0, 10)); const bar = cyl(0.07, 0.07, w + 0.14, post, 0, h, 0, 10); bar.rotation.z = Math.PI / 2; g.add(bar);
  const nm = new THREE.MeshBasicMaterial({ map: tex(netCanvas(), 3, 2), transparent: true, side: THREE.DoubleSide, depthWrite: false, opacity: 0.8 });
  const back = new THREE.Mesh(new THREE.PlaneGeometry(w, h), nm); back.position.set(0, h / 2, -d); g.add(back);
  for (const sx of [-1, 1]) { const sd = new THREE.Mesh(new THREE.PlaneGeometry(d, h), nm); sd.rotation.y = Math.PI / 2; sd.position.set(sx * w / 2, h / 2, -d / 2); g.add(sd); }
  const top = new THREE.Mesh(new THREE.PlaneGeometry(w, d), nm); top.rotation.x = Math.PI / 2; top.position.set(0, h, -d / 2); g.add(top); return g; }
function makePlaza(scene) {
  const g = new THREE.Group(); g.position.copy(PLZ);
  const pav = new THREE.Mesh(new THREE.PlaneGeometry(160, 160), std({ map: tex(W.pavingCanvas(), 40, 40), roughness: 0.9 })); pav.rotation.x = -Math.PI / 2; pav.receiveShadow = true; g.add(pav);
  const cols = ['#e3d6b8', '#d6c4a0', '#ebe0c8', '#cbb894'];
  for (let i = 0; i < 9; i++) { const a = -Math.PI / 2 + (i - 4) * 0.32; const b = W.makeBuilding(16, 15, 10, cols[i % 4], { floors: 4, seed: i + 70, shutter: '#4a5a6a', trim: '#f4efe2', roof: '#5e6470', bay: 3.6 }); b.position.set(Math.cos(a) * 42, 0, Math.sin(a) * 42); b.rotation.y = -a - Math.PI / 2; g.add(b); }
  for (const bx of [-12, 12]) { const f = plane(3, 2, tex(flagCanvas()), { side: THREE.DoubleSide }); f.position.set(bx, 6, -30); g.add(f); g.add(cyl(0.06, 0.06, 7, std({ color: '#3a2a20' }), bx - 1.5, 3.5, -30, 6)); }
  // guillotina
  const guil = new THREE.Group(); const wood = std({ color: '#7a4a2a', roughness: 0.8 }), steel = std({ color: '#c9ced4', metalness: 0.8, roughness: 0.25 });
  guil.add(box(3, 0.5, 2, wood, 0, 0.25, 0)); for (const sx of [-1, 1]) guil.add(box(0.18, 4, 0.18, wood, sx * 0.4, 2.5, 0)); guil.add(box(1.1, 0.2, 0.24, wood, 0, 4.5, 0));
  const blade = new THREE.Mesh(new THREE.BufferGeometry().setFromPoints([V(-0.32, 0, 0), V(0.32, 0.25, 0), V(0.32, 0.55, 0), V(-0.32, 0.55, 0)]).setIndex([0, 1, 2, 0, 2, 3]), steel); blade.geometry.computeVertexNormals(); blade.material.side = THREE.DoubleSide; blade.position.set(0, 3.6, 0); guil.add(blade);
  guil.add(box(0.75, 0.3, 0.2, wood, 0, 1.1, 0)); guil.position.set(0, 0, -6); g.add(guil);
  const goal = makeGoal(); goal.position.set(0, 0, -6); goal.scale.set(1, 0.001, 1); g.add(goal);
  // punto penal
  const spot = new THREE.Mesh(new THREE.CircleGeometry(0.12, 16), new THREE.MeshBasicMaterial({ color: '#ffffff' })); spot.rotation.x = -Math.PI / 2; spot.position.set(0, 0.02, 4.5); g.add(spot);
  // público de fondo (siluetas simples)
  const rr = rng(12); const crowdN = 260; const cm = new THREE.InstancedMesh(new THREE.CapsuleGeometry(0.22, 0.8, 3, 8), std({ color: '#ffffff', roughness: 0.8 }), crowdN); const m4 = new THREE.Matrix4(); const pal = ['#7a5a3a', '#a84a3a', '#4a6a5a', '#2a4ea8', '#c8323b', '#e8dcc4', '#5a4a6a', '#8a7a4a'];
  for (let i = 0; i < crowdN; i++) { const a = rr() * Math.PI * 2, d = 12 + rr() * 14; const x = Math.cos(a) * d, z = Math.sin(a) * d * 0.8 - 2; if (z < -10 && Math.abs(x) < 9) { i--; continue; } m4.makeTranslation(x, 0.65, z); cm.setMatrixAt(i, m4); cm.setColorAt(i, new THREE.Color(pal[i % pal.length])); }
  cm.castShadow = true; g.add(cm);
  ink(g, 0.015); scene.add(g);
  return { guil, goal };
}

// ---------- la Bastilla (se hunde) ----------
function makeBastille(scene) {
  const g = new THREE.Group(); g.position.copy(BAS);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(500, 500), std({ color: '#7a7a58' })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; g.add(ground);
  const fort = new THREE.Group(); const stone = std({ map: tex(stoneWall('#8e887c', 5), 3, 3), roughness: 0.95 }); const stoneT = std({ map: tex(stoneWall('#8e887c', 6), 2, 3), roughness: 0.95 });
  for (const z of [-12, -28]) { fort.add(box(36, 18, 3, stone, 0, 9, z)); for (let x = -17; x <= 17; x += 2) fort.add(box(1, 1.2, 3.2, stone, x, 18.6, z)); }
  for (const x of [-18, 18]) fort.add(box(3, 18, 16, stone, x, 9, -20));
  for (const x of [-18, -6, 6, 18]) for (const z of [-12, -28]) { fort.add(cyl(3.2, 3.4, 22, stoneT, x, 11, z, 24)); for (let k = 0; k < 12; k++) { const a = k / 12 * Math.PI * 2; fort.add(box(0.8, 1.2, 0.8, stone, x + Math.cos(a) * 3.1, 22.6, z + Math.sin(a) * 3.1)); }
    for (let k = 0; k < 3; k++) fort.add(box(0.4, 1.2, 0.2, std({ color: '#1d1a24' }), x, 8 + k * 5, z + (z > -20 ? 3.25 : -3.25))); }
  fort.add(box(4, 6, 0.4, std({ color: '#3a2a20' }), 0, 3, -10.3));
  const fl = plane(4, 2.6, tex((() => { const [c, x] = canvas2d(300, 200); x.fillStyle = '#f4f1e8'; x.fillRect(0, 0, 300, 200); x.fillStyle = '#e3b341'; x.font = FONT(90); x.textAlign = 'center'; x.fillText('⚜', 150, 140); return c; })()), { side: THREE.DoubleSide }); fl.position.set(-6, 26, -12); fort.add(fl); fort.add(cyl(0.1, 0.1, 6, std({ color: '#3a2a20' }), -8, 25, -12, 6));
  g.add(fort);
  const dust = []; for (let i = 0; i < 22; i++) { const s = glow('#b8a890', 10, 0); s.material.blending = THREE.NormalBlending; scene.add(s); dust.push(s); }
  ink(fort, 0.06); scene.add(g); return { fort, dust };
}

// ---------- estadio ----------
function pitchCanvas() { const [c, g] = canvas2d(1024, 1600); for (let i = 0; i < 16; i++) { g.fillStyle = i % 2 ? '#3f9a3a' : '#4aab44'; g.fillRect(0, i * 100, 1024, 100); }
  g.strokeStyle = '#ffffff'; g.lineWidth = 10; g.strokeRect(60, 60, 904, 1480); g.beginPath(); g.moveTo(60, 800); g.lineTo(964, 800); g.stroke(); g.beginPath(); g.arc(512, 800, 130, 0, 7); g.stroke();
  for (const y of [60, 1540]) { const s = y < 800 ? 1 : -1; g.strokeRect(272, y, 480, 220 * s); g.strokeRect(392, y, 240, 80 * s); } return c; }
function scoreCanvas() { const [c] = canvas2d(1024, 320); return c; }
function drawScore(c, n) { const g = c.getContext('2d'); g.fillStyle = '#14121a'; g.fillRect(0, 0, 1024, 320); g.strokeStyle = '#e3b341'; g.lineWidth = 16; g.strokeRect(8, 8, 1008, 304);
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = FONT(64); g.fillStyle = '#ffffff'; g.fillText('FRANCIA', 230, 80); g.fillText('INGLATERRA', 794, 80);
  g.font = FONT(170); g.fillStyle = '#ffd23f'; g.fillText(`${n}`, 230, 215); g.fillText('0', 794, 215); g.fillStyle = '#ffffff'; g.fillText('–', 512, 205); }
function makeStadium(scene) {
  const g = new THREE.Group(); g.position.copy(STA); const SZ = 1.45;
  const grass = new THREE.Mesh(new THREE.PlaneGeometry(300, 300), std({ color: '#3d8a36' })); grass.rotation.x = -Math.PI / 2; grass.receiveShadow = true; g.add(grass);
  const pitch = new THREE.Mesh(new THREE.PlaneGeometry(40, 64), std({ map: tex(pitchCanvas()), roughness: 0.9 })); pitch.rotation.x = -Math.PI / 2; pitch.position.y = 0.02; pitch.receiveShadow = true; g.add(pitch);
  for (const z of [-32, 32]) { const gl = makeGoal(6, 2.4, 1.8); gl.position.set(0, 0, z); if (z > 0) gl.rotation.y = Math.PI; g.add(gl); }
  // gradas escalonadas (anillo ovalado)
  const prof = [V(0, -0.1, 0)]; const R0 = 31; prof.length = 0; prof.push(new THREE.Vector2(R0, 0)); for (let i = 0; i < 12; i++) { prof.push(new THREE.Vector2(R0 + i * 1.3, 1 + i * 1.0)); prof.push(new THREE.Vector2(R0 + (i + 1) * 1.3, 1 + i * 1.0)); } prof.push(new THREE.Vector2(R0 + 12 * 1.3 + 1, 14)); prof.push(new THREE.Vector2(R0 + 12 * 1.3 + 1, 0));
  const stands = sh(new THREE.Mesh(new THREE.LatheGeometry(prof, 96), std({ color: '#cfc4ae', roughness: 0.9, side: THREE.DoubleSide }))); stands.scale.z = SZ; g.add(stands);
  const wall = sh(new THREE.Mesh(new THREE.CylinderGeometry(R0, R0, 1.0, 96, 1, true), std({ color: '#23408e', side: THREE.DoubleSide }))); wall.position.y = 0.5; wall.scale.z = SZ; g.add(wall);
  // público
  const rr = rng(21); const per = 230, N = 12 * per; const crowd = new THREE.InstancedMesh(new THREE.BoxGeometry(0.5, 0.75, 0.4), std({ color: '#ffffff', roughness: 0.8 }), N);
  const pal = ['#2a4ea8', '#f4f1e8', '#c8323b', '#2a4ea8', '#f4f1e8', '#c8323b', '#e3b341', '#5a4a6a', '#7a5a3a', '#ffffff']; const base = [];
  for (let i = 0; i < 12; i++) for (let k = 0; k < per; k++) { const a = (k + rr() * 0.5) / per * Math.PI * 2; const r = R0 + i * 1.3 + 0.65; const p = V(Math.cos(a) * r, 1 + i * 1.0 + 0.38, Math.sin(a) * r * SZ); base.push(p); crowd.setColorAt(base.length - 1, new THREE.Color(pal[Math.floor(rr() * pal.length)])); }
  const m4 = new THREE.Matrix4(); base.forEach((p, i) => { m4.makeTranslation(p.x, p.y, p.z); crowd.setMatrixAt(i, m4); }); g.add(crowd);
  // antorchas y banderas en el borde
  const torches = []; for (let k = 0; k < 20; k++) { const a = k / 20 * Math.PI * 2; const r = R0 + 12 * 1.3 + 0.6; const x = Math.cos(a) * r, z = Math.sin(a) * r * SZ; g.add(cyl(0.12, 0.12, 3, std({ color: '#3a2a20' }), x, 15.5, z, 6)); const s = glow('#ffa040', 2.2, 0.9); s.position.set(STA.x + x, 17.3, z); scene.add(s); torches.push(s);
    if (k % 2) { const f = plane(2.4, 1.6, tex(flagCanvas()), { side: THREE.DoubleSide }); f.position.set(x * 1.0, 18.5, z); f.lookAt(STA.x, 18.5, 0); f.position.x = x; g.add(f); } }
  const sc = scoreCanvas(); drawScore(sc, 0); const scT = tex(sc); const board = plane(12, 3.75, scT, { emissive: '#ffffff', emissiveMap: scT, emissiveIntensity: 0.6 }); board.position.set(0, 21, -(R0 + 16) * SZ + 2); g.add(board);
  g.add(box(12.6, 4.3, 0.4, std({ color: '#1d1a24' }), 0, 21, -(R0 + 16) * SZ + 1.7)); g.add(box(0.5, 20, 0.5, std({ color: '#1d1a24' }), -5, 10, -(R0 + 16) * SZ + 1.7)); g.add(box(0.5, 20, 0.5, std({ color: '#1d1a24' }), 5, 10, -(R0 + 16) * SZ + 1.7));
  ink(stands, 0.0); scene.add(g);
  return { crowd, base, torches, score: sc, scoreT: scT };
}

// ---------- mapa del Canal de la Mancha ----------
const MW = 60, MH = 41, CWM = 2048, CHM = 1400;
const proj = (lon, lat) => [(lon + 6.5) / 10 * CWM, (52.2 - lat) / 4.4 * CHM];
const mapW = (lon, lat, y = 0) => { const [px, py] = proj(lon, lat); return MAP.clone().add(V((px / CWM - 0.5) * MW, y, (py / CHM - 0.5) * MH)); };
const ENG = [[-5.75, 50.05], [-5.0, 50.0], [-4.2, 50.35], [-3.5, 50.25], [-3.0, 50.65], [-2.4, 50.6], [-1.9, 50.7], [-1.3, 50.75], [-0.8, 50.75], [0.2, 50.75], [0.9, 50.9], [1.4, 51.15], [1.45, 51.38], [0.9, 51.45], [1.0, 51.8], [1.7, 52.25], [-5.0, 52.25], [-4.5, 51.7], [-3.2, 51.3], [-4.2, 51.2], [-5.0, 50.85]];
const FRA = [[-4.4, 47.7], [-4.75, 48.1], [-4.75, 48.4], [-4.6, 48.6], [-4.0, 48.72], [-3.0, 48.83], [-2.6, 48.55], [-2.0, 48.65], [-1.55, 48.65], [-1.6, 48.85], [-1.95, 49.7], [-1.3, 49.7], [-1.1, 49.4], [-0.2, 49.3], [0.1, 49.45], [0.2, 49.7], [1.1, 49.95], [1.6, 50.3], [1.6, 50.8], [1.85, 50.95], [2.55, 51.1], [3.6, 51.35], [3.6, 47.7]];
const WIGHT = [[-1.55, 50.7], [-1.1, 50.75], [-1.15, 50.6], [-1.5, 50.62]];
const FIELD = { lon0: -2.5, lon1: 0.1, lat0: 49.85, lat1: 50.55 };
function polyPath(g, pts) { g.beginPath(); pts.forEach(([lo, la], i) => { const [x, y] = proj(lo, la); i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.closePath(); }
function mapCanvas() {
  const [c, g] = canvas2d(CWM, CHM); const r = rng(3);
  g.fillStyle = '#5aa6d6'; g.fillRect(0, 0, CWM, CHM);
  g.strokeStyle = 'rgba(255,255,255,0.25)'; g.lineWidth = 4; for (let i = 0; i < 70; i++) { const x = r() * CWM, y = r() * CHM; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + 20, y - 10, x + 40, y); g.quadraticCurveTo(x + 60, y + 10, x + 80, y); g.stroke(); }
  const land = (pts, col) => { polyPath(g, pts); g.fillStyle = col; g.fill(); g.lineWidth = 9; g.strokeStyle = '#2a1d24'; g.stroke(); };
  land(ENG, '#e8c9a0'); land(WIGHT, '#e8c9a0'); land(FRA, '#9cc4e8');
  for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(110,80,40,${r() * 0.06})`; g.beginPath(); g.arc(r() * CWM, r() * CHM, 20 + r() * 90, 0, 7); g.fill(); }
  g.font = FONT(80); g.textAlign = 'center'; g.fillStyle = '#2a1d24'; let [x, y] = proj(-1.6, 51.75); g.fillText('INGLATERRA', x, y); [x, y] = proj(0.6, 48.75); g.fillText('FRANCIA', x, y);
  g.font = 'italic 700 46px Georgia, serif'; g.fillStyle = '#1d4a6e'; [x, y] = proj(-4.0, 49.55); g.fillText('Canal de la Mancha', x, y);
  const dot = (lon, lat, txt) => { const [x2, y2] = proj(lon, lat); g.fillStyle = '#c8323b'; g.beginPath(); g.arc(x2, y2, 18, 0, 7); g.fill(); g.lineWidth = 6; g.strokeStyle = '#2a1d24'; g.stroke(); g.font = FONT(40); g.fillStyle = '#2a1d24'; g.fillText(txt, x2, y2 - 34); };
  dot(-0.12, 51.5, 'LONDRES'); dot(2.35, 48.85, 'PARÍS');
  g.strokeStyle = '#5a3a22'; g.lineWidth = 40; g.strokeRect(0, 0, CWM, CHM); return c;
}
function fieldCanvas() { const [c, g] = canvas2d(CWM, CHM); const [x0, y0] = proj(FIELD.lon0, FIELD.lat1), [x1, y1] = proj(FIELD.lon1, FIELD.lat0); const w = x1 - x0, h = y1 - y0;
  for (let i = 0; i < 10; i++) { g.fillStyle = i % 2 ? '#3f9a3a' : '#4aab44'; g.fillRect(x0 + i * w / 10, y0, w / 10, h); }
  g.strokeStyle = '#ffffff'; g.lineWidth = 8; g.strokeRect(x0, y0, w, h); g.beginPath(); g.moveTo(x0 + w / 2, y0); g.lineTo(x0 + w / 2, y1); g.stroke(); g.beginPath(); g.arc(x0 + w / 2, y0 + h / 2, h * 0.2, 0, 7); g.stroke();
  for (const s of [0, 1]) { const xx = s ? x1 : x0, d = s ? -1 : 1; g.strokeRect(xx, y0 + h * 0.25, d * w * 0.12, h * 0.5); g.strokeRect(xx, y0 + h * 0.38, d * w * 0.045, h * 0.24); }
  g.strokeStyle = '#2a1d24'; g.lineWidth = 10; g.strokeRect(x0 - 5, y0 - 5, w + 10, h + 10); return c; }
function makeMap(scene) {
  const g = new THREE.Group(); g.position.copy(MAP);
  const top = plane(MW, MH, tex(mapCanvas())); top.rotation.x = -Math.PI / 2; top.position.y = 0.02; top.receiveShadow = true; g.add(top);
  const field = new THREE.Mesh(new THREE.PlaneGeometry(MW, MH), new THREE.MeshStandardMaterial({ map: tex(fieldCanvas()), transparent: true, opacity: 0, roughness: 0.85, depthWrite: false })); field.rotation.x = -Math.PI / 2; field.position.y = 0.05; g.add(field);
  g.add(box(MW + 3, 1.2, MH + 3, std({ color: '#5a3a22' }), 0, -0.6, 0));
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(600, 600), std({ color: '#3a2a20' })); floor.rotation.x = -Math.PI / 2; floor.position.y = -1.2; floor.receiveShadow = true; g.add(floor);
  scene.add(g);
  // barcos ingleses
  const ships = []; const hullM = std({ color: '#6a4228' }), sail = new THREE.MeshStandardMaterial({ color: '#f4efe2', side: THREE.DoubleSide, roughness: 0.8 });
  const ukFlag = (() => { const [c, x] = canvas2d(120, 80); x.fillStyle = '#1f3f8a'; x.fillRect(0, 0, 120, 80); x.strokeStyle = '#fff'; x.lineWidth = 16; x.beginPath(); x.moveTo(0, 0); x.lineTo(120, 80); x.moveTo(120, 0); x.lineTo(0, 80); x.stroke(); x.strokeStyle = '#c8323b'; x.lineWidth = 6; x.stroke(); x.fillStyle = '#fff'; x.fillRect(48, 0, 24, 80); x.fillRect(0, 28, 120, 24); x.fillStyle = '#c8323b'; x.fillRect(53, 0, 14, 80); x.fillRect(0, 33, 120, 14); return c; })();
  for (let i = 0; i < 5; i++) { const s = new THREE.Group(); s.add(box(0.6, 0.35, 1.8, hullM, 0, 0.18, 0)); s.add(box(0.5, 0.2, 0.4, hullM, 0, 0.45, 0.6)); s.add(cyl(0.04, 0.04, 2.2, hullM, 0, 1.3, 0, 6));
    const sl = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 1.2), sail); sl.position.set(0, 1.3, 0.05); sl.rotation.y = Math.PI / 2; s.add(sl); const sl2 = sl.clone(); sl2.scale.setScalar(0.7); sl2.position.set(0, 1.4, -0.6); s.add(sl2);
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.33), new THREE.MeshBasicMaterial({ map: tex(ukFlag), side: THREE.DoubleSide, toneMapped: false })); fl.position.set(0, 2.25, 0.25); fl.rotation.y = Math.PI / 2; s.add(fl);
    ink(s, 0.04); scene.add(s); ships.push(s); }
  return { field, ships };
}

// ---------- campiña francesa ----------
function wheatCanvas() { const [c, g] = canvas2d(256, 256); g.fillStyle = '#d9b44a'; g.fillRect(0, 0, 256, 256); g.strokeStyle = 'rgba(150,110,30,0.5)'; g.lineWidth = 3; for (let x = 0; x < 256; x += 12) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x + 6, 256); g.stroke(); } return c; }
function makeCountry(scene) {
  const g = new THREE.Group(); g.position.copy(CTY);
  const grass = new THREE.Mesh(new THREE.PlaneGeometry(1200, 1200), std({ color: '#5a9a3e' })); grass.rotation.x = -Math.PI / 2; grass.receiveShadow = true; g.add(grass);
  const road = new THREE.Mesh(new THREE.PlaneGeometry(1200, 4.5), std({ color: '#b89a6a', roughness: 1 })); road.rotation.x = -Math.PI / 2; road.position.y = 0.02; road.receiveShadow = true; g.add(road);
  for (const [z, w] of [[-30, 40], [28, 30], [-70, 60]]) for (let x = -200; x < 300; x += 70) { const f = new THREE.Mesh(new THREE.PlaneGeometry(55, w), std({ map: tex(wheatCanvas(), 6, 4) })); f.rotation.x = -Math.PI / 2; f.position.set(x, 0.03, z); g.add(f); }
  const trunk = std({ color: '#5a4030' }), leaf = std({ color: '#3f7a32', roughness: 0.8 }), leaf2 = std({ color: '#4f8a3a', roughness: 0.8 });
  for (let x = -200; x <= 400; x += 9) for (const z of [-5, 5]) { g.add(cyl(0.18, 0.25, 3, trunk, x, 1.5, z, 8)); const c = sph(1, (x / 9) % 2 ? leaf : leaf2, x, 6, z); c.scale.set(1.3, 4, 1.3); g.add(c); }
  for (let i = 0; i < 14; i++) { const h = sph(1, std({ color: i % 2 ? '#6aa04a' : '#7ab058' }), -300 + i * 70, -20, -260 - (i % 3) * 40); h.scale.set(70, 45, 40); g.add(h); }
  for (const ex of [-560, 560]) for (let z = -330; z <= 330; z += 60) { const h = sph(1, std({ color: '#5f9645' }), ex, -10, z); h.scale.set(60, 40 + (Math.abs(z) % 7) * 3, 45); g.add(h); }
  // molino
  const mill = new THREE.Group(); mill.add(cyl(2.2, 3, 9, std({ color: '#efe3c6' }), 0, 4.5, 0, 16)); mill.add(cyl(0.1, 3.2, 2.5, std({ color: '#7a4a2a' }), 0, 10.2, 0, 16));
  const sails = new THREE.Group(); for (let k = 0; k < 4; k++) { const b = box(0.5, 6, 0.08, std({ color: '#d9cdb0' }), 0, 3, 0); const p = new THREE.Group(); p.add(b); p.rotation.z = k * Math.PI / 2; sails.add(p); } sails.position.set(0, 9, 3.1); mill.add(sails); mill.position.set(40, 0, -22); g.add(mill);
  // corona caída en el pasto (para el final)
  const crown = new THREE.Group(); const gold = std({ color: '#f2c14a', metalness: 0.75, roughness: 0.25, emissive: '#6a4a10', emissiveIntensity: 0.25 });
  const band = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.15, 0.11, 32, 1, true), gold); const vel = new THREE.Mesh(new THREE.SphereGeometry(0.15, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), std({ color: '#b3202c', roughness: 0.7 })); vel.position.y = 0.02; vel.scale.y = 0.8; crown.add(vel); const rim = new THREE.Mesh(new THREE.TorusGeometry(0.155, 0.014, 8, 32), gold); rim.rotation.x = Math.PI / 2; rim.position.y = -0.05; crown.add(rim); band.material.side = THREE.DoubleSide; band.castShadow = true; crown.add(band);
  for (let k = 0; k < 6; k++) { const a = k / 6 * Math.PI * 2; const pt = new THREE.Mesh(new THREE.ConeGeometry(0.034, 0.1, 8), gold); pt.position.set(Math.cos(a) * 0.155, 0.1, Math.sin(a) * 0.155); pt.castShadow = true; crown.add(pt); const tip = new THREE.Mesh(new THREE.SphereGeometry(0.018, 10, 8), gold); tip.position.set(Math.cos(a) * 0.155, 0.155, Math.sin(a) * 0.155); crown.add(tip);
    const j = new THREE.Mesh(new THREE.SphereGeometry(0.022, 10, 8), std({ color: k % 2 ? '#3a7bd5' : '#e2453c', roughness: 0.15, metalness: 0.2 })); j.position.set(Math.cos(a + 0.5) * 0.162, 0.0, Math.sin(a + 0.5) * 0.162); crown.add(j); }
  crown.position.set(CTY.x + 2, 0.09, 3.2); crown.rotation.set(0.35, 0.4, -0.25); scene.add(crown);
  const bl = new THREE.InstancedMesh(new THREE.ConeGeometry(0.012, 0.16, 4), std({ color: '#4f8a3a' }), 500); const rr = rng(44); const m4 = new THREE.Matrix4();
  for (let i = 0; i < 500; i++) { const q = new THREE.Quaternion().setFromEuler(new THREE.Euler((rr() - 0.5) * 0.5, 0, (rr() - 0.5) * 0.5)); m4.compose(V(2 + (rr() - 0.5) * 2.2, 0.07, 3.2 + (rr() - 0.5) * 1.6 + (rr() < 0.5 ? 0 : 0)), q, V(1, 0.6 + rr(), 1)); bl.setMatrixAt(i, m4); } bl.position.x = CTY.x; scene.add(bl);
  const sunG = glow('#ffb060', 60, 0); sunG.position.set(CTY.x - 420, 5, 0); scene.add(sunG);
  ink(g, 0.03); scene.add(g); return { sails, crown, sunG };
}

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
  const lamp = new THREE.PointLight('#ffc98a', 0, 18, 1.2); scene.add(lamp);
  const lamp2 = new THREE.PointLight('#ffe2b8', 0, 16, 1.2); scene.add(lamp2);

  makeStreet(scene); const gal = makeGallery(scene); const plz = makePlaza(scene); const bas = makeBastille(scene); const sta = makeStadium(scene); const map = makeMap(scene); const cty = makeCountry(scene);

  // personajes
  const MB = new Character({ skin: '#8d5a3c', hair: '#1a1210', hairStyle: 'buzz', jacket: '#2a4ea8', shirt: '#f4f1ea', tie: null, pants: '#f4f1ea', shoes: '#1d1712', hat: 'crown', cape: '#c8323b', button: '#e3b341', epaulettes: '#e3b341', headR: 0.27 });
  const PEA = [
    { jacket: '#7a5a3a', shirt: '#efe6d2', tie: null, pants: '#5a4a3a', hair: '#5a3a22', hat: 'phrygian' },
    { jacket: '#a84a3a', shirt: '#efe6d2', tie: null, skirt: '#6a5a8a', pants: '#efe6d2', hair: '#6a3a1a', hairStyle: 'pigtails', bow: '#f4f1e8' },
    { jacket: '#4a6a5a', shirt: '#efe6d2', tie: null, pants: '#6a5a4a', hair: '#2a1a12', mustache: true },
    { jacket: '#8a6a4a', shirt: '#efe6d2', tie: null, pants: '#4a4a52', hair: '#7a5a3a', hat: 'straw', stout: true },
    { jacket: '#5b8bd1', shirt: '#f4f1ea', tie: null, skirt: '#c8a24a', pants: '#efe6d2', hair: '#3a2416', hairStyle: 'pigtails', bow: '#c8323b' },
    { jacket: '#6a4a5a', shirt: '#efe6d2', tie: null, pants: '#3a3a40', hair: '#3b2a20', hat: 'phrygian', beard: '#3b2a20' },
  ].map((s) => new Character(Object.assign({ shoes: '#2a2018', headR: 0.26 }, s)));
  const BAKER = new Character({ jacket: '#efe6d2', shirt: '#f4f1ea', tie: null, pants: '#6a5a4a', shoes: '#2a2018', hairStyle: 'bald', hair: '#3a2a20', mustache: true, apron: '#ffffff', stout: true, headR: 0.27 });
  const TAX = new Character({ jacket: '#2a2a30', shirt: '#f4f1ea', tie: '#2a2a30', pants: '#2a2a30', shoes: '#1d1712', hat: 'tricorne', hair: '#9a9a9a', mustache: true, glasses: true, headR: 0.25, button: '#c9a24a' });
  const NOB = [
    { jacket: '#e7a0c0', shirt: '#ffffff', tie: null, pants: '#f4f1ea', hair: '#f1ede4', hairStyle: 'wig', button: '#e3b341' },
    { jacket: '#9ad0e6', shirt: '#ffffff', tie: null, skirt: '#9ad0e6', pants: '#f4f1ea', hair: '#f1ede4', hairStyle: 'wig', button: '#ffffff' },
    { jacket: '#c4e09a', shirt: '#ffffff', tie: null, pants: '#f4f1ea', hair: '#f1ede4', hairStyle: 'wig', glasses: true, button: '#e3b341' },
  ].map((s) => new Character(Object.assign({ shoes: '#1d1712', headR: 0.26 }, s)));
  const RED = [0, 1, 2, 3].map((i) => new Character({ jacket: '#c8323b', shirt: '#f4f1ea', tie: null, pants: '#f4f1ea', shoes: '#1d1712', hat: 'tricorne', belt: '#f4f1ea', hair: '#c9a06a', mustache: i % 2 === 0, headR: 0.25 + (i % 2) * 0.01, button: '#e3b341' }));
  const GRD = [0, 1, 2].map((i) => new Character({ jacket: '#2a4ea8', shirt: '#f4f1ea', tie: null, pants: '#f4f1ea', shoes: '#1d1712', hat: 'bicorne', belt: '#f4f1ea', hair: '#3a2a20', mustache: i !== 1, headR: 0.25, button: '#e3b341' }));
  const cast = [MB, ...PEA, BAKER, TAX, ...NOB, ...RED, ...GRD]; for (const c of cast) scene.add(c.group);

  // utilería móvil
  const ball = sh(new THREE.Mesh(new THREE.SphereGeometry(0.11, 20, 14), std({ map: tex(ballCanvas()), roughness: 0.5 }))); scene.add(ball);
  const bag = sph(0.14, std({ color: '#8a6a3a' }), 0, 0, 0); scene.add(bag);
  const bread = cyl(0.05, 0.05, 0.6, std({ color: '#d9a04a' }), 0, 0, 0, 10); scene.add(bread);
  const spit = []; for (let i = 0; i < 30; i++) { const s = glow('#3ad0ff', 0.2, 0); s.material.blending = THREE.NormalBlending; scene.add(s); spit.push(s); }
  const torch = []; for (let i = 0; i < 8; i++) { const s = glow('#ff9a3a', 0.9, 0); scene.add(s); torch.push(s); }
  const confetti = []; for (let i = 0; i < 60; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.12, 0.08), new THREE.MeshBasicMaterial({ color: TRI[i % 3] === '#f4f1e8' ? '#ffd23f' : TRI[i % 3], side: THREE.DoubleSide, toneMapped: false })); scene.add(m); confetti.push(m); }
  const sweat = []; for (let i = 0; i < 10; i++) { const s = glow('#bfe8ff', 0.1, 0); s.material.blending = THREE.NormalBlending; scene.add(s); sweat.push(s); }
  const puffs = []; for (let i = 0; i < 12; i++) { const s = glow('#d9c49a', 1.2, 0); s.material.blending = THREE.NormalBlending; scene.add(s); puffs.push(s); }

  // tiempos
  const L = Object.fromEntries(timeline.lines.map((l) => [l.id, l])); const DUR = timeline.duration;
  const wd = (id, w, nth = 0) => { const m = L[id].words.filter((x) => x.w.replace(/[¡¿.,!?:…]/g, '').toLowerCase().startsWith(w)); return (m[nth] || m[0] || { s: L[id].start }).s; };
  const blinkAt = (t, seed) => { const p = (t + seed * 1.37) % 3.1; return p < 0.12 ? Math.sin((p / 0.12) * Math.PI) : 0; };
  const T = {
    y1789: wd('l01', '1789'), pueblo: wd('l01', 'pueblo'), rev: wd('l01', 'revolución'), pero: wd('l01', 'pero'), luis: wd('l01', 'luis'), esta2: wd('l01', 'está', 1), kylian: wd('l01', 'kylian'),
    decreto: wd('l02', 'decreto'), correr: wd('l02', 'correr'), cien: wd('l02', '100'), once: wd('l02', '11'), seg: wd('l02', 'segundos'),
    llega: wd('l03', 'llega'), imp: wd('l03', 'impuestos'), dobles: wd('l03', 'dobles'),
    guill: wd('l04', 'guillotina'), por: wd('l04', 'por'), tiros: wd('l04', 'tiros'), rey1: wd('l04', 'rey'), nadie: wd('l05', 'nadie'), nunca: wd('l05', 'nunca'),
    vino: wd('l06', 'vino'), iso: wd('l06', 'isotónicas'), solo: wd('l06', 'solo'), bast: wd('l07', 'bastilla'), por2: wd('l07', 'por'), estadio: wd('l07', 'estadio'),
    ingl: wd('l08', 'inglaterra'), guerra: wd('l08', 'guerra'), partido: wd('l09', 'partido'), once2: wd('l09', '11'), ganador: wd('l09', 'ganador'), canal: wd('l09', 'canal'),
    siete: wd('l10', '7'), mb: wd('l10', 'mbappé'), siete2: wd('l10', '7', 1), canso: wd('l11', 'cansó'),
    y1792: wd('l12', '1792'), tomaron: wd('l12', 'tomaron'), palacio: wd('l12', 'palacio'), obligaron: wd('l12', 'obligaron'), huir: wd('l12', 'huir'),
    alcanzar: wd('l13', 'alcanzar'), sigue: wd('l14', 'sigue'), corre: wd('l15', 'corre'), veloz: wd('l15', 'veloz'), rey: wd('l15', 'rey'),
  };
  const S = {
    paris: 0, trono: T.pero - 0.06, king: T.esta2 - 0.06, decree: L.l02.start - 0.08, run: T.correr - 0.06, tax: L.l03.start - 0.08, guill: L.l04.start - 0.08, pen: T.tiros - 0.06,
    save: L.l05.start - 0.06, banq: L.l06.start - 0.08, spit: T.iso - 0.2, bast: L.l07.start - 0.08, stad: T.estadio - 0.06, eng: L.l08.start - 0.08, reply: L.l09.start - 0.08,
    match: L.l10.start - 0.06, seven: T.mb - 0.06, tired: L.l11.start - 0.08, storm: L.l12.start - 0.08, flee: T.obligaron - 0.06, chase: L.l13.start - 0.06,
    sunset: L.l14.start - 0.08, crown: L.l15.start - 0.08, rey: T.rey - 0.05,
  };
  const trans = { trono: 'whip', king: 'punch', decree: 'whip', run: 'cut', tax: 'whip', guill: 'whip', pen: 'cut', save: 'punch', banq: 'whip', spit: 'cut', bast: 'flash', stad: 'flash',
    eng: 'whip', reply: 'cut', match: 'punch', seven: 'cut', tired: 'whip', storm: 'flash', flee: 'whip', chase: 'cut', sunset: 'flash', crown: 'cut', rey: 'punch' };

  // posiciones
  const P = {
    throne: gal.throne, goalie: PLZ.clone().add(V(0, 0, -5.6)), taker: PLZ.clone().add(V(0.15, 0, 5.3)), mbMap: mapW(0.9, 49.25),
    run: (i, t) => STR.clone().add(V(14 + [0, 1.6, 3.4, 0.8, 2.6, 4.2][i] - 6.5 * Math.max(0, t - S.run), 0.2, [-2.2, 1.6, -0.4, 2.8, -3.2, 0.9][i])),
    baker: (t) => STR.clone().add(V(-30 + 5.2 * (t - S.tax), 0.2, -1.5)), tax: (t) => STR.clone().add(V(-32.0 + 5.3 * (t - S.tax), 0.2, -1.0)),
    mbRun: (t) => STA.clone().add(V(-3, 0, 8 - 9 * Math.max(0, t - S.match))), flee: (t) => GAL.clone().add(V(1.9, 0, -14 + 7.5 * Math.max(0, t - S.flee))),
    chase: (t) => CTY.clone().add(V(-8 + 13 * (t - S.chase), 0, 0.4)),
  };
  const head = (p, h = 1.42) => p.clone().add(V(0, h, 0));

  // planos
  const shotList = [
    ['paris', (u) => ({ p: STR.clone().add(V(lerp(-14, -6, u), lerp(16, 1.9, smoother(u)), lerp(6, 3.6, u))), l: STR.clone().add(V(lerp(8, 3, u), lerp(9, 1.3, smoother(u)), 0)), fov: 54 })],
    ['trono', (u) => ({ p: GAL.clone().add(V(lerp(0.6, -0.6, u), lerp(1.9, 1.8, u), lerp(-4, -13.5, smooth(u)))), l: GAL.clone().add(V(lerp(0, -1.6, u), lerp(1.8, 2.6, u), -20.5)), fov: 52 })],
    ['king', (u) => ({ p: P.throne.clone().add(V(lerp(0.4, 0.25, u), lerp(1.3, 1.25, u), lerp(2.6, 2.0, smooth(u)))), l: head(P.throne, 1.0), fov: 46 })],
    ['decree', (u) => ({ p: gal.scroll.position.clone().add(V(lerp(0.25, 0.05, u), lerp(-0.6, -0.8, u), lerp(2.9, 2.4, smooth(u)))), l: gal.scroll.position.clone().add(V(0, -0.8, 0)), fov: 48 })],
    ['run', (u, t) => { const x = -6.5 * Math.max(0, t - S.run); return { p: STR.clone().add(V(4 + x, 1.3, lerp(1.2, 0.4, u))), l: STR.clone().add(V(14 + x, 1.1, 0)), fov: 50 }; }],
    ['tax', (u, t) => { const b = P.baker(t); return { p: b.clone().add(V(-1.0, 1.15, 6.8)), l: b.clone().add(V(-1.0, 1.05, 0)), fov: 50 }; }],
    ['guill', (u) => ({ p: PLZ.clone().add(V(lerp(5, 3, u), lerp(2.2, 1.7, u), lerp(9, 7, u))), l: PLZ.clone().add(V(0, lerp(2.6, 1.4, smooth(u)), -6)), fov: 52 })],
    ['pen', (u) => ({ p: PLZ.clone().add(V(lerp(0.9, 0.6, u), 1.35, lerp(8.6, 7.9, u))), l: PLZ.clone().add(V(0, 1.1, -5.6)), fov: 42 })],
    ['save', (u) => ({ p: P.goalie.clone().add(V(lerp(0.35, 0.2, u), 1.3, lerp(2.2, 1.6, smooth(u)))), l: head(P.goalie, 1.15), fov: 44 })],
    ['banq', (u) => ({ p: GAL.clone().add(V(lerp(1.8, 1.6, u), 1.7, lerp(14, 9.5, u))), l: GAL.clone().add(V(-2.2, 0.9, lerp(7, 5, u))), fov: 54 })],
    ['spit', (u) => ({ p: GAL.clone().add(V(lerp(0.9, 0.6, u), 1.35, lerp(8.2, 7.6, u))), l: GAL.clone().add(V(-1.2, 1.1, 6.2)), fov: 46 })],
    ['bast', (u) => ({ p: BAS.clone().add(V(lerp(-14, -8, u), lerp(2.5, 4, u), lerp(30, 24, u))), l: BAS.clone().add(V(0, lerp(12, 8, u), -20)), fov: 54 })],
    ['stad', (u) => ({ p: STA.clone().add(V(lerp(30, 18, u) , lerp(40, 26, smooth(u)), lerp(55, 44, u))), l: STA.clone().add(V(0, 0, -4)), fov: 54 })],
    ['eng', (u) => ({ p: mapW(-1.0, 51.0, 0).add(V(lerp(8, 5, u), lerp(19, 15, u), lerp(22, 18, u))), l: mapW(-1.0, 50.4, 0), fov: 50 })],
    ['reply', (u, t) => { const k = ramp(t, T.partido - 0.2, T.partido + 1.4); const mb = P.mbMap; return { p: mb.clone().add(V(lerp(5, 2, k) , lerp(8.6, 30, smoother(k)), lerp(13, 22, smoother(k)))), l: mb.clone().add(V(lerp(0, -10, k), lerp(8.0, 0, smoother(k)), lerp(0, -6, k))), fov: 50 }; }],
    ['match', (u, t) => { const m = P.mbRun(t); return { p: m.clone().add(V(7.5, 2.0, 2.5)), l: m.clone().add(V(0, 1.0, -1.5)), fov: 48 }; }],
    ['seven', (u) => ({ p: STA.clone().add(V(lerp(0.4, 0.2, u), 1.2, lerp(-17.6, -18.2, smooth(u)))), l: STA.clone().add(V(0, 1.55, -21)), fov: 48 })],
    ['tired', (u) => ({ p: STR.clone().add(V(lerp(3.5, 2.6, u), lerp(1.0, 0.9, u), lerp(5.5, 4.5, u))), l: STR.clone().add(V(0, 0.6, 0)), fov: 52 })],
    ['storm', (u) => ({ p: GAL.clone().add(V(lerp(3.4, 2.9, u), lerp(2.9, 2.5, u), lerp(-3.5, -6.5, u))), l: GAL.clone().add(V(-0.3, 1.1, -17)), fov: 50 })],
    ['flee', (u, t) => { const m = P.flee(t); return { p: m.clone().add(V(-0.4, 1.4, 3.2)), l: m.clone().add(V(0, 1.2, 0)), fov: 52 }; }],
    ['chase', (u, t) => { const m = P.chase(t); return { p: m.clone().add(V(lerp(-1.6, -0.6, u), 1.3, 4.6)), l: m.clone().add(V(lerp(-0.5, 0.4, u), 1.0, 0)), fov: 54 }; }],
    ['sunset', (u) => ({ p: CTY.clone().add(V(lerp(-60, -66, u), 1.2, lerp(1.6, 1.2, u))), l: CTY.clone().add(V(-400, 6, 0)), fov: 40 })],
    ['crown', (u) => ({ p: cty.crown.position.clone().add(V(lerp(-1.3, -0.8, u), lerp(0.6, 0.42, u), lerp(1.6, 1.1, smooth(u)))), l: cty.crown.position.clone().add(V(0, 0.05, 0)), fov: 44 })],
    ['rey', (u) => ({ p: cty.crown.position.clone().add(V(-0.45, 0.32, lerp(0.85, 0.7, smooth(u)))), l: cty.crown.position.clone().add(V(0, 0.04, 0)), fov: 40 })],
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
  for (const l of timeline.lines) { const ws = l.words.map((w) => ({ ...w })); for (let i = 0; i < ws.length;) { const a = ws[i], b = ws[i + 1]; const pair = b && a.w.length + b.w.length <= 12 && !/[.,:!?…]$/.test(a.w); const words = pair ? [a, b] : [a]; i += words.length; chunks.push({ text: words.map((w) => w.w).join(' ').replace(/…/g, '').toUpperCase(), s: a.s, e: words[words.length - 1].e }); } }
  chunks.forEach((c, i) => { const n = chunks[i + 1]; c.end = n ? Math.min(n.s, c.e + 0.45) : c.e + 0.8; });
  const label = (txt, x, y, s, alpha, bg = 'rgba(15,12,20,0.85)') => { if (alpha <= 0) return; octx.save(); octx.globalAlpha = alpha; octx.font = `900 ${42 * s}px Montserrat`; const w = octx.measureText(txt).width + 44 * s, h = 70 * s; octx.fillStyle = bg; octx.beginPath(); octx.roundRect(x - w / 2, y - h / 2, w, h, h / 2); octx.fill(); octx.fillStyle = '#ffffff'; octx.textAlign = 'center'; octx.textBaseline = 'middle'; octx.fillText(txt, x, y + 2 * s); octx.restore(); };
  const bigText = (txt, x, y, size, alpha = 1, color = '#ffffff', rot = 0) => { if (alpha <= 0) return; octx.save(); octx.globalAlpha = alpha; octx.translate(x, y); octx.rotate(rot); octx.font = `900 ${size}px Montserrat`; octx.textAlign = 'center'; octx.textBaseline = 'middle'; octx.lineJoin = 'round'; octx.lineWidth = size * 0.17; octx.strokeStyle = '#0d0b10'; octx.shadowColor = 'rgba(0,0,0,0.45)'; octx.shadowBlur = 10 * scale; octx.shadowOffsetY = 3 * scale; octx.strokeText(txt, 0, 0); octx.shadowColor = 'transparent'; octx.fillStyle = color; octx.fillText(txt, 0, 0); octx.restore(); };
  const pop = (t, t0, k = 0.25) => 1 + k * Math.max(0, 1 - (t - t0) / 0.15) * (t >= t0 ? 1 : 0);

  const LOOK = {
    str: { sky: ['#86b6ea', '#f2e8d6'], sun: 2.4, hemi: 1.0, lamp: 0, tint: '#ffffff', sunCol: '#ffe9c8' },
    gal: { sky: ['#222', '#222'], sun: 0, hemi: 1.05, lamp: 14, tint: '#fff2dc', sunCol: '#fff' },
    galNight: { sky: ['#111', '#111'], sun: 0, hemi: 0.35, lamp: 12, tint: '#ffcf9a', sunCol: '#fff', lampCol: '#ff9a4a' },
    plz: { sky: ['#86b6ea', '#f2e8d6'], sun: 2.5, hemi: 1.0, lamp: 0, tint: '#ffffff', sunCol: '#ffe9c8' },
    bas: { sky: ['#6c7a8c', '#cfd3d6'], sun: 1.5, hemi: 0.95, lamp: 0, tint: '#ffffff', sunCol: '#f4ecdc' },
    sta: { sky: ['#5fa0e8', '#eef4fa'], sun: 2.7, hemi: 1.05, lamp: 0, tint: '#ffffff', sunCol: '#fff2d6' },
    map: { sky: ['#3a2a20', '#5a4030'], sun: 2.4, hemi: 0.9, lamp: 0, tint: '#ffffff', sunCol: '#ffe7c4' },
    cty: { sky: ['#7eb6ea', '#f0ead8'], sun: 2.5, hemi: 1.0, lamp: 0, tint: '#ffffff', sunCol: '#ffeccc' },
    dusk: { sky: ['#3a2a6a', '#ff9a4a'], sun: 2.0, hemi: 0.55, lamp: 0, tint: '#1a1020', sunCol: '#ffa060' },
    gold: { sky: ['#4a2a5a', '#ffa860'], sun: 2.4, hemi: 0.7, lamp: 0, tint: '#ffd6a8', sunCol: '#ffb070' },
  };
  const placeOf = { paris: 'str', run: 'str', tax: 'str', tired: 'str', trono: 'gal', king: 'gal', decree: 'gal', banq: 'gal', spit: 'gal', storm: 'galNight', flee: 'galNight',
    guill: 'plz', pen: 'plz', save: 'plz', bast: 'bas', stad: 'sta', match: 'sta', seven: 'sta', eng: 'map', reply: 'map', chase: 'cty', sunset: 'dusk', crown: 'gold', rey: 'gold' };

  function renderScene(t) {
    const c = camAt(t); const id = c.shot; const place = placeOf[id]; const lk = LOOK[place];
    const su = sky.material.uniforms; su.top.value.set(lk.sky[0]); su.mid.value.set(lk.sky[1]); su.bottom.value.set(lk.sky[1]);
    sun.intensity = lk.sun; sun.color.set(lk.sunCol); hemi.intensity = lk.hemi;
    if (lk.lamp) { lamp.position.copy(c.l).add(V(0, 3.2, 2.5)); lamp.color.set(lk.lampCol || '#ffd9a0'); lamp.intensity = lk.lamp; lamp2.position.copy(c.p).add(V(0, 0.6, 0)); lamp2.intensity = lk.lamp * 0.35; lamp2.color.set(lk.lampCol || '#ffe2b8'); } else { lamp.intensity = 0; lamp2.intensity = 0; }
    gal.chand.forEach((s, i) => { s.material.opacity = (place === 'galNight' ? 0.25 : 0.85) + 0.05 * Math.sin(t * 7 + i); });
    // retrato tachado y pergamino que se desenrolla
    gal.xm.material.opacity = ramp(t, T.luis + 0.05, T.luis + 0.2);
    const unroll = id === 'decree' ? smooth(clamp((t - S.decree) / 0.6)) : 1; gal.dc.scale.y = Math.max(0.01, unroll); gal.rodB.position.y = -1.6 * unroll; gal.seal.visible = unroll > 0.95;
    gal.seal.scale.setScalar(1 + 1.5 * Math.max(0, 1 - (t - T.decreto - 0.35) / 0.15) * (t > T.decreto + 0.35 ? 1 : 0)); gal.seal.visible = gal.seal.visible && t > T.decreto + 0.35;
    gal.scroll.rotation.set(0, Math.sin(t * 0.8) * 0.06, Math.sin(t * 1.1) * 0.02); gal.scroll.visible = id === 'decree' || id === 'king';
    // guillotina → arco
    const sw = ramp(t, T.por, T.por + 0.4); plz.guil.position.y = -5 * sw; plz.goal.scale.y = Math.max(0.001, smooth(ramp(t, T.por + 0.15, T.por + 0.45)) * (1 + 0.15 * Math.sin(clamp((t - T.por - 0.45) / 0.3) * Math.PI)));
    // Bastilla que se hunde
    const sink = ramp(t, T.por2, T.estadio); bas.fort.position.y = -26 * sink * sink; bas.fort.position.x = Math.sin(t * 60) * 0.15 * (sink > 0 && sink < 1 ? 1 : 0);
    bas.dust.forEach((d, i) => { const r = rng(i * 5 + 1); d.material.opacity = id === 'bast' ? 0.55 * sink * (0.6 + r() * 0.4) : 0; d.position.copy(BAS).add(V(-20 + r() * 40, 2 + r() * 6 + sink * 4, -10 + r() * 4)); d.scale.setScalar(8 + r() * 8 + sink * 6); });
    // estadio: público que salta, antorchas, marcador
    const jump = id === 'match' || id === 'seven' || id === 'stad'; const m4 = new THREE.Matrix4();
    if (jump) { sta.base.forEach((p, i) => { const h = Math.max(0, Math.sin(t * 9 + (i % 37))) * 0.25; m4.makeTranslation(p.x, p.y + h, p.z); sta.crowd.setMatrixAt(i, m4); }); sta.crowd.instanceMatrix.needsUpdate = true; }
    sta.torches.forEach((s, i) => { s.material.opacity = 0.75 + 0.25 * Math.sin(t * 13 + i); });
    const goals = id === 'match' ? clamp(Math.floor((t - T.siete + 0.3) / 0.09), 0, 7) : (id === 'seven' ? 7 : 0); if (goals !== sta.score.n) { drawScore(sta.score, goals); sta.score.n = goals; sta.scoreT.needsUpdate = true; }
    // mapa: barcos, cancha en el Canal
    map.field.material.opacity = ramp(t, T.partido - 0.1, T.partido + 0.5);
    map.ships.forEach((s, i) => { const r = rng(i + 3); const k = id === 'eng' ? clamp((t - S.eng) / 1.6) : (id === 'reply' ? 1 : 0); s.visible = id === 'eng' || (id === 'reply' && t < T.partido + 0.3); s.position.copy(mapW(-2.4 + i * 0.7 + r() * 0.2, lerp(50.95, 50.55, k) - (i % 2) * 0.12, 0.1)); s.rotation.set(Math.sin(t * 2 + i) * 0.05, Math.PI, Math.sin(t * 1.5 + i) * 0.06); s.scale.setScalar(1.3); });
  // molino
    cty.sails.rotation.z = t * 0.8; cty.sunG.material.opacity = place === 'dusk' ? 0.95 : 0;
    // cámara con pulso de mano
    const hand2 = V(Math.sin(t * 0.9) * 0.012, Math.sin(t * 1.3 + 1) * 0.01, Math.cos(t * 0.7) * 0.012).multiplyScalar(place === 'gal' || place === 'galNight' || place === 'gold' ? 1 : 3);
    const shakeK = id === 'bast' ? 0.06 * (sink > 0 && sink < 1 ? 1 : 0) : 0; hand2.add(V(Math.sin(t * 50) * shakeK, Math.cos(t * 43) * shakeK, 0));
    camera.position.copy(c.p).add(hand2); camera.lookAt(c.l.clone().add(hand2)); camera.fov = c.fov; camera.updateProjectionMatrix(); sky.position.copy(camera.position);
    const focus = c.l.clone(); focus.y = 0; const sdir = (place === 'dusk' ? V(-60, 10, 14) : place === 'gold' ? V(60, 12, 18) : V(30, 60, 40)).normalize(); sun.target.position.copy(focus); sun.position.copy(focus).add(sdir.clone().multiplyScalar(90)); sun.target.updateMatrixWorld();
    // ---------- personajes ----------
    for (const ch of cast) { ch.group.visible = false; ch.group.scale.setScalar(ch.spec.scale || 1); }
    ball.visible = false; bag.visible = false; bread.visible = false; spit.forEach((s) => (s.material.opacity = 0)); torch.forEach((s) => (s.material.opacity = 0)); confetti.forEach((m) => (m.visible = false)); sweat.forEach((s) => (s.material.opacity = 0)); puffs.forEach((s) => (s.material.opacity = 0));
    const outdoor = !(place === 'gal' || place === 'galNight');
    const sunDir = outdoor ? sdir : V(0.4, 1, 0.5).normalize();
    const show = (ch, st) => { ch.group.visible = true; ch.material.color.set(st.tint || lk.tint); ch.update(Object.assign({ shadowK: outdoor ? 0.5 : 0.3, blink: blinkAt(t, cast.indexOf(ch)) }, st), camera, sunDir); };
    const toCam = (p, d) => { const v = camera.position.clone().sub(p); v.y = 0; return v.setLength(d); };
    const run = (ch, pos, look, i, st = {}) => show(ch, Object.assign({ pos, lookAt: look, walking: 1, walkPhase: t * 13 + i * 1.7, lean: 0.12, arms: { L: { mode: 'rest' }, R: { mode: 'rest' } } }, st));
    if (id === 'paris') { PEA.forEach((p, i) => { const pos = STR.clone().add(V(0.5 + i * 1.3, 0.2, [-1.5, 1.2, -0.3, 1.8, -2.2, 0.6][i])); const up = t > T.rev - 0.1; show(p, { pos, lookAt: camera.position, arms: up ? { L: { mode: i % 2 ? 'up' : 'rest' }, R: { mode: 'up' } } : { L: { mode: 'rest' }, R: { mode: 'akimbo' } }, expr: up ? { brow: 0.9, open: 0.5 + 0.3 * Math.sin(t * 9 + i) } : { brow: 0.6 }, bounce: up ? Math.max(0, Math.sin(t * 8 + i)) * 0.03 : 0 }); }); }
    if (id === 'trono') { /* trono vacío: el rey todavía no aparece */ }
    if (id === 'king' || id === 'decree') { const kick = Math.abs(Math.sin((t - S.king) * 5.2)); show(MB, { pos: P.throne, lookAt: camera.position, sit: 1, sitDir: 1, arms: { L: { mode: 'rest' }, R: { mode: id === 'decree' ? 'point' : 'akimbo', target: gal.scroll.position } }, expr: { smirk: 1, brow: 0.3, smile: 0.5 } });
      if (id === 'king') { ball.visible = true; ball.position.copy(P.throne).add(toCam(P.throne, 0.35)).add(V(0.25, 0.75 + kick * 0.55, 0)); ball.rotation.set(t * 8, t * 3, 0); } }
    if (id === 'run') PEA.forEach((p, i) => { const pos = P.run(i, t); run(p, pos, pos.clone().add(V(-5, 0, 0)), i, { arms: { L: { mode: 'up' }, R: { mode: i % 2 ? 'up' : 'rest' } }, expr: { browUp: 1, open: 0.7, sweat: 0.8, wide: 0.6 } }); });
    if (id === 'tax') { const b = P.baker(t), x = P.tax(t); run(BAKER, b, b.clone().add(V(5, 0, 0)), 0, { arms: { L: { mode: 'up' }, R: { mode: 'up' } }, expr: { browUp: 1, open: 0.8, wide: 0.8, sweat: 1 } });
      run(TAX, x, b, 2, { arms: { L: { mode: 'reach', target: b.clone().add(V(0, 1.1, 0)) }, R: { mode: 'hold' } }, expr: { smirk: 1, brow: 0.8 }, lean: 0.15 });
      bag.visible = true; bag.position.copy(x).add(V(0.25, 0.95, 0.35)); bread.visible = true; bread.position.copy(b).add(V(0.2, 1.55, 0.3)); bread.rotation.set(0.4, 0, 0.9 + Math.sin(t * 14) * 0.3); }
    if (id === 'guill' || id === 'pen' || id === 'save') {
      const inGoal = t > T.por + 0.3; if (inGoal || id !== 'guill') {
        const kickT = T.rey1 - 0.35; const fly = clamp((t - kickT) / 0.42); const caught = t > kickT + 0.42;
        const hands = P.goalie.clone().add(V(0.15, 0.92, 0.35)); const spot = PLZ.clone().add(V(0, 0.11, 4.5));
        ball.visible = true; if (id === 'save' || caught) ball.position.copy(hands).add(V(0, id === 'save' ? 0.0 : 0, 0)); else ball.position.copy(spot).lerp(hands, fly).add(V(0, Math.sin(fly * Math.PI) * 0.8, 0)); ball.rotation.set(t * 10, 0, 0);
        show(MB, { pos: P.goalie, lookAt: camera.position, arms: caught || id === 'save' ? { L: { mode: 'hold' }, R: { mode: 'hold' } } : (fly > 0 ? { L: { mode: 'reach', target: ball.position }, R: { mode: 'reach', target: ball.position } } : { L: { mode: 'akimbo' }, R: { mode: 'akimbo' } }), expr: id === 'save' ? { smirk: 1, brow: 0.5, smile: 0.6 } : { smirk: 1, brow: 0.6 }, crouch: id === 'pen' && !caught ? 0.4 : 0 });
        if (id !== 'save') show(PEA[2], { pos: P.taker, lookAt: P.goalie, walking: id === 'pen' && t > kickT - 0.5 && t < kickT ? 1 : 0, walkPhase: t * 12, arms: caught ? { L: { mode: 'shrug' }, R: { mode: 'shrug' } } : { L: { mode: 'rest' }, R: { mode: 'rest' } }, expr: caught ? { browUp: 1, open: 0.4 } : { brow: 0.8 } }); }
      if (id === 'guill' || id === 'save') [0, 1, 3, 4].forEach((k, i) => { const pos = PLZ.clone().add(V((i % 2 ? 1 : -1) * (3.2 + (i >> 1) * 1.3), 0, -1.5 + (i >> 1) * 1.6)); show(PEA[k], { pos, lookAt: PLZ.clone().add(V(0, 0, -6)), arms: { L: { mode: 'rest' }, R: { mode: id === 'save' ? 'chin' : 'rest' } }, expr: id === 'save' ? { browUp: 1, open: 0.3 } : (t > T.por ? { wide: 1, browUp: 1, open: 0.5 } : { brow: 0.5 }) }); }); }
    if (id === 'banq' || id === 'spit') { const spitK = t > T.iso;
      [[0, V(-0.95, 0, 6.0), -1], [1, V(-0.95, 0, 8.4), -1], [2, V(-3.45, 0, 7.2), 1]].forEach(([k, o, d]) => { const pos = GAL.clone().add(o); show(NOB[k], { pos, lookAt: id === 'spit' && spitK ? camera.position : pos.clone().add(V(d * -3, 0, 0)), sit: 1, sitDir: d, arms: spitK ? { L: { mode: 'belly' }, R: { mode: 'chin' } } : { L: { mode: 'rest' }, R: { mode: 'reach', target: pos.clone().add(V(-0.65 * -d, 1.0, 0.3)) } }, expr: spitK ? { brow: 1, open: 1, wide: 0.6, sweat: 0.4 } : { smile: 0.6, smirk: 0.5 }, shake: spitK ? Math.sin(t * 30) * 0.2 * (1 - clamp((t - T.iso) / 0.6)) : 0 });
        if (spitK) spit.forEach((s, i) => { if (i % 3 !== k) return; const a = clamp((t - T.iso - (i % 5) * 0.04) / 0.5); if (a <= 0 || a >= 1) return; s.material.opacity = 0.9 * (1 - a); const dir = toCam(pos, 1).add(V(-d * 0.6, 0, 0)).normalize(); s.position.copy(pos).add(V(0, 1.18, 0)).add(dir.multiplyScalar(0.2 + a * 1.1)).add(V((i % 4 - 1.5) * 0.06 * a, -a * a * 0.5, 0)); s.scale.setScalar(0.14 + a * 0.1); }); }); }
    if (id === 'reply') { MB.group.scale.setScalar(6); const k = ramp(t, T.partido - 0.2, T.partido + 0.4); show(MB, { pos: P.mbMap, lookAt: mapW(-1.2, 50.15), shadowK: 0.8, arms: { L: { mode: t > T.partido ? 'point' : 'akimbo', target: mapW(-1.2, 50.15, 2), amt: 1 }, R: { mode: 'hold' } }, expr: { smirk: 1, brow: 0.4, smile: 0.4 + 0.5 * k } });
      ball.visible = true; ball.scale.setScalar(6); ball.position.copy(P.mbMap).add(toCam(P.mbMap, 6 * 0.3)).add(V(0, 6 * 0.75, 0)); } else ball.scale.setScalar(1);
    if (id === 'match') { const m = P.mbRun(t); run(MB, m, m.clone().add(V(0, 0, -5)), 0, { arms: { L: { mode: 'rest' }, R: { mode: 'rest' } }, expr: { smirk: 1, brow: 0.5 }, lean: 0.15 });
      ball.visible = true; const bp = Math.abs(Math.sin(t * 6.5)); ball.position.copy(m).add(V(0.1, 0.11 + bp * 0.04, -0.55 - bp * 0.25)); ball.rotation.x = -t * 18;
      RED.forEach((r, i) => { const lag = 1.4 + i * 0.9 + (t - S.match) * (0.8 + i * 0.3); const pos = m.clone().add(V((i % 2 ? 1.4 : -1.2) + i * 0.3, 0, lag)); const fall = i === 1 && t > S.match + 0.5; run(r, pos, m, i + 3, { arms: fall ? { L: { mode: 'up' }, R: { mode: 'up' } } : { L: { mode: 'reach', target: m.clone().add(V(0, 1, 0)) }, R: { mode: 'rest' } }, expr: { browUp: 1, open: 0.6, sweat: 0.7, wide: 0.5 }, lean: fall ? 0.4 : 0.14, walking: fall ? 0 : 1, sit: fall ? 1 : 0 }); }); }
    if (id === 'seven') { const pos = STA.clone().add(V(0, 0, -21)); show(MB, { pos, lookAt: camera.position, arms: { L: { mode: 'up' }, R: { mode: 'up' } }, expr: { smile: 1, happy: 1, open: 0.6 }, bounce: Math.max(0, Math.sin((t - S.seven) * 10)) * 0.05 });
      confetti.forEach((m, i) => { const r = rng(i * 3 + 9); m.visible = true; const y = 3.2 - ((t * (0.7 + r() * 0.5) + r() * 3) % 3.4); m.position.copy(pos).add(V((r() - 0.5) * 3.2, y, (r() - 0.5) * 2 + 0.6)); m.rotation.set(t * (2 + r() * 4), t * 3 + i, r() * 6); }); }
    if (id === 'tired') PEA.forEach((p, i) => { const pos = STR.clone().add(V(-2.2 + i * 0.95, 0.2, [-0.6, 0.4, -1.0, 0.7, -0.2, 0.9][i])); show(p, { pos, lookAt: camera.position, sit: 1, sitDir: i % 2 ? 1 : -1, arms: { L: { mode: 'lap' }, R: { mode: i % 2 ? 'chin' : 'lap' } }, expr: { browUp: 1, open: 0.45 + 0.35 * Math.abs(Math.sin(t * 6 + i)), sweat: 1 }, lean: 0.1, tilt: Math.sin(t * 2 + i) * 0.08 });
      const s = sweat[i]; const a = ((t * 1.3 + i * 0.37) % 1); s.material.opacity = 0.8 * (1 - a); s.position.copy(pos).add(V(0.15, 1.25 - a * 0.4, 0.1)); });
    if (id === 'storm') { show(MB, { pos: P.throne, lookAt: GAL.clone().add(V(0, 0, 10)), sit: t > T.tomaron + 0.3 ? 0 : 1, sitDir: 1, arms: { L: { mode: 'up' }, R: { mode: 'up' } }, expr: { wide: 1, browUp: 1, open: 0.6, sweat: 1 } });
      PEA.forEach((p, i) => { const adv = Math.max(0, t - S.storm) * 2.2; const pos = GAL.clone().add(V(-2.4 + (i % 3) * 1.6, 0, -8.5 - adv + Math.floor(i / 3) * 1.4)); run(p, pos, P.throne, i, { walkPhase: t * 9 + i, lean: 0.06, arms: { L: { mode: 'rest' }, R: { mode: 'up' } }, expr: { brow: 1, open: 0.6 } });
        const tr = torch[i]; tr.material.opacity = 0.9 + 0.1 * Math.sin(t * 17 + i); tr.position.copy(pos).add(V(0, 2.0, 0)).add(toCam(pos, 0.1)); tr.scale.setScalar(0.8 + 0.15 * Math.sin(t * 23 + i)); }); }
    if (id === 'flee') { const m = P.flee(t); run(MB, m, camera.position, 0, { expr: { wide: 1, browUp: 1, open: 0.7, sweat: 1 }, arms: { L: { mode: 'up' }, R: { mode: 'rest' } }, lean: 0.18 });
      PEA.slice(0, 4).forEach((p, i) => { const pos = m.clone().add(V(-0.8 + i * 0.6, 0, -6 - i * 0.9 - (t - S.flee) * 2)); run(p, pos, m, i, { arms: { L: { mode: 'rest' }, R: { mode: 'up' } }, expr: { brow: 1, open: 0.6 } }); const tr = torch[i]; tr.material.opacity = 0.9; tr.position.copy(pos).add(V(0, 2.0, 0)); }); }
    if (id === 'chase') { const m = P.chase(t); run(MB, m, m.clone().add(V(5, 0, 0)), 0, { walkPhase: t * 20, lean: 0.22, expr: { smirk: 1, brow: 0.3, smile: 0.6 }, arms: { L: { mode: 'rest' }, R: { mode: 'rest' } } });
      GRD.forEach((g2, i) => { const pos = CTY.clone().add(V(-8 + 6 * (t - S.chase) - 2 - i * 1.4, 0, -0.6 + i * 0.7)); run(g2, pos, m, i + 2, { walkPhase: t * 11 + i, expr: { browUp: 1, open: 0.7, sweat: 1 }, arms: { L: { mode: 'reach', target: m.clone().add(V(0, 1.2, 0)) }, R: { mode: 'rest' } } }); });
      puffs.forEach((s, i) => { const a = ((t * 3 + i / puffs.length) % 1); s.material.opacity = 0.5 * (1 - a); s.position.copy(m).add(V(-0.4 - a * 3, 0.25 + a * 0.4, (i % 3 - 1) * 0.3)); s.scale.setScalar(0.5 + a * 1.2); }); }
    if (id === 'sunset') { const pos = CTY.clone().add(V(-lerp(74, 96, clamp((t - S.sunset) / 1.8)), 0, 0)); run(MB, pos, pos.clone().add(V(-5, 0, 0)), 0, { tint: '#120a18', walkPhase: t * 16, lean: 0.18, shadowK: 0.2 }); }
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
    const vg = octx.createRadialGradient(RW / 2, RH / 2, RH * 0.3, RW / 2, RH / 2, RH * 0.75); vg.addColorStop(0, 'rgba(20,10,5,0)'); vg.addColorStop(1, `rgba(20,10,5,${id === 'storm' || id === 'flee' ? 0.65 : 0.38})`); octx.fillStyle = vg; octx.fillRect(0, 0, RW, RH);
    { const r = rng(Math.floor(t * 30) + 1); octx.save(); octx.globalAlpha = 0.045; for (let i = 0; i < 260; i++) { octx.fillStyle = r() < 0.5 ? '#fff' : '#000'; octx.fillRect(r() * RW, r() * RH, 2 * scale + 1, 2 * scale + 1); } octx.restore(); }
    // líneas de velocidad en las corridas de Mbappé
    if (id === 'chase' || id === 'match') { const r = rng(Math.floor(t * 30) + 7); octx.save(); octx.globalAlpha = 0.35; octx.strokeStyle = '#ffffff'; octx.lineWidth = 3 * scale; for (let i = 0; i < 14; i++) { const y = r() * RH, x = r() * RW; octx.beginPath(); octx.moveTo(x, y); octx.lineTo(x - (120 + r() * 200) * scale, y); octx.stroke(); } octx.restore(); }
    const flashT = shots.filter((s) => s.into === 'flash').map((s) => s.t);
    const fl = Math.max(0, ...flashT.map((f) => 1 - Math.abs(t - f) / 0.14)); if (fl > 0) { octx.fillStyle = `rgba(255,246,225,${fl})`; octx.fillRect(0, 0, RW, RH); }
    // carteles
    const top = RH * 0.15;
    if (id === 'paris') { label('PARÍS', RW / 2, top, scale, ramp(t, 0.2, 0.4)); bigText('1789', RW / 2, RH * 0.24, 150 * scale * pop(t, T.y1789), ramp(t, T.y1789 - 0.05, T.y1789 + 0.1), '#ffd36b'); }
    if (id === 'trono') label('LUIS XVI', RW / 2, top, scale, ramp(t, T.luis + 0.05, T.luis + 0.2), 'rgba(178,34,52,0.92)');
    if (id === 'king') { label('KYLIAN MBAPPÉ', RW / 2, top, scale, ramp(t, S.king + 0.1, S.king + 0.25)); label('REY DE FRANCIA', RW / 2, top + 85 * scale, scale * 0.85, ramp(t, S.king + 0.35, S.king + 0.5), 'rgba(42,78,168,0.92)'); }
        if (id === 'run') { bigText('100 M', RW / 2, RH * 0.2, 150 * scale * pop(t, T.cien), ramp(t, T.cien - 0.05, T.cien + 0.08), '#ffd36b'); bigText('< 11 S', RW / 2, RH * 0.2 + 150 * scale, 120 * scale * pop(t, T.once), ramp(t, T.once - 0.05, T.once + 0.08), '#ff5a5a'); }
    if (id === 'tax') { label('IMPUESTOS DOBLES', RW / 2, top, scale, ramp(t, T.imp - 0.05, T.imp + 0.1), 'rgba(138,31,36,0.92)'); bigText('×2', RW / 2, RH * 0.27, 170 * scale * pop(t, T.dobles), ramp(t, T.dobles - 0.05, T.dobles + 0.08), '#ffd36b'); }
    if (id === 'pen') label('PENALES CONTRA EL REY', RW / 2, top, scale, ramp(t, S.pen + 0.1, S.pen + 0.25));
    if (id === 'save') bigText('0 GOLES', RW / 2, RH * 0.2, 140 * scale * pop(t, T.nunca), ramp(t, S.save + 0.05, S.save + 0.15), '#ffd36b');
    if (id === 'banq') label('PROHIBIDO EL VINO', RW / 2, top, scale, ramp(t, T.vino - 0.05, T.vino + 0.1), 'rgba(138,31,36,0.92)');
    if (id === 'spit') label('SOLO BEBIDAS ISOTÓNICAS', RW / 2, top, scale * 0.95, ramp(t, S.spit + 0.1, S.spit + 0.25), 'rgba(20,140,200,0.92)');
    if (id === 'bast') label('LA BASTILLA', RW / 2, top, scale, ramp(t, S.bast + 0.25, S.bast + 0.45));
    if (id === 'stad') label('PRIMER ESTADIO DE EUROPA', RW / 2, top, scale * 0.95, ramp(t, S.stad + 0.2, S.stad + 0.35), 'rgba(42,78,168,0.92)');
    if (id === 'eng') label('INGLATERRA DECLARA LA GUERRA', RW / 2, top, scale * 0.9, ramp(t, T.guerra - 0.1, T.guerra + 0.05), 'rgba(178,34,52,0.92)');
    if (id === 'reply') { bigText('11 VS 11', RW / 2, RH * 0.2, 130 * scale * pop(t, T.once2), ramp(t, T.once2 - 0.05, T.once2 + 0.08) * (1 - ramp(t, T.ganador - 0.1, T.ganador)), '#ffd36b'); label('EL GANADOR SE QUEDA CON EL CANAL', RW / 2, top, scale * 0.85, ramp(t, T.ganador - 0.05, T.ganador + 0.1)); }
    if (id === 'match') bigText('7–0', RW / 2, RH * 0.2, 200 * scale * pop(t, T.siete, 0.35), ramp(t, T.siete - 0.05, T.siete + 0.06), '#ffd36b');
    if (id === 'seven') label('LOS 7 GOLES: MBAPPÉ', RW / 2, top, scale, ramp(t, S.seven + 0.1, S.seven + 0.25), 'rgba(42,78,168,0.92)');
    if (id === 'tired') label('EL PUEBLO, AGOTADO', RW / 2, top, scale, ramp(t, T.canso - 0.05, T.canso + 0.1));
    if (id === 'storm') { bigText('1792', RW / 2, RH * 0.2, 160 * scale * pop(t, T.y1792), ramp(t, T.y1792 - 0.05, T.y1792 + 0.08), '#ff8a4a'); label('TOMAN EL PALACIO', RW / 2, RH * 0.2 + 120 * scale, scale, ramp(t, T.palacio - 0.05, T.palacio + 0.1), 'rgba(178,34,52,0.92)'); }
    if (id === 'chase') label('NADIE LO ALCANZA', RW / 2, top, scale, ramp(t, T.alcanzar - 0.1, T.alcanzar + 0.05));
    if (id === 'sunset') label('TODAVÍA SIGUE CORRIENDO', RW / 2, top, scale * 0.95, ramp(t, T.sigue - 0.05, T.sigue + 0.1));
    if (id === 'rey') { bigText('REY', RW / 2, RH * 0.22, 210 * scale * pop(t, T.rey, 0.35), ramp(t, T.rey - 0.04, T.rey + 0.06), '#ffd23f'); label('FICCIÓN · ¿Y SI…?', RW / 2, RH * 0.22 + 150 * scale, scale, ramp(t, T.rey + 0.5, T.rey + 0.7), 'rgba(42,78,168,0.92)'); }
    const fade = ramp(t, DUR - 0.5, DUR); if (fade > 0) { octx.fillStyle = `rgba(0,0,0,${fade})`; octx.fillRect(0, 0, RW, RH); }
    const ch = chunks.find((k) => t >= k.s - 0.03 && t < k.end);
    if (ch) { const age = t - ch.s; const p2 = 1 + 0.12 * Math.max(0, 1 - age / 0.1) * (age > 0 ? 1 : 0); bigText(ch.text, RW / 2, RH * 0.7, 62 * scale * p2); }
  }
  return { frame, canvas: out, duration: DUR, S };
}
