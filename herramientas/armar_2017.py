"""Montaje del short "volvimos al 2017": tramos de coreo_2017.py + voz + canción + sonidos hechos por código + subtítulos.
Uso (desde town-story-engine): python3 ../herramientas/armar_2017.py <carpeta> <voz.mp3> <salida.mp4> <cancion.wav|sin>"""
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
TR = list("abcdefghijklmnopqrstuvw")
fotos, ini = [], {}
for t in TR:
    ini[t] = len(fotos) / FPS; fotos += sorted(glob.glob(f"{base}/{t}/f/*.png"))
N = int(len(fotos) / FPS * SR); rng = np.random.default_rng(4)
# la voz va entera, en el segundo 0: los tramos ya están cortados sobre ella. Palabras con su segundo en el mp3
PAL = """en@.00 este@.16 pueblo@.36 le@.68 pegué@.88 tan@1.22 fuerte@1.56 al@1.96 año@2.18 nuevo...@2.34 que@3.02 volvimos@3.24 al@3.6 2017@3.78 .@4.4
me@5.4 desperté@5.6 y@6.4 el@6.66 cartel@6.8 decía@7.1 .@7.6 feliz@8.14 2017@8.34 .@9.2 salí@10.06 a@10.3 la@10.38 calle@10.52 y@11.0 todos@11.16 tenían@11.56 un@11.9 spinner@12.08 en@12.38 la@12.6 mano@12.68 .@13.0
el@13.36 panadero@13.46 .@14.1 el@14.4 policía@14.48 .@15.15 ¡hasta@15.4 el@15.6 perro!@15.82 .@16.4 le@17.12 dije@17.38 hola@17.58 a@17.86 mi@17.94 vecino@18.04 y@18.56 me@18.76 contestó@18.86 con@19.34 un@19.52 dab@19.66 .@20.1
fui@20.52 a@20.72 la@20.8 escuela@20.88 y@21.5 nadie@21.74 estudiaba@22.08 .@22.8 estaban@23.16 todos@23.46 tirando@23.76 botellas@24.16 para@24.62 que@24.82 cayeran@24.94 paradas@25.3 .@25.85 y@26.2 la@26.34 profesora@26.46 hacía@27.02 slime@27.26 .@27.85
entonces@28.2 les@28.56 conté@28.94 que@29.36 yo@29.5 venía@29.66 del@30.0 futuro@30.16 .@30.75 me@31.1 preguntaron@31.26 .@31.95 ¿y@32.24 en@32.34 el@32.46 2027@32.56 ya@33.4 hay@33.7 autos@33.98 voladores?@34.22 .@34.85
les@35.24 dije@35.42 que@35.64 no@35.84 .@36.1 que@36.48 gritamos@36.62 seis@37.08 siete@37.92 .@38.5 se@38.88 quedaron@39.1 todos@39.46 callados@39.76 .@40.45 y@40.78 el@40.9 alcalde@41.0 dijo@41.38 .@41.8 mejor@42.16 quédate@42.5 acá@42.9 .@43.2
pero@43.54 yo@43.72 tenía@43.94 que@44.38 volver@44.58 .@45.1 así@45.36 que@45.54 giré@45.7 mil@45.92 spinners@46.28 a@46.8 la@46.9 vez@46.98 y@47.3 se@47.48 abrió@47.58 un@47.82 portal@47.92 .@48.3 salté@48.7 .@49.15 caí@49.46 en@49.76 mi@49.86 pueblo@49.98 y@50.5 miré@50.74 el@50.92 cartel@51.04 .@51.5 decía@51.88 .@52.4 feliz@52.86 2007@53.06 .@54.0"""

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
cama("amb_park", "a", "e", 0.07); cama("amb_street", "e", "j", 0.09); cama("amb_school_hall", "j", "m", 0.10); cama("amb_park", "m", None, 0.07)
def giro(d, f=34): t = T(d); return ruido(d, 900, 6500, lambda u: np.sin(np.pi * u) ** 0.4) * (0.55 + 0.45 * np.sin(2 * np.pi * f * t))       # zumbido de spinner
def ficha(): return golpe(110, .12)
def grillo(): return np.concatenate([np.concatenate([tono(lambda u: 4300 + 0 * u, .035, lambda u: np.sin(np.pi * u)), np.zeros(int(.022 * SR))]) for _ in range(4)])
def portal(d): return tono(lambda u: 90 + 160 * u + 14 * np.sin(2 * np.pi * 7 * u * d), d, lambda u: np.sin(np.pi * u) ** .5) + .5 * ruido(d, 200, 2600, lambda u: np.sin(np.pi * u) ** .6)
def chicos(d=.9): t = T(d); return sum(tono(lambda u, f=f: f * (1 + .25 * np.sin(np.pi * u)), d, lambda u: np.sin(np.pi * u) ** .8) for f in (520, 610, 700, 790)) / 4 + .25 * ruido(d, 900, 3500, lambda u: np.sin(np.pi * u))
pon(tension(.9), "a", 6, 0.8); pon(fiu(.35, 400, 3500), "a", 29, 0.6); pon(golpe(58, .8), "a", 37, 1.4); pon(wav("metal_heavy_1"), "a", 37, 0.6)
for i in range(16): pon(ficha(), "a", 39 + 2 * i, 0.25)
for i in range(10): pon(ficha(), "b", 2 * i, 0.32)
pon(golpe(80, .5), "b", 21, 1.1); pon(ding(1320), "b", 21, 0.45); pon(fiu(.6, 300, 2500), "b", 34, 0.4); pon(golpe(65, .6), "b", 49, 1.0)
pon(campanilla(), "c", 2, 0.25); pon(pop(320), "c", 13, 0.35); pon(tension(1.2), "d", 14, 0.4); pon(magia(), "d", 38, 0.4); pon(boing(200), "d", 58, 0.45)
for i in range(6): pon(wav("step_concrete_%d" % (i % 5)), "e", 1 + 7 * i, 0.4)
pon(giro(3.1), "e", 2, 0.20); pon(boing(230), "e", 64, 0.3)
pon(pop(420), "f", 0, 0.4); pon(giro(.95), "f", 2, 0.24); pon(pop(480), "g", 0, 0.4); pon(giro(.95, 40), "g", 2, 0.24); pon(pop(560), "h", 0, 0.4); pon(giro(1.6, 46), "h", 2, 0.20); pon(boing(180), "h", 14, 0.5)
pon(fiu(.25, 400, 3000), "i", 48, 0.35); pon(golpe(66, .6), "i", 59, 1.1); pon(magia(), "i", 60, 0.35)
for f in (2, 9, 15, 22, 29, 37, 43, 51, 57): pon(fiu(.3, 500, 4000), "j", f, 0.22); pon(wav("ui_drop_%d" % (f % 4)), "j", f + 8, 0.16)
for f, g in ((19, .5), (36, .5), (56, .8)): pon(wav("wood_knock_%d" % (f % 5)), "k", f, g); pon(golpe(140, .15), "k", f, g)
pon(fiu(.6, 400, 4000), "k", 4, 0.3); pon(fiu(.7, 400, 4000), "k", 18, 0.3); pon(fiu(1.1, 400, 4500), "k", 28, 0.4); pon(magia(), "k", 57, 0.4); pon(chicos(), "k", 58, 0.35)
for f in (3, 13, 27, 38): pon(boing(120 + 3 * f, .45), "l", f, 0.32); pon(ruido(.3, 200, 1500, lambda u: np.sin(np.pi * u)), "l", f, 0.25)
pon(magia(), "m", 38, 0.35); pon(pop(380), "n", 46, 0.5); pon(magia(), "n", 48, 0.4); pon(fiu(1.6, 200, 1600), "n", 54, 0.35)
for i in range(4): pon(fiu(.12, 600, 3000), "o", 4 + 5 * i, 0.2)
pon(triste(), "o", 8, 0.13); pon(ding(1047), "p", 14, 0.5); pon(golpe(100, .2), "p", 14, 0.6); pon(ding(1320), "p", 34, 0.5); pon(golpe(100, .2), "p", 34, 0.6)
for f in (3, 14, 40): pon(grillo(), "q", f, 0.16)
pon(wav("wood_knock_2"), "q", 31, 0.55); pon(golpe(75), "r", 8, 0.7); pon(tension(.8), "r", 34, 0.35)
pon(giro(1.8), "s", 2, 0.18); pon(tension(1.0), "s", 16, 0.6); pon(ding(1568), "s", 22, 0.25)
pon(golpe(62, .6), "t", 8, 1.0); pon(giro(3.2, 28), "t", 6, 0.34); pon(giro(2.4, 50), "t", 26, 0.28); pon(portal(1.5), "t", 50, 0.7); pon(golpe(50, .9), "t", 54, 1.2)
pon(portal(1.0), "u", 0, 0.5); pon(fiu(.35, 400, 4000), "u", 5, 0.6); pon(golpe(70, .4), "u", 15, 0.8); pon(magia(), "u", 15, 0.3)
pon(fiu(.4, 300, 2500), "v", 0, 0.5); pon(golpe(52, .9), "v", 9, 1.3); pon(wav("bodyfall_1"), "v", 9, 0.7); pon(pop(420), "v", 28, 0.3); pon(tension(1.0), "v", 40, 0.5)
for i in range(18): pon(ficha(), "w", 2 * i, 0.30)
pon(golpe(70, .7), "w", 37, 1.2); pon(ding(1047), "w", 37, 0.5); pon(boing(180), "w", 54, 0.45); pon(triste(), "w", 57, 0.18)
fx = fx[:N]

def suaviza(x, n): c = np.cumsum(np.pad(x, (n // 2 + 1, n - n // 2 - 1))); c = np.append(c, c[-1]); return (c[n:n + len(x)] - c[:len(x)]) / n
def nivel(x): n = SR // 50; r = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1)); return np.sqrt((r[r > r.max() * 0.15] ** 2).mean())
habla, baja, caps = np.zeros(N + SR * 3), np.zeros(N + SR * 3), []
x = leer(voz, "-ss", "0", "-to", "600", "-af", "highpass=f=70,acompressor=threshold=0.1:ratio=3:attack=5:release=120")[:N]
x = x / nivel(x) * 0.22; habla[:len(x)] = x; q = [(p.rsplit("@", 1)[0], float(p.rsplit("@", 1)[1])) for p in PAL.split()]
for i, (p, a) in enumerate(q[:-1]):
    if p != ".": caps.append([a, q[i + 1][1], p, "word"]); baja[int(a * SR):int(q[i + 1][1] * SR)] = 1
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
