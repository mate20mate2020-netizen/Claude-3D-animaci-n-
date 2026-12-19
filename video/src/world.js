// Mundo 3D: aeródromo inglés de 1943, pintado con colores saturados y contorno de tinta
// (look "mundo estilizado + personajes 2D" de los shorts de referencia). Todo construido con código.
import * as THREE from 'three';
import { mergeVertices, mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { rng, noiseCanvas } from './util.js';

const tex = (canvas, rx = 1, ry = 1) => {
  const t = new THREE.CanvasTexture(canvas);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
};
const shadowy = (m) => { m.castShadow = true; m.receiveShadow = true; return m; };
const std = (o) => new THREE.MeshStandardMaterial(Object.assign({ roughness: 0.8 }, o));
const canvas2d = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };

// ---------- Contorno de tinta (casco invertido) ----------
const HULL = new WeakMap();
function hullGeo(geo) {
  if (HULL.has(geo)) return HULL.get(geo);
  let g = new THREE.BufferGeometry(); g.setAttribute('position', geo.attributes.position.clone());
  if (geo.index) g.setIndex(geo.index.clone());
  g = mergeVertices(g, 1e-3); g.computeVertexNormals(); HULL.set(geo, g); return g;
}
const INKMAT = new Map();
function inkMaterial(thick) {
  if (INKMAT.has(thick)) return INKMAT.get(thick);
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide, fog: true,
    uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { thick: { value: thick }, color: { value: new THREE.Color('#1b1510') } }]),
    vertexShader: `uniform float thick;
      #include <common>
      #include <fog_pars_vertex>
      void main(){
        mat4 mm = modelMatrix;
        #ifdef USE_INSTANCING
          mm = modelMatrix * instanceMatrix;
        #endif
        vec4 wp = mm * vec4(position, 1.0);
        float d = distance(wp.xyz, cameraPosition);
        vec3 wn = normalize(mat3(mm) * normal);
        wp.xyz += wn * thick * clamp(d / 10.0, 0.35, 5.0);
        vec4 mvPosition = viewMatrix * wp;
        gl_Position = projectionMatrix * mvPosition;
        #include <fog_vertex>
      }`,
    fragmentShader: `uniform vec3 color;
      #include <common>
      #include <fog_pars_fragment>
      void main(){ gl_FragColor = vec4(color, 1.0);
        #include <fog_fragment>
      }`,
  });
  INKMAT.set(thick, m); return m;
}
export function ink(root, thick = 0.022) {
  const list = [];
  root.traverse((o) => { if (o.isMesh && !o.userData.noInk && !o.userData.isInk) list.push(o); });
  for (const m of list) {
    const gt = m.geometry.type;
    if (gt === 'PlaneGeometry' || gt === 'CircleGeometry' || gt === 'ShapeGeometry' || m.material.transparent) continue;
    const g = hullGeo(m.geometry);
    const h = m.isInstancedMesh ? new THREE.InstancedMesh(g, inkMaterial(thick), m.count) : new THREE.Mesh(g, inkMaterial(thick));
    if (m.isInstancedMesh) { h.instanceMatrix = m.instanceMatrix; h.frustumCulled = false; m.frustumCulled = false; }
    h.userData.isInk = true; m.add(h);
  }
  return root;
}

// ---------- Cielo azul brillante ----------
export function makeSky() {
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false, toneMapped: false,
    uniforms: {
      top: { value: new THREE.Color('#3f8ff0') }, mid: { value: new THREE.Color('#cfe8ff') },
      bottom: { value: new THREE.Color('#cfe8ff') }, sunDir: { value: new THREE.Vector3(0, 0.5, 1) },
      sunColor: { value: new THREE.Color('#fff6d8') }, glow: { value: 1 },
    },
    vertexShader: `varying vec3 vDir; void main(){ vDir = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform vec3 top, mid, bottom, sunDir, sunColor; uniform float glow; varying vec3 vDir;
      void main(){ float h = vDir.y;
        vec3 c = h > 0.0 ? mix(mid, top, pow(clamp(h*2.2,0.,1.),0.55)) : bottom;
        float d = max(dot(normalize(vDir), normalize(sunDir)), 0.0);
        c += sunColor * (pow(d, 700.0)*3.0 + pow(d, 16.0)*0.30*glow + pow(d,4.0)*0.10*glow);
        gl_FragColor = vec4(c,1.); }`,
  });
  return new THREE.Mesh(new THREE.SphereGeometry(2200, 32, 16), mat);
}

function cumulus(seed) {
  const [c, g] = canvas2d(512, 256); const r = rng(seed);
  const blobs = [];
  for (let i = 0; i < 16; i++) {
    const x = 90 + r() * 330, rad = 34 + r() * 52 * (1 - Math.abs(x - 256) / 300);
    blobs.push([x, 190 - rad * (0.55 + r() * 0.5), rad]);
  }
  g.save(); g.beginPath(); g.rect(0, 0, 512, 196); g.clip();
  g.fillStyle = '#b9cbe6'; for (const [x, y, s] of blobs) { g.beginPath(); g.arc(x, y + 6, s, 0, 7); g.fill(); }
  g.fillStyle = '#e8f0fb'; for (const [x, y, s] of blobs) { g.beginPath(); g.arc(x - s * 0.08, y - s * 0.12, s * 0.9, 0, 7); g.fill(); }
  g.fillStyle = '#ffffff'; for (const [x, y, s] of blobs) { g.beginPath(); g.arc(x - s * 0.18, y - s * 0.28, s * 0.66, 0, 7); g.fill(); }
  g.restore();
  const out = canvas2d(512, 256); out[1].filter = 'blur(2.5px)'; out[1].drawImage(c, 0, 0);
  const t = new THREE.CanvasTexture(out[0]); t.colorSpace = THREE.SRGBColorSpace; return t;
}
export function makeClouds(scene) {
  const texs = [1, 2, 3, 4].map((s) => cumulus(s * 17));
  const group = new THREE.Group(); const rr = rng(21);
  for (let i = 0; i < 22; i++) {
    const m = new THREE.SpriteMaterial({ map: texs[i % 4], transparent: true, depthWrite: false, fog: false, toneMapped: false });
    const s = new THREE.Sprite(m);
    const a = rr() * Math.PI * 2, d = 650 + rr() * 650;
    s.position.set(Math.cos(a) * d, 110 + rr() * 220, Math.sin(a) * d);
    const w = 320 + rr() * 300; s.scale.set(w, w * 0.5, 1);
    s.userData.speed = 0.8 + rr(); s.userData.base = s.position.clone();
    group.add(s);
  }
  scene.add(group);
  return group;
}

// ---------- Texturas pintadas ----------
export function grassTile() {
  const [c, g] = canvas2d(512, 512); const r = rng(77);
  g.fillStyle = '#5fb236'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 40; i++) { // manchas grandes de variación
    const x = r() * 512, y = r() * 512, s = 40 + r() * 90; const gr = g.createRadialGradient(x, y, 0, x, y, s);
    const col = r() < 0.5 ? '120,200,70' : '40,110,30'; gr.addColorStop(0, `rgba(${col},0.35)`); gr.addColorStop(1, `rgba(${col},0)`);
    g.fillStyle = gr; g.fillRect(0, 0, 512, 512);
  }
  const cols = ['#4b9c2c', '#6cc23f', '#86d24c', '#3f8a28', '#9bd95a', '#559f30'];
  g.lineCap = 'round';
  for (let i = 0; i < 14000; i++) {
    const x = r() * 512, y = r() * 512, l = 4 + r() * 8; g.strokeStyle = cols[(r() * cols.length) | 0]; g.globalAlpha = 0.55 + r() * 0.4; g.lineWidth = 1.5 + r() * 1.5;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 5, y - l); g.stroke();
  }
  for (let i = 0; i < 60; i++) { // florcitas
    g.globalAlpha = 1; g.fillStyle = r() < 0.6 ? '#fff6c8' : '#ffd23f'; const x = r() * 512, y = r() * 512; g.beginPath(); g.arc(x, y, 2 + r() * 1.5, 0, 7); g.fill();
  }
  g.globalAlpha = 1; return c;
}

function concreteTile() {
  const c = noiseCanvas(1024, 1024, '#d9ccb0', 50000, 11, 0.12); const g = c.getContext('2d'); const r = rng(13);
  for (let i = 0; i < 16; i++) { // losas con tono propio
    const x = (i % 4) * 256, y = Math.floor(i / 4) * 256; g.fillStyle = `rgba(${r() < 0.5 ? '255,250,235' : '120,100,80'},${0.04 + r() * 0.06})`; g.fillRect(x, y, 256, 256);
  }
  for (let i = 0; i < 26; i++) {
    const x = r() * 1024, y = r() * 1024, s = 14 + r() * 60;
    const gr = g.createRadialGradient(x, y, 0, x, y, s); gr.addColorStop(0, 'rgba(70,55,40,0.22)'); gr.addColorStop(1, 'rgba(70,55,40,0)');
    g.fillStyle = gr; g.beginPath(); g.ellipse(x, y, s, s * 0.6, r() * 3, 0, 7); g.fill();
  }
  g.strokeStyle = 'rgba(60,50,40,0.55)'; g.lineWidth = 1.4;
  for (let i = 0; i < 40; i++) { let x = r() * 1024, y = r() * 1024; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 6; k++) { x += (r() - 0.5) * 34; y += (r() - 0.5) * 34; g.lineTo(x, y); } g.stroke(); }
  for (let i = 0; i <= 1024; i += 256) {
    g.fillStyle = 'rgba(80,68,52,0.75)'; g.fillRect(i - 3, 0, 6, 1024); g.fillRect(0, i - 3, 1024, 6);
    g.fillStyle = 'rgba(255,250,235,0.35)'; g.fillRect(i + 3, 0, 2, 1024); g.fillRect(0, i + 3, 1024, 2);
  }
  for (let i = 0; i < 50; i++) { // yuyitos en las juntas
    const along = r() * 1024, j = Math.round(r() * 4) * 256; const [x, y] = r() < 0.5 ? [j, along] : [along, j];
    g.fillStyle = ['#5aa832', '#7cc444', '#3f8a28'][(r() * 3) | 0]; g.beginPath(); g.ellipse(x, y, 2 + r() * 3, 1.5 + r() * 2, r() * 3, 0, 7); g.fill();
  }
  return c;
}

function patchwork() {
  const S = 2048, N = 22, cell = S / N; const [c, g] = canvas2d(S, S); const r = rng(5);
  g.fillStyle = '#7fbf45'; g.fillRect(0, 0, S, S);
  const P = []; for (let j = 0; j <= N; j++) { P.push([]); for (let i = 0; i <= N; i++) P[j].push([i * cell + (i % N ? (r() - 0.5) * cell * 0.6 : 0), j * cell + (j % N ? (r() - 0.5) * cell * 0.6 : 0)]); }
  const cols = ['#8cc84b', '#a7d35a', '#6fb23d', '#c9d867', '#e6cf6a', '#7ab648', '#93c255', '#b9c95c', '#d9b65a', '#5fa83a'];
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const q = [P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]];
    g.fillStyle = cols[(r() * cols.length) | 0]; g.beginPath(); q.forEach(([x, y]) => g.lineTo(x, y)); g.closePath(); g.fill();
    if (r() < 0.45) { // surcos
      g.save(); g.clip(); g.strokeStyle = 'rgba(80,90,30,0.25)'; g.lineWidth = 2; const a = r() * 3;
      for (let k = -cell * 2; k < cell * 2; k += 7) { const cx = q[0][0] + cell / 2, cy = q[0][1] + cell / 2; g.beginPath(); g.moveTo(cx + Math.cos(a) * -cell * 2 + Math.sin(a) * k, cy + Math.sin(a) * -cell * 2 - Math.cos(a) * k); g.lineTo(cx + Math.cos(a) * cell * 2 + Math.sin(a) * k, cy + Math.sin(a) * cell * 2 - Math.cos(a) * k); g.stroke(); }
      g.restore();
    }
  }
  g.strokeStyle = '#3b6f26'; g.lineWidth = 6; g.lineJoin = 'round';
  for (let j = 0; j <= N; j++) { g.beginPath(); for (let i = 0; i <= N; i++) g.lineTo(...P[j][i]); g.stroke(); }
  for (let i = 0; i <= N; i++) { g.beginPath(); for (let j = 0; j <= N; j++) g.lineTo(...P[j][i]); g.stroke(); }
  for (let k = 0; k < 1400; k++) { // árboles en los setos
    const j = (r() * N) | 0, i = (r() * N) | 0; const [a, b] = r() < 0.5 ? [P[j][i], P[j][i + 1]] : [P[j][i], P[j + 1][i]]; const u = r();
    g.fillStyle = r() < 0.5 ? '#2f5e1f' : '#447f2a'; g.beginPath(); g.arc(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, 4 + r() * 6, 0, 7); g.fill();
  }
  return c;
}

let CONC;
export function concreteMat() {
  if (!CONC) { const t = tex(concreteTile()); t.repeat.set(1 / 16, 1 / 16); CONC = std({ map: t, roughness: 0.92 }); }
  return CONC;
}

// ---------- Suelo, pistas y pasto ----------
export const PAVED = {
  pad: { x0: -17, x1: 21, z0: -18, z1: 16 },
  tracks: [{ x0: -4, x1: 4, z0: 15, z1: 142 }, { x0: -4, x1: 4, z0: -56, z1: -17 }],
  pans: [], // círculos {x,z,r}; los agrega makeParkingSpot
  runway: { z: -75, w: 45 },
  floors: [{ x0: -15.6, x1: -9.4, z0: 19.4, z1: 28.6 }],
};
export function isPaved(x, z, m = 0) {
  const inR = (b) => x > b.x0 - m && x < b.x1 + m && z > b.z0 - m && z < b.z1 + m;
  if (inR(PAVED.pad) || PAVED.tracks.some(inR) || PAVED.floors.some(inR)) return true;
  if (Math.abs(z - PAVED.runway.z) < PAVED.runway.w / 2 + m) return true;
  return PAVED.pans.some((p) => Math.hypot(x - p.x, z - p.z) < p.r + m);
}
const rrect = (x0, x1, z0, z1, rad) => {
  const s = new THREE.Shape(); const [a, b, c, d] = [x0, x1, -z1, -z0];
  s.moveTo(a + rad, c); s.lineTo(b - rad, c); s.quadraticCurveTo(b, c, b, c + rad); s.lineTo(b, d - rad); s.quadraticCurveTo(b, d, b - rad, d);
  s.lineTo(a + rad, d); s.quadraticCurveTo(a, d, a, d - rad); s.lineTo(a, c + rad); s.quadraticCurveTo(a, c, a + rad, c); return s;
};
function paved(shape, y) {
  const m = new THREE.Mesh(new THREE.ShapeGeometry(shape, 16), concreteMat()); m.rotation.x = -Math.PI / 2; m.position.y = y; m.receiveShadow = true; return m;
}
export function terrainHeight(x, z) {
  const r = Math.hypot(x, z); const k = Math.min(1, Math.max(0, (r - 250) / 320)); const kk = k * k * (3 - 2 * k);
  return kk * (14 + 12 * Math.sin(x * 0.006 + 0.5) + 10 * Math.cos(z * 0.0047 + 1) + 7 * Math.sin(x * 0.013 + z * 0.011)) + Math.max(0, r - 700) * 0.12;
}

export function makeGround(scene) {
  // colinas con parcelas de cultivo
  const tg = new THREE.PlaneGeometry(3000, 3000, 180, 180); tg.rotateX(-Math.PI / 2);
  const p = tg.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, terrainHeight(p.getX(i), p.getZ(i)) - 0.08);
  tg.computeVertexNormals();
  const pw = tex(patchwork()); pw.wrapS = pw.wrapT = THREE.ClampToEdgeWrapping;
  const terrain = new THREE.Mesh(tg, std({ map: pw, roughness: 1 })); terrain.receiveShadow = true; scene.add(terrain);
  // pradera cercana
  const gt = tex(grassTile(), 1, 1); gt.repeat.set(1 / 7, 1 / 7);
  const discShape = new THREE.Shape(); discShape.absarc(0, 0, 265, 0, Math.PI * 2);
  const disc = new THREE.Mesh(new THREE.ShapeGeometry(discShape, 64), std({ map: gt, roughness: 1 }));
  disc.rotation.x = -Math.PI / 2; disc.position.y = 0; disc.receiveShadow = true; scene.add(disc);

  // plataforma, calles de rodaje, pista
  const P = PAVED.pad; scene.add(paved(rrect(P.x0, P.x1, P.z0, P.z1, 5), 0.02));
  for (const t of PAVED.tracks) scene.add(paved(rrect(t.x0, t.x1, t.z0, t.z1, 0.5), 0.018));
  const yl = new THREE.MeshStandardMaterial({ color: '#f2c230', roughness: 0.7, polygonOffset: true, polygonOffsetFactor: -2 });
  for (const t of PAVED.tracks) { const l = new THREE.Mesh(new THREE.PlaneGeometry(0.3, t.z1 - t.z0 - 2), yl); l.rotation.x = -Math.PI / 2; l.position.set(0, 0.03, (t.z0 + t.z1) / 2); l.receiveShadow = true; scene.add(l); }
  const rc = noiseCanvas(256, 1024, '#66625c', 20000, 17, 0.2); const rg = rc.getContext('2d'); rg.fillStyle = 'rgba(250,248,240,0.95)';
  for (let y = 0; y < 1024; y += 128) rg.fillRect(122, y, 12, 64);
  rg.fillRect(8, 0, 6, 1024); rg.fillRect(242, 0, 6, 1024);
  const rt = tex(rc, 1, 1); rt.rotation = Math.PI / 2; rt.repeat.set(12, 1);
  const runway = new THREE.Mesh(new THREE.PlaneGeometry(1200, 45), std({ map: rt, roughness: 0.9 }));
  runway.rotation.x = -Math.PI / 2; runway.position.set(0, 0.025, -75); runway.receiveShadow = true; scene.add(runway);
}

// pasto en 3D: matas instanciadas que se mecen con el viento
export function makeGrass(scene, count = 36000) {
  const blades = 7; const pos = [], col = [], nor = [], idx = []; const r = rng(31);
  const base = new THREE.Color('#2f6a1e'), tip = new THREE.Color('#a6e352'), mid = new THREE.Color('#5cb135');
  for (let b = 0; b < blades; b++) {
    const a = r() * Math.PI * 2, rad = r() * 0.16, ox = Math.cos(a) * rad, oz = Math.sin(a) * rad;
    const yaw = r() * Math.PI, h = 0.22 + r() * 0.26, w = 0.035 + r() * 0.025, lean = (r() - 0.5) * 0.25;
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
  const uTime = { value: 0 };
  mat.onBeforeCompile = (s) => {
    s.uniforms.uTime = uTime;
    s.vertexShader = 'uniform float uTime;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      vec3 ip = vec3(instanceMatrix[3][0], 0.0, instanceMatrix[3][2]);
      float sw = sin(uTime * 1.9 + ip.x * 0.35 + ip.z * 0.22) + 0.5 * sin(uTime * 3.1 + ip.x * 0.9);
      transformed.x += sw * position.y * 0.16; transformed.z += cos(uTime * 1.3 + ip.z * 0.3) * position.y * 0.08;`);
    // las hojas siempre se iluminan como el suelo (normal hacia arriba), de cualquier lado
    s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n normal = normalize(vNormal);');
  };
  const inst = new THREE.InstancedMesh(g, mat, count); const M = new THREE.Matrix4(); const C = new THREE.Color();
  const r3 = rng(32); let n = 0, guard = 0;
  while (n < count && guard++ < count * 20) {
    const x = -70 + r3() * 140, z = -48 + r3() * 150;
    if (isPaved(x, z, 0.15)) continue;
    const d = Math.hypot(x - 4, z - 12); if (r3() > Math.min(1, (26 / d) ** 2)) continue;
    const s = 0.75 + r3() * 0.7;
    M.compose(new THREE.Vector3(x, 0, z), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), r3() * 6.28), new THREE.Vector3(s, s * (0.8 + r3() * 0.5), s));
    inst.setMatrixAt(n, M); const k = 0.85 + r3() * 0.3; inst.setColorAt(n, C.setRGB(k * (0.9 + r3() * 0.25), k, k * (0.85 + r3() * 0.2))); n++;
  }
  inst.count = n; inst.receiveShadow = true; inst.frustumCulled = false; scene.add(inst);
  return { update: (t) => { uTime.value = t; } };
}

// ---------- Árboles caricaturescos ----------
let TOON;
export function toonGradient() {
  if (TOON) return TOON;
  const d = new Uint8Array([90, 170, 255]); TOON = new THREE.DataTexture(d, 3, 1, THREE.RedFormat);
  TOON.minFilter = TOON.magFilter = THREE.NearestFilter; TOON.needsUpdate = true; return TOON;
}
export function crownGeo(kind, seed) {
  const r = rng(seed); const parts = [];
  const n = kind === 'poplar' ? 4 : 6;
  for (let i = 0; i < n; i++) {
    const s = kind === 'poplar' ? 1.1 - i * 0.12 : 1.0 + r() * 0.5;
    const g = new THREE.IcosahedronGeometry(s, 1);
    if (kind === 'poplar') g.translate((r() - 0.5) * 0.4, i * 1.25, (r() - 0.5) * 0.4);
    else { const a = r() * 6.28, rr = i ? 0.9 + r() * 0.4 : 0; g.translate(Math.cos(a) * rr, (i ? 0.2 + r() * 1.1 : 0.4), Math.sin(a) * rr); }
    parts.push(g);
  }
  return mergeGeometries(parts);
}
export function makeTrees(scene) {
  const trunkG = new THREE.CylinderGeometry(0.22, 0.34, 3, 7);
  const trunkM = new THREE.MeshToonMaterial({ color: '#7a4f2c', gradientMap: toonGradient() });
  const crownM = new THREE.MeshToonMaterial({ color: '#ffffff', gradientMap: toonGradient() });
  const kinds = [['oak', 3], ['oak', 9], ['poplar', 5]];
  const spots = [[], [], []]; const r = rng(41);
  const add = (x, z, s, k) => { if (isPaved(x, z, 5)) return; spots[k].push([x, terrainHeight(x, z), z, s]); };
  for (let i = 0; i < 520; i++) { // anillo en el horizonte
    const a = r() * Math.PI * 2, d = 95 + Math.pow(r(), 0.8) * 230; const x = Math.cos(a) * d, z = Math.sin(a) * d;
    if (Math.abs(z + 75) < 40) continue;
    add(x, z, 1.1 + r() * 1.3, r() < 0.25 ? 2 : (r() < 0.5 ? 0 : 1));
  }
  for (const [x0, z0, x1, z1] of [[-60, 40, -60, 160], [60, -30, 60, 160], [-120, -20, -60, -30]]) { // filas de álamos
    for (let u = 0; u <= 1; u += 0.06) add(x0 + (x1 - x0) * u + (r() - 0.5), z0 + (z1 - z0) * u, 1.2 + r() * 0.4, 2);
  }
  for (const [x, z, n] of [[-38, 24, 4], [-40, 48, 3], [40, 18, 3], [34, -24, 4], [-22, -32, 3], [24, 46, 2]]) { // bosquecitos cerca
    for (let i = 0; i < n; i++) add(x + (r() - 0.5) * 9, z + (r() - 0.5) * 9, 1.0 + r() * 0.6, r() < 0.3 ? 2 : (i % 2));
  }
  const M = new THREE.Matrix4(); const C = new THREE.Color(); const greens = ['#4f9e2c', '#5fb33a', '#3d8a29', '#78bf3c', '#2f7a2a', '#8cc63f'];
  kinds.forEach(([kind, seed], k) => {
    const L = spots[k]; if (!L.length) return;
    const crown = new THREE.InstancedMesh(crownGeo(kind, seed), crownM, L.length);
    const trunk = new THREE.InstancedMesh(trunkG, trunkM, L.length);
    L.forEach(([x, y, z, s], i) => {
      const q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), r() * 6.28);
      M.compose(new THREE.Vector3(x, y + 1.5 * s, z), q, new THREE.Vector3(s, s, s)); trunk.setMatrixAt(i, M);
      const sc = kind === 'poplar' ? new THREE.Vector3(s * 1.2, s * 1.3, s * 1.2) : new THREE.Vector3(s * 1.5, s * 1.35, s * 1.5);
      M.compose(new THREE.Vector3(x, y + (kind === 'poplar' ? 3.2 : 3.6) * s, z), q, sc); crown.setMatrixAt(i, M);
      crown.setColorAt(i, C.set(greens[(r() * greens.length) | 0]));
    });
    crown.castShadow = trunk.castShadow = true; crown.receiveShadow = true; scene.add(trunk, crown);
    ink(crown, 0.03); ink(trunk, 0.03);
  });
}

// ---------- Bombardero B-17G estilizado, a partir de fotos reales ----------
// Referencias: motores Wright R-1820 Cyclone (radial de 9 cilindros, capota abierta adelante),
// hélices Hamilton Standard de 3 palas tipo "paleta" (negras, punta amarilla, 3,53 m de diámetro),
// aleta dorsal enorme con filete sobre el lomo, torreta de mentón, torreta dorsal, torreta ventral "bola",
// ventanillas de los artilleros laterales y puesto de cola. Pintura: verde oliva arriba, gris neutro abajo.
function panelTexture(base, seed) {
  const c = noiseCanvas(512, 512, base, 7000, seed, 0.07);
  const g = c.getContext('2d'); const r = rng(seed + 1);
  for (let i = 0; i < 18; i++) { // parches de pintura retocada y desgaste
    g.fillStyle = r() < 0.5 ? 'rgba(255,255,240,0.08)' : 'rgba(40,40,20,0.08)'; g.fillRect(r() * 512, r() * 512, 40 + r() * 120, 30 + r() * 60);
  }
  g.strokeStyle = 'rgba(25,30,15,0.5)'; g.lineWidth = 2.5;
  for (let x = 0; x < 512; x += 64 + Math.floor(r() * 3) * 16) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 512); g.stroke(); }
  for (let y = 0; y < 512; y += 96) { g.beginPath(); g.moveTo(0, y); g.lineTo(512, y); g.stroke(); }
  g.fillStyle = 'rgba(20,20,10,0.35)';
  for (let x = 5; x < 512; x += 64) for (let y = 0; y < 512; y += 10) g.fillRect(x, y, 2, 2);
  return tex(c, 2, 1);
}
function starInsignia() {
  const [c, g] = canvas2d(512, 256);
  g.fillStyle = '#f2efe4'; g.fillRect(40, 100, 432, 56);
  g.fillStyle = '#1f3f8a'; g.beginPath(); g.arc(256, 128, 100, 0, 7); g.fill();
  g.fillStyle = '#f2efe4'; g.beginPath();
  for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? 36 : 92; g.lineTo(256 + Math.cos(a) * rr, 128 + Math.sin(a) * rr); }
  g.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
function tailMark(letter) {
  const [c, g] = canvas2d(256, 256);
  g.fillStyle = '#f4f1e6'; g.beginPath(); g.moveTo(128, 14); g.lineTo(244, 230); g.lineTo(12, 230); g.closePath(); g.fill();
  g.lineWidth = 8; g.strokeStyle = '#1b1510'; g.stroke();
  g.fillStyle = '#1b1510'; g.font = '900 110px Montserrat, sans-serif'; g.textAlign = 'center'; g.fillText(letter, 128, 205);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
function finTexture() { // aletas de refrigeración de los cilindros
  const [c, g] = canvas2d(64, 128); g.fillStyle = '#3d4044'; g.fillRect(0, 0, 64, 128);
  for (let y = 0; y < 128; y += 8) { g.fillStyle = '#8a8f94'; g.fillRect(0, y, 64, 3); g.fillStyle = '#23262a'; g.fillRect(0, y + 3, 64, 2); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}

// verde oliva arriba, gris neutro abajo, con una transición suave según hacia dónde mira cada vértice
const OD = new THREE.Color('#6f7d3c'), NG = new THREE.Color('#9da3a2');
function twoTone(geo, top = OD, bot = NG, a = -0.55, b = -0.15) {
  if (!geo.attributes.normal) geo.computeVertexNormals();
  const n = geo.attributes.normal, col = new Float32Array(n.count * 3), c = new THREE.Color();
  for (let i = 0; i < n.count; i++) {
    const t = Math.min(1, Math.max(0, (n.getY(i) - a) / (b - a))); c.copy(bot).lerp(top, t * t * (3 - 2 * t));
    col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;
  }
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3)); return geo;
}

const SHARED = {};
function shared() {
  if (SHARED.ok) return SHARED;
  SHARED.olive = std({ map: panelTexture('#76843f', 51), roughness: 0.55, metalness: 0.1 });
  SHARED.oliveDark = std({ map: panelTexture('#5f6d34', 61), roughness: 0.5, metalness: 0.12 });
  SHARED.skin = std({ map: panelTexture('#e8e8de', 52), vertexColors: true, roughness: 0.55, metalness: 0.08 });
  SHARED.metal = std({ color: '#5b5f63', roughness: 0.35, metalness: 0.4 });
  SHARED.engine = std({ map: finTexture(), roughness: 0.45, metalness: 0.35 });
  SHARED.case = std({ color: '#55595e', roughness: 0.4, metalness: 0.35 });
  SHARED.dark = std({ color: '#1e2023', roughness: 0.6 });
  SHARED.glass = std({ color: '#cfeaff', roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.55, emissive: '#3a6a90', emissiveIntensity: 0.35 });
  SHARED.tire = std({ color: '#262626', roughness: 0.9 });
  SHARED.blade = std({ vertexColors: true, roughness: 0.42, metalness: 0.15 });
  SHARED.red = std({ color: '#c8372d', roughness: 0.6 });
  SHARED.star = starInsignia(); SHARED.tail = tailMark('K');
  SHARED.ok = true; return SHARED;
}

function wingGeom(rootChord, tipChord, span, thick) {
  const s = new THREE.Shape();
  s.moveTo(0, 0); s.quadraticCurveTo(rootChord * 0.25, thick, rootChord, thick * 0.15); s.lineTo(rootChord, -thick * 0.05);
  s.quadraticCurveTo(rootChord * 0.3, -thick * 0.45, 0, 0);
  const g = new THREE.ExtrudeGeometry(s, { depth: span, bevelEnabled: false, steps: 6, curveSegments: 10 });
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const z = p.getZ(i) / span, k = 1 - z * (1 - tipChord / rootChord);
    p.setX(i, rootChord - (rootChord - p.getX(i)) * k - z * 0.6); p.setY(i, p.getY(i) * (1 - z * 0.45) + z * 0.35);
  }
  g.computeVertexNormals(); return twoTone(g);
}

// pala Hamilton Standard: planta tipo paleta, perfil delgado, torsión de 55° en la raíz a 16° en la punta
let BLADE;
function bladeGeom() {
  if (BLADE) return BLADE;
  const R0 = 0.16, R1 = 1.76, ST = 22, SEG = 10; const pos = [], col = [], idx = [];
  const black = new THREE.Color('#1c1d20'), yellow = new THREE.Color('#f2c230');
  const width = (u) => { // u: 0 raíz .. 1 punta
    if (u < 0.12) return 0.09 + u / 0.12 * 0.06;
    const tip = u > 0.86 ? Math.sqrt(Math.max(0, 1 - ((u - 0.86) / 0.14) ** 2)) : 1;
    return (0.15 + 0.15 * Math.sin(Math.min(1, (u - 0.12) / 0.5) * Math.PI / 2)) * tip + 0.004;
  };
  for (let i = 0; i <= ST; i++) {
    const u = i / ST, r = R0 + (R1 - R0) * u, w = width(u), th = u < 0.12 ? 0.08 : lerpN(0.05, 0.018, u);
    const pitch = THREE.MathUtils.degToRad(lerpN(55, 16, u));
    const c = r > 1.6 ? yellow : black;
    for (let j = 0; j < SEG; j++) {
      const a = (j / SEG) * Math.PI * 2; let ax = Math.cos(a) * th / 2, tz = Math.sin(a) * w / 2;
      if (Math.cos(a) < 0) ax *= 0.35; // perfil aerodinámico: cara trasera casi plana
      const x = ax * Math.cos(pitch) - tz * Math.sin(pitch), z = ax * Math.sin(pitch) + tz * Math.cos(pitch);
      pos.push(x, r, z); col.push(c.r, c.g, c.b);
    }
  }
  for (let i = 0; i < ST; i++) for (let j = 0; j < SEG; j++) {
    const a = i * SEG + j, b = i * SEG + (j + 1) % SEG, c2 = a + SEG, d = b + SEG; idx.push(a, c2, b, b, c2, d);
  }
  const tipI = pos.length / 3; pos.push(0, R1 + 0.005, 0); col.push(yellow.r, yellow.g, yellow.b);
  for (let j = 0; j < SEG; j++) idx.push(ST * SEG + j, tipI, ST * SEG + (j + 1) % SEG);
  BLADE = new THREE.BufferGeometry(); BLADE.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  BLADE.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); BLADE.setIndex(idx); BLADE.computeVertexNormals();
  return BLADE;
}
const lerpN = (a, b, t) => a + (b - a) * t;
const lathe = (pts, seg = 28) => new THREE.LatheGeometry(pts.map(([r, y]) => new THREE.Vector2(r, y)), seg);

// motor completo (capota abierta, radial de 9 cilindros, buje y hélice) mirando hacia +x, con la boca de la capota en x=0
let ENG;
function engineParts() {
  if (ENG) return ENG;
  const toX = (g) => g.rotateZ(-Math.PI / 2);
  ENG = {
    cowl: twoTone(toX(lathe([[0.57, -0.55], [0.56, -0.06], [0.6, 0.02], [0.67, 0.02], [0.72, -0.07], [0.74, -0.35], [0.72, -0.9]], 32))),
    nacelle: twoTone(toX(lathe([[0.72, -0.9], [0.66, -0.98], [0.66, -1.7], [0.62, -2.4], [0.5, -3.2], [0.3, -3.9], [0.04, -4.2]], 28))),
    crank: toX(new THREE.CylinderGeometry(0.27, 0.27, 0.22, 18)),
    dome: toX(new THREE.SphereGeometry(0.25, 18, 10, 0, Math.PI * 2, 0, Math.PI / 2)),
    cyl: new THREE.CylinderGeometry(0.075, 0.095, 0.3, 10, 1, false),
    head: new THREE.BoxGeometry(0.11, 0.07, 0.16),
    rod: new THREE.CylinderGeometry(0.012, 0.012, 0.3, 4),
    hub: toX(new THREE.SphereGeometry(0.19, 16, 10)),
    barrel: toX(new THREE.CylinderGeometry(0.13, 0.17, 0.22, 14)),
    cuff: new THREE.CylinderGeometry(0.06, 0.07, 0.18, 10),
    turbo: new THREE.CylinderGeometry(0.24, 0.24, 0.1, 16),
  };
  return ENG;
}
function makeEngine(S, scale = 1, propAngle = 0) {
  const E = engineParts(); const g = new THREE.Group();
  g.add(shadowy(new THREE.Mesh(E.cowl, S.skin)), shadowy(new THREE.Mesh(E.nacelle, S.skin)));
  const eng = new THREE.Group(); eng.position.x = -0.28; g.add(eng);
  const crank = new THREE.Mesh(E.crank, S.case); eng.add(crank);
  for (let i = 0; i < 9; i++) { // nueve cilindros con aletas, alrededor del cárter
    const a = (i / 9) * Math.PI * 2; const arm = new THREE.Group(); arm.rotation.x = a; eng.add(arm);
    const c = new THREE.Mesh(E.cyl, S.engine); c.position.y = 0.38; arm.add(c);
    const h = new THREE.Mesh(E.head, S.case); h.position.y = 0.54; arm.add(h);
    const rod = new THREE.Mesh(E.rod, S.metal); rod.position.set(0.09, 0.38, 0.05); arm.add(rod);
  }
  const dome = new THREE.Mesh(E.dome, S.case); dome.position.x = -0.05; g.add(dome);
  const prop = new THREE.Group(); prop.position.x = 0.36; prop.rotation.x = propAngle;
  prop.add(new THREE.Mesh(E.hub, S.dark)); const barrel = new THREE.Mesh(E.barrel, S.dark); barrel.position.x = -0.12; prop.add(barrel);
  for (let b = 0; b < 3; b++) {
    const arm = new THREE.Group(); arm.rotation.x = (b * Math.PI * 2) / 3; prop.add(arm);
    const blade = shadowy(new THREE.Mesh(bladeGeom(), S.blade)); arm.add(blade);
    const cuff = new THREE.Mesh(E.cuff, S.dark); cuff.position.y = 0.2; arm.add(cuff);
  }
  prop.userData.isProp = true; g.add(prop);
  const turbo = new THREE.Mesh(E.turbo, S.metal); turbo.position.set(-2.6, -0.52, 0); g.add(turbo); // turbocompresor bajo la góndola
  g.scale.setScalar(scale);
  return { g, prop };
}

function outlineShape(pts) { const s = new THREE.Shape(); s.moveTo(...pts[0]); for (const p of pts.slice(1)) Array.isArray(p[0]) ? s.quadraticCurveTo(p[0][0], p[0][1], p[1][0], p[1][1]) : s.lineTo(...p); return s; }
// aleta dorsal del B-17: filete largo sobre el lomo y timón redondeado (coordenadas locales, origen en x=-11, y=2.6)
const FIN = outlineShape([[-0.4, -0.4], [7.9, -0.4], [7.9, 0.62], [[5.4, 0.8], [3.0, 1.9]], [[1.8, 3.0], [1.35, 3.9]], [[0.9, 4.35], [0.2, 4.2]], [[-0.3, 4.0], [-0.45, 3.2]], [-0.5, -0.4]]);
// estabilizador horizontal con puntas redondeadas (x, z)
const HSTAB = outlineShape([[-8.3, 0], [-8.9, 4.3], [[-9.2, 5.45], [-10.2, 5.4]], [[-10.95, 5.2], [-10.95, 4.4]], [-10.95, -4.4], [[-10.95, -5.2], [-10.2, -5.4]], [[-9.2, -5.45], [-8.9, -4.3]], [-8.3, 0]]);
const inside = (shape, x, y) => { const p = shape.getPoints(8); let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) { if ((p[i].y > y) !== (p[j].y > y) && x < (p[j].x - p[i].x) * (y - p[i].y) / (p[j].y - p[i].y) + p[i].x) c = !c; } return c; };

export function makeBomber(opts = {}) {
  const S = shared(); const r0 = rng((opts.seed || 3) + 101);
  const root = new THREE.Group(); const plane = new THREE.Group(); root.add(plane);
  const holes = { wing: [], tail: [], fuselage: [], engine: [] };
  // fuselaje
  const pts = [[-11.2, 0.05], [-10.9, 0.32], [-10, 0.5], [-7, 0.95], [-3, 1.25], [3, 1.3], [7, 1.2], [9.5, 0.95], [10.8, 0.6], [11.2, 0.05]];
  const fg = twoTone(lathe(pts.map(([x, r]) => [r, x]), 32).rotateZ(-Math.PI / 2));
  const fus = shadowy(new THREE.Mesh(fg, S.skin)); fus.position.y = 2.0; plane.add(fus);
  // morro de plexiglás con marcos
  const nose = new THREE.Mesh(new THREE.SphereGeometry(0.64, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), S.glass);
  nose.rotation.z = -Math.PI / 2; nose.scale.set(1, 1.25, 1); nose.position.set(10.72, 2.0, 0); plane.add(nose);
  for (const [x, rr] of [[10.75, 0.62], [11.15, 0.45]]) { const f = new THREE.Mesh(new THREE.TorusGeometry(rr, 0.025, 6, 24), S.dark); f.rotation.y = Math.PI / 2; f.position.set(x, 2.0, 0); plane.add(f); }
  // torreta de mentón (B-17G) con dos ametralladoras
  const chin = shadowy(new THREE.Mesh(new THREE.SphereGeometry(0.3, 16, 10), S.case)); chin.scale.set(1, 0.8, 1); chin.position.set(10.15, 1.28, 0); plane.add(chin);
  const gun = new THREE.CylinderGeometry(0.03, 0.035, 1.0, 6);
  const guns = (x, y, z, rz, ry = 0, sep = 0.14) => { for (const s of [-1, 1]) { const m = new THREE.Mesh(gun, S.dark); m.rotation.set(0, ry, rz); m.position.set(x, y, z + s * sep / 2); plane.add(m); } };
  guns(10.75, 1.2, 0, -Math.PI / 2 - 0.06);
  // cabina con parabrisas enmarcado
  const cock = new THREE.Mesh(new THREE.SphereGeometry(0.9, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), S.glass);
  cock.scale.set(1.6, 0.6, 0.9); cock.position.set(7.2, 3.05, 0); plane.add(cock);
  const frame = shadowy(new THREE.Mesh(new THREE.TorusGeometry(0.9, 0.05, 6, 24, Math.PI), S.dark)); frame.scale.set(1.6, 0.6, 1); frame.position.set(7.2, 3.05, 0); plane.add(frame);
  const mid = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.55, 0.05), S.dark); mid.position.set(8.1, 3.25, 0); mid.rotation.z = -0.9; plane.add(mid);
  // torreta dorsal
  const ring = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.62, 0.16, 20), S.case)); ring.position.set(5.2, 3.3, 0); plane.add(ring);
  const tur = new THREE.Mesh(new THREE.SphereGeometry(0.55, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), S.glass); tur.position.set(5.2, 3.36, 0); plane.add(tur);
  guns(5.75, 3.55, 0, -Math.PI / 2 + 0.15, 0, 0.2);
  // torreta ventral "bola"
  const ball = shadowy(new THREE.Mesh(new THREE.SphereGeometry(0.46, 16, 12), S.case)); ball.position.set(-1.2, 0.86, 0); plane.add(ball);
  const bwin = new THREE.Mesh(new THREE.CircleGeometry(0.2, 16), S.glass); bwin.position.set(-0.75, 0.9, 0); bwin.rotation.y = Math.PI / 2; plane.add(bwin);
  guns(-0.75, 0.75, 0, -Math.PI / 2 - 0.3, 0, 0.22);
  // puesto de cola con dos ametralladoras
  const tail = shadowy(new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.55, 0.5), S.skin)); twoTone(tail.geometry); tail.position.set(-11.05, 2.05, 0); plane.add(tail);
  const tg = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.3, 0.46), S.glass); tg.position.set(-11.3, 2.25, 0); plane.add(tg);
  guns(-11.85, 2.0, 0, Math.PI / 2, 0, 0.16);
  // ventanillas laterales de los artilleros, con su ametralladora
  for (const side of [1, -1]) {
    const w = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 0.55), S.dark); w.position.set(-2.4, 2.35, side * 1.252); w.rotation.y = side > 0 ? 0 : Math.PI; plane.add(w);
    const wg = new THREE.Mesh(gun, S.dark); wg.rotation.set(Math.PI / 2, 0, 0); wg.position.set(-2.4, 2.35, side * 1.6); plane.add(wg);
    for (const x of [8.6, 3.2]) { const cw = new THREE.Mesh(new THREE.PlaneGeometry(0.55, 0.32), S.glass); cw.position.set(x, 2.55, side * (x > 5 ? 1.12 : 1.31)); cw.rotation.y = side > 0 ? 0 : Math.PI; plane.add(cw); }
  }
  // insignias y marca de cola
  for (const side of [1, -1]) {
    const ins = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 1.3), std({ map: S.star, transparent: true, roughness: 0.7 }));
    ins.position.set(-4.6, 2.1, side * 1.185); ins.rotation.y = side > 0 ? 0 : Math.PI; plane.add(ins);
    const tm = new THREE.Mesh(new THREE.PlaneGeometry(1.35, 1.35), std({ map: S.tail, transparent: true, roughness: 0.7 }));
    tm.position.set(-9.75, 4.15, side * 0.1); tm.rotation.y = side > 0 ? 0 : Math.PI; plane.add(tm);
  }
  // alas con puntas redondeadas y botas descongeladoras negras en el borde de ataque
  for (const side of [1, -1]) {
    const w = shadowy(new THREE.Mesh(wingGeom(5.2, 2.2, 14.5, 0.55), S.skin));
    w.position.set(-2.2, 1.55, side > 0 ? 0.6 : -0.6); if (side < 0) w.scale.z = -1;
    plane.add(w);
    const tip = shadowy(new THREE.Mesh(twoTone(new THREE.SphereGeometry(1, 18, 10)), S.skin)); tip.scale.set(1.1, 0.13, 0.55); tip.position.set(1.25, 1.55 + 0.38, side * 15.05); plane.add(tip);
    const a = new THREE.Vector3(3.0, 1.6, side * 0.9), b = new THREE.Vector3(2.4, 1.94, side * 15.0);
    const boot = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.05, a.distanceTo(b), 8), S.dark);
    boot.position.copy(a).add(b).multiplyScalar(0.5); boot.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize()); plane.add(boot);
    for (const zz of [4.3, 8.6]) {
      const z = side * zz; const yOff = 1.62 + (zz / 14.5) * 0.35;
      const { g, prop } = makeEngine(S, zz < 5 ? 1.0 : 0.95, opts.props === 'random' ? r0() * 6.28 : 0.3 + zz * 0.4);
      g.position.set(4.05, yOff, z); plane.add(g);
      root.userData.props = root.userData.props || []; root.userData.props.push(prop);
      holes.engine.push({ pos: new THREE.Vector3(1.9, yOff, z), r: 0.6 });
    }
  }
  // cola: estabilizador redondeado + aleta dorsal grande
  const hsg = new THREE.ExtrudeGeometry(HSTAB, { depth: 0.14, bevelEnabled: false, curveSegments: 10 }); hsg.rotateX(Math.PI / 2); twoTone(hsg);
  const hs = shadowy(new THREE.Mesh(hsg, S.skin)); hs.position.y = 2.54; plane.add(hs);
  const fig = new THREE.ExtrudeGeometry(FIN, { depth: 0.18, bevelEnabled: false, curveSegments: 12 }); twoTone(fig, OD, OD);
  const fm = shadowy(new THREE.Mesh(fig, S.skin)); fm.position.set(-11, 2.6, -0.09); plane.add(fm);
  const rudder = new THREE.Mesh(new THREE.BoxGeometry(0.03, 3.6, 0.2), S.dark); rudder.position.set(-10.55, 4.5, 0); plane.add(rudder);
  // tren de aterrizaje bajo las góndolas interiores
  for (const side of [1, -1]) {
    const wheel = shadowy(new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.2, 12, 24), S.tire)); wheel.position.set(3.0, 0.62, side * 4.3); plane.add(wheel);
    const hubw = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 0.3, 14), S.metal); hubw.rotation.x = Math.PI / 2; hubw.position.copy(wheel.position); plane.add(hubw);
    for (const dz of [-0.33, 0.33]) { const strut = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 1.2, 8), S.metal)); strut.position.set(3.0, 1.2, side * 4.3 + dz); plane.add(strut); }
  }
  const tw = shadowy(new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.1, 8, 14), S.tire)); tw.position.set(-9.2, 0.55, 0); plane.add(tw);
  const tws = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 1.1, 6), S.metal); tws.position.set(-9.2, 1.1, 0); plane.add(tws);
  ink(plane, 0.02);
  if (opts.holes !== false) addHoles(plane, holes, opts.seed || 7);
  root.userData.holes = holes;
  return root;
}

// ---------- Agujeros de bala: decals con borde de metal levantado y halo rojo ----------
const holeTex = (() => {
  let t; return () => {
    if (t) return t;
    const [c, g] = canvas2d(64, 64);
    g.fillStyle = 'rgba(210,210,200,0.95)'; g.beginPath(); for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283, r = i % 2 ? 22 : 29; g.lineTo(32 + Math.cos(a) * r, 32 + Math.sin(a) * r); } g.fill();
    g.fillStyle = '#0b0b0b'; g.beginPath(); g.arc(32, 32, 16, 0, 7); g.fill();
    t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
  };
})();
const ringTex = (() => {
  let t; return () => {
    if (t) return t;
    const [c, g] = canvas2d(64, 64);
    const gr = g.createRadialGradient(32, 32, 8, 32, 32, 31); gr.addColorStop(0, 'rgba(255,40,30,0)'); gr.addColorStop(0.45, 'rgba(255,40,30,0.95)'); gr.addColorStop(1, 'rgba(255,40,30,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 64, 64); t = new THREE.CanvasTexture(c); return t;
  };
})();
function addHoles(plane, holes, seed) {
  const r = rng(seed);
  const hm = std({ map: holeTex(), transparent: true, roughness: 0.6, metalness: 0.2, polygonOffset: true, polygonOffsetFactor: -4 });
  const put = (group, pos, normal, size = 0.16) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), hm);
    m.position.copy(pos).addScaledVector(normal, 0.02); m.lookAt(pos.clone().add(normal)); m.rotateZ(r() * 6);
    const ring = new THREE.Mesh(new THREE.PlaneGeometry(size * 3.2, size * 3.2), new THREE.MeshBasicMaterial({ map: ringTex(), transparent: true, opacity: 0, depthWrite: false, toneMapped: false, fog: false }));
    ring.position.z = 0.01; m.add(ring);
    plane.add(m); holes[group].push({ mesh: m, ring, phase: r() * 6 });
  };
  for (let i = 0; i < 70; i++) {
    const side = r() < 0.5 ? 1 : -1; const zAbs = 1.5 + r() * 12.5;
    if (Math.abs(zAbs - 4.3) < 0.95 || Math.abs(zAbs - 8.6) < 0.95) continue;
    const zt = zAbs / 14.5; const chord = 5.2 - zt * 3.0; const xLead = 3.0 - zt * 0.6;
    const x = xLead - 0.3 - r() * (chord - 0.6); const y = 1.55 + 0.22 * (1 - zt * 0.45) + zt * 0.35 + 0.1;
    put('wing', new THREE.Vector3(x, y, side * zAbs), new THREE.Vector3(0, 1, 0), 0.13 + r() * 0.08);
  }
  for (let i = 0; i < 70; i++) {
    const x = -8 + r() * 13, side = r() < 0.75 ? 1 : -1; const a = (r() - 0.5) * 1.6;
    if (Math.abs(x + 2.4) < 0.7 && Math.abs(a) < 0.4) continue; // no sobre la ventanilla
    const rad = x > 3 ? 1.28 : x > -3 ? 1.25 : 1.25 - ((-3 - x) / 4) * 0.3 - 0.02;
    const n = new THREE.Vector3(0, Math.sin(a), Math.cos(a) * side);
    put('fuselage', new THREE.Vector3(x, 2.0 + n.y * rad, n.z * rad), n, 0.14 + r() * 0.08);
  }
  let nt = 0, guard = 0;
  while (nt < 30 && guard++ < 2000) {
    if (r() < 0.55) { // aleta dorsal, dentro de su silueta
      const lx = -0.3 + r() * 3.2, ly = 0.35 + r() * 3.6; if (!inside(FIN, lx, ly)) continue;
      const side = r() < 0.5 ? 1 : -1; put('tail', new THREE.Vector3(-11 + lx, 2.6 + ly, side * 0.1), new THREE.Vector3(0, 0, side), 0.13 + r() * 0.06);
    } else { // estabilizador horizontal
      const x = -10.9 + r() * 2.5, z = (r() - 0.5) * 10.6; if (!inside(HSTAB, x, z) || Math.abs(z) < 0.5) continue;
      put('tail', new THREE.Vector3(x, 2.55, z), new THREE.Vector3(0, 1, 0), 0.13 + r() * 0.06);
    }
    nt++;
  }
  put('engine', new THREE.Vector3(1.4, 1.62 + 0.207 + 0.58, -8.6), new THREE.Vector3(0, 1, 0), 0.1);
}

// ---------- Edificios ----------
function corrugated(base, seed, w = 512, h = 256) {
  const c = noiseCanvas(w, h, base, 4000, seed, 0.1); const g = c.getContext('2d');
  for (let x = 0; x < w; x += 16) {
    const gr = g.createLinearGradient(x, 0, x + 16, 0); gr.addColorStop(0, 'rgba(0,0,0,0.25)'); gr.addColorStop(0.5, 'rgba(255,255,255,0.18)'); gr.addColorStop(1, 'rgba(0,0,0,0.25)');
    g.fillStyle = gr; g.fillRect(x, 0, 16, h);
  }
  const r = rng(seed); for (let i = 0; i < 20; i++) { g.fillStyle = 'rgba(150,80,30,0.18)'; g.fillRect(r() * w, r() * h, 6 + r() * 20, 20 + r() * 60); } // óxido
  return c;
}
function planks(base, seed, w = 256, h = 256, n = 8) {
  const c = noiseCanvas(w, h, base, 3000, seed, 0.12); const g = c.getContext('2d'); const r = rng(seed);
  const ph = h / n;
  for (let i = 0; i < n; i++) {
    g.fillStyle = `rgba(${r() < 0.5 ? '255,230,190' : '90,50,20'},${0.05 + r() * 0.12})`; g.fillRect(0, i * ph, w, ph);
    g.strokeStyle = 'rgba(80,45,15,0.3)'; g.lineWidth = 1; for (let k = 0; k < 3; k++) { const y = i * ph + r() * ph; g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(w * 0.3, y + 3, w * 0.6, y - 3, w, y); g.stroke(); }
    g.fillStyle = 'rgba(50,28,10,0.8)'; g.fillRect(0, i * ph, w, 2.5);
    g.fillStyle = '#3a2a1a'; g.beginPath(); g.arc(8, i * ph + ph / 2, 2, 0, 7); g.arc(w - 8, i * ph + ph / 2, 2, 0, 7); g.fill();
  }
  return c;
}

export function makeHangar() {
  const g = new THREE.Group();
  const m = std({ map: tex(corrugated('#55703c', 81), 6, 1), roughness: 0.55, metalness: 0.15, side: THREE.DoubleSide });
  const shell = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(12, 12, 36, 40, 1, true, -Math.PI / 2, Math.PI), m));
  shell.rotation.z = Math.PI / 2; shell.rotation.y = Math.PI / 2; g.add(shell);
  const wall = std({ map: tex(planks('#c9b28a', 82, 256, 256, 10), 3, 2), roughness: 0.9 });
  const back = shadowy(new THREE.Mesh(new THREE.CircleGeometry(12, 32, 0, Math.PI), wall)); back.position.z = -18; g.add(back);
  const inside = new THREE.Mesh(new THREE.CircleGeometry(11.7, 32, 0, Math.PI), std({ color: '#6a5c4c', roughness: 1 })); inside.position.z = 17.0; g.add(inside);
  for (const s of [-1, 1]) { // puertas corredizas abiertas a los costados
    const d = shadowy(new THREE.Mesh(new THREE.BoxGeometry(4, 9, 0.3), std({ map: tex(planks('#9a8a66', 84, 256, 256, 12), 1, 1), roughness: 0.8 })));
    d.position.set(s * 9.5, 4.5, 18.1); g.add(d);
  }
  ink(g, 0.03);
  return g;
}
export function makeNissen() {
  const g = new THREE.Group();
  const m = std({ map: tex(corrugated('#6b7b3c', 91), 3, 1), roughness: 0.6, metalness: 0.1, side: THREE.DoubleSide });
  const shell = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(2.8, 2.8, 11, 24, 1, true, -Math.PI / 2, Math.PI), m));
  shell.rotation.z = Math.PI / 2; shell.rotation.y = Math.PI / 2; g.add(shell);
  const endM = std({ map: tex(planks('#d8c39a', 92, 256, 256, 8), 1, 1), roughness: 0.9 });
  const half = new THREE.Shape(); half.absarc(0, 0, 2.8, 0, Math.PI, false); half.lineTo(2.8, 0);
  const endG = new THREE.ExtrudeGeometry(half, { depth: 0.15, bevelEnabled: false, curveSegments: 20 });
  for (const z of [-5.6, 5.45]) { const e = shadowy(new THREE.Mesh(endG, endM)); e.position.z = z; g.add(e); }
  const door = shadowy(new THREE.Mesh(new THREE.BoxGeometry(1.1, 2.0, 0.1), std({ color: '#2f5fa8', roughness: 0.7 }))); door.position.set(0, 1.0, 5.6); g.add(door);
  for (const x of [-1.7, 1.7]) { const w = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.7, 0.1), std({ color: '#ffe8a8', emissive: '#ffc860', emissiveIntensity: 0.6 })); w.position.set(x, 1.4, 5.6); g.add(w); }
  const pipe = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 1.6, 8), std({ color: '#3a3a3a' }))); pipe.position.set(1.2, 3.0, -2); g.add(pipe);
  ink(g, 0.025); return g;
}

export function makeTower() {
  const g = new THREE.Group();
  const wc = noiseCanvas(256, 256, '#f1ece0', 5000, 91, 0.08); const wx = wc.getContext('2d');
  wx.strokeStyle = 'rgba(150,130,100,0.25)'; for (let y = 0; y < 256; y += 16) { wx.beginPath(); wx.moveTo(0, y); wx.lineTo(256, y); wx.stroke(); }
  const wm = std({ map: tex(wc, 2, 2), roughness: 0.9 });
  const base = shadowy(new THREE.Mesh(new THREE.BoxGeometry(12, 7, 8), wm)); base.position.y = 3.5; g.add(base);
  const winM = std({ color: '#25303a', roughness: 0.15, metalness: 0.3 });
  for (const y of [2, 5.2]) { const band = new THREE.Mesh(new THREE.BoxGeometry(12.1, 1.2, 8.1), winM); band.position.y = y; g.add(band); }
  const cab = shadowy(new THREE.Mesh(new THREE.BoxGeometry(5, 2.6, 5), std({ color: '#bfe4ff', roughness: 0.1, metalness: 0.2 }))); cab.position.set(2, 8.3, 0); g.add(cab);
  const roof = shadowy(new THREE.Mesh(new THREE.BoxGeometry(6, 0.4, 6), std({ color: '#2f3b46' }))); roof.position.set(2, 9.8, 0); g.add(roof);
  const rail = shadowy(new THREE.Mesh(new THREE.BoxGeometry(12.4, 0.9, 8.4), std({ color: '#2f3b46' }))); rail.position.y = 7.45; rail.scale.set(1, 1, 1); g.add(rail);
  const sign = (() => { const [c, x] = canvas2d(512, 96); x.fillStyle = '#1f2a33'; x.fillRect(0, 0, 512, 96); x.fillStyle = '#fff'; x.font = '900 60px Montserrat, sans-serif'; x.textAlign = 'center'; x.fillText('WATCH OFFICE', 256, 70); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
  const sm = new THREE.Mesh(new THREE.PlaneGeometry(5, 0.95), std({ map: sign })); sm.position.set(0, 3.6, 4.06); g.add(sm);
  const pole = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.1, 9, 8), std({ color: '#f1ece0' }))); pole.position.set(-8, 4.5, 3); g.add(pole);
  const fc = (() => { const [c, x] = canvas2d(190, 100); for (let i = 0; i < 13; i++) { x.fillStyle = i % 2 ? '#fff' : '#c8372d'; x.fillRect(0, i * 100 / 13, 190, 100 / 13 + 1); } x.fillStyle = '#23407e'; x.fillRect(0, 0, 76, 54); x.fillStyle = '#fff'; for (let i = 0; i < 20; i++) x.fillRect(6 + (i % 5) * 14, 5 + Math.floor(i / 5) * 12, 3, 3); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
  const flag = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 1.3, 12, 1), std({ map: fc, side: THREE.DoubleSide, roughness: 0.8 }));
  flag.position.set(-6.8, 8.2, 3); g.add(flag); g.userData.flag = flag;
  ink(g, 0.03);
  return g;
}

export function makeArmorStack() {
  const g = new THREE.Group();
  const pal = shadowy(new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.16, 1.2), std({ map: tex(planks('#c08a4e', 5, 128, 128, 4)), roughness: 1 }))); pal.position.y = 0.08; g.add(pal);
  const steel = std({ map: tex(noiseCanvas(128, 128, '#a9b3bd', 3000, 3, 0.2)), roughness: 0.35, metalness: 0.35 });
  const r = rng(4);
  for (let i = 0; i < 9; i++) {
    const p = shadowy(new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.07, 1.0), steel));
    p.position.set((r() - 0.5) * 0.06, 0.2 + i * 0.075, (r() - 0.5) * 0.06); p.rotation.y = (r() - 0.5) * 0.06; g.add(p);
  }
  ink(g, 0.015);
  const [c, cx] = canvas2d(256, 128);
  cx.fillStyle = '#f3e7c8'; cx.fillRect(0, 0, 256, 128); cx.strokeStyle = '#3a2a1a'; cx.lineWidth = 6; cx.strokeRect(4, 4, 248, 120);
  cx.fillStyle = '#b3241a'; cx.font = '900 60px Montserrat, sans-serif'; cx.textAlign = 'center'; cx.fillText('ACERO', 128, 84);
  const sign = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 0.35), std({ map: new THREE.CanvasTexture(c) }));
  sign.material.map.colorSpace = THREE.SRGBColorSpace; sign.position.set(0, 0.55, 0.62); g.add(sign);
  return g;
}

export function makeTent() {
  const g = new THREE.Group();
  const cv = noiseCanvas(256, 256, '#ece2c8', 9000, 101, 0.1); const cg = cv.getContext('2d');
  cg.strokeStyle = 'rgba(120,100,70,0.3)'; cg.lineWidth = 2; for (let x = 0; x < 256; x += 64) { cg.beginPath(); cg.moveTo(x, 0); cg.lineTo(x, 256); cg.stroke(); }
  const cm = std({ map: tex(cv), roughness: 1, side: THREE.DoubleSide });
  const sh = new THREE.Shape(); sh.moveTo(-3.1, 0); sh.lineTo(3.1, 0); sh.lineTo(0, 1.6); sh.lineTo(-3.1, 0);
  const roof = shadowy(new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 9.2, bevelEnabled: false }), cm));
  roof.position.set(0, 2.2, -4.6); g.add(roof);
  const back = shadowy(new THREE.Mesh(new THREE.BoxGeometry(0.05, 2.2, 9), cm)); back.position.set(-3, 1.1, 0); g.add(back);
  { const s = shadowy(new THREE.Mesh(new THREE.BoxGeometry(6, 2.2, 0.05), cm)); s.position.set(0, 1.1, -4.5); g.add(s); } // el lado +z queda arremangado
  const roll = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 6, 8), cm)); roll.rotation.z = Math.PI / 2; roll.position.set(0, 2.15, 4.55); g.add(roll);
  const woodM = std({ color: '#8a5a32' });
  for (const [x, z] of [[3, -4.5], [3, 4.5], [3, 0], [-3, -4.5], [-3, 4.5]]) { const p = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, x ? 2.3 : 3.8), woodM)); p.position.set(x, x ? 1.15 : 1.9, z); g.add(p); }
  const floor = shadowy(new THREE.Mesh(new THREE.BoxGeometry(6.2, 0.04, 9.2), std({ map: tex(planks('#c49461', 103, 256, 256, 8), 3, 1), roughness: 0.9 })));
  floor.position.y = 0.0; g.add(floor);
  // faldón rayado sobre la entrada
  const [vc, vx] = canvas2d(256, 64); for (let i = 0; i < 8; i++) { vx.fillStyle = i % 2 ? '#f4efe4' : '#c8372d'; vx.beginPath(); vx.moveTo(i * 32, 0); vx.lineTo(i * 32 + 32, 0); vx.lineTo(i * 32 + 32, 40); vx.quadraticCurveTo(i * 32 + 16, 64, i * 32, 40); vx.fill(); }
  const vt = new THREE.CanvasTexture(vc); vt.colorSpace = THREE.SRGBColorSpace; vt.wrapS = THREE.RepeatWrapping; vt.repeat.set(4, 1);
  const val = new THREE.Mesh(new THREE.PlaneGeometry(6.2, 0.3), std({ map: vt, transparent: true, side: THREE.DoubleSide })); val.position.set(0, 2.07, -4.53); g.add(val);
  ink(g, 0.02);
  const [c, cx] = canvas2d(128, 128);
  cx.fillStyle = '#f7f3ea'; cx.beginPath(); cx.arc(64, 64, 62, 0, 7); cx.fill(); cx.fillStyle = '#d0261c'; cx.fillRect(50, 16, 28, 96); cx.fillRect(16, 50, 96, 28);
  const ct = new THREE.CanvasTexture(c); ct.colorSpace = THREE.SRGBColorSpace;
  const cross = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 1.4), std({ map: ct, transparent: true }));
  cross.position.set(1.5, 3.05, 0); cross.lookAt(new THREE.Vector3(1.5 + 1.6, 3.05 + 3.1, 0));
  g.add(cross);
  // lámpara colgante encendida
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.12, 10, 8), new THREE.MeshBasicMaterial({ color: '#ffe9a8', toneMapped: false })); bulb.position.set(0.3, 2.9, 0); g.add(bulb);
  const shade = new THREE.Mesh(new THREE.ConeGeometry(0.3, 0.25, 12, 1, true), std({ color: '#2f6d4a', side: THREE.DoubleSide })); shade.position.set(0.3, 3.05, 0); g.add(shade);
  const lamp = new THREE.PointLight('#ffc977', 6, 9, 1.5); lamp.position.set(0.3, 2.7, 0); g.add(lamp);
  return g;
}

export function makeCot(blanket = false) {
  const g = new THREE.Group();
  const wood = std({ color: '#8a6038', roughness: 0.9 });
  const canvas = std({ color: '#8f9a5a', roughness: 1 });
  const top = shadowy(new THREE.Mesh(new THREE.BoxGeometry(0.75, 0.06, 1.9), canvas)); top.position.y = 0.45; g.add(top);
  for (const [x, z] of [[-0.33, -0.9], [0.33, -0.9], [-0.33, 0.9], [0.33, 0.9]]) { const l = shadowy(new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.45, 0.05), wood)); l.position.set(x, 0.22, z); g.add(l); }
  if (blanket) {
    const b = shadowy(new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.14, 0.55), std({ color: '#b8362c', roughness: 1 }))); b.position.set(0, 0.54, 0.6); g.add(b);
    const p = shadowy(new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.1, 0.3), std({ color: '#f5f1e8', roughness: 1 }))); p.position.set(0, 0.53, -0.7); g.add(p);
  }
  return ink(g, 0.012);
}

// puesto de estacionamiento circular ("dispersal pan") con número pintado
export function makeParkingSpot(num, x = 0, z = 0) {
  const g = new THREE.Group();
  const sh = new THREE.Shape(); sh.absarc(0, 0, 14, 0, Math.PI * 2);
  const pan = new THREE.Mesh(new THREE.ShapeGeometry(sh, 40), concreteMat()); pan.rotation.x = -Math.PI / 2; pan.receiveShadow = true; g.add(pan);
  const [c, cx] = canvas2d(512, 512);
  cx.strokeStyle = '#f2c230'; cx.lineWidth = 14; cx.beginPath(); cx.arc(256, 256, 200, 0, 7); cx.stroke();
  cx.fillStyle = '#f2c230'; cx.font = '900 170px Montserrat, sans-serif'; cx.textAlign = 'center'; cx.fillText(String(num), 256, 316);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(24, 24), std({ map: t, transparent: true, roughness: 0.9, polygonOffset: true, polygonOffsetFactor: -2 }));
  m.rotation.x = -Math.PI / 2; m.position.y = 0.01; m.receiveShadow = true; g.add(m);
  PAVED.pans.push({ x, z, r: 14 });
  return g;
}

export function makeChocks() {
  const g = new THREE.Group(); const m = std({ color: '#f2c230', roughness: 0.8 });
  for (const z of [-0.5, 0.5]) { const c = shadowy(new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.25, 0.4), m)); c.position.set(0, 0.12, z); g.add(c); }
  return ink(g, 0.012);
}

export function makeWindsock() {
  const g = new THREE.Group();
  const pole = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.08, 6, 8), std({ color: '#f4f1e8' }))); pole.position.y = 3; g.add(pole);
  const [c, x] = canvas2d(256, 64); for (let i = 0; i < 5; i++) { x.fillStyle = i % 2 ? '#ffffff' : '#ff6a1f'; x.fillRect(i * 52, 0, 52, 64); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const sock = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.18, 2.2, 12, 4, true), std({ map: t, side: THREE.DoubleSide })));
  sock.rotation.z = Math.PI / 2 - 0.2; sock.position.set(1.15, 5.7, 0); g.add(sock); g.userData.sock = sock;
  ink(pole, 0.015);
  return g;
}

export function makeFuelTruck() {
  const g = new THREE.Group(); const S = shared();
  const body = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.1, 5, 18), S.oliveDark)); body.rotation.z = Math.PI / 2; body.position.set(-0.8, 1.7, 0); g.add(body);
  const band = new THREE.Mesh(new THREE.CylinderGeometry(1.13, 1.13, 0.4, 18), S.red); band.rotation.z = Math.PI / 2; band.position.set(-0.8, 1.7, 0); g.add(band);
  const cab = shadowy(new THREE.Mesh(new THREE.BoxGeometry(1.8, 1.8, 2.2), S.olive)); cab.position.set(2.6, 1.5, 0); g.add(cab);
  const win = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.7, 1.6), S.glass); win.position.set(3.51, 1.9, 0); g.add(win);
  for (const x of [-2.2, 0.2, 2.6]) for (const z of [-1.05, 1.05]) { const w = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.35, 16), S.tire)); w.rotation.x = Math.PI / 2; w.position.set(x, 0.5, z); g.add(w); }
  return ink(g, 0.02);
}

export function makeJeep() {
  const g = new THREE.Group(); const S = shared();
  const body = shadowy(new THREE.Mesh(new THREE.BoxGeometry(3.2, 0.7, 1.6), S.olive)); body.position.y = 0.85; g.add(body);
  const hood = shadowy(new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.25, 1.4), S.olive)); hood.position.set(1.0, 1.3, 0); g.add(hood);
  const ws = shadowy(new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.6, 1.5), S.metal)); ws.position.set(0.4, 1.6, 0); g.add(ws);
  const seat = shadowy(new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.5, 1.4), std({ color: '#6b4a2a' }))); seat.position.set(-0.6, 1.3, 0); g.add(seat);
  for (const x of [-1.1, 1.1]) for (const z of [-0.85, 0.85]) { const w = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.3, 16), S.tire)); w.rotation.x = Math.PI / 2; w.position.set(x, 0.42, z); g.add(w); }
  const spare = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.4, 0.25, 16), S.tire)); spare.rotation.z = Math.PI / 2; spare.position.set(-1.75, 1.0, 0); g.add(spare);
  ink(g, 0.018);
  const st = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 0.5), std({ map: S.star, transparent: true })); st.rotation.x = -Math.PI / 2; st.position.set(1.0, 1.43, 0); g.add(st);
  return g;
}

// ---------- Utilería para llenar el set ----------
export function makeDressing(scene) {
  const r = rng(55);
  const add = (o, x, z, ry = 0) => { o.position.set(x, 0, z); o.rotation.y = ry; scene.add(o); return o; };
  // tambores de aceite de colores
  const drumCols = ['#c8372d', '#2f6db5', '#5e7a34', '#e0a526'];
  const drum = (col) => {
    const g = new THREE.Group(); const m = std({ color: col, roughness: 0.45, metalness: 0.2 });
    const b = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.9, 16), m)); b.position.y = 0.45; g.add(b);
    for (const y of [0.3, 0.6]) { const rg = new THREE.Mesh(new THREE.TorusGeometry(0.305, 0.02, 4, 18), m); rg.rotation.x = Math.PI / 2; rg.position.y = y; g.add(rg); }
    return ink(g, 0.012);
  };
  for (const [cx, cz, n] of [[17.5, -9, 6], [-13.5, 7.5, 4], [4.0, 30.5, 3], [-20, 34, 5]]) {
    for (let i = 0; i < n; i++) { const d = drum(drumCols[(r() * 4) | 0]); add(d, cx + (i % 3) * 0.65 + (r() - 0.5) * 0.1, cz + Math.floor(i / 3) * 0.65, r() * 6); }
  }
  // cajas de madera estampadas
  const crateM = (() => {
    const c = planks('#c9914f', 61, 256, 256, 6); const g = c.getContext('2d');
    g.strokeStyle = '#6b3d16'; g.lineWidth = 14; g.strokeRect(7, 7, 242, 242); g.beginPath(); g.moveTo(10, 10); g.lineTo(246, 246); g.stroke();
    g.fillStyle = 'rgba(25,25,25,0.8)'; g.font = '900 54px Montserrat, sans-serif'; g.textAlign = 'center'; g.fillText('U.S.', 128, 110); g.font = '900 28px Montserrat, sans-serif'; g.fillText('.50 CAL', 128, 160);
    return std({ map: tex(c), roughness: 0.9 });
  })();
  const crate = (s) => { const b = shadowy(new THREE.Mesh(new THREE.BoxGeometry(s, s * 0.8, s), crateM)); b.position.y = s * 0.4; const g = new THREE.Group(); g.add(b); return ink(g, 0.012); };
  for (const [cx, cz, n] of [[19.5, -5.5, 4], [-11.5, 10.5, 3], [-6.5, 17.2, 2], [-27, 4, 5], [24, 12, 3]]) {
    for (let i = 0; i < n; i++) {
      const c = crate(0.7 + r() * 0.3); const stackUp = i >= 3;
      add(c, cx + (i % 3) * 0.95, cz + (r() - 0.5) * 0.2, (r() - 0.5) * 0.4); if (stackUp) { c.position.y = 0.75; c.position.x -= 2.4; }
    }
  }
  // carrito de bombas
  const S = shared();
  const trolley = new THREE.Group();
  const bed = shadowy(new THREE.Mesh(new THREE.BoxGeometry(3, 0.12, 1.2), std({ color: '#3c5a8a' }))); bed.position.y = 0.45; trolley.add(bed);
  for (const x of [-1.2, 1.2]) for (const z of [-0.6, 0.6]) { const w = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.15, 12), S.tire)); w.rotation.x = Math.PI / 2; w.position.set(x, 0.22, z); trolley.add(w); }
  for (let i = 0; i < 3; i++) {
    const b = new THREE.Group(); const bm = std({ color: '#5a6b33', roughness: 0.5 });
    const body = shadowy(new THREE.Mesh(new THREE.CapsuleGeometry(0.22, 1.2, 6, 12), bm)); body.rotation.z = Math.PI / 2; b.add(body);
    const band = new THREE.Mesh(new THREE.CylinderGeometry(0.225, 0.225, 0.1, 14), std({ color: '#f2c230' })); band.rotation.z = Math.PI / 2; band.position.x = 0.4; b.add(band);
    const fin = shadowy(new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.55, 0.55), bm)); fin.position.x = -0.85; b.add(fin);
    b.position.set(0, 0.74 + (i === 2 ? 0.34 : 0), i === 2 ? 0 : (i ? 0.25 : -0.25)); trolley.add(b);
  }
  ink(trolley, 0.014); add(trolley, 7.5, -13.5, 0.3);
  // trabajo en el motor: escalera de mantenimiento junto al ala opuesta
  const ladder = new THREE.Group(); const lm = std({ color: '#e0a526' });
  for (const z of [-0.3, 0.3]) { const s = shadowy(new THREE.Mesh(new THREE.BoxGeometry(0.08, 2.4, 0.08), lm)); s.position.set(0, 1.2, z); s.rotation.z = 0.25; ladder.add(s); }
  for (let i = 0; i < 6; i++) { const s = shadowy(new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.06, 0.6), lm)); s.position.set(-0.05 - i * 0.07, 0.3 + i * 0.38, 0); ladder.add(s); }
  ink(ladder, 0.01); add(ladder, 5.3, -6.7, 0);
  // caja de herramientas roja
  const tb = new THREE.Group(); const tbb = shadowy(new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.3, 0.3), std({ color: '#c8372d', roughness: 0.4 }))); tbb.position.y = 0.15; tb.add(tbb); ink(tb, 0.01); add(tb, 6.0, -5.9, 0.4);
  // bolsas de arena: un nido de ametralladora
  const bagG = new THREE.SphereGeometry(0.5, 10, 6); bagG.scale(0.7, 0.32, 0.42);
  const bagM = std({ map: tex(noiseCanvas(64, 64, '#cdb88a', 800, 9, 0.18)), roughness: 1 });
  const pits = [[27, -13, 3.2], [-6, 34, 2.6]]; let nb = 0; const bm = [];
  for (const [px, pz, R] of pits) for (let layer = 0; layer < 3; layer++) for (let a = 0.4; a < Math.PI * 2 - 0.4; a += 0.72 / R) {
    bm.push([px + Math.cos(a + layer * 0.15) * R, 0.14 + layer * 0.27, pz + Math.sin(a + layer * 0.15) * R, -a]); nb++;
  }
  const bags = new THREE.InstancedMesh(bagG, bagM, nb); const M = new THREE.Matrix4();
  bm.forEach(([x, y, z, a], i) => { M.compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), a + Math.PI / 2), new THREE.Vector3(1, 1, 1)); bags.setMatrixAt(i, M); });
  bags.castShadow = bags.receiveShadow = true; scene.add(bags); ink(bags, 0.012);
  const gun = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 1.6, 8), S.metal)); gun.rotation.z = 1.3; gun.position.set(27, 1.2, -13); scene.add(gun);
  // cerco de postes y alambre entre la plataforma y la pista
  const postG = new THREE.CylinderGeometry(0.06, 0.07, 1.3, 6); const posts = []; for (let x = -150; x <= 150; x += 3.2) if (Math.abs(x) > 6) posts.push(x);
  const pi = new THREE.InstancedMesh(postG, std({ color: '#8a6038' }), posts.length);
  posts.forEach((x, i) => { M.compose(new THREE.Vector3(x, 0.65, -46), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), (r() - 0.5) * 0.08), new THREE.Vector3(1, 1, 1)); pi.setMatrixAt(i, M); });
  pi.castShadow = true; scene.add(pi); ink(pi, 0.012);
  // chozas Nissen detrás del hospital y la torre de agua
  for (const [x, z, ry] of [[-24, 16, 0.1], [-26, 29, 0.05], [-27, 42, 0.0], [30, 30, -0.3]]) add(makeNissen(), x, z, ry);
  const wt = new THREE.Group(); const wtm = std({ color: '#c8372d', roughness: 0.6 }), wtl = std({ color: '#5b5f63', metalness: 0.3, roughness: 0.4 });
  const tank = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(2.4, 2.4, 3, 18), wtm)); tank.position.y = 12.5; wt.add(tank);
  const cap = shadowy(new THREE.Mesh(new THREE.ConeGeometry(2.6, 1.2, 18), wtm)); cap.position.y = 14.6; wt.add(cap);
  for (const [x, z] of [[-1.6, -1.6], [1.6, -1.6], [-1.6, 1.6], [1.6, 1.6]]) { const l = shadowy(new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.15, 11, 6), wtl)); l.position.set(x, 5.5, z); wt.add(l); }
  ink(wt, 0.03); add(wt, -62, 8);
  return {};
}

// motas de polvo flotando en la luz
export function makeDust(n = 700) {
  const [c, g] = canvas2d(32, 32); const gr = g.createRadialGradient(16, 16, 0, 16, 16, 16); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 32, 32);
  const t = new THREE.CanvasTexture(c); const r = rng(99);
  const base = new Float32Array(n * 3), ph = new Float32Array(n);
  for (let i = 0; i < n; i++) { base[i * 3] = -14 + r() * 40; base[i * 3 + 1] = 0.2 + r() * 5; base[i * 3 + 2] = -6 + r() * 38; ph[i] = r() * 100; }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(base.slice(), 3));
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({ map: t, size: 0.05, color: '#fff4cc', transparent: true, opacity: 0.75, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false }));
  pts.frustumCulled = false;
  pts.userData.update = (time) => {
    const p = geo.attributes.position.array;
    for (let i = 0; i < n; i++) { const k = ph[i]; p[i * 3] = base[i * 3] + Math.sin(time * 0.31 + k) * 0.6 + time * 0.05; p[i * 3 + 1] = base[i * 3 + 1] + Math.sin(time * 0.53 + k * 1.7) * 0.35; p[i * 3 + 2] = base[i * 3 + 2] + Math.cos(time * 0.27 + k) * 0.6; }
    geo.attributes.position.needsUpdate = true;
  };
  return pts;
}

// humo del motor dañado del avión que aterriza
export function makeSmoke(n = 40) {
  const [c, g] = canvas2d(64, 64);
  const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(60,55,50,0.8)'); gr.addColorStop(1, 'rgba(60,55,50,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c); const grp = new THREE.Group();
  for (let i = 0; i < n; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false })); grp.add(s); }
  return grp;
}
