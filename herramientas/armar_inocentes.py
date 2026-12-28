"""Montaje del short "las bromas se hacen realidad": tramos de coreo_inocentes.py + voz + canción + sonidos hechos por código + subtítulos.
Uso (desde town-story-engine): python3 ../herramientas/armar_inocentes.py <carpeta> <voz.mp3> <salida.mp4> <cancion.wav|sin>"""
import glob, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
sys.path.insert(0, "bounce/tools")
import post
base, voz, out, cancion = sys.argv[1:5]
post.STYLES["word_top"] = dict(post.STYLES["word"], base=0.20)           # con el alcalde en boxer van arriba: no tapan los patitos
post.STYLES["word"] = dict(post.STYLES["word"], base=0.735)               # letras más abajo: no tapan las caras
SR, FPS, W, H = 48000, 24, 1080, 1920
TR = list("abcdefghijklmnopqrstuv")
fotos, ini = [], {}
for t in TR:
    ini[t] = len(fotos) / FPS; fotos += sorted(glob.glob(f"{base}/{t}/f/*.png"))
N = int(len(fotos) / FPS * SR); rng = np.random.default_rng(4)
# la voz va entera, en el segundo 0: los tramos ya están cortados sobre ella. Palabras con su segundo en el mp3
PAL = """en@.00 este@.18 pueblo@.38 .@.85 hoy@1.0 .@1.45 todas@1.8 las@2.0 bromas@2.28 se@2.6 hacen@2.82 realidad@3.02 .@3.5
le@4.06 dije@4.26 a@4.44 mi@4.54 vecino@4.6 .@5.1 tenés@5.42 una@5.66 araña@5.82 en@6.08 la@6.18 cabeza@6.26 .@6.75 y@7.5 apareció@7.7 .@8.3 ¡gigante!@8.42 .@9.55
le@10.06 dije@10.26 al@10.42 alcalde@10.56 .@11.05 ¡se@11.34 te@11.46 cayó@11.62 el@11.82 pantalón!@11.9 .@12.55 y@13.06 se@13.34 le@13.48 cayó@13.62 .@14.15 con@14.4 toda@14.56 la@15.0 plaza@15.22 mirando@15.52 .@16.05
en@16.54 la@16.7 escuela@16.78 grité@16.98 .@17.5 ¡el@17.78 profe@17.92 es@18.3 una@18.36 gallina!@18.5 .@19.12 y@19.42 puso@19.52 un@19.8 huevo@20.04 .@20.52 arriba@20.88 de@21.22 mi@21.48 examen@21.6 .@22.15 me@22.52 empezó@22.74 a@23.18 gustar@23.28 .@24.1
entonces@24.5 le@24.9 dije@25.2 a@25.36 mi@25.48 abuela@25.54 .@25.9 ¡me@26.2 comí@26.32 todo@26.6 no@27.2 quiero@27.32 más!@27.54 .@27.95 y@28.26 ella@28.38 me@28.52 contestó@28.7 .@29.28 ah@29.7 ¿sí?@29.94 .@30.18 entonces@30.52 hoy@30.9 no@31.4 cocino@31.6 nunca@32.04 más@32.42 .@33.1
¡era@33.4 broma@33.56 abuela!@34.0 .@34.4 ¡era@34.64 broma!@34.8 .@35.4 pero@35.82 ya@36.02 era@36.22 tarde@36.36 .@36.8 la@37.26 cocina@37.38 desapareció@37.76 .@38.55 todo@39.06 el@39.22 pueblo@39.42 se@39.68 puso@39.88 a@40.12 llorar@40.2 .@40.6 ¡hasta@40.88 la@41.16 araña!@41.36 .@41.9
así@42.32 que@42.5 pensé@42.64 rápido@42.94 y@43.5 grité@43.7 la@43.96 mejor@44.12 broma@44.54 de@44.96 todas@45.12 .@45.6 ¡hoy@45.9 es@46.14 el@46.28 cumpleaños@46.4 de@46.92 todos!@47.08 .@47.6 y@47.86 empezaron@48.0 a@48.52 llover@48.62 tortas@48.84 .@49.55
y@49.88 a@50.0 vos@50.06 que@50.4 estás@50.56 mirando@50.72 esto@51.1 .@51.5 tenés@51.8 algo@52.12 atrás@52.32 .@52.9 ¡que@53.76 la@53.98 inocencia@54.12 te@54.62 valga!@54.78 .@55.25"""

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
cama("amb_park", "a", "b", .07); cama("amb_street", "b", "d", .09); cama("amb_park", "d", "f", .07); cama("amb_school_hall", "f", "h", .10); cama("amb_park", "h", "i", .07); cama("amb_park", "n", None, .07)
def giro(d, f=34): t = T(d); return ruido(d, 900, 6500, lambda u: np.sin(np.pi * u) ** 0.4) * (0.55 + 0.45 * np.sin(2 * np.pi * f * t))       # zumbido de spinner
def ficha(): return golpe(110, .12)
def grillo(): return np.concatenate([np.concatenate([tono(lambda u: 4300 + 0 * u, .035, lambda u: np.sin(np.pi * u)), np.zeros(int(.022 * SR))]) for _ in range(4)])
def portal(d): return tono(lambda u: 90 + 160 * u + 14 * np.sin(2 * np.pi * 7 * u * d), d, lambda u: np.sin(np.pi * u) ** .5) + .5 * ruido(d, 200, 2600, lambda u: np.sin(np.pi * u) ** .6)
def chicos(d=.9): t = T(d); return sum(tono(lambda u, f=f: f * (1 + .25 * np.sin(np.pi * u)), d, lambda u: np.sin(np.pi * u) ** .8) for f in (520, 610, 700, 790)) / 4 + .25 * ruido(d, 900, 3500, lambda u: np.sin(np.pi * u))
def patitas(d=.5):                                                        # patas de araña
    y = np.zeros(int((d + .1) * SR))
    for i in range(int(d / .06)): g = golpe(260 + 40 * (i % 3), .05); k = int(i * .06 * SR); y[k:k + len(g)] += g
    return y
def cacareo(): return np.concatenate([np.tanh(3 * tono(lambda u, f=f: f * (1 + .35 * np.sin(np.pi * u)), d, lambda u: np.sin(np.pi * u) ** .5)) * g for f, d, g in ((520, .07, .5), (0, .05, 0), (540, .07, .5), (0, .05, 0), (560, .07, .5), (0, .04, 0), (760, .30, .9))])
def llanto(d, f=600): return tono(lambda u: f * (1 + .10 * np.sin(2 * np.pi * 3.2 * d * u) - .15 * u), d, lambda u: np.sin(np.pi * u) ** .4) * (.6 + .4 * np.sin(2 * np.pi * 6 * T(d)))
def soplo(): return np.concatenate([tono(lambda u: 420 + 260 * u, .12, lambda u: np.sin(np.pi * u) ** .3), ruido(.35, 800, 6000, lambda u: np.exp(-4 * u)) * .5])
def corneta(): return np.tanh(2.5 * tono(lambda u: 380 + 260 * np.sin(np.pi * u), .5, lambda u: np.sin(np.pi * u) ** .3)) * .6
pon(patitas(1.6), "a", 6, .35); pon(patitas(1.4), "a", 50, .3); pon(boing(210), "a", 26, .22); pon(cacareo(), "a", 78, .22)
pon(fiu(.25, 400, 3000), "b", 30, .3)
pon(pop(620), "c", 9, .5); pon(ding(1568), "c", 10, .25); pon(patitas(.7), "c", 18, .3); pon(tono(lambda u: 90 + 420 * u ** 1.5, .4, lambda u: np.sin(np.pi * u) ** .5), "c", 34, .5); pon(golpe(50, .9), "c", 37, 1.4); pon(patitas(1.2), "c", 44, .35)
pon(fiu(.25, 400, 3000), "d", 26, .35)
pon(tono(lambda u: 900 - 620 * u, .35, lambda u: np.sin(np.pi * u) ** .5), "e", 5, .4); pon(golpe(85, .4), "e", 12, 1.0); pon(boing(170), "e", 26, .4); pon(chicos(1.0), "e", 34, .25); pon(chicos(1.1), "e", 58, .22)
pon(wav("wood_knock_1"), "f", 7, .6); pon(golpe(120, .2), "f", 7, .6); pon(fiu(.25, 400, 3000), "f", 24, .35)
pon(pop(300), "g", 0, .6); pon(magia(), "g", 0, .35); pon(cacareo(), "g", 3, .5); pon(fiu(.35, 400, 3500), "g", 23, .35); pon(pop(240), "g", 33, .8); pon(golpe(110, .2), "g", 40, .5); pon(cacareo(), "g", 57, .4)
pon(tension(1.5), "h", 2, .5)
pon(boing(190, .4), "i", 66, .2); pon(golpe(70), "i", 78, .6)
pon(golpe(55, .8), "j", 0, .8); pon(tension(2.4), "j", 24, .5); pon(golpe(50, .9), "j", 56, 1.2); pon(tension(2.4), "j", 62, .5); pon(golpe(48, 1.0), "j", 110, 1.2)
pon(golpe(90, .3), "k", 8, .7); pon(wav("bodyfall_1"), "k", 8, .5); pon(llanto(1.6, 700), "k", 16, .12)
pon(ruido(1.7, 40, 260, lambda u: .4 + .6 * u), "l", 0, .9); pon(patitas(1.6), "l", 2, .4); pon(fiu(1.6, 200, 3000), "l", 4, .4)
pon(pop(260), "m", 0, 1.0); pon(golpe(50, .9), "m", 0, 1.3); pon(magia(), "m", 0, .3); pon(grillo(), "m", 14, .16); pon(grillo(), "m", 28, .16)
for f_, q_ in ((620, 0), (520, 6), (740, 12)): pon(llanto(1.4, f_), "n", q_, .13)
pon(wav("water_splash_1") if os.path.exists("assets/sfx/water_splash_1.wav") else ruido(.5, 300, 3000, lambda u: np.exp(-5 * u)), "n", 2, .25)
pon(llanto(1.3, 230), "o", 1, .45); pon(patitas(.6), "o", 0, .25)
pon(ding(1568), "p", 29, .5); pon(magia(), "p", 30, .35); pon(golpe(95, .3), "p", 37, .6); pon(tension(1.0), "p", 58, .35)
pon(golpe(60, .6), "q", 4, .9); pon(pop(420), "q", 30, .6); pon(magia(), "q", 30, .45); pon(corneta(), "q", 34, .35); pon(chicos(.9), "q", 32, .35)
for i in range(15): pon(golpe(120 + 7 * (i % 4), .2) + .4 * np.pad(pop(300 + 30 * (i % 5)), (0, int(.2 * SR) - int(.13 * SR))), "r", 1 + 3 * i, .35)
pon(chicos(1.6), "r", 2, .3); pon(corneta(), "r", 24, .28)
pon(fiu(.25, 400, 3000), "s", 4, .35); pon(ding(1320), "s", 30, .2)
pon(tension(1.3), "t", 2, .8); pon(patitas(.7), "t", 8, .3); pon(golpe(48, 1.0), "t", 24, 1.0)
pon(corneta(), "u", 28, .4); pon(magia(), "u", 28, .35); pon(golpe(52, .8), "u", 54, 1.2); pon(boing(170), "u", 56, .45)
for f_, y_ in ((1, 420), (6, 520), (11, 660)): pon(pop(y_), "v", f_, .6)
pon(magia(), "v", 11, .45); pon(corneta(), "v", 14, .35); pon(chicos(1.7), "v", 4, .35); pon(cacareo(), "v", 30, .25)
fx = fx[:N]

def suaviza(x, n): c = np.cumsum(np.pad(x, (n // 2 + 1, n - n // 2 - 1))); c = np.append(c, c[-1]); return (c[n:n + len(x)] - c[:len(x)]) / n
def nivel(x): n = SR // 50; r = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1)); return np.sqrt((r[r > r.max() * 0.15] ** 2).mean())
habla, baja, caps = np.zeros(N + SR * 3), np.zeros(N + SR * 3), []
x = leer(voz, "-ss", "0", "-to", "600", "-af", "highpass=f=70,acompressor=threshold=0.1:ratio=3:attack=5:release=120")[:N]
x = x / nivel(x) * 0.22; habla[:len(x)] = x; q = [(p.rsplit("@", 1)[0], float(p.rsplit("@", 1)[1])) for p in PAL.split()]
for i, (p, a) in enumerate(q[:-1]):
    if p != ".": caps.append([a, q[i + 1][1], p, "word_top" if 13.6 <= a < 16.3 else "word"]); baja[int(a * SR):int(q[i + 1][1] * SR)] = 1
for i in range(len(caps) - 1): caps[i][1] = min(caps[i][1], caps[i + 1][0]) if caps[i + 1][0] > caps[i][0] else caps[i][1]
n = int(0.05 * SR); baja = suaviza(baja, n)[:N]
# canción de fondo: 17 dB por debajo de la voz mientras hablan, un poco más fuerte en los huecos, con final suave
mu = leer(cancion)[:N] if cancion != "sin" else np.full(N, 1e-9); mu = np.pad(mu, (0, N - len(mu))); mu *= 0.22 / np.sqrt((mu[mu != 0] ** 2).mean()); mu[-int(0.7 * SR):] *= np.linspace(1, 0, int(0.7 * SR))
suave = suaviza(baja, int(0.25 * SR))[:N]; mu *= 10 ** ((-13 - 4 * suave) / 20) * (cancion != "sin")
mix = fx * (1 - 0.5 * baja) * 0.75 + mu + habla[:N]
print("voz/musica dB", round(20 * np.log10(np.sqrt((habla[:N][baja > .9] ** 2).mean()) / np.sqrt((mu[baja > .9] ** 2).mean())), 1))
print("voz/efectos dB", round(20 * np.log10(np.sqrt((habla[:N][baja > .9] ** 2).mean()) / np.sqrt(((fx * .375)[baja > .9] ** 2).mean())), 1))
mix = np.tanh(mix * 1.3) * 0.88; wavfile.write(out + ".wav", SR, (mix * 32767).clip(-32767, 32767).astype(np.int16))
_f = {}
def letra(tam):
    if tam not in _f: _f[tam] = ImageFont.truetype("assets/fonts/Fredoka-var.ttf", tam); _f[tam].set_variation_by_axes([700, 100])
    return _f[tam]
def cartel(im, f):                                                       # cartel final en el cielo: cada línea entra con un salto y después se mece
    for txt, f0, y, tam, col in (("¡FELIZ DÍA", 1, .115, 154, (255, 255, 255)), ("DE LOS", 6, .182, 104, (255, 255, 255)), ("INOCENTES!", 11, .250, 154, (255, 214, 40))):
        if f < f0: continue
        u = min(1, (f - f0 + 1) / 6); e = 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2; e *= 1 + .015 * np.sin((f + f0) * .45)
        c = Image.new("RGBA", (W, 340)); d = ImageDraw.Draw(c)
        d.text((W // 2 + 5, 182), txt, font=letra(tam), fill=(0, 0, 0, 120), anchor="mm", stroke_width=17, stroke_fill=(0, 0, 0, 120))
        d.text((W // 2, 170), txt, font=letra(tam), fill=col, anchor="mm", stroke_width=15, stroke_fill=(20, 12, 30))
        c = c.rotate(1.6 * np.sin(f * .22 + f0), Image.BICUBIC).resize((max(1, int(W * e)), max(1, int(340 * e))), Image.LANCZOS)
        im.alpha_composite(c.crop((max(0, (c.width - W) // 2), 0, max(0, (c.width - W) // 2) + min(W, c.width), c.height)), (max(0, (W - c.width) // 2), max(0, int(H * y - c.height / 2))))
    return im
enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0", "-i", out + ".wav", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
for i, p in enumerate(fotos):
    im = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS); t = i / FPS; live = [c for c in caps if c[0] <= t + 1e-6 < c[1]]
    if live: im = im.convert("RGBA"); post._draw_caps(im, live[-1:], t, FPS); im = im.convert("RGB")
    fv = i - round(ini["v"] * FPS)
    if fv >= 0: im = cartel(im.convert("RGBA"), fv).convert("RGB")
    enc.stdin.write(im.tobytes())
enc.stdin.close(); enc.wait(); os.remove(out + ".wav"); print("listo", len(fotos), "cuadros", round(len(fotos) / FPS, 2), "s")
