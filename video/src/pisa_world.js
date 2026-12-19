// Mundo 3D de Pisa (Campo dei Miracoli): torre de mármol con galerías de columnas y arcos reales,
// catedral, murallas, pinos piñoneros, obra medieval (andamios, grúa de rueda) y corte del suelo.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { rng, noiseCanvas } from './util.js';
import { ink, grassTile, toonGradient, crownGeo } from './world.js';

const canvas2d = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const tex = (c, rx = 1, ry = 1) => { const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const sh = (m) => { m.castShadow = true; m.receiveShadow = true; return m; };

// ---------- texturas ----------
function marbleCanvas(seed = 5, base = '#f1ebdd', courses = 8, grey = 0) {
  const [c, g] = canvas2d(512, 512); const r = rng(seed);
  g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 60; i++) { // nubes de tono
    const x = r() * 512, y = r() * 512, s = 30 + r() * 120; const gr = g.createRadialGradient(x, y, 0, x, y, s);
    const a = 0.05 + r() * 0.06; gr.addColorStop(0, r() < 0.5 ? `rgba(200,190,170,${a})` : `rgba(255,255,250,${a})`); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, 512, 512);
  }
  g.lineCap = 'round';
  for (let i = 0; i < 26; i++) { // vetas
    g.strokeStyle = `rgba(120,115,110,${0.08 + r() * 0.12})`; g.lineWidth = 0.6 + r() * 1.6;
    let x = r() * 512, y = r() * 512; g.beginPath(); g.moveTo(x, y);
    for (let k = 0; k < 6; k++) { const nx = x + (r() - 0.3) * 120, ny = y + (r() - 0.5) * 70; g.quadraticCurveTo((x + nx) / 2 + (r() - 0.5) * 40, (y + ny) / 2 + (r() - 0.5) * 40, nx, ny); x = nx; y = ny; }
    g.stroke();
  }
  if (grey) for (let y = 0; y < 512; y += 512 / grey) { g.fillStyle = 'rgba(120,125,130,0.28)'; g.fillRect(0, y, 512, 512 / grey / 2.2); }
  const ch = 512 / courses; // hiladas de sillares
  for (let row = 0; row < courses; row++) {
    const y = row * ch; g.fillStyle = 'rgba(110,100,90,0.35)'; g.fillRect(0, y, 512, 1.6); g.fillStyle = 'rgba(255,255,255,0.5)'; g.fillRect(0, y + 1.6, 512, 1);
    const off = (row % 2) * 64 + r() * 20;
    for (let x = off; x < 512; x += 96 + r() * 60) { g.fillStyle = 'rgba(110,100,90,0.25)'; g.fillRect(x, y, 1.4, ch); }
  }
  return c;
}
const MARBLE = {};
function marble(key, rx, ry, opts = {}) {
  const k = key + rx + ry;
  if (!MARBLE[k]) MARBLE[k] = new THREE.MeshStandardMaterial({ map: tex(marbleCanvas(opts.seed || 5, opts.base, opts.courses || 8, opts.grey || 0), rx, ry), roughness: 0.48, metalness: 0, color: opts.tint || '#ffffff', side: opts.side || THREE.FrontSide });
  return MARBLE[k];
}
function loggiaWallCanvas() { // muro interior de la galería: puertas y ventanitas en sombra
  const c = marbleCanvas(9, '#d9d1c0', 6); const g = c.getContext('2d');
  for (let i = 0; i < 4; i++) {
    const x = 40 + i * 128; g.fillStyle = '#4a4038'; g.beginPath(); g.moveTo(x, 512); g.lineTo(x, 250); g.arc(x + 24, 250, 24, Math.PI, 0); g.lineTo(x + 48, 512); g.fill();
    g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(x + 44, 250, 4, 262);
  }
  return c;
}
function belfryCanvas() {
  const c = marbleCanvas(12, '#efe8da', 5); const g = c.getContext('2d');
  for (let i = 0; i < 3; i++) { const x = 40 + i * 170; g.fillStyle = '#2f2823'; g.beginPath(); g.moveTo(x, 470); g.lineTo(x, 200); g.arc(x + 45, 200, 45, Math.PI, 0); g.lineTo(x + 90, 470); g.fill(); }
  return c;
}
function arcadeCanvas(stripes = true) { // fachadas de la catedral: arcadas ciegas y franjas grises
  const c = marbleCanvas(21, '#efe8da', 10, stripes ? 10 : 0); const g = c.getContext('2d');
  for (let row = 0; row < 2; row++) for (let i = 0; i < 6; i++) {
    const x = 12 + i * 84, y = row ? 470 : 230, h = row ? 170 : 120;
    g.strokeStyle = 'rgba(90,80,70,0.55)'; g.lineWidth = 5; g.beginPath(); g.moveTo(x, y); g.lineTo(x, y - h); g.arc(x + 30, y - h, 30, Math.PI, 0); g.lineTo(x + 60, y); g.stroke();
    g.fillStyle = 'rgba(60,50,45,0.18)'; g.fill();
  }
  return c;
}
function soilCanvas() { // capas reales del suelo de Pisa: limos, arcilla marina blanda ("pancone"), arena
  const [c, g] = canvas2d(512, 1024); const r = rng(3);
  const layers = [[0, 60, '#6b4a2b'], [60, 300, '#b98b4f'], [300, 820, '#7f8c96'], [820, 1024, '#d8b56a']];
  for (const [a, b, col] of layers) { g.fillStyle = col; g.fillRect(0, a, 512, b - a); }
  for (let i = 0; i < 9000; i++) { const y = r() * 1024; g.fillStyle = `rgba(${r() < 0.5 ? '0,0,0' : '255,255,255'},${r() * 0.15})`; g.fillRect(r() * 512, y, 2 + r() * 4, 1 + r() * 2); }
  g.strokeStyle = 'rgba(30,25,20,0.5)'; g.lineWidth = 4; for (const y of [60, 300, 820]) { g.beginPath(); g.moveTo(0, y); for (let x = 0; x <= 512; x += 32) g.lineTo(x, y + Math.sin(x * 0.05 + y) * 5); g.stroke(); }
  g.strokeStyle = 'rgba(40,50,60,0.25)'; g.lineWidth = 2; for (let y = 330; y < 810; y += 22) { g.beginPath(); g.moveTo(0, y); for (let x = 0; x <= 512; x += 32) g.lineTo(x, y + Math.sin(x * 0.03 + y * 0.1) * 4); g.stroke(); }
  return c;
}
function woodCanvas() { const c = noiseCanvas(128, 256, '#8a5f35', 2600, 7, 0.18); const g = c.getContext('2d'); g.strokeStyle = 'rgba(60,35,15,0.35)'; for (let x = 4; x < 128; x += 9) { g.beginPath(); g.moveTo(x, 0); g.bezierCurveTo(x + 4, 80, x - 4, 170, x + 2, 256); g.stroke(); } return c; }

// ---------- la torre ----------
// Proporciones reales: ~15,5 m de diámetro, ~56 m de alto, planta baja con 15 arcos ciegos,
// 6 galerías de 30 columnas y campanario más angosto arriba.
export const FLOOR_Y = [0, 11, 17.6, 24.2, 30.8, 37.4, 44.0, 50.6, 56];
export function makeLeaningTower() {
  const pivot = new THREE.Group(); // gira sobre el borde de la base (hacia donde cae)
  const tower = new THREE.Group(); tower.position.x = 7.8; pivot.add(tower); pivot.position.x = -7.8;
  const outer = marble('outer', 6, 1.2, { seed: 5 }), outerG = marble('outerg', 6, 1.4, { seed: 6, grey: 6 });
  const inner = new THREE.MeshStandardMaterial({ map: tex(loggiaWallCanvas(), 6, 1), roughness: 0.6 });
  const bel = new THREE.MeshStandardMaterial({ map: tex(belfryCanvas(), 4, 1), roughness: 0.55 });
  const colGeo = mergeGeometries([new THREE.CylinderGeometry(0.2, 0.24, 4.6, 10).translate(0, 2.3 + 0.2, 0), new THREE.BoxGeometry(0.62, 0.22, 0.62).translate(0, 0.11, 0), new THREE.CylinderGeometry(0.38, 0.22, 0.36, 10).translate(0, 4.98, 0), new THREE.BoxGeometry(0.66, 0.16, 0.66).translate(0, 5.24, 0)]);
  const floors = []; const glows = [];
  const glowMat = () => new THREE.MeshBasicMaterial({ color: '#ffd84a', transparent: true, opacity: 0, depthWrite: false, toneMapped: false, side: THREE.DoubleSide });
  // planta baja
  {
    const f = new THREE.Group(); const h = 11;
    f.add(sh(new THREE.Mesh(new THREE.CylinderGeometry(7.6, 7.75, h, 64, 1, true).translate(0, h / 2, 0), outerG)));
    f.add(sh(new THREE.Mesh(new THREE.CylinderGeometry(8.05, 8.05, 0.9, 64).translate(0, 0.45, 0), outer))); // zócalo
    const n = 15, R = 7.78; const halfCol = new THREE.CylinderGeometry(0.34, 0.38, 8.6, 10).translate(0, 4.3 + 0.9, 0);
    const cols = new THREE.InstancedMesh(halfCol, outer, n); const ar = Math.sin(Math.PI / n) * R;
    const arches = new THREE.InstancedMesh(new THREE.TorusGeometry(ar, 0.26, 8, 18, Math.PI), outer, n); const M = new THREE.Matrix4();
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2, b = ((i + 0.5) / n) * Math.PI * 2;
      M.makeTranslation(Math.cos(a) * R, 0, Math.sin(a) * R); cols.setMatrixAt(i, M);
      M.compose(new THREE.Vector3(Math.cos(b) * R * 0.985, 9.5, Math.sin(b) * R * 0.985), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.PI / 2 - b), new THREE.Vector3(1, 1, 1)); arches.setMatrixAt(i, M);
    }
    f.add(sh(cols), sh(arches));
    f.add(sh(new THREE.Mesh(new THREE.CylinderGeometry(8.15, 8.0, 0.55, 64).translate(0, h - 0.27, 0), outer))); // cornisa
    const gl = new THREE.Mesh(new THREE.CylinderGeometry(8.3, 8.3, h, 48, 1, true).translate(0, h / 2, 0), glowMat()); f.add(gl); glows.push(gl);
    floors.push(f);
  }
  // galerías
  for (let k = 1; k <= 6; k++) {
    const f = new THREE.Group(); const h = 6.6, n = 30, R = 7.72;
    f.add(sh(new THREE.Mesh(new THREE.CylinderGeometry(8.1, 8.1, 0.5, 64).translate(0, 0.25, 0), outer))); // piso / cornisa
    f.add(sh(new THREE.Mesh(new THREE.CylinderGeometry(6.35, 6.35, h, 48, 1, true).translate(0, h / 2, 0), inner)));
    const cols = new THREE.InstancedMesh(colGeo, outer, n); const ar = Math.sin(Math.PI / n) * R;
    const arches = new THREE.InstancedMesh(new THREE.TorusGeometry(ar, 0.15, 6, 14, Math.PI), outer, n); const M = new THREE.Matrix4();
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2, b = ((i + 0.5) / n) * Math.PI * 2;
      M.makeTranslation(Math.cos(a) * R, 0.5, Math.sin(a) * R); cols.setMatrixAt(i, M);
      M.compose(new THREE.Vector3(Math.cos(b) * R, 5.84, Math.sin(b) * R), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.PI / 2 - b), new THREE.Vector3(1, 1, 1)); arches.setMatrixAt(i, M);
    }
    f.add(sh(cols), sh(arches));
    f.add(sh(new THREE.Mesh(new THREE.CylinderGeometry(7.92, 7.92, 0.42, 64, 1, true).translate(0, 6.42, 0), outer))); // friso sobre los arcos
    // techo de la galería (anillo)
    const ring = new THREE.Mesh(new THREE.RingGeometry(6.3, 7.95, 48).rotateX(Math.PI / 2).translate(0, 6.2, 0), new THREE.MeshStandardMaterial({ color: '#cfc6b4', roughness: 0.7, side: THREE.DoubleSide })); ring.receiveShadow = true; f.add(ring);
    const gl = new THREE.Mesh(new THREE.CylinderGeometry(8.3, 8.3, h, 48, 1, true).translate(0, h / 2, 0), glowMat()); f.add(gl); glows.push(gl);
    f.position.y = FLOOR_Y[k]; floors.push(f);
  }
  // campanario
  {
    const f = new THREE.Group();
    f.add(sh(new THREE.Mesh(new THREE.CylinderGeometry(8.1, 8.1, 0.5, 64).translate(0, 0.25, 0), outer)));
    f.add(sh(new THREE.Mesh(new THREE.CylinderGeometry(5.3, 5.3, 4.6, 48).translate(0, 2.8, 0), bel)));
    f.add(sh(new THREE.Mesh(new THREE.CylinderGeometry(5.6, 5.45, 0.5, 48).translate(0, 5.3, 0), outer)));
    f.add(sh(new THREE.Mesh(new THREE.CylinderGeometry(4.6, 5.0, 0.5, 48).translate(0, 5.75, 0), new THREE.MeshStandardMaterial({ color: '#8f8a80', roughness: 0.8 }))));
    f.position.y = FLOOR_Y[7]; floors.push(f);
  }
  // cimiento (3 m, como el real) para el corte del suelo
  const found = new THREE.Mesh(new THREE.CylinderGeometry(9.8, 9.8, 3, 48).translate(0, -1.5, 0), new THREE.MeshStandardMaterial({ color: '#b7ab96', roughness: 0.9 }));
  tower.add(found);
  floors.forEach((f) => { f.userData.y0 = f.position.y; tower.add(f); });
  ink(tower, 0.011);
  // sección de la torre para el corte: silueta sólida justo sobre el plano z = 0
  const secTex = tex(marbleCanvas(31, '#d8cdb8', 20), 0.05, 0.05);
  const secMat = new THREE.MeshStandardMaterial({ map: secTex, roughness: 0.8 });
  const section = new THREE.Group(); section.visible = false; tower.add(section);
  const fnd = new THREE.Mesh(new THREE.PlaneGeometry(19.6, 3).translate(0, -1.5, 0), secMat); fnd.position.z = 0.03; section.add(fnd);
  const wallSec = new THREE.Group(); section.add(wallSec);
  for (const x of [-5.85, 5.85]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(4.5, 1).translate(x, 0.5, 0), secMat); w.position.z = 0.03; wallSec.add(w); }
  const shaft = new THREE.Mesh(new THREE.PlaneGeometry(7.2, 1).translate(0, 0.5, 0), new THREE.MeshBasicMaterial({ color: '#3b332c' })); shaft.position.z = 0.02; wallSec.add(shaft);
  // estado de obra: level en [0, 8]; los pisos aparecen con un pequeño rebote
  const setLevel = (L) => {
    const k = Math.min(8, Math.max(0, Math.floor(L))); wallSec.scale.y = FLOOR_Y[k] + (FLOOR_Y[Math.min(8, k + 1)] - FLOOR_Y[k]) * (L - k);
    floors.forEach((f, k) => {
      const u = Math.min(1, Math.max(0, L - k)); f.visible = u > 0.001;
      const pop = u < 1 ? u * (1 + 0.25 * Math.sin(u * Math.PI)) : 1; f.scale.set(1, Math.max(0.001, pop), 1);
    });
  };
  pivot.userData = { tower, floors, glows, section, setLevel, found };
  return pivot;
}

// ---------- catedral, baptisterio y murallas ----------
function gable(w, h, l, mat) { // techo a dos aguas
  const s = new THREE.Shape(); s.moveTo(-w / 2, 0); s.lineTo(w / 2, 0); s.lineTo(0, h); s.lineTo(-w / 2, 0);
  const g = new THREE.ExtrudeGeometry(s, { depth: l, bevelEnabled: false }); g.translate(0, 0, -l / 2); return sh(new THREE.Mesh(g, mat));
}
export function makeDuomo() {
  const g = new THREE.Group(); const wall = new THREE.MeshStandardMaterial({ map: tex(arcadeCanvas(), 5, 1.2), roughness: 0.5 });
  const wallS = new THREE.MeshStandardMaterial({ map: tex(arcadeCanvas(), 2, 1.2), roughness: 0.5 });
  const roof = new THREE.MeshStandardMaterial({ color: '#8c8f93', roughness: 0.55, metalness: 0.2 });
  const box = (w, h, l, x, y, z, m) => { const b = sh(new THREE.Mesh(new THREE.BoxGeometry(w, h, l), m)); b.position.set(x, y + h / 2, z); g.add(b); return b; };
  box(70, 24, 16, 0, 0, 0, wall); box(70, 15, 34, 0, 0, 0, wall); // nave y naves laterales
  const r1 = gable(16.6, 6, 70, roof); r1.rotation.y = Math.PI / 2; r1.position.y = 24; g.add(r1);
  const r2 = gable(34.6, 4, 70, roof); r2.rotation.y = Math.PI / 2; r2.position.y = 15; g.add(r2);
  box(16, 22, 56, 8, 0, 0, wallS); const r3 = gable(16.6, 6, 56, roof); r3.position.set(8, 22, 0); g.add(r3); // transepto
  const drum = sh(new THREE.Mesh(new THREE.CylinderGeometry(6.5, 6.5, 6, 8), wallS)); drum.position.set(8, 30 + 3, 0); g.add(drum);
  const dome = sh(new THREE.Mesh(new THREE.SphereGeometry(6.6, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), roof)); dome.scale.y = 1.25; dome.position.set(8, 36, 0); g.add(dome);
  const apse = sh(new THREE.Mesh(new THREE.CylinderGeometry(8, 8, 22, 24, 1, false, 0, Math.PI), wallS)); apse.position.set(35, 11, 0); apse.rotation.y = 0; g.add(apse);
  // fachada oeste con galerías superpuestas
  const fac = new THREE.MeshStandardMaterial({ map: tex(arcadeCanvas(false), 2, 1.6), roughness: 0.5 });
  box(1.2, 32, 34, -35.5, 0, 0, fac);
  ink(g, 0.015); return g;
}
export function makeBaptistery() {
  const g = new THREE.Group(); const wall = new THREE.MeshStandardMaterial({ map: tex(arcadeCanvas(), 6, 1), roughness: 0.5 });
  const b = sh(new THREE.Mesh(new THREE.CylinderGeometry(17, 17, 22, 48), wall)); b.position.y = 11; g.add(b);
  const c = sh(new THREE.Mesh(new THREE.ConeGeometry(12, 16, 32), new THREE.MeshStandardMaterial({ color: '#8c8f93', roughness: 0.55 }))); c.position.y = 30; g.add(c);
  const d = sh(new THREE.Mesh(new THREE.SphereGeometry(17.2, 32, 10, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#d9d2c4', roughness: 0.6 }))); d.scale.y = 0.45; d.position.y = 22; g.add(d);
  ink(g, 0.015); return g;
}
export function makeWalls() {
  const g = new THREE.Group(); const brick = new THREE.MeshStandardMaterial({ map: tex(noiseCanvas(256, 256, '#b7774c', 6000, 13, 0.2), 30, 2), roughness: 0.9 });
  const w = sh(new THREE.Mesh(new THREE.BoxGeometry(420, 11, 3), brick)); w.position.y = 5.5; g.add(w);
  const mer = new THREE.InstancedMesh(new THREE.BoxGeometry(1.6, 1.6, 3), brick, 130); const M = new THREE.Matrix4();
  for (let i = 0; i < 130; i++) { M.makeTranslation(-208 + i * 3.2, 11.8, 0); mer.setMatrixAt(i, M); } g.add(sh(mer));
  for (const x of [-150, -60, 40, 140]) { const t = sh(new THREE.Mesh(new THREE.BoxGeometry(9, 16, 9), brick)); t.position.set(x, 8, 0); g.add(t); }
  ink(g, 0.02); return g;
}

// ---------- suelo, pasto, árboles ----------
export function makePisaGround(scene) {
  const gt = tex(grassTile(), 1, 1); gt.repeat.set(1 / 6, 1 / 6);
  const lawn = new THREE.Mesh(new THREE.CircleGeometry(900, 64), new THREE.MeshStandardMaterial({ map: gt, roughness: 1 }));
  lawn.rotation.x = -Math.PI / 2; lawn.receiveShadow = true; scene.add(lawn);
  const pathTex = tex(noiseCanvas(256, 256, '#e4dccb', 9000, 5, 0.12), 8, 1);
  const pathM = new THREE.MeshStandardMaterial({ map: pathTex, roughness: 0.95, polygonOffset: true, polygonOffsetFactor: -2 });
  const paths = new THREE.Group();
  for (const [x, z, w, l, ry] of [[-20, 16, 6, 90, Math.PI / 2], [10, 40, 6, 80, 0.25], [-80, 28, 6, 160, Math.PI / 2]]) {
    const p = new THREE.Mesh(new THREE.PlaneGeometry(w, l), pathM); p.rotation.set(-Math.PI / 2, 0, ry); p.position.set(x, 0.02, z); p.receiveShadow = true; paths.add(p);
  }
  const ring = new THREE.Mesh(new THREE.RingGeometry(8.2, 12, 48), pathM); ring.rotation.x = -Math.PI / 2; ring.position.y = 0.02; ring.receiveShadow = true; paths.add(ring);
  scene.add(paths);
  return { lawn, paths };
}
export function makePisaGrass(scene, count = 30000) {
  const blades = 7; const pos = [], col = [], nor = [], idx = []; const r = rng(31);
  const base = new THREE.Color('#2f6a1e'), tip = new THREE.Color('#a6e352'), mid = new THREE.Color('#5cb135');
  for (let b = 0; b < blades; b++) {
    const a = r() * Math.PI * 2, rad = r() * 0.16, ox = Math.cos(a) * rad, oz = Math.sin(a) * rad;
    const yaw = r() * Math.PI, h = 0.2 + r() * 0.22, w = 0.035 + r() * 0.025, lean = (r() - 0.5) * 0.25;
    const dx = Math.cos(yaw) * w, dz = Math.sin(yaw) * w, lx = Math.cos(yaw + 1.57) * lean, lz = Math.sin(yaw + 1.57) * lean;
    const v0 = pos.length / 3;
    pos.push(ox - dx, 0, oz - dz, ox + dx, 0, oz + dz, ox - dx * 0.6 + lx * 0.4, h * 0.55, oz - dz * 0.6 + lz * 0.4, ox + dx * 0.6 + lx * 0.4, h * 0.55, oz + dz * 0.6 + lz * 0.4, ox + lx, h, oz + lz);
    for (const c of [base, base, mid, mid, tip]) col.push(c.r, c.g, c.b);
    for (let k = 0; k < 5; k++) nor.push(0, 1, 0);
    idx.push(v0, v0 + 1, v0 + 3, v0, v0 + 3, v0 + 2, v0 + 2, v0 + 3, v0 + 4);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setIndex(idx);
  const mat = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
  const uTime = { value: 0 }, uGrow = { value: 1 };
  mat.onBeforeCompile = (s) => {
    s.uniforms.uTime = uTime; s.uniforms.uGrow = uGrow;
    s.vertexShader = 'uniform float uTime; uniform float uGrow;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      vec3 ip = vec3(instanceMatrix[3][0], 0.0, instanceMatrix[3][2]);
      transformed.y *= uGrow;
      float sw = sin(uTime * 1.9 + ip.x * 0.35 + ip.z * 0.22) + 0.5 * sin(uTime * 3.1 + ip.x * 0.9);
      transformed.x += sw * position.y * 0.16; transformed.z += cos(uTime * 1.3 + ip.z * 0.3) * position.y * 0.08;`);
    s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n normal = normalize(vNormal);');
  };
  const inst = new THREE.InstancedMesh(g, mat, count); const M = new THREE.Matrix4(); const C = new THREE.Color();
  const r3 = rng(32); let n = 0, guard = 0;
  while (n < count && guard++ < count * 20) {
    const x = -60 + r3() * 120, z = -30 + r3() * 110; const d = Math.hypot(x, z);
    if (d < 12.5) continue; if (Math.abs(z - 16) < 3.4 && x < 25) continue; // camino
    if (r3() > Math.min(1, (30 / Math.max(1, Math.hypot(x - 6, z - 22))) ** 2)) continue;
    const s = 0.75 + r3() * 0.7;
    M.compose(new THREE.Vector3(x, 0, z), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), r3() * 6.28), new THREE.Vector3(s, s * (0.8 + r3() * 0.5), s));
    inst.setMatrixAt(n, M); const k = 0.85 + r3() * 0.3; inst.setColorAt(n, C.setRGB(k * (0.9 + r3() * 0.25), k, k * (0.85 + r3() * 0.2))); n++;
  }
  inst.count = n; inst.receiveShadow = true; inst.frustumCulled = false; scene.add(inst);
  return { mesh: inst, update: (t, grow = 1) => { uTime.value = t; uGrow.value = grow; } };
}
// pinos piñoneros (copa ancha y plana) y cipreses, típicos de la Toscana
export function makePisaTrees(scene) {
  const toon = toonGradient(); const r = rng(51);
  const trunkM = new THREE.MeshToonMaterial({ color: '#7a4f2c', gradientMap: toon }), crownM = new THREE.MeshToonMaterial({ color: '#ffffff', gradientMap: toon });
  const pineCrown = (() => { const parts = []; const rr = rng(8); for (let i = 0; i < 7; i++) { const g = new THREE.IcosahedronGeometry(1.4 + rr() * 0.6, 1); g.scale(1.3, 0.55, 1.3); const a = rr() * 6.28, d = i ? 1.4 + rr() : 0; g.translate(Math.cos(a) * d, rr() * 0.5, Math.sin(a) * d); parts.push(g); } return mergeGeometries(parts); })();
  const cypress = new THREE.ConeGeometry(1, 7, 10).translate(0, 3.5, 0); const cyp2 = new THREE.SphereGeometry(1, 10, 8).scale(1, 3.6, 1).translate(0, 3.6, 0);
  const cypGeo = mergeGeometries([cypress, cyp2]);
  const pines = [], cyps = [], oaks = [];
  for (let i = 0; i < 240; i++) {
    const a = r() * Math.PI * 2, d = 110 + Math.pow(r(), 0.7) * 260; const x = Math.cos(a) * d, z = Math.sin(a) * d;
    if (z < -100 && z > -140) continue;
    (r() < 0.45 ? pines : r() < 0.5 ? cyps : oaks).push([x, z, 1 + r() * 0.8]);
  }
  for (let i = 0; i < 14; i++) pines.push([60 + r() * 50, -40 + i * 9 + r() * 4, 1 + r() * 0.4]);
  for (let i = 0; i < 10; i++) cyps.push([-30 + i * 7, 62 + r() * 3, 0.9 + r() * 0.3]);
  const M = new THREE.Matrix4(), C = new THREE.Color(); const greens = ['#3f7f2a', '#4f9330', '#2f6d27', '#5aa23a'];
  const add = (list, crownGeom, trunkH, crownY, cs) => {
    if (!list.length) return;
    const crown = new THREE.InstancedMesh(crownGeom, crownM, list.length), trunk = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.22, 0.38, trunkH, 7).translate(0, trunkH / 2, 0), trunkM, list.length);
    list.forEach(([x, z, s], i) => {
      const q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), r() * 6.28);
      M.compose(new THREE.Vector3(x, 0, z), q, new THREE.Vector3(s, s, s)); trunk.setMatrixAt(i, M);
      M.compose(new THREE.Vector3(x, crownY * s, z), q, new THREE.Vector3(s * cs, s * cs, s * cs)); crown.setMatrixAt(i, M); crown.setColorAt(i, C.set(greens[(r() * 4) | 0]));
    });
    crown.castShadow = trunk.castShadow = true; scene.add(trunk, crown); ink(crown, 0.03); ink(trunk, 0.03);
  };
  add(pines, pineCrown, 8, 8.2, 1.6); add(cyps, cypGeo, 1.5, 0.8, 1.0); add(oaks, crownGeo('oak', 3), 3, 3.6, 1.5);
}

// ---------- obra medieval ----------
export function makeSite() {
  const g = new THREE.Group(); const wood = new THREE.MeshStandardMaterial({ map: tex(woodCanvas(), 1, 2), roughness: 0.85 });
  const stoneM = marble('blocks', 1, 1, { seed: 44, courses: 2 });
  // andamio alrededor del piso en obra (se reubica en altura)
  const scaf = new THREE.Group(); const n = 16, R = 9.2;
  for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2; const p = sh(new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.12, 9, 6), wood)); p.position.set(Math.cos(a) * R, 4.5, Math.sin(a) * R); scaf.add(p); }
  for (const y of [3, 6.2]) { const ring = sh(new THREE.Mesh(new THREE.TorusGeometry(R, 0.08, 6, 64), wood)); ring.rotation.x = Math.PI / 2; ring.position.y = y; scaf.add(ring);
    const deck = sh(new THREE.Mesh(new THREE.RingGeometry(8.2, 9.4, 48).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: tex(woodCanvas(), 8, 1), roughness: 0.9, side: THREE.DoubleSide }))); deck.position.y = y + 0.05; scaf.add(deck); }
  g.add(scaf);
  // grúa de rueda ("treadwheel"): rueda que gira, pluma y sillar colgando
  const crane = new THREE.Group();
  const wheel = new THREE.Group(); wheel.add(sh(new THREE.Mesh(new THREE.TorusGeometry(2.2, 0.14, 8, 40), wood)));
  for (let i = 0; i < 8; i++) { const s = sh(new THREE.Mesh(new THREE.BoxGeometry(4.4, 0.12, 0.12), wood)); s.rotation.z = (i / 8) * Math.PI; wheel.add(s); }
  const w2 = wheel.clone(); w2.position.z = 1.4; wheel.add(w2); wheel.position.set(0, 2.5, -0.7); crane.add(wheel);
  for (const [x, z] of [[-1.6, -1.2], [1.6, -1.2], [-1.6, 1.2], [1.6, 1.2]]) { const l = sh(new THREE.Mesh(new THREE.BoxGeometry(0.22, 5.4, 0.22), wood)); l.position.set(x * 0.8, 2.6, z); l.rotation.z = -x * 0.08; crane.add(l); }
  const mast = sh(new THREE.Mesh(new THREE.BoxGeometry(0.35, 13, 0.35), wood)); mast.position.set(0, 6.5, 0); crane.add(mast);
  const jib = sh(new THREE.Mesh(new THREE.BoxGeometry(10, 0.3, 0.3), wood)); jib.position.set(-4, 12.6, 0); jib.rotation.z = 0.12; crane.add(jib);
  const rope = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1, 4).translate(0, -0.5, 0), new THREE.MeshStandardMaterial({ color: '#c9b07a' })); rope.position.set(-8.6, 13.2, 0); crane.add(rope);
  const block = sh(new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.7, 0.8), stoneM)); crane.add(block);
  crane.position.set(14, 0, 3); crane.rotation.y = 0.2; g.add(crane);
  // pila de sillares
  const pile = new THREE.InstancedMesh(new THREE.BoxGeometry(1.2, 0.6, 0.8), stoneM, 34); const M = new THREE.Matrix4(); const r = rng(9); let k = 0;
  for (let lay = 0; lay < 3; lay++) for (let i = 0; i < 12 - lay * 2 && k < 34; i++) { M.compose(new THREE.Vector3(-14 + (i % 4) * 1.3 + lay * 0.6, 0.3 + lay * 0.6, 8 + Math.floor(i / 4) * 0.9), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), (r() - 0.5) * 0.1), new THREE.Vector3(1, 1, 1)); pile.setMatrixAt(k++, M); }
  pile.count = k; g.add(sh(pile));
  // carretilla y tablones
  const plank = sh(new THREE.Mesh(new THREE.BoxGeometry(4, 0.1, 0.4), wood)); plank.position.set(-10, 0.05, 12); plank.rotation.y = 0.4; g.add(plank);
  ink(g, 0.02);
  g.userData = { scaf, crane, wheel, rope, block, pile };
  return g;
}
export function makeSoil() { // bloque de suelo visible solo en el corte (z < 0)
  const g = new THREE.Group(); const t = tex(soilCanvas(), 1, 1); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
  const face = new THREE.Mesh(new THREE.PlaneGeometry(160, 80), new THREE.MeshStandardMaterial({ map: t, roughness: 1 })); face.position.set(0, -40, 0.005); g.add(face);
  const arrows = new THREE.Group();
  const shape = (k) => { const s = new THREE.Shape(); s.moveTo(-0.6 * k, 4 * k); s.lineTo(0.6 * k, 4 * k); s.lineTo(0.6 * k, 0); s.lineTo(1.6 * k, 0); s.lineTo(0, -2.4 * k); s.lineTo(-1.6 * k, 0); s.lineTo(-0.6 * k, 0); s.lineTo(-0.6 * k, 4 * k); return s; };
  const am = new THREE.MeshBasicMaterial({ color: '#ffd84a', toneMapped: false }), om = new THREE.MeshBasicMaterial({ color: '#1b1510', toneMapped: false });
  for (const x of [-14, 0, 14]) { const a = new THREE.Group(); const o = new THREE.Mesh(new THREE.ShapeGeometry(shape(1.18)), om); o.position.set(0, 0.25, 0.01); a.add(o); const f = new THREE.Mesh(new THREE.ShapeGeometry(shape(1)), am); f.position.z = 0.02; a.add(f); a.position.set(x, -5, 0.02); arrows.add(a); }
  g.add(arrows); g.userData = { face, arrows }; return g;
}
export function makeDustBurst(n = 40) {
  const [c, gx] = canvas2d(64, 64); const gr = gx.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(225,205,170,0.9)'); gr.addColorStop(1, 'rgba(225,205,170,0)'); gx.fillStyle = gr; gx.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c); const grp = new THREE.Group(); const r = rng(4);
  for (let i = 0; i < n; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false, opacity: 0 })); s.userData = { a: r() * Math.PI * 2, v: 0.5 + r(), up: r() }; grp.add(s); }
  grp.userData.update = (age, at, spread = 1) => { grp.children.forEach((s) => { const u = Math.max(0, age); const d = (1 - Math.exp(-u * 2.2)) * 14 * s.userData.v * spread; s.position.set(at.x + Math.cos(s.userData.a) * d, at.y + 0.6 + s.userData.up * 4 * (1 - Math.exp(-u * 1.5)), at.z + Math.sin(s.userData.a) * d); const sz = 3 + u * 7 * s.userData.v; s.scale.set(sz, sz, 1); s.material.opacity = age > 0 ? Math.max(0, 0.75 * (1 - u / 2.2)) : 0; }); };
  return grp;
}
