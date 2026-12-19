// Director del corto: arma la escena, mueve cámara y personajes según la narración y compone subtítulos.
import * as THREE from 'three';
import { clamp, lerp, ramp, smooth, smoother, keyed, hexLerp } from './util.js';
import * as W from './world.js';
import { Character } from './characters.js';

const WIDTH = 1080, HEIGHT = 1920;
const V = (x, y, z) => new THREE.Vector3(x, y, z);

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

  await document.fonts.load('900 100px Montserrat'); // las texturas pintadas usan la tipografía
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, RW / RH, 0.1, 6000);
  const sky = W.makeSky(); scene.add(sky);
  scene.fog = new THREE.Fog('#cfe8ff', 160, 1500);
  const hemi = new THREE.HemisphereLight('#d6ebff', '#7f9a4f', 1.15); scene.add(hemi);
  const sun = new THREE.DirectionalLight('#fff0d2', 3.4); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03; sun.shadow.radius = 3;
  const sc = sun.shadow.camera; sc.left = -32; sc.right = 32; sc.top = 32; sc.bottom = -32; sc.near = 1; sc.far = 260;
  scene.add(sun, sun.target);
  const fill = new THREE.DirectionalLight('#a8c4ff', 0.3); scene.add(fill); // relleno frío: sombras azul-violeta, nunca negras

  // los puestos de estacionamiento se registran primero para que el pasto y los árboles los respeten
  const spots = []; let num = 11;
  for (const z of [44, 72, 100, 128]) for (const x of [-15, 15]) { const s = W.makeParkingSpot(num++, x, z); s.position.set(x, 0.025, z); spots.push(s); }
  W.makeGround(scene); spots.forEach((s) => scene.add(s));
  const grass = W.makeGrass(scene);
  W.makeTrees(scene);
  W.makeDressing(scene);
  const dust = W.makeDust(); scene.add(dust);
  const jeep = W.makeJeep(); jeep.position.set(23.5, 0, -1.5); jeep.rotation.y = -0.7; scene.add(jeep);
  const clouds = W.makeClouds(scene);
  const bomber = W.makeBomber({ seed: 7 }); scene.add(bomber);
  const chocks = W.makeChocks(); chocks.position.set(3.0, 0, 4.3); scene.add(chocks);
  const chocks2 = W.makeChocks(); chocks2.position.set(3.0, 0, -4.3); scene.add(chocks2);
  const hangar = W.makeHangar(); hangar.position.set(-42, 0, -22); hangar.rotation.y = 0.5; scene.add(hangar);
  const tower = W.makeTower(); tower.position.set(40, 0, -40); scene.add(tower);
  const plates = W.makeArmorStack(); plates.position.set(11.6, 0, 11.8); plates.rotation.y = -0.6; scene.add(plates);
  const tent = W.makeTent(); tent.position.set(-12.5, 0, 24); scene.add(tent);
  const cots = [21.0, 23.2, 25.4, 27.6].map((z, i) => { const c = W.makeCot(i === 3); c.position.set(-13.6, 0, z); scene.add(c); return c; });
  const sock = W.makeWindsock(); sock.position.set(26, 0, 26); scene.add(sock);
  const truck = W.makeFuelTruck(); truck.position.set(-20, 0, -8); truck.rotation.y = 0.9; scene.add(truck);
  // estacionamientos casi todos vacíos: solo dos aviones volvieron
  for (const [x, z] of [[-15, 72], [15, 128]]) { const p = W.makeBomber({ holes: false }); p.position.set(x, 0, z); p.rotation.y = Math.PI / 2; scene.add(p); }
  const p3 = W.makeBomber({ holes: false }); p3.position.set(-60, 0, 20); p3.rotation.y = -0.3; scene.add(p3);
  // avión que vuelve, con un motor humeando
  const lander = W.makeBomber({ holes: false }); scene.add(lander);
  const smoke = W.makeSmoke(46); scene.add(smoke);

  // personajes
  const wald = new Character({ hair: '#2e231c', jacket: '#6f6a5d', pants: '#4a463e', tie: '#6b2430', glasses: true, mustache: true, headR: 0.26 });
  const officer = new Character({ cap: true, jacket: '#55502f', pants: '#a3957a', shirt: '#c9b98f', tie: '#6b6142', belt: '#5b3a1e', ribbons: true, button: '#c9a43a', headR: 0.25, capColor: '#55502f' });
  const pat = [
    new Character({ gown: '#cfdbe0', hair: '#7a4f2a', bandage: 'both', pants: '#cfdbe0', shoes: '#ffffff', headR: 0.24 }),
    new Character({ gown: '#cfdbe0', hair: '#1f1a16', bandage: 'one', pants: '#cfdbe0', shoes: '#4b3a2a', headR: 0.24, hairStyle: 'side' }),
    new Character({ gown: '#cfdbe0', hair: '#c49a4a', bandage: 'both', pants: '#cfdbe0', shoes: '#ffffff', headR: 0.24 }),
  ];
  // tripulación de fondo para que el aeródromo esté vivo
  const crew = [
    { c: new Character({ cap: true, capColor: '#2f5c9e', jacket: '#2f5c9e', pants: '#2f5c9e', shirt: '#2f5c9e', tie: '#2f5c9e', headR: 0.24 }), pos: V(-16.4, 0, -5.2), st: { arms: { L: { mode: 'rest' }, R: { mode: 'reach', target: V(-18.2, 1.5, -6.4) } }, lookAt: V(-19, 1.4, -7) } },
    { c: new Character({ jacket: '#c58b3c', pants: '#5a4630', shirt: '#f2efe6', tie: '#7a2a2a', hair: '#7a4f2a', headR: 0.24 }), pos: V(19.6, 0.06, -4.7), st: { sit: 1, arms: { L: { mode: 'lap' }, R: { mode: 'lap' } }, lookAt: V(10, 1, 0) } },
    { c: new Character({ cap: true, capColor: '#4f7a3a', jacket: '#4f7a3a', pants: '#4f7a3a', shirt: '#4f7a3a', tie: '#4f7a3a', headR: 0.24 }), pos: V(9.2, 0, -12.6), st: { arms: { L: { mode: 'akimbo' }, R: { mode: 'akimbo' } }, lookAt: V(7.5, 0.8, -13.5) } },
    { c: new Character({ jacket: '#2f5c9e', pants: '#2f5c9e', shirt: '#2f5c9e', tie: '#2f5c9e', hair: '#1f1a16', headR: 0.24 }), pos: V(-9.5, 0, 70.5), st: { arms: { L: { mode: 'rest' }, R: { mode: 'up' } }, lookAt: V(-15, 2, 72) } },
  ];
  for (const c of [wald, officer, ...pat, ...crew.map((k) => k.c)]) scene.add(c.group);

  // ---------------- tiempos tomados de la narración ----------------
  const L = Object.fromEntries(timeline.lines.map((l) => [l.id, l]));
  const T = (id) => L[id].start, E = (id) => L[id].end;
  const word = (id, i) => L[id].words[i < 0 ? L[id].words.length + i : i];
  const DUR = timeline.duration;

  // ventanas de diálogo para mover la boca de cada personaje
  const wins = {
    officer: [[T('mock2'), E('mock2')], [word('tail', 0).s, word('tail', 2).e], [word('fus', 0).s, word('fus', 2).e], [word('laugh', 4).s, E('laugh')]],
    wald: [[word('no1', -1).s, E('no1')], [word('tail', 3).s, E('tail')], [word('fus', 3).s, E('fus')], [word('eng1', -1).s, E('eng1')]],
  };
  const envAt = (t) => { const i = Math.floor(t * env.fps); return env.v[clamp(i, 0, env.v.length - 1)] || 0; };
  const talking = (who, t) => wins[who].some(([a, b]) => t >= a - 0.02 && t <= b + 0.02) ? clamp(envAt(t) * 1.6, 0, 1) : 0;
  const blinkAt = (t, seed) => { const p = (t + seed * 1.37) % 3.7; return p < 0.12 ? Math.sin((p / 0.12) * Math.PI) : 0; };

  // ---------------- cámara: una sola toma que flota todo el tiempo ----------------
  const camKeys = [
    { t: 0.0, p: [-1.2, 2.7, 13.4], l: [1.4, 1.75, 10.6], fov: 42 },
    { t: 2.6, p: [2.6, 2.55, 10.4], l: [8.8, 1.45, 8.3], fov: 42 },
    { t: T('hook2') - 0.1, p: [12.6, 1.6, 10.6], l: [7.6, 1.55, 8.4], fov: 40 },
    { t: E('hook2') - 0.3, p: [5.6, 3.0, 11.8], l: [2.3, 1.9, 8.6], fov: 40 },
    { t: T('setup1') + 1.6, p: [30, 13, 25], l: [0, 1.5, -6], fov: 44 },
    { t: E('setup1'), p: [24, 7, 18], l: [6, 3, -75], fov: 40 },
    { t: T('setup2') + 0.6, p: [14.4, 1.45, 14.2], l: [11.3, 0.9, 11.4], fov: 40 },
    { t: E('setup2') - 0.2, p: [15.2, 1.8, 12.6], l: [10.4, 1.25, 10.2], fov: 42 },
    { t: T('mock1') + 0.4, p: [17.5, 2.3, 8.6], l: [9.8, 1.5, 8.3], fov: 44 },
    { t: E('mock1') - 0.1, p: [5.5, 4.4, 13.8], l: [1.2, 1.7, 9.6], fov: 46 },
    { t: T('mock2') + 0.5, p: [13.1, 1.6, 7.0], l: [9.8, 1.35, 7.3], fov: 36 },
    { t: T('no1') + 0.3, p: [12.6, 1.6, 10.2], l: [9.8, 1.4, 9.5], fov: 36 },
    { t: T('tail') + 0.5, p: [-4.5, 3.4, 8.0], l: [-9.6, 3.2, 1.2], fov: 42 },
    { t: T('fus') + 0.5, p: [1.0, 3.8, 9.8], l: [-3.0, 2.3, 0.8], fov: 44 },
    { t: T('eng1') + 0.5, p: [11.4, 2.1, 12.0], l: [6.8, 1.6, 7.0], fov: 42 },
    { t: E('eng1') - 0.3, p: [9.0, 3.6, 6.4], l: [3.6, 1.9, 4.3], fov: 50, keep: true },
    { t: T('laugh') + 0.5, p: [13.2, 1.55, 6.2], l: [9.8, 1.35, 7.3], fov: 36 },
    { t: T('mira') + 0.2, p: [12.2, 1.6, 11.1], l: [9.8, 1.48, 9.4], fov: 34 },
    { t: T('hosp1') + 1.4, p: [-4.5, 3.2, 20.5], l: [-13.0, 1.0, 23.5], fov: 42 },
    { t: E('hosp1') - 0.4, p: [-8.8, 1.45, 23.2], l: [-13.4, 0.95, 23.4], fov: 38 },
    { t: T('hosp2') + 1.4, p: [-8.4, 2.0, 31.0], l: [-13.4, 0.75, 25.6], fov: 52, keep: true },
    { t: E('hosp2'), p: [-9.5, 1.75, 30.0], l: [-13.5, 0.7, 26.4], fov: 47, keep: true },
    { t: T('rev1') + 0.9, p: [15.5, 2.3, 14.2], l: [9.0, 1.8, 7.2], fov: 40 },
    { t: T('rev2') + 0.4, p: [14.0, 4.5, 13.0], l: [2, 3.5, 40], fov: 42 },
    { t: DUR, p: [0, 20, 22], l: [0, 1, 90], fov: 46 },
  ];
  // catmull-rom sobre las posiciones para que la cámara nunca frene en seco
  // lente gran angular y cámara más cerca: mismo encuadre del sujeto, más mundo alrededor
  for (const k of camKeys) {
    const P = V(...k.p), Lk = V(...k.l), d = P.distanceTo(Lk);
    if (k.keep) continue;
    if (d < 25) {
      const F2 = clamp(k.fov * 1.45, 52, 64); const ratio = Math.tan(k.fov * Math.PI / 360) / Math.tan(F2 * Math.PI / 360) * 0.9;
      k.p = Lk.clone().add(P.sub(Lk).multiplyScalar(ratio)).toArray(); k.fov = F2;
    } else k.fov = Math.min(k.fov * 1.25, 56);
  }
  const camCurve = new THREE.CatmullRomCurve3(camKeys.map((k) => V(...k.p)), false, 'centripetal');
  const lookCurve = new THREE.CatmullRomCurve3(camKeys.map((k) => V(...k.l)), false, 'centripetal');
  function camAt(t) {
    let i = 0; while (i < camKeys.length - 2 && camKeys[i + 1].t < t) i++;
    const a = camKeys[i], b = camKeys[i + 1]; const u = clamp((t - a.t) / (b.t - a.t));
    const e = smoother(u) * 0.8 + u * 0.2; // ligera inercia: no se detiene del todo entre claves
    const k = (i + e) / (camKeys.length - 1);
    return { p: camCurve.getPoint(k), l: lookCurve.getPoint(k), fov: lerp(a.fov, b.fov, smooth(u)) };
  }

  // ---------------- estados de personajes ----------------
  const W0 = V(8.8, 0, 8.4), W1 = V(10.6, 0, 10.9), W2 = V(9.9, 0, 9.5);
  const O0 = V(16.5, 0, 2.5), O1 = V(9.8, 0, 7.3);
  function walkPath(t, pts) { // pts: [[t,pos],...] -> pos, walking, phase
    if (t <= pts[0][0]) return { pos: pts[0][1].clone(), walking: 0, dist: 0 };
    let dist = 0;
    for (let i = 0; i < pts.length - 1; i++) {
      const [ta, pa] = pts[i], [tb, pb] = pts[i + 1]; const seg = pa.distanceTo(pb);
      if (t < tb) { const u = smooth((t - ta) / (tb - ta)); return { pos: pa.clone().lerp(pb, u), walking: seg > 0.05 ? clamp(Math.min(u, 1 - u) * 8, 0, 1) : 0, dist: dist + seg * u }; }
      dist += seg;
    }
    return { pos: pts[pts.length - 1][1].clone(), walking: 0, dist };
  }
  const engOuter = V(4.3, 1.9, 8.6), engInner = V(4.3, 1.85, 4.3);
  function waldState(t) {
    const w = walkPath(t, [[T('setup1') + 0.8, W0], [T('setup2') - 0.3, W1], [E('setup2') - 0.2, W1], [T('mock1') + 0.2, W2]]);
    const st = { pos: w.pos, walking: w.walking, walkPhase: w.dist * 3.2, shadowK: 1, clipboard: true, arms: { L: { mode: 'clip' }, R: { mode: 'clip' } } };
    st.lookAt = V(3, 1.6, 8.2); st.expr = { brow: 0.1, browUp: 0.6 }; st.tilt = -0.06;
    if (t > T('hook2') - 0.2 && t < E('hook2') + 0.6) { st.arms.R = { mode: 'point', target: engOuter, amt: ramp(t, T('hook2') - 0.2, T('hook2') + 0.3) }; st.expr = { brow: 0.35, smile: 0.15 }; }
    if (t > T('setup2') && t < E('setup2')) { const tap = Math.abs(Math.sin((t - T('setup2')) * 6)) * 0.05; st.arms.R = { mode: 'reach', target: V(11.6, 0.95 + tap, 11.8) }; st.lookAt = V(11.6, 0, 11.8); st.expr = { brow: -0.2, browUp: 0.5 }; }
    if (t > T('mock1')) { st.lookAt = officerPos(t); st.expr = { brow: 0.15 }; }
    if (t > T('mock1') && t < T('no1')) st.lookAt = V(2, 1.8, 11);
    const shakeWin = [[T('no1'), E('no1') + 0.3], [word('tail', 3).s - 0.1, E('tail') + 0.2], [word('fus', 3).s - 0.1, E('fus') + 0.2]];
    for (const [a, b] of shakeWin) if (t > a && t < b) { st.shake = Math.sin((t - a) * 16) * Math.sin(clamp((t - a) / (b - a)) * Math.PI); st.expr = { brow: 0.45 }; }
    if (t > T('eng1') - 0.1 && t < T('laugh') + 0.3) {
      const a = T('eng1'); const tgt = engInner.clone().lerp(engOuter, ramp(t, a + 1.6, a + 2.3));
      st.arms.R = { mode: 'point', target: tgt, amt: ramp(t, a - 0.1, a + 0.4) }; st.lookAt = tgt; st.expr = { brow: 0.35, smile: 0.2 };
    }
    if (t > T('laugh')) { st.expr = { brow: -0.1, browUp: 0.3 }; st.lookAt = officerPos(t); }
    if (t > T('mira') - 0.1) { st.lookAt = V(14, 1.6, 12); st.expr = { brow: 0.2, smile: 0.25 }; st.arms.R = { mode: 'up' }; st.tilt = 0.05; }
    if (t > E('mira') + 0.8) st.arms.R = { mode: 'clip' };
    if (t > T('rev1')) { st.lookAt = V(16, 1.6, 15); st.expr = { brow: -0.35, browUp: 0.2 }; st.arms.R = { mode: 'chin' }; }
    st.talk = talking('wald', t); st.blink = blinkAt(t, 1);
    return st;
  }
  function officerPos(t) { return walkPath(t, [[T('mock1') - 2.6, O0], [T('mock1') + 0.5, O1]]).pos; }
  function officerState(t) {
    const w = walkPath(t, [[T('mock1') - 2.6, O0], [T('mock1') + 0.5, O1]]);
    const st = { pos: w.pos, walking: w.walking, walkPhase: w.dist * 3.2, shadowK: 1, arms: { L: { mode: 'akimbo' }, R: { mode: 'rest' } } };
    st.lookAt = W2; st.expr = { brow: 0.3, smile: 0.35, smirk: 1 };
    if (w.walking > 0) st.arms = { L: { mode: 'rest' }, R: { mode: 'rest' } };
    if (t > T('mock1') + 0.2 && t < E('mock2')) { st.arms.R = { mode: 'point', target: V(1.5, 1.9, 12), amt: ramp(t, T('mock1') + 0.2, T('mock1') + 0.6) }; st.lookAt = V(2, 1.8, 11); }
    if (t > T('mock2')) st.lookAt = W2;
    if (t > T('tail') - 0.1 && t < word('tail', 3).s) st.arms.R = { mode: 'point', target: V(-10, 3.6, 0), amt: ramp(t, T('tail') - 0.1, T('tail') + 0.3) };
    if (t > T('fus') - 0.1 && t < word('fus', 3).s) st.arms.R = { mode: 'point', target: V(-3, 2.2, 1.2), amt: ramp(t, T('fus') - 0.1, T('fus') + 0.3) };
    if (t > T('eng1') && t < T('laugh')) { st.expr = { brow: -0.3, browUp: 0.8, wide: 1, open: 0.15 }; st.lookAt = engInner; }
    if (t > T('laugh') - 0.1 && t < T('mira')) {
      const k = (t - T('laugh')); st.arms = { L: { mode: 'belly' }, R: { mode: 'belly' } };
      st.expr = { happy: 1, smile: 1, open: 0.5 + 0.4 * Math.abs(Math.sin(k * 11)) }; st.bounce = Math.abs(Math.sin(k * 11)) * 0.03; st.lean = -0.08 + Math.sin(k * 5.5) * 0.05;
      st.tilt = -0.15;
    }
    st.talk = st.expr.happy ? 0 : talking('officer', t); st.blink = blinkAt(t, 2.2);
    return st;
  }
  const patPos = [V(-13.25, 0, 21.0), V(-13.25, 0, 23.2), V(-13.25, 0, 25.4)];
  function patientState(i, t) {
    const st = { pos: patPos[i], sit: 1, sitDir: i === 1 ? -1 : 1, shadowK: 0.6, arms: { L: { mode: 'lap' }, R: { mode: 'lap' } } };
    st.lookAt = V(-6, 1, patPos[i].z + (i - 1) * 2);
    st.expr = [{ brow: -0.4, smile: -0.4 }, { brow: -0.2, smile: -0.2, browUp: 0.3 }, { brow: -0.5, smile: -0.5 }][i];
    if (i === 2 && t > T('hosp1') + 2) st.arms.R = { mode: 'point', target: V(-13.25, 0.2, 25.4), amt: 0.4 };
    st.tilt = [0.08, -0.05, 0.1][i]; st.blink = blinkAt(t, 3 + i);
    return st;
  }

  // ---------------- subtítulos: 1-2 palabras, palabra clave en amarillo ----------------
  const yellow = new Set(['1943', 'ninguno.', 'Wald.', 'Wald', 'Segunda', 'Guerra', 'Mundial,', 'blindaje', 'alas,', 'no!', 'cola?', 'fuselaje?', 'motores.', 'Acá!', '¡Acá!', 'hospital:', 'corazón.', 'hospital.', 'vuelto.', 'nunca', 'volvieron.', 'Mirá.', '¡no!']);
  const chunks = [];
  for (const l of timeline.lines) {
    let ws = l.words.map((w) => ({ ...w }));
    // "mil novecientos cuarenta y tres" se lee 1943
    const i0 = ws.findIndex((w) => w.w === 'mil');
    if (i0 >= 0) ws.splice(i0, 5, { w: '1943,', s: ws[i0].s, e: ws[i0 + 4].e });
    for (let i = 0; i < ws.length;) {
      const a = ws[i], b = ws[i + 1];
      const pair = b && (a.w.length + b.w.length <= 11) && !/[.,:!?]$/.test(a.w);
      const words = pair ? [a, b] : [a]; i += words.length;
      chunks.push({ text: words.map((w) => w.w).join(' '), s: a.s, e: words[words.length - 1].e, hi: words.some((w) => yellow.has(w.w.replace(/^[¿¡]/, '')) || yellow.has(w.w)) });
    }
  }
  chunks.forEach((c, i) => { const n = chunks[i + 1]; c.end = n ? Math.min(n.s, c.e + 0.45) : c.e + 0.6; });
  const fontReady = document.fonts.load('900 100px Montserrat');

  // ---------------- render de un frame ----------------
  const tmp = new THREE.Vector3();
  function frame(t, camOverride) {
    // hora del día: atardecer que se vuelve crepúsculo
    const dk = ramp(t, T('rev2') - 1.2, DUR);
    const elev = THREE.MathUtils.degToRad(lerp(40, 9, dk));
    const sunDir = V(-0.3, 0, 1).normalize().multiplyScalar(Math.cos(elev)); sunDir.y = Math.sin(elev); sunDir.normalize();
    sun.color.set(hexLerp('#fff0d2', '#ffb35c', dk)); sun.intensity = lerp(3.4, 2.6, dk);
    hemi.color.set(hexLerp('#d6ebff', '#ffd2a0', dk)); hemi.groundColor.set(hexLerp('#7f9a4f', '#7a6a4a', dk)); hemi.intensity = lerp(1.15, 0.9, dk);
    fill.position.copy(sunDir).multiplyScalar(-50).add(V(0, 30, 0)); fill.intensity = lerp(0.3, 0.4, dk);
    const su = sky.material.uniforms; su.sunDir.value.copy(sunDir);
    su.top.value.set(hexLerp('#2b78e4', '#3a68c8', dk)); su.mid.value.set(hexLerp('#cfe8ff', '#ffd39a', dk)); su.bottom.value.set(hexLerp('#cfe8ff', '#ffd39a', dk));
    su.sunColor.value.set(hexLerp('#fff6d8', '#ffc070', dk)); su.glow.value = lerp(1, 2.2, dk);
    scene.fog.color.set(hexLerp('#cfe8ff', '#ffd39a', dk));
    renderer.toneMappingExposure = lerp(1.0, 0.98, dk);
    clouds.children.forEach((c) => { c.material.color.set(hexLerp('#ffffff', '#ffd9b8', dk)); c.position.x = c.userData.base.x + t * c.userData.speed * 4; });
    grass.update(t); dust.userData.update(t);
    const fl = tower.userData.flag.geometry.attributes.position; if (!fl.orig) fl.orig = fl.array.slice();
    for (let i = 0; i < fl.count; i++) { const x = fl.orig[i * 3] + 1.2; fl.setZ(i, Math.sin(x * 3 - t * 7) * 0.14 * x); } fl.needsUpdate = true;

    // cámara
    const c = camOverride ? { p: V(...camOverride.p), l: V(...camOverride.l), fov: camOverride.fov || 40 } : camAt(t);
    const hand = V(Math.sin(t * 0.9) * 0.025, Math.sin(t * 1.3 + 1) * 0.02, Math.cos(t * 0.7) * 0.025); // leve movimiento "a mano"
    camera.position.copy(c.p).add(hand); camera.lookAt(c.l); camera.fov = c.fov; camera.updateProjectionMatrix();
    // sol y caja de sombras siguiendo el foco de la cámara
    const focus = c.l.clone(); focus.y = 0; if (focus.length() > 60) focus.setLength(60);
    sun.target.position.copy(focus); sun.position.copy(focus).addScaledVector(sunDir, 120); sun.target.updateMatrixWorld();

    // avión que regresa: aterriza con un motor humeando
    const lt = t - (T('setup1') - 4.0);
    const lx = lerp(260, -80, clamp(lt / 10)), ly = Math.max(0, (lx + 10) * 0.08);
    lander.position.set(lx, ly, -75); lander.rotation.set(0, Math.PI, Math.max(0, Math.min(0.12, ly * 0.004)));
    lander.visible = lt > -0.5 && lt < 14;
    lander.userData.props.forEach((p) => (p.rotation.x = t * 40));
    smoke.children.forEach((s, i) => {
      const age = (i / smoke.children.length) * 2.4; const tt = lt - age; const sx = lerp(260, -80, clamp(tt / 10)); const sy = Math.max(0, (sx + 10) * 0.08);
      s.position.set(sx - 1.9 + age * 3, sy + 1.9 + age * 1.2, -75 - 4.3); const sz = 1.5 + age * 2.2; s.scale.set(sz, sz, 1);
      s.material.opacity = (lander.visible && tt > 0 ? 0.55 : 0) * (1 - age / 2.4);
    });

    // resaltar agujeros por grupo
    const H = bomber.userData.holes;
    const glow = { wing: ramp(t, T('mock1') + 0.4, T('mock1') + 0.9) * (1 - ramp(t, T('no1') + 0.3, T('tail'))),
      tail: ramp(t, T('tail'), T('tail') + 0.4) * (1 - ramp(t, E('tail'), T('fus') + 0.4)),
      fuselage: ramp(t, T('fus'), T('fus') + 0.4) * (1 - ramp(t, E('fus'), T('eng1') + 0.3)), engine: 0 };
    const all = ramp(t, T('rev1'), T('rev1') + 0.5) * (1 - ramp(t, E('rev1'), T('rev2') + 0.6));
    for (const g of ['wing', 'tail', 'fuselage']) for (const h of H[g]) if (h.ring) h.ring.material.opacity = Math.max(glow[g], all) * (0.75 + 0.25 * Math.sin(t * 8 + h.phase));
    sock.userData.sock.rotation.y = Math.sin(t * 1.3) * 0.15;

    // personajes
    wald.update(waldState(t), camera, sunDir);
    officer.update(officerState(t), camera, sunDir);
    officer.group.visible = t > T('mock1') - 2.7;
    pat.forEach((p, i) => p.update(patientState(i, t), camera, sunDir));
    crew.forEach((k, i) => k.c.update(Object.assign({ pos: k.pos, shadowK: 1, blink: blinkAt(t, 5 + i), expr: { brow: 0.1, smile: 0.1 }, bounce: i === 3 ? Math.abs(Math.sin(t * 4)) * 0.02 : 0 }, k.st), camera, sunDir));

    renderer.render(scene, camera);

    // composición final: viñeta + subtítulos
    octx.filter = 'saturate(1.22) contrast(1.05)'; octx.drawImage(glCanvas, 0, 0); octx.filter = 'none';
    const vg = octx.createRadialGradient(RW / 2, RH / 2, RH * 0.35, RW / 2, RH / 2, RH * 0.78);
    vg.addColorStop(0, 'rgba(10,15,30,0)'); vg.addColorStop(1, 'rgba(10,15,30,0.22)'); octx.fillStyle = vg; octx.fillRect(0, 0, RW, RH);
    const ch = chunks.find((k) => t >= k.s - 0.03 && t < k.end);
    if (ch) {
      // como en el canal: texto chico, blanco, en minúscula, con borde oscuro
      const age = t - ch.s; const pop = 1 + 0.1 * Math.max(0, 1 - age / 0.1) * (age > 0 ? 1 : 0);
      const fs = 64 * scale * pop; octx.save(); octx.translate(RW / 2, RH * 0.70); octx.font = `900 ${fs}px Montserrat`;
      octx.textAlign = 'center'; octx.textBaseline = 'middle'; octx.lineJoin = 'round';
      const txt = ch.text;
      octx.lineWidth = 11 * scale; octx.strokeStyle = '#0d0b10'; octx.shadowColor = 'rgba(0,0,0,0.35)'; octx.shadowBlur = 8 * scale; octx.shadowOffsetY = 3 * scale;
      octx.strokeText(txt, 0, 0); octx.shadowColor = 'transparent';
      octx.fillStyle = '#ffffff'; octx.fillText(txt, 0, 0); octx.restore();
    }
  }
  await fontReady;
  return { frame, canvas: out, duration: DUR };
}
