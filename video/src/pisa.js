// Director del clip "Torre de Pisa": planos cortos, transiciones (barrido, zambullida, flash),
// desenfoque de movimiento real (varios subcuadros por frame), time-lapse de un siglo,
// corte del suelo y un "¿y si...?" en sepia.
import * as THREE from 'three';
import { clamp, lerp, ramp, smooth, smoother, hexLerp } from './util.js';
import { makeSky, makeClouds } from './world.js';
import * as P from './pisa_world.js';
import { Character } from './characters.js';

const WIDTH = 1080, HEIGHT = 1920;
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const easeIn = (u) => u * u * u, easeOut = (u) => 1 - Math.pow(1 - u, 3);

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
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(50, RW / RH, 0.1, 6000);
  const sky = makeSky(); scene.add(sky);
  scene.fog = new THREE.Fog('#d4e9ff', 220, 1600);
  const hemi = new THREE.HemisphereLight('#d6ebff', '#7f9a4f', 1.1); scene.add(hemi);
  const sun = new THREE.DirectionalLight('#fff0d2', 3.3); sun.castShadow = true;
  sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.04; sun.shadow.radius = 4;
  const sc = sun.shadow.camera; sc.left = -75; sc.right = 75; sc.top = 75; sc.bottom = -75; sc.near = 1; sc.far = 400;
  scene.add(sun, sun.target);
  const fill = new THREE.DirectionalLight('#a8c4ff', 0.35); scene.add(fill);

  const ground = P.makePisaGround(scene);
  const grass = P.makePisaGrass(scene);
  P.makePisaTrees(scene);
  const clouds = makeClouds(scene);
  const tower = P.makeLeaningTower(); scene.add(tower); const TU = tower.userData;
  const duomo = P.makeDuomo(); duomo.position.set(-78, 0, -42); duomo.rotation.y = 0.12; scene.add(duomo);
  const bapt = P.makeBaptistery(); bapt.position.set(-190, 0, -60); scene.add(bapt);
  const walls = P.makeWalls(); walls.position.set(0, 0, -120); scene.add(walls);
  const site = P.makeSite(); scene.add(site); const SU = site.userData;
  const soil = P.makeSoil(); soil.visible = false; scene.add(soil);
  const dust = P.makeDustBurst(46); scene.add(dust);
  const puff = P.makeDustBurst(24); scene.add(puff);

  const builder = new Character({ gown: '#8a5a32', hair: '#3b2a20', mustache: true, pants: '#6b4a2b', shoes: '#3a2a1a', headR: 0.25, hairStyle: 'side' });
  const master = new Character({ gown: '#9e2b25', hair: '#9a9a9a', pants: '#9e2b25', shoes: '#2a2018', headR: 0.25, glasses: false, mustache: true });
  const wheelGuy = new Character({ gown: '#4f6f9e', hair: '#1f1a16', pants: '#4f6f9e', shoes: '#2a2018', headR: 0.23 });
  const tourists = [
    new Character({ jacket: '#e94f37', shirt: '#ffffff', tie: '#e94f37', pants: '#3a5f8f', shoes: '#f2f2f2', hair: '#c49a4a', headR: 0.24 }),
    new Character({ jacket: '#2fa36b', shirt: '#ffffff', tie: '#2fa36b', pants: '#e8dcc0', shoes: '#ffffff', hair: '#1f1a16', headR: 0.24, cap: true, capColor: '#f2c230' }),
  ];
  for (const c of [builder, master, wheelGuy, ...tourists]) scene.add(c.group);

  // ---------- tiempos ----------
  const L = Object.fromEntries(timeline.lines.map((l) => [l.id, l]));
  const T = (id) => L[id].start, E = (id) => L[id].end, DUR = timeline.duration;
  const wd = (id, w) => L[id].words.find((x) => x.w.replace(/[¡¿.,!?:]/g, '').toLowerCase().startsWith(w)).s;
  const tTorcer = wd('n1', 'torcer'), tSolo = wd('n1', 'solo'), tTres = wd('n1', 'tres'), tPisos = wd('n1', 'pisos');
  const tAbajo = wd('n4', 'abajo'), tSalvo = wd('n3', 'salv'), tSuelo = wd('n3', 'suelo');
  const C1 = tSolo - 0.35, C2 = T('b1') - 0.04, C3 = T('n2') - 0.06, C4 = T('n3') - 0.02, C5 = T('n4') - 0.12, C6 = E('n4') + 0.12;
  const envAt = (t) => { const i = Math.floor(t * env.fps); return env.v[clamp(i, 0, env.v.length - 1)] || 0; };
  const talk = (id, t) => (t >= T(id) - 0.02 && t <= E(id) + 0.02 ? clamp(envAt(t) * 1.7, 0, 1) : 0);
  const blinkAt = (t, seed) => { const p = (t + seed * 1.37) % 3.1; return p < 0.12 ? Math.sin((p / 0.12) * Math.PI) : 0; };

  // ---------- estado del mundo ----------
  const tFallStart = tAbajo - 0.32, tImpact = tAbajo + 0.12;
  function world(t) {
    const st = { era: t < C5 ? 'old' : t < C6 ? 'whatif' : 'now', level: 3, tilt: 0, settle: 0, cut: t >= C4 && t < C5 };
    if (st.era === 'old') {
      const k = ramp(t, tTorcer - 0.05, tTorcer + 0.45); const wob = Math.sin((t - tTorcer) * 14) * Math.exp(-Math.max(0, t - tTorcer) * 4) * 0.35 * (t > tTorcer ? 1 : 0);
      st.tilt = k * 2.2 + wob + ramp(t, C3, C4) * 0.5;
      if (st.cut) st.settle = ramp(t, tSuelo - 0.2, E('n3') + 0.1) * 1.4;
    } else if (st.era === 'whatif') {
      st.level = 3 + 5 * clamp((t - (C5 + 0.15)) / 0.9);
      st.tilt = 2.7 + ramp(t, C5 + 0.3, tFallStart) * 4.5;
      if (t > tFallStart) { const u = clamp((t - tFallStart) / (tImpact - tFallStart)); st.tilt = lerp(7.2, 86, easeIn(u)); if (t > tImpact) st.tilt = 86 - Math.abs(Math.sin((t - tImpact) * 18)) * 3 * Math.exp(-(t - tImpact) * 7); }
    } else { st.level = 8; st.tilt = 3.97; }
    return st;
  }
  // día y noche (time-lapse en el plano del siglo)
  function skyAt(t) {
    if (t >= C3 && t < C4) {
      const ph = (t - C3) * Math.PI * 2 * 2.1 + 0.6; const el = Math.sin(ph); const az = ph;
      const day = 0.35 + 0.65 * smooth((el + 0.35) / 0.55);
      return { dir: V(Math.cos(az) * 0.8, Math.max(-0.4, el), Math.sin(az) * 0.4 + 0.6).normalize(), day, warm: 1 - smooth(Math.abs(el) * 3) };
    }
    const elev = THREE.MathUtils.degToRad(t >= C6 ? 52 : 42);
    const d = V(-0.35, 0, 1).normalize().multiplyScalar(Math.cos(elev)); d.y = Math.sin(elev); return { dir: d.normalize(), day: 1, warm: 0 };
  }

  // ---------- planos ----------
  const BUILDER = V(13.4, 0, 14.2), MASTER = V(11.6, 0, 15.6);
  const shots = [
    { t: 0, cam: (u) => ({ p: V(lerp(34, 22, u), lerp(34, 9, u), lerp(58, 40, u)), l: V(0, lerp(4, 8, u), 0), fov: 50 }) },
    { t: C1, cam: (u) => ({ p: V(lerp(19, 17.5, u), lerp(1.3, 1.6, u), lerp(23, 21.5, u)), l: V(-2, lerp(5, 13, u), 0), fov: 60 }) },
    { t: C2, cam: (u) => ({ p: V(lerp(17.4, 16.9, u), 1.45, lerp(19.4, 18.8, u)), l: V(12.6, lerp(1.6, 1.9, u), 14.6), fov: lerp(58, 54, u) }) },
    { t: C3, cam: (u) => { const a = lerp(0.62, 0.9, u); return { p: V(Math.sin(a) * 78, 16, Math.cos(a) * 78), l: V(-4, 17, 0), fov: 52 }; } },
    { t: C4, cam: (u) => ({ p: V(lerp(2, 0, u), lerp(2, -1, u), lerp(100, 86, u)), l: V(0, lerp(10, 7, u), 0), fov: 58 }) },
    { t: C5, cam: (u) => ({ p: V(lerp(36, 32, u), lerp(9, 11, u), lerp(104, 98, u)), l: V(lerp(-8, -14, u), lerp(20, 16, u), 0), fov: 56 }) },
    { t: C6, cam: (u) => ({ p: V(lerp(30, 27, u), lerp(1.7, 1.9, u), lerp(44, 40, u)), l: V(lerp(2, 0, u), lerp(12, 15, u), 0), fov: 54 }) },
  ];
  const trans = { [C2]: 'cut', [C1]: 'cut', [C3]: 'whip', [C4]: 'dive', [C5]: 'whip', [C6]: 'flash' };
  const WIN = 0.16;
  function camAt(t) {
    let i = 0; while (i < shots.length - 1 && shots[i + 1].t <= t) i++;
    const a = shots[i].t, b = i + 1 < shots.length ? shots[i + 1].t : DUR;
    const u = clamp((t - a) / (b - a)); const c = shots[i].cam(smoother(u) * 0.5 + u * 0.5);
    const into = trans[shots[i].t], outof = i + 1 < shots.length ? trans[shots[i + 1].t] : null;
    const din = t - a, dout = b - t;
    const k = Math.max(0, 1 - din / 0.22); if (into === 'cut') c.fov *= 1 + 0.07 * k * k;
    let yaw = 0, pitch = 0;
    if (outof === 'whip' && dout < WIN) yaw += easeIn(1 - dout / WIN) * 1.25;
    if (into === 'whip' && din < WIN) yaw -= Math.pow(1 - din / WIN, 3) * 1.25;
    if (outof === 'dive' && dout < 0.26) { const q = easeIn(1 - dout / 0.26); c.p.lerp(V(4, 0.4, 16), q); pitch -= q * 0.9; }
    if (into === 'dive' && din < 0.3) { const q = Math.pow(1 - din / 0.3, 3); c.p.add(V(0, 0, -40 * q)); }
    const dir = c.l.clone().sub(c.p); const len = dir.length(); dir.normalize();
    if (yaw) dir.applyAxisAngle(V(0, 1, 0), yaw);
    if (pitch) { const right = dir.clone().cross(V(0, 1, 0)).normalize(); dir.applyAxisAngle(right, pitch); }
    c.l = c.p.clone().add(dir.multiplyScalar(len));
    return { ...c, shot: i, din, dout, into, outof };
  }

  // ---------- personajes ----------
  function charStates(t, W) {
    const top = V(-Math.sin(THREE.MathUtils.degToRad(W.tilt)) * 20, 20, 0);
    const b = { pos: BUILDER, shadowK: 1, arms: { L: { mode: 'rest' }, R: { mode: 'rest' } }, lookAt: V(0, 10, 0), expr: { brow: 0.1, browUp: 0.3 } };
    const m = { pos: MASTER, shadowK: 1, arms: { L: { mode: 'chin' }, R: { mode: 'rest' } }, lookAt: V(0, 12, 0), expr: { brow: -0.1, browUp: 0.3 } };
    if (t > tTorcer) { b.expr = { brow: -0.3, browUp: 0.9, wide: 1, open: 0.25 }; m.expr = { brow: -0.3, browUp: 0.8, wide: 1, open: 0.1 }; }
    if (t > T('b1') - 0.1) {
      const sMaestro = T('b1'), sSe = wd('b1', 'se');
      b.lookAt = t < sSe ? MASTER.clone().setY(1.6) : top; b.arms = t < sSe ? { L: { mode: 'up' }, R: { mode: 'up' } } : { L: { mode: 'up' }, R: { mode: 'point', target: top, amt: ramp(t, sSe - 0.1, sSe + 0.2) } };
      b.shake = Math.sin((t - sMaestro) * 20) * 0.6 * Math.exp(-Math.max(0, t - sMaestro) * 1.5); b.bounce = Math.abs(Math.sin(t * 14)) * 0.02;
      m.lookAt = top; m.arms = { L: { mode: 'chin' }, R: { mode: 'chin' } };
    }
    b.talk = talk('b1', t); b.blink = blinkAt(t, 1); m.blink = blinkAt(t, 2);
    const wg = { pos: V(14, 0.4, 3).add(V(0, 0, -0.1)), shadowK: 0, walking: 1, walkPhase: t * 7, arms: { L: { mode: 'rest' }, R: { mode: 'rest' } }, lookAt: V(30, 1.5, 3), expr: { brow: 0.2, smile: 0.2 }, blink: blinkAt(t, 3) };
    const tp = [
      { pos: V(24.6, 0, 34.2), shadowK: 1, arms: { L: { mode: 'rest' }, R: { mode: 'reach', target: V(20, 2.4, 33) } }, lookAt: V(27, 1.8, 40), expr: { happy: 1, smile: 1 }, blink: 0 },
      { pos: V(26.4, 0, 35.2), shadowK: 1, arms: { L: { mode: 'up' }, R: { mode: 'rest' } }, lookAt: V(27, 1.8, 40), expr: { smile: 0.8, brow: 0.2 }, blink: blinkAt(t, 4), bounce: Math.abs(Math.sin(t * 6)) * 0.015 },
    ];
    return { b, m, wg, tp };
  }

  // ---------- subtítulos ----------
  const chunks = [];
  for (const l of timeline.lines) {
    const ws = l.words.map((w) => ({ ...w }));
    for (let i = 0; i < ws.length;) {
      const a = ws[i], b = ws[i + 1];
      const pair = b && a.w.length + b.w.length <= 11 && !/[.,:!?]$/.test(a.w);
      const words = pair ? [a, b] : [a]; i += words.length;
      chunks.push({ text: words.map((w) => w.w).join(' '), s: a.s, e: words[words.length - 1].e });
    }
  }
  chunks.forEach((c, i) => { const n = chunks[i + 1]; c.end = n ? Math.min(n.s, c.e + 0.45) : c.e + 0.8; });
  const label = (txt, x, y, s, alpha) => { // cartelito redondeado
    if (alpha <= 0) return; octx.save(); octx.globalAlpha = alpha; octx.font = `900 ${42 * s}px Montserrat`; const w = octx.measureText(txt).width + 44 * s, h = 70 * s;
    octx.fillStyle = 'rgba(15,12,20,0.85)'; octx.beginPath(); octx.roundRect(x - w / 2, y - h / 2, w, h, h / 2); octx.fill();
    octx.fillStyle = '#ffffff'; octx.textAlign = 'center'; octx.textBaseline = 'middle'; octx.fillText(txt, x, y + 2 * s); octx.restore();
  };
  const bigText = (txt, x, y, size, alpha = 1, color = '#ffffff') => {
    if (alpha <= 0) return; octx.save(); octx.globalAlpha = alpha; octx.font = `900 ${size}px Montserrat`; octx.textAlign = 'center'; octx.textBaseline = 'middle'; octx.lineJoin = 'round';
    octx.lineWidth = size * 0.17; octx.strokeStyle = '#0d0b10'; octx.shadowColor = 'rgba(0,0,0,0.35)'; octx.shadowBlur = 8 * scale; octx.shadowOffsetY = 3 * scale;
    octx.strokeText(txt, x, y); octx.shadowColor = 'transparent'; octx.fillStyle = color; octx.fillText(txt, x, y); octx.restore();
  };

  const clipPlane = new THREE.Plane(V(0, 0, -1), 0.05); let inkList = null;
  // ---------- un subcuadro 3D ----------
  function renderScene(t, camOverride) {
    const W = world(t); const S = skyAt(t);
    // luz y cielo
    const sunDir = S.dir; const day = S.day;
    sun.intensity = lerp(0, 3.3, day) * (W.era === 'now' ? 1.05 : 1); sun.color.set(hexLerp('#fff0d2', '#ff9d52', S.warm));
    hemi.color.set(hexLerp('#26345e', '#d6ebff', day)); hemi.groundColor.set(hexLerp('#1a2030', '#7f9a4f', day)); hemi.intensity = lerp(0.8, 1.1, day);
    fill.position.copy(sunDir).multiplyScalar(-50).add(V(0, 30, 0)); fill.intensity = lerp(0.15, 0.35, day);
    const su = sky.material.uniforms; su.sunDir.value.copy(sunDir);
    su.top.value.set(hexLerp('#14245a', '#2b78e4', day)); su.mid.value.set(hexLerp(hexLerp('#1c2a50', '#cfe8ff', day), '#ffb070', S.warm * 0.6)); su.bottom.value.set(su.mid.value);
    su.sunColor.value.set(hexLerp('#fff6d8', '#ffb060', S.warm)); su.glow.value = 1 + S.warm;
    scene.fog.color.copy(su.mid.value);
    const cloudSpeed = W.cut ? 0 : t >= C3 && t < C4 ? 90 : 4;
    const cloudOff = t < C3 ? t * 4 : t < C4 ? C3 * 4 + (t - C3) * cloudSpeed : C3 * 4 + (C4 - C3) * 90 + (t - C4) * 4;
    clouds.children.forEach((c) => { c.material.color.set(hexLerp('#3a4870', '#ffffff', day)); c.position.x = c.userData.base.x + cloudOff * c.userData.speed; });

    // torre y obra
    TU.setLevel(W.level);
    tower.rotation.z = THREE.MathUtils.degToRad(W.tilt);
    tower.position.y = -W.settle; ground.lawn.position.y = -W.settle; ground.paths.position.y = -W.settle; grass.mesh.position.y = -W.settle;
    const glowAt = [tSolo, tTres, tPisos];
    TU.glows.forEach((g, k) => { g.material.opacity = k < 3 && W.era === 'old' && t < C2 ? 0.16 * ramp(t, glowAt[k] - 0.05, glowAt[k] + 0.08) * (1 - ramp(t, C2 - 0.25, C2)) : 0; });
    const old = W.era === 'old';
    SU.scaf.visible = old && t < C3 + 0.35; SU.scaf.position.y = P.FLOOR_Y[3] - 6.2 + 0.3;
    SU.crane.visible = old && t < C3 + 0.6; SU.pile.visible = W.era !== 'now';
    const bh = 0.6 + ((t * 0.9) % 1) * 8; SU.block.position.set(-8.6, bh, 0); SU.rope.scale.y = Math.max(0.1, 13.2 - bh - 0.35);
    SU.wheel.rotation.z = -t * 1.6;
    grass.update(t, t >= C3 && t < C5 ? lerp(1, 1.7, ramp(t, C3, C4)) : 1);
    // corte del suelo
    renderer.clippingPlanes = W.cut ? [clipPlane] : [];
    if (!inkList) { inkList = []; scene.traverse((o) => { if (o.userData.isInk) inkList.push(o); }); }
    inkList.forEach((o) => (o.visible = !W.cut));
    soil.visible = W.cut; TU.section.visible = W.cut;
    if (W.cut) {
      soil.userData.face.scale.y = 1 - W.settle / 80; soil.userData.face.position.y = -80 + (80 - W.settle) / 2;
      soil.userData.arrows.children.forEach((a, i) => { a.position.y = -4 - W.settle - Math.abs(Math.sin(t * 5 + i)) * 1.2; });
    }
    // polvo: al torcerse y al caer
    puff.userData.update(t - tTorcer, V(-6, 0, 2), 0.5); puff.visible = W.era === 'old' && t < C3;
    const impactAt = V(-7.8 - 48, 0, 0); dust.userData.update(t - tImpact, impactAt, 1.4); dust.visible = W.era === 'whatif';

    // cámara
    const c = camOverride ? { p: V(...camOverride.p), l: V(...camOverride.l), fov: camOverride.fov || 50 } : camAt(t);
    const hand = V(Math.sin(t * 0.9) * 0.03, Math.sin(t * 1.3 + 1) * 0.025, Math.cos(t * 0.7) * 0.03);
    const kick = Math.max(t > tTorcer && t < C1 ? Math.exp(-(t - tTorcer) * 5) * 0.12 : 0, t > tImpact && t < C6 ? Math.exp(-(t - tImpact) * 4) * 0.9 : 0, t > T('b1') && t < C3 ? Math.exp(-(t - T('b1')) * 8) * 0.06 : 0);
    hand.add(V(Math.sin(t * 61) , Math.sin(t * 47 + 2), 0).multiplyScalar(kick));
    camera.position.copy(c.p).add(hand); camera.lookAt(c.l.clone().add(hand)); camera.fov = c.fov; camera.updateProjectionMatrix();
    const focus = c.l.clone(); focus.y = 0; if (focus.length() > 80) focus.setLength(80);
    sun.target.position.copy(focus); sun.position.copy(focus).addScaledVector(sunDir.y > 0.02 ? sunDir : V(0, 1, 0), 200); sun.target.updateMatrixWorld();

    // personajes
    const cs = charStates(t, W);
    const showOld = old && !W.cut, showNow = W.era === 'now';
    builder.group.visible = master.group.visible = showOld && t < C3 + 0.3; wheelGuy.group.visible = showOld && t < C3 + 0.6;
    tourists.forEach((p) => (p.group.visible = showNow));
    builder.update(cs.b, camera, sunDir); master.update(cs.m, camera, sunDir); wheelGuy.update(cs.wg, camera, sunDir);
    tourists.forEach((p, i) => p.update(cs.tp[i], camera, sunDir));
    renderer.render(scene, camera);
    return { W, c };
  }

  // ---------- frame: acumula subcuadros (desenfoque de movimiento) y compone ----------
  const SHUTTER = 1 / 60;
  function frame(t, camOverride) {
    const cuts = Object.keys(trans).map(Number);
    const inTrans = cuts.some((c) => Math.abs(t - c) < 0.3 && trans[c] !== 'cut') || (t > tFallStart && t < tImpact + 0.3);
    const K = camOverride ? 1 : inTrans ? 8 : 3; const shutter = inTrans ? SHUTTER * 1.6 : SHUTTER;
    let info;
    for (let k = 0; k < K; k++) {
      const tk = K === 1 ? t : t - shutter / 2 + (shutter * k) / (K - 1);
      // no mezclar dos planos distintos en un mismo cuadro salvo en transiciones
      const tt = cuts.some((c) => trans[c] === 'cut' && t >= c && tk < c) ? t : tk;
      info = renderScene(tt, camOverride);
      actx.globalAlpha = 1 / (k + 1); actx.drawImage(glCanvas, 0, 0);
    }
    actx.globalAlpha = 1;
    const { W } = info;
    // gradación por época
    let filter = 'saturate(1.2) contrast(1.06)';
    if (W.era === 'whatif') filter = 'sepia(0.55) saturate(0.85) contrast(1.12) brightness(1.02)';
    if (t >= C3 && t < C4) filter = 'saturate(1.15) contrast(1.08)';
    octx.filter = filter; octx.drawImage(acc, 0, 0); octx.filter = 'none';
    const vg = octx.createRadialGradient(RW / 2, RH / 2, RH * (W.era === 'whatif' ? 0.25 : 0.36), RW / 2, RH / 2, RH * 0.78);
    vg.addColorStop(0, 'rgba(10,15,30,0)'); vg.addColorStop(1, `rgba(10,15,30,${W.era === 'whatif' ? 0.55 : 0.22})`); octx.fillStyle = vg; octx.fillRect(0, 0, RW, RH);
    if (W.era === 'whatif') { // grano de película
      octx.save(); octx.globalAlpha = 0.06; for (let i = 0; i < 900; i++) { const x = ((Math.sin(i * 12.9898 + t * 78.233) * 43758.5453) % 1 + 1) % 1, y = ((Math.sin(i * 78.233 + t * 12.9898) * 12543.21) % 1 + 1) % 1; octx.fillStyle = i % 2 ? '#000' : '#fff'; octx.fillRect(x * RW, y * RH, 3 * scale, 3 * scale); } octx.restore();
      label('¿Y SI...?', RW / 2, RH * 0.14, scale, ramp(t, C5, C5 + 0.15) * (1 - ramp(t, C6 - 0.1, C6)));
    }
    // destello al volver al presente
    const fl = Math.max(0, 1 - Math.abs(t - C6) / 0.18); if (fl > 0) { octx.fillStyle = `rgba(255,252,240,${fl})`; octx.fillRect(0, 0, RW, RH); }
    // contador de años en el time-lapse
    if (t >= C3 - 0.05 && t < C4 + 0.1) {
      const u = ramp(t, C3 + 0.15, C4 - 0.25); const yr = Math.round(1178 + 94 * u); const a = ramp(t, C3, C3 + 0.12) * (1 - ramp(t, C4 - 0.05, C4 + 0.1));
      const pop = 1 + 0.06 * Math.sin(t * 40) * (u > 0 && u < 1 ? 1 : 0);
      bigText(String(yr), RW / 2, RH * 0.2, 150 * scale * pop, a); label('obra parada', RW / 2, RH * 0.2 + 120 * scale, scale, a);
    }
    if (W.cut) { // carteles del corte
      const pr = (p) => { const v = p.clone().project(camera); return [(v.x * 0.5 + 0.5) * RW, (-v.y * 0.5 + 0.5) * RH]; };
      const [x1, y1] = pr(V(-14, -34 - W.settle * 0.5, 0)); label('arcilla blanda', x1, y1, scale, ramp(t, C4 + 0.25, C4 + 0.45));
      const [x2, y2] = pr(V(19, 3.5, 0)); label('cimiento: 3 m', x2, y2, scale, ramp(t, C4 + 0.5, C4 + 0.7));
    }
    const fade = ramp(t, DUR - 0.25, DUR); if (fade > 0) { octx.fillStyle = `rgba(0,0,0,${fade})`; octx.fillRect(0, 0, RW, RH); }
    const ch = chunks.find((k) => t >= k.s - 0.03 && t < k.end);
    if (ch) { const age = t - ch.s; const pop = 1 + 0.12 * Math.max(0, 1 - age / 0.1) * (age > 0 ? 1 : 0); bigText(ch.text, RW / 2, RH * 0.7, 64 * scale * pop); }
  }
  await document.fonts.load('900 100px Montserrat');
  return { frame, canvas: out, duration: DUR };
}
