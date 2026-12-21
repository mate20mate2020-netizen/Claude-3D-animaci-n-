// Personajes 2D dibujados de nuevo en cada frame sobre un "billboard" dentro del mundo 3D.
// Un esqueleto simple (cadera, hombros, codos, rodillas, manos, pies) se resuelve con IK de dos huesos
// y luego se pinta en 2D con contorno grueso y sombreado "cel" que sigue al sol de la escena.
import * as THREE from 'three';
import { clamp, lerp } from './util.js';

const CW = 640, CH = 1024, PPM = 400;              // lienzo y píxeles por metro
const PW = CW / PPM, PH = CH / PPM, FOOT = 40;      // tamaño del plano en metros, margen bajo los pies
const INK = '#241726';   // ciruela oscuro, como el entintado de la referencia

const cx = (x) => CW / 2 + x * PPM;
const cy = (y) => CH - FOOT - y * PPM;

function ik(root, target, l1, l2, bend) {
  // IK de dos huesos en 2D: devuelve el codo/rodilla
  let dx = target[0] - root[0], dy = target[1] - root[1];
  let d = Math.hypot(dx, dy); const maxD = (l1 + l2) * 0.999;
  if (d > maxD) { dx *= maxD / d; dy *= maxD / d; d = maxD; }
  const a = Math.atan2(dy, dx);
  const cosA = clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1);
  const ang = a + bend * Math.acos(cosA);
  return { joint: [root[0] + Math.cos(ang) * l1, root[1] + Math.sin(ang) * l1], end: [root[0] + dx, root[1] + dy] };
}

export class Character {
  constructor(spec) {
    this.spec = Object.assign({
      skin: '#ffffff', shade: '#d8d3e6', hair: '#3b2a20', jacket: '#6d6a5e', shirt: '#f2efe6', tie: '#7a2a2a',
      pants: '#4d4a42', shoes: '#2a2018', headR: 0.25, glasses: false, mustache: false, cap: false, gown: false,
      bandage: null, hairStyle: 'side',
    }, spec);
    // forma de cabeza propia de cada personaje (semilla a partir de su ropa)
    let seed = 7; for (const ch of JSON.stringify(spec)) seed = (seed * 31 + ch.charCodeAt(0)) % 100003;
    const rnd = (k) => { const x = Math.sin(seed * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
    this.hb = { ratio: 0.94 + 0.08 * (rnd(1) - 0.5), nTop: 1.75 + 0.3 * (rnd(2) - 0.5), nBot: 2.3 + 0.3 * (rnd(3) - 0.5),
      egg: -0.12 + 0.06 * (rnd(4) - 0.5), rot: (rnd(5) - 0.5) * 0.12, side: rnd(6) < 0.5 ? -1 : 1, skept: rnd(7) < 0.5 ? 2 : 0 };
    this.canvas = document.createElement('canvas'); this.canvas.width = CW; this.canvas.height = CH;
    this.ctx = this.canvas.getContext('2d');
    this.texture = new THREE.CanvasTexture(this.canvas); this.texture.colorSpace = THREE.SRGBColorSpace;
    this.texture.anisotropy = 4;
    const geo = new THREE.PlaneGeometry(PW, PH); geo.translate(0, PH / 2 - FOOT / PPM, 0);
    this.material = new THREE.MeshBasicMaterial({ map: this.texture, transparent: true, alphaTest: 0.04, toneMapped: false, fog: false, depthWrite: true });
    this.mesh = new THREE.Mesh(geo, this.material); this.mesh.renderOrder = 2;
    // sombra proyectada: la misma silueta acostada en el suelo en dirección opuesta al sol
    const sgeo = new THREE.PlaneGeometry(PW, PH); sgeo.translate(0, PH / 2 - FOOT / PPM, 0);
    this.shadowMat = new THREE.MeshBasicMaterial({ map: this.texture, color: '#000000', transparent: true, opacity: 0.38, depthWrite: false, fog: false, polygonOffset: true, polygonOffsetFactor: -3 });
    this.shadow = new THREE.Mesh(sgeo, this.shadowMat);
    const blobC = document.createElement('canvas'); blobC.width = blobC.height = 64; const bg = blobC.getContext('2d');
    const gr = bg.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(30,20,50,0.55)'); gr.addColorStop(1, 'rgba(30,20,50,0)'); bg.fillStyle = gr; bg.fillRect(0, 0, 64, 64);
    this.blob = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.5), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(blobC), transparent: true, depthWrite: false, fog: false, polygonOffset: true, polygonOffsetFactor: -3 }));
    this.blob.rotation.x = -Math.PI / 2;
    this.group = new THREE.Group(); this.group.add(this.mesh, this.shadow, this.blob); if (this.spec.scale) this.group.scale.setScalar(this.spec.scale);
  }

  // Convierte un punto del mundo a coordenadas locales del billboard (metros, x a la derecha de pantalla)
  local(world, camRight) {
    const d = world.clone().sub(this.group.position);
    return [d.dot(camRight), d.y];
  }

  update(st, camera, sun) {
    const pos = st.pos; this.group.position.copy(pos);
    // billboard: gira solo en Y para mirar a la cámara
    const camPos = camera.position; const ang = Math.atan2(camPos.x - pos.x, camPos.z - pos.z);
    this.mesh.rotation.set(0, ang, 0);
    const camRight = new THREE.Vector3(Math.cos(ang), 0, -Math.sin(ang));
    const camFwd = new THREE.Vector3(-Math.sin(ang), 0, -Math.cos(ang));
    // orientación: hacia dónde mira el personaje respecto de la cámara (-1 izquierda ... 1 derecha)
    let facing = 0;
    if (st.lookAt) { const f = st.lookAt.clone().sub(pos); f.y = 0; f.normalize(); facing = clamp(f.dot(camRight) * 1.1, -1, 1); }
    facing = lerp(facing, 0, 0.25);
    // luz: lado iluminado en pantalla y cuánto contraluz hay
    const sunH = sun.clone(); sunH.y = 0; sunH.normalize();
    const lightSide = Math.sign(sunH.dot(camRight)) || 1;
    const back = clamp(sunH.dot(camFwd), 0, 1);
    // sombra en el suelo: larga y en sentido contrario al sol
    const elev = Math.max(0.06, Math.asin(clamp(sun.y, -1, 1)));
    const len = clamp(1 / Math.tan(elev), 0.6, 4.5);
    this.shadow.position.set(pos.x, pos.y + 0.035, pos.z);
    this.shadow.rotation.set(-Math.PI / 2, 0, Math.atan2(-sunH.x, sunH.z) + Math.PI);
    this.shadow.scale.set(1, len * 0.9, 1);
    this.shadow.material.opacity = 0.34 * st.shadowK;
    this.blob.position.set(pos.x, pos.y + 0.04, pos.z);
    // dibujar con las articulaciones resueltas
    const camLocal = (w) => w ? this.local(w, camRight) : null;
    this.draw(st, facing, lightSide, back, camLocal);
    this.texture.needsUpdate = true;
  }

  // ---------- dibujo v2: proporciones y trazos medidos sobre los personajes de referencia ----------
  // cabeza ancha (alto/ancho 0.94) con coronilla apenas en punta y mandíbula llena, contorno ciruela grueso abajo,
  // cuerpo "frijol" sombreado, brazos y piernas de un solo trazo fino, manos = puntos de tinta, sin rubor ni brillos.
  draw(st, facing, lightSide, back, toLocal) {
    const S = this.spec, g = this.ctx; g.clearRect(0, 0, CW, CH);
    g.lineJoin = 'round'; g.lineCap = 'round';
    const W = 2 * S.headR * PPM, u = W / 100;
    const sit = st.sit || 0; const bounce = st.bounce || 0;
    const walk = st.walking || 0, ph = st.walkPhase || 0;
    const bob = Math.abs(Math.sin(ph)) * 0.025 * walk + bounce;
    const hipY = lerp(0.72, 0.5, sit) + bob - (st.crouch || 0) * 0.1;
    const lean = (st.lean || 0) + facing * 0.03;
    const shoulderY = hipY + 0.45; const hip = [lean * 0.2, hipY];
    const shoulderC = [hip[0] + lean * 0.45, shoulderY];
    const bodyShift = facing * 0.025;
    const thickDir = [-lightSide * 0.45, 0.89];        // el contorno engorda lejos de la luz y hacia el suelo
    const top = S.gown || S.jacket;
    const legCol = mix(S.gown ? '#e9eef2' : S.pants, INK, 0.55), armCol = mix(top, INK, 0.45), footCol = mix(S.shoes, INK, 0.35);
    // ---- piernas: un trazo fino, sin rodilla marcada; pies = trazos cortos
    const dirX = Math.abs(facing) > 0.15 ? Math.sign(facing) : (st.sitDir || 1);
    const legs = [];
    for (const s of [-1, 1]) {
      const hj = [hip[0] + s * 0.07, hipY + 0.02];
      let foot;
      if (sit > 0.5) foot = [hj[0] + dirX * 0.36 + s * 0.02, 0.12 + (s > 0 ? 0.0 : 0.01)];
      else {
        const p = ph + (s > 0 ? 0 : Math.PI);
        const swing = Math.sin(p) * 0.16 * walk;
        foot = [hj[0] + s * 0.035 + swing * (Math.abs(facing) > 0.2 ? Math.sign(facing) : 0.35 * s), 0.03 + Math.max(0, Math.cos(p)) * 0.07 * walk];
      }
      const bendSign = (sit > 0.5 ? dirX : (Math.abs(facing) > 0.2 ? Math.sign(facing) : s)) > 0 ? 1 : -1;
      let r = ik(hj, foot, 0.37, 0.36, sit > 0.5 ? -bendSign * 1 : bendSign * 0.12);
      if (sit > 0.5) r = { joint: [hj[0] + dirX * 0.36, hipY + 0.01], end: foot };
      legs.push({ s, hip: hj, knee: r.joint, foot: r.end });
    }
    if (S.cape) { // capa real que cae de los hombros, con forro de armiño
      const c0 = cx(shoulderC[0] + bodyShift), sy = cy(shoulderY + 0.04), by = cy(0.06), sw = 0.24 * PPM, bw2 = (0.32 + 0.06 * walk) * PPM, sway = Math.sin(ph) * 0.05 * walk * PPM;
      g.fillStyle = S.cape; g.strokeStyle = INK; g.lineWidth = 4.5 * u; g.beginPath(); g.moveTo(c0 - sw, sy); g.lineTo(c0 + sw, sy);
      g.quadraticCurveTo(c0 + bw2 * 0.9, (sy + by) / 2, c0 + bw2 + sway, by); g.quadraticCurveTo(c0 + sway, by + 10 * u, c0 - bw2 + sway, by); g.quadraticCurveTo(c0 - bw2 * 0.9, (sy + by) / 2, c0 - sw, sy); g.closePath(); g.fill(); g.stroke();
      g.strokeStyle = mul(S.cape, [0.7, 0.7, 0.75]); g.lineWidth = 2 * u; for (const k of [-0.5, 0, 0.5]) { g.beginPath(); g.moveTo(c0 + k * sw, sy + 20 * u); g.lineTo(c0 + k * bw2 * 1.1 + sway, by - 4 * u); g.stroke(); }
    }
    const peg = (L) => S.pegLeg && L.s > 0;
    for (const L of legs) {
      if (peg(L)) { // pata de palo: muslo con pantalón y canilla de madera torneada
        this.limb(L.hip, L.knee, lerpP(L.knee, L.knee, 0), 5.8 * u, legCol, true);
        g.lineCap = 'round'; g.strokeStyle = INK; g.lineWidth = 9.5 * u; g.beginPath(); g.moveTo(cx(L.knee[0]), cy(L.knee[1])); g.lineTo(cx(L.foot[0]), cy(L.foot[1]) - 2 * u); g.stroke();
        g.strokeStyle = '#a86e3a'; g.lineWidth = 6 * u; g.stroke(); continue;
      }
      this.limb(L.hip, L.knee, L.foot, 5.8 * u, legCol, sit > 0.5);
      if (S.bandage && (S.bandage === 'both' || L.s > 0)) this.limb(L.knee, lerpP(L.knee, L.foot, 0.5), lerpP(L.knee, L.foot, 0.85), 9 * u, '#f7f5ef', true);
    }
    for (const L of legs) { // pies: hacia afuera de frente, hacia adelante de perfil
      if (peg(L)) continue;
      const fd = sit > 0.5 || Math.abs(facing) > 0.25 ? dirX : L.s;
      const fx = cx(L.foot[0]), fy = cy(L.foot[1]) - 3 * u;
      g.strokeStyle = footCol; g.lineWidth = 7.5 * u; g.beginPath(); g.moveTo(fx - fd * 2 * u, fy); g.lineTo(fx + fd * 15 * u, fy + 0.5 * u); g.stroke();
    }
    if (S.skirt) { // falda acampanada que tapa la parte alta de las piernas
      const top0 = hipY + 0.1, bot0 = hipY - 0.32, c0 = cx(hip[0]);
      g.fillStyle = S.skirt; g.strokeStyle = INK; g.lineWidth = 4 * u;
      g.beginPath(); g.moveTo(c0 - 0.15 * PPM, cy(top0)); g.lineTo(c0 + 0.15 * PPM, cy(top0)); g.quadraticCurveTo(c0 + 0.3 * PPM, cy(bot0 + 0.05), c0 + 0.32 * PPM, cy(bot0));
      g.quadraticCurveTo(c0, cy(bot0 - 0.05), c0 - 0.32 * PPM, cy(bot0)); g.quadraticCurveTo(c0 - 0.3 * PPM, cy(bot0 + 0.05), c0 - 0.15 * PPM, cy(top0)); g.closePath(); g.fill(); g.stroke();
      g.strokeStyle = INK + '55'; g.lineWidth = 1.6 * u; for (const k of [-0.12, 0, 0.12]) { g.beginPath(); g.moveTo(c0 + k * 0.6 * PPM, cy(top0 - 0.05)); g.lineTo(c0 + k * PPM * 1.5, cy(bot0 + 0.02)); g.stroke(); }
    }
    // ---- brazos (IK); cuelgan por fuera del frijol
    const arms = {};
    for (const side of ['L', 'R']) {
      const s = side === 'L' ? -1 : 1; const a = (st.arms && st.arms[side]) || { mode: 'rest' };
      const sh = [shoulderC[0] + s * 0.16 + bodyShift, shoulderY - 0.05];
      let hand, bend = -s * 0.5, finger = false;
      const t = a.target ? toLocal(a.target) : null;
      switch (a.mode) {
        case 'point': {
          const dx = t[0] - sh[0], dy = t[1] - sh[1], d = Math.hypot(dx, dy) || 1, ext = lerp(0.2, 0.5, a.amt ?? 1);
          hand = [sh[0] + dx / d * ext, sh[1] + dy / d * ext]; finger = true; bend = s * 0.12; break;
        }
        case 'reach': hand = t; bend = s * 0.4; break;
        case 'akimbo': hand = [hip[0] + s * 0.2, hipY + 0.1]; bend = s * 1.6; break;
        case 'belly': hand = [hip[0] + s * 0.07, hipY + 0.2]; bend = -s * 0.9; break;
        case 'clip': hand = side === 'L' ? [shoulderC[0] - 0.02, hipY + 0.28] : [shoulderC[0] + 0.12, hipY + 0.2]; bend = -s * 0.9; break;
        case 'lap': hand = [hip[0] + s * 0.1 + dirX * 0.2, hipY + 0.06]; bend = -s * 0.5; break;
        case 'up': hand = [sh[0] + s * 0.2, sh[1] + 0.4]; bend = s * 0.5; break;
        case 'chin': hand = [shoulderC[0] + 0.03 + facing * 0.08, shoulderY + 0.12]; bend = -s * 1.2; break;
        case 'salute': {
          const k = a.amt ?? 1, rest = [sh[0] + s * 0.09, hipY - 0.02], brow = [shoulderC[0] + s * 0.13 + facing * 0.09, shoulderY + 0.36];
          hand = [lerp(rest[0], brow[0], k), lerp(rest[1], brow[1], k)]; bend = s * lerp(0.5, 2.0, k); break;
        }
        case 'aim': {
          const d = Math.abs(facing) > 0.1 ? Math.sign(facing) : 1;
          hand = side === 'R' ? [shoulderC[0] + d * 0.16, shoulderY - 0.02] : [shoulderC[0] + d * 0.42, shoulderY - 0.06]; bend = -d * 0.6; break;
        }
        case 'carry': hand = [sh[0] + s * 0.09, hipY + 0.02]; bend = -s * 0.2; break;
        case 'shrug': hand = [sh[0] + s * 0.27, hipY + 0.14]; bend = s * 0.9; break;
        case 'hold': hand = [shoulderC[0] + s * 0.08 + facing * 0.1, shoulderY - 0.17 + (a.lift || 0)]; bend = -s * 1.0; break;
        case 'row': { const k = Math.sin(a.ph || 0); hand = [shoulderC[0] + (st.sitDir || 1) * (0.25 + k * 0.15), shoulderY - 0.2 - k * 0.04]; bend = -s * 0.6; break; }
        default: hand = [sh[0] + s * 0.1 + Math.sin(ph) * 0.06 * walk * s, hipY - 0.04 + (a.lift || 0)];
      }
      const r = ik(sh, hand, 0.27, 0.26, bend);
      arms[side] = { sh, elbow: r.joint, hand: r.end, finger, mode: a.mode, s };
    }
    // brazos que cuelgan a los costados van detrás del torso; los que cruzan por delante, después
    const inFront = (A) => A.mode === 'hold' || A.mode !== 'rest' && A.mode !== 'carry' && A.mode !== undefined && Math.abs(A.hand[0] - shoulderC[0]) < 0.17 && A.hand[1] < shoulderY;
    const drawArm = (A) => { this.limb(A.sh, A.elbow, A.hand, 5.2 * u, armCol); this.hand(A, u); };
    for (const side of ['L', 'R']) if (!inFront(arms[side])) drawArm(arms[side]);
    // ---- torso: frijol (más ancho abajo), sombreado suave y contorno de grosor variable
    const tTop = shoulderY + 0.07, tBot = hipY - 0.06, tc = [cx((hip[0] + shoulderC[0]) / 2), cy((tTop + tBot) / 2)];
    const TB = { a: 0.4 * W * (S.stout ? 1.15 : 1), b: (tTop - tBot) / 2 * PPM, nTop: 2.2, nBot: 2.6, egg: 0.12, asym: 0.04 * facing, rot: Math.atan2(lean * 0.45, 0.45) * 0.8 };
    const tPts = blobPts(tc[0], tc[1], TB);
    this.inkRing(tPts, 5 * u, thickDir, TB.a);
    g.save(); pathPts(g, tPts); g.clip();
    g.fillStyle = mul(top, [0.64, 0.66, 0.74]); g.fillRect(0, 0, CW, CH);
    g.filter = `blur(${(0.18 * TB.a).toFixed(1)}px)`; pathPts(g, tPts.map(([x, y]) => [x + lightSide * 0.55 * TB.a, y - 0.15 * TB.a])); g.fillStyle = top; g.fill(); g.filter = 'none';
    if (back > 0.3) { g.fillStyle = `rgba(40,25,70,${(back - 0.3) * 0.35})`; g.fillRect(0, 0, CW, CH); }
    // borde de luz del lado en sombra
    g.globalAlpha = 0.45; g.strokeStyle = mix(top, '#ffffff', 0.45); g.lineWidth = 3 * u; pathPts(g, tPts.map(([x, y]) => [x - lightSide * 0.4 * u, y])); g.stroke(); g.globalAlpha = 1;
    const mid = cx(shoulderC[0] + facing * 0.09) - CW / 2, X = (dx) => CW / 2 + mid + dx * PPM, Y = cy;
    const seam = INK + '66';
    if (!S.gown) {
      // cuello de camisa en V, corbata, solapas finas y hasta 3 botones (≤5 detalles, como la referencia)
      g.fillStyle = S.shirt; g.beginPath(); g.moveTo(X(-0.075), Y(shoulderY + 0.06)); g.lineTo(X(0.075), Y(shoulderY + 0.06)); g.lineTo(X(0), Y(shoulderY - 0.2)); g.fill();
      if (S.tie) {
        g.fillStyle = S.tie; g.strokeStyle = INK; g.lineWidth = 1.8 * u;
        g.beginPath(); g.moveTo(X(-0.018), Y(shoulderY + 0.0)); g.lineTo(X(0.018), Y(shoulderY + 0.0)); g.lineTo(X(0.028), Y(shoulderY - 0.15)); g.lineTo(X(0), Y(shoulderY - 0.19)); g.lineTo(X(-0.028), Y(shoulderY - 0.15)); g.closePath(); g.fill(); g.stroke();
      }
      g.strokeStyle = seam; g.lineWidth = 1.8 * u;
      g.beginPath(); g.moveTo(X(-0.085), Y(shoulderY + 0.05)); g.lineTo(X(-0.008), Y(shoulderY - 0.22)); g.moveTo(X(0.085), Y(shoulderY + 0.05)); g.lineTo(X(0.008), Y(shoulderY - 0.22)); g.stroke();
      g.fillStyle = S.button || mix(top, INK, 0.6);
      for (let k = 0; k < 3; k++) { g.beginPath(); g.arc(X(0.006), Y(shoulderY - 0.27 - k * 0.07), 2.4 * u, 0, 7); g.fill(); }
      if (S.belt) { g.fillStyle = S.belt; g.fillRect(0, Y(hipY + 0.1), CW, 0.045 * PPM); g.fillStyle = '#d9b44a'; g.fillRect(X(-0.022), Y(hipY + 0.1), 0.044 * PPM, 0.045 * PPM); }
      if (S.ribbons) { const cols = ['#b22', '#22a', '#da3', '#383']; cols.forEach((c, k) => { g.fillStyle = c; g.fillRect(X(-0.13 + (k % 2) * 0.035), Y(shoulderY - 0.1 - Math.floor(k / 2) * 0.022), 0.03 * PPM, 0.018 * PPM); }); }
      if (S.apron) { // mandil de trabajo con tirantes
        g.fillStyle = S.apron; g.beginPath(); g.moveTo(X(-0.13), Y(shoulderY - 0.16)); g.lineTo(X(0.13), Y(shoulderY - 0.16)); g.lineTo(X(0.17), Y(hipY - 0.1)); g.lineTo(X(-0.17), Y(hipY - 0.1)); g.closePath(); g.fill();
        g.strokeStyle = INK + '88'; g.lineWidth = 1.8 * u; g.stroke(); g.strokeStyle = S.apron; g.lineWidth = 3 * u; g.beginPath(); g.moveTo(X(-0.1), Y(shoulderY - 0.16)); g.lineTo(X(-0.07), Y(shoulderY + 0.06)); g.moveTo(X(0.1), Y(shoulderY - 0.16)); g.lineTo(X(0.07), Y(shoulderY + 0.06)); g.stroke();
        g.strokeStyle = INK + '66'; g.lineWidth = 1.6 * u; g.strokeRect(X(-0.06), Y(hipY + 0.12), 0.12 * PPM, 0.07 * PPM);
      }
      if (S.sash) { // banda diagonal (tricolor si es un arreglo de colores)
        const cs = Array.isArray(S.sash) ? S.sash : [S.sash]; const bw = 0.075 / cs.length;
        cs.forEach((c, k) => { g.strokeStyle = c; g.lineWidth = bw * PPM + 1; g.lineCap = 'butt'; const o = (k - (cs.length - 1) / 2) * bw; g.beginPath(); g.moveTo(X(-0.24 + o), Y(shoulderY + 0.03 + o)); g.lineTo(X(0.24 + o), Y(hipY + 0.05 + o)); g.stroke(); });
        g.lineCap = 'round';
      }
    } else {
      g.strokeStyle = seam; g.lineWidth = 1.6 * u;
      for (let k = -1; k <= 1; k += 2) { g.beginPath(); g.moveTo(X(k * 0.07), Y(shoulderY + 0.04)); g.lineTo(X(k * 0.09), Y(hipY - 0.04)); g.stroke(); }
      g.fillStyle = '#fff'; g.beginPath(); g.moveTo(X(-0.07), Y(shoulderY + 0.06)); g.lineTo(X(0.07), Y(shoulderY + 0.06)); g.lineTo(X(0), Y(shoulderY - 0.1)); g.fill();
    }
    g.restore();
    if (S.epaulettes) for (const s of [-1, 1]) { // charreteras doradas con flecos
      const ex = cx(shoulderC[0] + s * 0.16 + bodyShift), ey2 = cy(shoulderY + 0.03);
      g.strokeStyle = INK; g.lineWidth = 1.6 * u; g.fillStyle = mul(S.epaulettes, [0.8, 0.75, 0.6]);
      for (let k = -3; k <= 3; k++) { g.fillRect(ex + k * 2.6 * u - 0.8 * u, ey2, 1.6 * u, 9 * u); }
      g.fillStyle = S.epaulettes; g.beginPath(); g.ellipse(ex, ey2, 11 * u, 5 * u, s * 0.15, 0, 7); g.fill(); g.stroke();
    }
    if (S.cape) { const ey = cy(shoulderY + 0.02), c0 = cx(shoulderC[0] + bodyShift); g.fillStyle = '#f6f3ea'; g.strokeStyle = INK; g.lineWidth = 3.5 * u; g.beginPath(); g.ellipse(c0, ey, 0.3 * PPM, 0.07 * PPM, 0, 0, 7); g.fill(); g.stroke(); g.fillStyle = INK; for (let k = -4; k <= 4; k++) g.fillRect(c0 + k * 0.06 * PPM - 1.5 * u, ey + ((k & 1) ? -1 : 1) * 0.025 * PPM, 3 * u, 6 * u); }
    for (const side of ['L', 'R']) if (inFront(arms[side])) drawArm(arms[side]);
    // ---- portapapeles
    if (st.clipboard) {
      const H = arms.L.hand; g.save(); g.translate(cx(H[0] + 0.06), cy(H[1] + 0.05)); g.rotate(-0.25);
      g.fillStyle = '#9a7246'; g.strokeStyle = INK; g.lineWidth = 4; g.fillRect(-40, -55, 80, 110); g.strokeRect(-40, -55, 80, 110);
      g.fillStyle = '#f4efe2'; g.fillRect(-32, -45, 64, 92); g.fillStyle = '#c03a2b';
      for (let k = 0; k < 9; k++) g.fillRect(-26 + (k * 37) % 52, -36 + (k * 23) % 76, 5, 5);
      g.fillStyle = '#777'; g.fillRect(-14, -60, 28, 12); g.restore();
      this.hand(arms.L, u);
    }
    // ---- fusil (banda de madera + caño, finos) y bidón
    if (st.rifle) {
      const d = Math.abs(facing) > 0.1 ? Math.sign(facing) : 1; let a0, a1; const R = arms.R.hand;
      if (st.rifle === 'aim') { a0 = [R[0] - d * 0.18, R[1] + 0.02]; a1 = [R[0] + d * 0.95, R[1] - 0.04]; }
      else if (st.rifle === 'port') { a0 = [R[0] + 0.05, R[1] - 0.12]; a1 = [R[0] - 0.35, R[1] + 0.75]; }
      else { a0 = [R[0] + 0.02, R[1] - 0.15]; a1 = [R[0] + 0.08, R[1] + 0.85]; }
      const seg = (p0, p1, w, col) => { g.strokeStyle = INK; g.lineWidth = w + 3 * u; g.beginPath(); g.moveTo(cx(p0[0]), cy(p0[1])); g.lineTo(cx(p1[0]), cy(p1[1])); g.stroke(); g.strokeStyle = col; g.lineWidth = w; g.stroke(); };
      g.lineCap = 'round'; seg(a0, lerpP(a0, a1, 0.62), 6 * u, '#7a4b2a'); seg(lerpP(a0, a1, 0.58), a1, 2.6 * u, '#8d949c');
      if (st.rifle === 'aim') { this.hand(arms.L, u); this.hand(arms.R, u); } else this.hand(arms.R, u);
    }
    if (st.carry === 'can') {
      const R = arms.R.hand; g.save(); g.translate(cx(R[0]), cy(R[1] - 0.17)); g.fillStyle = '#c8322b'; g.strokeStyle = INK; g.lineWidth = 4;
      g.beginPath(); g.roundRect(-0.11 * PPM, -0.15 * PPM, 0.22 * PPM, 0.3 * PPM, 8); g.fill(); g.stroke();
      g.strokeStyle = 'rgba(255,255,255,0.35)'; g.lineWidth = 4; g.beginPath(); g.moveTo(-0.07 * PPM, -0.1 * PPM); g.lineTo(0.07 * PPM, 0.1 * PPM); g.moveTo(0.07 * PPM, -0.1 * PPM); g.lineTo(-0.07 * PPM, 0.1 * PPM); g.stroke();
      g.restore(); this.hand(arms.R, u);
    }
    // ---- cabeza
    this.head(st, facing, lightSide, back, shoulderC, shoulderY, thickDir);
  }

  // contorno grueso-fino: copia del mismo contorno, más grande y corrida hacia el lado de sombra, en tinta
  inkRing(pts, w0, dir, R) {
    const g = this.ctx; let mx = 0, my = 0; for (const [x, y] of pts) { mx += x / pts.length; my += y / pts.length; }
    const out = pts.map(([x, y]) => { const dx = x - mx, dy = y - my, d = Math.hypot(dx, dy) || 1; const cosA = (dx * dir[0] + dy * dir[1]) / d / Math.hypot(dir[0], dir[1]); const h = 0.5 * w0 * (1 + 0.5 * cosA); return [x + dx / d * h, y + dy / d * h]; });
    g.fillStyle = INK; pathPts(g, out); g.fill();
  }

  // brazo o pierna: un solo trazo curvo que pasa por la articulación
  limb(a, b, c, w, color, sharp = false) {
    const g = this.ctx; const A = [cx(a[0]), cy(a[1])], B = [cx(b[0]), cy(b[1])], C = [cx(c[0]), cy(c[1])];
    g.beginPath(); g.moveTo(A[0], A[1]);
    if (sharp) { g.lineTo(B[0], B[1]); g.lineTo(C[0], C[1]); }
    else g.quadraticCurveTo(2 * B[0] - (A[0] + C[0]) / 2, 2 * B[1] - (A[1] + C[1]) / 2, C[0], C[1]);
    g.strokeStyle = color; g.lineWidth = w; g.stroke();
  }

  // mano = punto de tinta; si señala, un dedo corto
  hand(A, u) {
    const g = this.ctx; const [x, y] = [cx(A.hand[0]), cy(A.hand[1])];
    if (A.finger) {
      const dx = A.hand[0] - A.elbow[0], dy = A.hand[1] - A.elbow[1], d = Math.hypot(dx, dy) || 1;
      g.strokeStyle = INK; g.lineWidth = 4.5 * u; g.beginPath(); g.moveTo(x, y); g.lineTo(x + dx / d * 16 * u, y - dy / d * 16 * u); g.stroke();
    }
    g.fillStyle = INK; g.beginPath(); g.arc(x, y, 5.5 * u, 0, 7); g.fill();
  }

  head(st, facing, lightSide, back, shoulderC, shoulderY, thickDir) {
    const S = this.spec, g = this.ctx, R = S.headR * PPM, W = 2 * R, u = W / 100;
    const shake = st.shake || 0; const tilt = (st.tilt || 0) + shake * 0.12 + this.hb.rot;
    const hx = cx(shoulderC[0] + facing * 0.02 + shake * 0.035), hy = cy(shoulderY + S.headR * 0.84 + (st.nod || 0) * -0.02);
    const fs = Math.abs(facing) > 0.15 ? Math.sign(facing) : this.hb.side;
    const HB = { a: R, b: R * this.hb.ratio, nTop: this.hb.nTop, nBot: this.hb.nBot, egg: this.hb.egg, asym: (0.06 + 0.04 * Math.abs(facing)) * fs, rot: 0 };
    g.save(); g.translate(hx, hy); g.rotate(tilt);
    const pts = blobPts(0, 0, HB);
    if (S.hairStyle === 'wig') for (const k of [-1, 1]) for (let j = 0; j < 2; j++) { g.fillStyle = S.hair; g.strokeStyle = INK; g.lineWidth = 3 * u; g.beginPath(); g.ellipse(k * R * 1.0, -R * 0.2 + j * R * 0.38, R * 0.22, R * 0.17, 0, 0, 7); g.fill(); g.stroke(); }
    if (S.hairStyle === 'pigtails') for (const k of [-1, 1]) { // coletas con moño
      g.fillStyle = S.hair; g.strokeStyle = INK; g.lineWidth = 3.5 * u; g.beginPath(); g.ellipse(k * R * 1.12, R * 0.05, R * 0.24, R * 0.42, k * -0.35, 0, 7); g.fill(); g.stroke();
      g.fillStyle = S.bow || '#e2453c'; g.beginPath(); g.ellipse(k * R * 1.0, -R * 0.42, R * 0.17, R * 0.1, k * 0.5, 0, 7); g.fill(); g.stroke();
    }
    this.inkRing(pts, 5 * u, thickDir, R);
    // cara clara con medialuna de sombra suave del lado opuesto a la luz
    const white = lum(S.skin) > 0.85;
    g.save(); pathPts(g, pts); g.clip();
    g.fillStyle = mul(S.skin, white ? [0.9, 0.88, 0.95] : [0.95, 0.84, 0.82]); g.fillRect(-2 * R, -2 * R, 4 * R, 4 * R);
    g.filter = `blur(${(0.09 * R).toFixed(1)}px)`;
    pathPts(g, pts.map(([x, y]) => [x + lightSide * 0.3 * R * (1 - back * 0.4), y - 0.12 * R])); g.fillStyle = S.skin; g.fill(); g.filter = 'none';
    // pelo: casquete que sigue la coronilla
    const fx = facing * 0.3 * R;
    if (S.hairStyle === 'buzz') { // rapado: casquete corto pegado al cráneo
      g.fillStyle = S.hair; g.beginPath(); g.moveTo(-R * 1.1, -R * 0.25); g.lineTo(-R * 1.1, -R * 1.2); g.lineTo(R * 1.1, -R * 1.2); g.lineTo(R * 1.1, -R * 0.25);
      g.quadraticCurveTo(R * 0.9, -R * 0.62, fx * 0.4, -R * 0.66); g.quadraticCurveTo(-R * 0.9, -R * 0.62, -R * 1.1, -R * 0.25); g.fill();
    } else if (S.hairStyle === 'wig') { // peluca empolvada con rulos a los costados
      g.fillStyle = S.hair; g.beginPath(); g.moveTo(-R * 1.1, -R * 0.2); g.lineTo(-R * 1.1, -R * 1.2); g.lineTo(R * 1.1, -R * 1.2); g.lineTo(R * 1.1, -R * 0.2);
      g.quadraticCurveTo(R * 0.8, -R * 0.55, fx * 0.3, -R * 0.6); g.quadraticCurveTo(-R * 0.8, -R * 0.55, -R * 1.1, -R * 0.2); g.fill();
    } else if (S.hairStyle === 'bald') {
      g.fillStyle = S.hair; for (const k of [-1, 1]) { g.beginPath(); g.ellipse(k * R * 0.9 + fx * 0.15, -R * 0.12, R * 0.17, R * 0.32, k * 0.2, 0, 7); g.fill(); }
    } else if (S.hairStyle !== 'none' && S.hairStyle !== 'pigtails' && S.hairStyle !== 'buzz' && S.hairStyle !== 'wig' && !S.cap && !S.hat) {
      g.fillStyle = S.hair; g.beginPath();
      g.moveTo(-R * 1.1, -R * 0.1); g.lineTo(-R * 1.1, -R * 1.2); g.lineTo(R * 1.1, -R * 1.2); g.lineTo(R * 1.1, -R * 0.1);
      g.quadraticCurveTo(R * 0.85, -R * 0.42, fx + R * 0.35, -R * 0.5); g.quadraticCurveTo(fx + R * 0.05, -R * 0.36, fx - R * 0.2, -R * 0.52);
      g.quadraticCurveTo(-R * 0.8, -R * 0.45, -R * 1.1, -R * 0.1); g.fill();
      g.strokeStyle = INK + '88'; g.lineWidth = 1.4 * u; g.beginPath(); g.moveTo(fx + R * 0.1, -R * 0.85); g.quadraticCurveTo(fx + R * 0.35, -R * 0.7, fx + R * 0.45, -R * 0.52); g.stroke();
    } else if (S.hairStyle === 'pigtails') {
      g.fillStyle = S.hair; g.beginPath(); g.moveTo(-R * 1.1, -R * 0.15); g.lineTo(-R * 1.1, -R * 1.2); g.lineTo(R * 1.1, -R * 1.2); g.lineTo(R * 1.1, -R * 0.15);
      g.quadraticCurveTo(R * 0.7, -R * 0.55, fx, -R * 0.62); g.quadraticCurveTo(-R * 0.7, -R * 0.55, -R * 1.1, -R * 0.15); g.fill();
    } else if (S.hat && S.hairStyle !== 'none' && S.hairStyle !== 'bald' && S.hairStyle !== 'buzz' && S.hairStyle !== 'wig') { // patillas bajo el sombrero
      g.fillStyle = S.hair; for (const k of [-1, 1]) { g.beginPath(); g.ellipse(k * R * 0.92, -R * 0.3, R * 0.14, R * 0.26, 0, 0, 7); g.fill(); }
    }
    g.restore();
    const brim = !!(S.cap || S.hat);
    // ---- sombreros (asientan bajo: tapan el 25–40 % de arriba de la cabeza)
    this.hat(S, R, u, fx);
    // ---- rasgos (u = 1 % del ancho de la cabeza)
    const E = st.expr || {}; const blink = st.blink || 0;
    const wide = E.wide || 0, shock = wide > 0.45, happy = (E.happy || 0) > 0.5, smile = E.smile || 0;
    const exo = (shock ? 12 : 13) * u * (1 - Math.abs(facing) * 0.2), ey = 0, lw = 3.8 * u;
    const look = clamp(facing * 1.5, -1, 1);
    for (const s of [-1, 1]) {
      const x = fx + s * exo, lx = x + look * 2.5 * u;
      g.strokeStyle = INK; g.fillStyle = INK; g.lineWidth = lw;
      if (blink > 0.6) { g.beginPath(); g.moveTo(x - 8.5 * u, ey); g.lineTo(x + 8.5 * u, ey); g.stroke(); }
      else if (happy) { g.beginPath(); g.ellipse(x, ey + 3 * u, 8 * u, 6 * u, 0, Math.PI * 1.1, Math.PI * 1.9); g.stroke(); }
      else if (shock) {
        const r = (9 + 3 * wide) * u; g.fillStyle = '#ffffff'; g.lineWidth = 2.6 * u; g.beginPath(); g.arc(x, ey, r, 0, 7); g.fill(); g.stroke();
        g.fillStyle = INK; g.beginPath(); g.arc(lx - s * 1.2 * u, ey + 1.2 * u, 3 * u, 0, 7); g.fill();
      } else if (smile > 0.3 || (E.browUp || 0) > 0.4 || wide > 0.15) { // ojos punto (ovalados verticales)
        const k = 1 + wide * 0.4; g.beginPath(); g.ellipse(lx, ey, 3.8 * u * k, 5.5 * u * k * (1 - blink * 0.8), 0, 0, 7); g.fill();
      } else { // párpado caído: línea + medio disco (mirada seca, la de la referencia)
        g.beginPath(); g.ellipse(lx, ey - u, 7 * u, 6 * u * (1 - blink * 0.8), 0, 0, Math.PI); g.fill();
        g.beginPath(); g.moveTo(x - 9 * u, ey - u); g.lineTo(x + 9 * u, ey - u); g.stroke();
      }
      if (S.glasses) { g.strokeStyle = '#2b2b2b'; g.lineWidth = 2 * u; g.beginPath(); g.arc(x, ey, 11 * u, 0, 7); g.stroke(); }
      // cejas afinadas (gruesas adentro, finas afuera); una un poco más alta = escéptico
      const by = ey - (brim ? 17 : 20) * u - (E.browUp || 0) * 5 * u;
      const fr = E.brow || 0, up = E.browUp || 0;
      const dI = 3 * fr - 3 * up, dO = -2 * fr + 2 * up - (s === fs ? this.hb.skept : 0);
      if (shock) { g.strokeStyle = INK; g.lineWidth = 4 * u; g.beginPath(); g.ellipse(x, by - 5 * u, 9 * u, 3 * u, 0, Math.PI * 1.1, Math.PI * 1.9); g.stroke(); }
      else taper(g, [x - s * 8.5 * u, by + dI * u], [x + s * 8.5 * u, by + dO * u], 5 * u, 2.5 * u);
    }
    if (S.glasses) { g.strokeStyle = '#2b2b2b'; g.lineWidth = 2 * u; g.beginPath(); g.moveTo(fx - exo + 11 * u, ey); g.lineTo(fx + exo - 11 * u, ey); g.stroke(); }
    // ---- boca
    const mx = fx * 1.05 + facing * 4 * u, my = 20 * u; const open = clamp(Math.max(E.open || 0, st.talk || 0), 0, 1);
    if (S.beard) { // barba tupida que enmarca la boca
      g.fillStyle = S.beard; g.strokeStyle = INK; g.lineWidth = 3 * u; g.beginPath();
      g.moveTo(-R * 0.9 + fx * 0.3, -R * 0.05); g.quadraticCurveTo(-R * 0.95 + fx * 0.3, R * 0.75, fx * 0.6, R * 1.12); g.quadraticCurveTo(R * 0.95 + fx * 0.3, R * 0.75, R * 0.9 + fx * 0.3, -R * 0.05);
      g.quadraticCurveTo(R * 0.6 + fx * 0.3, R * 0.25, mx + 13 * u, my - 6 * u); g.quadraticCurveTo(mx, my - 11 * u, mx - 13 * u, my - 6 * u); g.quadraticCurveTo(-R * 0.6 + fx * 0.3, R * 0.25, -R * 0.9 + fx * 0.3, -R * 0.05); g.closePath(); g.fill(); g.stroke();
      g.strokeStyle = INK + '55'; g.lineWidth = 1.4 * u; for (const k of [-0.4, 0, 0.4]) { g.beginPath(); g.moveTo(fx * 0.5 + k * R, R * 0.55); g.lineTo(fx * 0.5 + k * R * 0.8, R * 0.85); g.stroke(); }
      g.fillStyle = '#f7e9e0'; g.beginPath(); g.ellipse(mx, my, 10 * u, 5 * u, 0, 0, 7); g.fill();
    }
    if (S.mustache) for (const s of [-1, 1]) taper(g, [mx + s * 1 * u, my - 8 * u], [mx + s * 11 * u, my - 5.5 * u], 5 * u, 1.8 * u, '#4a3426');
    g.strokeStyle = INK; g.lineWidth = 4 * u;
    if (open > 0.08) {
      if (shock) { g.fillStyle = '#5a1e28'; g.lineWidth = 3.2 * u; g.beginPath(); g.ellipse(mx, my + 2 * u, (6 + 3 * open) * u, (6 + 6 * open) * u, 0, 0, 7); g.fill(); g.stroke(); }
      else { // boca en "D" con dientes y lengua
        const rx = (10 + 6 * smile + 2 * open) * u, ry = (3 + 9 * open) * u, y0 = my - u;
        g.fillStyle = '#5a1e28'; g.beginPath(); g.ellipse(mx, y0, rx, ry, 0, 0, Math.PI); g.closePath(); g.fill();
        g.save(); g.clip(); g.fillStyle = '#ffffff'; g.fillRect(mx - rx, y0, 2 * rx, 2.6 * u);
        if (open > 0.45) { g.fillStyle = '#e86e78'; g.beginPath(); g.ellipse(mx + 2 * u, y0 + ry * 0.85, rx * 0.4, ry * 0.35, 0, 0, 7); g.fill(); }
        g.restore(); g.lineWidth = 3 * u; g.beginPath(); g.ellipse(mx, y0, rx, ry, 0, 0, Math.PI); g.closePath(); g.stroke();
      }
    } else if (smile > 0.2) { g.beginPath(); g.ellipse(mx, my - 3 * u, (7 + 4 * smile) * u, (3 + 2 * smile) * u, 0, 0.3, Math.PI - 0.3); g.stroke(); }
    else if ((E.brow || 0) > 0.3) { g.beginPath(); g.ellipse(mx, my + 3 * u, 6.5 * u, 3.5 * u, 0, Math.PI * 1.15, Math.PI * 1.85); g.stroke(); }
    else { const sm = E.smirk || 0; g.beginPath(); g.moveTo(mx - 5.5 * u, my); g.lineTo(mx + (5.5 + sm * 2) * u, my - (0.8 + sm * 3) * u); g.stroke(); }
    // gotas de sudor
    if ((E.sweat || 0) > 0.05) { const k = E.sweat; g.fillStyle = '#9fd4ff'; g.strokeStyle = INK; g.lineWidth = 2 * u;
      for (const [sx, sy, sz] of [[1.0, -0.3, 1], [-0.95, -0.1, 0.75]]) { const x = sx * R + fx * 0.3, y = sy * R + (1 - k) * -10, r = 6 * u * sz * k; g.beginPath(); g.moveTo(x, y - r * 2); g.quadraticCurveTo(x + r * 1.1, y - r * 0.2, x, y + r); g.quadraticCurveTo(x - r * 1.1, y - r * 0.2, x, y - r * 2); g.fill(); g.stroke(); } }
    g.restore();
  }

  hat(S, R, u, fx) {
    const g = this.ctx; const lw = 4.2 * u; g.strokeStyle = INK; g.lineWidth = lw; g.lineJoin = 'round';
    const base = -R * 0.55; // borde inferior del sombrero, con leve curva que sigue el cráneo
    const crown = (w, h, col, flare = 0) => { g.fillStyle = col; g.beginPath(); g.moveTo(-w, base); g.quadraticCurveTo(0, base + 4 * u, w, base); g.lineTo(w * (1 + flare) * 0.92, base - h); g.quadraticCurveTo(0, base - h - 6 * u, -w * (1 + flare) * 0.92, base - h); g.closePath(); g.fill(); g.stroke(); };
    if (S.cap) {
      crown(R * 0.98, R * 0.62, S.capColor || '#4f4a2e', 0.08);
      g.fillStyle = '#2a2518'; g.beginPath(); g.moveTo(-R * 0.98, base); g.quadraticCurveTo(0, base + 4 * u, R * 0.98, base); g.lineTo(R * 0.97, base - R * 0.18); g.quadraticCurveTo(0, base - R * 0.14, -R * 0.97, base - R * 0.18); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = '#16120c'; g.beginPath(); g.ellipse(fx * 0.7, base + 2 * u, R * 0.68, R * 0.14, 0, 0, Math.PI); g.fill(); g.stroke();
      g.fillStyle = '#d6ad3a'; g.beginPath(); g.arc(fx * 0.5, base - R * 0.4, 4.5 * u, 0, 7); g.fill(); g.stroke();
    } else if (S.hat === 'sailor') {
      g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(-R * 0.78, base - 2 * u); g.quadraticCurveTo(fx * 0.25, -R * 1.42, R * 0.78, base - 2 * u); g.closePath(); g.fill(); g.stroke();
      g.beginPath(); g.ellipse(fx * 0.2, base - 2 * u, R * 0.9, R * 0.15, 0, 0, 7); g.fill(); g.stroke();
    } else if (S.hat === 'kepi') {
      g.fillStyle = S.capColor || '#38465e'; g.beginPath(); g.moveTo(-R * 0.96, base); g.quadraticCurveTo(0, base + 4 * u, R * 0.96, base); g.lineTo(R * 0.72, -R * 1.25); g.lineTo(-R * 0.62, -R * 1.2); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = '#b8262a'; g.fillRect(-R * 0.9, base - R * 0.2, R * 1.8, R * 0.12);
      g.fillStyle = '#16120c'; g.beginPath(); g.ellipse(fx * 0.7, base + 2 * u, R * 0.68, R * 0.14, 0, 0, Math.PI); g.fill(); g.stroke();
    } else if (S.hat === 'campaign') {
      g.fillStyle = S.capColor || '#a88a55'; crown(R * 0.72, R * 0.72, S.capColor || '#a88a55');
      g.beginPath(); g.ellipse(fx * 0.15, base, R * 1.45, R * 0.2, 0, 0, 7); g.fill(); g.stroke();
      g.fillStyle = '#4a3a22'; g.fillRect(-R * 0.7, base - R * 0.2, R * 1.4, R * 0.09);
      g.strokeStyle = INK; g.beginPath(); g.moveTo(-R * 0.15, base - R * 0.75); g.lineTo(0, base - R * 0.55); g.lineTo(R * 0.15, base - R * 0.75); g.stroke();
    } else if (S.hat === 'visor') { // visera verde translúcida de telegrafista
      g.fillStyle = '#1f1a16'; g.beginPath(); g.moveTo(-R * 1.02, -R * 0.62); g.quadraticCurveTo(0, -R * 0.52, R * 1.02, -R * 0.62); g.lineTo(R * 1.0, -R * 0.5); g.quadraticCurveTo(0, -R * 0.4, -R * 1.0, -R * 0.5); g.closePath(); g.fill();
      g.fillStyle = 'rgba(46,160,95,0.78)'; g.beginPath(); g.moveTo(-R * 0.98, -R * 0.52); g.quadraticCurveTo(fx * 0.4, -R * 0.38, R * 0.98, -R * 0.52); g.lineTo(R * 0.86 + fx * 0.3, -R * 0.18); g.quadraticCurveTo(fx * 0.5, -R * 0.02, -R * 0.86 + fx * 0.3, -R * 0.18); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = 'rgba(255,255,255,0.22)'; g.beginPath(); g.ellipse(fx * 0.4 - R * 0.3, -R * 0.38, R * 0.22, R * 0.045, -0.1, 0, 7); g.fill();
    } else if (S.hat === 'top') { // sombrero de copa
      g.fillStyle = S.capColor || '#1e1b22'; g.beginPath(); g.moveTo(-R * 0.66, base - 2 * u); g.lineTo(-R * 0.72, -R * 1.75); g.quadraticCurveTo(0, -R * 1.82, R * 0.72, -R * 1.75); g.lineTo(R * 0.66, base - 2 * u); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = '#7a2a2a'; g.fillRect(-R * 0.66, base - R * 0.26, R * 1.32, R * 0.13);
      g.fillStyle = S.capColor || '#1e1b22'; g.beginPath(); g.ellipse(fx * 0.15, base, R * 1.12, R * 0.16, 0, 0, 7); g.fill(); g.stroke();
    } else if (S.hat === 'crown') { // corona dorada de cinco puntas con joyas
      const gold = '#f2c14a'; g.fillStyle = gold; g.beginPath(); g.moveTo(-R * 0.8, base); g.quadraticCurveTo(0, base + 4 * u, R * 0.8, base);
      const pts = 5; for (let i = pts; i >= 0; i--) { const x = -R * 0.85 + (i / pts) * R * 1.7; g.lineTo(x, base - R * (i % 1 === 0 ? 0.75 : 0.4)); if (i > 0) g.lineTo(x - R * 0.17, base - R * 0.38); }
      g.closePath(); g.fill(); g.stroke(); g.fillStyle = mul(gold, [0.8, 0.7, 0.5]); g.fillRect(-R * 0.8, base - R * 0.2, R * 1.6, R * 0.12);
      for (let i = 0; i <= 5; i++) { g.fillStyle = INK; g.beginPath(); g.arc(-R * 0.85 + (i / 5) * R * 1.7, base - R * 0.78, 4.4 * u, 0, 7); g.fill(); g.fillStyle = i % 2 ? '#3a7bd5' : '#e2453c'; g.beginPath(); g.arc(-R * 0.85 + (i / 5) * R * 1.7, base - R * 0.78, 3 * u, 0, 7); g.fill(); }
      g.fillStyle = '#e2453c'; g.beginPath(); g.arc(fx * 0.3, base - R * 0.14, 6 * u, 0, 7); g.fill(); g.stroke();
    } else if (S.hat === 'bicorne') { // bicornio negro con escarapela
      g.fillStyle = S.capColor || '#1e1b22'; g.beginPath(); g.moveTo(-R * 1.35, base + 2 * u); g.quadraticCurveTo(-R * 0.5, base - R * 1.1, 0, base - R * 0.95); g.quadraticCurveTo(R * 0.5, base - R * 1.1, R * 1.35, base + 2 * u); g.quadraticCurveTo(0, base - R * 0.1, -R * 1.35, base + 2 * u); g.closePath(); g.fill(); g.stroke();
      g.strokeStyle = S.trim || '#e3b341'; g.lineWidth = 2.5 * u; g.beginPath(); g.moveTo(-R * 1.25, base); g.quadraticCurveTo(-R * 0.5, base - R * 1.0, 0, base - R * 0.86); g.quadraticCurveTo(R * 0.5, base - R * 1.0, R * 1.25, base); g.stroke(); g.strokeStyle = INK;
      for (const [rr, c] of [[0.2, '#2a4ea8'], [0.13, '#f4f1e8'], [0.07, '#c8323b']]) { g.fillStyle = S.cockade === 'red' ? '#c8323b' : c; g.beginPath(); g.arc(fx * 0.3, base - R * 0.45, R * rr, 0, 7); g.fill(); }
    } else if (S.hat === 'tricorne') { // tricornio (casacas rojas)
      g.fillStyle = S.capColor || '#1e1b22'; g.beginPath(); g.moveTo(-R * 1.15, base - R * 0.05); g.lineTo(-R * 0.6, base - R * 0.75); g.quadraticCurveTo(0, base - R * 0.55, R * 0.6, base - R * 0.75); g.lineTo(R * 1.15, base - R * 0.05); g.quadraticCurveTo(0, base + R * 0.2, -R * 1.15, base - R * 0.05); g.closePath(); g.fill(); g.stroke();
      g.strokeStyle = S.trim || '#f4f1e8'; g.lineWidth = 2.5 * u; g.beginPath(); g.moveTo(-R * 1.05, base - R * 0.07); g.quadraticCurveTo(0, base + R * 0.12, R * 1.05, base - R * 0.07); g.stroke(); g.strokeStyle = INK;
    } else if (S.hat === 'phrygian') { // gorro frigio rojo de la revolución, con la punta caída hacia adelante
      const d = fx >= 0 ? 1 : -1; g.fillStyle = S.capColor || '#c8323b'; g.beginPath(); g.moveTo(-R * 0.95 * d, base); g.quadraticCurveTo(0, base + 4 * u, R * 0.95 * d, base);
      g.quadraticCurveTo(R * 1.05 * d, base - R * 0.55, R * 1.25 * d, base - R * 0.35); g.quadraticCurveTo(R * 1.1 * d, base - R * 1.1, -R * 0.1 * d, base - R * 1.02); g.quadraticCurveTo(-R * 0.85 * d, base - R * 0.85, -R * 0.95 * d, base); g.closePath(); g.fill(); g.stroke();
      for (const [rr, c] of [[0.17, '#2a4ea8'], [0.11, '#f4f1e8'], [0.055, '#c8323b']]) { g.fillStyle = c; g.beginPath(); g.arc(-R * 0.55 * d, base - R * 0.3, R * rr, 0, 7); g.fill(); }
    } else if (S.hat === 'straw') {
      g.fillStyle = S.capColor || '#d9c27a'; crown(R * 0.68, R * 0.62, S.capColor || '#d9c27a');
      g.beginPath(); g.ellipse(fx * 0.15, base, R * 1.55, R * 0.22, 0, 0, 7); g.fill(); g.stroke();
      g.fillStyle = '#7a3a22'; g.fillRect(-R * 0.67, base - R * 0.2, R * 1.34, R * 0.11);
    }
  }
}

// ---------- utilidades de dibujo ----------
const hex = (c) => { const n = parseInt(c.slice(1, 7), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
const toHex = (r, g, b) => '#' + [r, g, b].map((v) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0')).join('');
function mix(a, b, t) { const A = hex(a), B = hex(b); return toHex(A[0] * (1 - t) + B[0] * t, A[1] * (1 - t) + B[1] * t, A[2] * (1 - t) + B[2] * t); }
function mul(c, m) { const A = hex(c); return toHex(A[0] * m[0], A[1] * m[1], A[2] * m[2]); }
function lum(c) { const A = hex(c); return (0.2126 * A[0] + 0.7152 * A[1] + 0.0722 * A[2]) / 255; }
const lerpP = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t)];
// superelipse "frijol": exponente de coronilla y de mandíbula separados, ahusado (egg), un lado más lleno (asym)
function blobPts(x0, y0, B, n = 72) {
  const pts = [];
  for (let i = 0; i < n; i++) {
    const t = (i / n) * Math.PI * 2, c = Math.cos(t), s = Math.sin(t), e = 2 / (s < 0 ? B.nTop : B.nBot);
    let X = Math.sign(c) * Math.abs(c) ** e; const Y = Math.sign(s) * Math.abs(s) ** e;
    X *= (1 + B.egg * Y) * (1 + B.asym * Math.sign(X));
    const x = B.a * X, y = B.b * Y;
    pts.push([x0 + x * Math.cos(B.rot) - y * Math.sin(B.rot), y0 + x * Math.sin(B.rot) + y * Math.cos(B.rot)]);
  }
  return pts;
}
function pathPts(g, pts) { g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); }
// trazo afinado: grueso en a, fino en b (cejas, bigote)
function taper(g, a, b, wa, wb, col = INK) {
  const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, nx = -dy / l, ny = dx / l;
  g.fillStyle = col; g.beginPath();
  g.moveTo(a[0] + nx * wa / 2, a[1] + ny * wa / 2); g.lineTo(b[0] + nx * wb / 2, b[1] + ny * wb / 2); g.lineTo(b[0] - nx * wb / 2, b[1] - ny * wb / 2); g.lineTo(a[0] - nx * wa / 2, a[1] - ny * wa / 2); g.closePath(); g.fill();
  g.beginPath(); g.arc(a[0], a[1], wa / 2, 0, 7); g.fill(); g.beginPath(); g.arc(b[0], b[1], wb / 2, 0, 7); g.fill();
}
