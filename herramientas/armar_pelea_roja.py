"""Montaje de "Pacu contra el Rojo": cuadros de impacto (colores locos, negativo, blanco), congelados, silueta roja final y sonidos hechos por código.
Uso: python3 armar_pelea_roja.py <carpeta de coreo_pelea.py> <assets/sfx> <salida.mp4>"""
import glob, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageFilter
from scipy.io import wavfile
from scipy.signal import resample_poly, butter, sosfilt
base, sfx, out = sys.argv[1:4]
FPS, SR, W, H = 24, 48000, 1080, 1920
# efecto y congelado por (tramo, cuadro): (efecto, veces que se repite)
FX = {("a", 11): ("loco", 2), ("a", 12): ("blanco", 1), ("a", 13): (None, 3), ("b", 5): ("blanco", 1), ("b", 6): ("loco", 1), ("b", 7): ("rojo", 1), ("b", 8): ("rojo", 1), ("b", 9): ("rojo", 1), ("b", 10): ("rojo", 1), ("b", 11): ("rojo", 1),
      ("b", 12): ("loco", 2), ("b", 13): (None, 3), ("c", 9): ("blanco", 1), ("d", 44): ("loco", 1), ("d", 45): ("blanco", 2), ("e", 2): ("neg", 1), ("e", 9): ("loco", 1), ("e", 16): ("neg", 1), ("e", 23): ("loco", 1), ("e", 30): ("neg", 1), ("e", 38): ("loco", 2),
      ("e", 47): ("claro1", 1), ("e", 48): ("claro2", 1), ("e", 49): ("blanco", 2), ("f", 8): ("neg", 1), ("f", 24): ("neg", 1), ("f", 25): (None, 3), ("f", 38): ("neg", 1), ("f", 39): (None, 2), ("f", 56): ("neg", 1), ("f", 57): (None, 3), ("f", 66): ("neg", 1), ("f", 70): ("neg", 1),
      ("g", 25): ("neg", 1), ("g", 36): ("blanco", 1), ("g", 37): ("silueta", 26)}
rng = np.random.default_rng(3)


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
for t in "abcdefg":
    for f, p in enumerate(sorted(glob.glob(f"{base}/{t}/f/*.png"))):
        e, n = FX.get((t, f), (None, 1))
        cuando[t, f] = i
        src = Image.open(p).convert("RGB")
        for k in range(n):
            im = efecto(src, e, k).resize((W, H), Image.LANCZOS)
            if n > 1:                                          # temblor y empujoncito de zoom en los congelados
                z = 1.05 + (0.012 * k if e == "silueta" else 0.02 * k); q = max(0.0, 1 - k / (14 if e == "silueta" else n)) * 26
                dx, dy = rng.uniform(-q, q, 2); w, h = W / z, H / z
                x, y = np.clip((W - w) / 2 + dx, 0, W - w), np.clip((H - h) / 2 + dy, 0, H - h)
                im = im.resize((W, H), Image.BICUBIC, box=(x, y, x + w, y + h))
            im.save(f"{tmp}/{i:04d}.jpg", quality=95); i += 1
fin = i
for _ in range(10):
    Image.new("RGB", (W, H)).save(f"{tmp}/{i:04d}.jpg"); i += 1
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
pon(fiu(0.3), "a", 7, 0.4); pon(pina(0), "a", 11, 0.9); pon(bum(1.2), "a", 11, 0.9); pon(ruido(0.8, 300, 3000, lambda u: (1 - u) ** 1.5), "a", 18, 0.28); pon(wav("bodyfall_0"), "a", 20, 0.5)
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
mix = np.tanh(mix * 0.85); j = int(fin / FPS * SR); mix[j:] *= np.exp(-np.arange(len(mix) - j) / SR * 9); mix = mix[:N]
wavfile.write(tmp + "/a.wav", SR, (mix / abs(mix).max() * 0.8 * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-framerate", "24", "-i", tmp + "/%04d.jpg", "-i", tmp + "/a.wav", "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], check=True)
print("listo", i, "cuadros", round(i / FPS, 2), "s", {k: round(cuando[k, 0] / FPS, 2) for k in "abcdefg"})
