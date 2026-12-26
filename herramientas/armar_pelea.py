"""Une los cuadros de la pelea de prueba: temblor de cámara, congelado y destello en el golpe final, y sonidos hechos acá.
Uso: python3 -I armar_pelea.py <carpeta de cuadros por escena> <carpeta sfx> <salida.mp4>  (escenas 0..3; la 3 puede estar en partes)"""
import glob, math, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image
from scipy.io import wavfile
from scipy.signal import resample_poly, butter, sosfilt
base, sfx, out = sys.argv[1:4]
FPS, SR, W, H = 24, 48000, 1080, 1920
esc = [sorted(glob.glob(f"{base}*/{b}/f/*.png"), key=os.path.basename) for b in range(4)]
ini = np.cumsum([0] + [len(e) for e in esc])
GOLPE = ini[3] + 15                                    # primer cuadro del golpe final
seq = []                                               # (archivo, cuadro original)
for f, p in enumerate([p for e in esc for p in e]):
    seq += [(p, f)] * (5 if f == GOLPE + 1 else 1)     # congelado cortito en el impacto
sal = lambda f: f if f <= GOLPE + 1 else f + 4
temblor = [(0, 34, 9)] + [(ini[1] + 13, 9, 34)] + [(ini[2] + k, 3, 13) for k in range(1, 54, 3)] + [(sal(GOLPE), 16, 60), (sal(ini[3] + 34), 14, 50)]
rng = np.random.default_rng(4)
tmp = tempfile.mkdtemp()
for i, (p, f) in enumerate(seq):
    im = Image.open(p).convert("RGB")
    a = sum(A * (1 - (i - t) / n) for t, n, A in temblor if t <= i < t + n)
    m = 34 if a > 0 else 0                             # margen para que el temblor no muestre bordes
    im = im.resize((W + 2 * 40, H + 2 * 71), Image.LANCZOS)
    dx, dy = (np.clip(rng.normal(0, a * 0.55, 2), [-39, -70], [39, 70]) if a else (0, 0))
    im = im.crop((int(40 + dx), int(71 + dy), int(40 + dx) + W, int(71 + dy) + H))
    if i == GOLPE:
        im = Image.blend(im, Image.new("RGB", im.size, "white"), 0.55)
    im.save(f"{tmp}/{i:04d}.jpg", quality=95)
N = int(len(seq) / FPS * SR)
mix = np.zeros(N + SR * 3)
def pon(x, cuadro, g=1.0):
    i = int(cuadro / FPS * SR); mix[i:i + len(x)] += g * x[:len(mix) - i]
def wav(n):
    r, x = wavfile.read(f"{sfx}/{n}.wav"); x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x
    x = resample_poly(x, SR, r); return x / (abs(x).max() + 1e-9)
def ruido(d, lo, hi, env):
    t = np.arange(int(d * SR)) / SR; y = sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), rng.normal(0, 1, len(t)))
    y *= env(t / d); return y / (abs(y).max() + 1e-9)
def bum(d=0.9, f0=95, f1=32):
    t = np.arange(int(d * SR)) / SR; fr = f1 + (f0 - f1) * np.exp(-t * 14); return np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(fr) / SR)) * np.exp(-t * 5)
def rugido(d, tono=62):
    t = np.arange(int(d * SR)) / SR; f = tono * (1 + 0.25 * np.sin(np.pi * t / d)) * (1 + 0.03 * np.sin(2 * np.pi * 23 * t))
    v = sum(np.sin(2 * np.pi * np.cumsum(f) * k / SR + k) / k ** 0.8 for k in range(1, 14)); n = ruido(d, 200, 2400, lambda u: np.ones_like(u))
    y = np.tanh(1.6 * v * (0.75 + 0.25 * np.sin(2 * np.pi * 31 * t)) * 0.4 + 0.7 * n) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.45; return y / abs(y).max()
fiu = lambda d=0.16: ruido(d, 700, 5200, lambda u: np.sin(np.pi * u) ** 2)
pon(rugido(1.5), 1, 0.42)
for f in range(0, ini[1] + 15, 5):                     # pasos y remolino
    pon(wav(f"step_concrete_{(f // 5) % 5}"), f, 0.4); pon(fiu(), f + 3, 0.26)
pon(fiu(0.4), ini[1] + 8, 0.5); pon(bum(), ini[1] + 13, 0.75); pon(fiu(0.5), ini[1] + 15, 0.45)
for n, k in enumerate(list(range(ini[1] + 38, ini[2], 3)) + list(range(ini[2], ini[3], 3))):
    pon(fiu(0.09), k - 1, 0.24); pon(wav(f"punch_{n % 5}"), k + 1, 0.55 + 0.12 * (n % 3))
pon(ruido(0.6, 150, 1600, lambda u: u ** 2), ini[3], 0.45)
pon(bum(1.4, 130, 28), sal(GOLPE), 1.1); pon(wav("punch_0"), sal(GOLPE), 0.9); pon(wav("bodyfall_0"), sal(GOLPE), 0.7)
pon(rugido(0.8, 88), sal(GOLPE) + 6, 0.35)
pon(bum(1.2, 80, 26), sal(ini[3] + 34), 1.0); pon(wav("bodyfall_1"), sal(ini[3] + 34), 0.8); pon(wav("hit_soft_0"), sal(ini[3] + 42), 0.5)
mix = np.tanh(mix[:N] * 0.9); wavfile.write(tmp + "/a.wav", SR, (mix / abs(mix).max() * 0.8 * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-framerate", "24", "-i", tmp + "/%04d.jpg", "-i", tmp + "/a.wav", "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], check=True)
print("listo", len(seq), "cuadros", round(len(seq) / FPS, 2), "s; golpe en", round(GOLPE / FPS, 2))
