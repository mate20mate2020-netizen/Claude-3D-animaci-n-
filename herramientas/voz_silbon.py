"""Arma la voz del Short de El Silbón: silbido, voz con las pausas acomodadas y lugar para el baile. Escribe voz.wav, palabras.json y tiempos.json.
Uso: python3 voz_silbon.py <voz.wav 48k> <palabras.json original> <carpeta de salida>"""
import json, sys
import numpy as np
from scipy.io import wavfile
voz, pal, sal = sys.argv[1:4]; SR, x = wavfile.read(voz); x = x / 32768; J = json.load(open(pal))
# (desde, hasta, silencio que sigue)
SEG = [(0, 2.80, .10), (2.97, 3.84, .26), (4.28, 5.54, .28), (5.88, 6.92, .30), (7.48, 8.60, .22), (9.08, 12.14, .30), (12.48, 13.90, 1.15), (14.36, 15.22, .30), (15.58, 16.42, .42), (16.78, 17.60, .30), (18.0, 19.24, .22), (19.42, 20.33, .36), (20.58, 21.80, None),
       (22.42, 23.36, .10), (23.50, 24.70, .10), (24.82, 26.14, None), (26.46, 28.88, .22), (29.14, 33.24, .28), (33.51, 35.70, .22), (36.10, 37.98, .28), (38.34, 39.0, 1.05), (39.40, 40.68, .45), (41.06, 41.80, .55)]
INI, RIFF, GOLPE, BARRA = 2.35, .30, 2.19, 2.185                          # silbido; segundo de la canción donde entra; primer golpe; compás de la canción
t = INI; P, out, T = [], [], {}
for i, (a, b, g) in enumerate(SEG):
    if i == 13: t = T["cancion"] + GOLPE + 2 * BARRA - RIFF - .06         # dos compases de baile sin voz
    if i == 16: t = T["cancion"] + GOLPE + 4 * BARRA + 1.16 - RIFF + .30; T["corte"] = t - .30
    y = x[int(a * SR):int(b * SR)].copy(); k = int(.012 * SR); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k); out.append((t, y)); P.append((a, b, t)); T["s%d" % i] = t; t += b - a
    if i == 12: T["cancion"] = t - .05
    if i == 6: T["lejano"] = t + .0
    if i == 20: T["silbido2"] = t + .02
    t += g or 0
T["fin"] = t; z = np.zeros(int(t * SR) + 1)
for s, y in out: k = int(s * SR); z[k:k + len(y)] += y
def nuevo(s, seg=None):
    for a, b, n in P:
        if s < b: return n + max(0, s - a)
W = []
for w, a, b in J:
    m = (a + b) / 2 if b - a < .5 else b - .2; A, B, n = next(p for p in P if m < p[1]); W.append([w, round(n + max(a, A) - A, 3), round(n + min(b, B) - A, 3)])
wavfile.write(sal + "/voz.wav", SR, (z * 32767).astype(np.int16)); json.dump(W, open(sal + "/palabras.json", "w")); json.dump(T, open(sal + "/tiempos.json", "w"), indent=0)
print({k: round(v, 2) for k, v in T.items()}); print(*(f"{i}:{w}@{a}-{b}" for i, (w, a, b) in enumerate(W)))
