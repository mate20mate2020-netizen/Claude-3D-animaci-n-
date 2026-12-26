"""Montaje del short del regalo que te devuelve: tramos de coreo_regalo.py + voz + canción + sonidos hechos por código + subtítulos.
Uso (desde town-story-engine): python3 ../herramientas/armar_regalo.py <carpeta> <voz.mp3> <salida.mp4> <cancion.wav>"""
import glob, os, subprocess, sys
import numpy as np
from PIL import Image
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
sys.path.insert(0, "bounce/tools")
import post
base, voz, out, cancion = sys.argv[1:5]
post.STYLES["word_top"] = dict(post.STYLES["word"], base=0.20)           # en el estante van arriba: no tapan los precios
post.STYLES["word"] = dict(post.STYLES["word"], base=0.735)               # letras más abajo: no tapan las caras
SR, FPS, W, H = 48000, 24, 1080, 1920
TR = list("abcdefghijklmnopqrst")
fotos, ini = [], {}
for t in TR:
    ini[t] = len(fotos) / FPS; fotos += sorted(glob.glob(f"{base}/{t}/f/*.png"))
N = int(len(fotos) / FPS * SR); rng = np.random.default_rng(4)
# tramo, segundo, desde, hasta (mp3), velocidad, quién, [(palabra, segundo en el mp3)]
def w(s): return [(p.rsplit("@", 1)[0], float(p.rsplit("@", 1)[1])) for p in s.split()]
V = [("a", 0.04, 0.02, 2.62, 1, "pacu", w("en@.07 este@.18 pueblo@.36 si@1.04 no@1.22 te@1.42 gusta@1.58 tu@1.8 regalo...@2.0")), ("a", 2.55, 2.90, 4.43, 1, "pacu", w("el@2.96 regalo@3.1 te@3.42 devuelve@3.62 a@4.0 vos@4.1")),
     ("b", 0.05, 4.76, 6.94, 1, "pacu", w("soy@4.81 pacu@5.0 y@5.48 anoche@5.8 abrí@6.18 el@6.38 mío@6.5")), ("b", 2.20, 7.08, 8.10, 1, "pacu", w("¡un@7.13 pantalón!@7.28")), ("b", 3.24, 8.20, 9.12, 1, "pacu", w("¡por@8.25 fin!@8.42")),
     ("c", 0.05, 9.49, 10.73, 1, "pacu", w("pero@9.54 era@9.74 rosa...@9.96")), ("c", 1.34, 10.94, 12.12, 1, "pacu", w("y@10.99 con@11.1 brillitos@11.28")),
     ("d", 0.05, 12.44, 13.45, 1, "pacu", w("y@12.49 sin@12.64 querer...@12.86")), ("d", 1.15, 13.77, 14.71, 1, "pacu", w("puse@13.82 una@14.05 cara@14.2")),
     ("e", 0.05, 15.13, 16.38, 1, "pacu", w("el@15.18 pantalón@15.28 me@15.74 miró@15.92")), ("f", 0.10, 16.92, 17.83, 1, "pacu", w("se@16.97 paró@17.08 solo...@17.36")), ("g", 0.15, 18.21, 19.38, 1, "pacu", w("y@18.26 me@18.36 metió@18.44 en@18.72 la@18.82 caja@18.92")),
     ("h", 0.20, 19.64, 20.20, 1, "pacu", w("¡ey!@19.69")), ("h", 0.80, 20.28, 21.18, 1, "pacu", w("¡era@20.33 broma!@20.52")), ("i", 0.05, 21.46, 23.14, 1, "pacu", w("me@21.51 llevó@21.6 a@21.84 la@21.92 tienda@21.98 y@22.34 dijo@22.72")),
     ("j", 0.03, 23.36, 24.47, 1, "pantalon", w("vengo@23.41 a@23.62 devolver@23.74 esto@24.02")), ("j", 1.24, 24.55, 25.32, 0.95, "pantalon", w("está@24.6 fallado@24.8")),
     ("k", 0.30, 25.65, 27.12, 1, "pacu", w("me@25.7 pusieron@25.82 en@26.2 un@26.38 estante@26.52")), ("k", 1.90, 27.50, 28.97, 1, "pacu", w("noventa@27.55 y@27.94 nueve@28.04 centavos@28.26")),
     ("l", 0.08, 29.29, 30.56, 1, "pacu", w("al@29.34 lado@29.46 estaba@29.66 el@29.88 alcalde@30.06")), ("l", 1.46, 30.80, 31.48, 1, "pacu", w("en@30.85 oferta@30.98")), ("l", 2.40, 31.73, 32.61, 1, "pacu", w("¿y@31.78 vos@31.88 qué@31.98 hiciste?@32.1")),
     ("m", 0.03, 32.87, 34.84, 1, "alcalde", w("le@33.36 dije@33.48 feo@33.7 a@34.1 un@34.18 suéter@34.28")), ("n", 0.05, 35.12, 37.18, 1, "pacu", w("y@35.17 de@35.26 repente...@35.36 ¡entró@35.76 mi@36.5 abuela!@36.58")),
     ("o", 0.05, 37.27, 38.64, 1, "pacu", w("¡abuela@37.36 comprame!@37.92")), ("p", 0.20, 38.83, 39.54, 1, "pacu", w("me@38.88 miró...@39.0")), ("p", 1.10, 39.81, 40.75, 1, "pacu", w("miró@39.86 el@40.08 precio...@40.2")),
     ("q", 0.08, 41.00, 41.78, 1, "abuela", w("uy@41.06 no@41.38")), ("q", 1.00, 41.98, 42.78, 1, "abuela", w("muy@42.03 caro@42.28")), ("r", 0.20, 43.08, 44.21, 1, "pacu", w("y@43.13 se@43.26 llevó@43.34 al@43.62 alcalde@43.72")),
     ("s", 0.03, 44.61, 45.78, 1, "pacu", w("¿y@44.66 a@44.74 vos@44.8 qué@44.9 te@45.04 regalaron?@45.16")), ("s", 1.28, 45.94, 46.55, 1, "pacu", w("comentalo@46.0")),
     ("t", 0.05, 46.78, 48.07, 1, "pacu", w("pero@46.83 decí@46.96 que@47.26 te@47.38 gustó...@47.52")), ("t", 1.55, 48.40, 49.64, 1, "pacu", w("porque@48.45 te@48.62 está@48.78 escuchando@48.94"))]
TONO = {"pacu": 1.0, "pantalon": 0.76, "alcalde": 0.86, "abuela": 1.24}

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
def rebote(f=230): return 0.7 * golpe(f * .5, .3) + 0.3 * boing(f, .3)
def magia(): return sum(np.pad(ding(f) * .5, (int(i * .055 * SR), int((5 - i) * .055 * SR))) for i, f in enumerate((1047, 1319, 1568, 2093, 2637, 3136)))
def tension(d=.9): return tono(lambda u: 58 + 5 * u, d, lambda u: np.sin(np.pi * u) ** .6) + .5 * tono(lambda u: 61.5 + 6 * u, d, lambda u: np.sin(np.pi * u) ** .6)
def campanilla(): return np.concatenate([ding(1760)[:int(.16 * SR)], ding(1397)])
cama("amb_house", "a", "i", 0.08); cama("amb_park", "i", "j", 0.09); cama("amb_house", "j", None, 0.08)
for f in range(26, 46, 4): pon(pop(230), "a", f, 0.3)
pon(boing(180), "a", 47, 0.45); pon(fiu(.7, 300, 3000), "a", 48, 0.4); pon(golpe(65, .7), "a", 66, 1.1); pon(wav("wood_knock_1"), "a", 66, 0.5)
for i in range(4): pon(rebote(), "a", 76 + round(i * 5.7), 0.4)
pon(fiu(.4, 500, 5000), "b", 49, 0.4); pon(magia(), "b", 53, 0.5); pon(wav("wood_knock_2"), "b", 66, 0.4)
for f in range(63, 98, 10): pon(pop(500), "b", f, 0.28)
pon(boing(220), "c", 2, 0.35); pon(magia(), "c", 33, 0.5); pon(fiu(.25, 600, 4000), "d", 29, 0.35); pon(triste(), "d", 38, 0.16)
pon(pop(300), "e", 9, 0.4); pon(tension(), "e", 14, 0.7); pon(golpe(70), "e", 18, 0.7)
pon(fiu(.3, 300, 2500), "f", 2, 0.35); pon(golpe(62, .6), "f", 12, 1.1)
pon(fiu(.25, 400, 5000), "g", 6, 0.5); pon(golpe(85, .5), "g", 10, 1.2); pon(boing(260), "g", 11, 0.4); pon(fiu(.6, 300, 2500), "g", 12, 0.45); pon(golpe(70), "g", 26, 0.8); pon(wav("wood_knock_3"), "g", 26, 0.6)
pon(pop(420), "h", 4, 0.45); pon(golpe(75, .5), "h", 33, 1.1); pon(wav("wood_knock_0"), "h", 33, 0.6); pon(wav("wood_knock_1"), "h", 38, 0.35)
for i in range(11): pon(wav("step_concrete_%d" % (i % 5)), "i", 2 + 3.7 * i, 0.5)
pon(wav("ov_switch_0") if os.path.exists("assets/sfx/ov_switch_0.wav") else pop(600), "j", 0, 0.2); pon(golpe(90), "j", 34, 0.6); pon(wav("wood_knock_2"), "j", 34, 0.4)
pon(fiu(.35, 400, 3000), "k", 0, 0.35); pon(golpe(70, .6), "k", 8, 1.0); pon(wav("wood_knock_1"), "k", 8, 0.6); pon(fiu(.25, 500, 4000), "k", 41, 0.3); pon(campanilla(), "k", 46, 0.5); pon(triste(), "k", 66, 0.2)
pon(fiu(.4, 300, 2500), "l", 4, 0.3); pon(campanilla(), "l", 38, 0.4); pon(fiu(.25, 400, 3000), "m", 28, 0.4); pon(golpe(80), "m", 33, 0.7); pon(tension(.6), "m", 34, 0.5)
pon(campanilla(), "n", 0, 0.6); pon(magia(), "n", 40, 0.35)
for i in range(8): pon(wav("step_concrete_%d" % (i % 5)), "n", 2 + 5 * i, 0.4)
for f in range(4, 38, 8): pon(wav("wood_knock_%d" % (f % 5)), "o", f, 0.4)
pon(magia(), "p", 2, 0.3); pon(fiu(.35, 300, 2500), "p", 21, 0.35); pon(tension(.9), "p", 27, 0.4); pon(golpe(75), "q", 1, 0.6); pon(triste(), "q", 27, 0.28)
for i in range(8): pon(wav("step_concrete_%d" % (i % 5)), "r", 1 + 4 * i, 0.4)
pon(pop(500), "s", 1, 0.35); pon(ding(1320), "s", 31, 0.3); pon(fiu(.5, 300, 2500), "t", 32, 0.4); pon(golpe(60, .7), "t", 42, 1.1); pon(tension(1.3), "t", 46, 0.9); pon(golpe(55, .9), "t", 60, 0.9)
fx = fx[:N]

def suaviza(x, n): c = np.cumsum(np.pad(x, (n // 2 + 1, n - n // 2 - 1))); c = np.append(c, c[-1]); return (c[n:n + len(x)] - c[:len(x)]) / n
def nivel(x): n = SR // 50; r = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1)); return np.sqrt((r[r > r.max() * 0.15] ** 2).mean())
habla, baja, caps = np.zeros(N + SR * 3), np.zeros(N + SR * 3), []
for t, s, a, b, v, q, ws in V:
    x = leer(voz, "-ss", str(a), "-to", str(b), "-af", f"highpass=f=70,rubberband=tempo={v}:pitch={TONO[q]}:formant=shifted,acompressor=threshold=0.1:ratio=3:attack=5:release=120")
    x = x / nivel(x) * 0.22; r = int(0.012 * SR); x[:r] *= np.linspace(0, 1, r); x[-r:] *= np.linspace(1, 0, r)
    s0 = ini[t] + s; k = int(s0 * SR); habla[k:k + len(x)] += x; baja[max(0, k - 1200):k + len(x)] = 1
    ts = [s0 + max(0, c - a) / v for _, c in ws] + [s0 + (b - a) / v + 0.05]; caps += [[ts[i], ts[i + 1], p, "word_top" if t in "klp" else "word"] for i, (p, _) in enumerate(ws)]
    print(f"{s0:6.2f} a {s0 + (b - a) / v:6.2f} (tramo hasta {(ini[t] + len(glob.glob(f'{base}/{t}/f/*.png')) / FPS):6.2f}) {q:7s}", " ".join(p for p, _ in ws))
for i in range(len(caps) - 1): caps[i][1] = min(caps[i][1], caps[i + 1][0]) if caps[i + 1][0] > caps[i][0] else caps[i][1]
n = int(0.05 * SR); baja = suaviza(baja, n)[:N]
# canción de fondo: 17 dB por debajo de la voz mientras hablan, un poco más fuerte en los huecos, con final suave
mu = leer(cancion)[:N] if cancion != "sin" else np.full(N, 1e-9); mu = np.pad(mu, (0, N - len(mu))); mu *= 0.22 / np.sqrt((mu[mu != 0] ** 2).mean()); mu[-int(0.7 * SR):] *= np.linspace(1, 0, int(0.7 * SR))
suave = suaviza(baja, int(0.25 * SR))[:N]; mu *= 10 ** ((-13 - 4 * suave) / 20) * (cancion != "sin")
mix = fx * (1 - 0.5 * baja) * 0.75 + mu + habla[:N]
print("voz/musica dB", round(20 * np.log10(np.sqrt((habla[:N][baja > .9] ** 2).mean()) / np.sqrt((mu[baja > .9] ** 2).mean())), 1))
print("voz/efectos dB", round(20 * np.log10(np.sqrt((habla[:N][baja > .9] ** 2).mean()) / np.sqrt(((fx * .375)[baja > .9] ** 2).mean())), 1))
mix = np.tanh(mix * 1.1) * 0.84; wavfile.write(out + ".wav", SR, (mix * 32767).clip(-32767, 32767).astype(np.int16))
enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0", "-i", out + ".wav", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
for i, p in enumerate(fotos):
    im = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS); t = i / FPS; live = [c for c in caps if c[0] <= t + 1e-6 < c[1]]
    if live: im = im.convert("RGBA"); post._draw_caps(im, live[-1:], t, FPS); im = im.convert("RGB")
    enc.stdin.write(im.tobytes())
enc.stdin.close(); enc.wait(); os.remove(out + ".wav"); print("listo", len(fotos), "cuadros", round(len(fotos) / FPS, 2), "s")
