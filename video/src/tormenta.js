// Director del clip de prueba "La tormenta de 1859" (evento Carrington), ~10 s.
// Reglas del motor (ver motor/reglas.md): la cámara nunca está quieta, viaja hacia lo que la voz nombra,
// se mete a la cara cuando el personaje se asusta; luz cálida contra noche fría; brillo (bloom) y grano.
import * as THREE from 'three';
import { clamp, lerp, ramp, smooth, smoother, rng } from './util.js';
import { ink } from './world.js';
import * as W from './tampico_world.js';
import { Character } from './characters.js';

const WIDTH = 1080, HEIGHT = 1920;
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const IX = 300;            // set interior de la oficina de telégrafos
const CB = V(0, 0, -2000); // playa del Caribe
const SP = V(-3000, 0, 0); // espacio: el Sol

// ---------- cielo nocturno con estrellas y aurora ----------
function makeNightSky() {
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { time: { value: 0 }, aur: { value: 1 }, red: { value: 0 }, space: { value: 0 }, aurDir: { value: V(0, 0, -1) }, aurLow: { value: 0.12 }, aurHigh: { value: 0.75 } },
    vertexShader: 'varying vec3 vDir; void main(){ vDir = (modelMatrix * vec4(position,1.0)).xyz - cameraPosition; gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(position,1.0); }',
    fragmentShader: `varying vec3 vDir; uniform float time, aur, red, space, aurLow, aurHigh; uniform vec3 aurDir;
      float hash(vec3 p){ return fract(sin(dot(p, vec3(12.9898,78.233,45.164)))*43758.5453); }
      void main(){
        vec3 d = normalize(vDir); float e = d.y;
        vec3 night = mix(vec3(0.015,0.03,0.085), vec3(0.07,0.11,0.24), smoothstep(0.55,-0.05,e));
        night = mix(night, vec3(0.0,0.0,0.004), space);
        vec3 q = floor(d*380.0); float h = hash(q); float st = step(0.9972, h) * (0.55+0.45*sin(time*3.0+h*60.0));
        vec3 col = night + vec3(st) * smoothstep(-0.02, 0.12, e + space);
        float az = atan(d.z, d.x);
        float facing = dot(normalize(vec3(d.x,0.0,d.z)+1e-5), aurDir);
        float band = 0.0;
        for (int i = 0; i < 4; i++) { float fi = float(i); float w = sin(az*(3.0+fi*2.3) + sin(e*7.0+time*0.6+fi)*0.6 + time*(0.25+0.12*fi) + fi*1.7)*0.5+0.5; band += pow(w, 5.0)*(0.7-0.12*fi); }
        float rays = 0.55 + 0.45*sin(az*110.0 + time*2.0 + e*4.0)*sin(az*41.0 - time*1.3);
        float hgt = smoothstep(aurLow, aurHigh, e);
        float a = band * rays * smoothstep(aurLow, aurLow+0.07, e) * (1.0 - smoothstep(aurHigh-0.1, aurHigh+0.12, e)) * aur * smoothstep(-0.35, 0.55, facing);
        vec3 ac = mix(vec3(0.15,1.0,0.45), vec3(1.0,0.18,0.42), clamp(hgt*1.2 + red, 0.0, 1.0));
        col += ac * a * 1.5;
        col += ac * aur * 0.06 * smoothstep(0.0, 0.3, e) * smoothstep(-0.2,0.8,facing);
        gl_FragColor = vec4(col, 1.0);
      }`,
  });
  const m = new THREE.Mesh(new THREE.SphereGeometry(4000, 48, 24), mat); m.frustumCulled = false; m.renderOrder = -1; return m;
}

const canvas2d = W.canvas2d, tex = W.tex, std = W.std, sh = W.sh;
const box = (w, h, d, mat, x, y, z) => { const m = sh(new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat)); m.position.set(x, y, z); return m; };
const cyl = (rt, rb, h, mat, x, y, z, seg = 16) => { const m = sh(new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), mat)); m.position.set(x, y, z); return m; };
function tube(pts, r, mat) { const c = new THREE.CatmullRomCurve3(pts); return sh(new THREE.Mesh(new THREE.TubeGeometry(c, Math.max(8, pts.length * 6), r, 6, false), mat)); }
const glow = (col, size, op = 1) => { const [c, g] = canvas2d(128, 128); const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.5)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), color: col, transparent: true, opacity: op, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, toneMapped: false })); s.scale.setScalar(size); return s; };

function plankCanvas(base = '#6e4a2c', w = 512) { const [c, g] = canvas2d(w, w); const r = rng(5); g.fillStyle = base; g.fillRect(0, 0, w, w); for (let y = 0; y < w; y += 32) { const l = 0.85 + r() * 0.3; g.fillStyle = `rgba(${l > 1 ? '255,230,200' : '30,18,8'},${Math.abs(l - 1) * 0.5})`; g.fillRect(0, y, w, 32); g.fillStyle = 'rgba(25,14,6,0.7)'; g.fillRect(0, y, w, 2); for (let x = (y * 3) % 200; x < w; x += 200 + r() * 90) g.fillRect(x, y, 2, 32); } for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(30,18,8,${r() * 0.12})`; g.fillRect(r() * w, r() * w, 20 + r() * 50, 1.5); } return c; }
function wallpaperCanvas() { const [c, g] = canvas2d(256, 256); g.fillStyle = '#4d6b55'; g.fillRect(0, 0, 256, 256); g.fillStyle = 'rgba(230,210,150,0.22)'; for (let y = 0; y < 256; y += 64) for (let x = (y / 64) % 2 * 32; x < 256; x += 64) { g.beginPath(); g.ellipse(x + 16, y + 32, 9, 16, 0, 0, 7); g.fill(); g.beginPath(); g.arc(x + 16, y + 12, 5, 0, 7); g.fill(); } g.fillStyle = 'rgba(0,0,0,0.12)'; for (let x = 0; x < 256; x += 32) g.fillRect(x, 0, 2, 256); return c; }
function tapeCanvas() { const [c, g] = canvas2d(1024, 32); g.fillStyle = '#f3ead2'; g.fillRect(0, 0, 1024, 32); g.fillStyle = '#2a2a6a'; let x = 10; const r = rng(3); while (x < 1010) { const dash = r() < 0.45; g.fillRect(x, 13, dash ? 34 : 10, 6); x += (dash ? 34 : 10) + 12 + (r() < 0.25 ? 26 : 0); } return c; }

// ---------- oficina de telégrafos (por fuera) ----------
function makeStation() {
  const g = new THREE.Group(); const wood = std({ map: tex(plankCanvas('#8a5f3c'), 2, 1), roughness: 0.85 }); const trim = std({ color: '#e9dcc0', roughness: 0.7 }); const roofM = std({ color: '#4a3528', roughness: 0.9 });
  g.add(box(9, 4, 6, wood, 0, 2, 0));
  const r1 = box(10, 0.25, 4.1, roofM, 0, 5.0, 1.55); r1.rotation.x = 0.62; g.add(r1); const r2 = box(10, 0.25, 4.1, roofM, 0, 5.0, -1.55); r2.rotation.x = -0.62; g.add(r2);
  const gab = new THREE.Shape(); gab.moveTo(-3, 0); gab.lineTo(3, 0); gab.lineTo(0, 2.2); gab.closePath();
  for (const s of [-1, 1]) { const m = sh(new THREE.Mesh(new THREE.ExtrudeGeometry(gab, { depth: 0.1, bevelEnabled: false }), wood)); m.rotation.y = Math.PI / 2; m.position.set(s * 4.5 - 0.05, 4, 0); g.add(m); }
  // ventanas encendidas (luz cálida de lámpara)
  const lit = new THREE.MeshBasicMaterial({ color: '#ffc46b', toneMapped: false });
  for (const x of [1.9, -0.6]) { g.add(box(1.4, 1.5, 0.08, lit, x, 2.1, 3.02)); g.add(box(1.7, 0.16, 0.2, trim, x, 2.9, 3.05)); g.add(box(1.7, 0.16, 0.25, trim, x, 1.3, 3.08)); g.add(box(0.08, 1.5, 0.12, trim, x, 2.1, 3.06)); g.add(box(1.4, 0.08, 0.12, trim, x, 2.1, 3.06)); const gl = glow('#ffb24a', 4.5, 0.55); gl.position.set(x, 2.1, 3.4); g.add(gl); }
  g.add(box(1.2, 2.4, 0.1, std({ color: '#3a2618' }), -2.8, 1.2, 3.03));
  const [c, x] = canvas2d(512, 96); x.fillStyle = '#1f2b3a'; x.fillRect(0, 0, 512, 96); x.strokeStyle = '#e9dcc0'; x.lineWidth = 6; x.strokeRect(5, 5, 502, 86); x.fillStyle = '#f2e6c8'; x.font = '900 52px Montserrat'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('TELÉGRAFOS', 256, 52);
  const sign = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 0.8), new THREE.MeshStandardMaterial({ map: tex(c), roughness: 0.6 })); sign.position.set(0, 3.55, 3.06); g.add(sign);
  g.add(box(9.4, 0.3, 1.8, std({ map: tex(plankCanvas('#6e4a2c'), 3, 1) }), 0, 0.15, 3.9));
  const lamp = new THREE.PointLight('#ffb35a', 30, 14, 2); lamp.position.set(1, 2, 4.5); g.add(lamp);
  ink(g, 0.03); return g;
}
function makePoles(scene) {
  const wood = std({ color: '#4a3424', roughness: 0.9 }); const ins = std({ color: '#6fae9a', roughness: 0.3 }); const wire = std({ color: '#151515' });
  const tops = [];
  for (let i = -6; i <= 6; i++) { const x = i * 16 + 3, z = 7.5; const g = new THREE.Group(); g.add(cyl(0.13, 0.18, 8, wood, 0, 4, 0, 10)); g.add(box(2.2, 0.16, 0.16, wood, 0, 7.4, 0)); for (const s of [-0.85, 0.85]) g.add(cyl(0.07, 0.07, 0.25, ins, s, 7.6, 0, 8)); g.position.set(x, 0, z); g.rotation.z = (i % 3 - 1) * 0.02; ink(g, 0.02); scene.add(g); tops.push(x); }
  for (let i = 0; i < tops.length - 1; i++) for (const s of [-0.85, 0.85]) { const a = V(tops[i] + s, 7.72, 7.5), b = V(tops[i + 1] + s, 7.72, 7.5); const pts = []; for (let k = 0; k <= 8; k++) { const u = k / 8; pts.push(a.clone().lerp(b, u).add(V(0, -Math.sin(u * Math.PI) * 0.5, 0))); } const m = tube(pts, 0.025, wire); m.userData.noInk = true; scene.add(m); }
  // ramal a la oficina
  for (const s of [-0.85, 0.85]) scene.add(tube([V(3 + s, 7.7, 7.5), V(2 + s * 0.6, 5.6, 5), V(1.6 + s * 0.4, 4.4, 3.05)], 0.025, wire));
}

// ---------- interior ----------
function makeOffice(scene) {
  const g = new THREE.Group(); const floor = std({ map: tex(plankCanvas('#5e3f26'), 3, 3), roughness: 0.8 });
  g.add(box(7, 0.1, 6, floor, 0, -0.05, 0));
  const paper = std({ map: tex(wallpaperCanvas(), 6, 3), roughness: 0.9 }), wains = std({ map: tex(plankCanvas('#4b2f1c'), 4, 1), roughness: 0.75 }), trim = std({ color: '#3a2417', roughness: 0.6 });
  // pared del fondo con hueco de ventana (se ve el cielo con la aurora)
  const s = new THREE.Shape(); s.moveTo(-3.5, 0); s.lineTo(3.5, 0); s.lineTo(3.5, 3.4); s.lineTo(-3.5, 3.4); s.closePath();
  const hole = new THREE.Path(); hole.moveTo(-1.9, 1.2); hole.lineTo(-0.5, 1.2); hole.lineTo(-0.5, 2.7); hole.lineTo(-1.9, 2.7); hole.closePath(); s.holes.push(hole);
  const back = sh(new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: 0.15, bevelEnabled: false }), paper)); back.geometry.attributes.uv.array.forEach((v, i, a) => { a[i] = v / 1.2; }); back.position.set(0, 0, -2.65); g.add(back);
  g.add(box(7, 1.0, 0.06, wains, 0, 0.5, -2.47)); g.add(box(7, 0.08, 0.1, trim, 0, 1.02, -2.45));
  for (const sx of [-1, 1]) { const w = box(0.15, 3.4, 6, paper, sx * 3.5, 1.7, 0.4); g.add(w); g.add(box(0.06, 1.0, 6, wains, sx * 3.42, 0.5, 0.4)); }
  // marco y cruceta de la ventana
  for (const [w, h, x, y] of [[1.6, 0.12, -1.2, 1.17], [1.6, 0.12, -1.2, 2.73], [0.12, 1.6, -1.96, 1.95], [0.12, 1.6, -0.44, 1.95], [0.06, 1.5, -1.2, 1.95], [1.4, 0.06, -1.2, 1.95]]) g.add(box(w, h, 0.2, trim, x, y, -2.55));
  g.add(box(1.8, 0.08, 0.3, trim, -1.2, 1.12, -2.42));
  // escritorio
  const desk = std({ map: tex(plankCanvas('#7a4f2e'), 1, 1), roughness: 0.6 });
  g.add(box(2.4, 0.08, 0.9, desk, -0.7, 0.8, -1.95)); for (const [x, z] of [[-1.8, -1.6], [0.35, -1.6], [-1.8, -2.3], [0.35, -2.3]]) g.add(box(0.08, 0.8, 0.08, desk, x, 0.4, z));
  g.add(box(0.7, 0.55, 0.85, desk, -1.5, 0.48, -1.95)); g.add(box(0.5, 0.06, 0.02, std({ color: '#c9a24a', metalness: 0.6, roughness: 0.3 }), -1.5, 0.55, -1.52));
  // repisa con libros y un reloj
  g.add(box(1.6, 0.06, 0.3, trim, 1.6, 2.2, -2.45)); const r = rng(8); for (let i = 0; i < 9; i++) g.add(box(0.1, 0.3 + r() * 0.12, 0.22, std({ color: ['#7a2a22', '#2a3a5a', '#3a5a2a', '#6a5a2a'][i % 4] }), 1.0 + i * 0.14, 2.4, -2.45));
  const clock = new THREE.Group(); clock.add(cyl(0.28, 0.28, 0.08, std({ color: '#3a2417' }), 0, 0, 0, 24)); const [cc, cx] = canvas2d(128, 128); cx.fillStyle = '#f2e9d2'; cx.beginPath(); cx.arc(64, 64, 60, 0, 7); cx.fill(); cx.strokeStyle = '#222'; cx.lineWidth = 5; cx.beginPath(); cx.moveTo(64, 64); cx.lineTo(64, 24); cx.moveTo(64, 64); cx.lineTo(92, 74); cx.stroke();
  const face = new THREE.Mesh(new THREE.CircleGeometry(0.24, 24), new THREE.MeshStandardMaterial({ map: tex(cc) })); face.rotation.x = Math.PI / 2; face.position.y = 0.045; clock.add(face); clock.rotation.x = Math.PI / 2; clock.position.set(0.9, 2.8, -2.47); g.add(clock);
  // registrador Morse (caja de latón, rollo de papel, brazo que golpea) y manipulador
  const brass = std({ color: '#c9a24a', metalness: 0.7, roughness: 0.3 }), ebony = std({ color: '#1d1714', roughness: 0.4 });
  const reg = new THREE.Group(); reg.add(box(0.6, 0.06, 0.4, desk, 0, 0.03, 0)); reg.add(box(0.36, 0.24, 0.26, brass, -0.05, 0.18, 0)); for (const yy of [0.1, 0.19]) { const rl = cyl(0.04, 0.04, 0.22, ebony, 0.2, yy, 0, 14); rl.rotation.x = Math.PI / 2; reg.add(rl); }
  const spool = cyl(0.11, 0.11, 0.06, std({ color: '#f3ead2' }), -0.32, 0.28, 0, 20); spool.rotation.x = Math.PI / 2; reg.add(spool);
  const arm = new THREE.Group(); arm.add(box(0.28, 0.03, 0.04, brass, 0.14, 0, 0)); arm.position.set(0.1, 0.32, 0); reg.add(arm);
  const tapeT = new THREE.CanvasTexture(tapeCanvas()); tapeT.wrapS = THREE.RepeatWrapping; tapeT.colorSpace = THREE.SRGBColorSpace; tapeT.repeat.set(0.6, 1);
  const tape = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.05), new THREE.MeshStandardMaterial({ map: tapeT, roughness: 0.8, side: THREE.DoubleSide })); tape.rotation.x = -Math.PI / 2; tape.position.set(0.62, 0.065, 0.05); reg.add(tape);
  reg.position.set(-0.85, 0.84, -2.0); reg.scale.setScalar(1.3); g.add(reg);
  const key = new THREE.Group(); key.add(box(0.36, 0.05, 0.16, desk, 0, 0.025, 0)); const lever = new THREE.Group(); lever.add(box(0.3, 0.025, 0.04, brass, 0, 0, 0)); const knob = cyl(0.045, 0.05, 0.04, ebony, 0.14, 0.03, 0, 14); lever.add(knob); lever.position.set(0, 0.1, 0); key.add(lever); key.add(cyl(0.02, 0.02, 0.08, brass, -0.12, 0.07, 0, 8));
  key.position.set(-0.15, 0.84, -1.72); key.scale.setScalar(1.3); g.add(key);
  // lámpara de aceite
  const lampG = new THREE.Group(); lampG.add(cyl(0.12, 0.15, 0.05, brass, 0, 0.025, 0)); lampG.add(cyl(0.11, 0.07, 0.16, std({ color: '#7a3a22', roughness: 0.3 }), 0, 0.13, 0)); lampG.add(cyl(0.06, 0.08, 0.26, new THREE.MeshBasicMaterial({ color: '#ffd38a', toneMapped: false }), 0, 0.34, 0)); const lg = glow('#ffae45', 1.4, 0.9); lg.position.y = 0.36; lampG.add(lg);
  lampG.position.set(-1.65, 0.84, -2.15); g.add(lampG);
  // pila de papeles y una silla
  g.add(box(0.32, 0.05, 0.24, std({ color: '#efe6cf' }), -1.2, 0.86, -1.7));
  // batería: cuatro vasos de vidrio con líquido, placas y bornes de latón, sobre una mesita
  g.add(box(1.4, 0.06, 0.6, desk, 1.55, 0.74, -2.0)); for (const [x, z] of [[0.9, -1.75], [2.2, -1.75], [0.9, -2.25], [2.2, -2.25]]) g.add(box(0.06, 0.74, 0.06, desk, x, 0.37, z));
  const glass = new THREE.MeshStandardMaterial({ color: '#cfe8ef', transparent: true, opacity: 0.35, roughness: 0.05, metalness: 0.1 }); const liquid = std({ color: '#3fa7a0', roughness: 0.2, emissive: '#0d3a37' });
  const terminals = [];
  for (let i = 0; i < 4; i++) { const x = 1.05 + i * 0.33; g.add(cyl(0.12, 0.12, 0.34, glass, x, 0.94, -2.0, 20)); g.add(cyl(0.105, 0.105, 0.24, liquid, x, 0.9, -2.0, 20)); g.add(box(0.03, 0.34, 0.16, std({ color: '#8a8f94', metalness: 0.5, roughness: 0.4 }), x - 0.04, 1.02, -2.0)); g.add(box(0.03, 0.34, 0.16, std({ color: '#b06a3a', metalness: 0.5, roughness: 0.4 }), x + 0.04, 1.02, -2.0));
    for (const s of [-0.04, 0.04]) { const tt = cyl(0.022, 0.022, 0.06, brass, x + s, 1.22, -2.0, 8); g.add(tt); terminals.push(V(IX + x + s, 1.25, -2.0)); } }
  const wireM = std({ color: '#7a2a1a', roughness: 0.5 });
  for (let i = 0; i < 3; i++) { const a = terminals[i * 2 + 1], b = terminals[i * 2 + 2]; g.add(tube([a.clone().sub(V(IX, 0, 0)), a.clone().lerp(b, 0.5).add(V(-IX, 0.08, 0)), b.clone().sub(V(IX, 0, 0))], 0.012, wireM)); }
  // cable fijo que llega por la pared al registrador
  g.add(tube([V(-0.4, 3.2, -2.48), V(-0.42, 1.6, -2.45), V(-0.55, 0.95, -2.2), V(-0.62, 1.0, -2.0)], 0.012, std({ color: '#151515' })));
  // silla de madera de espaldas a la cámara
  const ch = new THREE.Group(); ch.add(box(0.5, 0.05, 0.5, desk, 0, 0.48, 0)); for (const [x, z] of [[-0.22, -0.22], [0.22, -0.22], [-0.22, 0.22], [0.22, 0.22]]) ch.add(box(0.05, 0.48, 0.05, desk, x, 0.24, z)); ch.add(box(0.5, 0.5, 0.05, desk, 0, 0.8, 0.23)); ch.position.set(-0.4, 0, -1.2); ch.rotation.y = 0.3; g.add(ch);
  ink(g, 0.012);
  // luz cálida de la lámpara + relleno frío de la ventana
  const pl = new THREE.PointLight('#ffb35a', 9, 9, 1.4); pl.position.set(-1.65, 1.35, -1.9); g.add(pl); const pl2 = new THREE.PointLight('#ffc98a', 5, 5, 1.5); pl2.position.set(-0.2, 1.9, -0.9); g.add(pl2);
  const win = new THREE.PointLight('#5fffb0', 3.5, 8, 1.5); win.position.set(-1.2, 2.0, -2.0); g.add(win);
  g.position.set(IX, 0, 0); scene.add(g);
  return { reg, arm, tapeT, key, lever, terminals, win, pl, regPos: V(IX - 0.85, 1.25, -2.0), keyPos: V(IX - 0.15, 0.95, -1.72) };
}

// ---------- el Sol y la Tierra ----------
function sunCanvas() { const [c, g] = canvas2d(512, 256); const r = rng(2); g.fillStyle = '#ffb12e'; g.fillRect(0, 0, 512, 256); for (let i = 0; i < 2500; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '255,240,160' : '200,70,10'},${r() * 0.25})`; g.beginPath(); g.arc(r() * 512, r() * 256, 2 + r() * 6, 0, 7); g.fill(); } for (let i = 0; i < 7; i++) { g.fillStyle = 'rgba(90,20,0,0.6)'; g.beginPath(); g.arc(140 + r() * 240, 90 + r() * 70, 3 + r() * 6, 0, 7); g.fill(); } return c; }
function earthCanvas() { const [c, g] = canvas2d(512, 256); const r = rng(6); g.fillStyle = '#1f5fb0'; g.fillRect(0, 0, 512, 256); for (let i = 0; i < 18; i++) { g.fillStyle = ['#3f8a3a', '#7a8a3a', '#2f6e2a'][i % 3]; g.beginPath(); g.ellipse(r() * 512, 50 + r() * 160, 20 + r() * 60, 12 + r() * 40, r() * 3, 0, 7); g.fill(); } g.fillStyle = '#f4f6fa'; g.fillRect(0, 0, 512, 18); g.fillRect(0, 238, 512, 18); for (let i = 0; i < 60; i++) { g.fillStyle = 'rgba(255,255,255,0.55)'; g.beginPath(); g.ellipse(r() * 512, r() * 256, 10 + r() * 40, 3 + r() * 6, 0, 0, 7); g.fill(); } return c; }
function makeSpace(scene) {
  const g = new THREE.Group(); const st = tex(sunCanvas());
  const sun = new THREE.Mesh(new THREE.SphereGeometry(30, 48, 32), new THREE.MeshBasicMaterial({ map: st, toneMapped: false })); g.add(sun);
  const c1 = glow('#ff9a2a', 120, 0.9), c2 = glow('#ffd27a', 80, 0.8); g.add(c1, c2);
  // arcos de la llamarada (bucles magnéticos) y la eyección de masa coronal
  const loops = []; const lm = new THREE.MeshBasicMaterial({ color: '#ffcf6a', toneMapped: false, transparent: true, opacity: 0.95, blending: THREE.AdditiveBlending, depthWrite: false });
  for (let i = 0; i < 5; i++) { const pts = []; const a = 0.3 + i * 0.08, h = 8 + i * 4; for (let k = 0; k <= 20; k++) { const u = k / 20; const ang = lerp(-0.18, 0.18, u) + a * 0.1; pts.push(V(Math.cos(ang) * (30 + Math.sin(u * Math.PI) * h), Math.sin(ang) * (30 + Math.sin(u * Math.PI) * h) + i * 0.6, (i - 2) * 2.2)); } const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 0.7 - i * 0.08, 8, false), lm); g.add(m); loops.push(m); }
  const parts = []; const pr = rng(12); for (let i = 0; i < 160; i++) { const s = glow(pr() < 0.5 ? '#ffb347' : '#ff6a2a', 4 + pr() * 7, 0.85); s.userData.v = V(0.8 + pr() * 0.6, (pr() - 0.5) * 0.7, (pr() - 0.5) * 0.7).normalize().multiplyScalar(40 + pr() * 60); s.userData.d = pr() * 0.4; g.add(s); parts.push(s); }
  const earth = new THREE.Mesh(new THREE.SphereGeometry(4, 32, 24), new THREE.MeshStandardMaterial({ map: tex(earthCanvas()), roughness: 0.7 })); earth.position.set(170, 4, -40); g.add(earth);
  const atm = glow('#6ab8ff', 13, 0.7); atm.position.copy(earth.position); g.add(atm);
  const pole = glow('#59ffa8', 6, 0); pole.position.copy(earth.position).add(V(-0.5, 3.6, 0)); g.add(pole);
  const sl = new THREE.PointLight('#fff1d0', 4000, 0, 1.4); g.add(sl);
  g.position.copy(SP); scene.add(g);
  return { g, sun, c1, c2, loops, parts, earth, pole };
}

// ---------- la playa del Caribe ----------
function makeCaribbean(scene) {
  const g = new THREE.Group();
  const sand = sh(new THREE.Mesh(new THREE.PlaneGeometry(400, 120), std({ color: '#9c8a6a', roughness: 0.95 }))); sand.rotation.x = -Math.PI / 2; sand.position.set(0, 0.05, 40); g.add(sand);
  const seaM = new THREE.MeshStandardMaterial({ color: '#0d3c52', roughness: 0.18, metalness: 0.35 });
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(3000, 2000), seaM); sea.rotation.x = -Math.PI / 2; sea.position.set(0, 0, -1000); g.add(sea);
  // reflejo de la aurora roja en el agua
  const [rc, rx] = canvas2d(64, 256); const gr = rx.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, 'rgba(255,80,120,0.9)'); gr.addColorStop(1, 'rgba(255,80,120,0)'); rx.fillStyle = gr; rx.fillRect(0, 0, 64, 256);
  const refl = new THREE.Mesh(new THREE.PlaneGeometry(900, 260), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(rc), transparent: true, opacity: 0.35, blending: THREE.AdditiveBlending, depthWrite: false })); refl.rotation.x = -Math.PI / 2; refl.position.set(0, 0.03, -150); g.add(refl);
  const [fc, fx] = canvas2d(512, 64); const r = rng(5); for (let i = 0; i < 700; i++) { fx.fillStyle = `rgba(255,255,255,${0.15 + r() * 0.45})`; fx.beginPath(); fx.ellipse(r() * 512, 8 + Math.pow(r(), 2) * 50, 2 + r() * 8, 1 + r() * 3, 0, 0, 7); fx.fill(); }
  const ft = new THREE.CanvasTexture(fc); ft.wrapS = THREE.RepeatWrapping; ft.repeat.set(30, 1); const foam = new THREE.Mesh(new THREE.PlaneGeometry(400, 4), new THREE.MeshBasicMaterial({ map: ft, transparent: true, depthWrite: false, opacity: 0.6 })); foam.rotation.x = -Math.PI / 2; foam.position.set(0, 0.07, -19); g.add(foam);
  [[-9, -8, 9], [11, -6, 10], [17, 2, 8.5], [-14, 3, 9.5], [-24, -4, 8], [26, -10, 10]].forEach(([x, z, h], i) => { const p = W.makePalm(i + 60, h); p.position.set(x, 0, z); g.add(p); });
  const cols = ['#e9a0b8', '#9fd0c8', '#f0d58c', '#b8a0e0']; [[-20, -2], [-28, 6], [20, -3], [29, 5]].forEach(([x, z], i) => { const b = W.makeBuilding(8, 4.5, 7, cols[i], { floors: 1, seed: 70 + i, balcony: false, portal: i % 2 === 0, bay: 3.6, roof: '#8a5a3a' }); b.position.set(x, 0, z); b.rotation.y = x < 0 ? 0.9 : -0.9; g.add(b); });
  const pl = new THREE.PointLight('#ff6a8a', 0, 0); g.add(pl);
  g.position.copy(CB); scene.add(g); return { g, ft, foam };
}

export async function setup({ timeline, env, scale = 1 }) {
  const RW = Math.round(WIDTH * scale), RH = Math.round(HEIGHT * scale);
  const glCanvas = document.createElement('canvas'); glCanvas.width = RW; glCanvas.height = RH;
  const renderer = new THREE.WebGLRenderer({ canvas: glCanvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(RW, RH, false);
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.15;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.outputColorSpace = THREE.SRGBColorSpace;
  const out = document.createElement('canvas'); out.width = RW; out.height = RH; document.body.appendChild(out); const octx = out.getContext('2d');
  const acc = document.createElement('canvas'); acc.width = RW; acc.height = RH; const actx = acc.getContext('2d');
  const small = document.createElement('canvas'); small.width = Math.round(RW / 4); small.height = Math.round(RH / 4); const sctx = small.getContext('2d');
  await document.fonts.load('900 100px Montserrat');

  const scene = new THREE.Scene(); const camera = new THREE.PerspectiveCamera(50, RW / RH, 0.05, 9000);
  const sky = makeNightSky(); scene.add(sky);
  const hemi = new THREE.HemisphereLight('#3a5a9a', '#1a1a24', 0.9); scene.add(hemi);
  const moon = new THREE.DirectionalLight('#9fb8ff', 1.1); moon.castShadow = true; moon.shadow.mapSize.set(2048, 2048); moon.shadow.bias = -0.0004; moon.shadow.normalBias = 0.04;
  const msc = moon.shadow.camera; msc.left = -30; msc.right = 30; msc.top = 30; msc.bottom = -30; msc.near = 1; msc.far = 300; scene.add(moon, moon.target);
  const auroraLight = new THREE.DirectionalLight('#5affaa', 0.8); scene.add(auroraLight, auroraLight.target);
  const ground = sh(new THREE.Mesh(new THREE.PlaneGeometry(500, 500), std({ color: '#2a3a24', roughness: 1 }))); ground.rotation.x = -Math.PI / 2; ground.position.set(0, 0, 0); scene.add(ground);
  const station = makeStation(); scene.add(station); makePoles(scene);
  [[-12, -4], [14, -6], [-20, 6]].forEach(([x, z], i) => { const b = W.makeBush(i + 3, 2.2, '#24401f'); b.position.set(x, 1, z); scene.add(b); });
  const office = makeOffice(scene); const space = makeSpace(scene); const carib = makeCaribbean(scene);

  // personajes
  const op = new Character({ jacket: '#5a3f2a', shirt: '#f2efe6', tie: '#2a2a30', pants: '#3a3530', shoes: '#1d1712', hair: '#4a3020', mustache: true, hat: 'visor', headR: 0.27, button: '#c9a24a' });
  const vill = [0, 1, 2].map((i) => new Character({ jacket: ['#f2efe6', '#d9c9a8', '#e9e2d0'][i], shirt: '#f2efe6', tie: ['#b8262a', '#f2efe6', '#2a5a8a'][i], pants: ['#e9e2d0', '#6a5a4a', '#c9b48a'][i], shoes: '#2a2018', hair: '#1f1a16', hat: i === 1 ? null : 'straw', headR: 0.25 + i * 0.01, mustache: i === 0 }));
  for (const c of [op, ...vill]) scene.add(c.group);

  // tiempos
  const L = Object.fromEntries(timeline.lines.map((l) => [l.id, l])); const DUR = timeline.duration;
  const wd = (id, w, nth = 0) => L[id].words.filter((x) => x.w.replace(/[¡¿.,!?:]/g, '').toLowerCase().startsWith(w))[nth].s;
  const envAt = (t) => { const i = Math.floor(t * env.fps); return env.v[clamp(i, 0, env.v.length - 1)] || 0; };
  const blinkAt = (t, seed) => { const p = (t + seed * 1.37) % 3.1; return p < 0.12 ? Math.sin((p / 0.12) * Math.PI) : 0; };
  const tDes = wd('l01', 'desconect'), tBat = wd('l01', 'batería'), tSolo = wd('l02', 'solo'), tEsc = wd('l02', 'siguió'), tTorm = wd('l03', 'tormenta'), tCon = wd('l03', 'con'), tCar = wd('l03', 'caribe');
  const tYank = tDes + 0.3;
  const S = { ext: 0, inside: wd('l01', 'un') - 0.06, tele: L.l02.start - 0.08, face: tSolo - 0.05, sky: L.l03.start - 0.1, sun: wd('l03', 'una') - 0.06, carib: tCon - 0.06 };
  const trans = { inside: 'cut', tele: 'cut', face: 'punch', sky: 'whip', sun: 'flash', carib: 'whip' };

  // planos: la cámara siempre se mueve, y viaja hacia lo que se nombra
  const face = V(IX + 0.55, 1.42, -1.35);
  const shotList = [
    ['ext', (u) => ({ p: V(lerp(-3, 0.5, u), lerp(2.0, 1.8, u), lerp(30, 17, u)), l: V(lerp(-0.5, 0.8, u), lerp(5.5, 3.6, u), 0), fov: lerp(54, 48, u) })],
    ['inside', (u, t) => { const k = smoother(clamp((t - (tDes - 0.1)) / 0.55)); // de la cara del telegrafista a la batería
      return { p: V(IX + lerp(0.2, 1.55, k), lerp(1.55, 1.45, k), lerp(1.3, -0.55, k) - u * 0.2), l: V(IX + lerp(0.6, 1.6, k), lerp(1.45, 1.12, k), lerp(-1.4, -2.0, k)), fov: lerp(46, 50, k) }; }],
    ['tele', (u) => ({ p: V(IX + lerp(0.1, -0.25, u), lerp(1.85, 1.65, u), lerp(-0.45, -0.85, u)), l: V(IX - lerp(0.55, 0.7, u), 1.0, -2.0), fov: 40 })],
    ['face', (u) => ({ p: V(IX + 0.5, 1.38, lerp(0.75, 0.15, smooth(u))), l: face.clone().add(V(0, -0.12, 0)), fov: 40 })],
    ['sky', (u) => ({ p: V(lerp(6, 7, u), lerp(1.4, 3.8, smooth(u)), lerp(13, 15, u)), l: V(lerp(2, -2, u), lerp(3, 26, smooth(u)), lerp(0, -30, u)), fov: 56 })],
    ['sun', (u) => ({ p: SP.clone().add(V(lerp(130, 175, u), lerp(10, 18, u), lerp(110, 150, u))), l: SP.clone().add(V(lerp(20, 60, u), 6, 0)), fov: 50 })],
    ['carib', (u) => ({ p: CB.clone().add(V(lerp(1.2, 0.4, u), lerp(1.15, 1.35, u), lerp(7.5, 6.3, u))), l: CB.clone().add(V(0, lerp(3.5, 8, smooth(u)), -40)), fov: 54 })],
  ];
  const shots = shotList.map(([id, cam]) => ({ id, t: S[id], cam, into: trans[id] || null })).sort((a, b) => a.t - b.t);
  const WIN = 0.15;
  function camAt(t) {
    let i = 0; while (i < shots.length - 1 && shots[i + 1].t <= t) i++;
    const a = shots[i].t, b = i + 1 < shots.length ? shots[i + 1].t : DUR; const u = clamp((t - a) / (b - a));
    const c = shots[i].cam(smoother(u) * 0.4 + u * 0.6, t); const into = shots[i].into, outof = i + 1 < shots.length ? shots[i + 1].into : null; const din = t - a, dout = b - t;
    const k = Math.max(0, 1 - din / 0.22); if (into === 'cut') c.fov *= 1 + 0.08 * k * k; if (into === 'punch') c.fov *= 1 + 0.35 * Math.pow(Math.max(0, 1 - din / 0.18), 2);
    let yaw = 0, pitch = 0;
    if (outof === 'whip' && dout < WIN) pitch += Math.pow(1 - dout / WIN, 3) * 1.0;
    if (into === 'whip' && din < WIN) pitch -= Math.pow(1 - din / WIN, 3) * 1.0;
    if (into === 'flash' && din < 0.35) c.fov *= 1 + 0.18 * Math.pow(1 - din / 0.35, 2);
    if (pitch || yaw) { const dir = c.l.clone().sub(c.p); const len = dir.length(); dir.normalize(); const right = V(0, 1, 0).cross(dir).normalize(); dir.applyAxisAngle(right, -pitch); c.l = c.p.clone().add(dir.multiplyScalar(len)); }
    return { ...c, shot: shots[i].id, din };
  }

  // chispas al arrancar el cable y arcos eléctricos en el registrador
  const sparkR = rng(21); const sparks = []; for (let i = 0; i < 46; i++) { const s = glow(i % 3 ? '#ffe7a0' : '#9fd8ff', 0.06 + sparkR() * 0.05, 1); s.userData.v = V((sparkR() - 0.5) * 2.2, 0.6 + sparkR() * 2.0, (sparkR() - 0.2) * 1.6); s.userData.d = sparkR() * 0.06; scene.add(s); sparks.push(s); }
  const flashSp = glow('#bfe6ff', 0.9, 0); scene.add(flashSp);
  const arcMat = new THREE.MeshBasicMaterial({ color: '#cfeeff', transparent: true, opacity: 0.95, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false });
  let arcs = []; const arcGlow = glow('#7fc8ff', 0.7, 0); scene.add(arcGlow);
  const wireM = new THREE.MeshStandardMaterial({ color: '#7a2a1a', roughness: 0.5 }); let looseWire = null;

  // subtítulos y carteles
  const chunks = [];
  for (const l of timeline.lines) { const ws = l.words.map((w) => ({ ...w })); for (let i = 0; i < ws.length;) { const a = ws[i], b = ws[i + 1]; const pair = b && a.w.length + b.w.length <= 12 && !/[.,:!?]$/.test(a.w) && !/\.\.\./.test(a.w); const words = pair ? [a, b] : [a]; i += words.length; chunks.push({ text: words.map((w) => w.w.replace('...', '…')).join(' ').toUpperCase(), s: a.s, e: words[words.length - 1].e }); } }
  chunks.forEach((c, i) => { const n = chunks[i + 1]; c.end = n ? Math.min(n.s, c.e + 0.45) : c.e + 0.8; });
  const label = (txt, x, y, s, alpha, bg = 'rgba(15,12,20,0.85)') => { if (alpha <= 0) return; octx.save(); octx.globalAlpha = alpha; octx.font = `900 ${42 * s}px Montserrat`; const w = octx.measureText(txt).width + 44 * s, h = 70 * s; octx.fillStyle = bg; octx.beginPath(); octx.roundRect(x - w / 2, y - h / 2, w, h, h / 2); octx.fill(); octx.fillStyle = '#ffffff'; octx.textAlign = 'center'; octx.textBaseline = 'middle'; octx.fillText(txt, x, y + 2 * s); octx.restore(); };
  const bigText = (txt, x, y, size, alpha = 1, color = '#ffffff') => { if (alpha <= 0) return; octx.save(); octx.globalAlpha = alpha; octx.font = `900 ${size}px Montserrat`; octx.textAlign = 'center'; octx.textBaseline = 'middle'; octx.lineJoin = 'round'; octx.lineWidth = size * 0.17; octx.strokeStyle = '#0d0b10'; octx.shadowColor = 'rgba(0,0,0,0.45)'; octx.shadowBlur = 10 * scale; octx.shadowOffsetY = 3 * scale; octx.strokeText(txt, x, y); octx.shadowColor = 'transparent'; octx.fillStyle = color; octx.fillText(txt, x, y); octx.restore(); };

  function renderScene(t) {
    const c = camAt(t); const sh2 = c.shot;
    // cielo y luz según el lugar
    const su = sky.material.uniforms; su.time.value = t;
    const writing = clamp((t - tEsc) / 0.4) * (1 - ramp(t, S.sky + 0.6, S.sky + 1.2));
    if (sh2 === 'sun') { su.space.value = 1; su.aur.value = 0; }
    else if (sh2 === 'carib') { su.space.value = 0; su.aur.value = 1.25; su.red.value = 0.75; su.aurDir.value.set(0, 0, -1); su.aurLow.value = 0.03; su.aurHigh.value = 0.45; }
    else { su.space.value = 0; su.red.value = 0.05; su.aurDir.value.set(-0.2, 0, -1).normalize(); su.aurLow.value = 0.1; su.aurHigh.value = 0.8; su.aur.value = lerp(0.35, 1.3, ramp(t, 0, S.sky + 0.6)) * (1 + 0.25 * Math.sin(t * 7) * writing); }
    sky.position.copy(camera.position);
    const inCarib = sh2 === 'carib';
    hemi.color.set(inCarib ? '#5a3a6a' : '#3a5a9a'); hemi.intensity = sh2 === 'sun' ? 0.1 : 0.9;
    auroraLight.color.set(inCarib ? '#ff5a7a' : '#5affaa'); auroraLight.intensity = sh2 === 'sun' ? 0 : (inCarib ? 0.45 : 0.6 + 0.6 * ramp(t, S.sky - 0.5, S.sky + 0.6));
    const indoor = sh2 === 'inside' || sh2 === 'tele' || sh2 === 'face'; moon.intensity = indoor ? 0.25 : 1.1; if (indoor) auroraLight.intensity = 0.15;
    op.material.color.set('#ffe6c8'); vill.forEach((v) => v.material.color.set('#ffd0dc'));
    office.win.color.set('#5fffb0'); office.win.intensity = 2.5 + 3 * writing + Math.sin(t * 23) * writing;
    // registrador y manipulador que trabajan solos
    const tick = (Math.sin(t * 38) + Math.sin(t * 23.7 + 1)) > 0.6 ? 1 : 0;
    office.arm.rotation.z = -0.25 * tick * writing; office.lever.rotation.z = -0.08 * ((Math.sin(t * 31 + 2) > 0.3 ? 1 : 0) * writing);
    office.tapeT.offset.x = -Math.max(0, t - tEsc) * 0.35 * (writing > 0 ? 1 : 0);
    // cable de la batería: el telegrafista lo arranca
    const term = office.terminals[7]; const reachT = tDes - 0.35;
    const hand = term.clone().lerp(V(IX + 0.85, 1.15, -1.55), smooth((t - tYank) / 0.18));
    if (looseWire) { looseWire.geometry.dispose(); scene.remove(looseWire); }
    const loose = t > tYank;
    const end = t < reachT ? term.clone() : (loose ? hand.clone().lerp(V(IX + 1.1, 0.82, -1.7), smooth((t - tYank - 0.5) / 0.6)) : term.clone());
    looseWire = tube([V(IX - 0.55, 1.0, -2.0), V(IX + 0.2, 0.95, -2.2), V(IX + 1.0, 1.05, -2.25), end.clone().lerp(V(IX + 1.3, 1.1, -2.15), 0.3), end], 0.013, wireM); looseWire.userData.noInk = true; scene.add(looseWire);
    // chispas
    const sa = t - tYank; sparks.forEach((s) => { const a = sa - s.userData.d; s.visible = a > 0 && a < 0.55; if (s.visible) { const v = s.userData.v; s.position.copy(term).add(V(v.x * a, v.y * a - 4.9 * a * a, v.z * a)); s.material.opacity = 1 - a / 0.55; } });
    flashSp.position.copy(term); flashSp.material.opacity = sa > 0 && sa < 0.12 ? 1 - sa / 0.12 : 0;
    // arcos eléctricos entre bornes del registrador mientras escribe solo
    arcs.forEach((m) => { m.geometry.dispose(); scene.remove(m); }); arcs = [];
    if (writing > 0.1 && (sh2 === 'tele' || sh2 === 'face' || sh2 === 'inside')) { const ar = rng(Math.floor(t * 30) + 3); const base = office.regPos.clone().add(V(0.23, -0.05, 0));
      for (let k = 0; k < 3; k++) { if (ar() < 0.35) continue; const a = base.clone().add(V(0, 0, (ar() - 0.5) * 0.3)), b = a.clone().add(V(-0.2 + ar() * 0.5, 0.15 + ar() * 0.25, (ar() - 0.5) * 0.3)); const pts = []; for (let j = 0; j <= 6; j++) pts.push(a.clone().lerp(b, j / 6).add(V((ar() - 0.5) * 0.06, (ar() - 0.5) * 0.06, (ar() - 0.5) * 0.06))); const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, 0.004, 4, false), arcMat); m.userData.noInk = true; scene.add(m); arcs.push(m); }
      arcGlow.position.copy(base).add(V(0, 0.15, 0)); arcGlow.material.opacity = arcs.length ? 0.8 : 0.2; } else arcGlow.material.opacity = 0;
    // el Sol: la llamarada estalla con "tormenta"
    const fl = ramp(t, tTorm - 0.1, tTorm + 0.35); space.sun.rotation.y = t * 0.1; space.c1.scale.setScalar(120 * (1 + 0.5 * fl) + Math.sin(t * 9) * 3); space.c2.material.opacity = 0.8 + 0.2 * fl;
    space.loops.forEach((m, i) => { m.scale.setScalar(1 + fl * (0.4 + i * 0.25)); m.material.opacity = 0.5 + 0.5 * fl; });
    space.parts.forEach((p) => { const a = Math.max(0, t - tTorm - p.userData.d); p.visible = a > 0; p.position.copy(p.userData.v).multiplyScalar(a * 1.6).add(V(30, 2, 0)); p.material.opacity = 0.9 * (1 - clamp(a / 1.2)); });
    space.pole.material.opacity = ramp(t, tTorm + 0.4, tTorm + 0.8) * 0.9;
    carib.ft.offset.x = Math.sin(t * 0.5) * 0.01; carib.foam.material.opacity = 0.45 + Math.sin(t * 1.4) * 0.15;
    // cámara con pulso de mano
    const hand2 = V(Math.sin(t * 0.9) * 0.012, Math.sin(t * 1.3 + 1) * 0.01, Math.cos(t * 0.7) * 0.012).multiplyScalar(sh2 === 'sun' || sh2 === 'sky' || sh2 === 'ext' || sh2 === 'carib' ? 6 : 1);
    const shake = sa > 0 && sa < 0.4 ? Math.exp(-sa * 10) * 0.03 : 0; hand2.add(V(Math.sin(t * 71), Math.sin(t * 53), 0).multiplyScalar(shake + (sh2 === 'face' ? 0.004 : 0)));
    camera.position.copy(c.p).add(hand2); camera.lookAt(c.l.clone().add(hand2)); camera.fov = c.fov; camera.updateProjectionMatrix(); sky.position.copy(camera.position);
    const focus = c.l.clone(); focus.y = 0; moon.target.position.copy(focus); moon.position.copy(focus).add(V(40, 70, 50)); moon.target.updateMatrixWorld();
    auroraLight.target.position.copy(focus); auroraLight.position.copy(focus).add(V(-20, 60, -80)); auroraLight.target.updateMatrixWorld();
    // personajes
    for (const ch of [op, ...vill]) ch.group.visible = false;
    if (sh2 === 'inside' || sh2 === 'tele' || sh2 === 'face') {
      const scared = ramp(t, tSolo - 0.1, tSolo + 0.15) + (sh2 === 'tele' ? 0.3 : 0) * 0;
      const reach = t > reachT && t < tYank + 0.25; const arms = reach ? { L: { mode: 'rest' }, R: { mode: 'reach', target: hand.clone() } } : (t >= tSolo - 0.1 ? { L: { mode: 'up' }, R: { mode: 'up' } } : (t > tYank ? { L: { mode: 'rest' }, R: { mode: 'reach', target: V(IX + 1.0, 1.1, -1.5) } } : { L: { mode: 'belly' }, R: { mode: 'rest' } }));
      const look = t < reachT ? office.regPos : (t < tSolo - 0.1 ? (t > tEsc ? office.regPos : term) : camera.position.clone());
      op.group.visible = true;
      op.update({ pos: V(IX + 0.55, 0, -1.35), lookAt: look, arms, shadowK: 0.4, blink: scared > 0.5 ? 0 : blinkAt(t, 2), talk: 0, lean: reach ? 0.08 : -0.06 * scared,
        expr: { wide: Math.max(scared, t > tYank && t < tYank + 0.6 ? 0.8 : 0) + (t > tEsc ? 0.4 : 0), browUp: Math.max(scared, t > tEsc ? 0.6 : 0), open: scared * 0.9 + (t > tYank && t < tYank + 0.4 ? 0.4 : 0), sweat: Math.max(scared, t > tEsc + 0.6 ? 0.5 : 0), brow: t < tDes ? 0.3 : 0 },
        shake: scared * Math.sin(t * 45) * 0.6, bounce: scared > 0 ? Math.max(0, Math.sin((t - tSolo) * 14)) * 0.03 * (1 - clamp((t - tSolo) / 0.6)) : 0 }, camera, V(-0.3, 1, 0.3).normalize());
    }
    if (sh2 === 'carib') { vill.forEach((v, i) => { v.group.visible = true; const pos = CB.clone().add(V(-1.8 + i * 1.6, 0.05, 2 - (i % 2) * 1.2)); const sky2 = CB.clone().add(V(-6 + i * 4, 30, -60));
      v.update({ pos, lookAt: sky2, arms: i === 1 ? { L: { mode: 'rest' }, R: { mode: 'point', target: sky2, amt: ramp(t, tCar - 0.2, tCar + 0.1) } } : (i === 0 ? { L: { mode: 'chin' }, R: { mode: 'rest' } } : { L: { mode: 'up' }, R: { mode: 'belly' } }), shadowK: 0.3, blink: blinkAt(t, i + 4), expr: { wide: 0.8, browUp: 1, open: 0.35 + i * 0.1 } }, camera, V(0, 1, -0.5).normalize()); }); }
    renderer.render(scene, camera);
    return c;
  }

  const SHUTTER = 1 / 60; const cutTimes = shots.map((s) => s.t).filter((x) => x > 0);
  function frame(t) {
    const near = shots.find((s) => s.t > 0 && Math.abs(t - s.t) < 0.2 && (s.into === 'whip' || s.into === 'flash'));
    const K = near ? 6 : 3; const shutter = near ? SHUTTER * 1.8 : SHUTTER; let c;
    for (let k = 0; k < K; k++) { const tk = t - shutter / 2 + (shutter * k) / (K - 1); const tt = cutTimes.some((x) => { const s = shots.find((q) => q.t === x); return s.into !== 'whip' && t >= x && tk < x; }) ? t : tk;
      c = renderScene(tt); actx.globalAlpha = 1 / (k + 1); actx.drawImage(glCanvas, 0, 0); }
    actx.globalAlpha = 1; const sh2 = c.shot;
    octx.filter = 'saturate(1.22) contrast(1.08)'; octx.drawImage(acc, 0, 0); octx.filter = 'none';
    // brillo (bloom): copia pequeña desenfocada que solo deja pasar lo claro, sumada encima
    sctx.filter = 'brightness(0.75) contrast(2.6) blur(6px)'; sctx.clearRect(0, 0, small.width, small.height); sctx.drawImage(acc, 0, 0, small.width, small.height); sctx.filter = 'none';
    octx.save(); octx.globalCompositeOperation = 'lighter'; octx.globalAlpha = 0.55; octx.drawImage(small, 0, 0, RW, RH); octx.restore();
    const vg = octx.createRadialGradient(RW / 2, RH / 2, RH * 0.3, RW / 2, RH / 2, RH * 0.75); vg.addColorStop(0, 'rgba(5,8,20,0)'); vg.addColorStop(1, 'rgba(5,8,20,0.45)'); octx.fillStyle = vg; octx.fillRect(0, 0, RW, RH);
    // grano de película
    { const r = rng(Math.floor(t * 30) + 1); octx.save(); octx.globalAlpha = 0.05; for (let i = 0; i < 260; i++) { octx.fillStyle = r() < 0.5 ? '#fff' : '#000'; octx.fillRect(r() * RW, r() * RH, 2 * scale + 1, 2 * scale + 1); } octx.restore(); }
    const flashT = shots.filter((s) => s.into === 'flash').map((s) => s.t);
    const fl = Math.max(0, ...flashT.map((f) => 1 - Math.abs(t - f) / 0.14)); if (fl > 0) { octx.fillStyle = `rgba(255,246,225,${fl})`; octx.fillRect(0, 0, RW, RH); }
    const sa = t - tYank; if (sa > 0 && sa < 0.1 && sh2 === 'inside') { octx.fillStyle = `rgba(200,235,255,${0.5 * (1 - sa / 0.1)})`; octx.fillRect(0, 0, RW, RH); }
    // carteles
    if (sh2 === 'ext') { const t0 = wd('l01', 'mil'); const a = ramp(t, t0 - 0.05, t0 + 0.1); const pop = 1 + 0.25 * Math.max(0, 1 - (t - t0) / 0.15); bigText('1859', RW / 2, RH * 0.2, 170 * scale * pop, a); label('NUEVA INGLATERRA, EE. UU.', RW / 2, RH * 0.2 + 125 * scale, scale, ramp(t, t0 + 0.35, t0 + 0.55)); }
    if (sh2 === 'sun') { const a = ramp(t, tTorm - 0.05, tTorm + 0.08); bigText('TORMENTA SOLAR', RW / 2, RH * 0.2, 96 * scale * (1 + 0.2 * Math.max(0, 1 - (t - tTorm) / 0.15)), a, '#ffd36b'); }
    if (sh2 === 'carib') label('AURORAS EN EL CARIBE', RW / 2, RH * 0.15, scale, ramp(t, S.carib + 0.3, S.carib + 0.5));
    if (sh2 === 'tele') label('SIN BATERÍA', RW / 2, RH * 0.15, scale, ramp(t, S.tele + 0.25, S.tele + 0.45), 'rgba(178,34,52,0.9)');
    const fade = ramp(t, DUR - 0.45, DUR); if (fade > 0) { octx.fillStyle = `rgba(0,0,0,${fade})`; octx.fillRect(0, 0, RW, RH); }
    const ch = chunks.find((k) => t >= k.s - 0.03 && t < k.end);
    if (ch) { const age = t - ch.s; const pop = 1 + 0.12 * Math.max(0, 1 - age / 0.1) * (age > 0 ? 1 : 0); bigText(ch.text, RW / 2, RH * 0.7, 64 * scale * pop); }
  }
  return { frame, canvas: out, duration: DUR, S };
}
