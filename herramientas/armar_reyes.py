"""Montaje del Short de los Reyes Magos: tramos de coreo_reyes.py + voz (acortar_pausas.py) + sonidos hechos por código + letras. Sin música.
Uso (desde town-story-engine): python3 ../herramientas/armar_reyes.py <carpeta> <voz.wav> <salida.mp4> <palabras.json> [cancion.wav|sin] [video ya armado]"""
import glob, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
sys.path.insert(0, "bounce/tools")
import post
base, voz, out, palabras = sys.argv[1:5]
cancion, imagen = (sys.argv[5:7] + ["sin", ""])[:2] if len(sys.argv) > 5 else ("sin", "")   # opcional: <cancion.wav> <video ya armado: usa su imagen y solo cambia el sonido>
post.STYLES["word_top"] = dict(post.STYLES["word"], base=0.20)           # con el alcalde en boxer van arriba: no tapan los patitos
post.STYLES["word"] = dict(post.STYLES["word"], base=0.80)               # letras más abajo: no tapan las caras
SR, FPS, W, H = 48000, 24, 1080, 1920
TR = list("abcdefghijklmnopqrstu")
fotos, ini = [], {}
for t in TR:
    ini[t] = len(fotos) / FPS; fotos += sorted(glob.glob(f"{base}/{t}/f/*.png"))
N = int(len(fotos) / FPS * SR); rng = np.random.default_rng(4)
# el texto de las letras es el del guion; el segundo de cada palabra sale de palabras.json (mismo orden)
GUION = """En este pueblo / los Reyes Magos / te dejan un regalo / del tamaño / de tu zapato / Mi hermanito / dejó una sandalia / y le tocó un caramelo / El alcalde dejó un bote / ¡Es mi zapato de verano! / Y yo / yo ni siquiera tengo zapatos / Pero en la playa / encontré una bota gigante / ¡La puse en el medio / de la plaza! /
A la medianoche / llegaron los Reyes / Miraron la bota / y salieron corriendo / ¿Y mi regalo? / Entonces tembló / todo el pueblo / ¿Quién tiene mi bota? / Fue mi hermanito / ¿Y vos, / qué zapato dejarías?"""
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
def mar(d): t = T(d); return ruido(d, 150, 2200, lambda u: 1 + 0 * u) * (.35 + .65 * np.sin(np.pi * t / 2.6) ** 2)
def gaviota(): return np.concatenate([tono(lambda u: 1500 - 500 * u + 90 * np.sin(2 * np.pi * 14 * u), .22, lambda u: np.sin(np.pi * u) ** .6), np.zeros(int(.07 * SR))] * 2)
def splash(d=.8): return ruido(d, 300, 6500, lambda u: np.exp(-4.5 * u) * np.minimum(1, u * 40)) + .6 * golpe(60, d)[:int(d * SR)]
def pisada(): g = golpe(34, 1.5); return np.tanh(2.2 * g) + .5 * ruido(1.5, 40, 500, lambda u: np.exp(-5 * u))
def temblor(d): return ruido(d, 28, 170, lambda u: np.sin(np.pi * u) ** .4) * (.7 + .3 * np.sin(2 * np.pi * 11 * T(d)))
def tramos_mar(desde, hasta): a, b = ini[desde], ini[hasta]; pon(mar(b - a), desde, 0, .10)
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

def tic(f=2600): return tono(lambda u: f + 0 * u, .035, lambda u: np.exp(-6 * u)) + .5 * ruido(.035, 1500, 7000, lambda u: np.exp(-9 * u))
def crujido(d=.7, f=210): t = T(d); return np.tanh(3 * tono(lambda u: f * (1 + .5 * u + .06 * np.sin(2 * np.pi * 23 * u * d)), d, lambda u: np.sin(np.pi * u) ** .5) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 31 * t)))) * .6
def agujas(d):
    y = np.zeros(int((d + .1) * SR))
    for i in range(int(d / .15)): g = tic(3400 + 500 * (i % 2)); k = int(i * .15 * SR); y[k:k + len(g)] += g
    return y
def ruedas(d): return ruido(d, 120, 900, lambda u: np.sin(np.pi * u) ** .3) * (.6 + .4 * np.sin(2 * np.pi * 13 * T(d)))
def campanada(f=330, d=1.6): return sum(tono(lambda u, q=q: f * q + 0 * u, d, lambda u, q=q: np.exp(-(3 + q) * u)) / q for q in (1, 2.0, 2.76, 5.4)) / 2
def marcha(): return np.concatenate([np.tanh(2 * (tono(lambda u: f + 0 * u, d, lambda u: np.minimum(1, u * 12) * (1 - u) ** .3) + .5 * tono(lambda u: 1.5 * f + 0 * u, d, lambda u: (1 - u) ** .3))) * .5 for f, d in ((392, .14), (392, .10), (523, .42))])
def cambio(t, f, g=.5): pon(pop(300), t, f, g); pon(magia(), t, f, g * .8)
def sentada(t, f, g=.7): pon(golpe(105, .25), t, f, g); pon(wav("wood_knock_1"), t, f, g * .5)
C = lambda t, s: int(round((s - ini[t]) * FPS))                           # segundo de la voz -> cuadro del tramo
def moneditas(d=1.2):
    y = np.zeros(int((d + .6) * SR))
    for i in range(46): g_ = ding(rng.uniform(1900, 3600)) * rng.uniform(.2, .7); q = int(d * SR * (i / 46) ** 1.3); y[q:q + len(g_)] += g_[:len(y) - q]
    return y / abs(y).max()
def papeles(d=1.1): return ruido(d, 1800, 8000, lambda u: (1 - u) ** 1.2 * np.minimum(1, u * 14)) * (.55 + .45 * np.sin(2 * np.pi * 21 * T(d)))
def splat(): return ruido(.16, 150, 1800, lambda u: np.exp(-6 * u)) + .5 * golpe(120, .16)[:int(.16 * SR)]
def correteo(d=1.4):
    y = np.zeros(int((d + .1) * SR))
    for i in range(int(d / .022)): g_ = tic(rng.uniform(1500, 3200)) * rng.uniform(.2, .6); q = int(i * .022 * SR); y[q:q + len(g_)] += g_
    return y
def pufs(n=14, d=.6):
    y = np.zeros(int((d + .3) * SR))
    for i in range(n): g_ = pop(rng.uniform(240, 620)) * .6; q = int(rng.uniform(0, d) * SR); y[q:q + len(g_)] += g_
    return y
def crack(): p = wav("plate_1"); return np.pad(ruido(.3, 1500, 9000, lambda u: np.exp(-7 * u)), (0, max(0, len(p) - int(.3 * SR))))[:len(p)] * .8 + p
def rugido(d=.9, f=88): return np.tanh(3 * tono(lambda u: f * (1 + .5 * np.sin(np.pi * u) + .05 * np.sin(2 * np.pi * 27 * d * u)), d, lambda u: np.sin(np.pi * u) ** .5)) * .5 + .35 * ruido(d, 120, 1600, lambda u: np.sin(np.pi * u) ** .6) * (.6 + .4 * np.sin(2 * np.pi * 24 * T(d)))
def mordida(): return np.concatenate([ruido(.05, 900, 6000, lambda u: np.exp(-6 * u)), golpe(130, .2)])
def glup(): return np.concatenate([tono(lambda u: 210 - 90 * u, .13, lambda u: np.sin(np.pi * u)), tono(lambda u: 120 + 260 * u, .12, lambda u: np.sin(np.pi * u))])
def toc(g=1.0): y = wav("wood_knock_1") * .8; z = golpe(120, .22); y[:min(len(y), len(z))] += z[:min(len(y), len(z))] * .8; return y * g
def pasos(t, n, cada=3, g=.35, s_="step_tile_%d"): [pon(wav(s_ % (i % 5)), t, 1 + cada * i, g) for i in range(n)]
def pelotazo(f=150): return golpe(f, .22) + .4 * boing(f * 1.4, .22)
def salto(f=70): return golpe(f, .5)
cama("amb_park", "a", "e", .06); cama("amb_park", "g", "h", .06); cama("amb_park", "j", "k", .06); tramos_mar("e", "g"); tramos_mar("h", "j"); [pon(grillo(), t, f, .05) for t in "kmo" for f in (0, 13)]
# a, b: caen los Reyes y los regalos
pon(fiu(.35, 300, 3000), "a", 0, .5); [pon(golpe(62, .5), "a", f, .9) for f in (3, 5, 8)]; pon(magia(), "a", 9, .3); [pon(golpe(150, .15), "a", f, .4) for f in (9, 10, 12, 13, 14, 17)]; pon(chicos(1.1), "a", 10, .16)
g = [C("b", v) for v in (2.62, 3.24, 4.02)]; pon(pop(620), "b", g[0], .5); pon(ding(1568), "b", g[0], .2); pon(golpe(120, .3), "b", g[1], .8); pon(pop(400), "b", g[1], .4); pon(fiu(.35, 200, 2400), "b", g[2] - 7, .5); pon(golpe(44, 1.0), "b", g[2], 1.4); pon(wav("wood_knock_1"), "b", g[2], .5); pon(crujido(.3, 120), "b", g[2] + 6, .2)
# c, d: la sandalia y el caramelo
f1 = C("c", 6.2); [pon(golpe(210, .08), "c", f, .2) for f in range(6, f1 - 4, 4)]; pon(golpe(160, .15), "c", f1 + 1, .5); pon(ding(1319), "c", f1 + 8, .2)
f1 = C("d", 7.95); pon(tono(lambda u: 1500 - 900 * u, .35, lambda u: np.sin(np.pi * u) ** .5), "d", f1 - 9, .12); pon(ding(2093), "d", f1, .5); pon(pop(700), "d", f1, .4); pon(grillo(), "d", f1 + 9, .16)
# e, f: el bote
f1 = C("e", 9.52); pon(gaviota(), "e", 2, .07); pon(fiu(.35, 200, 2400), "e", f1 - 8, .4); pon(splash(1.0), "e", f1, 1.0); pon(golpe(55, .6), "e", f1, .8)
[(pon(splash(.45), "f", f, .4), pon(boing(210, .3), "f", f, .25)) for f in range(9, 45, 9)]
# g: descalzo
f1 = C("g", 12.42); [pon(golpe(240, .07), "g", f1 + 9 + 4 * i, .22) for i in range(4)]; pon(boing(260, .35), "g", f1 + 7, .25); pon(triste(), "g", C("g", 13.35), .16)
# h, i, j: la bota gigante
f1 = C("h", 15.0); [pon(wav("cloth_%d" % (1 + i % 3)), "h", 5 * i, .2) for i in range(4)]; pon(pop(500), "h", f1 + 2, .5); pon(tension(.35), "h", f1 + 1, .4)
pon(golpe(42, 1.1), "i", 0, 1.1); pon(magia(), "i", 2, .4); [pon(boing(230, .25), "i", 5 + 10 * i, .2) for i in range(3)]; pon(gaviota(), "i", 12, .06)
f1 = C("j", 17.95); pon(ruido(f1 / 24, 90, 900, lambda u: np.sin(np.pi * u) ** .3) * (.6 + .4 * np.sin(2 * np.pi * 9 * T(f1 / 24))), "j", 0, .55); pon(golpe(50, .8), "j", f1, 1.1); pon(ding(1568), "j", f1 + 8, .35); pon(chicos(.7), "j", f1 + 6, .15)
# k, l, m, n: los Reyes
pon(campanada(196, 2.2), "k", 0, .55); pon(campanada(196, 2.0), "k", 17, .35); [pon(wav("step_tile_%d" % (i % 5)), "l", 3 + 4 * i, .35) for i in range(8)]; pon(magia(), "l", 2, .22)
pon(tono(lambda u: 300 + 500 * u, .5, lambda u: np.sin(np.pi * u) ** .5), "m", 7, .14); pon(tension(.9), "m", 9, .5); [pon(golpe(300, .05), "m", 17 + 2 * i, .16) for i in range(6)]
pon(chicos(.9), "n", 0, .4); pasos("n", 7, 3, .5); [pon(pop(300 + 60 * i), "n", 1 + 2 * i, .35) for i in range(3)]; [pon(golpe(120, .2), "n", 14 + 2 * i, .4) for i in range(3)]
# o, p, q: tiembla
pon(pop(330), "o", 5, .6); pon(boing(200, .35), "o", 6, .3); [(pon(pisada(), "p", f, 1.0 + .25 * i), pon(wav("plate_%d" % (1 + i % 1)), "p", f + 2, .10)) for i, f in enumerate((3, 13, 23))]; pon(temblor(1.1), "p", 2, .5)
pon(pisada(), "q", 8, 2.0); pon(ruido(.9, 80, 2500, lambda u: np.exp(-4 * u)), "q", 8, .7); pon(chicos(.8), "q", 10, .35); pon(temblor(.8), "q", 9, .5)
# r, s, t, u
pon(rugido(1.1, 48), "r", 0, .45); pon(temblor(1.1), "r", 2, .4); f1 = C("s", 28.72); pon(fiu(.18, 500, 3500), "s", f1, .4); pon(ding(1175), "s", f1 + 4, .25); f2 = C("s", 29.35); pon(pop(420), "s", f2, .6); pon(tic(1800), "s", f2 + 14, .7); pon(triste()[:int(.35 * SR)], "s", f2 + 3, .15)
pon(pop(520), "t", 4, .4); pon(rugido(.7, 42), "t", 6, .3); [(pon(pisada(), "u", f, 1.7), pon(chicos(.5), "u", f + 2, .22)) for f in (0, 13, 26, 39)]; pasos("u", 16, 3, .35); pon(rugido(.9, 52), "u", 26, .4)
fx = fx[:N]

def suaviza(x, n): c = np.cumsum(np.pad(x, (n // 2 + 1, n - n // 2 - 1))); c = np.append(c, c[-1]); return (c[n:n + len(x)] - c[:len(x)]) / n
def nivel(x): n = SR // 50; r = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1)); return np.sqrt((r[r > r.max() * 0.15] ** 2).mean())
habla, baja, caps = np.zeros(N + SR * 3), np.zeros(N + SR * 3), []
x = leer(voz, "-ss", "0", "-to", "600", "-af", "highpass=f=70,acompressor=threshold=0.1:ratio=3:attack=5:release=120")[:N]
x = x / nivel(x) * 0.22
def tono_voz(a, b, p, extra, g):                                          # cambia el tono de un pedazo sin cambiar la duración
    i, j = int(a * SR), int(b * SR); s = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"rubberband=pitch={p}{extra}", "-f", "f32le", "-"], input=x[i:j].astype(np.float32).tobytes(), capture_output=True, check=True).stdout; y = np.frombuffer(s, np.float32).astype(float)[:j - i]; y = np.pad(y, (0, j - i - len(y))); y *= g * np.sqrt((x[i:j] ** 2).mean() / ((y ** 2).mean() + 1e-12)); k = int(.008 * SR); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k); x[i:j] = y
tono_voz(9.97, 11.55, .84, "", 1.0); tono_voz(27.27, 28.50, .60, ",aecho=0.9:0.7:45|90:0.28|0.16", 1.5)
if 1:  habla[:len(x)] = x; J = json.load(open(palabras)); lin = [l.split() for l in GUION.replace("\n", " ").split("/")]; k = 0
assert sum(map(len, lin)) == len(J), (sum(map(len, lin)), len(J))
for l in lin:
    for i, p in enumerate(l):
        a, b = J[k][1], J[k][2]; b = J[k + 1][1] if i + 1 < len(l) else b + .12; k += 1
        caps.append([a, max(b, a + .08), p.strip("."), "word"]); baja[int(a * SR):int(b * SR)] = 1
for i in range(len(caps) - 1): caps[i][1] = min(caps[i][1], caps[i + 1][0]) if caps[i + 1][0] > caps[i][0] else caps[i][1]
n = int(0.05 * SR); baja = suaviza(baja, n)[:N]
mu = np.zeros(N)
if cancion != "sin":                                                      # la cancion se detiene en los momentos de suspenso y sigue desde ahi
    PAUSAS = [(21.7, 23.0), (24.9, 28.6)]; so = leer(cancion); so = so * .22 / np.sqrt((so[so != 0] ** 2).mean()); q = 0; t0 = 0
    for a, b in PAUSAS + [(N / SR, 0)]:
        i, j = int(t0 * SR), min(N, int(a * SR)); z = so[q:q + j - i].copy(); f = int(.12 * SR); z[-f:] *= np.linspace(1, 0, f); g = int(.01 * SR); z[:g] *= np.linspace(0, 1, g)
        mu[i:i + len(z)] = z; q += j - i; t0 = b
    print("cancion usada", round(q / SR, 2), "de", round(len(so) / SR, 2)); mu *= 10 ** ((-13 - 4 * suaviza(baja, int(.25 * SR))[:N]) / 20)
    print("voz/musica dB", round(20 * np.log10(np.sqrt((habla[:N][baja > .9] ** 2).mean()) / np.sqrt((mu[baja > .9] ** 2).mean())), 1))
mix = fx * (1 - 0.5 * baja) * 0.75 + mu + habla[:N]
print("voz/efectos dB", round(20 * np.log10(np.sqrt((habla[:N][baja > .9] ** 2).mean()) / np.sqrt(((fx * .375)[baja > .9] ** 2).mean())), 1))
mix = np.tanh(mix * 1.3) * 0.82; wavfile.write(out + ".wav", SR, (mix * 32767).clip(-32767, 32767).astype(np.int16))
if imagen:
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", imagen, "-i", out + ".wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True); os.remove(out + ".wav"); print("listo, misma imagen"); sys.exit()
enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0", "-i", out + ".wav", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
for i, p in enumerate(fotos):
    im = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS); t = i / FPS; live = [c for c in caps if c[0] <= t + 1e-6 < c[1]]
    if live: im = im.convert("RGBA"); post._draw_caps(im, live[-1:], t, FPS); im = im.convert("RGB")
    enc.stdin.write(im.tobytes())
enc.stdin.close(); enc.wait(); os.remove(out + ".wav"); print("listo", len(fotos), "cuadros", round(len(fotos) / FPS, 2), "s")
