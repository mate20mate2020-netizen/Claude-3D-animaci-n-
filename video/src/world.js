// Mundo 3D: aeródromo de la Segunda Guerra Mundial, todo construido con código.
import * as THREE from 'three';
import { rng, noiseCanvas } from './util.js';

const tex = (canvas, rx = 1, ry = 1) => {
  const t = new THREE.CanvasTexture(canvas);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
};
const shadowy = (m) => { m.castShadow = true; m.receiveShadow = true; return m; };

// ---------- Cielo ----------
export function makeSky() {
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false, toneMapped: false,
    uniforms: {
      top: { value: new THREE.Color('#5b8fd6') }, mid: { value: new THREE.Color('#f3c98b') },
      bottom: { value: new THREE.Color('#f7a86a') }, sunDir: { value: new THREE.Vector3(0, 0.3, 1) },
      sunColor: { value: new THREE.Color('#fff1c9') }, glow: { value: 1 },
    },
    vertexShader: `varying vec3 vDir; void main(){ vDir = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform vec3 top, mid, bottom, sunDir, sunColor; uniform float glow; varying vec3 vDir;
      void main(){ float h = vDir.y;
        vec3 c = h > 0.0 ? mix(mid, top, pow(clamp(h*1.6,0.,1.),0.7)) : mix(mid, bottom, clamp(-h*6.,0.,1.));
        float d = max(dot(normalize(vDir), normalize(sunDir)), 0.0);
        c += sunColor * (pow(d, 900.0)*2.5 + pow(d, 12.0)*0.35*glow + pow(d,3.0)*0.12*glow);
        gl_FragColor = vec4(c,1.); }`,
  });
  return new THREE.Mesh(new THREE.SphereGeometry(900, 32, 16), mat);
}

export function makeClouds(scene) {
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const g = c.getContext('2d'); const r = rng(9);
  for (let i = 0; i < 26; i++) {
    const x = 50 + r() * 156, y = 110 + r() * 50, s = 25 + r() * 45;
    const gr = g.createRadialGradient(x, y, 0, x, y, s);
    gr.addColorStop(0, 'rgba(255,255,255,0.9)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const group = new THREE.Group(); const rr = rng(21);
  for (let i = 0; i < 14; i++) {
    const m = new THREE.SpriteMaterial({ map: t, color: '#ffe9d0', transparent: true, depthWrite: false, fog: false, opacity: 0.8, toneMapped: false });
    const s = new THREE.Sprite(m);
    const a = rr() * Math.PI * 2, d = 350 + rr() * 250;
    s.position.set(Math.cos(a) * d, 80 + rr() * 90, Math.sin(a) * d);
    s.scale.set(220 + rr() * 160, 90 + rr() * 50, 1);
    s.userData.speed = 0.6 + rr();
    group.add(s);
  }
  scene.add(group);
  return group;
}

// ---------- Suelo ----------
export function makeGround(scene) {
  // pasto
  const gc = noiseCanvas(512, 512, '#7f8f45', 26000, 5, 0.22);
  const gctx = gc.getContext('2d'); const r = rng(77);
  for (let i = 0; i < 900; i++) {
    gctx.strokeStyle = r() < 0.5 ? 'rgba(60,80,30,0.45)' : 'rgba(170,170,90,0.35)';
    const x = r() * 512, y = r() * 512; gctx.beginPath(); gctx.moveTo(x, y); gctx.lineTo(x + (r() - 0.5) * 4, y - 3 - r() * 6); gctx.stroke();
  }
  const grass = new THREE.Mesh(new THREE.PlaneGeometry(1600, 1600),
    new THREE.MeshStandardMaterial({ map: tex(gc, 160, 160), roughness: 1 }));
  grass.rotation.x = -Math.PI / 2; grass.receiveShadow = true; scene.add(grass);

  // plataforma de hormigón con juntas, manchas de aceite y piedritas
  const cc = noiseCanvas(1024, 1024, '#b7ab97', 60000, 11, 0.16);
  const g = cc.getContext('2d');
  g.strokeStyle = 'rgba(70,60,50,0.55)'; g.lineWidth = 3;
  for (let i = 0; i <= 1024; i += 128) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 1024); g.stroke(); g.beginPath(); g.moveTo(0, i); g.lineTo(1024, i); g.stroke(); }
  const r2 = rng(13);
  for (let i = 0; i < 40; i++) {
    const x = r2() * 1024, y = r2() * 1024, s = 10 + r2() * 50;
    const gr = g.createRadialGradient(x, y, 0, x, y, s); gr.addColorStop(0, 'rgba(40,35,30,0.28)'); gr.addColorStop(1, 'rgba(40,35,30,0)');
    g.fillStyle = gr; g.beginPath(); g.ellipse(x, y, s, s * 0.6, r2() * 3, 0, 7); g.fill();
  }
  g.strokeStyle = 'rgba(50,45,40,0.5)'; g.lineWidth = 1.2;
  for (let i = 0; i < 60; i++) { // grietas
    let x = r2() * 1024, y = r2() * 1024; g.beginPath(); g.moveTo(x, y);
    for (let k = 0; k < 6; k++) { x += (r2() - 0.5) * 30; y += (r2() - 0.5) * 30; g.lineTo(x, y); } g.stroke();
  }
  const apron = new THREE.Mesh(new THREE.PlaneGeometry(200, 120),
    new THREE.MeshStandardMaterial({ map: tex(cc, 6, 3.6), roughness: 0.95 }));
  apron.rotation.x = -Math.PI / 2; apron.position.set(-10, 0.02, 15); apron.receiveShadow = true; scene.add(apron);

  // pista
  const rc = noiseCanvas(256, 1024, '#5d5850', 20000, 17, 0.2);
  const rg = rc.getContext('2d'); rg.fillStyle = 'rgba(240,235,220,0.9)';
  for (let y = 0; y < 1024; y += 128) rg.fillRect(122, y, 12, 64);
  rg.fillRect(8, 0, 6, 1024); rg.fillRect(242, 0, 6, 1024);
  const runway = new THREE.Mesh(new THREE.PlaneGeometry(1200, 45), new THREE.MeshStandardMaterial({ map: tex(rc, 1, 1), roughness: 0.9 }));
  runway.material.map.rotation = Math.PI / 2; runway.material.map.repeat.set(12, 1);
  runway.rotation.x = -Math.PI / 2; runway.position.set(0, 0.03, -75); runway.receiveShadow = true; scene.add(runway);

  // matas de pasto con volumen alrededor de la plataforma
  const tuft = new THREE.ConeGeometry(0.12, 0.45, 4);
  const tm = new THREE.MeshStandardMaterial({ color: '#6f7f38', roughness: 1 });
  const N = 2600, inst = new THREE.InstancedMesh(tuft, tm, N); const r3 = rng(31); const M = new THREE.Matrix4();
  let n = 0;
  while (n < N) {
    const x = -120 + r3() * 220, z = -60 + r3() * 160;
    const inApron = x > -110 && x < 90 && z > -45 && z < 75; const inRun = Math.abs(z + 75) < 24;
    if (inApron || inRun) continue;
    const s = 0.6 + r3() * 1.2;
    M.compose(new THREE.Vector3(x, 0.2 * s, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, r3() * 6, (r3() - 0.5) * 0.4)), new THREE.Vector3(s, s, s));
    inst.setMatrixAt(n++, M);
  }
  inst.receiveShadow = true; scene.add(inst);

  // árboles en el horizonte
  const trunk = new THREE.CylinderGeometry(0.25, 0.35, 3, 6), crown = new THREE.IcosahedronGeometry(2.6, 0);
  const tmT = new THREE.MeshStandardMaterial({ color: '#4a3a2a', roughness: 1 });
  const tmC = new THREE.MeshStandardMaterial({ color: '#4f6a2c', roughness: 1, flatShading: true });
  const r4 = rng(41); const NT = 260;
  const it = new THREE.InstancedMesh(trunk, tmT, NT), ic = new THREE.InstancedMesh(crown, tmC, NT);
  for (let i = 0; i < NT; i++) {
    const a = r4() * Math.PI * 2, d = 150 + r4() * 140, s = 0.8 + r4() * 1.4;
    const x = Math.cos(a) * d, z = Math.sin(a) * d;
    M.compose(new THREE.Vector3(x, 1.5 * s, z), new THREE.Quaternion(), new THREE.Vector3(s, s, s)); it.setMatrixAt(i, M);
    M.compose(new THREE.Vector3(x, 4.2 * s, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(r4(), r4(), r4())), new THREE.Vector3(s, s * (1 + r4() * 0.5), s)); ic.setMatrixAt(i, M);
  }
  it.castShadow = ic.castShadow = true; scene.add(it, ic);
}

// ---------- Bombardero cuatrimotor (genérico, hecho de primitivas) ----------
function panelTexture(base, seed) {
  const c = noiseCanvas(512, 512, base, 9000, seed, 0.1);
  const g = c.getContext('2d'); const r = rng(seed + 1);
  g.strokeStyle = 'rgba(30,30,20,0.35)'; g.lineWidth = 2;
  for (let x = 0; x < 512; x += 64 + Math.floor(r() * 3) * 16) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 512); g.stroke(); }
  for (let y = 0; y < 512; y += 96) { g.beginPath(); g.moveTo(0, y); g.lineTo(512, y); g.stroke(); }
  g.fillStyle = 'rgba(20,20,10,0.35)';
  for (let x = 4; x < 512; x += 64) for (let y = 0; y < 512; y += 10) g.fillRect(x, y, 2, 2); // remaches
  for (let i = 0; i < 30; i++) { // desgaste y suciedad de escape
    const x = r() * 512, y = r() * 512; const gr = g.createRadialGradient(x, y, 0, x, y, 30 + r() * 50);
    gr.addColorStop(0, 'rgba(255,250,220,0.10)'); gr.addColorStop(1, 'rgba(255,250,220,0)'); g.fillStyle = gr; g.fillRect(0, 0, 512, 512);
  }
  return tex(c, 2, 1);
}

function starInsignia() {
  const c = document.createElement('canvas'); c.width = 512; c.height = 256; const g = c.getContext('2d');
  g.fillStyle = '#e9e6dc'; g.fillRect(40, 100, 432, 56);
  g.fillStyle = '#1f2f5a'; g.beginPath(); g.arc(256, 128, 100, 0, 7); g.fill();
  g.fillStyle = '#e9e6dc'; g.beginPath();
  for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? 36 : 92; g.lineTo(256 + Math.cos(a) * rr, 128 + Math.sin(a) * rr); }
  g.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

const SHARED = {};
function shared() {
  if (SHARED.ok) return SHARED;
  SHARED.olive = new THREE.MeshStandardMaterial({ map: panelTexture('#5d6440', 51), roughness: 0.62, metalness: 0.25 });
  SHARED.oliveDark = new THREE.MeshStandardMaterial({ map: panelTexture('#4c5236', 61), roughness: 0.6, metalness: 0.3 });
  SHARED.metal = new THREE.MeshStandardMaterial({ color: '#3a3a3a', roughness: 0.4, metalness: 0.35 });
  SHARED.glass = new THREE.MeshStandardMaterial({ color: '#a9c4d6', roughness: 0.1, metalness: 0.2, transparent: true, opacity: 0.8, emissive: '#2a3a48' });
  SHARED.tire = new THREE.MeshStandardMaterial({ color: '#1d1d1d', roughness: 0.9 });
  SHARED.prop = new THREE.MeshStandardMaterial({ color: '#2c2c2c', roughness: 0.5, metalness: 0.4 });
  SHARED.tip = new THREE.MeshStandardMaterial({ color: '#d8b62e', roughness: 0.5 });
  SHARED.star = starInsignia();
  SHARED.ok = true; return SHARED;
}

function wingGeom(rootChord, tipChord, span, thick) {
  // ala trapezoidal con perfil grueso, sobre el eje +z
  const s = new THREE.Shape();
  s.moveTo(0, 0); s.quadraticCurveTo(rootChord * 0.25, thick, rootChord, thick * 0.15); s.lineTo(rootChord, -thick * 0.05);
  s.quadraticCurveTo(rootChord * 0.3, -thick * 0.45, 0, 0);
  const g = new THREE.ExtrudeGeometry(s, { depth: span, bevelEnabled: false, steps: 1 });
  const p = g.attributes.position; // estrechar hacia la punta
  for (let i = 0; i < p.count; i++) {
    const z = p.getZ(i) / span, k = 1 - z * (1 - tipChord / rootChord);
    p.setX(i, rootChord - (rootChord - p.getX(i)) * k - z * 0.6); p.setY(i, p.getY(i) * (1 - z * 0.45) + z * 0.35);
  }
  g.computeVertexNormals(); return g;
}

export function makeBomber(opts = {}) {
  const S = shared();
  const root = new THREE.Group(); const plane = new THREE.Group(); root.add(plane);
  const holes = { wing: [], tail: [], fuselage: [], engine: [] };
  // fuselaje: perfil de revolución a lo largo de X
  const pts = [[-11, 0.05], [-10, 0.45], [-7, 0.95], [-3, 1.25], [3, 1.3], [7, 1.2], [9.5, 0.95], [10.8, 0.6], [11.2, 0.05]];
  const fg = new THREE.LatheGeometry(pts.map(([x, r]) => new THREE.Vector2(r, x)), 28);
  const fus = shadowy(new THREE.Mesh(fg, S.olive)); fus.rotation.z = -Math.PI / 2; fus.position.y = 2.0; plane.add(fus);
  // morro acristalado y cabina
  const nose = new THREE.Mesh(new THREE.SphereGeometry(0.62, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), S.glass);
  nose.rotation.z = -Math.PI / 2; nose.position.set(10.75, 2.0, 0); plane.add(nose);
  const cock = new THREE.Mesh(new THREE.SphereGeometry(0.9, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), S.glass);
  cock.scale.set(1.6, 0.6, 0.9); cock.position.set(7.2, 3.05, 0); plane.add(cock);
  // insignias
  for (const side of [1, -1]) {
    const ins = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 1.3), new THREE.MeshStandardMaterial({ map: S.star, transparent: true, roughness: 0.7 }));
    ins.position.set(-4.5, 2.1, side * 1.24); ins.rotation.y = side > 0 ? 0 : Math.PI; plane.add(ins);
  }
  // alas
  for (const side of [1, -1]) {
    const w = shadowy(new THREE.Mesh(wingGeom(5.2, 2.2, 14.5, 0.55), S.olive));
    w.position.set(-2.2, 1.55, side > 0 ? 0.6 : -0.6); if (side < 0) w.scale.z = -1;
    plane.add(w);
    // motores
    for (const zz of [4.3, 8.6]) {
      const z = side * zz; const yOff = 1.62 + (zz / 14.5) * 0.35;
      const nac = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.45, 3.8, 20), S.oliveDark));
      nac.rotation.z = Math.PI / 2; nac.position.set(1.9, yOff, z); plane.add(nac);
      const cowl = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(0.66, 0.68, 0.7, 24, 1, true), S.oliveDark));
      cowl.rotation.z = Math.PI / 2; cowl.position.set(3.95, yOff, z); plane.add(cowl);
      const hub = new THREE.Mesh(new THREE.SphereGeometry(0.22, 12, 8), S.metal); hub.position.set(4.4, yOff, z); plane.add(hub);
      const prop = new THREE.Group(); prop.position.set(4.45, yOff, z);
      for (let b = 0; b < 3; b++) {
        const blade = new THREE.Group(); blade.rotation.x = (b * Math.PI * 2) / 3;
        const bm = shadowy(new THREE.Mesh(new THREE.BoxGeometry(0.05, 1.75, 0.17), S.prop)); bm.position.y = 0.95; bm.rotation.y = 0.35;
        const tp = new THREE.Mesh(new THREE.BoxGeometry(0.065, 0.2, 0.25), S.tip); tp.position.y = 1.75; tp.rotation.y = 0.35;
        blade.add(bm, tp); prop.add(blade);
      }
      prop.userData.isProp = true; plane.add(prop);
      root.userData.props = root.userData.props || []; root.userData.props.push(prop);
      holes.engine.push({ pos: new THREE.Vector3(1.9, yOff, z), r: 0.6 });
    }
  }
  // cola
  const hs = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.16, 10.5), S.olive); hs.position.set(-9.6, 2.4, 0); shadowy(hs); plane.add(hs);
  const fin = new THREE.Shape(); fin.moveTo(0, 0); fin.lineTo(3.4, 0); fin.lineTo(1.6, 3.4); fin.lineTo(0.3, 3.5); fin.lineTo(-0.3, 0.2);
  const fm = shadowy(new THREE.Mesh(new THREE.ExtrudeGeometry(fin, { depth: 0.18, bevelEnabled: false }), S.olive));
  fm.position.set(-11, 2.6, -0.09); plane.add(fm);
  // tren de aterrizaje
  for (const side of [1, -1]) {
    const wheel = shadowy(new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.2, 10, 20), S.tire)); wheel.position.set(3.0, 0.62, side * 4.3); plane.add(wheel);
    const hubw = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 0.3, 14), S.metal); hubw.rotation.x = Math.PI / 2; hubw.position.copy(wheel.position); plane.add(hubw);
    const strut = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 1.1, 8), S.metal)); strut.position.set(3.0, 1.15, side * 4.3); plane.add(strut);
  }
  const tw = shadowy(new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.1, 8, 14), S.tire)); tw.position.set(-9.2, 0.55, 0); plane.add(tw);
  const tws = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 1.1, 6), S.metal); tws.position.set(-9.2, 1.1, 0); plane.add(tws);
  // ametralladoras
  for (const [x, y, z, ry] of [[6.0, 3.0, 0, 0], [-1, 3.25, 0, 0], [10.9, 1.7, 0, 0]]) {
    const gun = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 1.2, 6), S.metal); gun.rotation.z = Math.PI / 2; gun.position.set(x + 0.6, y, z); plane.add(gun);
  }
  if (opts.holes !== false) addHoles(plane, holes, opts.seed || 7);
  root.userData.holes = holes;
  return root;
}

// ---------- Agujeros de bala: decals con borde de metal levantado y halo rojo para resaltar ----------
const holeTex = (() => {
  let t; return () => {
    if (t) return t;
    const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d');
    g.fillStyle = 'rgba(190,190,180,0.9)'; g.beginPath(); for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283, r = i % 2 ? 22 : 29; g.lineTo(32 + Math.cos(a) * r, 32 + Math.sin(a) * r); } g.fill();
    g.fillStyle = '#0b0b0b'; g.beginPath(); g.arc(32, 32, 16, 0, 7); g.fill();
    t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
  };
})();
const ringTex = (() => {
  let t; return () => {
    if (t) return t;
    const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d');
    const gr = g.createRadialGradient(32, 32, 8, 32, 32, 31); gr.addColorStop(0, 'rgba(255,40,30,0)'); gr.addColorStop(0.45, 'rgba(255,40,30,0.95)'); gr.addColorStop(1, 'rgba(255,40,30,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 64, 64); t = new THREE.CanvasTexture(c); return t;
  };
})();

function addHoles(plane, holes, seed) {
  const r = rng(seed);
  const hm = new THREE.MeshStandardMaterial({ map: holeTex(), transparent: true, roughness: 0.6, metalness: 0.4, polygonOffset: true, polygonOffsetFactor: -4 });
  const put = (group, pos, normal, size = 0.16) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), hm);
    m.position.copy(pos).addScaledVector(normal, 0.02); m.lookAt(pos.clone().add(normal)); m.rotateZ(r() * 6);
    const ring = new THREE.Mesh(new THREE.PlaneGeometry(size * 3.2, size * 3.2), new THREE.MeshBasicMaterial({ map: ringTex(), transparent: true, opacity: 0, depthWrite: false, toneMapped: false, fog: false }));
    ring.position.z = 0.01; m.add(ring);
    plane.add(m); holes[group].push({ mesh: m, ring, phase: r() * 6 });
  };
  // alas (superficie superior, a lo largo de toda la envergadura excepto en los motores)
  for (let i = 0; i < 70; i++) {
    const side = r() < 0.5 ? 1 : -1; const zAbs = 1.5 + r() * 12.5;
    if (Math.abs(zAbs - 4.3) < 0.9 || Math.abs(zAbs - 8.6) < 0.9) continue;
    const zt = zAbs / 14.5; const chord = 5.2 - zt * 3.0; const xLead = 3.0 - zt * 0.6;
    const x = xLead - 0.3 - r() * (chord - 0.6); const y = 1.55 + 0.22 * (1 - zt * 0.45) + zt * 0.35 + 0.1;
    put('wing', new THREE.Vector3(x, y, side * zAbs), new THREE.Vector3(0, 1, 0), 0.13 + r() * 0.08);
  }
  // fuselaje (lados)
  for (let i = 0; i < 70; i++) {
    const x = -8 + r() * 13, side = r() < 0.75 ? 1 : -1; const a = (r() - 0.5) * 1.6;
    const rad = x > 3 ? 1.28 : x > -3 ? 1.25 : 1.25 - ((-3 - x) / 4) * 0.3 - 0.02;
    const n = new THREE.Vector3(0, Math.sin(a), Math.cos(a) * side);
    put('fuselage', new THREE.Vector3(x, 2.0 + n.y * rad, n.z * rad), n, 0.14 + r() * 0.08);
  }
  // cola (deriva y estabilizador)
  for (let i = 0; i < 28; i++) {
    if (r() < 0.55) { const side = r() < 0.5 ? 1 : -1; put('tail', new THREE.Vector3(-10.5 + r() * 2.4, 2.9 + r() * 2.4, side * 0.1), new THREE.Vector3(0, 0, side), 0.13 + r() * 0.06); }
    else { put('tail', new THREE.Vector3(-10.4 + r() * 1.6, 2.49, (r() - 0.5) * 9.5), new THREE.Vector3(0, 1, 0), 0.13 + r() * 0.06); }
  }
  // motores: solo uno o dos rasguños
  put('engine', new THREE.Vector3(1.2, 2.3, -8.6), new THREE.Vector3(0, 1, 0), 0.1);
}

// ---------- Utilería ----------
export function makeHangar() {
  const g = new THREE.Group();
  const cc = noiseCanvas(512, 256, '#8a8f86', 6000, 81, 0.15); const cx = cc.getContext('2d');
  cx.strokeStyle = 'rgba(40,40,40,0.45)'; cx.lineWidth = 3; for (let x = 0; x < 512; x += 24) { cx.beginPath(); cx.moveTo(x, 0); cx.lineTo(x, 256); cx.stroke(); }
  const m = new THREE.MeshStandardMaterial({ map: tex(cc, 4, 1), roughness: 0.6, metalness: 0.2, side: THREE.DoubleSide });
  const shell = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(12, 12, 36, 32, 1, true, -Math.PI / 2, Math.PI), m));
  shell.rotation.z = Math.PI / 2; shell.rotation.y = Math.PI / 2; g.add(shell);
  const back = shadowy(new THREE.Mesh(new THREE.CircleGeometry(12, 32, 0, Math.PI), m)); back.position.z = -18; g.add(back);
  const door = new THREE.Mesh(new THREE.CircleGeometry(11.6, 32, 0, Math.PI), new THREE.MeshStandardMaterial({ color: '#16140f', roughness: 1 })); door.position.z = 17.6; g.add(door);
  return g;
}

export function makeTower() {
  const g = new THREE.Group();
  const brick = noiseCanvas(256, 256, '#b98e6b', 8000, 91, 0.2); const bx = brick.getContext('2d');
  bx.strokeStyle = 'rgba(90,60,40,0.5)'; for (let y = 0; y < 256; y += 16) { bx.beginPath(); bx.moveTo(0, y); bx.lineTo(256, y); bx.stroke(); }
  const bm = new THREE.MeshStandardMaterial({ map: tex(brick, 2, 2), roughness: 0.9 });
  const base = shadowy(new THREE.Mesh(new THREE.BoxGeometry(8, 9, 8), bm)); base.position.y = 4.5; g.add(base);
  const cab = shadowy(new THREE.Mesh(new THREE.BoxGeometry(6.4, 3, 6.4), new THREE.MeshStandardMaterial({ color: '#b9cfd6', roughness: 0.15, metalness: 0.2 }))); cab.position.y = 10.5; g.add(cab);
  const roof = shadowy(new THREE.Mesh(new THREE.BoxGeometry(7.6, 0.5, 7.6), new THREE.MeshStandardMaterial({ color: '#d9d2c2' }))); roof.position.y = 12.2; g.add(roof);
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 4), new THREE.MeshStandardMaterial({ color: '#ddd' })); pole.position.set(2, 14.3, 2); g.add(pole);
  return g;
}

export function makeArmorStack() {
  const g = new THREE.Group();
  const pal = shadowy(new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.16, 1.2), new THREE.MeshStandardMaterial({ color: '#8a6a42', roughness: 1 }))); pal.position.y = 0.08; g.add(pal);
  const steel = new THREE.MeshStandardMaterial({ map: tex(noiseCanvas(128, 128, '#9ca3aa', 3000, 3, 0.25)), roughness: 0.4, metalness: 0.3 });
  const r = rng(4);
  for (let i = 0; i < 9; i++) {
    const p = shadowy(new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.07, 1.0), steel));
    p.position.set((r() - 0.5) * 0.06, 0.2 + i * 0.075, (r() - 0.5) * 0.06); p.rotation.y = (r() - 0.5) * 0.06; g.add(p);
  }
  // cartel con un peso: pintado a mano
  const c = document.createElement('canvas'); c.width = 256; c.height = 128; const cx = c.getContext('2d');
  cx.fillStyle = '#e8dcc0'; cx.fillRect(0, 0, 256, 128); cx.strokeStyle = '#3a2a1a'; cx.lineWidth = 6; cx.strokeRect(4, 4, 248, 120);
  cx.fillStyle = '#7a1d14'; cx.font = 'bold 60px sans-serif'; cx.textAlign = 'center'; cx.fillText('ACERO', 128, 84);
  const sign = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 0.35), new THREE.MeshStandardMaterial({ map: new THREE.CanvasTexture(c) }));
  sign.material.map.colorSpace = THREE.SRGBColorSpace; sign.position.set(0, 0.55, 0.62); g.add(sign);
  return g;
}

export function makeTent() {
  const g = new THREE.Group();
  const cv = noiseCanvas(256, 256, '#e6dcc4', 9000, 101, 0.12);
  const cm = new THREE.MeshStandardMaterial({ map: tex(cv), roughness: 1, side: THREE.DoubleSide });
  // techo a dos aguas (prisma)
  const sh = new THREE.Shape(); sh.moveTo(-3, 0); sh.lineTo(3, 0); sh.lineTo(0, 1.6); sh.lineTo(-3, 0);
  const roof = shadowy(new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 9, bevelEnabled: false }), cm));
  roof.position.set(0, 2.2, -4.5); g.add(roof);
  const back = shadowy(new THREE.Mesh(new THREE.PlaneGeometry(9, 2.2), cm)); back.rotation.y = Math.PI / 2; back.position.set(-3, 1.1, 0); g.add(back);
  for (const z of [-4.5, 4.5]) { const s = shadowy(new THREE.Mesh(new THREE.PlaneGeometry(6, 2.2), cm)); s.position.set(0, 1.1, z); g.add(s); }
  for (const [x, z] of [[3, -4.5], [3, 4.5], [3, 0]]) { const p = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 2.3), new THREE.MeshStandardMaterial({ color: '#6b5236' }))); p.position.set(x, 1.15, z); g.add(p); }
  // cruz roja
  const c = document.createElement('canvas'); c.width = c.height = 128; const cx = c.getContext('2d');
  cx.fillStyle = '#f4f0e6'; cx.beginPath(); cx.arc(64, 64, 62, 0, 7); cx.fill(); cx.fillStyle = '#c0231b'; cx.fillRect(50, 16, 28, 96); cx.fillRect(16, 50, 96, 28);
  const ct = new THREE.CanvasTexture(c); ct.colorSpace = THREE.SRGBColorSpace;
  const cross = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 1.4), new THREE.MeshStandardMaterial({ map: ct, transparent: true }));
  cross.position.set(1.45, 3.04, 0); cross.lookAt(new THREE.Vector3(1.45 + 1.6, 3.04 + 3, 0));
  g.add(cross);
  return g;
}

export function makeCot(blanket = false) {
  const g = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ color: '#7a5c3a', roughness: 0.9 });
  const canvas = new THREE.MeshStandardMaterial({ color: '#a9ad84', roughness: 1 });
  const top = shadowy(new THREE.Mesh(new THREE.BoxGeometry(0.75, 0.06, 1.9), canvas)); top.position.y = 0.45; g.add(top);
  for (const [x, z] of [[-0.33, -0.9], [0.33, -0.9], [-0.33, 0.9], [0.33, 0.9]]) { const l = shadowy(new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.45, 0.05), wood)); l.position.set(x, 0.22, z); g.add(l); }
  if (blanket) {
    const b = shadowy(new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.14, 0.55), new THREE.MeshStandardMaterial({ color: '#8f3b32', roughness: 1 }))); b.position.set(0, 0.54, 0.6); g.add(b);
    const p = shadowy(new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.1, 0.3), new THREE.MeshStandardMaterial({ color: '#efeadf', roughness: 1 }))); p.position.set(0, 0.53, -0.7); g.add(p);
  }
  return g;
}

export function makeParkingSpot(num) {
  const c = document.createElement('canvas'); c.width = 512; c.height = 512; const g = c.getContext('2d');
  g.clearRect(0, 0, 512, 512); g.strokeStyle = 'rgba(250,225,120,1)'; g.lineWidth = 16; g.strokeRect(20, 20, 472, 472);
  g.fillStyle = 'rgba(250,225,120,1)'; g.font = 'bold 160px sans-serif'; g.textAlign = 'center'; g.fillText(String(num), 256, 300);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(26, 26), new THREE.MeshStandardMaterial({ map: t, transparent: true, roughness: 0.9, polygonOffset: true, polygonOffsetFactor: -2 }));
  m.rotation.x = -Math.PI / 2; m.receiveShadow = true; return m;
}

export function makeChocks() {
  const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: '#8b5e34', roughness: 1 });
  for (const z of [-0.5, 0.5]) { const c = shadowy(new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.25, 0.4), m)); c.position.set(0, 0.12, z); g.add(c); }
  return g;
}

export function makeWindsock() {
  const g = new THREE.Group();
  const pole = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.08, 6, 8), new THREE.MeshStandardMaterial({ color: '#ddd' }))); pole.position.y = 3; g.add(pole);
  const sock = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.18, 2.2, 12, 4, true), new THREE.MeshStandardMaterial({ color: '#e76b2a', side: THREE.DoubleSide })));
  sock.rotation.z = Math.PI / 2 - 0.2; sock.position.set(1.15, 5.7, 0); g.add(sock); g.userData.sock = sock;
  return g;
}

export function makeFuelTruck() {
  const g = new THREE.Group(); const S = shared();
  const body = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.1, 5, 18), S.oliveDark)); body.rotation.z = Math.PI / 2; body.position.set(-0.8, 1.7, 0); g.add(body);
  const cab = shadowy(new THREE.Mesh(new THREE.BoxGeometry(1.8, 1.8, 2.2), S.olive)); cab.position.set(2.6, 1.5, 0); g.add(cab);
  const win = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 0.7), S.glass); win.position.set(3.51, 1.9, 0); win.rotation.y = Math.PI / 2; g.add(win);
  for (const x of [-2.2, 0.2, 2.6]) for (const z of [-1.05, 1.05]) { const w = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.35, 16), S.tire)); w.rotation.x = Math.PI / 2; w.position.set(x, 0.5, z); g.add(w); }
  return g;
}

// humo del motor dañado del avión que aterriza
export function makeSmoke(n = 40) {
  const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d');
  const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(60,55,50,0.8)'); gr.addColorStop(1, 'rgba(60,55,50,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c); const grp = new THREE.Group();
  for (let i = 0; i < n; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false })); grp.add(s); }
  return grp;
}
