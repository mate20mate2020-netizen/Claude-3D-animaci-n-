"""Acorta los silencios largos de una voz y recalcula el segundo de cada palabra.
Uso: python3 acortar_pausas.py <voz.mp3> <palabras.txt> <salida.wav> <salida_palabras.json> [pausa=0.24] [segundo:pausa ...]
palabras.txt: "palabra@inicio-fin ..."; "segundo:pausa" fija una pausa distinta para el silencio que contiene ese segundo."""
import json, re, subprocess, sys
import numpy as np
from scipy.io import wavfile
voz, pal, out, outp = sys.argv[1:5]; base = float(sys.argv[5]) if len(sys.argv) > 5 else .24
esp = [tuple(map(float, a.split(":"))) for a in sys.argv[6:]]; SR = 48000
x = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", voz, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)
log = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", voz, "-af", "silencedetect=-38dB:d=0.3", "-f", "null", "-"], capture_output=True, text=True).stderr
A = [float(v) for v in re.findall(r"silence_start: ([\d.]+)", log)]; B = [float(v) for v in re.findall(r"silence_end: ([\d.]+)", log)]
cortes = []                                                              # (desde, hasta) que se quita, en el medio de cada silencio
for a, b in zip(A, B):
    q = next((p for s, p in esp if a - .15 <= s <= b + .15), base)
    if b - a > q + .02: cortes.append((a + q * .6, b - q * .4))
n = int(.012 * SR); y = np.zeros(0); t0 = 0
for a, b in cortes + [(len(x) / SR, None)]:
    s = x[int(t0 * SR):int(a * SR)].copy(); s[:n] *= np.linspace(0, 1, n) if t0 else 1; s[-n:] *= np.linspace(1, 0, n); y = np.append(y, s); t0 = b
m = lambda t: t - sum(max(0, min(t, b) - a) for a, b in cortes)
W = [(w, float(a), float(b)) for w, a, b in re.findall(r"(\S+?)@([\d.]+)-([\d.]+)", open(pal).read())]
json.dump([[w, round(m(a), 3), round(m(b), 3)] for w, a, b in W], open(outp, "w"), ensure_ascii=False)
wavfile.write(out, SR, (y.clip(-1, 1) * 32767).astype(np.int16)); print(round(len(x) / SR, 2), "->", round(len(y) / SR, 2), "s,", len(cortes), "pausas")
