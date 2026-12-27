"""Voz del Short de Año Nuevo: acelera un 7 %, la frena donde suena cada meme y mezcla el audio real de cada uno.
Uso (desde town-story-engine): python3 ../herramientas/voz_memes.py <clip> <voz.mp3> <palabras_whisper.json>
Escribe timings.json, inserts.json (instante de cada pausa), audio/vo.wav (voz + memes) y audio/memes_cap.json"""
import difflib
import json
import os
import re
import subprocess
import sys
import wave

import numpy as np

clip, mp3, wj = sys.argv[1:4]
SR, V = 48000, 1.07
A = os.environ.get("AUDIO_MEMES", "assets/memes/audio") + "/"   # otra carpeta = versión con música propia


def load(p, flt="anull"):
    b = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-af", flt, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).copy()


def fade(x, a=0.02, b=0.05):
    x = x.copy()
    n, m = int(a * SR), int(b * SR)
    x[:n] *= np.linspace(0, 1, n)
    x[-m:] *= np.linspace(1, 0, m)
    return x


cut = lambda x, a, z, g=1.0, **k: fade(x[int(a * SR):int(z * SR)], **k) * g
norm = lambda s: re.sub(r"[^a-záéíóúñ0-9]", "", s.lower())
lines = [l.strip() for l in open(clip + "/script.txt", encoding="utf8") if l.strip()]
words = " ".join(lines).split()
wh = json.load(open(wj))
alias = {"paco": "pacu", "fox": "fok", "valley": "váli", "jimoty": "yímoti", "hus": "huss", "patrick": "pétrik", "dímenlo": "dímelo", "12": "doce", "golpe": "golpe"}
wn = [alias.get(norm(w[0]), norm(w[0])) for w in wh]
times = [None] * len(words)
for a, b, n in difflib.SequenceMatcher(None, [norm(w) for w in words], wn, autojunk=False).get_matching_blocks():
    for i in range(n):
        times[a + i] = [wh[b + i][1], wh[b + i][2]]
for i, t in enumerate(times):                              # palabras que el reconocimiento no escribió (risas)
    if t is None:
        lo = times[i - 1][1]
        hi = next(x[0] for x in times[i + 1:] if x)
        print("sin tiempo:", words[i], lo, hi)
        times[i] = [lo + 0.1, max(lo + 0.3, hi - 0.15)]
vo = load(mp3, "atempo=%s,loudnorm=I=-16:TP=-2:LRA=9" % V)
times = [[a / V, b / V] for a, b in times]
# palabra después de la cual se frena la voz (n-ésima aparición), nombre y largo de la pausa
INS = [("escudo.", 1, "esq", 1.75), ("estrés", 1, "cort", 2.75), ("saxofones.", 1, "sax", 1.95), ("peinado.", 1, "folk", 2.7), ("alien.", 1, "glorp", 5.15), ("estilo.", 1, "morty", 2.5), ("desaparecía.", 1, "gato", 2.35),
       ("pelota.", 1, "huss", 2.75), ("conejo.", 1, "petrik", 1.55), ("rompió.", 1, "tranqui", 2.85), ("aplaudió.", 1, "gato2", 1.7), ("uno.", 1, "vuelven", 3.3)]
pts = []
for w, n, name, d in INS:
    i = [k for k, x in enumerate(words) if x == w][n - 1]
    e, s2 = times[i][1], times[i + 1][0]
    x = np.abs(vo[int(e * SR):int(max(s2, e + 0.05) * SR)])  # el punto más callado entre las dos palabras
    k = max(1, len(x) // 480)
    q = [x[j * 480:(j + 1) * 480].mean() for j in range(k)]
    c = e + (int(np.argmin(q)) + 0.5) * 0.01
    pts.append((i, c, name, d))
out, last, shift, ins = [], 0.0, 0.0, {}
nt = [list(t) for t in times]
for i, c, name, d in pts:
    out += [fade(vo[int(last * SR):int(c * SR)], 0.003, 0.01), np.zeros(int(d * SR), np.float32)]
    ins[name] = [round(c + shift + 0.12, 3), d - 0.12]
    last, shift = c, shift + d
    for k in range(i + 1, len(nt)):
        nt[k] = [times[k][0] + shift, times[k][1] + shift]
out.append(vo[int(last * SR):])
x = np.concatenate(out + [np.zeros(int(0.35 * SR), np.float32)])
dur = len(x) / SR


def put(y, t, g=1.0):
    j = int(t * SR)
    y = y[:len(x) - j]
    x[j:j + len(y)] += y * g


T = {k: v[0] for k, v in ins.items()}
put(cut(load(A + "esqueleto.wav"), 0, 1.6, 0.8), T["esq"])
sx = load(A + "saxofones_musica.wav")
put(cut(sx, 0.35, 2.15, 0.62), T["sax"])
put(cut(sx, 2.15, 2.15 + nt[words.index("golpe...")][1] + 0.05 - T["sax"] - 1.8, 0.2, b=0.02), T["sax"] + 1.8)      # sigue bajito y se corta de golpe en "silencio"
put(cut(load(A + "cortisol.wav"), 6.38, 8.98, 0.55, b=0.04), T["cort"])
put(cut(load(A + "folk.wav"), 6.42, 8.98, 0.8, b=0.08), T["folk"])
g = load(A + "glorp.wav")
put(cut(g, 0, 3.17, 1.0), T["glorp"])
put(cut(g, 11.74, 13.0, 1.1), T["glorp"] + 3.17)
put(cut(load(A + "gucci_morty.wav"), 3.42, 5.82, 1.15), T["morty"])
ap = load(A + "aplauso.wav") * 4.5
put(cut(ap, 0, 2.2), T["gato"])
put(cut(ap, 0, 1.6), T["gato2"])
h = load(A + "huss.wav")
put(cut(h, 2.18, 3.8, 0.8), T["huss"])
put(cut(h, 20.85, 21.35, 0.8), T["huss"] + 1.85)
put(cut(load(A + "patryk.wav"), 14.72, 16.2, 0.8), T["petrik"])
put(cut(g, 16.45, 17.75, 1.0), T["tranqui"])               # sin el silencio del medio
put(cut(g, 18.75, 20.15, 1.0), T["tranqui"] + 1.3)
put(cut(sx, 7.9, 11.1, 0.75, b=0.3), T["vuelven"])
rest = np.concatenate([sx[int(10.8 * SR):], sx, sx])
end = nt[words.index("Oye...")][0] - 0.1
y = fade(rest[:int((end - T["vuelven"] - 2.9) * SR)], 0.3, 0.05)
put(y * 0.17, T["vuelven"] + 2.9)                          # queda de fondo hasta el chiste final
x = np.tanh(x * 1.05) / 1.05
w = wave.open(clip + "/audio/vo.wav", "wb")
w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
json.dump(dict(words=words, times=[[round(a, 3), round(b, 3)] for a, b in nt], duration=round(dur, 2)), open(clip + "/timings.json", "w"), ensure_ascii=False)
json.dump(ins, open(clip + "/inserts.json", "w"), indent=1)
print(round(dur, 2), "s", ins)
