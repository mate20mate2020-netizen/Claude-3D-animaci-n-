// Director del clip "Tampico 1914": el incidente de Tampico y la ocupación de Veracruz.
// 22 planos cortos sincronizados palabra por palabra, barridos, flashes, punch-in en cortes,
// desenfoque de movimiento, time-lapse de 7 meses y la salva de 21 cañonazos.
import * as THREE from 'three';
import { clamp, lerp, ramp, smooth, smoother, hexLerp } from './util.js';
import { makeSky, makeClouds } from './world.js';
import * as W from './tampico_world.js';
import { Character } from './characters.js';

const WIDTH = 1080, HEIGHT = 1920;
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const easeIn = (u) => u * u * u;
const LY = W.LAND_Y;

export async function setup({ timeline, env, scale = 1 }) {
  const RW = Math.round(WIDTH * scale), RH = Math.round(HEIGHT * scale);
  const glCanvas = document.createElement('canvas'); glCanvas.width = RW; glCanvas.height = RH;
  const renderer = new THREE.WebGLRenderer({ canvas: glCanvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(RW, RH, false);
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  const out = document.createElement('canvas'); out.width = RW; out.height = RH; document.body.appendChild(out);
  const octx = out.getContext('2d');
  const acc = document.createElement('canvas'); acc.width = RW; acc.height = RH; const actx = acc.getContext('2d');
  await document.fonts.load('900 100px Montserrat');

  // ---------- escena ----------
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(50, RW / RH, 0.1, 6000);
  const sky = makeSky(); scene.add(sky);
  scene.fog = new THREE.Fog('#d4e9ff', 260, 1900);
  const hemi = new THREE.HemisphereLight('#d6ebff', '#8a9a6f', 1.15); scene.add(hemi);
  const sun = new THREE.DirectionalLight('#fff0d2', 3.3); sun.castShadow = true;
  sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.05; sun.shadow.radius = 4;
  const sc = sun.shadow.camera; sc.left = -70; sc.right = 70; sc.top = 70; sc.bottom = -70; sc.near = 1; sc.far = 500;
  scene.add(sun, sun.target);
  const fill = new THREE.DirectionalLight('#a8c4ff', 0.35); scene.add(fill);
  const clouds = makeClouds(scene);
  const sea = W.makeSea(scene);
  W.makeLand(scene);

  const add = (o, x, y, z, ry = 0) => { o.position.set(x, y, z); o.rotation.y = ry; scene.add(o); return o; };
  const flags = [];
  // --- Tampico (x ≈ 0): muelle, letrero, cerca, tanques, bodega, cañonero ---
  add(W.makePier(18, 4.5), 0, 0, 0);
  const tBoat = add(W.makeBoat('#f4f1e8'), 3.7, 0, 12, Math.PI / 2);
  add(W.makeSign(), -3.4, LY, -2.6, 0.25);
  add(W.makeFence(26), -30, LY, -3.2); add(W.makeFence(26), 4, LY, -3.2);
  [[-36, -52, 10], [-13, -60, 11], [12, -54, 9], [36, -62, 10]].forEach(([x, z, r], i) => add(W.makeOilTank(r, 10 + i), x, LY, z));
  add(W.makeWarehouse(22, 7, 14, '#a9b9b3'), 26, LY, -22); add(W.makeWarehouse(18, 6, 12, '#c9b48a'), -24, LY, -22);
  const fTamp = add(W.makeFlag('mx', 3.2, 1.9, 9), -10, LY, -14); flags.push(fTamp.userData);
  [[-14, -6], [11, -7], [17, -9], [-19, -8], [-44, -10], [44, -10], [-6, -32], [4, -34]].forEach(([x, z], i) => add(W.makePalm(i + 2, 8 + (i % 3) * 1.5), x, LY, z));
  [[-8, -8], [8, -10], [21, -6], [-27, -7]].forEach(([x, z], i) => add(W.makeBush(i + 5, 1.2), x, LY + 0.6, z));
  const dolphin = add(W.makeGunboat(), 60, 0, 88, 0.28); flags.push(dolphin.userData.flag.userData);

  // --- Veracruz (x ≈ 600): malecón, edificios, Escuela Naval, muelle, fuerte, acorazados ---
  const VX = 600;
  add(W.makePier(20, 5), VX, 0, 0);
  const lb1 = add(W.makeBoat('#8b959c', 9), VX + 4.4, 0, 15, Math.PI / 2), lb2 = add(W.makeBoat('#8b959c', 9), VX - 4.4, 0, 13, Math.PI / 2 + 0.1);
  const cols = ['#e9b8a0', '#9fc7c0', '#f0d58c', '#c7a7d1', '#f2e6cf', '#a8c48a', '#e7a56b'];
  let bx = VX - 110, k = 0;
  while (bx < VX + 140) { const w = 14 + (k * 7) % 10, h = 9 + (k * 5) % 6; if (bx + w / 2 < VX + 22 || bx - w / 2 > VX + 74) add(W.makeBuilding(w, h, 16, cols[k % cols.length], { floors: h > 11 ? 3 : 2, seed: k + 20, shutter: ['#2f6f6a', '#5c3a22', '#2c4a6e'][k % 3], portal: k % 3 !== 1, pediment: k % 2 === 0, pilasters: k % 4 === 0, trim: ['#f4efe2', '#fff8e8', '#efe3c8'][k % 3] }), bx + w / 2, LY, -34); bx += w + 1.2; k++; }
  const school = add(W.makeNavalSchool(), VX + 48, LY, -32); flags.push(school.userData.flag.userData);
  const usPole = add(W.makeFlag('us', 3.6, 2.2, 11), VX + 12, LY, -9); flags.push(usPole.userData);
  [[VX - 14, -6], [VX + 26, -7], [VX - 40, -6], [VX + 80, -8], [VX + 100, -6]].forEach(([x, z], i) => add(W.makePalm(i + 30, 8.5), x, LY, z));
  const fort = add(W.makeFort(), VX - 80, 0, 105); flags.push(fort.userData.flag.userData);
  const ships = [[VX + 40, 250, Math.PI / 2 + 0.15], [VX + 170, 280, Math.PI / 2 + 0.05], [VX + 300, 255, Math.PI / 2 - 0.1]].map(([x, z, r]) => { const s = add(W.makeBattleship(), x, 0, z, r); flags.push(s.userData.flag.userData); return s; });
  const ypi = W.makeSteamer(); scene.add(ypi); flags.push(ypi.userData.flag.userData);
  const Y0 = V(VX + 560, 0, 560), YDIR = V(-440, 0, -330).normalize(), YSPD = 7;
  ypi.rotation.y = Math.atan2(-YDIR.z, YDIR.x);
  // --- Ciudad de México y Washington (lejos tierra adentro) ---
  const PAL = V(-600, LY, -420); const palace = add(W.makePalace(), PAL.x, LY, PAL.z); flags.push(palace.userData.flag.userData);
  const plaza = new THREE.Mesh(new THREE.PlaneGeometry(220, 90), new THREE.MeshStandardMaterial({ color: '#cbb894', roughness: 0.95 })); plaza.rotation.x = -Math.PI / 2; plaza.position.set(PAL.x, LY + 0.02, PAL.z + 50); plaza.receiveShadow = true; scene.add(plaza);
  const WH = V(-1000, LY, -420); const wh = add(W.makeWhiteHouse(), WH.x, LY, WH.z); flags.push(wh.userData.flag.userData);
  [[-14, 30], [14, 30], [-30, 22], [30, 22]].forEach(([x, z], i) => add(W.makeBush(i + 40, 1.8, '#3f8a35'), WH.x + x, LY + 0.8, WH.z + z));
  [[-75, 30], [75, 30], [-90, 10], [90, 10]].forEach(([x, z], i) => add(W.makeBush(i + 50, 3, '#4f9a3a'), PAL.x + x, LY + 1.5, PAL.z + z));

  // efectos: humo de chimeneas, humo de cañones y fusiles, moneda
  const stacks = [];
  for (const s of [dolphin, ypi, ...ships]) for (const top of s.userData.funnels) { const fs = W.makeFunnelSmoke(16); scene.add(fs); stacks.push({ ship: s, top, fs }); }
  const fortGuns = fort.userData.cannons;
  const gunSmokes = fortGuns.map(() => { const g = W.makeGunSmoke(12); scene.add(g); return g; });
  const shipSmokes = [0, 1].map(() => { const g = W.makeGunSmoke(14); scene.add(g); return g; });
  const rifleSmokes = [0, 1, 2, 3, 4].map(() => { const g = W.makeGunSmoke(6); scene.add(g); return g; });
  const coin = W.makeCoin(); coin.visible = false; scene.add(coin);

  // ---------- personajes ----------
  const sailors = []; for (let i = 0; i < 9; i++) sailors.push(new Character(i === 0
    ? { jacket: '#1f2f52', shirt: '#ffffff', tie: '#111111', pants: '#1f2f52', shoes: '#151515', hair: '#6b4a2b', cap: true, capColor: '#f4f1e8', headR: 0.24, ribbons: false }
    : { jacket: '#f4f1e8', shirt: '#f4f1e8', tie: '#1f2f52', pants: '#f4f1e8', shoes: '#151515', hair: ['#3b2a20', '#c49a4a', '#1f1a16', '#8a5a32'][i % 4], hat: 'sailor', headR: 0.23 + (i % 3) * 0.01, button: '#1f2f52' }));
  const soldiers = []; for (let i = 0; i < 5; i++) soldiers.push(new Character({ jacket: '#5b6678', shirt: '#e8e2d0', tie: '#5b6678', pants: '#454e5e', shoes: '#2a2018', hair: '#1f1a16', hat: 'kepi', capColor: '#4a5466', mustache: i % 2 === 0, belt: '#3a2a1a', headR: 0.23 }));
  const mxOff = new Character({ jacket: '#3d4658', shirt: '#ffffff', tie: '#3d4658', pants: '#3d4658', shoes: '#151515', hair: '#2a2018', cap: true, capColor: '#3d4658', mustache: true, ribbons: true, belt: '#2a1a10', headR: 0.25 });
  const mayo = new Character({ jacket: '#1b2742', shirt: '#ffffff', tie: '#111111', pants: '#1b2742', shoes: '#111111', hair: '#bdbdbd', cap: true, capColor: '#1b2742', mustache: true, ribbons: true, button: '#d6ad3a', headR: 0.26 });
  const huerta = new Character({ jacket: '#2a2a30', shirt: '#ffffff', tie: '#5a1a1a', pants: '#2a2a30', shoes: '#111111', hair: '#d0d0d0', hairStyle: 'bald', glasses: true, mustache: true, headR: 0.26 });
  const wilson = new Character({ jacket: '#2b2d33', shirt: '#ffffff', tie: '#26324d', pants: '#3a3a40', shoes: '#111111', hair: '#c9c9c9', glasses: true, headR: 0.26 });
  const marines = []; for (let i = 0; i < 6; i++) marines.push(new Character({ jacket: '#77714a', shirt: '#77714a', tie: '#5a5636', pants: '#6b6644', shoes: '#4a3420', hair: '#3b2a20', hat: 'campaign', capColor: '#a88a55', belt: '#5a4a2a', headR: 0.23 }));
  const cadets = []; for (let i = 0; i < 5; i++) cadets.push(new Character({ jacket: '#1f2f52', shirt: '#ffffff', tie: '#1f2f52', pants: '#f2f2f2', shoes: '#111111', hair: '#1f1a16', cap: true, capColor: '#f4f1e8', headR: 0.23, button: '#d6ad3a' }));
  const allChars = [...sailors, ...soldiers, mxOff, mayo, huerta, wilson, ...marines, ...cadets];
  for (const c of allChars) scene.add(c.group);

  // ---------- tiempos ----------
  const L = Object.fromEntries(timeline.lines.map((l) => [l.id, l]));
  const T = (id) => L[id].start, E = (id) => L[id].end, DUR = timeline.duration;
  const wd = (id, w, nth = 0) => L[id].words.filter((x) => x.w.replace(/[¡¿.,!?:]/g, '').toLowerCase().startsWith(w))[nth].s;
  const lastW = (id) => L[id].words[L[id].words.length - 1].s;
  const envAt = (t) => { const i = Math.floor(t * env.fps); return env.v[clamp(i, 0, env.v.length - 1)] || 0; };
  const blinkAt = (t, seed) => { const p = (t + seed * 1.37) % 3.3; return p < 0.12 ? Math.sin((p / 0.12) * Math.PI) : 0; };

  // cortes (inicio de cada plano) y transición de entrada
  const S = {
    hook: 0, no: T('l02') - 0.1, tamp: T('l03') - 0.12, walk: T('l04') - 0.06, arrest: T('l05') - 0.08, release: T('l06') - 0.1,
    row: T('l07') - 0.1, mayo: lastW('l07') - 0.03, huerta: T('l09') - 0.1, wilson: T('l10') - 0.08, ypi: T('l11') - 0.12,
    order: T('l12') - 0.08, fleet: wd('l12', 'tomen') - 0.06, land: T('l13') - 0.08, cadets: T('l14') - 0.08, months: T('l15') - 0.1,
    mayo2: T('l16') - 0.12, salute: T('l17') - 0.1, fortFire: T('l18') - 0.08, both: wd('l18', 'solo') - 0.06, end: T('l19') - 0.12,
  };
  const trans = { no: 'cut', tamp: 'whip', walk: 'cut', arrest: 'cut', release: 'whip', row: 'cut', mayo: 'cut', huerta: 'whip', wilson: 'whip', ypi: 'flash',
    order: 'cut', fleet: 'whip', land: 'cut', cadets: 'cut', months: 'whip', mayo2: 'flash', salute: 'cut', fortFire: 'cut', both: 'whip', end: 'flash' };

  // ---------- movimiento del mundo ----------
  const tWalk0 = S.walk - 0.2, tArr = wd('l05', 'arrestan');
  const leadZ = (t) => lerp(13.5, -0.5, clamp((t - tWalk0) / (tArr - tWalk0)));
  const tRow0 = S.row - 0.2;
  const boatPath = (t) => { const u = clamp((t - tRow0) / 6); return V(lerp(3.7, 26, u), 0, lerp(12, 52, smooth(u) * 0.7 + u * 0.3)); };
  const ypiPos = (t) => Y0.clone().addScaledVector(YDIR, YSPD * (t - S.ypi) + 0);
  // salvas: 21 cañonazos repartidos en el plano del saludo (contador), luego los dos lados a la vez
  const salvo = []; { const a = S.salute + 0.25, b = S.fortFire - 0.15; for (let i = 0; i < 21; i++) salvo.push(a + (b - a) * Math.pow(i / 20, 0.9)); }
  const tMx = wd('l18', 'dispararlos') + 0.1, tBoth = wd('l18', 'mismo') + 0.05;
  const smokeEvents = (slot) => { // tiempos de disparo de cada cañón del fuerte
    const ev = salvo.filter((_, i) => i % 6 === slot); if (slot === 2) ev.push(tMx); if (slot % 2 === 0) ev.push(tBoth, tBoth + 0.9); return ev; };
  const shipEvents = [[tBoth, tBoth + 0.9], [tBoth + 0.05, tBoth + 0.95]];
  const lastEv = (ev, t) => { let a = -99; for (const e of ev) if (e <= t && e > a) a = e; return t - a; };
  const tCadFire = [wd('l14', 'salen'), wd('l14', 'defender'), wd('l14', 'puerto')];

  // ---------- planos (cámaras) ----------
  const G = (obj, x, y, z) => obj.localToWorld(V(x, y, z));
  dolphin.updateMatrixWorld(true); fort.updateMatrixWorld(true);
  const MAYO_P = G(dolphin, -22, dolphin.userData.deckY, 1.2);
  const FG = fort.userData.cannons.map((c) => G(c, 0, 0, 0)); const FX = fort.position.x, FZ = fort.position.z;
  const shotList = [
    ['hook', (u, t) => { const p = V(VX + lerp(95, 110, u), lerp(2.6, 4.2, u), lerp(380, 345, u)); return { p, l: V(VX + lerp(150, 140, u), lerp(10, 12, u), 262), fov: 46 }; }],
    ['no', (u) => ({ p: V(FX + lerp(24, 27, u), lerp(3.0, 3.6, u), FZ + lerp(100, 93, u)), l: V(FX + 36, 9.5, FZ + 34), fov: lerp(48, 43, u) })],
    ['tamp', (u) => ({ p: V(lerp(-30, -22, u), lerp(26, 16, u), lerp(80, 62, u)), l: V(4, lerp(4, 6, u), -12), fov: 52 })],
    ['walk', (u, t) => { const z = leadZ(t); return { p: V(lerp(-6.5, -6, u), LY + 1.2, z - 3.5), l: V(0.5, LY + 1.1, z + 3), fov: 50 }; }],
    ['arrest', (u) => ({ p: V(lerp(13.5, 12.5, u), LY + 1.6, -0.4), l: V(0, LY + 1.1, -0.4), fov: 52 })],
    ['release', (u) => ({ p: V(-0.3, LY + 1.35, lerp(3.9, 3.1, u)), l: V(-0.3, LY + 1.35, -2.6), fov: 50 })],
    ['row', (u, t) => { const b = boatPath(t); const d = V(0.59, 0, 0.81); return { p: b.clone().addScaledVector(d, -lerp(13, 11, u)).add(V(-3, lerp(5.5, 4.5, u), 0)), l: b.clone().addScaledVector(d, 24).add(V(0, 3, 0)), fov: 50 }; }],
    ['mayo', (u) => { const d = V(Math.cos(0.28) * -1, 0, Math.sin(0.28)).normalize(); return { p: MAYO_P.clone().addScaledVector(d, -lerp(4.6, 3.2, u)).add(V(1.2, lerp(0.7, 0.9, u), 2.0)), l: MAYO_P.clone().add(V(0, 1.55, 0)), fov: 46 }; }],
    ['huerta', (u) => ({ p: V(PAL.x + lerp(1.4, 1.0, u), LY + 1.3, PAL.z + lerp(24.6, 23.7, u)), l: V(PAL.x - 0.15, LY + 1.65, PAL.z + 20), fov: 50 })],
    ['wilson', (u) => ({ p: V(WH.x - lerp(1.6, 1.2, u), LY + 1.8, WH.z + lerp(26.6, 25.7, u)), l: V(WH.x + 0.15, LY + 2.2, WH.z + 22), fov: 50 })],
    ['ypi', (u, t) => { const s = ypiPos(t); const side = V(YDIR.z, 0, -YDIR.x); return { p: s.clone().addScaledVector(side, 62).addScaledVector(YDIR, lerp(40, 10, u)).add(V(0, lerp(4, 7, u), 0)), l: s.clone().addScaledVector(YDIR, 10).add(V(0, 9, 0)), fov: 50 }; }],
    ['order', (u) => ({ p: V(WH.x + 1.2, LY + 1.6, WH.z + lerp(26.6, 25.6, u)), l: V(WH.x + 0.2, LY + 2.2, WH.z + 22), fov: 44 })],
    ['fleet', (u) => ({ p: V(VX + lerp(-40, -20, u), lerp(2.2, 3.4, u), lerp(360, 330, u)), l: V(VX + 140, 14, 250), fov: 50 })],
    ['land', (u) => ({ p: V(VX + 3.2, LY + 1.25, lerp(-2.5, -1.5, u)), l: V(VX - 0.4, LY + 1.4, 10), fov: 52 })],
    ['cadets', (u) => ({ p: V(VX + lerp(35, 36.5, u), LY + 1.2, lerp(-4, -5.2, u)), l: V(VX + 44, LY + 2.6, -14), fov: 52 })],
    ['months', (u) => ({ p: V(VX + 4.5, LY + 1.0, lerp(4, 3, u)), l: V(VX + 12, LY + 9, -9), fov: 54 })],
    ['mayo2', (u) => { const d = V(Math.cos(0.28) * -1, 0, Math.sin(0.28)).normalize(); return { p: MAYO_P.clone().addScaledVector(d, -lerp(2.8, 2.2, u)).add(V(0.5, 1.45, 1.2)), l: MAYO_P.clone().add(V(0, 1.75, 0)), fov: 42 }; }],
    ['salute', (u) => ({ p: V(FG[0].x - lerp(17, 15, u), FG[0].y + lerp(8, 7, u), FG[0].z + 4), l: V(FG[3].x, FG[0].y + 1, FG[0].z + 4), fov: 52 })],
    ['fortFire', (u) => ({ p: V(FG[2].x + lerp(8.5, 7.6, u), FG[2].y + 1.7, FG[2].z + lerp(0.8, 0.4, u)), l: V(FG[2].x - 1.5, FG[2].y + 1.3, FG[2].z + 4.2), fov: 52 })],
    ['both', (u) => ({ p: V(lerp(300, 314, u), lerp(22, 19, u), lerp(415, 404, u)), l: V(582, 8, 182), fov: 41 })],
    ['end', (u) => ({ p: V(lerp(0.2, 0.05, u), LY + 1.4, lerp(3.4, 2.6, u)), l: V(-0.3, LY + 1.45, -2.4), fov: 44 })],
  ];
  const shots = shotList.map(([id, cam]) => ({ id, t: S[id], cam, into: trans[id] || null })).sort((a, b) => a.t - b.t);
  const WIN = 0.16;
  function camAt(t) {
    let i = 0; while (i < shots.length - 1 && shots[i + 1].t <= t) i++;
    const a = shots[i].t, b = i + 1 < shots.length ? shots[i + 1].t : DUR;
    const u = clamp((t - a) / (b - a)); const c = shots[i].cam(smoother(u) * 0.5 + u * 0.5, t);
    const into = shots[i].into, outof = i + 1 < shots.length ? shots[i + 1].into : null; const din = t - a, dout = b - t;
    const k = Math.max(0, 1 - din / 0.22); if (into === 'cut') c.fov *= 1 + 0.08 * k * k;
    let yaw = 0;
    if (outof === 'whip' && dout < WIN) yaw += easeIn(1 - dout / WIN) * 1.2;
    if (into === 'whip' && din < WIN) yaw -= Math.pow(1 - din / WIN, 3) * 1.2;
    if (into === 'flash' && din < 0.35) c.fov *= 1 + 0.15 * Math.pow(1 - din / 0.35, 2);
    const dir = c.l.clone().sub(c.p); const len = dir.length(); dir.normalize(); if (yaw) dir.applyAxisAngle(V(0, 1, 0), yaw);
    c.l = c.p.clone().add(dir.multiplyScalar(len));
    return { ...c, shot: shots[i].id, din, dout, into, outof, u };
  }
  const shotAt = (t) => { let i = 0; while (i < shots.length - 1 && shots[i + 1].t <= t) i++; return shots[i].id; };

  // ---------- estado de personajes por plano ----------
  const rest = { L: { mode: 'rest' }, R: { mode: 'rest' } };
  function placeChars(t, shot) {
    for (const c of allChars) c.group.visible = false;
    const st = []; const put = (c, s) => { c.group.visible = true; st.push([c, s]); };
    const base = (pos, look, extra = {}) => Object.assign({ pos, shadowK: 1, arms: rest, lookAt: look, expr: {}, blink: 0 }, extra);
    if (shot === 'walk' || shot === 'arrest' || shot === 'release' || shot === 'end') {
      const z0 = leadZ(t); const arrested = t > tArr - 0.15 && t < S.release + 0.6; const freed = t >= S.release + 0.6;
      sailors.forEach((c, i) => {
        if (shot === 'end' && i > 0) return;
        const row = Math.floor((i + 1) / 2), side = i === 0 ? 0 : (i % 2 ? -0.75 : 0.75);
        let pos = V(side + (i === 0 ? 0 : 0), LY, z0 + row * 1.35 + (i === 0 ? -0.6 : 0));
        let s;
        if (shot === 'release' || shot === 'end') {
          if (i === 0) pos = V(0.75, LY, -2.6);
          else { const back = clamp((t - wd('l06', 'sueltan')) / 3); pos = V(side + 3.4, LY, -1.6 + row * 1.3 + back * 4); }
        }
        const walking = shot === 'walk' ? 1 : (shot === 'release' && i > 0 && t > wd('l06', 'sueltan') ? 1 : 0);
        s = base(pos, shot === 'walk' ? V(pos.x - 0.6, LY + 1, pos.z - 10) : V(-3, LY + 1.5, pos.z), { walking, walkPhase: t * 8 + i * 0.7, carry: i > 0 && shot === 'walk' ? 'can' : null, blink: blinkAt(t, i) });
        if (shot === 'walk' && i > 0) s.arms = { L: { mode: 'rest' }, R: { mode: 'carry' } };
        if (shot === 'release' && i > 0 && walking) s.lookAt = V(pos.x, LY + 1, pos.z + 10);
        if (arrested && shot !== 'release') { s.walking = 0; s.arms = { L: { mode: 'up' }, R: { mode: 'up' } }; s.expr = { wide: 1, browUp: 1, open: 0.3 }; s.carry = null; s.lookAt = V(-4, LY + 1.4, pos.z); }
        if (shot === 'release' && i === 0) { s.lookAt = V(-1.4, LY + 1.4, -2.6); s.expr = { browUp: 0.6, smile: ramp(t, wd('l06', 'disculpa'), wd('l06', 'disculpa') + 0.3) * 0.5 }; }
        if (shot === 'end' && i === 0) {
          s.lookAt = V(-1.4, LY + 1.4, -2.6); const p = (t - S.end); const k = clamp(0.5 + 0.45 * Math.sin(p * 3.2 + 1.3)) * ramp(t, S.end + 0.2, S.end + 0.6);
          s.arms = { L: { mode: 'rest' }, R: { mode: 'salute', amt: k } }; s.expr = { brow: -0.2, browUp: 0.4 };
        }
        put(c, s);
      });
      if (shot === 'arrest' || shot === 'walk') soldiers.forEach((c, i) => {
        const arrive = ramp(t, tArr - 0.6, tArr + 0.1); const zz = lerp(-12 - i, -2.5 - (i % 2) * 0.7, arrive);
        const pos = V(-1.8 + i * 0.95, LY, zz);
        if (shot === 'walk' && arrive <= 0) return;
        put(c, base(pos, V(pos.x, LY + 1.4, pos.z + 5), { walking: arrive < 1 ? 1 : 0, walkPhase: t * 9 + i, rifle: arrive > 0.6 ? 'aim' : 'port', arms: arrive > 0.6 ? { L: { mode: 'aim' }, R: { mode: 'aim' } } : rest, expr: { brow: 0.5 }, blink: blinkAt(t, i + 3) }));
      });
      if (shot === 'release' || shot === 'end') {
        const bow = shot === 'release' ? Math.max(ramp(t, wd('l06', 'disculpa') - 0.15, wd('l06', 'disculpa') + 0.15) * (1 - ramp(t, wd('l06', 'incluida') + 0.2, wd('l06', 'incluida') + 0.5)), 0) : 0;
        const s = base(V(-1.4, LY, -2.6), V(1, LY + 1.4, -2.6), { lean: bow * 0.35, arms: shot === 'release' ? { L: { mode: 'belly' }, R: { mode: 'rest' } } : rest, expr: { smile: shot === 'release' ? 0.4 : 0, browUp: 0.5 }, blink: blinkAt(t, 9) });
        if (shot === 'end') { const p = t - S.end; const k = clamp(0.5 + 0.45 * Math.sin(p * 3.2 + 1.3 + Math.PI)) * ramp(t, S.end + 0.2, S.end + 0.6); s.arms = { L: { mode: 'rest' }, R: { mode: 'salute', amt: k } }; s.expr = { brow: -0.2, browUp: 0.4 }; }
        put(mxOff, s);
        if (shot === 'release') soldiers.slice(0, 2).forEach((c, i) => put(c, base(V(-3.2 - i * 1.1, LY, -3.6 - i * 0.6), V(1, LY + 1.4, -2.6), { rifle: 'shoulder', blink: blinkAt(t, 5 + i) })));
      }
    }
    if (shot === 'row') {
      const b = boatPath(t); tBoat.position.copy(b);
      for (let i = 0; i < 7; i++) { const lx = -2.6 + Math.floor(i / 2) * 1.35, lz = i % 2 ? -0.5 : 0.5; const pos = b.clone().add(V(lz, tBoat.userData.deckY, lx)); put(sailors[i], base(pos, pos.clone().add(V(0, 0, -5)), { sit: 1, sitDir: 1, shadowK: 0, arms: { L: { mode: 'row', ph: t * 5 }, R: { mode: 'row', ph: t * 5 } }, expr: { smile: 0.3 }, blink: blinkAt(t, i) })); }
    } else if (!['walk', 'arrest', 'release', 'end'].includes(shot)) { tBoat.position.set(3.7, 0, 12); }
    if (shot === 'mayo' || shot === 'mayo2') {
      const s = base(MAYO_P, MAYO_P.clone().add(V(-4, 1.5, -6)), { blink: blinkAt(t, 11), expr: { brow: 0.7 }, arms: { L: { mode: 'akimbo' }, R: { mode: 'akimbo' } } });
      if (shot === 'mayo') { if (t > wd('l08', 'una')) s.arms = { L: { mode: 'akimbo' }, R: { mode: 'point', target: MAYO_P.clone().add(V(0, 6, 0)), amt: ramp(t, wd('l08', 'una') - 0.1, wd('l08', 'una') + 0.15) } }; s.expr = { brow: 0.8, smirk: t > wd('l08', 'una') ? 1 : 0 }; s.nod = Math.sin(t * 9) * 0.5 * ramp(t, wd('l08', 'algo'), wd('l08', 'más') + 0.2) * (1 - ramp(t, wd('l08', 'más') + 0.2, wd('l08', 'más') + 0.4)); }
      else { s.arms = { L: { mode: 'akimbo' }, R: { mode: 'chin' } }; s.expr = { browUp: 1, brow: -0.4, smirk: 0.6 }; }
      put(mayo, s);
    }
    if (shot === 'huerta') {
      const si = wd('l09', 'sí'), con = wd('l09', 'condición');
      put(huerta, base(V(PAL.x, LY, PAL.z + 20), V(PAL.x + 3, LY + 1.4, PAL.z + 30), { blink: blinkAt(t, 12), nod: Math.sin((t - si) * 16) * 1.5 * (t > si - 0.05 && t < si + 0.4 ? 1 : 0), expr: { smile: t > si ? 0.6 : 0.2, brow: t > con ? -0.5 : 0, browUp: t > con ? 0.8 : 0 },
        arms: t > con - 0.1 ? { L: { mode: 'belly' }, R: { mode: 'point', target: V(PAL.x + 0.5, LY + 8, PAL.z + 20), amt: ramp(t, con - 0.1, con + 0.15) } } : { L: { mode: 'belly' }, R: { mode: 'rest' } } }));
    }
    if (shot === 'wilson' || shot === 'order') {
      const no = wd('l10', 'no');
      const s = base(V(WH.x, LY + 0.6, WH.z + 22), V(WH.x + 2.5, LY + 1.4, WH.z + 32), { blink: blinkAt(t, 13), expr: { brow: 0.6 } });
      if (shot === 'wilson') { s.shake = Math.sin((t - no) * 22) * 1.3 * (t > no - 0.08 && t < no + 0.5 ? 1 : 0); s.arms = { L: { mode: 'akimbo' }, R: { mode: 'akimbo' } }; s.expr = { brow: 0.8, smile: -0.2 }; }
      else { const tom = wd('l12', 'tomen'); s.arms = { L: { mode: 'rest' }, R: t > wd('l12', 'orden') - 0.1 ? { mode: 'point', target: V(WH.x + 10, LY + 2, WH.z + 34), amt: ramp(t, wd('l12', 'orden') - 0.1, wd('l12', 'orden') + 0.2) } : { mode: 'rest' } }; s.lookAt = V(WH.x + 10, LY + 1.8, WH.z + 34); s.expr = { brow: 0.9, open: t > tom ? 0.2 : 0 }; }
      put(wilson, s);
    }
    if (shot === 'land' || shot === 'months') {
      const land = shot === 'land'; const u = clamp((t - S.land) / 2.2);
      marines.forEach((c, i) => {
        let pos;
        if (land) pos = V(VX + (i % 2 ? -0.9 : 0.9), LY, lerp(17, 4, u) + Math.floor(i / 2) * 1.6);
        else pos = V(VX + 9 + i * 1.6, LY, -6.5 - (i % 2) * 0.8);
        put(c, base(pos, land ? pos.clone().add(V(0, 0, -6)) : pos.clone().add(V(-3, 0, 6)), { walking: land ? 1 : 0, walkPhase: t * 8 + i, rifle: land ? 'port' : 'shoulder', blink: blinkAt(t, i + 20), expr: { brow: 0.4 } }));
      });
    }
    if (shot === 'cadets') {
      cadets.forEach((c, i) => {
        const pos = V(VX + 40 + i * 2.1, LY, -12.5 - (i % 2) * 1.2);
        const fireK = Math.max(...tCadFire.map((f) => (t > f + i * 0.07 && t < f + i * 0.07 + 0.12 ? 1 : 0)));
        put(c, base(pos, V(pos.x - 12, LY + 1.4, pos.z + 4), { rifle: 'aim', arms: { L: { mode: 'aim' }, R: { mode: 'aim' } }, lean: -fireK * 0.08, expr: { brow: 0.8 }, blink: blinkAt(t, i + 30) }));
      });
    }
    return st;
  }

  // ---------- subtítulos y carteles ----------
  const chunks = [];
  for (const l of timeline.lines) {
    const ws = l.words.map((w) => ({ ...w }));
    for (let i = 0; i < ws.length;) {
      const a = ws[i], b = ws[i + 1];
      const pair = b && a.w.length + b.w.length <= 12 && !/[.,:!?]$/.test(a.w);
      const words = pair ? [a, b] : [a]; i += words.length;
      chunks.push({ text: words.map((w) => w.w).join(' '), s: a.s, e: words[words.length - 1].e });
    }
  }
  chunks.forEach((c, i) => { const n = chunks[i + 1]; c.end = n ? Math.min(n.s, c.e + 0.45) : c.e + 0.8; });
  const label = (txt, x, y, s, alpha, bg = 'rgba(15,12,20,0.85)') => {
    if (alpha <= 0) return; octx.save(); octx.globalAlpha = alpha; octx.font = `900 ${42 * s}px Montserrat`; const w = octx.measureText(txt).width + 44 * s, h = 70 * s;
    octx.fillStyle = bg; octx.beginPath(); octx.roundRect(x - w / 2, y - h / 2, w, h, h / 2); octx.fill();
    octx.fillStyle = '#ffffff'; octx.textAlign = 'center'; octx.textBaseline = 'middle'; octx.fillText(txt, x, y + 2 * s); octx.restore();
  };
  const bigText = (txt, x, y, size, alpha = 1, color = '#ffffff') => {
    if (alpha <= 0) return; octx.save(); octx.globalAlpha = alpha; octx.font = `900 ${size}px Montserrat`; octx.textAlign = 'center'; octx.textBaseline = 'middle'; octx.lineJoin = 'round';
    octx.lineWidth = size * 0.17; octx.strokeStyle = '#0d0b10'; octx.shadowColor = 'rgba(0,0,0,0.35)'; octx.shadowBlur = 8 * scale; octx.shadowOffsetY = 3 * scale;
    octx.strokeText(txt, x, y); octx.shadowColor = 'transparent'; octx.fillStyle = color; octx.fillText(txt, x, y); octx.restore();
  };
  const nameTags = { mayo: ['ALMIRANTE MAYO', 'EE. UU.'], huerta: ['VICTORIANO HUERTA', 'MÉXICO'], wilson: ['WOODROW WILSON', 'EE. UU.'], ypi: ['VAPOR ALEMÁN "YPIRANGA"', ''] };

  // cielo: tarde tropical; time-lapse de 7 meses en su plano
  function skyAt(t) {
    if (t >= S.months && t < S.mayo2) {
      const ph = (t - S.months) * Math.PI * 2 * 2.4 + 0.9; const el = Math.sin(ph); const az = ph;
      const day = 0.35 + 0.65 * smooth((el + 0.35) / 0.55);
      return { dir: V(Math.cos(az) * 0.8, Math.max(-0.4, el), Math.sin(az) * 0.4 + 0.6).normalize(), day, warm: 1 - smooth(Math.abs(el) * 3) };
    }
    const late = t >= S.end ? 0.55 : 0; // atardecer en el final
    const elev = THREE.MathUtils.degToRad(late ? 22 : 46);
    const d = V(0.55, 0, 0.75).normalize().multiplyScalar(Math.cos(elev)); d.y = Math.sin(elev); return { dir: d.normalize(), day: 1, warm: late };
  }

  // ---------- un subcuadro 3D ----------
  function renderScene(t, camOverride) {
    const SK = skyAt(t); const sunDir = SK.dir, day = SK.day;
    sun.intensity = lerp(0, 3.3, day); sun.color.set(hexLerp('#fff0d2', '#ff9d52', SK.warm));
    hemi.color.set(hexLerp('#26345e', '#d6ebff', day)); hemi.groundColor.set(hexLerp('#1a2030', '#8a9a6f', day)); hemi.intensity = lerp(0.8, 1.15, day);
    fill.position.copy(sunDir).multiplyScalar(-50).add(V(0, 30, 0)); fill.intensity = lerp(0.15, 0.35, day);
    const su = sky.material.uniforms; su.sunDir.value.copy(sunDir);
    su.top.value.set(hexLerp('#14245a', '#2b78e4', day)); su.mid.value.set(hexLerp(hexLerp('#1c2a50', '#cfe8ff', day), '#ffb070', SK.warm * 0.6)); su.bottom.value.set(su.mid.value);
    su.sunColor.value.set(hexLerp('#fff6d8', '#ffb060', SK.warm)); su.glow.value = 1 + SK.warm;
    scene.fog.color.copy(su.mid.value);
    const months = t >= S.months && t < S.mayo2;
    clouds.children.forEach((c) => { c.material.color.set(hexLerp('#3a4870', '#ffffff', day)); c.position.x = c.userData.base.x + (months ? (t - S.months) * 160 : t * 4) * c.userData.speed; });
    sea.update(t); flags.forEach((f) => f.update(t, 1));
    // barcos: cabeceo suave, el Ypiranga avanza
    dolphin.rotation.z = Math.sin(t * 0.9) * 0.012; dolphin.position.y = Math.sin(t * 0.7) * 0.12;
    ships.forEach((s, i) => { s.rotation.z = Math.sin(t * 0.6 + i) * 0.006; s.position.y = Math.sin(t * 0.5 + i) * 0.15; });
    ypi.position.copy(ypiPos(t)); ypi.rotation.z = Math.sin(t * 0.8) * 0.01;
    tBoat.userData.row(t, shotAt(t) === 'row' ? 1 : 0); [lb1, lb2].forEach((b, i) => { b.position.y = Math.sin(t * 1.3 + i) * 0.08; });
    for (const s of stacks) { s.ship.updateMatrixWorld(); s.fs.userData.update(t + s.top.x * 0.01, s.ship.localToWorld(s.top.clone()), V(-0.9, 0, 0.35), s.ship === dolphin ? 0.7 : 1); }
    // humo de cañonazos
    gunSmokes.forEach((g, i) => { const c = fortGuns[i]; const at = c.localToWorld(c.userData.muzzle.clone()); g.userData.update(lastEv(smokeEvents(i), t), at, V(0, 0, 1), 1.6); });
    shipSmokes.forEach((g, i) => { const s = ships[0]; s.updateMatrixWorld(); const at = s.localToWorld(V(i ? -60 : 62, s.userData.deckY + 3, i ? 2 : -2)); const dir = s.localToWorld(V(i ? -100 : 100, 0, 0)).sub(s.position).setY(0).normalize(); dir.applyAxisAngle(V(0, 1, 0), i ? -1.0 : 1.0); g.userData.update(lastEv(shipEvents[i], t), at, dir, 4); });
    rifleSmokes.forEach((g, i) => { const c = cadets[i]; const at = c.group.position.clone().add(V(-1.0, 1.45, 0.3)); g.userData.update(shotAt(t) === 'cadets' ? lastEv(tCadFire.map((f) => f + i * 0.07), t) : 99, at, V(-1, 0, 0.3).normalize(), 0.35); });
    // fuerte: retroceso de los cañones
    fortGuns.forEach((c, i) => { const a = lastEv(smokeEvents(i), t); c.userData.barrel.position.z = a >= 0 && a < 0.5 ? -Math.exp(-a * 9) * 0.5 : 0; });

    const c = camOverride ? { p: V(...camOverride.p), l: V(...camOverride.l), fov: camOverride.fov || 50, shot: camOverride.shot || shotAt(t) } : camAt(t);
    const hand = V(Math.sin(t * 0.9) * 0.03, Math.sin(t * 1.3 + 1) * 0.025, Math.cos(t * 0.7) * 0.03);
    const boom = Math.max(...[...salvo, tMx, tBoth].map((e) => (t > e && t < e + 0.5 ? Math.exp(-(t - e) * 9) : 0)));
    const kick = Math.max(boom * (c.shot === 'fortFire' ? 0.14 : c.shot === 'salute' ? 0.12 : 0.05), c.shot === 'arrest' ? Math.exp(-(t - S.arrest) * 6) * 0.08 : 0, c.shot === 'cadets' ? Math.max(...tCadFire.map((f) => (t > f && t < f + 0.4 ? Math.exp(-(t - f) * 10) : 0))) * 0.06 : 0);
    hand.add(V(Math.sin(t * 61), Math.sin(t * 47 + 2), 0).multiplyScalar(kick * (c.shot === 'both' ? 4 : 1)));
    camera.position.copy(c.p).add(hand); camera.lookAt(c.l.clone().add(hand)); camera.fov = c.fov; camera.updateProjectionMatrix();
    const focus = c.l.clone(); focus.y = 0; const toF = focus.clone().sub(camera.position.clone().setY(0)); if (toF.length() > 60) focus.copy(camera.position.clone().setY(0).add(toF.setLength(60)));
    sun.target.position.copy(focus); sun.position.copy(focus).addScaledVector(sunDir.y > 0.02 ? sunDir : V(0, 1, 0), 250); sun.target.updateMatrixWorld();
    // moneda del gancho
    const tc = wd('l01', 'gastar') - 0.1; coin.visible = c.shot === 'hook' && t > tc;
    if (coin.visible) { const fwd = c.l.clone().sub(c.p).normalize(); const pop = ramp(t, tc, tc + 0.25); const k2 = 1 + 0.25 * Math.sin(Math.min(1, (t - tc) / 0.25) * Math.PI);
      coin.position.copy(camera.position).addScaledVector(fwd, 9).add(V(0, lerp(-3, 0.2, smooth(pop)), 0)); coin.lookAt(camera.position); coin.rotateY(Math.PI * 4 * smooth((t - tc) / (wd('l01', 'peso') + 0.15 - tc))); coin.scale.setScalar(1.6 * pop * k2); }
    // personajes
    const cs = placeChars(t, c.shot);
    for (const [ch, s] of cs) ch.update(s, camera, sunDir);
    renderer.render(scene, camera);
    return { c, months };
  }

  // ---------- frame: subcuadros (desenfoque de movimiento) + composición ----------
  const SHUTTER = 1 / 60;
  const cutTimes = shots.map((s) => s.t).filter((x) => x > 0);
  function frame(t, camOverride) {
    const near = shots.find((s) => s.t > 0 && Math.abs(t - s.t) < 0.25 && s.into !== 'cut');
    const K = camOverride ? 1 : near ? 7 : 3; const shutter = near ? SHUTTER * 1.6 : SHUTTER;
    let info;
    for (let k = 0; k < K; k++) {
      const tk = K === 1 ? t : t - shutter / 2 + (shutter * k) / (K - 1);
      const tt = cutTimes.some((c) => shots.find((s) => s.t === c).into !== 'whip' && t >= c && tk < c) ? t : tk; // no mezclar planos en cortes secos
      info = renderScene(tt, camOverride);
      actx.globalAlpha = 1 / (k + 1); actx.drawImage(glCanvas, 0, 0);
    }
    actx.globalAlpha = 1;
    const { c, months } = info; const sh = c.shot;
    octx.filter = 'saturate(1.18) contrast(1.06)'; octx.drawImage(acc, 0, 0); octx.filter = 'none';
    const vg = octx.createRadialGradient(RW / 2, RH / 2, RH * 0.36, RW / 2, RH / 2, RH * 0.78);
    vg.addColorStop(0, 'rgba(10,15,30,0)'); vg.addColorStop(1, 'rgba(10,15,30,0.24)'); octx.fillStyle = vg; octx.fillRect(0, 0, RW, RH);
    // destellos de transición y fogonazos
    const flashT = shots.filter((s) => s.into === 'flash').map((s) => s.t);
    const fl = Math.max(0, ...flashT.map((f) => 1 - Math.abs(t - f) / 0.16)); if (fl > 0) { octx.fillStyle = `rgba(255,252,240,${fl})`; octx.fillRect(0, 0, RW, RH); }
    const muzz = sh === 'fortFire' || sh === 'both' ? Math.max(...[tMx, tBoth].map((e) => (t > e && t < e + 0.08 ? 0.35 * (1 - (t - e) / 0.08) : 0))) : 0;
    if (muzz > 0) { octx.fillStyle = `rgba(255,236,200,${muzz})`; octx.fillRect(0, 0, RW, RH); }
    // carteles
    if (sh === 'tamp') { const a = ramp(t, S.tamp + 0.15, S.tamp + 0.35); bigText('ABRIL 1914', RW / 2, RH * 0.17, 112 * scale * (1 + 0.1 * Math.max(0, 1 - (t - wd('l03', 'abril')) / 0.12)), a); label('TAMPICO, MÉXICO', RW / 2, RH * 0.17 + 105 * scale, scale, ramp(t, wd('l03', 'tampico') - 0.05, wd('l03', 'tampico') + 0.1)); }
    if (sh === 'release') label('MINUTOS DESPUÉS', RW / 2, RH * 0.14, scale, ramp(t, S.release + 0.1, S.release + 0.25));
    if (nameTags[sh]) { const st = shots.find((s) => s.id === sh).t; const a = ramp(t, st + 0.12, st + 0.3); label(nameTags[sh][0], RW / 2, RH * 0.14, scale, a); if (nameTags[sh][1]) label(nameTags[sh][1], RW / 2, RH * 0.14 + 78 * scale, scale * 0.8, a, 'rgba(178,34,52,0.9)'); }
    if (sh === 'land') label('21 DE ABRIL DE 1914', RW / 2, RH * 0.14, scale, ramp(t, S.land + 0.1, S.land + 0.3));
    if (sh === 'months') { const u = ramp(t, S.months + 0.1, wd('l15', 'meses') + 0.1); const m = Math.max(1, Math.round(1 + 6 * u)); bigText(`${m} ${m === 1 ? 'MES' : 'MESES'}`, RW / 2, RH * 0.18, 130 * scale * (1 + 0.05 * Math.sin(t * 40) * (u > 0 && u < 1 ? 1 : 0)), ramp(t, S.months, S.months + 0.12)); label('VERACRUZ OCUPADA', RW / 2, RH * 0.18 + 115 * scale, scale, ramp(t, S.months + 0.2, S.months + 0.35)); }
    if (sh === 'salute') { const n = salvo.filter((e) => e <= t).length; if (n > 0) { const age = t - salvo[n - 1]; bigText(String(n), RW / 2, RH * 0.2, 190 * scale * (1 + 0.25 * Math.max(0, 1 - age / 0.1)), 1); } label('CAÑONAZOS', RW / 2, RH * 0.2 + 135 * scale, scale, ramp(t, S.salute + 0.2, S.salute + 0.4)); }
    if (sh === 'both') { const a = ramp(t, tBoth - 0.05, tBoth + 0.1); label('¡AL MISMO TIEMPO!', RW / 2, RH * 0.14, scale, a); }
    const fade = ramp(t, DUR - 0.5, DUR); if (fade > 0) { octx.fillStyle = `rgba(0,0,0,${fade})`; octx.fillRect(0, 0, RW, RH); }
    const ch = chunks.find((k) => t >= k.s - 0.03 && t < k.end);
    if (ch) { const age = t - ch.s; const pop = 1 + 0.12 * Math.max(0, 1 - age / 0.1) * (age > 0 ? 1 : 0); bigText(ch.text, RW / 2, RH * 0.7, 64 * scale * pop); }
  }
  return { frame, canvas: out, duration: DUR, S };
}
