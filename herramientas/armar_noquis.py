"""Montaje del Short de los ñoquis del 29: tramos de coreo_noquis.py + voz con pausas cortas (acortar_pausas.py) + sonidos hechos por código + letras. Sin música y sin cartel: el final se pega con el principio.
Uso (desde town-story-engine): python3 ../herramientas/armar_noquis.py <carpeta> <voz.wav> <salida.mp4> <palabras.json>"""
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
post.STYLES["word"] = dict(post.STYLES["word"], base=0.76)               # letras más abajo: no tapan las caras
SR, FPS, W, H = 48000, 24, 1080, 1920
TR = "a b c d e f g h i j k l m n o p q r s t u v w x y z".split() + ["z" + c for c in "abcdefgh"]
fotos, ini = [], {}
for t in TR:
    ini[t] = len(fotos) / FPS; fotos += sorted(glob.glob(f"{base}/{t}/f/*.png"))
N = int(len(fotos) / FPS * SR); rng = np.random.default_rng(4)
# el texto de las letras es el del guion; el segundo de cada palabra sale de palabras.json (mismo orden)
GUION = """En este pueblo / el 29 comemos ñoquis / Y lo que pongas abajo del plato / a la mañana / se multiplica por 100 / La maestra puso un billete / ¡100 billetes! / El panadero puso una torta / ¡100 tortas! / El alcalde apoyó el plato sin mirar / ¡Arriba de una cucaracha! / ¡100 cucarachas! /
Yo no tenía plata / Y mi hermanito me dijo / poneme a mí / Le puse el plato en la cabeza / y le dije / quedate ahí / No te muevas / A la mañana / 100 hermanitos / 100 pidiéndome el celular / 100 preguntando por qué / Y un solo baño /
Pero a las 12 de la noche / las copias desaparecen / Y si no encontrás al verdadero / se va con ellas / ¿Quién es mi hermano? / ¡Yo! / gritaron todos / Faltaba un minuto / Los conté / 97 / 98 / 99 / Faltaba uno / Corrí a la cocina / Y ahí estaba / abajo de la mesa / con el plato en la cabeza /
¿Qué hacés acá? / Vos me dijiste que no me moviera / Lo abracé tan fuerte / que se rompió el plato / ¡Y dieron las 12! / Este mes le tocó elegir a él / ¿Y saben qué puso abajo del plato? / ¡A mí! / Y ahora somos 100 / avisándote que..."""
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
cama("amb_park", "a", "d", .07); cama("amb_house", "d", "h", .07); cama("amb_park", "h", "k", .07); cama("amb_house", "k", "ze", .07); cama("amb_park", "ze", None, .07)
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
# a..c
pon(fiu(.4, 300, 2600), "a", 0, .5); pon(golpe(60, .7), "a", 9, 1.3); pon(wav("plate_1"), "a", 9, .5); pon(chicos(.9), "a", 11, .22); [pon(wav("plate_%d" % (2 + i % 3)), "a", 26 + 12 * i, .10) for i in range(3)]
pon(ding(2300), "b", 18, .3); pon(splat(), "b", C("b", 3.95) + 7, .7); pon(wav("plate_2"), "b", C("b", 3.95) + 7, .4)
BM = C("c", 5.26); pon(crujido(BM / 24, 190), "c", 0, .3); pon(golpe(55, .9), "c", BM, 1.3); pon(moneditas(1.2), "c", BM + 1, .7); pon(magia(), "c", BM, .35)
pon(papeles(.4), "d", 9, .3); pon(splat(), "d", C("d", 8.2) + 7, .7); pon(wav("plate_3"), "d", C("d", 8.2) + 7, .4)
pon(golpe(58, .8), "e", 1, 1.2); pon(papeles(1.2), "e", 1, .8); pon(corneta(), "e", 4, .25)
pon(splat(), "f", C("f", 11.25) + 8, .9); pon(boing(160, .5), "f", C("f", 11.25) + 9, .3)
for i in range(11): pon(splat(), "g", 3 + 2.2 * i, .55); pon(golpe(80 + 6 * (i % 4), .25), "g", 4 + 2.2 * i, .5)
pon(patitas(.7), "h", 1, .35); pon(splat(), "h", C("h", 14.35) + 6, .9); pon(wav("plate_1"), "h", C("h", 14.35) + 6, .4)
pon(golpe(48, .9), "i", 0, .9); [pon(patitas(.3), "i", 2 + 11 * q_, .4) for q_ in range(4)]; pon(tension(1.3), "i", 6, .5)
pon(golpe(50, .8), "j", 0, 1.2); pon(correteo(1.6), "j", 0, .8); pon(chicos(1.2), "j", 3, .22)
# k..m
pon(wav("cloth_1"), "k", 0, .4); pon(tono(lambda u: 190 + 25 * np.sin(2 * np.pi * 26 * u), .9, lambda u: np.sin(np.pi * u) ** .4), "k", 3, .10); pon(triste(), "k", 10, .22)
for i in range(6): pon(golpe(240, .06), "l", 1 + 3 * i, .3)
pon(ding(1568), "l", C("l", 21.28), .35); pon(boing(260, .35), "l", C("l", 21.28) + 2, .3); [pon(golpe(170, .08), "l", C("l", 21.28) + 9 + 8 * i, .3) for i in range(3)]
fp = C("m", 22.75); pon(wav("plate_2"), "m", fp + 1, .7); pon(pop(330), "m", fp + 1, .5); [pon(wav("cloth_%d" % (1 + i % 3)), "m", C("m", 24.05) + 4 + 4 * i, .3) for i in range(4)]
# n..q
f1 = C("n", 26.42); pon(soplo(), "n", 6, .18); pon(golpe(45, 1.2), "n", f1, 1.5); pon(pufs(20, .4), "n", f1, .6); pon(chicos(1.4), "n", f1 + 4, .35)
pon(chicos(1.6), "o", 0, .36); [pon(ding(1760), "o", 5 + 12 * i, .22) for i in range(3)]; pon(chicos(1.4), "p", 0, .26); [pon(boing(300 + 60 * i, .3), "p", 4 + 6 * i, .3) for i in range(3)]
for i in range(3): pon(wav("wood_knock_%d" % (1 + i)), "q", 4 + 6 * i, .6)
pon(llanto(1.2, 520), "q", 2, .10)
# r..v
pon(campanada(196, 2.0), "r", 1, .7); pon(campanada(196, 2.0), "r", 20, .45); pon(pufs(34, .7), "r", C("r", 34.6), .7); pon(fiu(.9, 400, 3500), "r", C("r", 34.6), .35)
pon(tension(1.6), "s", 4, .5); pon(pufs(4, .1), "s", C("s", 38.05), .8); pon(golpe(45, 1.1), "s", C("s", 38.05), 1.1); pon(golpe(65, .6), "t", 0, 1.0)
pon(chicos(1.5), "u", 1, .55); pon(chicos(1.2), "u", 6, .45); pon(golpe(42, 1.2), "u", 1, 1.5); [pon(golpe(90, .15), "u", 6 + 5 * i, .5) for i in range(6)]
for i in range(6): pon(tic(2200 if i % 2 else 2700), "v", 1 + 6 * i, .6)
pon(tension(1.3), "v", 0, .5)
# w..z
for i, s_ in enumerate((43.6, 44.76, 46.0)): pon(pop(360 + 60 * i), "w", C("w", s_), .7); pon(ding(1047 * 1.122 ** i), "w", C("w", s_), .4); pon(golpe(150, .1), "w", C("w", s_) + 9, .4)
for i in range(16): pon(tic(2200 if i % 2 else 2700), "w", 3 + 6 * i, .28)
pon(golpe(46, 1.1), "x", 3, 1.3); [pon(golpe(58, .2), "x", 10 + 7 * i, .5) for i in range(2)]
for i in range(9): pon(wav("step_tile_%d" % (i % 5)), "y", 1 + 3 * i, .6)
pon(fiu(.9, 300, 2600), "y", 3, .35); pon(tension(1.0), "z", 0, .4); pon(fiu(.6, 300, 2200), "z", 20, .25); pon(ding(1319), "z", C("z", 51.25), .35)
# A..H
pon(boing(180, .4), "za", 2, .2); pon(ding(1047), "zb", 2, .2); pon(ding(1319), "zb", 30, .25)
f1 = C("zc", 57.36); pon(wav("cloth_2"), "zc", 4, .5); pon(magia(), "zc", 12, .25); pon(crack(), "zc", f1, 1.0); pon(golpe(75, .4), "zc", f1, .8)
pon(campanada(262, 1.6), "zd", 6, .6); pon(pufs(34, .6), "zd", C("zd", 58.95) - 8, .7); pon(campanada(262, 1.6), "zd", 20, .5)
pon(corneta(), "ze", 0, .22); pon(chicos(1.2), "ze", 2, .2); [pon(golpe(150, .1), "ze", 5 + 10 * i, .3) for i in range(4)]
for i in range(5): pon(wav("plate_%d" % (1 + i % 4)), "zf", 9 + 7.5 * i, .22)
pon(tension(1.7), "zf", 2, .5); pon(golpe(48, 1.0), "zg", 3, 1.6); pon(splat(), "zg", 3, .9); pon(boing(140, .5), "zg", 5, .4)
pon(golpe(45, .9), "zh", 0, 1.0); pon(pufs(18, .4), "zh", 0, .5); pon(chicos(1.6), "zh", 2, .3); pon(tension(.9), "zh", 42, .3)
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
        caps.append([a, max(b, a + .08), p if p == "que..." else p.strip("."), "word"]); baja[int(a * SR):int(b * SR)] = 1
for i in range(len(caps) - 1): caps[i][1] = min(caps[i][1], caps[i + 1][0]) if caps[i + 1][0] > caps[i][0] else caps[i][1]
n = int(0.05 * SR); baja = suaviza(baja, n)[:N]
mu = np.zeros(N)
if cancion != "sin":                                                      # la cancion se detiene en los momentos de suspenso y sigue desde ahi
    PAUSAS = [(41.38, 47.0), (52.6, 55.4)]; so = leer(cancion); so = so * .22 / np.sqrt((so[so != 0] ** 2).mean()); q = 0; t0 = 0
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
