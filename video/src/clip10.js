// Clip de prueba de 10 s al estilo short: planos cortos con cortes secos, "punch" de zoom en cada corte,
// dos voces (narrador/Wald y oficial), agujeros que se encienden y remate en el atardecer.
import * as THREE from 'three';
import { clamp, lerp, ramp, smooth, smoother, hexLerp } from './util.js';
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

  await document.fonts.load('900 100px Montserrat');
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(50, RW / RH, 0.1, 6000);
  const sky = W.makeSky(); scene.add(sky);
  scene.fog = new THREE.Fog('#cfe8ff', 160, 1500);
  const hemi = new THREE.HemisphereLight('#d6ebff', '#7f9a4f', 1.15); scene.add(hemi);
  const sun = new THREE.DirectionalLight('#fff0d2', 3.4); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03; sun.shadow.radius = 3;
  const sc = sun.shadow.camera; sc.left = -32; sc.right = 32; sc.top = 32; sc.bottom = -32; sc.near = 1; sc.far = 260;
  scene.add(sun, sun.target);
  const fill = new THREE.DirectionalLight('#a8c4ff', 0.3); scene.add(fill);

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
  for (const z of [4.3, -4.3]) { const ch = W.makeChocks(); ch.position.set(3.0, 0, z); scene.add(ch); }
  const hangar = W.makeHangar(); hangar.position.set(-42, 0, -22); hangar.rotation.y = 0.5; scene.add(hangar);
  const tower = W.makeTower(); tower.position.set(40, 0, -40); scene.add(tower);
  const plates = W.makeArmorStack(); plates.position.set(11.6, 0, 11.8); plates.rotation.y = -0.6; scene.add(plates);
  const tent = W.makeTent(); tent.position.set(-12.5, 0, 24); scene.add(tent);
  const sock = W.makeWindsock(); sock.position.set(26, 0, 26); scene.add(sock);
  const truck = W.makeFuelTruck(); truck.position.set(-20, 0, -8); truck.rotation.y = 0.9; scene.add(truck);
  const p1 = W.makeBomber({ holes: false, props: 'random' }); p1.position.set(15, 0, 128); p1.rotation.y = Math.PI / 2; scene.add(p1);
  const lander = W.makeBomber({ holes: false }); scene.add(lander);
  const smoke = W.makeSmoke(46); scene.add(smoke);

  const wald = new Character({ hair: '#2e231c', jacket: '#6f6a5d', pants: '#4a463e', tie: '#6b2430', glasses: true, mustache: true, headR: 0.26 });
  const officer = new Character({ cap: true, jacket: '#55502f', pants: '#a3957a', shirt: '#c9b98f', tie: '#6b6142', belt: '#5b3a1e', ribbons: true, button: '#c9a43a', headR: 0.25, capColor: '#55502f' });
  const crew = [
    { c: new Character({ cap: true, capColor: '#2f5c9e', jacket: '#2f5c9e', pants: '#2f5c9e', shirt: '#2f5c9e', tie: '#2f5c9e', headR: 0.24 }), pos: V(-16.4, 0, -5.2), st: { arms: { L: { mode: 'rest' }, R: { mode: 'reach', target: V(-18.2, 1.5, -6.4) } }, lookAt: V(-19, 1.4, -7) } },
    { c: new Character({ jacket: '#c58b3c', pants: '#5a4630', shirt: '#f2efe6', tie: '#7a2a2a', hair: '#7a4f2a', headR: 0.24 }), pos: V(19.6, 0.06, -4.7), st: { sit: 1, arms: { L: { mode: 'lap' }, R: { mode: 'lap' } }, lookAt: V(10, 1, 0) } },
    { c: new Character({ cap: true, capColor: '#4f7a3a', jacket: '#4f7a3a', pants: '#4f7a3a', shirt: '#4f7a3a', tie: '#4f7a3a', headR: 0.24 }), pos: V(9.2, 0, -12.6), st: { arms: { L: { mode: 'akimbo' }, R: { mode: 'akimbo' } }, lookAt: V(7.5, 0.8, -13.5) } },
  ];
  for (const c of [wald, officer, ...crew.map((k) => k.c)]) scene.add(c.group);

  // ---------- tiempos ----------
  const L = Object.fromEntries(timeline.lines.map((l) => [l.id, l]));
  const T = (id) => L[id].start, E = (id) => L[id].end, DUR = timeline.duration;
  const wd = (id, w) => L[id].words.find((x) => x.w.replace(/[¡¿.,!?]/g, '').toLowerCase().startsWith(w));
  const tNunca = wd('n2', 'nunca').s, tAguj = wd('o1', 'donde').s;
  const envAt = (t) => { const i = Math.floor(t * env.fps); return env.v[clamp(i, 0, env.v.length - 1)] || 0; };
  const talk = (id, t) => (t >= T(id) - 0.02 && t <= E(id) + 0.02 ? clamp(envAt(t) * 1.7, 0, 1) : 0);
  const blinkAt = (t, seed) => { const p = (t + seed * 1.37) % 3.1; return p < 0.12 ? Math.sin((p / 0.12) * Math.PI) : 0; };

  // ---------- planos (corte seco entre uno y otro) ----------
  const landerPos = (t) => { const u = clamp(t / 1.9); const x = lerp(150, 25, smooth(u) * 0.6 + u * 0.4); return V(x, Math.max(0, (x - 15) * 0.07), -75); };
  const O = V(9.8, 0, 7.3), Wd = V(9.9, 0, 9.5);
  const shots = [
    { t: 0, // 1943: el avión vuelve humeando
      cam: (u, t) => { const lp = landerPos(t); return { p: V(lerp(70, 58, u), lerp(2.2, 2.6, u), -44), l: lp.clone().add(V(-4, 1.5, 0)), fov: lerp(46, 40, u) }; } },
    { t: wd('n1', 'los').s - 0.05, // los bombarderos volvían acribillados
      cam: (u) => ({ p: V(lerp(1.9, 0.4, u), lerp(2.9, 2.7, u), lerp(8.6, 6.4, u)), l: V(lerp(-2.6, -4.2, u), 2.35, 0.6), fov: 56 }) },
    { t: T('o1') - 0.08, // ¡Es obvio! ¡Blindemos...
      cam: (u) => ({ p: V(lerp(11.9, 11.5, u), 1.5, lerp(6.0, 6.3, u)), l: V(9.8, 1.42, 7.35), fov: lerp(56, 52, u) }) },
    { t: tAguj - 0.05, // ...donde hay agujeros!
      cam: (u) => ({ p: V(lerp(8.2, 7.4, u), lerp(7.6, 6.8, u), lerp(7.6, 8.4, u)), l: V(3.6, 2.2, 11.2), fov: 52 }) },
    { t: T('w1') - 0.06, // No. Justo donde no hay.
      cam: (u) => ({ p: V(lerp(12.0, 11.7, u), 1.55, lerp(10.6, 10.3, u)), l: V(9.9, 1.45, 9.45), fov: lerp(54, 50, u) }) },
    { t: T('n2') - 0.12, // porque los que recibían balas ahí...
      cam: (u) => ({ p: V(lerp(9.4, 7.0, u), lerp(3.4, 2.6, u), lerp(6.6, 5.4, u)), l: V(3.8, 1.95, 4.3), fov: 50 }) },
    { t: tNunca - 0.04, // ...nunca volvieron.
      cam: (u) => ({ p: V(lerp(3, 1, u), lerp(2.4, 5.5, u), lerp(30, 27, u)), l: V(lerp(2, 0, u), lerp(1.2, 5, u), 110), fov: lerp(52, 56, u) }) },
  ];
  function camAt(t) {
    let i = 0; while (i < shots.length - 1 && shots[i + 1].t <= t) i++;
    const a = shots[i].t, b = i + 1 < shots.length ? shots[i + 1].t : DUR;
    const u = clamp((t - a) / (b - a)); const c = shots[i].cam(smoother(u) * 0.5 + u * 0.5, t);
    const k = Math.max(0, 1 - (t - a) / 0.22); c.fov *= 1 + 0.07 * k * k; // punch-in al cortar
    return { ...c, shot: i, age: t - a };
  }

  // ---------- personajes ----------
  const engInner = V(4.3, 1.85, 4.3);
  function waldState(t) {
    const st = { pos: Wd, shadowK: 1, clipboard: true, arms: { L: { mode: 'clip' }, R: { mode: 'clip' } }, lookAt: O.clone().setY(1.5), expr: { brow: 0.1, browUp: 0.5 }, tilt: -0.05 };
    if (t > T('o1') && t < E('o1')) st.expr = { brow: -0.2, browUp: 0.7 };
    const a = T('w1');
    if (t > a - 0.05 && t < a + 0.55) { st.shake = Math.sin((t - a) * 18) * Math.sin(clamp((t - a) / 0.6) * Math.PI); st.expr = { brow: 0.45 }; }
    if (t > a + 0.25) { st.arms.R = { mode: 'point', target: engInner, amt: ramp(t, a + 0.25, a + 0.55) }; st.lookAt = engInner; st.expr = { brow: 0.35, smile: 0.2 }; }
    st.talk = talk('w1', t); st.blink = blinkAt(t, 1);
    return st;
  }
  function officerState(t) {
    const st = { pos: O, shadowK: 1, arms: { L: { mode: 'akimbo' }, R: { mode: 'rest' } }, lookAt: Wd.clone().setY(1.5), expr: { brow: 0.3, smile: 0.35, smirk: 1 } };
    const a = T('o1');
    if (t > a - 0.1 && t < E('o1') + 0.3) {
      st.arms.R = { mode: 'point', target: V(3.5, 2.2, 12), amt: ramp(t, a - 0.1, a + 0.25) }; st.lookAt = V(4, 2, 11.5);
      st.expr = { brow: 0.4, smile: 0.55, smirk: 1 }; st.bounce = Math.abs(Math.sin((t - a) * 9)) * 0.02;
    }
    if (t > T('w1')) { st.expr = { brow: -0.3, browUp: 0.8, wide: 1, open: 0.15 }; st.lookAt = Wd.clone().setY(1.5); }
    if (t > T('w1') + 0.4) st.lookAt = engInner;
    st.talk = talk('o1', t); st.blink = blinkAt(t, 2.2);
    return st;
  }

  // ---------- subtítulos: 1-2 palabras ----------
  const chunks = [];
  for (const l of timeline.lines) {
    const ws = l.words.map((w) => ({ ...w }));
    const i0 = ws.findIndex((w) => w.w === 'Mil');
    if (i0 >= 0) ws.splice(i0, 5, { w: '1943.', s: ws[i0].s, e: ws[i0 + 4].e });
    for (let i = 0; i < ws.length;) {
      const a = ws[i], b = ws[i + 1];
      const pair = b && a.w.length + b.w.length <= 11 && !/[.,:!?]$/.test(a.w);
      const words = pair ? [a, b] : [a]; i += words.length;
      chunks.push({ text: words.map((w) => w.w).join(' '), s: a.s, e: words[words.length - 1].e });
    }
  }
  chunks.forEach((c, i) => { const n = chunks[i + 1]; c.end = n ? Math.min(n.s, c.e + 0.45) : c.e + 0.8; });

  // ---------- frame ----------
  function frame(t, camOverride) {
    const dk = ramp(t, tNunca - 0.05, tNunca + 0.9); // el remate cae en el atardecer
    const elev = THREE.MathUtils.degToRad(lerp(40, 10, dk));
    const sunDir = V(-0.3, 0, 1).normalize().multiplyScalar(Math.cos(elev)); sunDir.y = Math.sin(elev); sunDir.normalize();
    sun.color.set(hexLerp('#fff0d2', '#ffb35c', dk)); sun.intensity = lerp(3.4, 2.6, dk);
    hemi.color.set(hexLerp('#d6ebff', '#ffd2a0', dk)); hemi.groundColor.set(hexLerp('#7f9a4f', '#7a6a4a', dk)); hemi.intensity = lerp(1.15, 0.9, dk);
    fill.position.copy(sunDir).multiplyScalar(-50).add(V(0, 30, 0));
    const su = sky.material.uniforms; su.sunDir.value.copy(sunDir);
    su.top.value.set(hexLerp('#2b78e4', '#3a68c8', dk)); su.mid.value.set(hexLerp('#cfe8ff', '#ffd39a', dk)); su.bottom.value.set(hexLerp('#cfe8ff', '#ffd39a', dk));
    su.sunColor.value.set(hexLerp('#fff6d8', '#ffc070', dk)); su.glow.value = lerp(1, 2.2, dk);
    scene.fog.color.set(hexLerp('#cfe8ff', '#ffd39a', dk));
    clouds.children.forEach((c) => { c.material.color.set(hexLerp('#ffffff', '#ffd9b8', dk)); c.position.x = c.userData.base.x + t * c.userData.speed * 4; });
    grass.update(t); dust.userData.update(t);
    const fl = tower.userData.flag.geometry.attributes.position; if (!fl.orig) fl.orig = fl.array.slice();
    for (let i = 0; i < fl.count; i++) { const x = fl.orig[i * 3] + 1.2; fl.setZ(i, Math.sin(x * 3 - t * 7) * 0.14 * x); } fl.needsUpdate = true;
    sock.userData.sock.rotation.y = Math.sin(t * 1.3) * 0.15;

    const c = camOverride ? { p: V(...camOverride.p), l: V(...camOverride.l), fov: camOverride.fov || 50, shot: -1, age: 1 } : camAt(t);
    const hand = V(Math.sin(t * 0.9) * 0.025, Math.sin(t * 1.3 + 1) * 0.02, Math.cos(t * 0.7) * 0.025);
    // sacudida corta en la exclamación del oficial y en "nunca"
    const kick = Math.max(Math.exp(-Math.max(0, t - T('o1')) * 9) * (t > T('o1') ? 1 : 0), Math.exp(-Math.max(0, t - tNunca) * 7) * (t > tNunca ? 1 : 0));
    hand.add(V(Math.sin(t * 61) * 0.05, Math.sin(t * 47 + 2) * 0.05, 0).multiplyScalar(kick));
    camera.position.copy(c.p).add(hand); camera.lookAt(c.l); camera.fov = c.fov; camera.updateProjectionMatrix();
    const focus = c.l.clone(); focus.y = 0; if (focus.length() > 60) focus.setLength(60);
    sun.target.position.copy(focus); sun.position.copy(focus).addScaledVector(sunDir, 120); sun.target.updateMatrixWorld();

    // avión que vuelve con un motor humeando (solo en el primer plano)
    const lp = landerPos(t);
    lander.position.copy(lp); lander.rotation.set(0, Math.PI, Math.min(0.12, lp.y * 0.004));
    lander.visible = c.shot <= 0;
    lander.userData.props.forEach((p, i) => (p.rotation.x = i === 3 ? t * 3 : t * 40));
    smoke.children.forEach((s, i) => {
      const age = (i / smoke.children.length) * 1.6; const q = landerPos(t - age);
      s.position.set(q.x + 2 + age * 10, q.y + 1.9 + age * 1.2, -75 - 8.6); const sz = 1.2 + age * 2.6; s.scale.set(sz, sz, 1);
      s.material.opacity = (lander.visible && t - age > 0 ? 0.6 : 0) * (1 - age / 1.6);
    });

    // agujeros encendidos según lo que se nombra
    const H = bomber.userData.holes; const pulse = (h) => 0.75 + 0.25 * Math.sin(t * 8 + h.phase);
    const g = { fuselage: ramp(t, wd('n1', 'acribillados').s - 0.2, wd('n1', 'acribillados').s + 0.2) * (1 - ramp(t, T('o1'), T('o1') + 0.2)),
      tail: 0, wing: ramp(t, tAguj, tAguj + 0.25) * (1 - ramp(t, E('o1') + 0.2, T('w1') + 0.2)) };
    g.tail = g.fuselage;
    for (const k of ['wing', 'tail', 'fuselage']) for (const h of H[k]) if (h.ring) h.ring.material.opacity = g[k] * pulse(h);

    wald.update(waldState(t), camera, sunDir);
    officer.update(officerState(t), camera, sunDir);
    crew.forEach((k, i) => k.c.update(Object.assign({ pos: k.pos, shadowK: 1, blink: blinkAt(t, 5 + i), expr: { brow: 0.1, smile: 0.1 } }, k.st), camera, sunDir));

    renderer.render(scene, camera);

    // composición: color + viñeta (más cerrada en el remate) + subtítulos
    const sat = lerp(1.22, 0.85, ramp(t, tNunca + 0.2, DUR));
    octx.filter = `saturate(${sat}) contrast(1.06)`; octx.drawImage(glCanvas, 0, 0); octx.filter = 'none';
    const vg = octx.createRadialGradient(RW / 2, RH / 2, RH * lerp(0.35, 0.22, dk), RW / 2, RH / 2, RH * 0.78);
    vg.addColorStop(0, 'rgba(10,15,30,0)'); vg.addColorStop(1, `rgba(10,15,30,${lerp(0.22, 0.55, dk)})`); octx.fillStyle = vg; octx.fillRect(0, 0, RW, RH);
    const fade = ramp(t, DUR - 0.35, DUR); if (fade > 0) { octx.fillStyle = `rgba(0,0,0,${fade})`; octx.fillRect(0, 0, RW, RH); }
    const ch = chunks.find((k) => t >= k.s - 0.03 && t < k.end);
    if (ch) {
      const age = t - ch.s; const pop = 1 + 0.12 * Math.max(0, 1 - age / 0.1) * (age > 0 ? 1 : 0);
      const fs = 64 * scale * pop; octx.save(); octx.translate(RW / 2, RH * 0.70); octx.font = `900 ${fs}px Montserrat`;
      octx.textAlign = 'center'; octx.textBaseline = 'middle'; octx.lineJoin = 'round';
      octx.lineWidth = 11 * scale; octx.strokeStyle = '#0d0b10'; octx.shadowColor = 'rgba(0,0,0,0.35)'; octx.shadowBlur = 8 * scale; octx.shadowOffsetY = 3 * scale;
      octx.strokeText(ch.text, 0, 0); octx.shadowColor = 'transparent';
      octx.fillStyle = '#ffffff'; octx.fillText(ch.text, 0, 0); octx.restore();
    }
  }
  await document.fonts.load('900 100px Montserrat');
  return { frame, canvas: out, duration: DUR };
}
