// Utilidades deterministas (nada de Math.random en tiempo de render)
export function rng(seed = 1) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
export const smoother = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
export const ramp = (t, a, b) => smooth((t - a) / (b - a));

// Interpola una lista de claves {t, ...valores} con suavizado entre claves
export function keyed(keys, t, fields, ease = smoother) {
  if (t <= keys[0].t) return pick(keys[0], fields);
  if (t >= keys[keys.length - 1].t) return pick(keys[keys.length - 1], fields);
  let i = 0;
  while (keys[i + 1].t < t) i++;
  const a = keys[i], b = keys[i + 1];
  const u = ease((t - a.t) / (b.t - a.t));
  const out = {};
  for (const f of fields) {
    const va = a[f] ?? 0, vb = b[f] ?? 0;
    out[f] = Array.isArray(va) ? va.map((x, k) => lerp(x, vb[k], u)) : lerp(va, vb, u);
  }
  return out;
}
function pick(k, fields) { const o = {}; for (const f of fields) o[f] = k[f]; return o; }

export function hexLerp(c1, c2, t) {
  const a = parseInt(c1.slice(1), 16), b = parseInt(c2.slice(1), 16);
  const r = Math.round(lerp(a >> 16, b >> 16, t)), g = Math.round(lerp((a >> 8) & 255, (b >> 8) & 255, t)),
    bl = Math.round(lerp(a & 255, b & 255, t));
  return '#' + ((1 << 24) + (r << 16) + (g << 8) + bl).toString(16).slice(1);
}

// Lienzo 2D con textura de ruido para materiales
export function noiseCanvas(w, h, base, spots, seed = 3, amount = 0.12) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('2d');
  g.fillStyle = base; g.fillRect(0, 0, w, h);
  const r = rng(seed);
  for (let i = 0; i < spots; i++) {
    const x = r() * w, y = r() * h, s = 1 + r() * 4;
    g.fillStyle = r() < 0.5 ? `rgba(0,0,0,${r() * amount})` : `rgba(255,255,255,${r() * amount})`;
    g.fillRect(x, y, s, s);
  }
  return c;
}
