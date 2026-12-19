// Modelos detallados de 1914, basados en la arquitectura y los barcos reales de la época:
//  - cascos "lofteados" por cuadernas: arrufo, proa clipper o de espolón, popa de bovedilla
//  - USS Dolphin (aviso de 1884): casco blanco, proa clipper con bauprés, aparejo de bergantín
//  - acorazado clase Florida/Utah: mástiles de jaula, 5 torres dobles con tiro sobreelevado, casamatas
//  - vapor Ypiranga (HAPAG, 1908): casco negro, superestructura blanca, plumas de carga y botes
//  - fachadas porfirianas de Veracruz: portales con arcos, balcones de hierro, cornisas, pretiles con balaustres
//  - San Juan de Ulúa: piedra múcar ennegrecida, muros en talud con cordón, baluartes, garitas y faro
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { rng } from './util.js';
import { ink } from './world.js';
import { canvas2d, tex, std, sh, makeFlag, makeCannon, pavingCanvas } from './tampico_world.js';

const sstep = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);

// ---------- piezas de geometría que se fusionan (menos draw calls) ----------
const gBox = (w, h, d, x, y, z, ry = 0) => { const g = new THREE.BoxGeometry(w, h, d); if (ry) g.rotateY(ry); g.translate(x, y, z); return g; };
const gCyl = (rt, rb, h, x, y, z, seg = 12, rx = 0, rz = 0) => { const g = new THREE.CylinderGeometry(rt, rb, h, seg); if (rx) g.rotateX(rx); if (rz) g.rotateZ(rz); g.translate(x, y, z); return g; };
function gSeg(a, b, r, seg = 5, r2 = r) {
  const d = b.clone().sub(a); const len = d.length(); const g = new THREE.CylinderGeometry(r2, r, len, seg, 1, true);
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(V3(0, 1, 0), d.normalize()));
  g.translate((a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2); return g;
}
function mergeMesh(geos, mat, noInk = false) {
  const list = geos.filter(Boolean).map((g) => { const q = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(q.attributes)) if (!['position', 'normal', 'uv'].includes(k)) q.deleteAttribute(k); return q; });
  const m = sh(new THREE.Mesh(mergeGeometries(list, false), mat)); if (noInk) m.userData.noInk = true; return m;
}

// ---------- casco por cuadernas ----------
export function loftHull(o) {
  const { L, B, D } = o; const NX = o.NX || 64, NY = o.NY || 18;
  const bowLen = o.bowLen ?? 0.22, sternLen = o.sternLen ?? 0.14, sternW = o.sternW ?? 0.45, nMid = o.n ?? 5;
  const half = (u) => { if (u > 1 - bowLen) { const k = (u - (1 - bowLen)) / bowLen; return Math.max(0, 1 - Math.pow(k, 1.7)); } if (u < sternLen) { const k = (sternLen - u) / sternLen; return 1 - (1 - sternW) * k * k; } return 1; };
  const deckU = (u) => D + (u > 0.5 ? (o.sheerF || 0) * Math.pow((u - 0.5) / 0.5, 2) : (o.sheerA || 0) * Math.pow((0.5 - u) / 0.5, 2));
  const keelU = (u) => (o.cutup || 0) * D * sstep(sternLen * 1.2, 0, u) + (o.forefoot || 0) * D * sstep(1 - bowLen * 0.3, 1, u);
  const nAt = (u) => { const b = sstep(1 - bowLen * 1.3, 1, u), s = sstep(sternLen * 1.5, 0, u); return nMid + (2.3 - nMid) * Math.max(b, s * 0.5); };
  const Dmax = D + Math.max(o.sheerF || 0, o.sheerA || 0);
  const pos = [], uv = [], idx = []; const edgeS = [], edgeP = [];
  for (let i = 0; i <= NX; i++) {
    const u = i / NX, hw = half(u) * B / 2, dk = deckU(u), kl = keelU(u), e = 2 / nAt(u);
    const bowK = sstep(1 - bowLen * 0.75, 1, u), sternK = sstep(sternLen * 0.9, 0, u);
    for (let j = 0; j <= NY; j++) {
      const ph = Math.PI * j / NY, c = Math.cos(ph), s = Math.sin(ph);
      const t = 1 - Math.pow(Math.abs(s), e);
      const y = kl + (dk - kl) * t;
      const z = hw * Math.sign(c) * Math.pow(Math.abs(c), e) * (1 + (o.flare || 0) * bowK * t * t);
      const x = (u - 0.5) * L + (o.rake || 0) * bowK * t * t + (o.ram || 0) * bowK * Math.pow(1 - t, 5) - (o.counter || 0) * sternK * t * t;
      pos.push(x, y, z); uv.push(x / L + 0.5, y / Dmax);
      if (j === 0) edgeS.push(V3(x, y, z)); if (j === NY) edgeP.push(V3(x, y, z));
    }
  }
  const R = NY + 1;
  for (let i = 0; i < NX; i++) for (let j = 0; j < NY; j++) { const a = i * R + j, b = (i + 1) * R + j; idx.push(a, d1(a), b, b, d1(a), b + 1); }
  function d1(a) { return a + 1; }
  // espejo de popa
  const c0 = pos.length / 3; let cx = 0, cy = 0; for (let j = 0; j <= NY; j++) { cx += pos[j * 3]; cy += pos[j * 3 + 1]; } cx /= R; cy /= R;
  pos.push(cx, cy, 0); uv.push(cx / L + 0.5, cy / Dmax); for (let j = 0; j < NY; j++) idx.push(c0, j + 1, j);
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx); geo.computeVertexNormals();
  // cubierta con brusca (comba)
  const dp = [], du = [], di = []; const camber = o.camber ?? B * 0.012;
  for (let i = 0; i <= NX; i++) { const s = edgeS[i], p = edgeP[i]; const m = s.clone().add(p).multiplyScalar(0.5); m.y += camber * Math.min(1, Math.abs(s.z) / (B / 2) * 2);
    for (const q of [s, m, p]) { dp.push(q.x, q.y + 0.01, q.z); du.push(q.x / 3, q.z / 3); } }
  for (let i = 0; i < NX; i++) for (let k = 0; k < 2; k++) { const a = i * 3 + k, b = (i + 1) * 3 + k; di.push(a, b, a + 1, a + 1, b, b + 1); }
  const deck = new THREE.BufferGeometry(); deck.setAttribute('position', new THREE.Float32BufferAttribute(dp, 3)); deck.setAttribute('uv', new THREE.Float32BufferAttribute(du, 2)); deck.setIndex(di); deck.computeVertexNormals();
  const deckAt = (x) => { const u = Math.min(1, Math.max(0, x / L + 0.5)); return deckU(u) + camber; };
  const halfAt = (x) => half(Math.min(1, Math.max(0, x / L + 0.5))) * B / 2;
  return { geo, deck, deckAt, halfAt, edgeS, edgeP, Dmax, deckU, L, B, D, o };
}
// piel del casco: obra viva roja, línea de flotación, planchas, portillos, escobenes y ancla
function hullSkin(H, s) {
  const W = 2048, HH = 512; const [c, g] = canvas2d(W, HH); const Y = (y) => (1 - y / H.Dmax) * HH, X = (u) => u * W;
  g.fillStyle = s.top; g.fillRect(0, 0, W, HH);
  g.fillStyle = s.bottom; g.fillRect(0, Y(s.draft - 0.05), W, HH);
  g.fillStyle = s.boot || '#1b1c1f'; g.fillRect(0, Y(s.draft + 0.45), W, Y(s.draft - 0.05) - Y(s.draft + 0.45));
  if (s.bootLine) { g.fillStyle = s.bootLine; g.fillRect(0, Y(s.draft + 0.5), W, 3); }
  // planchas: tracas horizontales y juntas verticales
  g.strokeStyle = 'rgba(0,0,0,0.10)'; g.lineWidth = 1.5;
  for (let y = 0.9; y < H.Dmax; y += 1.15) { g.beginPath(); g.moveTo(0, Y(y)); g.lineTo(W, Y(y)); g.stroke(); }
  for (let k = 0; k < 64; k++) { const x = X(k / 64); g.beginPath(); g.moveTo(x, 0); g.lineTo(x, HH); g.stroke(); }
  // franja/borda siguiendo el arrufo
  const along = (fn) => { g.beginPath(); for (let i = 0; i <= 200; i++) { const u = i / 200; const y = fn(u); i ? g.lineTo(X(u), Y(y)) : g.moveTo(X(u), Y(y)); } };
  if (s.stripe) { g.strokeStyle = s.stripe; g.lineWidth = 7; along((u) => H.deckU(u) - 0.45); g.stroke(); }
  // portillos con chorreones de óxido
  for (const row of s.ports || []) for (let i = 0; i < row.n; i++) {
    const u = row.from + (row.to - row.from) * i / Math.max(1, row.n - 1); const y = row.follow ? H.deckU(u) - row.y : row.y;
    const gr = g.createLinearGradient(0, Y(y), 0, Y(y) + 60); gr.addColorStop(0, 'rgba(120,64,30,0.22)'); gr.addColorStop(1, 'rgba(120,64,30,0)'); g.fillStyle = gr; g.fillRect(X(u) - 3, Y(y), 6, 60);
    g.fillStyle = '#c9b48a'; g.beginPath(); g.arc(X(u), Y(y), row.r || 6.5, 0, 7); g.fill(); g.fillStyle = '#1d2228'; g.beginPath(); g.arc(X(u), Y(y), (row.r || 6.5) - 2, 0, 7); g.fill();
  }
  // casamatas
  for (const cm of s.casemates || []) { g.fillStyle = 'rgba(0,0,0,0.18)'; g.fillRect(X(cm.u) - 22, Y(cm.y) - 12, 44, 26); g.fillStyle = '#2b3036'; g.fillRect(X(cm.u) - 14, Y(cm.y) - 7, 28, 16); }
  // escobén y ancla
  if (s.anchor) { const u = s.anchor, y = H.deckU(u) - 1.0; const ax = X(u), ay = Y(y);
    g.fillStyle = 'rgba(110,55,25,0.3)'; g.fillRect(ax - 5, ay, 10, 110); g.fillStyle = '#121315'; g.beginPath(); g.ellipse(ax, ay, 12, 9, 0, 0, 7); g.fill();
    g.strokeStyle = '#121315'; g.lineWidth = 7; g.beginPath(); g.moveTo(ax, ay + 6); g.lineTo(ax, ay + 58); g.moveTo(ax - 22, ay + 46); g.quadraticCurveTo(ax, ay + 72, ax + 22, ay + 46); g.moveTo(ax - 12, ay + 16); g.lineTo(ax + 12, ay + 16); g.stroke(); }
  // suciedad general
  const r = rng(s.seed || 3); for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '0,0,0' : '255,255,255'},${r() * 0.04})`; g.fillRect(r() * W, r() * HH, 6 + r() * 30, 2 + r() * 6); }
  const t = tex(c); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; return t;
}
function deckCanvas(col = '#c49a66') {
  const [c, g] = canvas2d(512, 512); const r = rng(77); g.fillStyle = col; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 512; y += 16) { g.fillStyle = 'rgba(40,25,10,0.55)'; g.fillRect(0, y, 512, 1.6); for (let x = (y * 7) % 128; x < 512; x += 128 + r() * 60) g.fillRect(x, y, 1.6, 16); }
  for (let i = 0; i < 1500; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '60,40,20' : '255,240,210'},${r() * 0.08})`; g.fillRect(r() * 512, r() * 512, 8 + r() * 24, 2); }
  return c;
}
function addHull(g, H, skin, draft, deckCol) {
  const hull = sh(new THREE.Mesh(H.geo, std({ map: skin, roughness: 0.5, side: THREE.DoubleSide })));
  const deck = sh(new THREE.Mesh(H.deck, std({ map: tex(deckCanvas(deckCol)), roughness: 0.85 })));
  const grp = new THREE.Group(); grp.add(hull, deck); grp.position.y = -draft; g.add(grp); return grp;
}
// barandilla con candeleros siguiendo el borde de la cubierta
function railing(pts, h, col, step = 1.4, r = 0.05) {
  const geos = []; const tops = pts.map((p) => p.clone().add(V3(0, h, 0))); const mids = pts.map((p) => p.clone().add(V3(0, h * 0.5, 0)));
  for (let i = 0; i < pts.length - 1; i++) { geos.push(gSeg(tops[i], tops[i + 1], r, 5)); geos.push(gSeg(mids[i], mids[i + 1], r * 0.7, 4)); }
  let acc = 0; for (let i = 0; i < pts.length - 1; i++) { const len = pts[i].distanceTo(pts[i + 1]); acc += len; if (acc >= step) { acc = 0; geos.push(gSeg(pts[i], tops[i], r * 0.8, 4)); } }
  return mergeMesh(geos, std({ color: col, roughness: 0.6 }), true);
}
const edgeRange = (H, side, x0, x1, inset = 0.15, drop = 0) => (side > 0 ? H.edgeS : H.edgeP).filter((p) => p.x >= x0 && p.x <= x1).map((p) => V3(p.x, p.y - drop, p.z - Math.sign(p.z) * inset));
const ropeMat = () => std({ color: '#2a2622', roughness: 0.9 });

// palo inclinado (lanzamiento hacia popa): devuelve geometrías y un punto a cualquier altura
function mastGeos(x, y0, h, rake, opts = {}) {
  const P = (s) => V3(x - Math.sin(rake) * s, y0 + Math.cos(rake) * s, 0);
  const geos = [gSeg(P(0), P(h * 0.62), opts.r || 0.3, 10, (opts.r || 0.3) * 0.8), gSeg(P(h * 0.58), P(h * 0.88), (opts.r || 0.3) * 0.55, 8, (opts.r || 0.3) * 0.42), gSeg(P(h * 0.86), P(h), (opts.r || 0.3) * 0.35, 6, (opts.r || 0.3) * 0.2)];
  { const t = new THREE.CylinderGeometry(1.1, 0.9, 0.22, 12); const p = P(h * 0.6); t.translate(p.x, p.y, p.z); geos.push(t); }
  for (const [f, w] of opts.yards || []) { const p = P(h * f); geos.push(gSeg(p.clone().add(V3(0, 0, -w / 2)), p.clone().add(V3(0, 0, w / 2)), 0.11, 6, 0.11)); }
  if (opts.gaff) { const p = P(h * 0.5); geos.push(gSeg(p, p.clone().add(V3(-opts.gaff, opts.gaff * 0.35, 0)), 0.1, 6)); const q = P(h * 0.12); geos.push(gSeg(q, q.clone().add(V3(-opts.gaff * 1.2, 0.3, 0)), 0.11, 6)); }
  return { geos, P };
}
function funnelGroup(rx, rz, h, col, topCol, rake = 0.06) {
  const g = new THREE.Group(); const m = std({ color: col, roughness: 0.55 });
  const body = new THREE.CylinderGeometry(1, 1.03, h, 24); body.scale(rx, 1, rz); body.translate(0, h / 2, 0);
  const band = new THREE.CylinderGeometry(1.015, 1.015, h * 0.16, 24); band.scale(rx, 1, rz); band.translate(0, h * 0.92, 0);
  const lip = new THREE.CylinderGeometry(1.06, 1.06, 0.25, 24); lip.scale(rx, 1, rz); lip.translate(0, h, 0);
  const pipe = gCyl(0.16, 0.16, h * 1.06, rx * 0.95 + 0.25, h * 0.53, 0, 8); const pipe2 = gCyl(0.12, 0.12, h * 0.95, -rx * 0.95 - 0.2, h * 0.48, 0, 8);
  g.add(sh(new THREE.Mesh(body, m)), sh(new THREE.Mesh(band, std({ color: topCol, roughness: 0.6 }))), sh(new THREE.Mesh(lip, std({ color: topCol, roughness: 0.6 }))), mergeMesh([pipe, pipe2], m));
  const inner = new THREE.Mesh(new THREE.CircleGeometry(0.92, 20), new THREE.MeshBasicMaterial({ color: '#0c0c0c' })); inner.scale.set(rx, rz, 1); inner.rotation.x = -Math.PI / 2; inner.position.y = h - 0.05; g.add(inner);
  g.rotation.z = rake; g.userData.top = V3(-Math.sin(rake) * h, Math.cos(rake) * h, 0); return g;
}
// ventilador de manguera (cowl) con boca roja
function cowl(r, h, col = '#d9bd83') {
  const g = new THREE.Group(); const m = std({ color: col, roughness: 0.55 }); const R = r * 1.5;
  const bend = new THREE.TorusGeometry(R, r, 8, 10, Math.PI / 2); bend.rotateZ(Math.PI / 2); bend.translate(R, h, 0);
  const mouth = new THREE.CylinderGeometry(r * 1.7, r * 1.05, r * 1.3, 14, 1, true); mouth.rotateZ(-Math.PI / 2); mouth.translate(R + r * 0.6, h + R, 0);
  g.add(mergeMesh([gCyl(r, r * 1.1, h, 0, h / 2, 0, 12), bend, mouth], m));
  const inner = new THREE.Mesh(new THREE.CircleGeometry(r * 1.6, 14), new THREE.MeshStandardMaterial({ color: '#b3261e', roughness: 0.7 })); inner.rotation.y = Math.PI / 2; inner.position.set(R + r * 1.2, h + R, 0); g.add(inner);
  return g;
}
// bote salvavidas con su lona y pescantes
function lifeboat(L = 6, col = '#f6f3ea', cover = '#d8ccae') {
  const H = loftHull({ L, B: L * 0.3, D: L * 0.15, n: 2.6, bowLen: 0.42, sternLen: 0.4, sternW: 0.08, sheerF: 0.18, sheerA: 0.18, NX: 20, NY: 10 });
  const g = new THREE.Group(); g.add(sh(new THREE.Mesh(H.geo, std({ color: col, roughness: 0.5 })))); const cv = sh(new THREE.Mesh(H.deck, std({ color: cover, roughness: 0.95 }))); cv.position.y = 0.04; g.add(cv);
  return g;
}
function davitGeos(x, yDeck, z, side, top) {
  const a = V3(x, yDeck, z), b = V3(x, top, z), c = V3(x, top + 0.25, z + side * 1.1);
  return [gSeg(a, b, 0.11, 6), gSeg(b, c, 0.09, 6)];
}
function windowStrip(len, hgt, base, n, win = '#253038', round = false) {
  const [c, g] = canvas2d(1024, 128); g.fillStyle = base; g.fillRect(0, 0, 1024, 128); g.fillStyle = 'rgba(0,0,0,0.12)'; g.fillRect(0, 118, 1024, 10);
  for (let k = 0; k < n; k++) { const x = (k + 0.5) * 1024 / n; g.fillStyle = win; if (round) { g.beginPath(); g.arc(x, 56, 22, 0, 7); g.fill(); g.strokeStyle = '#c9b48a'; g.lineWidth = 5; g.stroke(); } else { g.fillRect(x - 1024 / n * 0.3, 34, 1024 / n * 0.6, 50); g.fillStyle = 'rgba(255,255,255,0.3)'; g.fillRect(x - 1024 / n * 0.3, 34, 1024 / n * 0.6, 6); } }
  return tex(c);
}
function cabin(len, hgt, wid, base, n, opts = {}) {
  const t = windowStrip(len, hgt, base, n, opts.win, opts.round); const tz = windowStrip(wid, hgt, base, Math.max(1, Math.round(n * wid / len)), opts.win, opts.round);
  const side = std({ map: t, roughness: 0.6 }), end = std({ map: tz, roughness: 0.6 }), top = std({ color: opts.roof || '#b8a684', roughness: 0.85 });
  const m = sh(new THREE.Mesh(new THREE.BoxGeometry(len, hgt, wid), [end, end, top, top, side, side])); return m;
}

// ============ USS Dolphin ============
export function makeGunboat() {
  const g = new THREE.Group(); const L = 64, B = 10, D = 7.6, draft = 3.3;
  const H = loftHull({ L, B, D, sheerF: 1.5, sheerA: 0.45, bowLen: 0.26, sternLen: 0.13, sternW: 0.5, n: 4.6, rake: 5.5, counter: 3.2, cutup: 0.38, forefoot: 0.3, flare: 0.18 });
  addHull(g, H, hullSkin(H, { top: '#f6f3ea', bottom: '#8a2a1f', boot: '#1b1c1f', draft, stripe: '#c9a43a', anchor: 0.9, ports: [{ y: 1.6, from: 0.14, to: 0.84, n: 16, follow: true }] }), draft, '#c49a66');
  const dy = (x) => H.deckAt(x) - draft;
  const white = std({ color: '#f6f3ea', roughness: 0.6 }), buff = std({ color: '#d9bd83', roughness: 0.6 }), wood = std({ color: '#b48a52', roughness: 0.8 });
  // caseta central y cubierta de paseo (hurricane deck)
  const y0 = dy(0);
  const house = cabin(22, 2.5, 6.4, '#f6f3ea', 11); house.position.set(-1, y0 + 1.25, 0); g.add(house);
  g.add(mergeMesh([gBox(24, 0.18, 7.8, -1, y0 + 2.6, 0), gBox(5.2, 0.18, 11.6, 9.5, y0 + 5.2, 0)], white));
  const pil = cabin(4, 2.4, 4.6, '#f6f3ea', 3); pil.position.set(9.5, y0 + 3.9, 0); g.add(pil);
  g.add(railing([V3(-13, y0 + 2.7, 3.8), V3(11, y0 + 2.7, 3.8)], 0.9, '#f6f3ea')); g.add(railing([V3(-13, y0 + 2.7, -3.8), V3(11, y0 + 2.7, -3.8)], 0.9, '#f6f3ea'));
  g.add(railing([V3(7, y0 + 5.3, -5.7), V3(7, y0 + 5.3, 5.7)], 0.9, '#f6f3ea'));
  { const sl = new THREE.Group(); sl.add(mergeMesh([gCyl(0.5, 0.5, 0.9, 0, 0, 0, 14, 0, Math.PI / 2), gCyl(0.15, 0.25, 0.6, 0, -0.6, 0, 8)], std({ color: '#3b3f44', metalness: 0.4, roughness: 0.4 }))); sl.position.set(10, y0 + 6.1, 4.4); g.add(sl); }
  // chimenea ante con tope negro y ventiladores
  const f = funnelGroup(1.5, 1.05, 9.5, '#d9bd83', '#1d1d1f', 0.07); f.position.set(-2, y0 + 2.6, 0); g.add(f);
  for (const [x, z, ry] of [[-6, 2.2, 0], [-6, -2.2, 0], [2.5, 2.6, Math.PI], [2.5, -2.6, Math.PI]]) { const c = cowl(0.42, 2.2); c.position.set(x, y0 + 2.6, z); c.rotation.y = ry; g.add(c); }
  // palos con aparejo de bergantín, bauprés y jarcia
  const fm = mastGeos(17, dy(17), 25, 0.07, { yards: [[0.72, 11], [0.86, 8], [0.96, 5.5]] }); const mm = mastGeos(-12, dy(-12), 22, 0.08, { gaff: 7 });
  const stemTop = H.edgeS[H.edgeS.length - 1].clone().setZ(0).add(V3(0, -draft, 0)); const bsTip = stemTop.clone().add(V3(10, 2.4, 0));
  g.add(mergeMesh([...fm.geos, ...mm.geos, gSeg(stemTop.clone().add(V3(-2, -0.2, 0)), bsTip, 0.26, 8, 0.12), gSeg(bsTip, bsTip.clone().add(V3(5, 1.1, 0)), 0.11, 6)], buff));
  { const scroll = new THREE.Mesh(new THREE.TorusGeometry(0.45, 0.16, 8, 14), std({ color: '#d6ad3a', metalness: 0.5, roughness: 0.35 })); scroll.position.copy(stemTop).add(V3(0.2, -0.6, 0)); g.add(scroll); }
  const ropes = []; const hw = (x) => H.halfAt(x) + 0.05;
  for (const [mx, P, top] of [[17, fm.P, 25 * 0.6], [-12, mm.P, 22 * 0.6]]) for (const s of [-1, 1]) for (const dx of [-3, -1.8, -0.6]) ropes.push(gSeg(P(top), V3(mx + dx, dy(mx + dx) + 0.6, s * hw(mx + dx)), 0.035, 4));
  ropes.push(gSeg(fm.P(25 * 0.95), bsTip.clone().add(V3(4.5, 1, 0)), 0.035, 4), gSeg(fm.P(25 * 0.7), bsTip, 0.035, 4), gSeg(fm.P(25), mm.P(22 * 0.95), 0.035, 4));
  ropes.push(gSeg(bsTip.clone().add(V3(4.5, 1, 0)), stemTop.clone().add(V3(0, -2.2, 0)), 0.04, 4));
  g.add(mergeMesh(ropes, ropeMat(), true));
  // botes en pescantes
  for (const [x, s] of [[3, 1], [3, -1], [-8, 1], [-8, -1]]) { const b = lifeboat(5.6); b.position.set(x, dy(x) + 2.3, s * (H.halfAt(x) + 1.0)); g.add(b); g.add(mergeMesh([...davitGeos(x - 2.2, dy(x), s * (H.halfAt(x) - 0.1), s, dy(x) + 3.4), ...davitGeos(x + 2.2, dy(x), s * (H.halfAt(x) - 0.1), s, dy(x) + 3.4)], buff)); }
  // cañones de 4" de proa y bandas (sin nada alrededor del almirante en popa)
  for (const [x, z, ry] of [[24, 0, 0], [13.5, 3.4, 0.5], [13.5, -3.4, -0.5]]) { const gun = new THREE.Group(); gun.add(mergeMesh([gCyl(0.8, 1.0, 0.8, 0, 0.4, 0, 16), gBox(1.2, 1.0, 1.6, 0.3, 1.1, 0), gCyl(0.16, 0.24, 4, 2.2, 1.15, 0, 10, 0, Math.PI / 2)], std({ color: '#6c7176', metalness: 0.4, roughness: 0.45 }))); gun.position.set(x, dy(x), z); gun.rotation.y = ry; g.add(gun); }
  g.add(mergeMesh([gCyl(0.7, 0.8, 0.9, 27, dy(27) + 0.45, 0, 14), gCyl(0.35, 0.35, 0.5, 29.5, dy(29.5) + 0.25, 1.2, 10), gCyl(0.35, 0.35, 0.5, 29.5, dy(29.5) + 0.25, -1.2, 10)], std({ color: '#3b3f44', roughness: 0.5 })));
  // barandillas de borda
  for (const s of [-1, 1]) g.add(railing(edgeRange(H, s, -34, 33, 0.18, draft), 1.0, '#f6f3ea'));
  ink(g, 0.035);
  const flag = makeFlag('us', 4.2, 2.6, 7); flag.position.set(-L / 2 - 1, dy(-L / 2) , 0); g.add(flag);
  g.userData = { deckY: dy(-22), funnels: [f.position.clone().add(f.userData.top)], flag, L };
  return g;
}

// ============ acorazado clase Florida ============
let CAGE_T;
function cageMast(h) {
  if (!CAGE_T) { const [c, x] = canvas2d(256, 512); x.strokeStyle = '#fff'; x.lineWidth = 8; for (let i = -16; i < 32; i++) { x.beginPath(); x.moveTo(i * 22, 0); x.lineTo(i * 22 + 256, 512); x.stroke(); x.beginPath(); x.moveTo(i * 22 + 256, 0); x.lineTo(i * 22, 512); x.stroke(); } for (let y = 0; y < 512; y += 56) x.fillRect(0, y, 256, 7); CAGE_T = new THREE.CanvasTexture(c); CAGE_T.wrapS = CAGE_T.wrapT = THREE.RepeatWrapping; CAGE_T.repeat.set(2, 1); }
  const mat = new THREE.MeshStandardMaterial({ color: '#8f989e', alphaMap: CAGE_T, alphaTest: 0.4, side: THREE.DoubleSide, roughness: 0.6 });
  const pts = []; for (let i = 0; i <= 14; i++) { const u = i / 14; pts.push(new THREE.Vector2(2.3 - Math.sin(u * Math.PI) * 0.85 - u * 0.45, u * h)); }
  const g = new THREE.Group(); const m = new THREE.Mesh(new THREE.LatheGeometry(pts, 24), mat); m.castShadow = true; m.userData.noInk = true; g.add(m);
  const gray = std({ color: '#8f989e', roughness: 0.6 });
  // plataforma de reflectores y cofa de dirección de tiro
  g.add(mergeMesh([gCyl(3.4, 3.4, 0.25, 0, h * 0.72, 0, 24), gCyl(2.6, 2.4, 2.3, 0, h + 1.1, 0, 20), gCyl(3.0, 3.0, 0.3, 0, h + 2.4, 0, 20), gCyl(0.15, 0.15, 6, 0, h + 5, 0, 6)], gray));
  const band = new THREE.Mesh(new THREE.CylinderGeometry(2.62, 2.62, 0.7, 20, 1, true), new THREE.MeshStandardMaterial({ color: '#22272c', roughness: 0.4 })); band.position.y = h + 1.3; g.add(band);
  for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + Math.PI / 4; const s = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.8, 12), std({ color: '#3b3f44', metalness: 0.4, roughness: 0.4 })); s.rotation.z = Math.PI / 2; s.rotation.y = a; s.position.set(Math.cos(a) * 2.6, h * 0.72 + 0.6, Math.sin(a) * 2.6); g.add(s); }
  return g;
}
function turret(raised = 0) {
  const g = new THREE.Group(); const gray = std({ color: '#8f989e', roughness: 0.55 });
  const sp = new THREE.Shape(); sp.moveTo(-3.7, 0); sp.lineTo(3.3, 0); sp.lineTo(3.3, 1.0); sp.lineTo(2.1, 2.7); sp.lineTo(-3.7, 2.7); sp.closePath();
  const tg = new THREE.ExtrudeGeometry(sp, { depth: 6.8, bevelEnabled: true, bevelSize: 0.12, bevelThickness: 0.12, bevelSegments: 1 }); tg.translate(0, 0, -3.4);
  const geos = [tg, gCyl(3.5, 3.6, 1.2 + raised, 0, -(1.2 + raised) / 2 + 0.05, 0, 24), gCyl(0.3, 0.3, 7.8, -2.6, 2.95, 0, 10, Math.PI / 2), gBox(0.8, 0.7, 0.8, -2.6, 2.95, 3.9), gBox(0.8, 0.7, 0.8, -2.6, 2.95, -3.9), gBox(1.4, 0.5, 1.0, 0.4, 2.95, 1.8), gBox(1.4, 0.5, 1.0, 0.4, 2.95, -1.8)];
  g.add(mergeMesh(geos, gray));
  const guns = []; for (const s of [-1, 1]) { guns.push(gCyl(0.34, 0.5, 12, 9.0, 1.3, s * 1.5, 14, 0, -Math.PI / 2)); guns.push(gCyl(0.46, 0.46, 0.5, 14.8, 1.3, s * 1.5, 14, 0, -Math.PI / 2)); }
  g.add(mergeMesh(guns, std({ color: '#596168', roughness: 0.45, metalness: 0.3 })));
  g.add(mergeMesh([-1, 1].map((s) => gCyl(0.68, 0.68, 0.9, 3.3, 1.3, s * 1.5, 12, 0, -Math.PI / 2)), std({ color: '#d8ccae', roughness: 0.95 })));
  return g;
}
export function makeBattleship() {
  const g = new THREE.Group(); const L = 150, B = 26, D = 13.5, draft = 7.8;
  const H = loftHull({ L, B, D, sheerF: 3.2, sheerA: 0.6, bowLen: 0.2, sternLen: 0.12, sternW: 0.55, n: 6, ram: 2.4, counter: 3, cutup: 0.42, flare: 0.14, NX: 80 });
  const cas = []; for (const x of [-28, -18, -8, 2, 12, 22, 32]) cas.push({ u: x / L + 0.5, y: D - 3.4 });
  addHull(g, H, hullSkin(H, { top: '#9aa3a8', bottom: '#7a2a22', boot: '#24272b', draft, anchor: 0.93, casemates: cas, ports: [{ y: 1.6, from: 0.08, to: 0.3, n: 10, follow: true }, { y: 1.6, from: 0.72, to: 0.88, n: 8, follow: true }], seed: 5 }), draft, '#a7926e');
  const dy = (x) => H.deckAt(x) - draft; const gray = std({ color: '#8f989e', roughness: 0.6 }), dark = std({ color: '#596168', roughness: 0.45, metalness: 0.3 });
  // superestructura central con ventanas, puente y torre de mando
  const y0 = dy(10); const sup = cabin(36, 3.2, 17, '#8f989e', 15, { round: true, win: '#2a3036' }); sup.position.set(14, y0 + 1.6, 0); g.add(sup);
  g.add(mergeMesh([gBox(38, 0.3, 19, 14, y0 + 3.35, 0), gBox(9, 3, 12, 31, y0 + 5, 0), gBox(5, 0.3, 22, 31.5, y0 + 6.6, 0), gCyl(2.3, 2.5, 3.6, 36.5, y0 + 1.8, 0, 18), gCyl(2.5, 2.5, 0.3, 36.5, y0 + 3.7, 0, 18)], gray));
  const brW = cabin(6, 2.2, 9, '#8f989e', 5, { win: '#1f252b' }); brW.position.set(31.5, y0 + 7.9, 0); g.add(brW);
  // chimeneas ovaladas, ventiladores y grúas de botes
  const f1 = funnelGroup(2.6, 1.9, 14, '#8f989e', '#25282c', 0.0), f2 = funnelGroup(2.6, 1.9, 14, '#8f989e', '#25282c', 0.0); f1.position.set(19, y0 + 3.5, 0); f2.position.set(4, y0 + 3.5, 0); g.add(f1, f2);
  for (const [x, z] of [[24, 4], [24, -4], [10, 4.5], [10, -4.5], [-2, 4], [-2, -4]]) { const c = cowl(0.6, 3, '#8f989e'); c.position.set(x, y0 + 3.5, z); c.rotation.y = x > 15 ? 0 : Math.PI; g.add(c); }
  const cranes = []; for (const s of [-1, 1]) { const b = V3(11.5, y0 + 3.5, s * 6); const top = V3(11.5, y0 + 13, s * 6); cranes.push(gSeg(b, top, 0.4, 10), gSeg(top.clone().add(V3(0, -1, 0)), V3(11.5, y0 + 10.5, s * 15), 0.25, 8), gSeg(top, V3(11.5, y0 + 10.5, s * 15), 0.06, 4)); }
  g.add(mergeMesh(cranes, gray));
  for (const [x, z] of [[8, 4.5], [8, -4.5], [15, 4.5], [15, -4.5], [0, 0]]) { const b = lifeboat(x ? 7.5 : 9, '#f2efe6'); b.position.set(x, y0 + 4.1, z); g.add(b); }
  // mástiles de jaula
  const cm1 = cageMast(30); cm1.position.set(27, y0 + 3.5, 0); const cm2 = cageMast(27); cm2.position.set(-32, dy(-32), 0); g.add(cm1, cm2);
  g.add(mergeMesh([gBox(6, 2.4, 9, -32, dy(-32) + 1.2, 0), gBox(7, 0.25, 12, -32, dy(-32) + 2.5, 0)], gray));
  // cinco torres dobles: A y B a proa (B sobreelevada), Q al centro, X (sobreelevada) e Y a popa
  for (const [x, raised, rot] of [[53, 0, 0], [41, 2.8, 0], [-12, 0, Math.PI], [-44, 2.8, Math.PI], [-57, 0, Math.PI]]) { const t = turret(raised); t.position.set(x, dy(x) + raised + 0.05, 0); t.rotation.y = rot; g.add(t); }
  // cañones de 5" en casamatas
  const sec = []; for (const x of cas.map((c) => (c.u - 0.5) * L)) for (const s of [-1, 1]) { const z = s * (H.halfAt(x) - 0.3), y = D - 3.4 - draft; const gg = new THREE.CylinderGeometry(0.16, 0.22, 3.2, 8); gg.rotateX(Math.PI / 2); gg.translate(x, y, z + s * 1.5); sec.push(gg); }
  g.add(mergeMesh(sec, dark));
  for (const s of [-1, 1]) g.add(railing(edgeRange(H, s, -72, 70, 0.2, draft), 1.0, '#8f989e', 1.8));
  // jarcia de antenas entre mástiles
  g.add(mergeMesh([gSeg(V3(27, y0 + 39, 0), V3(-32, dy(-32) + 35, 0), 0.04, 4), gSeg(V3(27, y0 + 39, 0), V3(L / 2 + 1, dy(70) + 2, 0), 0.04, 4), gSeg(V3(-32, dy(-32) + 35, 0), V3(-L / 2 + 1, dy(-72) + 2, 0), 0.04, 4)], ropeMat(), true));
  ink(g, 0.05);
  const flag = makeFlag('us', 5, 3, 8); flag.position.set(-L / 2 - 1.5, dy(-L / 2), 0); g.add(flag);
  const deckY = dy(0);
  g.userData = { deckY, funnels: [f1.position.clone().add(f1.userData.top), f2.position.clone().add(f2.userData.top)], flag, L };
  return g;
}

// ============ vapor Ypiranga (HAPAG) ============
function crateCanvas() { const [c, g] = canvas2d(256, 256); g.fillStyle = '#b48a52'; g.fillRect(0, 0, 256, 256); for (let y = 0; y < 256; y += 42) { g.fillStyle = 'rgba(60,35,10,0.35)'; g.fillRect(0, y, 256, 3); } g.strokeStyle = '#6b4a24'; g.lineWidth = 14; g.strokeRect(7, 7, 242, 242); g.beginPath(); g.moveTo(7, 7); g.lineTo(249, 249); g.stroke(); g.fillStyle = '#1c1a16'; g.font = '900 54px Montserrat, sans-serif'; g.textAlign = 'center'; g.fillText('ARMAS', 128, 150); return c; }
export function makeSteamer() {
  const g = new THREE.Group(); const L = 110, B = 15, D = 10, draft = 5;
  const H = loftHull({ L, B, D, sheerF: 2.6, sheerA: 1.6, bowLen: 0.2, sternLen: 0.13, sternW: 0.5, n: 5, rake: 1.6, counter: 4.2, cutup: 0.42, flare: 0.1, NX: 72 });
  addHull(g, H, hullSkin(H, { top: '#17181b', bottom: '#9c2b20', boot: '#9c2b20', bootLine: '#f2efe6', draft, stripe: '#d9c38a', anchor: 0.92, ports: [{ y: 2.2, from: 0.38, to: 0.62, n: 12, follow: true, r: 6 }], seed: 9 }), draft, '#b48a58');
  const dy = (x) => H.deckAt(x) - draft; const white = std({ color: '#f2efe6', roughness: 0.6 }), buff = std({ color: '#d9b979', roughness: 0.6 });
  // castillo y toldilla (cubiertas elevadas en proa y popa) pintados de negro como el casco
  // superestructura central blanca de dos niveles, puente y botes
  const y0 = dy(0); const t1 = cabin(32, 2.8, 12.6, '#f2efe6', 14); t1.position.set(0, y0 + 1.4, 0); g.add(t1);
  g.add(mergeMesh([gBox(33, 0.2, 13.6, 0, y0 + 2.9, 0)], white));
  const t2 = cabin(22, 2.5, 9.6, '#f2efe6', 10); t2.position.set(1, y0 + 4.2, 0); g.add(t2);
  g.add(mergeMesh([gBox(23, 0.2, 10.4, 1, y0 + 5.55, 0), gBox(4, 0.2, 15, 13.5, y0 + 5.55, 0)], white));
  const wh = cabin(4, 2.3, 6, '#f2efe6', 4); wh.position.set(13, y0 + 6.8, 0); g.add(wh);
  g.add(railing([V3(-15.5, y0 + 3, 6.6), V3(15.5, y0 + 3, 6.6)], 0.9, '#f2efe6')); g.add(railing([V3(-15.5, y0 + 3, -6.6), V3(15.5, y0 + 3, -6.6)], 0.9, '#f2efe6'));
  for (const [x, s] of [[-7, 1], [-7, -1], [5, 1], [5, -1]]) { const b = lifeboat(6.2); b.position.set(x, y0 + 6.4, s * 5.6); g.add(b); g.add(mergeMesh([...davitGeos(x - 2.4, y0 + 5.6, s * 4.9, s, y0 + 7.6), ...davitGeos(x + 2.4, y0 + 5.6, s * 4.9, s, y0 + 7.6)], white)); }
  const f = funnelGroup(2.5, 1.9, 11, '#d9b979', '#111111', 0.08); f.position.set(-2, y0 + 5.6, 0); g.add(f);
  for (const [x, z] of [[-9, 3], [-9, -3], [6, 3.2], [6, -3.2]]) { const c = cowl(0.5, 2.4, '#d9b979'); c.position.set(x, y0 + 5.6, z); c.rotation.y = x < 0 ? Math.PI : 0; g.add(c); }
  // palos con cofa y plumas de carga sobre las bodegas
  const fm = mastGeos(34, dy(34), 27, 0.05, { r: 0.36 }), mm = mastGeos(-36, dy(-36), 25, 0.05, { r: 0.34 });
  const booms = []; for (const [mx, dir] of [[34, 1], [-36, -1]]) for (const s of [-1, 1]) booms.push(gSeg(V3(mx, dy(mx) + 1.2, s * 0.5), V3(mx - dir * 13, dy(mx) + 8, s * 1.6), 0.18, 6, 0.12));
  for (const mx of [24, -24]) for (const s of [-1, 1]) booms.push(gSeg(V3(mx, dy(mx), s * 4.5), V3(mx, dy(mx) + 9, s * 4.5), 0.22, 8));
  g.add(mergeMesh([...fm.geos, ...mm.geos, ...booms], buff));
  { const nest = new THREE.Mesh(new THREE.CylinderGeometry(0.8, 0.7, 1.1, 12, 1, true), std({ color: '#17181b', side: THREE.DoubleSide })); nest.position.copy(fm.P(17)); g.add(nest); }
  const ropes = []; for (const [mx, P, h] of [[34, fm.P, 27], [-36, mm.P, 25]]) for (const s of [-1, 1]) for (const dx of [-2.5, -1, 0.5]) ropes.push(gSeg(P(h * 0.62), V3(mx + dx, dy(mx + dx) + 0.6, s * (H.halfAt(mx + dx) - 0.1)), 0.035, 4));
  ropes.push(gSeg(fm.P(27), V3(L / 2 + 1.5, dy(55) + 0.8, 0), 0.04, 4), gSeg(fm.P(27), mm.P(25), 0.04, 4), gSeg(mm.P(25), V3(-L / 2 - 3, dy(-55) + 0.8, 0), 0.04, 4));
  g.add(mergeMesh(ropes, ropeMat(), true));
  // escotillas y cajas de armas en las cubiertas de pozo
  g.add(mergeMesh([gBox(9, 0.6, 6, 24, dy(24) + 0.3, 0), gBox(9, 0.6, 6, -26, dy(-26) + 0.3, 0)], std({ color: '#3b3226', roughness: 0.9 })));
  const crate = std({ map: tex(crateCanvas()) }); const r = rng(9);
  for (let i = 0; i < 26; i++) { const m = sh(new THREE.Mesh(new THREE.BoxGeometry(2.4, 2.4, 2.4), crate)); const fwd = i < 14; const k = fwd ? i : i - 14; const x = (fwd ? 24 : -26) + (k % 4) * 2.6 - 4;
    m.position.set(x, dy(x) + 1.8 + Math.floor(k / 8) * 2.4, ((Math.floor(k / 4) % 2) ? 1.4 : -1.4) + (r() - 0.5) * 0.3); m.rotation.y = (r() - 0.5) * 0.2; g.add(m); }
  for (const s of [-1, 1]) g.add(railing(edgeRange(H, s, -54, 56, 0.18, draft), 1.0, '#f2efe6'));
  ink(g, 0.04);
  const flag = makeFlag('de', 4.5, 2.7, 7); flag.position.set(-L / 2 - 2, dy(-L / 2), 0); g.add(flag);
  g.userData = { deckY: dy(0), funnels: [f.position.clone().add(f.userData.top)], flag, L };
  return g;
}

// ============ bote ballenero / lancha de desembarco ============
export function makeBoat(color = '#f4f1e8', L = 8.5) {
  const g = new THREE.Group(); const B = 2.3, D = 1.25, draft = 0.45;
  const H = loftHull({ L, B, D, n: 2.8, bowLen: 0.38, sternLen: 0.32, sternW: 0.5, sheerF: 0.3, sheerA: 0.18, NX: 28, NY: 12, camber: 0 });
  const hull = sh(new THREE.Mesh(H.geo, std({ color, roughness: 0.5, side: THREE.DoubleSide }))); hull.position.y = -draft; g.add(hull);
  const wood = std({ color: '#9a6c3e', roughness: 0.8 });
  const geos = [gBox(L * 0.72, 0.08, B * 0.55, 0, 0.55 - draft, 0)];
  for (let i = -2; i <= 2; i++) geos.push(gBox(0.35, 0.1, B - 0.25, i * 1.3, D - draft - 0.35, 0));
  for (const s of [-1, 1]) { const pts = (s > 0 ? H.edgeS : H.edgeP).map((p) => V3(p.x, p.y - draft + 0.03, p.z)); for (let i = 0; i < pts.length - 1; i++) geos.push(gSeg(pts[i], pts[i + 1], 0.07, 5)); }
  g.add(mergeMesh(geos, wood));
  const oars = new THREE.Group();
  for (let i = -1; i <= 1; i++) for (const s of [-1, 1]) { const o = new THREE.Group(); const sh2 = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 4.2, 6), wood); sh2.rotation.x = Math.PI / 2; o.add(sh2); const bl = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.05, 0.9), wood); bl.position.z = 2.2; o.add(bl); o.position.set(i * 1.3, D - draft - 0.1, s * (B / 2)); o.userData.side = s; if (s < 0) o.rotation.y = Math.PI; oars.add(o); }
  g.add(oars); ink(g, 0.018);
  g.userData = { deckY: D - draft - 0.3, oars, L };
  g.userData.row = (t, amt = 1) => oars.children.forEach((o) => { const p = t * 5; o.rotation.z = Math.sin(p) * 0.35 * amt * o.userData.side; o.rotation.x = (Math.cos(p) * 0.25 - 0.25) * amt * o.userData.side; });
  return g;
}

// ============ fachadas porfirianas ============
const PX = 40; // píxeles de textura por unidad
function plaster(g, w, h, base, seed) {
  const r = rng(seed); g.fillStyle = base; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 40; i++) { const x = r() * w, y = r() * h, s = 30 + r() * 140; const gr = g.createRadialGradient(x, y, 0, x, y, s); gr.addColorStop(0, `rgba(${r() < 0.5 ? '255,252,240' : '90,70,50'},0.09)`); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); }
  for (let i = 0; i < 26; i++) { const x = r() * w, len = h * (0.1 + r() * 0.3); const gr = g.createLinearGradient(0, 0, 0, len); gr.addColorStop(0, 'rgba(60,50,40,0.16)'); gr.addColorStop(1, 'rgba(60,50,40,0)'); g.fillStyle = gr; g.fillRect(x, 0, 3 + r() * 10, len); }
  const gr = g.createLinearGradient(0, h - 1.6 * PX, 0, h); gr.addColorStop(0, 'rgba(70,55,40,0)'); gr.addColorStop(1, 'rgba(70,55,40,0.28)'); g.fillStyle = gr; g.fillRect(0, h - 1.6 * PX, w, 1.6 * PX);
}
function opening(g, x, y, w, h, shutter, door, r) {
  // y = borde inferior en px (coordenada canvas), crece hacia abajo
  const top = y - h; g.fillStyle = '#1f1b18'; g.beginPath(); g.moveTo(x, y); g.lineTo(x, top + w * 0.18); g.quadraticCurveTo(x + w / 2, top - w * 0.12, x + w, top + w * 0.18); g.lineTo(x + w, y); g.fill();
  const open = r() * 0.55; const lw = w / 2 * (1 - open);
  for (const [lx, dir] of [[x, 1], [x + w - lw, -1]]) {
    g.fillStyle = shutter; g.fillRect(lx + 2, top + w * 0.2, lw - 3, h - w * 0.2 - 2);
    g.strokeStyle = 'rgba(0,0,0,0.35)'; g.lineWidth = 1.6; for (let yy = top + w * 0.28; yy < y - 4; yy += 6) { g.beginPath(); g.moveTo(lx + 4, yy); g.lineTo(lx + lw - 4, yy); g.stroke(); }
    g.strokeStyle = 'rgba(0,0,0,0.5)'; g.lineWidth = 2; g.strokeRect(lx + 2, top + w * 0.2, lw - 3, h - w * 0.2 - 2);
  }
  if (door) { g.fillStyle = 'rgba(255,240,200,0.25)'; g.fillRect(x + 2, top + 2, w - 4, w * 0.16); }
  const gr = g.createLinearGradient(0, y, 0, y + 50); gr.addColorStop(0, 'rgba(60,50,40,0.2)'); gr.addColorStop(1, 'rgba(60,50,40,0)'); g.fillStyle = gr; g.fillRect(x + 4, y, w - 8, 50);
}
function ironCanvas() { const [c, g] = canvas2d(256, 64); g.fillStyle = '#fff'; g.fillRect(0, 0, 256, 6); g.fillRect(0, 58, 256, 6); g.fillRect(0, 30, 256, 3); for (let x = 4; x < 256; x += 14) g.fillRect(x, 0, 3, 64); g.lineWidth = 3; g.strokeStyle = '#fff'; for (let x = 11; x < 256; x += 28) { g.beginPath(); g.arc(x, 17, 7, 0, 7); g.stroke(); g.beginPath(); g.arc(x + 14, 46, 7, 0, 7); g.stroke(); } return c; }
function balusterCanvas() { const [c, g] = canvas2d(256, 64); g.fillStyle = '#fff'; for (let x = 8; x < 256; x += 21) { g.beginPath(); g.moveTo(x, 64); g.lineTo(x + 10, 64); g.lineTo(x + 9, 52); g.quadraticCurveTo(x + 16, 34, x + 8, 16); g.lineTo(x + 9, 0); g.lineTo(x + 1, 0); g.lineTo(x + 2, 16); g.quadraticCurveTo(x - 6, 34, x + 1, 52); g.closePath(); g.fill(); } return c; }
let IRON, BALU;
const ironMat = () => { if (!IRON) { const t = new THREE.CanvasTexture(ironCanvas()); t.wrapS = THREE.RepeatWrapping; IRON = t; } return IRON; };
const baluMat = () => { if (!BALU) { const t = new THREE.CanvasTexture(balusterCanvas()); t.wrapS = THREE.RepeatWrapping; BALU = t; } return BALU; };
function alphaPlane(w, h, x, y, z, ry, map, rep) { const p = new THREE.PlaneGeometry(w, h); const uv = p.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setX(i, uv.getX(i) * rep); if (ry) p.rotateY(ry); p.translate(x, y, z); return p; }

// fachada: lienzo pintado con vanos + molduras 3D alineadas con cada vano
export function makeBuilding(w, h, d, base, opts = {}) {
  const g = new THREE.Group(); const r = rng((opts.seed || 1) * 13 + 7);
  const floors = opts.floors || 2; const portal = !!opts.portal; const gh = opts.groundH || h / floors; const frieze = opts.frieze || 0;
  const uh = floors > 1 ? (h - gh - frieze) / (floors - 1) : 0;
  const floorY = (f) => (f === 0 ? 0 : gh + frieze + (f - 1) * uh), floorH = (f) => (f === 0 ? gh : uh);
  const bays = Math.max(2, Math.round(w / (opts.bay || 4.4))); const bw = w / bays; const ow = Math.min(1.7, bw * 0.42);
  const trimCol = opts.trim || '#f4efe2', shutter = opts.shutter || '#2f6f6a';
  // lienzos: frente (con vanos), costados (vanos más espaciados)
  function paint(wu, nb, isFront) {
    const W = Math.min(2048, Math.round(wu * PX)), Hh = Math.min(1024, Math.round(h * PX)); const sx = W / wu, sy = Hh / h; const [c, x] = canvas2d(W, Hh);
    plaster(x, W, Hh, base, (opts.seed || 1) + (isFront ? 0 : 50));
    x.fillStyle = 'rgba(0,0,0,0.12)'; x.fillRect(0, Hh - 0.7 * sy, W, 0.7 * sy);
    for (let f = 0; f < floors; f++) for (let b = 0; b < nb; b++) {
      if (f === 0 && portal && isFront) continue;
      const cx = (b + 0.5) * wu / nb, ww = Math.min(1.7, wu / nb * 0.42); const fy = floorY(f), fh = floorH(f);
      const door = f === 0; const y0 = door ? fy : fy + fh * 0.1, oh = door ? fh * 0.72 : fh * 0.66;
      opening(x, (cx - ww / 2) * sx, Hh - y0 * sy, ww * sx, oh * sy, shutter, door, r);
    }
    if (isFront && portal) { // muro de fondo del portal: puertas en penumbra
      const [c2, x2] = canvas2d(W, Math.round(gh * PX)); plaster(x2, W, c2.height, base, 99); x2.fillStyle = 'rgba(0,0,0,0.25)'; x2.fillRect(0, 0, W, c2.height);
      for (let b = 0; b < nb; b++) opening(x2, ((b + 0.5) * wu / nb - 0.8) * sx, c2.height, 1.6 * sx, gh * 0.75 * sy, shutter, true, r);
      g.userData.backCanvas = c2;
    }
    return c;
  }
  const front = std({ map: tex(paint(w, bays, true)), roughness: 0.85 });
  const sb = Math.max(1, Math.round(d / 6)); const side = std({ map: tex(paint(d, sb, false)), roughness: 0.85 });
  const roof = std({ color: opts.roof || '#cdbf9f', roughness: 0.95 }); const trim = std({ color: trimCol, roughness: 0.7 });
  if (portal) {
    const depth = 3.2; const up = sh(new THREE.Mesh(new THREE.BoxGeometry(w, h - gh, d), [side, side, roof, roof, front, side]));
    // reasignar UV vertical del frente para que el lienzo (altura h) cuadre con la parte alta
    const uv = up.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setY(i, (gh + uv.getY(i) * (h - gh)) / h);
    up.position.y = gh + (h - gh) / 2; g.add(up);
    const backMat = std({ map: tex(g.userData.backCanvas), roughness: 0.9 });
    const low = sh(new THREE.Mesh(new THREE.BoxGeometry(w, gh, d - depth), [side, side, roof, roof, backMat, side])); low.position.set(0, gh / 2, -depth / 2); g.add(low);
    // arquería
    const s = new THREE.Shape(); s.moveTo(-w / 2, 0); s.lineTo(w / 2, 0); s.lineTo(w / 2, gh); s.lineTo(-w / 2, gh); s.closePath();
    const aw = bw * 0.7, ah = gh * 0.86; for (let b = 0; b < bays; b++) { const cx = -w / 2 + (b + 0.5) * bw; const hp = new THREE.Path(); hp.moveTo(cx - aw / 2, 0); hp.lineTo(cx + aw / 2, 0); hp.lineTo(cx + aw / 2, ah - aw / 2); hp.absarc(cx, ah - aw / 2, aw / 2, 0, Math.PI, false); hp.lineTo(cx - aw / 2, 0); s.holes.push(hp); }
    const arc = new THREE.ExtrudeGeometry(s, { depth: 0.7, bevelEnabled: false, curveSegments: 10 }); arc.translate(0, 0, d / 2 - 0.7);
    const arcade = sh(new THREE.Mesh(arc, std({ color: base, roughness: 0.85 }))); g.add(arcade);
    const floor = sh(new THREE.Mesh(new THREE.BoxGeometry(w, 0.12, depth), std({ map: tex(pavingCanvas(), w / 6, 0.6), roughness: 0.9 }))); floor.position.set(0, 0.06, d / 2 - depth / 2); g.add(floor);
  } else {
    const b = sh(new THREE.Mesh(new THREE.BoxGeometry(w, h, d), [side, side, roof, roof, front, side])); b.position.y = h / 2; g.add(b);
  }
  // molduras: pilastras, impostas, cornisa escalonada, marcos y frontones
  const T = []; const zf = d / 2;
  for (const s of [-1, 1]) T.push(gBox(0.8, h, 0.3, s * (w / 2 - 0.4), h / 2, zf + 0.12));
  if (opts.pilasters) for (let b = 1; b < bays; b++) T.push(gBox(0.45, h - gh, 0.2, -w / 2 + b * bw, gh + (h - gh) / 2, zf + 0.08));
  for (let f = 1; f < floors; f++) T.push(gBox(w + 0.3, 0.32, d + 0.3, 0, floorY(f) - (f === 1 ? frieze : 0) + 0.02, 0));
  if (frieze) T.push(gBox(w + 0.3, 0.26, d + 0.3, 0, gh + frieze, 0));
  T.push(gBox(w + 0.5, 0.28, d + 0.5, 0, h + 0.14, 0), gBox(w + 1.0, 0.32, d + 1.0, 0, h + 0.44, 0), gBox(w + 0.7, 0.2, d + 0.7, 0, h + 0.7, 0));
  T.push(gBox(w + 0.5, 0.5, d + 0.5, 0, 0.25, 0));
  const balc = [], rails = [];
  for (let f = 0; f < floors; f++) for (let b = 0; b < bays; b++) {
    if (f === 0 && portal) continue; const cx = -w / 2 + (b + 0.5) * bw; const fy = floorY(f), fh = floorH(f);
    const door = f === 0; const y0 = door ? fy : fy + fh * 0.1, oh = door ? fh * 0.72 : fh * 0.66, top = y0 + oh;
    T.push(gBox(0.2, oh, 0.16, cx - ow / 2 - 0.1, y0 + oh / 2, zf + 0.08), gBox(0.2, oh, 0.16, cx + ow / 2 + 0.1, y0 + oh / 2, zf + 0.08));
    T.push(gBox(ow + 0.7, 0.24, 0.3, cx, top + 0.12, zf + 0.15));
    if (opts.pediment && f > 0 && (b + f) % 2 === 0) { const tri = new THREE.Shape(); tri.moveTo(-ow / 2 - 0.45, 0); tri.lineTo(ow / 2 + 0.45, 0); tri.lineTo(0, 0.6); tri.closePath(); const pg = new THREE.ExtrudeGeometry(tri, { depth: 0.3, bevelEnabled: false }); pg.translate(cx, top + 0.24, zf); T.push(pg); }
    else if (f > 0) { const seg = new THREE.Shape(); seg.moveTo(-ow / 2 - 0.4, 0); seg.lineTo(ow / 2 + 0.4, 0); seg.quadraticCurveTo(0, 0.5, -ow / 2 - 0.4, 0); const pg = new THREE.ExtrudeGeometry(seg, { depth: 0.28, bevelEnabled: false, curveSegments: 8 }); pg.translate(cx, top + 0.24, zf); T.push(pg); }
    if (f > 0 && opts.balcony !== false) {
      const bwid = ow + 1.1, bd = 0.8; balc.push(gBox(bwid, 0.14, bd, cx, y0 + 0.02, zf + bd / 2));
      for (const k of [-0.25, 0.25]) balc.push(gBox(0.16, 0.32, 0.5, cx + k * bwid, y0 - 0.2, zf + 0.25));
      rails.push(alphaPlane(bwid, 1.0, cx, y0 + 0.55, zf + bd, 0, null, bwid / 1.3), alphaPlane(bd, 1.0, cx - bwid / 2, y0 + 0.55, zf + bd / 2, Math.PI / 2, null, 0.6), alphaPlane(bd, 1.0, cx + bwid / 2, y0 + 0.55, zf + bd / 2, Math.PI / 2, null, 0.6));
    } else if (f > 0) T.push(gBox(ow + 0.5, 0.14, 0.32, cx, y0 - 0.06, zf + 0.16));
  }
  g.add(mergeMesh(T, trim));
  if (balc.length) g.add(mergeMesh(balc, std({ color: '#2b2622', roughness: 0.6 })));
  if (rails.length) g.add(mergeMesh(rails, new THREE.MeshStandardMaterial({ color: '#221e1b', alphaMap: ironMat(), alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.6 }), true));
  // pretil con balaustrada y remates
  const P = [], pb = []; const ph = 1.0, py = h + 0.8;
  const postsX = []; for (let b = 0; b <= bays; b++) postsX.push(-w / 2 + b * bw);
  for (const x of postsX) { P.push(gBox(0.5, ph + 0.2, 0.5, Math.max(-w / 2 + 0.25, Math.min(w / 2 - 0.25, x)), py + (ph + 0.2) / 2, zf - 0.1)); }
  P.push(gBox(w + 0.2, 0.18, 0.55, 0, py + ph + 0.1, zf - 0.1)); for (const s of [-1, 1]) P.push(gBox(0.5, 0.18, d, s * (w / 2 - 0.25), py + ph + 0.1, 0), gBox(0.4, ph, d, s * (w / 2 - 0.25), py + ph / 2, 0));
  P.push(gBox(w, 0.18, 0.4, 0, py + ph + 0.1, -d / 2 + 0.2), gBox(w, ph, 0.3, 0, py + ph / 2, -d / 2 + 0.2));
  for (let b = 0; b < bays; b++) pb.push(alphaPlane(bw - 0.5, ph, -w / 2 + (b + 0.5) * bw, py + ph / 2, zf - 0.1, 0, null, (bw - 0.5) / 1.6));
  const urns = []; for (const x of [postsX[0] + 0.25, postsX[postsX.length - 1] - 0.25, ...(bays >= 4 ? [postsX[Math.floor(bays / 2)]] : [])]) { const s = new THREE.SphereGeometry(0.32, 10, 8); s.translate(x, py + ph + 0.55, zf - 0.1); urns.push(s, gCyl(0.12, 0.2, 0.3, x, py + ph + 0.3, zf - 0.1, 8)); }
  g.add(mergeMesh([...P, ...urns], trim));
  g.add(mergeMesh(pb, new THREE.MeshStandardMaterial({ color: trimCol, alphaMap: baluMat(), alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.7 }), true));
  if (opts.tower) { const tw = opts.tower; const tg = new THREE.Group(); const tm = std({ map: tex(paint(tw, 1, false)), roughness: 0.85 });
    const t = sh(new THREE.Mesh(new THREE.BoxGeometry(tw, tw * 1.6, tw), [tm, tm, roof, roof, tm, tm])); t.position.y = tw * 0.8; tg.add(t);
    tg.add(mergeMesh([gBox(tw + 0.5, 0.3, tw + 0.5, 0, tw * 1.6 + 0.15, 0), gBox(tw + 0.9, 0.25, tw + 0.9, 0, tw * 1.6 + 0.42, 0), gBox(tw * 0.75, tw * 0.35, tw * 0.75, 0, tw * 1.6 + 0.7 + tw * 0.17, 0)], trim));
    const dome = sh(new THREE.Mesh(new THREE.SphereGeometry(tw * 0.42, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), std({ color: opts.domeColor || '#d9a441', roughness: 0.4, metalness: 0.2 }))); dome.position.y = tw * 1.6 + 0.7 + tw * 0.35; tg.add(dome);
    const lant = mergeMesh([gCyl(tw * 0.1, tw * 0.12, tw * 0.3, 0, dome.position.y + tw * 0.5, 0, 10), gCyl(0.02, tw * 0.06, tw * 0.25, 0, dome.position.y + tw * 0.75, 0, 8)], trim); tg.add(lant);
    if (opts.clock) { const [cc, cx] = canvas2d(128, 128); cx.fillStyle = '#f7f2e4'; cx.beginPath(); cx.arc(64, 64, 60, 0, 7); cx.fill(); cx.strokeStyle = '#1d1a16'; cx.lineWidth = 6; cx.stroke(); for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; cx.fillStyle = '#1d1a16'; cx.fillRect(64 + Math.cos(a) * 48 - 3, 64 + Math.sin(a) * 48 - 3, 6, 6); } cx.lineWidth = 6; cx.beginPath(); cx.moveTo(64, 64); cx.lineTo(64, 28); cx.moveTo(64, 64); cx.lineTo(90, 70); cx.stroke();
      const ck = new THREE.Mesh(new THREE.CircleGeometry(tw * 0.32, 24), new THREE.MeshStandardMaterial({ map: tex(cc), roughness: 0.5 })); ck.position.set(0, tw * 1.15, tw / 2 + 0.02); tg.add(ck); }
    tg.position.set(0, h, opts.towerZ ?? (d / 2 - tw / 2)); g.add(tg); }
  ink(g, 0.03); return g;
}
// Palacio Nacional: tezontle rojo con marcos de cantera, balcones y torre del reloj
export function makePalace() {
  const g = makeBuilding(130, 18, 24, '#9e3b2b', { floors: 3, trim: '#e8dcc0', shutter: '#5c3a22', seed: 4, roof: '#8b7e66', tower: 10, domeColor: '#e8dcc0', pediment: true, clock: true, bay: 5.2 });
  const flag = makeFlag('mx', 7, 4.2, 14); flag.position.set(24, 18 + 1.8, 2); g.add(flag); g.userData.flag = flag; return g;
}
// Casa Blanca: neoclásica, frontones alternados y pórtico de columnas jónicas
export function makeWhiteHouse() {
  const g = makeBuilding(56, 16, 26, '#f6f4ee', { floors: 2, trim: '#ffffff', shutter: '#3a4450', seed: 9, roof: '#c9c6bd', balcony: false, pediment: true, bay: 4.6 });
  const white = std({ color: '#fbfaf6', roughness: 0.6 });
  const C = []; for (let i = 0; i < 6; i++) { const x = -11 + i * 4.4; C.push(gCyl(0.75, 0.88, 13, x, 7.5, 17.5, 18), gBox(1.9, 0.5, 1.9, x, 0.85, 17.5), gBox(1.9, 0.4, 1.9, x, 14.2, 17.5)); }
  C.push(gBox(26, 1.4, 8, 0, 15.1, 15.5), gBox(30, 0.6, 12, 0, 0.3, 17), gBox(30, 0.3, 12, 0, 0.75, 16.5));
  g.add(mergeMesh(C, white));
  const tri = new THREE.Shape(); tri.moveTo(-13.5, 0); tri.lineTo(13.5, 0); tri.lineTo(0, 4.5); tri.closePath();
  const ped = sh(new THREE.Mesh(new THREE.ExtrudeGeometry(tri, { depth: 7.5, bevelEnabled: false }), white)); ped.position.set(0, 15.8, 11.8); g.add(ped);
  ink(g, 0.03);
  const flag = makeFlag('us', 6, 3.6, 10); flag.position.set(0, 18.4, 0); g.add(flag); g.userData.flag = flag; return g;
}
// Escuela Naval Militar (Veracruz, 1897): portales, friso con letrero, torre con reloj
export function makeNavalSchool() {
  const g = makeBuilding(46, 14, 22, '#efe2c4', { floors: 2, trim: '#ffffff', shutter: '#2c4a6e', seed: 12, tower: 8, domeColor: '#d6ad3a', portal: true, groundH: 5.6, frieze: 2.2, pediment: true, pilasters: true, clock: true, towerZ: 7 });
  const [c, x] = canvas2d(1024, 112); x.fillStyle = '#efe2c4'; x.fillRect(0, 0, 1024, 112); x.fillStyle = '#1f3552'; x.font = '900 74px Montserrat, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('ESCUELA NAVAL', 512, 60);
  const sign = new THREE.Mesh(new THREE.PlaneGeometry(22, 2.4), new THREE.MeshStandardMaterial({ map: tex(c), roughness: 0.6 })); sign.position.set(0, 5.6 + 1.1, 11.27); g.add(sign);
  const flag = makeFlag('mx', 5, 3, 9); flag.position.set(18, 15.8, 6); g.add(flag); g.userData.flag = flag; return g;
}

// ============ San Juan de Ulúa ============
function muacarCanvas(seed = 11) {
  // piedra múcar (coral) gris ocre, sillares irregulares, poros oscuros y chorreones negros de humedad
  const [c, g] = canvas2d(512, 512); const r = rng(seed); g.fillStyle = '#a69e8c'; g.fillRect(0, 0, 512, 512);
  let y = 0; while (y < 512) { const rh = 26 + r() * 22; let x = -r() * 60; while (x < 512) { const rw = 50 + r() * 70; const l = 0.8 + r() * 0.3; g.fillStyle = `rgb(${(166 * l) | 0},${(158 * l) | 0},${(140 * l) | 0})`; g.fillRect(x + 2, y + 2, rw - 4, rh - 4); x += rw; } g.fillStyle = 'rgba(70,64,54,0.55)'; g.fillRect(0, y, 512, 2.5); y += rh; }
  for (let i = 0; i < 5000; i++) { g.fillStyle = `rgba(40,36,30,${0.15 + r() * 0.35})`; g.beginPath(); g.arc(r() * 512, r() * 512, 0.6 + r() * 1.8, 0, 7); g.fill(); }
  for (let i = 0; i < 22; i++) { const x = r() * 512, len = 80 + r() * 360, wd = 6 + r() * 34; const gr = g.createLinearGradient(0, 0, 0, len); gr.addColorStop(0, `rgba(30,32,30,${0.18 + r() * 0.3})`); gr.addColorStop(1, 'rgba(30,32,30,0)'); g.fillStyle = gr; g.fillRect(x, 0, wd, len); }
  const gr = g.createLinearGradient(0, 380, 0, 512); gr.addColorStop(0, 'rgba(70,90,60,0)'); gr.addColorStop(1, 'rgba(70,90,60,0.35)'); g.fillStyle = gr; g.fillRect(0, 380, 512, 132);
  return c;
}
let MUCAR;
const mucar = (rx, ry) => { if (!MUCAR) MUCAR = muacarCanvas(); return std({ map: tex(MUCAR, rx, ry), roughness: 0.92 }); };
// muro en talud: la parte baja se abre hacia fuera; cordón redondo donde termina el talud
function taludWall(len, h, thick, out, frac = 0.62) {
  const geo = new THREE.BoxGeometry(len, h, thick, 1, 20, 1); const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const y = p.getY(i) + h / 2; if (y < frac * h && p.getZ(i) > 0) p.setZ(i, p.getZ(i) + out * (1 - y / (frac * h))); }
  geo.computeVertexNormals(); return geo;
}
function garita() {
  const g = new THREE.Group(); const m = std({ color: '#b3ab98', roughness: 0.9 });
  const geos = [gCyl(0.95, 0.25, 1.3, 0, -0.65, 0, 16), gCyl(0.95, 0.95, 2.3, 0, 1.15, 0, 16), gCyl(1.12, 1.12, 0.18, 0, 2.35, 0, 16)];
  const dome = new THREE.SphereGeometry(0.98, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2); dome.translate(0, 2.42, 0); geos.push(dome, gCyl(0.08, 0.16, 0.5, 0, 3.55, 0, 8));
  g.add(mergeMesh(geos, m));
  for (let i = 0; i < 3; i++) { const a = -Math.PI / 2 + i * Math.PI / 2; const s = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.8, 0.1), new THREE.MeshBasicMaterial({ color: '#141210' })); s.position.set(Math.cos(a) * 0.96, 1.3, Math.sin(a) * 0.96); s.rotation.y = -a + Math.PI / 2; g.add(s); }
  return g;
}
function bastion(H, ang) {
  const g = new THREE.Group(); const pts = [[-7, -8], [3, -8], [12, 0], [3, 8], [-7, 8]];
  const s = new THREE.Shape(); pts.forEach(([x, y], i) => (i ? s.lineTo(x, y) : s.moveTo(x, y))); s.closePath();
  const geo = new THREE.ExtrudeGeometry(s, { depth: H + 0.4, bevelEnabled: false, steps: 12 }); geo.rotateX(-Math.PI / 2);
  const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); if (y < 0.62 * H) { const k = 1 + 0.13 * (1 - y / (0.62 * H)); p.setX(i, (p.getX(i) - 1) * k + 1); p.setZ(i, p.getZ(i) * k); } }
  // UV en función de la posición para que la piedra no se estire
  const uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, (p.getX(i) + p.getZ(i)) / 9, p.getY(i) / 9);
  geo.computeVertexNormals();
  g.add(sh(new THREE.Mesh(geo, mucar(1, 1))));
  const par = [];
  for (const sg of [-1, 1]) { const a = V3(3, 0, sg * 8 * 0.94), b = V3(12 * 0.96, 0, 0); const len = a.distanceTo(b); const bx = new THREE.BoxGeometry(len, 0.9, 1.0); bx.rotateY(-Math.atan2(b.z - a.z, b.x - a.x)); bx.translate((a.x + b.x) / 2, H + 0.85, (a.z + b.z) / 2); par.push(bx); }
  for (const sg of [-1, 1]) { const bx = new THREE.BoxGeometry(10, 0.9, 1.0); bx.translate(-2, H + 0.85, sg * 7.5); par.push(bx); }
  g.add(mergeMesh(par, mucar(1.2, 0.15)));
  const ga = garita(); ga.position.set(12.4, H + 0.4, 0); g.add(ga);
  const cannons = []; for (const sg of [-1, 1]) { const c = makeCannon(); c.position.set(7.2, H + 0.4, sg * 3.6); c.rotation.y = Math.PI / 2 - sg * 0.85; g.add(c); cannons.push(c); }
  g.rotation.y = ang; return g;
}
export function makeFort() {
  const g = new THREE.Group(); const W = 80, D = 60, H = 9;
  // islote de arrecife irregular con rocas y espuma
  { const geo = new THREE.CylinderGeometry(66, 74, 3, 64, 1); const p = geo.attributes.position; const r = rng(4);
    const n = []; for (let k = 0; k < 64; k++) n.push(1 + (r() - 0.5) * 0.14);
    for (let i = 0; i < p.count; i++) { const a = Math.atan2(p.getZ(i), p.getX(i)); const k = Math.round(((a + Math.PI) / (2 * Math.PI)) * 64) % 64; const f = n[k] * (1 + 0.05 * Math.sin(a * 5)); p.setX(i, p.getX(i) * f * 1.15); p.setZ(i, p.getZ(i) * f * 0.95); }
    geo.computeVertexNormals(); const isl = sh(new THREE.Mesh(geo, std({ color: '#bcae88', roughness: 0.95 }))); isl.position.y = 0.5; g.add(isl);
    const rocks = []; for (let i = 0; i < 70; i++) { const a = r() * Math.PI * 2, rad = 76 + r() * 10; const d = new THREE.DodecahedronGeometry(1 + r() * 2.2, 0); d.scale(1, 0.5, 1); d.translate(Math.cos(a) * rad * 1.15, 0.2, Math.sin(a) * rad * 0.95); rocks.push(d); }
    g.add(mergeMesh(rocks, std({ color: '#6f6a5e', roughness: 0.95 })));
    const [fc, fx] = canvas2d(512, 64); for (let i = 0; i < 700; i++) { fx.fillStyle = `rgba(255,255,255,${0.2 + r() * 0.5})`; fx.beginPath(); fx.ellipse(r() * 512, 32 + (r() - 0.5) * 50, 3 + r() * 10, 1 + r() * 4, 0, 0, 7); fx.fill(); }
    const ft = tex(fc, 14, 1); const ring = new THREE.Mesh(new THREE.RingGeometry(84, 92, 96, 1), new THREE.MeshBasicMaterial({ map: ft, transparent: true, depthWrite: false, opacity: 0.75 }));
    const ru = ring.geometry.attributes.uv, rp = ring.geometry.attributes.position; for (let i = 0; i < ru.count; i++) { const a = Math.atan2(rp.getY(i), rp.getX(i)); ru.setXY(i, (a + Math.PI) / (2 * Math.PI), (Math.hypot(rp.getX(i), rp.getY(i)) - 84) / 8); }
    ring.rotation.x = -Math.PI / 2; ring.scale.set(1.15, 0.95, 1); ring.position.y = 0.08; g.add(ring); }
  // cortinas en talud: frente (más gruesa, terraplén para la batería), fondo y costados
  const front = sh(new THREE.Mesh(taludWall(W, H, 7, 1.5), mucar(W / 9, 1))); front.position.set(0, H / 2 + 0.5, D / 2 - 1.5); g.add(front);
  const back = sh(new THREE.Mesh(taludWall(W, H, 3, 1.4), mucar(W / 9, 1))); back.rotation.y = Math.PI; back.position.set(0, H / 2 + 0.5, -D / 2); g.add(back);
  for (const s of [-1, 1]) { const m = sh(new THREE.Mesh(taludWall(D, H, 3, 1.4), mucar(D / 9, 1))); m.rotation.y = s * Math.PI / 2; m.position.set(s * W / 2, H / 2 + 0.5, 0); g.add(m); }
  // cordón y parapeto con troneras sobre la cortina del frente
  const gunX = [0, 1, 2, 3, 4, 5].map((i) => -32.5 + i * 13); const T = [];
  T.push(gCyl(0.34, 0.34, W, 0, 0.62 * H + 0.5, D / 2 + 2.1, 10, 0, Math.PI / 2), gCyl(0.3, 0.3, W, 0, 0.62 * H + 0.5, -D / 2 - 1.6, 10, 0, Math.PI / 2));
  for (const s of [-1, 1]) T.push(gCyl(0.3, 0.3, D, s * (W / 2 + 1.6), 0.62 * H + 0.5, 0, 10, Math.PI / 2));
  const edges = [-W / 2, ...gunX.flatMap((x) => [x - 1.2, x + 1.2]), W / 2];
  for (let i = 0; i < edges.length; i += 2) { const a = edges[i], b = edges[i + 1]; T.push(gBox(b - a, 0.9, 1.4, (a + b) / 2, H + 0.5 + 0.45, D / 2 + 1.3)); }
  for (const x of gunX) T.push(gBox(2.4, 0.35, 1.4, x, H + 0.5 + 0.17, D / 2 + 1.3));
  T.push(gBox(W, 0.9, 1.0, 0, H + 0.95, -D / 2 - 0.2)); for (const s of [-1, 1]) T.push(gBox(1.0, 0.9, D, s * (W / 2 + 0.2), H + 0.95, 0));
  g.add(mergeMesh(T, mucar(W / 9, 0.2)));
  // baluartes en las cuatro esquinas, cada uno con su garita
  for (const [sx, sz] of [[1, 1], [-1, 1], [1, -1], [-1, -1]]) { const b = bastion(H, Math.atan2(-sz, sx)); b.position.set(sx * W / 2, 0.5, sz * D / 2); g.add(b); }
  // plaza de armas, caballero alto con el faro y cuarteles con portales
  const yard = sh(new THREE.Mesh(new THREE.BoxGeometry(W - 2, 0.4, D - 2), std({ map: tex(pavingCanvas(), 12, 9) }))); yard.position.y = H - 0.7; g.add(yard);
  const cab = sh(new THREE.Mesh(taludWall(16, 6, 16, 0.6, 0.5), mucar(2, 0.7))); cab.position.set(-16, H - 0.5 + 3, -14); g.add(cab);
  g.add(mergeMesh([gBox(16.4, 0.8, 0.8, -16, H + 5.9, -6.2), gBox(16.4, 0.8, 0.8, -16, H + 5.9, -21.8), gBox(0.8, 0.8, 16, -8.2, H + 5.9, -14), gBox(0.8, 0.8, 16, -23.8, H + 5.9, -14)], mucar(2, 0.1)));
  { const lh = new THREE.Group(); const wm = std({ color: '#ece6d6', roughness: 0.7 });
    lh.add(mergeMesh([gCyl(1.25, 1.7, 12, 0, 6, 0, 18), gCyl(2.1, 2.1, 0.3, 0, 12.15, 0, 18)], wm));
    lh.add(mergeMesh([gCyl(1.7, 1.7, 0.9, 0, 4.5, 0, 18), gCyl(1.45, 1.45, 0.7, 0, 9, 0, 18)], std({ color: '#2c2f33', roughness: 0.6 })));
    const glass = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.1, 1.8, 12), new THREE.MeshStandardMaterial({ color: '#ffe8a8', emissive: '#ffd36b', emissiveIntensity: 0.35, roughness: 0.2 })); glass.position.y = 13.2; lh.add(glass);
    lh.add(mergeMesh([gCyl(0.1, 1.35, 1.3, 0, 14.75, 0, 12), gCyl(0.06, 0.06, 1.2, 0, 15.8, 0, 6)], std({ color: '#a3271f', roughness: 0.5 })));
    lh.add(railing(Array.from({ length: 19 }, (_, i) => V3(Math.cos(i / 18 * Math.PI * 2) * 2, 12.3, Math.sin(i / 18 * Math.PI * 2) * 2)), 0.8, '#2c2f33', 0.9, 0.05));
    lh.position.set(-16, H + 5.5, -14); g.add(lh); }
  const bar = makeBuilding(30, 5.5, 9, '#c9bda3', { floors: 1, trim: '#e8dcc0', shutter: '#4a3a2a', seed: 15, portal: true, balcony: false, bay: 3.8 }); bar.position.set(14, H - 0.5, -18); g.add(bar);
  const bar2 = makeBuilding(9, 5.5, 22, '#bfb39a', { floors: 1, trim: '#e8dcc0', shutter: '#4a3a2a', seed: 16, balcony: false }); bar2.rotation.y = Math.PI / 2; bar2.position.set(30, H - 0.5, 2); g.add(bar2);
  ink(g, 0.04);
  // cañones de la batería del frente (los que disparan la salva)
  const cannons = [];
  for (let i = 0; i < 6; i++) { const c = makeCannon(); c.position.set(gunX[i], H + 0.5, D / 2 - 0.7); g.add(c); cannons.push(c); }
  const flag = makeFlag('mx', 6, 3.6, 12); flag.position.set(W / 2 - 6, H - 0.5, D / 2 - 6); g.add(flag);
  g.userData = { cannons, flag, topY: H - 0.5, front: D / 2 };
  return g;
}
