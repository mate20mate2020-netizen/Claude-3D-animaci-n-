"""Montaje del Short de las sillas: tramos de coreo_silla.py + voz con pausas cortas (acortar_pausas.py) + sonidos hechos por código + letras. Sin música y sin cartel: el final se pega con el principio.
Uso (desde town-story-engine): python3 ../herramientas/armar_silla.py <carpeta> <voz.wav> <salida.mp4> <palabras.json>"""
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
post.STYLES["word"] = dict(post.STYLES["word"], base=0.735)               # letras más abajo: no tapan las caras
SR, FPS, W, H = 48000, 24, 1080, 1920
TR = "a b c c2 d e f g h i j k l m n n2 o p q r s t u v w x y z".split() + ["z" + c for c in "abcdefghijklmno"]
fotos, ini = [], {}
for t in TR:
    ini[t] = len(fotos) / FPS; fotos += sorted(glob.glob(f"{base}/{t}/f/*.png"))
N = int(len(fotos) / FPS * SR); rng = np.random.default_rng(4)
# el texto de las letras es el del guion; el segundo de cada palabra sale de palabras.json (mismo orden)
GUION = """En este pueblo si te levantás de tu silla / el que se sienta / se queda con tu vida / El doctor se paró a buscar una curita / Se sentó el paciente / ¡Ahora opera él! / El novio se levantó a bailar / Se sentó el mozo / ¡Y se casó el mozo! /
Por eso acá nadie se para / Vamos a la escuela en silla / Jugamos al fútbol en silla / Y el alcalde hace 30 años que no se levanta / Ni para ir al baño / Pero ayer me enfermé / Y mi abuela hizo lo que no hace nadie / Se levantó / para traerme una sopa / Fueron 10 segundos /
Cuando volvió / en su silla había un señor con bigote / con su delantal / con sus anteojos / ¡Y tejiendo! / ¡Devolvele la silla a mi abuela! / Y me contestó / Nene / abrigate / que está fresco / Mi abuela quedó en la calle / y nadie la reconocía / Si a las 12 seguía parada / era para siempre /
Le ofrecí plata / Nada / Le hice cosquillas / Nada / Lo empujamos entre 20 / ¡Nada! / Faltaba un minuto / Y ahí me di cuenta / Ese señor ahora era mi abuela / Y hay algo que ninguna abuela aguanta / Me acerqué y le dije bajito / Abu... / tengo hambre / ¡¿Cómo que no comiste?! /
¡Se paró de un salto! / Y mi abuela se sentó / ¡Justo a las 12! / El señor nos hizo milanesas para todos / No era malo / Vivía solo / y quería alguien a quien cuidar / Ahora viene todos los domingos / Pero el alcalde olió las milanesas / Y después de 30 años / se levantó /
Se sentó una gallina / Y es la mejor alcaldesa que tuvimos / Porque una gallina sentada no se levanta nunca / Así que ya sabés..."""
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
cama("amb_park", "a", "b", .07); cama("amb_house", "b", "d", .07); cama("amb_park", "d", "k", .07); cama("amb_house", "k", "s", .07); cama("amb_night", "s", "u", .12); cama("amb_house", "u", "zj", .07); cama("amb_park", "zj", None, .07)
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
pon(boing(210, .4), "a", 20, .3); sentada("a", 67); cambio("a", 85, .55)
pon(boing(190, .35), "b", 9, .3); pon(fiu(.25, 400, 3000), "b", 20, .25); sentada("c", 12); cambio("c", 20, .55); pon(wav("metal_1"), "c2", 1, .35); pon(chicos(.8), "c2", 4, .12)
pon(boing(220, .35), "d", 7, .3); pon(corneta(), "d", 20, .2); sentada("e", 14); cambio("e", 26, .5); pon(marcha(), "e", 28, .35); pon(chicos(.9), "e", 30, .2)
pon(tic(), "f", 0, .2); pon(ruedas(1.3), "g", 0, .5); pon(ruedas(1.3), "h", 0, .4); pon(golpe(120, .25), "h", 12, .9); pon(fiu(.4, 400, 3500), "h", 13, .35)
pon(crujido(.6, 150), "i", 30, .2); pon(boing(150, .5), "j", 20, .35)
pon(ruido(.22, 400, 4000, lambda u: np.exp(-5 * u)), "k", 12, .35); pon(ruido(.22, 400, 4000, lambda u: np.exp(-5 * u)), "k", 24, .35); pon(agujas(1.4), "k", 0, .12)
pon(tension(1.6), "l", 26, .5); L0 = C("l", 27.45); pon(crujido(.5), "l", L0 - 4, .4); pon(golpe(52, .9), "l", L0 + 4, 1.1)
for i in range(6): pon(golpe(140, .1), "l", L0 + 30 + 6 * i, .3)
for i in range(3): pon(crujido(.3, 260), "m", 1 + 10 * i, .14)
for i in range(6): pon(tic(), "m", 1 + 5 * i, .3)
for i in range(3): pon(golpe(240, .06), "m", 12 + 7 * i, .3)
pon(golpe(60, .5), "n", 16, .7); pon(golpe(48, 1.0), "n2", 41, 1.2); pon(tension(1.2), "n2", 16, .5)
cambio("o", C("o", 34.86), .5); cambio("o", C("o", 35.85), .5); pon(agujas(1.0), "p", 0, .3); pon(golpe(50, .8), "p", 1, .8)
pon(golpe(70, .5), "q", 0, .9); pon(agujas(1.2), "r", 0, .25); pon(grillo(), "r", C("r", 40.1), .14); pon(boing(140, .5), "r", C("r", 42.45), .22)
pon(ruedas(2.8), "s", 0, .3); pon(llanto(1.3, 600), "s", 2, .08); pon(tension(1.2), "t", 6, .6); pon(golpe(45, 1.2), "t", C("t", 47.5), 1.2); pon(campanada(196, 1.4), "t", C("t", 47.5), .4)
pon(ruedas(.5), "u", 0, .4); pon(wav("cloth_1"), "u", 16, .4)
for t_, f_, k_ in (("u", C("u", 49.75), 230), ("v", C("v", 51.5), 215), ("w", C("w", 53.75), 200)): pon(tono(lambda u: k_ * (1 - .25 * u), .32, lambda u: np.sin(np.pi * u) ** .4), t_, f_, .35)
for i in range(9): pon(fiu(.12, 1500, 6000), "v", 1 + 3 * i, .14)
pon(crujido(1.3, 120), "w", 0, .35); pon(chicos(1.2), "w", 4, .12)
for i in range(7): pon(tic(2200 if i % 2 else 2700), "x", 1 + 6 * i, .6)
pon(tension(1.4), "x", 0, .5); pon(ding(1568), "y", C("y", 56.55), .5); pon(magia(), "y", C("y", 56.55), .3); pon(tension(1.3), "y", C("y", 57.9), .4)
pon(ding(1320), "z", 6, .2); pon(agujas(1.9), "za", 0, .2); pon(ruedas(1.1), "za", 0, .25)
for i in range(4): pon(golpe(58, .2), "zb", 2 + 11 * i, .5)
pon(golpe(45, 1.2), "zc", 0, 1.5); pon(ruido(1.0, 60, 500, lambda u: np.exp(-2 * u)), "zc", 0, .5)
pon(boing(150, .6), "zd", 0, .5); pon(fiu(.4, 300, 3000), "zd", 1, .5); pon(golpe(55, .8), "zd", 14, 1.3)
pon(fiu(1.0, 200, 2500), "ze", 2, .5); sentada("ze", 28, 1.1)
for i in range(3): pon(campanada(392, 1.6), "zf", 1 + 13 * i, .45)
cambio("zf", 13, .6); pon(chicos(.8), "zf", 14, .3); pon(wav("plate_1"), "zg", 15, .5); pon(chicos(1.2), "zg", 24, .16)
pon(ruedas(.8), "zh", C("zh", 75.35), .3); pon(ding(1047), "zh", C("zh", 76.5), .25); pon(agujas(1.8), "zi", 0, .25)
pon(fiu(.5, 600, 5000), "zj", 18, .3); pon(fiu(.5, 600, 5000), "zj", 34, .3); pon(ding(1760), "zj", 26, .2)
F0, F1 = C("zk", 82.4), C("zk", 83.5); pon(tension(1.6), "zk", F0 - 14, .7); pon(crujido(1.1, 110), "zk", F0, .6); pon(golpe(42, 1.4), "zk", F1 + 5, 1.6); pon(ruido(1.0, 60, 900, lambda u: np.exp(-3 * u)), "zk", F1 + 5, .6)
pon(fiu(.45, 400, 3500), "zl", 0, .4); pon(cacareo(), "zl", 1, .4); sentada("zl", 12, .9); cambio("zl", 23, .6); pon(cacareo(), "zl", 30, .5)
pon(corneta(), "zm", 0, .35); pon(chicos(1.6), "zm", 2, .3); pon(chicos(1.0), "zm", 32, .22)
for s_ in (89.9, 90.95): pon(pop(240), "zn", C("zn", s_), .8); pon(cacareo(), "zn", C("zn", s_) + 3, .35)
pon(tension(.9), "zo", 2, .4)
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
        caps.append([a, max(b, a + .08), p.strip(".") if p != "Abu..." else p, "word"]); baja[int(a * SR):int(b * SR)] = 1
for i in range(len(caps) - 1): caps[i][1] = min(caps[i][1], caps[i + 1][0]) if caps[i + 1][0] > caps[i][0] else caps[i][1]
n = int(0.05 * SR); baja = suaviza(baja, n)[:N]
mu = np.zeros(N)
if cancion != "sin":                                                      # la cancion se detiene en los momentos de suspenso y sigue desde ahi
    PAUSAS = [(62.0, 65.72), (82.35, 83.45)]; so = leer(cancion); so = so * .22 / np.sqrt((so[so != 0] ** 2).mean()); q = 0; t0 = 0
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
