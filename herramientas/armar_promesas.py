"""Montaje del Short "La promesa": tramos de coreo_promesas.py + voz con pausas cortas (acortar_pausas.py) + sonidos hechos por código + letras. Sin música y sin cartel: el final se pega con el principio.
Uso (desde town-story-engine): python3 ../herramientas/armar_promesas.py <carpeta> <voz.wav> <salida.mp4> <palabras.json>"""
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
TR = "a b c d e f g h i j k l m n o p q r s t u v w x y z".split() + ["z" + c for c in "abcdefghijklmnopqrs"]
fotos, ini = [], {}
for t in TR:
    ini[t] = len(fotos) / FPS; fotos += sorted(glob.glob(f"{base}/{t}/f/*.png"))
N = int(len(fotos) / FPS * SR); rng = np.random.default_rng(4)
# el texto de las letras es el del guion; el segundo de cada palabra sale de palabras.json (mismo orden)
GUION = """En este pueblo / las promesas / que no cumpliste / te vienen a buscar / el 30 de diciembre / Y si te atrapan / ¡te tragan para siempre! / El panadero prometió ir al gimnasio / ¡Lo persigue una pesa gigante! / La maestra prometió corregir los exámenes / ¡La aplastaron 300! / El alcalde prometió tapar un pozo / ¡El pozo se tapó con el alcalde! /
Yo estaba tranquilo / Yo no prometí nada / Toc / toc / toc / Abrí la puerta / ¡Una pelota gigante! / ¡Con dientes! / Y mi hermanito me dijo / en enero me prometiste jugar a la pelota / Y todos los días me dijiste / mañana / ¡Corrí! / ¡Salté la mesa! / ¡Me escondí en el baño! / La pelota tocó la puerta / Ocupado / ¡Y me tragó! /
Adentro estaba oscuro / Y faltaba un minuto para las 12 / Solo hay una forma de salir / que la promesa se cumpla / Pero mi hermanito nunca metió un gol / Ni uno / En toda su vida / 10 segundos / Se ató los cordones / 5 / Tomó carrera / 3 / Cerró los ojos / 1 / ¡GOOOOL! / ¡La pelota explotó! / ¡Y yo salí volando! /
Lo abracé / y me dijo / ¿Jugamos otro? / Y yo / muy cansado / le dije / mañana / Toc / toc / toc / ¡No, / no, / no! / ¡Ahora, / ahora! / Porque..."""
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
cama("amb_park", "a", "e", .07); cama("amb_house", "e", "i", .07); cama("amb_park", "i", "k", .07); cama("amb_house", "k", "n", .07); cama("amb_park", "n", "q", .07); cama("amb_house", "q", "y", .07); cama("amb_park", "za", None, .07)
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
# a..d: la persecución, el calendario y el libro
pon(rugido(1.3, 80), "a", 0, .6); pon(golpe(55, .6), "a", 0, .9); pon(chicos(1.3), "a", 2, .20); pasos("a", 12, 3, .3); [pon(salto(60), "a", 6 + 12 * i, .5) for i in range(3)]
pon(rugido(1.5, 105), "b", 0, .5); pasos("b", 14, 3, .3); [pon(mordida(), "b", 6 + 12 * i, .5) for i in range(3)]; [pon(salto(55), "b", 10 * i, .6) for i in range(4)]
pon(golpe(52, .9), "c", 5, 1.3); pon(wav("wood_knock_2"), "c", 5, .6); pon(boing(230, .35), "c", 12, .3); pon(boing(180, .35), "c", 16, .3)
f1 = C("d", 6.02); pon(tension(1.0), "d", 0, .5); pon(fiu(.35, 300, 2600), "d", f1 - 8, .5); pon(mordida(), "d", f1, 1.0); pon(golpe(48, .8), "d", f1, 1.2); pon(glup(), "d", f1 + 9, .7); pon(boing(260, .3), "d", f1 + 20, .3)
# e..j
[pon(golpe(200, .06), "e", 3 + 5 * i, .18) for i in range(9)]; pon(magia(), "e", C("e", 8.6), .22)
pon(rugido(1.2, 70), "f", 0, .5); pasos("f", 15, 3, .3); [pon(golpe(46, .7), "f", 5 + 10 * i, 1.0) for i in range(4)]; [pon(ding(700), "f", 5 + 10 * i, .16) for i in range(4)]
pon(papeles(.4), "g", C("g", 12.3), .4); pon(boing(200, .3), "g", C("g", 12.3) + 4, .25)
pon(papeles(1.4), "h", 0, .9); pon(golpe(48, 1.0), "h", C("h", 13.95), 1.3); pon(pop(330), "h", 18, .5); pon(triste(), "h", 26, .2)
pon(ding(1400), "i", C("i", 16.95), .25); pon(crujido(.35, 90), "j", 1, .35); f2 = C("j", 18.2); pon(tono(lambda u: 900 - 640 * u, (f2 - 13) / 24, lambda u: np.sin(np.pi * u) ** .3), "j", 13, .22); pon(golpe(55, .7), "j", f2, 1.2); pon(pop(200), "j", f2 + 4, .7); [pon(wav("cloth_%d" % (1 + i % 3)), "j", f2 + 9 + 4 * i, .3) for i in range(5)]
# k..p
pon(wav("cloth_1"), "k", 0, .4); pon(boing(300, .3), "k", C("k", 20.65), .25); [pon(toc(), "l", f, .95) for f in (3, 11, 15)]
pon(crujido(.35, 260), "m", 3, .35); pon(tension(.5), "m", 7, .6); pon(golpe(46, 1.0), "n", 5, 1.5); pon(rugido(1.2, 66), "n", 14, .5); pon(salto(60), "n", 16, .6)
pon(mordida(), "o", 1, .4); pon(rugido(1.0, 95), "o", 1, 1.0); pon(boing(210, .3), "p", 1, .25); pon(rugido(.7, 60), "p", 12, .22)
# q..r: enero y todos los "mañana"
pon(magia(), "q", 0, .3); [pon(pelotazo(170), "q", 10 * i, .22) for i in range(5)]; pon(ding(1568), "q", C("q", 28.16), .3)
for i, d in enumerate((0, 13, 25, 36)): pon(papeles(.22), "r", d, .4); pon(ding(1175 / 1.122 ** (2 * i)), "r", d, .35); pon(pelotazo(170 - 20 * i), "r", d + 8, .2)
pon(triste(), "r", 40, .22)
# s..x: la huida
pon(rugido(.8, 90), "s", 0, .7); pasos("s", 6, 3, .5); pasos("t", 2, 3, .5); pon(fiu(.4, 400, 3000), "t", 5, .5); pon(golpe(70, .4), "t", 17, .7); pon(wav("plate_1"), "t", 15, .5); pon(golpe(50, .8), "t", 15, 1.2); [pon(wav("wood_knock_%d" % (1 + i)), "t", 16 + 3 * i, .4) for i in range(3)]
pasos("u", 4, 3, .5); pon(golpe(85, .4), "u", 25, .9); pon(wav("wood_knock_3"), "u", 25, .6); pon(rugido(.5, 80), "u", 18, .35)
f1 = C("v", 35.84); pon(fiu(.4, 200, 1200), "v", 0, .3); [pon(toc(), "v", f1 + 6 * i, .9) for i in range(3)]; pon(grillo(), "w", 0, .12)
f2 = C("x", 37.95); pon(golpe(42, 1.1), "x", 3, 1.5); pon(wav("wood_knock_2"), "x", 3, .8); pon(rugido(.5, 90), "x", 3, .7); pon(mordida(), "x", f2, 1.0); pon(golpe(50, .8), "x", f2, 1.0); pon(glup(), "x", f2 + 6, .8)
# y..B: la panza y la salida
[pon(tono(lambda u: 95 - 25 * u + 9 * np.sin(2 * np.pi * 9 * u), .8, lambda u: np.sin(np.pi * u) ** .6), t, f, .4) for t, f in (("y", 2), ("y", 20), ("z", 20))]; [pon(golpe(48, .35), t, f, .5) for t in "yz" for f in range(0, 30, 14)]
[pon(tic(2200 if i % 2 else 2700), "z", 1 + 8 * i, .6) for i in range(6)]; pon(tension(1.6), "z", 6, .4); pon(boing(210, .3), "za", 24, .2); pon(ding(1319), "zb", 4, .4); pon(magia(), "zb", 4, .4)
# C..E: los goles errados
pon(pelotazo(120), "zc", 17, .9); pon(fiu(.25, 500, 3000), "zc", 18, .35); pon(pelotazo(240), "zc", 23, .9); pon(boing(200, .4), "zc", 24, .35); pon(golpe(70, .5), "zc", 32, .8)
pon(ding(620), "zd", 0, .5); pon(pelotazo(220), "zd", 7, .9); pon(boing(260, .35), "zd", 8, .35); pon(fiu(.3, 400, 2600), "ze", 8, .4); pon(golpe(75, .4), "ze", 18, .9); pon(triste(), "ze", 19, .25)
# F..J: la cuenta regresiva
for i, t in enumerate(("zf", "zh", "zi", "zj")): pon(campanada(262 * 1.122 ** i, 1.3), t, 0, .6); pon(golpe(50, .6), t, 0, .7)
for t, n_ in (("zf", 24), ("zg", 29), ("zh", 43), ("zi", 30), ("zj", 14)): [pon(tic(2200 if i % 2 else 2700), t, 4 + 6 * i, .35) for i in range(max(0, (n_ - 4) // 6))]
[pon(wav("cloth_%d" % (1 + i % 3)), "zg", 2 + 3 * i, .35) for i in range(6)]; [pon(wav("step_tile_%d" % (i % 5)), "zh", C("zh", 52.38) + 4 * i, .4) for i in range(5)]; [pon(golpe(52, .3), "zi", 32 + 8 * i, .6) for i in range(2)]; pon(tension(.9), "zi", 20, .4); [pon(wav("step_tile_%d" % i), "zj", 1 + 2.4 * i, .5) for i in range(5)]
# K..M: gol, explosion y vuelo
pon(pelotazo(90), "zk", 0, 1.3); pon(golpe(45, .9), "zk", 0, 1.2); pon(fiu(.45, 300, 3000), "zk", 1, .5); pon(chicos(1.6), "zk", 11, .4); pon(corneta(), "zk", 11, .4); pon(magia(), "zk", 11, .4); pon(papeles(.5), "zk", 11, .4)
f1 = C("zl", 57.7); pon(infla(f1 / 24), "zl", 0, .4); pon(golpe(38, 1.4), "zl", f1, 1.7); pon(ruido(.7, 200, 7000, lambda u: np.exp(-5 * u)), "zl", f1, 1.0); pon(crack(), "zl", f1, .4)
pon(tono(lambda u: 420 + 700 * np.sin(np.pi * u), 1.0, lambda u: np.sin(np.pi * u) ** .3), "zm", 0, .16); pon(fiu(.9, 300, 2200), "zm", 0, .35); pon(golpe(58, .6), "zm", 25, 1.1); pon(boing(170, .4), "zm", 26, .35)
# N..S: el abrazo, "mañana" y otra vez
pon(wav("cloth_2"), "zn", 3, .5); pon(magia(), "zn", 6, .25); pon(ding(1568), "zn", C("zn", 61.52), .3); [pon(pelotazo(170), "zn", C("zn", 61.0) + 8 * i, .2) for i in range(4)]
pon(golpe(75, .4), "zo", C("zo", 63.2) + 4, .8); pon(triste(), "zo", 26, .15); pon(tension(1.0), "zp", 14, .5); [pon(toc(), "zq", f, .95) for f in (5, 14, 17)]; pon(rugido(.7, 60), "zq", 14, .35)
pon(rugido(1.2, 80), "zr", 0, .5); [pon(golpe(140, .1), "zr", 4 + 8 * i, .3) for i in range(3)]; f1 = C("zr", 67.5); [pon(pelotazo(170 + 20 * (i % 2)), "zr", f1 + 7 * i, .4) for i in range(6)]; [pon(wav("step_tile_%d" % (i % 5)), "zr", f1 + 3 * i, .3) for i in range(12)]
pon(rugido(.9, 80), "zs", 0, .4); [pon(wav("step_tile_%d" % (i % 5)), "zs", 3 * i, .3) for i in range(5)]
fx = fx[:N]

def suaviza(x, n): c = np.cumsum(np.pad(x, (n // 2 + 1, n - n // 2 - 1))); c = np.append(c, c[-1]); return (c[n:n + len(x)] - c[:len(x)]) / n
def nivel(x): n = SR // 50; r = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1)); return np.sqrt((r[r > r.max() * 0.15] ** 2).mean())
habla, baja, caps = np.zeros(N + SR * 3), np.zeros(N + SR * 3), []
x = leer(voz, "-ss", "0", "-to", "600", "-af", "highpass=f=70,acompressor=threshold=0.1:ratio=3:attack=5:release=120")[:N]
x = x / nivel(x) * 0.22; habla[:len(x)] = x; J = json.load(open(palabras)); lin = [l.split() for l in GUION.replace("\n", " ").split("/")]; k = 0
assert sum(map(len, lin)) == len(J), (sum(map(len, lin)), len(J))
for l in lin:
    for i, p in enumerate(l):
        a, b = J[k][1], J[k][2]; b = J[k + 1][1] if i + 1 < len(l) else b + .12; k += 1
        caps.append([a, max(b, a + .08), p if p == "Porque..." else p.strip("."), "word"]); baja[int(a * SR):int(b * SR)] = 1
for i in range(len(caps) - 1): caps[i][1] = min(caps[i][1], caps[i + 1][0]) if caps[i + 1][0] > caps[i][0] else caps[i][1]
n = int(0.05 * SR); baja = suaviza(baja, n)[:N]
mu = np.zeros(N)
if cancion != "sin":                                                      # la cancion se detiene en los momentos de suspenso y sigue desde ahi
    PAUSAS = [(21.7, 23.42), (38.54, 45.25), (49.21, 55.92)]; so = leer(cancion); so = so * .22 / np.sqrt((so[so != 0] ** 2).mean()); q = 0; t0 = 0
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
