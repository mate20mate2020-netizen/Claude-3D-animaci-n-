// Personajes 2D dibujados de nuevo en cada frame sobre un "billboard" dentro del mundo 3D.
// Un esqueleto simple (cadera, hombros, codos, rodillas, manos, pies) se resuelve con IK de dos huesos
// y luego se pinta en 2D con contorno grueso y sombreado "cel" que sigue al sol de la escena.
import * as THREE from 'three';
import { clamp, lerp } from './util.js';

const CW = 640, CH = 1024, PPM = 400;              // lienzo y píxeles por metro
const PW = CW / PPM, PH = CH / PPM, FOOT = 40;      // tamaño del plano en metros, margen bajo los pies
const INK = '#1d1a24';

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
    this.group = new THREE.Group(); this.group.add(this.mesh, this.shadow, this.blob);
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

  draw(st, facing, lightSide, back, toLocal) {
    const S = this.spec, g = this.ctx; g.clearRect(0, 0, CW, CH);
    g.lineJoin = 'round'; g.lineCap = 'round';
    const sit = st.sit || 0; const bounce = st.bounce || 0;
    const walk = st.walking || 0, ph = st.walkPhase || 0;
    const bob = Math.abs(Math.sin(ph)) * 0.025 * walk + bounce;
    const hipY = lerp(0.72, 0.5, sit) + bob - (st.crouch || 0) * 0.1;
    const lean = (st.lean || 0) + facing * 0.03;
    const shoulderY = hipY + 0.45; const hip = [lean * 0.2, hipY];
    const shoulderC = [hip[0] + lean * 0.45, shoulderY];
    const bodyShift = facing * 0.025;
    // ---- piernas
    const dirX = Math.abs(facing) > 0.15 ? Math.sign(facing) : (st.sitDir || 1);
    const legs = [];
    for (const s of [-1, 1]) {
      const hj = [hip[0] + s * 0.085, hipY];
      let foot;
      if (sit > 0.5) foot = [hj[0] + dirX * 0.36 + s * 0.02, 0.12 + (s > 0 ? 0.0 : 0.01)];
      else {
        const p = ph + (s > 0 ? 0 : Math.PI);
        const swing = Math.sin(p) * 0.16 * walk;
        foot = [hj[0] + s * 0.02 + swing * (Math.abs(facing) > 0.2 ? Math.sign(facing) : 0.35 * s), 0.03 + Math.max(0, Math.cos(p)) * 0.07 * walk];
      }
      const bendSign = (sit > 0.5 ? dirX : (Math.abs(facing) > 0.2 ? Math.sign(facing) : s)) > 0 ? 1 : -1;
      let r = ik(hj, foot, 0.37, 0.36, sit > 0.5 ? -bendSign * 1 : bendSign * 0.15);
      if (sit > 0.5) r = { joint: [hj[0] + dirX * 0.36, hipY + 0.01], end: foot };
      legs.push({ s, hip: hj, knee: r.joint, foot: r.end });
    }
    for (const L of legs) this.limb(L.hip, L.knee, L.foot, 0.085, S.gown ? S.gown : S.pants, S.bandage && L.s > 0 ? 'bandage' : (S.bandage === 'both' ? 'bandage' : null));
    for (const L of legs) { // zapatos
      g.fillStyle = S.shoes; g.strokeStyle = INK; g.lineWidth = 5;
      const fx = cx(L.foot[0] + dirX * 0.03 * (sit > 0.5 ? 1 : Math.abs(facing))), fy = cy(L.foot[1]) - 4;
      g.beginPath(); g.ellipse(fx, fy, 0.085 * PPM, 0.045 * PPM, 0, 0, 7); g.fill(); g.stroke();
    }
    // ---- brazos (calculados antes para decidir capas)
    const arms = {};
    for (const side of ['L', 'R']) {
      const s = side === 'L' ? -1 : 1; const a = (st.arms && st.arms[side]) || { mode: 'rest' };
      const sh = [shoulderC[0] + s * 0.19 + bodyShift, shoulderY - 0.04];
      let hand, bend = -s * 0.5, finger = false;
      const t = a.target ? toLocal(a.target) : null;
      switch (a.mode) {
        case 'point': {
          const dx = t[0] - sh[0], dy = t[1] - sh[1], d = Math.hypot(dx, dy) || 1, ext = lerp(0.2, 0.5, a.amt ?? 1);
          hand = [sh[0] + dx / d * ext, sh[1] + dy / d * ext]; finger = true; bend = s * 0.12; break;
        }
        case 'reach': hand = t; bend = s * 0.4; break;
        case 'akimbo': hand = [hip[0] + s * 0.21, hipY + 0.1]; bend = s * 1.6; break;
        case 'belly': hand = [hip[0] + s * 0.07, hipY + 0.2]; bend = -s * 0.9; break;
        case 'clip': hand = side === 'L' ? [shoulderC[0] - 0.02, hipY + 0.28] : [shoulderC[0] + 0.12, hipY + 0.2]; bend = -s * 0.9; break;
        case 'lap': hand = [hip[0] + s * 0.1 + dirX * 0.2, hipY + 0.06]; bend = -s * 0.5; break;
        case 'up': hand = [sh[0] + s * 0.18, sh[1] + 0.38]; bend = s * 0.5; break;
        case 'chin': hand = [shoulderC[0] + 0.03 + facing * 0.08, shoulderY + 0.12]; bend = -s * 1.2; break;
        case 'salute': { // mano a la frente (amt 0..1)
          const k = a.amt ?? 1, rest = [sh[0] + s * 0.06, hipY - 0.02], brow = [shoulderC[0] + s * 0.13 + facing * 0.09, shoulderY + 0.36];
          hand = [lerp(rest[0], brow[0], k), lerp(rest[1], brow[1], k)]; bend = s * lerp(0.5, 2.0, k); break;
        }
        case 'aim': { // apuntando el fusil hacia donde mira
          const d = Math.abs(facing) > 0.1 ? Math.sign(facing) : 1;
          hand = side === 'R' ? [shoulderC[0] + d * 0.16, shoulderY - 0.02] : [shoulderC[0] + d * 0.42, shoulderY - 0.06]; bend = -d * 0.6; break;
        }
        case 'carry': hand = [sh[0] + s * 0.07, hipY + 0.02]; bend = -s * 0.2; break;
        case 'row': { const k = Math.sin(a.ph || 0); hand = [shoulderC[0] + (st.sitDir || 1) * (0.25 + k * 0.15), shoulderY - 0.2 - k * 0.04]; bend = -s * 0.6; break; }
        default: hand = [sh[0] + s * 0.06 + Math.sin(ph) * 0.06 * walk * s, hipY - 0.02 + (a.lift || 0)];
      }
      const r = ik(sh, hand, 0.27, 0.26, bend);
      arms[side] = { sh, elbow: r.joint, hand: r.end, finger, mode: a.mode, s };
    }
    // ---- torso (forma de frijol) con ropa envuelta alrededor de un cilindro invisible
    const tw = 0.21, hw = 0.19;
    g.beginPath();
    g.moveTo(cx(shoulderC[0] - tw), cy(shoulderY));
    g.quadraticCurveTo(cx(shoulderC[0]), cy(shoulderY + 0.07), cx(shoulderC[0] + tw), cy(shoulderY));
    g.quadraticCurveTo(cx(shoulderC[0] + tw + 0.04), cy(lerp(hipY, shoulderY, 0.5)), cx(hip[0] + hw), cy(hipY - 0.04));
    g.quadraticCurveTo(cx(hip[0]), cy(hipY - 0.09), cx(hip[0] - hw), cy(hipY - 0.04));
    g.quadraticCurveTo(cx(shoulderC[0] - tw - 0.04), cy(lerp(hipY, shoulderY, 0.5)), cx(shoulderC[0] - tw), cy(shoulderY));
    g.closePath();
    g.save(); g.clip();
    const top = S.gown || S.jacket;
    g.fillStyle = top; g.fillRect(0, 0, CW, CH);
    // sombreado del lado opuesto a la luz y brillo en el borde iluminado
    const gl = g.createLinearGradient(cx(shoulderC[0] - tw), 0, cx(shoulderC[0] + tw), 0);
    const dark = `rgba(40,25,70,${0.28 + back * 0.15})`, clear = 'rgba(40,25,70,0)';
    if (lightSide > 0) { gl.addColorStop(0, dark); gl.addColorStop(0.55, clear); gl.addColorStop(0.92, 'rgba(255,235,190,0)'); gl.addColorStop(1, 'rgba(255,235,190,0.35)'); }
    else { gl.addColorStop(0, 'rgba(255,235,190,0.35)'); gl.addColorStop(0.08, 'rgba(255,235,190,0)'); gl.addColorStop(0.45, clear); gl.addColorStop(1, dark); }
    g.fillStyle = gl; g.fillRect(0, 0, CW, CH);
    const mid = shoulderC[0] + facing * 0.11;
    if (!S.gown) {
      // camisa en V, corbata, solapas y botones desplazados por el giro
      g.fillStyle = S.shirt; g.beginPath(); g.moveTo(cx(mid - 0.07), cy(shoulderY + 0.02)); g.lineTo(cx(mid + 0.07), cy(shoulderY + 0.02)); g.lineTo(cx(mid), cy(shoulderY - 0.2)); g.fill();
      g.fillStyle = S.tie; g.strokeStyle = INK; g.lineWidth = 3;
      g.beginPath(); g.moveTo(cx(mid - 0.02), cy(shoulderY - 0.01)); g.lineTo(cx(mid + 0.02), cy(shoulderY - 0.01)); g.lineTo(cx(mid + 0.03), cy(shoulderY - 0.17)); g.lineTo(cx(mid), cy(shoulderY - 0.21)); g.lineTo(cx(mid - 0.03), cy(shoulderY - 0.17)); g.closePath(); g.fill(); g.stroke();
      g.strokeStyle = 'rgba(0,0,0,0.35)'; g.lineWidth = 4;
      g.beginPath(); g.moveTo(cx(mid - 0.08), cy(shoulderY + 0.01)); g.lineTo(cx(mid - 0.01), cy(shoulderY - 0.23)); g.moveTo(cx(mid + 0.08), cy(shoulderY + 0.01)); g.lineTo(cx(mid + 0.01), cy(shoulderY - 0.23)); g.stroke();
      g.fillStyle = S.button || '#2a241c';
      for (let k = 0; k < 3; k++) { g.beginPath(); g.arc(cx(mid + 0.012), cy(shoulderY - 0.27 - k * 0.07), 5, 0, 7); g.fill(); }
      if (S.belt) { g.fillStyle = S.belt; g.fillRect(0, cy(hipY + 0.1), CW, 0.05 * PPM); g.fillStyle = '#c9a43a'; g.fillRect(cx(mid - 0.025), cy(hipY + 0.1), 0.05 * PPM, 0.05 * PPM); }
      if (S.ribbons) { const cols = ['#b22', '#22a', '#da3', '#383']; cols.forEach((c, k) => { g.fillStyle = c; g.fillRect(cx(mid - 0.14 + (k % 2) * 0.04), cy(shoulderY - 0.1 - Math.floor(k / 2) * 0.025), 0.035 * PPM, 0.02 * PPM); }); }
      // pliegues
      g.strokeStyle = 'rgba(0,0,0,0.18)'; g.lineWidth = 3;
      g.beginPath(); g.moveTo(cx(mid - 0.12), cy(hipY + 0.12)); g.quadraticCurveTo(cx(mid - 0.08), cy(hipY + 0.06), cx(mid - 0.13), cy(hipY + 0.02)); g.stroke();
    } else {
      g.strokeStyle = 'rgba(80,100,120,0.35)'; g.lineWidth = 5;
      for (let k = -2; k <= 2; k++) { g.beginPath(); g.moveTo(cx(mid + k * 0.08), cy(shoulderY + 0.05)); g.lineTo(cx(mid + k * 0.08), cy(hipY - 0.1)); g.stroke(); }
      g.fillStyle = '#fff'; g.beginPath(); g.moveTo(cx(mid - 0.07), cy(shoulderY + 0.02)); g.lineTo(cx(mid + 0.07), cy(shoulderY + 0.02)); g.lineTo(cx(mid), cy(shoulderY - 0.1)); g.fill();
    }
    g.restore();
    g.strokeStyle = INK; g.lineWidth = 6; g.stroke();
    // ---- brazos delante del torso
    for (const side of ['L', 'R']) {
      const A = arms[side];
      this.limb(A.sh, A.elbow, A.hand, 0.075, S.gown || S.jacket, null);
      this.hand(A, facing);
    }
    // ---- portapapeles de Wald
    if (st.clipboard) {
      const H = arms.L.hand; g.save(); g.translate(cx(H[0] + 0.06), cy(H[1] + 0.05)); g.rotate(-0.25);
      g.fillStyle = '#9a7246'; g.strokeStyle = INK; g.lineWidth = 5; g.fillRect(-40, -55, 80, 110); g.strokeRect(-40, -55, 80, 110);
      g.fillStyle = '#f4efe2'; g.fillRect(-32, -45, 64, 92); g.fillStyle = '#c03a2b';
      for (let k = 0; k < 9; k++) g.fillRect(-26 + (k * 37) % 52, -36 + (k * 23) % 76, 5, 5);
      g.fillStyle = '#777'; g.fillRect(-14, -60, 28, 12); g.restore();
      this.hand(arms.L, facing);
    }
    // ---- accesorios: fusil y bidón de gasolina
    if (st.rifle) {
      const d = Math.abs(facing) > 0.1 ? Math.sign(facing) : 1; let a0, a1;
      if (st.rifle === 'aim') { const R = arms.R.hand; a0 = [R[0] - d * 0.18, R[1] + 0.02]; a1 = [R[0] + d * 0.95, R[1] - 0.04]; }
      else if (st.rifle === 'port') { const R = arms.R.hand; a0 = [R[0] + 0.05, R[1] - 0.12]; a1 = [R[0] - 0.35, R[1] + 0.75]; }
      else { const R = arms.R.hand; a0 = [R[0] + 0.02, R[1] - 0.15]; a1 = [R[0] + 0.08, R[1] + 0.85]; }
      g.lineCap = 'round'; g.strokeStyle = INK; g.lineWidth = 22; g.beginPath(); g.moveTo(cx(a0[0]), cy(a0[1])); g.lineTo(cx(a1[0]), cy(a1[1])); g.stroke();
      g.strokeStyle = '#7a4b25'; g.lineWidth = 12; g.beginPath(); g.moveTo(cx(a0[0]), cy(a0[1])); g.lineTo(cx(lerp(a0[0], a1[0], 0.6)), cy(lerp(a0[1], a1[1], 0.6))); g.stroke();
      g.strokeStyle = '#4a4a50'; g.lineWidth = 7; g.beginPath(); g.moveTo(cx(lerp(a0[0], a1[0], 0.55)), cy(lerp(a0[1], a1[1], 0.55))); g.lineTo(cx(a1[0]), cy(a1[1])); g.stroke();
      if (st.rifle === 'aim') { this.hand(arms.L, facing); this.hand(arms.R, facing); }
      else this.hand(arms.R, facing);
    }
    if (st.carry === 'can') {
      const R = arms.R.hand; g.save(); g.translate(cx(R[0]), cy(R[1] - 0.17)); g.fillStyle = '#c8322b'; g.strokeStyle = INK; g.lineWidth = 5;
      g.beginPath(); g.roundRect(-0.11 * PPM, -0.15 * PPM, 0.22 * PPM, 0.3 * PPM, 8); g.fill(); g.stroke();
      g.strokeStyle = 'rgba(255,255,255,0.35)'; g.lineWidth = 4; g.beginPath(); g.moveTo(-0.07 * PPM, -0.1 * PPM); g.lineTo(0.07 * PPM, 0.1 * PPM); g.moveTo(0.07 * PPM, -0.1 * PPM); g.lineTo(-0.07 * PPM, 0.1 * PPM); g.stroke();
      g.restore(); this.hand(arms.R, facing);
    }
    // ---- cabeza
    this.head(st, facing, lightSide, back, shoulderC, shoulderY);
  }

  limb(a, b, c, w, color, pattern) {
    const g = this.ctx;
    const path = () => { g.beginPath(); g.moveTo(cx(a[0]), cy(a[1])); g.lineTo(cx(b[0]), cy(b[1])); g.lineTo(cx(c[0]), cy(c[1])); };
    path(); g.strokeStyle = INK; g.lineWidth = w * PPM + 10; g.stroke();
    path(); g.strokeStyle = color; g.lineWidth = w * PPM; g.stroke();
    if (pattern === 'bandage') {
      // vendaje sobre la canilla
      g.beginPath(); g.moveTo(cx(b[0]), cy(b[1])); g.lineTo(cx(c[0]), cy(c[1])); g.strokeStyle = '#f7f5ef'; g.lineWidth = w * PPM + 4; g.stroke();
      g.strokeStyle = 'rgba(120,110,100,0.6)'; g.lineWidth = 3;
      for (let k = 0.15; k < 0.95; k += 0.15) {
        const x = lerp(b[0], c[0], k), y = lerp(b[1], c[1], k);
        g.beginPath(); g.moveTo(cx(x) - 18, cy(y) - 6); g.lineTo(cx(x) + 18, cy(y) + 6); g.stroke();
      }
      g.fillStyle = 'rgba(190,40,40,0.75)'; g.beginPath(); g.arc(cx(lerp(b[0], c[0], 0.45)), cy(lerp(b[1], c[1], 0.45)), 7, 0, 7); g.fill();
    }
  }

  hand(A, facing) {
    const g = this.ctx; const [x, y] = [cx(A.hand[0]), cy(A.hand[1])];
    g.fillStyle = '#ffffff'; g.strokeStyle = INK; g.lineWidth = 5;
    if (A.finger) {
      const dx = A.hand[0] - A.elbow[0], dy = A.hand[1] - A.elbow[1], d = Math.hypot(dx, dy) || 1;
      g.beginPath(); g.moveTo(x, y); g.lineTo(x + dx / d * 34, y - dy / d * 34); g.lineWidth = 15; g.strokeStyle = INK; g.stroke();
      g.lineWidth = 8; g.strokeStyle = '#fff'; g.stroke();
    }
    g.lineWidth = 5; g.strokeStyle = INK; g.beginPath(); g.arc(x, y, 0.045 * PPM, 0, 7); g.fill(); g.stroke();
  }

  head(st, facing, lightSide, back, shoulderC, shoulderY) {
    const S = this.spec, g = this.ctx, R = S.headR * PPM;
    const shake = st.shake || 0; const tilt = (st.tilt || 0) + shake * 0.12;
    const hx = cx(shoulderC[0] + facing * 0.02 + shake * 0.035), hy = cy(shoulderY + S.headR * 0.88 + (st.nod || 0) * -0.02);
    g.save(); g.translate(hx, hy); g.rotate(tilt);
    // cara blanca con sombreado cel según la luz
    g.beginPath(); g.arc(0, 0, R, 0, 7); g.save(); g.clip();
    g.fillStyle = S.shade; g.fillRect(-R, -R, 2 * R, 2 * R);
    const lit = 1 - back * 0.25;
    g.fillStyle = S.skin; g.beginPath(); g.arc(lightSide * R * (0.28 - 0.18 * (1 - lit)), -R * 0.05, R * (1.02 + 0.08 * lit), 0, 7); g.fill();
    g.strokeStyle = 'rgba(255,226,170,0.9)'; g.lineWidth = 6; g.beginPath();
    g.arc(0, 0, R - 5, lightSide > 0 ? -1.1 : Math.PI + 0.2, lightSide > 0 ? -0.2 : Math.PI + 1.1); g.stroke();
    // pelo
    const fx = facing * R * 0.38;
    if (S.hairStyle === 'bald') { // calvo con mechones a los lados
      g.fillStyle = S.hair; for (const k of [-1, 1]) { g.beginPath(); g.ellipse(k * R * 0.88 + fx * 0.2, -R * 0.1, R * 0.2, R * 0.38, k * 0.2, 0, 7); g.fill(); }
    } else if (S.hairStyle !== 'none' && !S.cap) {
      g.fillStyle = S.hair; g.beginPath();
      g.moveTo(-R, -R * 0.05); g.quadraticCurveTo(-R * 0.95, -R * 1.1, fx + R * 0.1, -R * 1.02); g.quadraticCurveTo(R * 1.05, -R * 0.95, R, -R * 0.05);
      g.quadraticCurveTo(R * 0.8, -R * 0.55, fx + R * 0.25, -R * 0.62); g.quadraticCurveTo(fx - R * 0.15, -R * 0.35, fx - R * 0.45, -R * 0.62);
      g.quadraticCurveTo(-R * 0.85, -R * 0.5, -R, -R * 0.05); g.fill();
      g.strokeStyle = 'rgba(255,255,255,0.25)'; g.lineWidth = 4; g.beginPath(); g.moveTo(fx + R * 0.15, -R * 0.95); g.quadraticCurveTo(fx + R * 0.45, -R * 0.85, R * 0.7, -R * 0.6); g.stroke();
    }
    g.restore();
    g.strokeStyle = INK; g.lineWidth = 7; g.beginPath(); g.arc(0, 0, R, 0, 7); g.stroke();
    // rasgos
    const E = st.expr || {}; const blink = st.blink || 0;
    const ex = R * 0.32 * (1 - Math.abs(facing) * 0.25), ey = -R * 0.08;
    for (const s of [-1, 1]) {
      const x = fx + s * ex;
      if (E.happy > 0.5) { g.strokeStyle = INK; g.lineWidth = 7; g.beginPath(); g.arc(x, ey + 6, 11, Math.PI + 0.3, -0.3); g.stroke(); }
      else { g.fillStyle = INK; g.beginPath(); g.ellipse(x, ey, 9, Math.max(1.5, 13 * (1 - blink) * (1 + (E.wide || 0) * 0.4)), 0, 0, 7); g.fill(); }
      // cejas
      const k = (E.brow || 0) * 9, by = ey - 30 - (E.browUp || 0) * 10;
      g.strokeStyle = INK; g.lineWidth = 7; g.beginPath();
      g.moveTo(x - s * 15, by + k); g.lineTo(x + s * 15, by - k);
      g.stroke();
      if (S.glasses) { g.strokeStyle = '#2b2b2b'; g.lineWidth = 4.5; g.beginPath(); g.arc(x, ey, 21, 0, 7); g.stroke(); }
    }
    if (S.glasses) { g.beginPath(); g.moveTo(fx - ex + 21, ey); g.lineTo(fx + ex - 21, ey); g.stroke(); }
    // boca
    const my = R * 0.42, mx = fx * 1.1; const open = clamp(Math.max(E.open || 0, st.talk || 0), 0, 1); const smile = E.smile || 0;
    if (S.mustache) { g.fillStyle = S.hair; g.beginPath(); g.ellipse(mx, my - 15, 22, 7, 0, 0, 7); g.fill(); }
    g.strokeStyle = INK; g.lineWidth = 6;
    if (open > 0.08) {
      g.fillStyle = '#5a1f25'; g.beginPath(); g.ellipse(mx, my + 2, 15 + smile * 7, 3 + open * 17, 0, 0, 7); g.fill(); g.stroke();
      if (open > 0.4) { g.fillStyle = '#e46a6a'; g.beginPath(); g.ellipse(mx, my + 2 + open * 10, 8, 4, 0, 0, 7); g.fill(); }
    } else {
      g.beginPath(); g.moveTo(mx - 15, my - smile * 3); g.quadraticCurveTo(mx, my + smile * 12, mx + 15 + (E.smirk || 0) * 6, my - smile * 3 - (E.smirk || 0) * 8); g.stroke();
    }
    // gorra militar
    if (S.cap) {
      g.fillStyle = S.capColor || '#4f4a2e'; g.strokeStyle = INK; g.lineWidth = 6;
      g.beginPath(); g.ellipse(fx * 0.3, -R * 0.92, R * 1.1, R * 0.34, 0, 0, 7); g.fill(); g.stroke();
      g.fillStyle = '#2a2518'; g.fillRect(-R * 0.92, -R * 0.82, R * 1.84, R * 0.22); g.strokeRect(-R * 0.92, -R * 0.82, R * 1.84, R * 0.22);
      g.fillStyle = '#16120c'; g.beginPath(); g.ellipse(fx * 0.6, -R * 0.56, R * 0.75, R * 0.16, 0, 0, Math.PI); g.fill(); g.stroke();
      g.fillStyle = '#d6ad3a'; g.beginPath(); g.arc(fx * 0.45, -R * 0.9, 10, 0, 7); g.fill(); g.stroke();
    }
    if (S.hat === 'sailor') { // gorro blanco de marinero
      g.fillStyle = '#ffffff'; g.strokeStyle = INK; g.lineWidth = 6;
      g.beginPath(); g.moveTo(-R * 0.62 + fx * 0.2, -R * 0.72); g.quadraticCurveTo(fx * 0.25, -R * 1.45, R * 0.62 + fx * 0.2, -R * 0.72); g.closePath(); g.fill(); g.stroke();
      g.beginPath(); g.ellipse(fx * 0.2, -R * 0.72, R * 0.8, R * 0.17, 0, 0, 7); g.fill(); g.stroke();
    } else if (S.hat === 'kepi') { // quepí federal
      g.fillStyle = S.capColor || '#38465e'; g.strokeStyle = INK; g.lineWidth = 6;
      g.beginPath(); g.moveTo(-R * 0.78, -R * 0.62); g.lineTo(-R * 0.66, -R * 1.28); g.lineTo(R * 0.66, -R * 1.28); g.lineTo(R * 0.78, -R * 0.62); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = '#b8262a'; g.fillRect(-R * 0.75, -R * 0.82, R * 1.5, R * 0.14);
      g.fillStyle = '#16120c'; g.beginPath(); g.ellipse(fx * 0.6, -R * 0.6, R * 0.7, R * 0.15, 0, 0, Math.PI); g.fill(); g.stroke();
    } else if (S.hat === 'campaign') { // sombrero de campaña de los marines
      g.fillStyle = S.capColor || '#a88a55'; g.strokeStyle = INK; g.lineWidth = 6;
      g.beginPath(); g.ellipse(fx * 0.15, -R * 0.72, R * 1.45, R * 0.22, 0, 0, 7); g.fill(); g.stroke();
      g.beginPath(); g.moveTo(-R * 0.7, -R * 0.74); g.lineTo(-R * 0.25, -R * 1.42); g.lineTo(0, -R * 1.25); g.lineTo(R * 0.25, -R * 1.42); g.lineTo(R * 0.7, -R * 0.74); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = '#4a3a22'; g.fillRect(-R * 0.7, -R * 0.86, R * 1.4, R * 0.1);
    }
    else if (S.hat === 'visor') { // visera verde translúcida de telegrafista, con cinta
      g.fillStyle = '#1f1a16'; g.fillRect(-R * 0.98, -R * 0.66, R * 1.96, R * 0.12);
      g.fillStyle = 'rgba(46,150,90,0.82)'; g.strokeStyle = INK; g.lineWidth = 6;
      g.beginPath(); g.moveTo(-R * 0.95, -R * 0.58); g.quadraticCurveTo(fx * 0.4, -R * 0.2, R * 0.95, -R * 0.58); g.lineTo(R * 0.8 + fx * 0.3, -R * 0.12); g.quadraticCurveTo(fx * 0.5, R * 0.08, -R * 0.8 + fx * 0.3, -R * 0.12); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = 'rgba(255,255,255,0.25)'; g.beginPath(); g.ellipse(fx * 0.4 - R * 0.3, -R * 0.36, R * 0.25, R * 0.06, -0.15, 0, 7); g.fill();
    } else if (S.hat === 'straw') { // sombrero de palma
      g.fillStyle = S.capColor || '#d9c27a'; g.strokeStyle = INK; g.lineWidth = 6;
      g.beginPath(); g.ellipse(fx * 0.15, -R * 0.7, R * 1.55, R * 0.24, 0, 0, 7); g.fill(); g.stroke();
      g.beginPath(); g.moveTo(-R * 0.62, -R * 0.74); g.quadraticCurveTo(-R * 0.6, -R * 1.4, 0, -R * 1.38); g.quadraticCurveTo(R * 0.6, -R * 1.4, R * 0.62, -R * 0.74); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = '#7a3a22'; g.fillRect(-R * 0.62, -R * 0.9, R * 1.24, R * 0.13);
    }
    // gotas de sudor por miedo
    if ((E.sweat || 0) > 0.05) { const k = E.sweat; g.fillStyle = 'rgba(150,210,255,0.95)'; g.strokeStyle = INK; g.lineWidth = 4;
      for (const [sx, sy, sz] of [[0.95, -0.35, 1], [-0.9, -0.15, 0.75]]) { const x = sx * R + fx * 0.3, y = sy * R + (1 - k) * -10, r = 13 * sz * k; g.beginPath(); g.moveTo(x, y - r * 2); g.quadraticCurveTo(x + r * 1.1, y - r * 0.2, x, y + r); g.quadraticCurveTo(x - r * 1.1, y - r * 0.2, x, y - r * 2); g.fill(); g.stroke(); } }
    // mejillas al reír
    if ((E.happy || 0) > 0.5) { g.fillStyle = 'rgba(240,120,120,0.35)'; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(fx + s * ex * 1.25, ey + 34, 14, 8, 0, 0, 7); g.fill(); } }
    g.restore();
  }
}
