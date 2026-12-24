"""Montaje de "Pacu contra el Rojo": cuadros de impacto (colores locos, negativo, blanco), congelados, silueta roja final y sonidos hechos por código.
Uso: python3 armar_pelea_roja.py <carpeta de coreo_pelea.py> <assets/sfx> <salida.mp4>"""
import glob, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.io import wavfile
from scipy.signal import resample_poly, butter, sosfilt
base, sfx, out = sys.argv[1:4]
FPS, SR, W, H = 24, 48000, 1080, 1920
# efecto y congelado por (tramo, cuadro): (efecto, veces que se repite)
FX = {("a", 14): (None, 2), ("a", 15): (["loco", "tinta", "tinta", "loco"], 4), ("a", 16): ("blanco", 1), ("a", 17): (None, 5), ("b", 5): ("blanco", 1), ("b", 6): ("loco", 1), ("b", 7): ("rojo", 1), ("b", 8): ("rojo", 1), ("b", 9): ("rojo", 1), ("b", 10): ("rojo", 1), ("b", 11): ("rojo", 1),
      ("b", 12): ("loco", 2), ("b", 13): (None, 3), ("c", 9): ("blanco", 1), ("d", 44): ("loco", 1), ("d", 45): ("blanco", 2), ("e", 2): ("neg", 1), ("e", 9): ("loco", 1), ("e", 16): ("neg", 1), ("e", 23): ("loco", 1), ("e", 30): ("neg", 1), ("e", 38): (["geo", "geo", "tinta", "loco"], 4),
      ("e", 47): ("claro1", 1), ("e", 48): ("claro2", 1), ("e", 49): ("blanco", 2), ("f", 8): ("neg", 1), ("f", 24): ("neg", 1), ("f", 25): (None, 3), ("f", 38): ("neg", 1), ("f", 39): (None, 2), ("f", 56): ("neg", 1), ("f", 57): (None, 3), ("f", 66): ("neg", 1), ("f", 70): ("neg", 1),
      ("g", 25): ("neg", 1), ("g", 36): ("blanco", 1), ("g", 37): ("silueta", 15), ("h", 0): ("loco", 1), ("h", 1): (None, 3),
      ("h", 98): (None, 3),
      ("h", 42): (["claro2", "blanco", "geo", "geo", "tinta", "tinta", "geo", "geo", "blanco"], 9)}
CENTRO = {"a": (0.62, 0.42), "e": (0.5, 0.36), "h": (0.70, 0.52)}                                   # dónde nace cada fogonazo
rng = np.random.default_rng(3)


def dibujo(im, e, k, c):
    """Cuadros de impacto dibujados: tinta negra sobre durazno, o líneas naranjas sobre oscuro."""
    w, h = 1080, 1920
    x0, y0 = c[0] * w, c[1] * h
    borde = im.convert("L").resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2)).filter(ImageFilter.FIND_EDGES)
    borde = borde.point(lambda v: 255 if v > 9 else 0).filter(ImageFilter.MaxFilter(5))
    if e == "tinta":
        o = Image.new("RGB", (w, h), (255, 214, 178) if k % 2 == 0 else (255, 244, 232)); d = ImageDraw.Draw(o); col = (16, 10, 14)
        for _ in range(95):
            a, r0, r1, g = rng.uniform(0, 6.283), rng.uniform(150, 420), rng.uniform(600, 2100), rng.uniform(4, 34)
            u = np.array([np.cos(a), np.sin(a)]); n = np.array([-u[1], u[0]]); q = np.array([x0, y0])
            d.polygon([tuple(q + u * r0), tuple(q + u * r1 + n * g), tuple(q + u * r1 - n * g)], fill=col)
        for _ in range(9):                                     # garabatos redondos
            R, f, pts = rng.uniform(120, 330), rng.uniform(0, 6.28), []
            for j in range(40):
                b = f + j * 0.17; m = R * (1 + 0.10 * np.sin(j * 1.3 + f)) + rng.normal(0, 5)
                pts.append((x0 + m * np.cos(b), y0 + m * np.sin(b)))
            d.line(pts, fill=col, width=int(rng.integers(5, 17)), joint="curve")
        for _ in range(60):                                    # gotas
            a, m, g = rng.uniform(0, 6.28), rng.uniform(150, 900), rng.uniform(3, 17)
            d.ellipse([x0 + m * np.cos(a) - g, y0 + m * np.sin(a) - g, x0 + m * np.cos(a) + g, y0 + m * np.sin(a) + g], fill=col)
        o.paste(col, (0, 0), borde)
        return o
    o = Image.new("RGB", (w, h), (10, 8, 20)); d = ImageDraw.Draw(o); na = (255, 138, 48) if k % 2 == 0 else (255, 205, 150)
    g = 26 if k % 2 == 0 else 12
    d.rectangle([0, y0 - g, w, y0 + g], fill=na); d.rectangle([x0 - g, 0, x0 + g, h], fill=na)
    for R in (190, 330, 560 + 60 * (k % 3)):
        d.ellipse([x0 - R, y0 - R, x0 + R, y0 + R], outline=na, width=10 if R > 200 else 24)
    for a in np.arange(8) * np.pi / 4 + 0.39 + rng.uniform(-0.1, 0.1):
        d.line([x0 + 220 * np.cos(a), y0 + 220 * np.sin(a), x0 + 2300 * np.cos(a), y0 + 2300 * np.sin(a)], fill=na, width=int(rng.integers(4, 14)))
    for R in (260, 430):
        d.rectangle([x0 - R, y0 - R, x0 + R, y0 + R], outline=(90, 230, 230), width=6)
    o.paste((90, 230, 230), (0, 0), borde)
    b = np.asarray(o.filter(ImageFilter.GaussianBlur(22))).astype(float) * 0.9 + np.asarray(o)     # brillo
    return Image.fromarray(np.clip(b, 0, 255).astype(np.uint8))


def ambiente(im, t, f):
    """Color por cuadro: se oscurece mientras carga, destello celeste al explotar, y corrimiento de color en los golpes."""
    a = np.asarray(im).astype(float) / 255
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    v = (((xx / a.shape[1] - 0.5) * 1.5) ** 2 + ((yy / a.shape[0] - 0.5) * 1.2) ** 2)[..., None]
    if t == "h" and 23 <= f < 42:
        u = min(1, (f - 22) / 12) * (0.75 if f in (31, 35) else 1)                                    # parpadea
        rosa = np.maximum(np.clip((a[..., :1] - a[..., 1:2]) * 2.2 - 0.25, 0, 1), a.min(2, keepdims=True) > 0.97) * (xx[..., None] > a.shape[1] * 0.42)     # lo rosa sigue prendido
        osc = a * np.array([0.10, 0.10, 0.34]) + np.array([0.0, 0.0, 0.03])
        a = a * (1 - u) + u * (osc * (1 - rosa) + a * rosa)
    if t == "h" and 42 <= f < 66:
        u = (1 - (f - 42) / 24) ** 1.6
        a = 1 - (1 - a) * (1 - u * np.array([0.55, 0.80, 0.88]))
        a = a * (1 - np.clip(v - 0.25, 0, 1) * u * 1.0)
    if t == "h" and f >= 66:
        a = a * np.array([1.03, 0.97, 0.93]) * (1 - np.clip(v - 0.3, 0, 1) * 0.45)
    golpes = {"a": (15, 23), "c": (9,), "d": (36, 44), "e": (2, 9, 16, 23, 30, 38), "b": (12,), "f": (8, 24, 38, 56, 66, 70), "g": (25,), "h": (0, 42, 68, 98)}.get(t, ())
    q = max([1 - (f - g) / 5 for g in golpes if 0 <= f - g < 5] + [0])
    if q > 0.55 and not (t == "h" and f < 46):                 # estirón desde el centro del golpe
        cx, cy = CENTRO.get(t, (0.55, 0.42)); w, h = im.size; b = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); suma = a.copy()
        for k in range(1, 6):
            z = 1 - 0.012 * k * q; x0, y0 = cx * w * (1 - z), cy * h * (1 - z)
            suma += np.asarray(b.resize((w, h), Image.BILINEAR, box=(x0, y0, x0 + w * z, y0 + h * z))).astype(float) / 255
        a = suma / 6
    luz = np.asarray(Image.fromarray((np.clip((a - 0.80) / 0.20, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))).astype(float) / 255
    a = 1 - (1 - np.clip(a, 0, 1)) * (1 - 0.16 * luz)                                                 # brillito suave
    a = np.clip(a + 0.10 * (a - 0.5) * (1 - abs(2 * a - 1)), 0, 1)                                    # un poco más de contraste
    if q:
        n = int(round(q * 9)); a = np.stack([np.roll(a[..., 0], n, 1), a[..., 1], np.roll(a[..., 2], -n, 1)], 2)
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def efecto(im, e, k):
    a = np.asarray(im).astype(float) / 255
    if e == "loco":
        a = (a > np.array([0.55, 0.50, 0.55])).astype(float)
        if k % 2: a = 1 - a
    elif e == "neg":
        g = a.mean(2, keepdims=True); a = np.repeat((g < 0.22).astype(float), 3, 2) if a.mean() < 0.3 else 1 - np.repeat(np.clip((g - 0.3) * 2.2, 0, 1), 3, 2)
    elif e == "rojo":
        g = a.mean(2, keepdims=True); a = np.concatenate([np.clip(g * 1.25, 0, 1), g ** 2 * 0.45, g ** 2 * 0.35], 2)
    elif e in ("blanco", "claro1", "claro2"):
        a = 1 - (1 - a) * dict(blanco=0.12, claro1=0.7, claro2=0.4)[e]
    elif e == "silueta":
        m = np.asarray(Image.fromarray(((a.max(2) > 0.05) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(float)[..., None] / 255
        b = np.asarray(im.convert("L").filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(1))).astype(float)[..., None] / 255
        rojo = np.array([0.62, 0.0, 0.02]) if k > 1 else np.array([1.0, 1.0, 1.0])
        a = rojo * (1 - m) + m * np.clip(b, 0, 1) * np.array([0.5, 0.0, 0.03])
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


tmp, i, cuando = tempfile.mkdtemp(), 0, {}
for t in "abcdefgh":
    for f, p in enumerate(sorted(glob.glob(f"{base}/{t}/f/*.png"))):
        e, n = FX.get((t, f), (None, 1))
        cuando[t, f] = i
        src = ambiente(Image.open(p).convert("RGB"), t, f)
        for k in range(n):
            x = e[k] if isinstance(e, list) else e
            im = (dibujo(src, x, k, CENTRO[t]) if x in ("tinta", "geo") else efecto(src, x, k)).resize((W, H), Image.LANCZOS)
            if n > 1:                                          # temblor y empujoncito de zoom en los congelados
                z = 1.05 + (0.012 * k if e == "silueta" else 0.02 * k); q = max(0.0, 1 - k / (14 if e == "silueta" else n)) * 26
                dx, dy = rng.uniform(-q, q, 2); w, h = W / z, H / z
                x, y = np.clip((W - w) / 2 + dx, 0, W - w), np.clip((H - h) / 2 + dy, 0, H - h)
                im = im.resize((W, H), Image.BICUBIC, box=(x, y, x + w, y + h))
            im.save(f"{tmp}/{i:04d}.jpg", quality=95); i += 1
fin = i
N = int(i / FPS * SR); mix = np.zeros(N + SR * 4)


def pon(x, t, f, g=1.0, d=0):
    j = max(0, int((cuando[t, f] + d) / FPS * SR)); mix[j:j + len(x)] += g * x[:len(mix) - j]
def wav(n):
    r, x = wavfile.read(f"{sfx}/{n}.wav"); x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x
    x = resample_poly(x, SR, r); return x / (abs(x).max() + 1e-9)
def T(d): return np.arange(int(d * SR)) / SR
def ruido(d, lo, hi, env):
    t = T(d); y = sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), rng.normal(0, 1, len(t))) * env(t / d); return y / (abs(y).max() + 1e-9)
def bum(d=0.9, f0=110, f1=32, k=5):
    t = T(d); return np.tanh(2.4 * np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t * 14)) / SR)) * np.exp(-t * k)
def fiu(d=0.16, lo=700, hi=5200): return ruido(d, lo, hi, lambda u: np.sin(np.pi * u) ** 2)
def zap(d=0.35):
    t = T(d); f = 1800 * np.exp(-t * 7) + 90; s = np.sign(np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.repeat(rng.uniform(-1, 1, len(t) // 200 + 1), 200)[:len(t)])) / SR))
    y = (s * 0.5 + ruido(d, 1500, 9000, lambda u: np.ones_like(u))) * (np.repeat(rng.random(len(t) // 700 + 1), 700)[:len(t)] > 0.25) * np.exp(-t * 6); return y / abs(y).max()
def explota(d=1.5): return 0.8 * np.pad(bum(d, 90, 24, 3), (0, 0)) + 0.6 * ruido(d, 60, 2600, lambda u: np.exp(-u * 5))
pina = lambda n: wav(f"punch_{n % 5}")
def carga(d):                                                                                            # zumbido que sube
    t = T(d); u = t / d; f = 60 * 2 ** (u * 3.6)
    return (0.6 * np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sin(2 * np.pi * np.cumsum(f * 1.503) / SR) + 0.3 * ruido(d, 800, 6000, lambda q: q ** 2)) * u ** 1.3
def nuclear(d=6.0):
    t = T(d); y = np.pad(bum(3.0, 150, 22, 1.3), (0, len(t) - len(T(3.0)))) + 0.9 * ruido(d, 28, 900, lambda u: np.exp(-u * 3.2)) + 0.5 * ruido(d, 900, 7000, lambda u: np.exp(-u * 16))
    return y / abs(y).max()
def piedritas(d=1.2): return ruido(d, 500, 5000, lambda u: (1 - u) * (np.repeat(rng.random(len(u) // 900 + 1), 900)[:len(u)] ** 4))
pon(ruido(0.5, 200, 1800, lambda u: u ** 1.5), "a", 2, 0.3); pon(carga(0.35), "a", 8, 0.25); pon(fiu(0.2), "a", 13, 0.5); pon(pina(0), "a", 15, 1.0); pon(bum(1.4), "a", 15, 1.0); pon(explota(1.2), "a", 15, 0.6)
pon(wav("bodyfall_0"), "a", 23, 0.6); pon(bum(0.8, 90, 30, 6), "a", 23, 0.6); pon(piedritas(), "a", 23, 0.5); pon(ruido(0.8, 300, 3000, lambda u: (1 - u) ** 1.5), "a", 24, 0.25)
pon(zap(0.4), "b", 3, 0.6); pon(zap(0.25), "b", 6, 0.4); pon(ruido(0.35, 200, 2500, lambda u: u ** 2), "b", 6, 0.4); pon(pina(2), "b", 12, 0.9); pon(bum(1.0), "b", 12, 0.9)
pon(fiu(0.45, 400, 3000), "c", 0, 0.5); pon(explota(), "c", 9, 0.8)
for f in range(17, 42, 3): pon(wav(f"step_grass_{f % 5}"), "c", f, 0.12 + 0.018 * (f - 17))
for k in range(3): pon(fiu(0.14, 2500, 9000), "c", 36, 0.35, k)
pon(ruido(2.1, 250, 2200, lambda u: 0.6 + 0.4 * np.sin(u * 40)), "d", 0, 0.16)
for k in range(24): pon(fiu(0.13, 1800, 8500), "d", min(45, 5 + int(k * 1.6)), 0.24 + 0.1 * (k % 3))
for f in range(0, 34, 3): pon(wav(f"step_concrete_{f % 5}"), "d", f, 0.28)
pon(fiu(0.4), "d", 36, 0.45); pon(zap(), "d", 39, 0.4); pon(explota(1.0), "d", 44, 0.8)
for n, f in enumerate((0, 7, 14, 21, 28, 36)):
    pon(pina(n), "e", f + 2, 0.7); pon(explota(0.9 + 0.15 * n), "e", f + 2, 0.5 + 0.06 * n)
    if n: pon(zap(0.2), "e", f - 1, 0.35)
for n, (f, g) in enumerate(((8, 0.6), (24, 0.9), (38, 0.8), (56, 0.95), (66, 0.8), (70, 0.9))):
    pon(fiu(0.14), "f", f - 3, 0.35); pon(pina(n), "f", f, g); pon(bum(0.7), "f", f, 0.7 * g)
pon(fiu(0.2), "f", 17, 0.35); pon(fiu(0.35, 400, 3000), "f", 47, 0.5)
pon(ruido(1.5, 60, 700, lambda u: u ** 1.5), "g", 0, 0.5)                                          # aire que sube en cámara lenta
t = T(1.4)
for k in (0, 7, 14): pon(bum(0.35, 70, 40, 12), "g", k, 0.55)                                    # latidos
pon(pina(1), "g", 25, 0.6); pon(bum(1.6, 60, 28, 2.5), "g", 25, 0.5)
pon(pina(0), "g", 37, 1.0); pon(bum(2.0, 140, 24, 2.2), "g", 37, 1.3); pon(explota(1.6), "g", 37, 0.8)
pon(pina(2), "h", 0, 0.9); pon(bum(1.4), "h", 0, 0.9); pon(fiu(0.8, 300, 2600), "h", 1, 0.6); pon(piedritas(), "h", 3, 0.4)
pon(explota(0.9), "h", 20, 0.35); pon(carga(18 / 24), "h", 24, 0.75)
pon(ruido(0.4, 2000, 9000, lambda u: np.exp(-u * 9)), "h", 42, 0.6); pon(nuclear(), "h", 42, 1.6, 2); pon(piedritas(2.0), "h", 66, 0.45)
for f in range(59, 136, 7): pon(wav(f"step_grass_{f % 5}"), "h", f, 0.42)
pon(carga(0.5), "a", 33, 0.35); pon(explota(0.9), "a", 36, 0.45); pon(ruido(0.5, 90, 900, lambda u: 1 - u), "a", 37, 0.35)          # el rojo se prende
t = T(7 / 24); pon(np.sin(2 * np.pi * np.cumsum(1900 - 1100 * t / t[-1]) / SR) * (t / t[-1]) * 0.8, "h", 91, 0.3)                    # silbido de algo que cae
pon(wav("bodyfall_0"), "h", 98, 1.0); pon(bum(1.0, 120, 30, 5), "h", 98, 0.9); pon(piedritas(1.0), "h", 99, 0.45)
j0, j1 = int((cuando["h", 42] - 3) / FPS * SR), int(cuando["h", 42] / FPS * SR); mix[j0:j1] *= np.linspace(1, 0, j1 - j0) ** 3          # silencio justo antes de la explosión
mix = np.tanh(mix * 0.85)[:N]; j = int(0.35 * SR); mix[-j:] *= np.linspace(1, 0, j)
wavfile.write(tmp + "/a.wav", SR, (mix / abs(mix).max() * 0.8 * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-framerate", "24", "-i", tmp + "/%04d.jpg", "-i", tmp + "/a.wav", "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], check=True)
print("listo", i, "cuadros", round(i / FPS, 2), "s", {k: round(cuando[k, 0] / FPS, 2) for k in "abcdefgh"})
