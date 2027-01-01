"""Montaje del Short de El Silbón: tramos de coreo_silbon.py + voz y tiempos (voz_silbon.py) + silbido y canción (archivos propios del usuario, no van al repo) + sonidos por código + letras.
Uso (desde town-story-engine): python3 ../herramientas/armar_silbon.py <carpeta> <voz.wav> <salida.mp4> <palabras.json> <tiempos.json> <silbido.wav> <cancion.wav> [video ya armado]"""
import glob, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
sys.path.insert(0, "bounce/tools")
import post
base, voz, out, palabras = sys.argv[1:5]
TI = json.load(open(sys.argv[5])); silbido, cancion = sys.argv[6:8]; imagen = sys.argv[8] if len(sys.argv) > 8 else ""   # opcional: <cancion.wav> <video ya armado: usa su imagen y solo cambia el sonido>
post.STYLES["word_top"] = dict(post.STYLES["word"], base=0.20)           # con el alcalde en boxer van arriba: no tapan los patitos
post.STYLES["word"] = dict(post.STYLES["word"], base=0.80)               # letras más abajo: no tapan las caras
SR, FPS, W, H = 48000, 24, 1080, 1920
TR = list("abcdefghijklmnopqrstuvwxyz") + ["z" + c for c in "abcdfgh"]; NF = {t: len(json.load(open(f"{base}/{t}/bake.json"))["frames"]) for t in TR}
fotos, ini = [], {}
for t in TR:
    ini[t] = len(fotos) / FPS; fotos += [f"{base}/{t}/f/{i + 1:04d}.png" for i in range(NF[t])]
N = int(len(fotos) / FPS * SR); rng = np.random.default_rng(4)
# el texto de las letras es el del guion; el segundo de cada palabra sale de palabras.json (mismo orden)
GUION = """En este pueblo, / si ese silbido / suena cerca, / estás a salvo. / Pero si suena lejos… / está atrás tuyo. / Es El Silbón. / Mide tres metros / y lleva una bolsa / llena de huesos. / Anoche lo escuché lejos. / Muy lejos. / Me di vuelta… / y ahí estaba. /
Abrió la bolsa… / metió la mano… / ¡Y sacó un parlante! / Bailó él. / Bailó el alcalde. / ¡Bailó hasta mi abuela! / ¿Pero sabés / quién más viene / cuando silbás? / ¡Todos los perros / del pueblo! / ¡Y él con una bolsa / llena de huesos! / Ahora El Silbón / vive arriba de un árbol. / Y todas las noches / pide ayuda… / silbando. / ¿Vos lo escuchás cerca… / o lejos?"""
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
cama("amb_night", "a", "r", .05); cama("amb_night", "x", None, .05); [pon(grillo(), t, f, .05) for t in ("a", "c", "e", "j", "k", "zc", "zd", "zg") for f in (2, 17)]
def ladrido(f=420, d=.15): y = tono(lambda u: f * (1 + .5 * np.sin(np.pi * u) - .25 * u), d, lambda u: np.minimum(1, u * 14) * (1 - u) ** .7); return np.tanh(3.5 * y) * .7 + .35 * ruido(d, 500, 3500, lambda u: np.sin(np.pi * u))
def jauria(d, n, lo=260, hi=620):
    y = np.zeros(int((d + .4) * SR))
    for i in range(n): g_ = ladrido(rng.uniform(lo, hi), rng.uniform(.10, .17)) * rng.uniform(.3, 1); q = int(rng.uniform(0, d) * SR); y[q:q + len(g_)] += g_
    return y / abs(y).max()
def huesos(d=.4, n=9):
    y = np.zeros(int((d + .3) * SR))
    for i in range(n): g_ = tic(rng.uniform(700, 1500)) * .6; z_ = wav("wood_knock_%d" % (i % 5))[:int(.09 * SR)] * .5; q = int(rng.uniform(0, d) * SR); y[q:q + len(z_)] += z_; y[q:q + len(g_)] += g_
    return y / abs(y).max()
def susto(d=1.1): return np.tanh(2 * sum(tono(lambda u, f=f: f * (1 - .18 * u), d, lambda u: np.minimum(1, u * 30) * np.exp(-3.5 * u)) for f in (277, 294, 415, 440, 587))) * .6 + .6 * golpe(40, d)
def rayar(): return np.concatenate([ruido(.10, 700, 5000, lambda u: np.sin(np.pi * u)), ruido(.16, 400, 3500, lambda u: np.sin(np.pi * u) ** .6)])
# susto
[pon(golpe(48, .6), "a", f, .5) for f in (7, 21)]; pon(wav("cloth_2"), "c", 6, .25); pon(pop(480), "d", 5, .35); pon(tension(1.4), "e", 2, .35); pon(tension(1.2), "f", 0, .6); pon(crujido(.7, 90), "f", 3, .16); pon(susto(), "f", 14, .34)
f1 = C("g", 9.82); pon(golpe(38, 1.2), "g", f1, .9); pon(fiu(.5, 150, 1500), "g", f1 - 8, .3); pon(ruido(.35, 900, 5000, lambda u: np.sin(np.pi * u) ** .4) * np.sign(np.sin(2 * np.pi * 40 * T(.35))), "h", 0, .12); pon(ding(1568), "h", 11, .25); [pon(huesos(.3, 7), "i", f, .45) for f in (4, 17, 30, 42)]
[pon(wav("step_tile_%d" % (i % 5)), "j", 2 + 6 * i, .3) for i in range(4)]; pon(tension(1.1), "k", 0, .45); pon(tension(1.3), "l", 0, .6); [pon(golpe(70, .16), "l", f, .6) for f in (2, 6, 14, 18, 25, 28)]; pon(susto(1.2), "m", 2, .55); pon(golpe(36, 1.2), "m", 4, .8); pon(chicos(.7), "m", 5, .22)
f1 = C("n", 20.45); pon(wav("cloth_1"), "n", 1, .4); pon(wav("cloth_3"), "n", f1, .6); pon(huesos(.3, 6), "n", f1 + 3, .4); pon(huesos(.9, 24), "o", 6, .6); pon(tension(1.2), "o", 0, .45); pon(pop(360), "p", 5, .7); pon(magia(), "p", 6, .4); pon(golpe(60, .5), "p", 6, .7); pon(golpe(70, .4), "q", 5, .8); pon(pop(640), "q", 9, .4)
# los perros
pon(rayar(), "x", 0, .6); pon(grillo(), "x", 9, .16); pon(temblor(1.0), "x", 20, .25); pon(tension(.9), "x", 20, .4); [pon(ladrido(f_), "y", f, .30) for f_, f in ((520, 5), (360, 10), (600, 14), (300, 19))]
pon(jauria(1.5, 26), "z", 0, .8); pon(temblor(1.6), "z", 0, .4); pon(jauria(.9, 8), "za", 0, .3); pon(pop(300), "za", 9, .6); pon(chicos(.6), "za", 11, .2); pon(jauria(1.3, 24), "zb", 0, .7); [pon(golpe(110, .18), "zb", f, .5) for f in range(3, 34, 7)]
pon(jauria(2.2, 16), "zc", 0, .34); pon(crujido(.5, 160), "zc", 6, .2); pon(jauria(1.6, 6), "zd", 4, .18); pon(wav("bird_1"), "zd", 20, .12); pon(tension(1.3), "zh", 2, .25); pon(susto(), "zh", 16, .42)
fx = fx[:N]

def suaviza(x, n): c = np.cumsum(np.pad(x, (n // 2 + 1, n - n // 2 - 1))); c = np.append(c, c[-1]); return (c[n:n + len(x)] - c[:len(x)]) / n
def nivel(x): n = SR // 50; r = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1)); return np.sqrt((r[r > r.max() * 0.15] ** 2).mean())
habla, baja, caps = np.zeros(N + SR * 3), np.zeros(N + SR * 3), []
x = leer(voz, "-ss", "0", "-to", "600", "-af", "highpass=f=70,acompressor=threshold=0.1:ratio=3:attack=5:release=120")[:N]
x = x / nivel(x) * 0.22
K_ = sorted(v for k, v in TI.items() if k[0] == "s" and k[1:].isdigit()) + [TI["fin"]]                # frases dichas bajito: se emparejan (hasta 6 dB)
for a, b in zip(K_, K_[1:]): i, j = int(a * SR), min(N, int(b * SR)); g = np.clip(.22 / (nivel(x[i:j]) + 1e-9), .8, 2.0); x[i:j] *= g; print(round(20 * np.log10(g), 1), end=" ")
def tono_voz(a, b, p, extra, g):                                          # cambia el tono de un pedazo sin cambiar la duración
    i, j = int(a * SR), int(b * SR); s = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"rubberband=pitch={p}{extra}", "-f", "f32le", "-"], input=x[i:j].astype(np.float32).tobytes(), capture_output=True, check=True).stdout; y = np.frombuffer(s, np.float32).astype(float)[:j - i]; y = np.pad(y, (0, j - i - len(y))); y *= g * np.sqrt((x[i:j] ** 2).mean() / ((y ** 2).mean() + 1e-12)); k = int(.008 * SR); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k); x[i:j] = y
pass
if 1:  habla[:len(x)] = x; J = json.load(open(palabras)); lin = [l.split() for l in GUION.replace("\n", " ").split("/")]; k = 0
assert sum(map(len, lin)) == len(J), (sum(map(len, lin)), len(J))
for l in lin:
    for i, p in enumerate(l):
        a, b = J[k][1], J[k][2]; b = J[k + 1][1] if i + 1 < len(l) else b + .12; k += 1
        caps.append([a, max(b, a + .08), p.strip("."), "word"]); baja[int(a * SR):int(b * SR)] = 1
for i in range(len(caps) - 1): caps[i][1] = min(caps[i][1], caps[i + 1][0]) if caps[i + 1][0] > caps[i][0] else caps[i][1]
n = int(0.05 * SR); baja = suaviza(baja, n)[:N]
mu = np.zeros(N + SR * 30)
def mete(y, t, g): k = int(t * SR); mu[k:k + len(y)] += y * g
rms = lambda y: np.sqrt((y[abs(y) > .002] ** 2).mean())
def borde(y, a=.01, b=.12): i, j = int(a * SR), int(b * SR); y = y.copy(); y[:i] *= np.linspace(0, 1, i); y[-j:] *= np.linspace(1, 0, j); return y
ch = leer(silbido)[int(.40 * SR):int(2.72 * SR)]; ch = borde(ch / rms(ch) * .20, .01, .10); mete(ch, 0.02, 1.0)                 # el silbido viral abre el video
so = leer(cancion); so = so / rms(so[int(2.2 * SR):int(9 * SR)]) * .20
def lejos(y):                                                             # silbido que viene de lejos: sin brillo y con eco de calle
    y = sosfilt(butter(2, [350, 1500], "band", fs=SR, output="sos"), y); d = int(1.1 * SR); r = np.random.default_rng(1).normal(size=d) * np.exp(-np.linspace(0, 7, d)); z = np.convolve(np.pad(y, (0, 0)), r)[:len(y) + d] if len(y) < 1 else np.fft.irfft(np.fft.rfft(y, 2 ** 18) * np.fft.rfft(r, 2 ** 18), 2 ** 18)[:len(y) + d]; z = z / abs(z).max() * abs(y).max(); return np.pad(y, (0, d)) * .35 + z * .8
mete(borde(lejos(ch), .05, .5), TI["lejano"], .42); mete(ch[:int(1.9 * SR)] * np.linspace(1, .8, int(1.9 * SR)), 3.95 - .05, .10)
k0 = TI["cancion"]; d = TI["corte"] - k0; y = borde(so[int(.30 * SR):int((.30 + d) * SR)], .02, .03); r_ = int(1.86 * SR); y[:r_] *= np.linspace(5.5, 4.5, r_); mete(y, k0, 1.0)                  # en la entrada el silbido de la canción es muy bajito: se levanta
mete(borde(ch[:int(1.9 * SR)], .01, .5), ini["y"] - .02, .30); mete(borde(ch, .01, .5), TI["silbido2"], .62)
mu = mu[:N]; mu *= 10 ** (-6.5 * suaviza(baja, int(.25 * SR))[:N] / 20)
print("voz/musica dB", round(20 * np.log10(np.sqrt((habla[:N][baja > .9] ** 2).mean()) / np.sqrt((mu[(baja > .9) & (abs(mu) > .003)] ** 2).mean())), 1))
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
