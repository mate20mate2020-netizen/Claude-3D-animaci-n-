"""Música propia (hecha por código) para el Short de los memes: reemplaza las 4 canciones ajenas.
Uso: python3 musica_propia_memes.py <carpeta_audio_original> <carpeta_salida>   (copia el resto de los audios tal cual)
Los trozos quedan en los mismos segundos que corta voz_memes.py."""
import shutil, sys, os
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
src, dst = sys.argv[1:3]; SR = 48000; rng = np.random.default_rng(3)
T = lambda d: np.arange(int(d * SR)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def flt(y, lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), y)
def pon(o, y, t, g=1.0):
    i = int(t * SR); y = y[:max(0, len(o) - i)]; o[i:i + len(y)] += y * g
def bombo(d=0.3, f=48): t = T(d); return np.sin(2 * np.pi * np.cumsum(f + 130 * np.exp(-t * 38)) / SR) * np.exp(-t * 11)
def caja(): t = T(0.2); return flt(rng.standard_normal(len(t)), 900, 7000) * np.exp(-t * 24) + 0.4 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30)
def plato(d=0.05): t = T(d); return flt(rng.standard_normal(len(t)), 6500, 14000) * np.exp(-t * 70)
def cuerda(m, d=0.6, b=0.5):                                             # cuerda pulsada (Karplus-Strong)
    n = int(SR / hz(m)); x = rng.uniform(-1, 1, n); out = []
    for _ in range(int(d * SR) // n + 1): out.append(x); x = 0.996 * (b * x + (1 - b) * np.roll(x, 1))
    y = np.concatenate(out)[:int(d * SR)]; y[-400:] *= np.linspace(1, 0, 400); return y
def saxo(m, d, desde=None):                                              # diente de sierra con formantes, soplido y vibrato
    t = T(d); f = hz(m) * np.ones(len(t))
    if desde is not None: f = hz(m) * 2 ** ((desde - m) / 12 * np.exp(-t * 28))
    f *= 1 + 0.007 * np.sin(2 * np.pi * 5.4 * t) * np.clip(t * 4 - 0.5, 0, 1)
    p = np.cumsum(f) / SR; y = 2 * (p % 1) - 1 + 0.35 * np.sin(2 * np.pi * p)
    y = 0.8 * flt(y, 250, 1100) + 0.55 * flt(y, 1100, 1900) + 0.25 * flt(y, 2300, 3600) + 0.05 * flt(rng.standard_normal(len(t)), 1500, 5000)
    y = np.tanh(y * 2.2); e = np.minimum(1, t / 0.018) * np.minimum(1, (d - t) / 0.04); return y * e * (0.8 + 0.2 * np.exp(-t * 6))
def fin(o, pico=0.8): o = np.tanh(o / abs(o).max() * 1.6); return o / abs(o).max() * pico
def bajo(m, d): t = T(d); return (np.sin(2 * np.pi * hz(m) * t) + 0.4 * np.sin(4 * np.pi * hz(m) * t)) * np.minimum(1, t / 0.006) * np.minimum(1, (d - t) / 0.03) * np.exp(-t * 2)
def guarda(n, o): wavfile.write(f"{dst}/{n}.wav", SR, (o * 32767).astype(np.int16))
os.makedirs(dst, exist_ok=True)
for f in os.listdir(src): shutil.copy(f"{src}/{f}", dst)
# --- fiesta de saxos: 14.35 s, 128 pulsos por minuto, melodía propia en re menor
B = 60 / 128; N = 14.35; o = np.zeros(int(N * SR)); raiz = [38, 34, 41, 36]            # Re m, Si b, Fa, Do
frase = [(0, .5, 69), (.75, .25, 69), (1, .5, 72), (1.75, .25, 74), (2.5, .5, 72), (3, .75, 69), (4, .5, 70), (4.75, .25, 70), (5, .5, 74), (6, .5, 72), (6.5, .5, 70), (7, .75, 65),
         (8, .5, 72), (8.75, .25, 72), (9, .5, 77), (10, .5, 76), (10.5, .5, 72), (11, .75, 69), (12, .5, 67), (12.5, .5, 71), (13, .5, 72), (13.5, .5, 74), (14, 1.6, 76)]
for v in range(2):
    for b, d, m in frase:
        for k, g in ((m, 1.0), (m - 12, 0.5), (m - 5 if v else m, 0.35)): pon(o, saxo(k, d * B * 0.94, k - 2 if b % 4 == 0 else None), (b + 16 * v) * B, 0.42 * g)
for b in np.arange(0, 32, 0.5):
    r = raiz[int(b // 4) % 4]
    if b % 1 == 0: pon(o, bombo(), b * B, 0.9)
    if b % 2 == 1: pon(o, caja(), b * B, 0.5)
    pon(o, plato(), (b + 0.25) * B, 0.25); pon(o, bajo(r if b % 1 == 0 else r + 12, 0.45 * B), b * B, 0.5)
guarda("saxofones_musica", fin(o))
# --- medidor de estrés: 2.6 s de tensión que acelera (va en 6.38-8.98)
o = np.zeros(int(9.3 * SR)); t0 = 6.38; t, paso, k = 0.0, 0.26, 0
while t < 2.5:
    y = T(0.16); m = 57 + k // 2 + (k % 2) * 6; pon(o, np.tanh(3 * np.sin(2 * np.pi * hz(m) * y)) * np.exp(-y * 16), t0 + t, 0.6)
    pon(o, bombo(0.2, 55), t0 + t, 0.7); t += paso; paso = max(0.075, paso * 0.93); k += 1
y = T(2.6); pon(o, sum(2 * ((np.cumsum(110 * 2 ** (1.3 * y / 2.6) * q) / SR) % 1) - 1 for q in (1, 1.012, 1.5)) * (y / 2.6) ** 1.5, t0, 0.12); guarda("cortisol", fin(o, 0.9))
# --- gato con peinado: cuerdas de campo saltarinas (va en 6.42-8.98)
o = np.zeros(int(9.3 * SR)); t0 = 6.42; c = 0.16
for i, m in enumerate([67, 71, 74, 71, 76, 74, 71, 67, 69, 72, 76, 72, 74, 71, 67, 67]): pon(o, cuerda(m, 0.5), t0 + i * c, 0.7)
for i in range(8): pon(o, cuerda([43, 50, 43, 50, 45, 50, 43, 43][i], 0.3), t0 + i * 2 * c, 0.9); pon(o, plato(0.04), t0 + (2 * i + 1) * c, 0.4)
guarda("folk", fin(o, 0.75))
# --- Morty con estilo: ritmo canchero sin letra (va en 3.42-5.82)
o = np.zeros(int(6.2 * SR)); t0 = 3.42; c = 0.15
for i in (0, 3, 6, 8, 11, 14): pon(o, bombo(0.35, 44), t0 + i * c, 1.0); pon(o, bajo([33, 33, 36, 33, 31, 33][(0, 3, 6, 8, 11, 14).index(i)], 0.34), t0 + i * c, 0.8)
for i in (4, 12): pon(o, caja(), t0 + i * c, 0.9)
for i in range(16): pon(o, plato(), t0 + i * c, 0.35); (pon(o, plato(), t0 + (i + 0.5) * c, 0.25) if i in (6, 7, 14, 15) else None)
for i, m in ((0, 69), (3, 72), (5, 71), (8, 69), (10, 64), (13, 67), (14, 69)): pon(o, cuerda(m, 0.5, 0.6), t0 + i * c, 0.6)
guarda("gucci_morty", fin(o, 0.7))
