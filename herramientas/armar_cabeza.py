"""Montaje del short de la cabeza gigante: tramos de coreo_cabeza.py + voz + sonidos hechos por código + subtítulos.
Uso (desde town-story-engine): python3 ../herramientas/armar_cabeza.py <carpeta> <voz.mp3> <salida.mp4>"""
import glob, os, subprocess, sys
import numpy as np
from PIL import Image
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
sys.path.insert(0, "bounce/tools")
import post
base, voz, out = sys.argv[1:4]
post.STYLES["word"] = dict(post.STYLES["word"], base=0.735)               # letras más abajo: no tapan las caras
SR, FPS, W, H = 48000, 24, 1080, 1920
TR = list("abcdefghijklmnopq")
fotos, ini = [], {}
for t in TR:
    ini[t] = len(fotos) / FPS; fotos += sorted(glob.glob(f"{base}/{t}/f/*.png"))
N = int(len(fotos) / FPS * SR); rng = np.random.default_rng(4)
# tramo, segundo, desde, hasta (mp3), velocidad, quién, [(palabra, segundo en el mp3)]
def w(s): return [(p.rsplit("@", 1)[0], float(p.rsplit("@", 1)[1])) for p in s.split()]
V = [("a", 0.04, 0.05, 2.30, 1, "pacu", w("en@.11 este@.3 pueblo@.5 si@1.24 decís@1.4 que@1.72 no@1.9")), ("a", 2.42, 2.63, 3.97, 1, "pacu", w("te@2.69 crece@2.84 la@3.2 cabeza@3.36")),
     ("b", 0.06, 4.50, 7.24, 1, "pacu", w("soy@4.56 pacu@4.8 y@5.14 yo@5.48 digo@5.64 que@5.9 sí@6.1 a@6.45 todo@6.72")),
     ("c", 0.05, 8.04, 9.18, 1, "gary", w("¿me@8.09 prestás@8.36 el@8.66 auto?@8.82")), ("c", 1.12, 9.69, 10.24, 1, "pacu", w("¡sí!@9.74")), ("c", 1.80, 10.77, 11.60, 1, "gary", w("¿y@10.82 la@11.02 casa?@11.22")),
     ("c", 2.68, 12.07, 12.66, 1, "pacu", w("¡sí!@12.12")), ("c", 3.35, 13.13, 14.12, 1, "gary", w("¿y@13.18 la@13.42 ropa?@13.68")), ("c", 4.45, 14.81, 15.38, 1, "pacu", w("sí...@14.86")),
     ("d", 0.08, 15.97, 17.40, 1, "pacu", w("por@16.02 eso@16.16 ando@16.36 en@16.6 calzones@16.72")), ("e", 0.0, 18.18, 21.04, 1.03, "pacu", w("el@18.23 alcalde@18.4 dijo@18.86 que@19.12 no@19.3 una@19.6 sola@20.06 vez@20.4")),
     ("f", 0.08, 21.33, 24.48, 1.02, "pacu", w("ahora@21.55 duerme@22.18 afuera@22.46 porque@22.86 no@23.24 pasa@23.44 por@23.7 la@23.9 puerta@24.02")),
     ("g", 0.08, 25.24, 27.42, 1, "pacu", w("pero@25.3 hoy@25.5 fui@25.98 a@26.14 comer@26.28 a@26.46 lo@26.58 de@26.68 mi@26.8 abuela@26.92")), ("g", 2.36, 27.84, 29.36, 1, "pacu", w("catorce@27.9 platos@28.5")),
     ("h", 0.15, 30.04, 31.08, 1, "abuela", w("¿querés@30.1 un@30.32 poquito@30.44 más?@30.72")), ("i", 0.30, 31.63, 33.18, 1, "pacu", w("abuela...@31.69 no@32.6")),
     ("j", 0.12, 33.76, 34.56, 1, "abuela", w("¿no@33.81 te@33.98 gustó?@34.1")), ("k", 0.02, 34.88, 36.58, 1, "pacu", w("¡no@34.93 no@35.2 no!@35.45 digo...@35.75 no@36.15")), ("k", 1.80, 37.03, 38.62, 0.92, "pacu", w("¡aaaaah!@37.09")),
     ("m", 0.10, 39.14, 41.17, 1, "pacu", w("salí@39.2 volando@39.55 como@40.1 un@40.4 globo@40.56")), ("n", 0.05, 41.57, 42.56, 1, "pacu", w("y@41.63 allá@41.76 arriba...@41.95")), ("n", 1.15, 42.66, 43.85, 1, "pacu", w("no@42.72 estaba@42.92 solo@43.25")),
     ("o", 0.10, 44.43, 47.65, 1, "pacu", w("estaban@44.49 todos@44.86 los@45.22 que@45.52 le@45.66 dijeron@45.8 que@46.16 no@46.34 a@46.64 mi@46.94 abuela@47.06")),
     ("p", 0.05, 48.20, 50.02, 1, "pacu", w("¿y@48.26 vos@48.36 le@48.52 dirías@48.7 que@49.12 no@49.3 a@49.44 tu@49.52 abuela?@49.6")), ("p", 1.90, 50.26, 51.58, 1, "pacu", w("comentá@50.32 sí@50.75 o@51.04 no@51.2")),
     ("q", 0.03, 51.80, 53.90, 1.07, "pacu", w("pero@52.0 cuidado@52.45 con@52.9 lo@53.12 que@53.24 ponés@53.36")), ("q", 2.02, 30.04, 31.08, 1.06, "abuela", w("¿querés@30.1 un@30.32 poquito@30.44 más?@30.72"))]
TONO = {"pacu": 1.0, "gary": 0.82, "abuela": 1.24}

T = lambda d: np.arange(int(d * SR)) / SR
def ruido(d, lo, hi, env): x = sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), rng.normal(size=int(d * SR))); x = x * env(np.linspace(0, 1, len(x))); return x / abs(x).max()
fx = np.zeros(N + SR * 5)
def pon(y, t, f, g): k = int((ini[t] + f / FPS) * SR); fx[k:k + len(y)] += y * g
def tono(fr, d, env): t = T(d); u = t / d; return np.sin(2 * np.pi * np.cumsum(fr(u)) / SR) * env(u)
def infla(d, f0=140, f1=520):                                            # globo que se infla: goma que chilla y aire
    y = tono(lambda u: (f0 + (f1 - f0) * u ** 1.4) * (1 + 0.05 * np.sin(2 * np.pi * 17 * d * u)), d, lambda u: np.minimum(1, u / 0.06) * np.minimum(1, (1 - u) / 0.12)); return 0.6 * np.tanh(2.2 * y) + 0.45 * ruido(d, 500, 5000, lambda u: np.sin(np.pi * u) ** 0.6)
def boing(f=170, d=0.55): return tono(lambda u: f * (1 + 0.35 * np.sin(2 * np.pi * 11 * u) * (1 - u)), d, lambda u: np.exp(-5 * u))
def pop(f=420): return tono(lambda u: f * (1 + np.exp(-u * 7)), 0.13, lambda u: np.exp(-6 * u))
def golpe(f=95, d=0.45): return tono(lambda u: f * np.exp(-u * 1.4), d, lambda u: np.exp(-7 * u)) + 0.35 * ruido(d, 200, 3000, lambda u: np.exp(-20 * u))
def fiu(d, a, b): return ruido(d, a, b, lambda u: np.sin(np.pi * u) ** 1.4)
def ding(f=1320): return tono(lambda u: f + 0 * u, 0.5, lambda u: np.exp(-7 * u)) + 0.4 * tono(lambda u: 2.01 * f + 0 * u, 0.5, lambda u: np.exp(-10 * u))
def triste(): return np.concatenate([tono(lambda u, f=f: f * (1 + 0.02 * np.sin(2 * np.pi * 6 * u)), d, lambda u: np.minimum(1, u * 12) * (1 - u) ** 0.5) for f, d in ((311, .2), (293, .2), (277, .45))])
def leer(p, *a, r=("-ac", "1")): return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", *a[:4], "-i", p, *a[4:], *r, "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)
def wav(n): y = leer(f"assets/sfx/{n}.wav"); return y / (abs(y).max() + 1e-9)

def cama(n, desde, hasta, g):                                            # ambiente de fondo entre dos tramos, con fundido
    y = wav(n); a, b = int(ini[desde] * SR), int((ini[hasta] if hasta else N / SR) * SR); y = np.tile(y, (b - a) // len(y) + 1)[:b - a]; k = int(0.06 * SR); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k); fx[a:b] += y * g
cama("amb_park", "a", "g", 0.10); cama("amb_house", "g", "l", 0.10); cama("amb_park", "l", None, 0.08)
fx[int(ini["l"] * SR):N] += ruido((N - int(ini["l"] * SR)) / SR, 250, 1100, lambda u: 0.6 + 0.4 * np.sin(2 * np.pi * 7 * u) ** 2)[:N - int(ini["l"] * SR)] * 0.05
for f, d in ((60, .3), (68, .3), (76, .45)): pon(infla(d, 130 + f, 300 + 5 * f), "a", f, 0.45); pon(golpe(80), "a", f + 6, 0.45)
pon(boing(150), "a", 84, 0.35); pon(ding(), "b", 6, 0.35)
for f in range(38, 66, 10): pon(pop(500), "b", f, 0.3)
for f in (27, 65): pon(ding(1320 if f == 27 else 1568), "c", f + 3, 0.4)
pon(fiu(0.2, 600, 4000), "c", 41, 0.35); pon(fiu(0.2, 600, 4000), "c", 79, 0.35); pon(triste(), "c", 112, 0.22)
pon(tono(lambda u: 95 + 40 * np.sin(np.pi * u) + 6 * np.sin(2 * np.pi * 40 * u), 1.6, lambda u: np.sin(np.pi * u) ** 1.2) + 0.4 * ruido(1.6, 80, 700, lambda u: np.sin(np.pi * u) ** 1.2), "d", 0, 0.30)
pon(pop(300), "d", 12, 0.4); pon(boing(120), "e", 14, 0.4)
for f in (0, 5, 10, 28, 32): pon(wav("step_concrete_%d" % (f % 5)), "f", f, 0.5)
for f in (14, 33): pon(golpe(75, 0.6), "f", f, 0.9); pon(boing(210), "f", f, 0.5); pon(wav("wood_knock_1"), "f", f, 0.5)
for f in range(8, 44, 7): pon(wav("plate_%d" % (f % 5)), "g", f, 0.22)
pon(fiu(0.35, 300, 3000), "g", 49, 0.35); pon(golpe(70), "g", 58, 0.5); pon(ding(1568), "h", 4, 0.35)
pon(infla(0.32, 150, 420), "i", 31, 0.55); pon(golpe(85), "i", 37, 0.45); pon(triste(), "j", 7, 0.2)
for i, f in enumerate((2, 8, 14)): pon(infla(0.25, 180 + 50 * i, 400 + 90 * i), "k", f, 0.5)
pon(infla(0.5, 200, 900), "k", 29, 0.7); pon(golpe(65, 0.7), "k", 37, 0.8); pon(tono(lambda u: 200 + 900 * u, 1.5, lambda u: np.sin(np.pi * u) ** 0.7), "k", 44, 0.18); pon(fiu(1.4, 200, 1800), "k", 46, 0.5)
pon(golpe(60, 1.0), "l", 5, 1.2); pon(ruido(1.1, 90, 4500, lambda u: np.exp(-5 * u)), "l", 5, 0.95)
for i in range(9): pon(wav("wood_knock_%d" % (i % 5)), "l", 9 + 2.3 * i, 0.45)
pon(fiu(1.1, 300, 2600), "l", 7, 0.5); pon(tono(lambda u: 500 - 260 * u + 20 * np.sin(2 * np.pi * 9 * u), 1.6, lambda u: np.sin(np.pi * u)), "m", 0, 0.12)
for f in (24, 46): pon(boing(260, 0.35), "n", f, 0.22)
pon(fiu(1.3, 200, 2200), "o", 14, 0.45)
for i, f in enumerate(range(18, 62, 5)): pon(pop(330 + 55 * i), "o", f, 0.4)
pon(ding(1320), "p", 45, 0.3); pon(tono(lambda u: 300 + 500 * u, 0.75, lambda u: np.sin(np.pi * u)), "q", 26, 0.15); pon(ding(1568), "q", 45, 0.4); pon(golpe(90), "q", 48, 0.4)
fx = fx[:N]

def nivel(x): n = SR // 50; r = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1)); return np.sqrt((r[r > r.max() * 0.15] ** 2).mean())
habla, baja, caps = np.zeros(N + SR * 3), np.zeros(N + SR * 3), []
for t, s, a, b, v, q, ws in V:
    x = leer(voz, "-ss", str(a), "-to", str(b), "-af", f"highpass=f=70,rubberband=tempo={v}:pitch={TONO[q]}:formant=shifted,acompressor=threshold=0.1:ratio=3:attack=5:release=120")
    x = x / nivel(x) * 0.22; r = int(0.012 * SR); x[:r] *= np.linspace(0, 1, r); x[-r:] *= np.linspace(1, 0, r)
    s0 = ini[t] + s; k = int(s0 * SR); habla[k:k + len(x)] += x; baja[max(0, k - 1200):k + len(x)] = 1
    ts = [s0 + max(0, c - a) / v for _, c in ws] + [s0 + (b - a) / v + 0.05]; caps += [[ts[i], ts[i + 1], p, "word"] for i, (p, _) in enumerate(ws)]
    print(f"{s0:6.2f} a {s0 + (b - a) / v:6.2f} (tramo hasta {(ini[t] + len(glob.glob(f'{base}/{t}/f/*.png')) / FPS):6.2f}) {q:7s}", " ".join(p for p, _ in ws))
for i in range(len(caps) - 1): caps[i][1] = min(caps[i][1], caps[i + 1][0]) if caps[i + 1][0] > caps[i][0] else caps[i][1]
n = int(0.05 * SR); baja = np.convolve(baja, np.ones(n) / n, "same")[:N]; mix = fx * (1 - 0.5 * baja) * 0.75 + habla[:N]
print("voz/efectos dB", round(20 * np.log10(np.sqrt((habla[:N][baja > .9] ** 2).mean()) / np.sqrt(((fx * .375)[baja > .9] ** 2).mean())), 1))
mix = np.tanh(mix * 1.1) * 0.84; wavfile.write(out + ".wav", SR, (mix * 32767).clip(-32767, 32767).astype(np.int16))
enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0", "-i", out + ".wav", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
for i, p in enumerate(fotos):
    im = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS); t = i / FPS; live = [c for c in caps if c[0] <= t + 1e-6 < c[1]]
    if live: im = im.convert("RGBA"); post._draw_caps(im, live[-1:], t, FPS); im = im.convert("RGB")
    enc.stdin.write(im.tobytes())
enc.stdin.close(); enc.wait(); os.remove(out + ".wav"); print("listo", len(fotos), "cuadros", round(len(fotos) / FPS, 2), "s")
