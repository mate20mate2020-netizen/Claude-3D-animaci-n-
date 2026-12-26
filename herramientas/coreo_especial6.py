"""Especial de Año Nuevo, acto 6: la batalla de los ejércitos, el regreso del 2027 y la cena.
Uso (desde town-story-engine): python3 ../herramientas/coreo_especial6.py <carpeta>
El despertar y la pelea contra la bestia (51 a 58) están en coreo_despertar.py; van entre la 66 y la 71."""
import sys
_sal = sys.argv[1]; sys.argv = [sys.argv[0], "/tmp"]
from coreo_especial5 import *  # noqa: F401,F403
from coreo_especial5 import CRUZ, HUECO, LADRILLO, PARADO, PUNOS, RELLENO, RUINAS, SUSTO, VESTIDO, Tr, Tramo, bestia, diablo, gentio, incendio, json, math, meme, os, pose, random
from coreo_pelea import CARGA, GUARDIA, PATADA  # noqa: E402
from coreo_especial import ANIO, FIESTA, GENTE, festejo  # noqa: E402

E = {}


def bicho(T, x, y, r, golpe=None, vel=(-14, 0, 13), s=1.1, corre=None, hunde=False, z0=0.0):
    """Monstruito que corre (corre = (x desde donde viene, cuadro en que llega)) y al cuadro golpe sale volando con vel (o queda clavado en el piso)."""
    fase, path, G = r.randrange(9), [], 30.0
    for f in range(0, T.n + 2):
        X, Z, gi, S_ = x, z0 + 1.0 * abs(math.sin((f + fase) * 0.42)), 6 * math.sin(f + fase), s
        if corre and f < corre[1]: X = corre[0] + (x - corre[0]) * f / corre[1]
        Yy = y
        if golpe is not None and f >= golpe:
            t = (f - golpe) / 24
            if hunde: Z = -2.6 * s * min(1, (f - golpe) / 2); gi = 0
            else:
                X, Yy, Z = x + vel[0] * t, y + vel[1] * t, max(0.0, z0 + 0.5 + vel[2] * t - G * t * t / 2); gi = 620 * min(t, 2 * vel[2] / G) * (1 if vel[0] < 0 else -1)
        path.append((f / 24, X, Yy, 0, Z, gi, S_))
    T.props.append(dict(kind="lib", prop="diablito", pos=[x, y, 0], scale=s, vis=[(0, True)], path=path))


def pega(T, f, x, z, s=1.0, y=9.6):
    T.e(f, "esfera", pos=(x, y, z), s=0.95 * s, frames=4, seed=f, rayos=5); T.e(f, "onda", pos=(x, y, z), yaw=0, seed=f, frames=7, s=3.0 * s); T.e(f, "chispas", pos=(x, y, z), s=1.8 * s, frames=5, n=12, seed=f)
    T.e(f, "luz", pos=(x, y + 4, z), color="#ffd9a0", energia=1500, frames=5, radio=1); T.tiembla.append((f, 7, 0.4 * s))


def nuevo(n, x=0, e=1700):
    T = Tramo(n, HUECO); incendio(T, 0); RELLENO(T, x, 25, e); T.tiembla = []; return T


# ---------------------------------------------------------------- 60: "¡Acaben con ellos!"
T = E["60"] = Tramo(40, RUINAS); incendio(T, 0)
bestia(T, "rie:0.55", 0, -36.5)
r = random.Random(3); RELLENO(T, 0, 16, 2600); T.e(0, "luz", pos=(-10, -6, 16), color="#ff7a4a", energia=8000, frames=900, radio=4)
for y, n, w in ((-6, 5, 7.5), (-11, 6, 10), (-16, 7, 13)):
    for j in range(n): diablo(T, -w + 2 * w * (j + 0.5) / n, y + r.uniform(-1, 1), r, s=r.choice((0.9, 1.1)))
T.c(0, (-3.0, 9.0, 3.6), (0, -20, 11.5), 54, 4).c(14, (-1.0, 8.0, 3.4), (0, -20, 11.8), 54, -3, "out").c(39, (-0.6, 6.0, 3.6), (0, -20, 11.8), 54, -3, "lin")
T.tiembla = [(13, 27, 0.18)]

# ---------------------------------------------------------------- 61: los dos ejércitos chocan
T = E["61"] = nuevo(50, 0, 2600); r = random.Random(11); C = 19
for i, (m, s) in enumerate((("tung", 6.4), ("doge", 7.4), ("cheems", 5.6), ("patryk", 6.0), ("seis_siete", 6.6), ("aplauso", 5.6), ("gucci_morty", 6.6), ("punch", 4.2), ("tung", 6.2), ("cheems", 5.6))):
    x, y = 1.8 + 1.15 * i, 9 - 2.8 * (i % 4)
    meme(T, m, s, [(0, x + 7, y, -0.1), (C, x, y, -0.1), (T.n, x - 4.5, y, -0.1)], salto=1.5, paso=8, fase=i * 3 % 8, seek=0.1 * i)
for i in range(26):
    x, y = -1.6 - 0.5 * i, 8.6 - 2.4 * (i % 5)
    bicho(T, x, y, r, golpe=C + int(i * 1.1), vel=(r.uniform(-16, -6), r.uniform(-4, 3), r.uniform(12, 21)), s=r.choice((0.95, 1.1, 1.3)), corre=(x - 7, C))
pega(T, C, 0.2, 4.0, 1.7); T.e(C, "corona", pos=(0, 7, 0), s=6, frames=12); T.e(C, "crater", pos=(0, 7, 0), s=2.8, frames=32, seed=4); T.e(C, "piedras", pos=(0, 7, 0), s=1.8, frames=30, n=30, fuerza=13, seed=5, cols=LADRILLO)
T.e(C + 1, "polvo_real", pos=(0, 5, 0), s=8, frames=30, n=4, seed=3)
for i in range(1, 6): pega(T, C + 5 * i, -1.1 * i, 3.0 + 1.4 * (i % 3), 1.0)
T.c(0, (0, 36, 1.8), (0, 4, 6.4), 54, -4).c(C, (0.0, 30, 1.4), (0, 4, 5.4), 52, 3, "in").c(C + 6, (-0.3, 35, 1.8), (-0.3, 4, 6.8), 54, 5, "out").c(49, (-1.6, 32, 1.8), (-1.4, 4, 6.4), 54, 2, "lin")
T.tiembla += [(0, C, 0.12), (C, 16, 1.0)]

# ---------------------------------------------------------------- 62: Tung Tung a los palazos
T = E["62"] = nuevo(26); r = random.Random(2)
meme(T, "tung", 7.4, [(0, 4.2, 8, -0.1), (7, 1.8, 8, -0.1), (14, 0.8, 8, -0.1), (20, -0.4, 8, -0.1), (26, -0.6, 8, -0.1)], salto=0.8, paso=7)
for i, (x, g) in enumerate(((-1.8, 7), (-3.2, 13), (-4.6, 19))): bicho(T, x, 8.2, r, g, (-19 + 3 * i, 5 * i - 3, 16), 1.25, (x - 6, g)); pega(T, g, x + 1.0, 3.2, 1.0 + 0.15 * i)
T.c(0, (1.4, 24, 1.8), (0.4, 8, 4.4), 46, 4).c(25, (-1.0, 21, 1.4), (-1.2, 8, 4.4), 46, -5, "lin")

# ---------------------------------------------------------------- 63: a Doge no le hacen nada... y lo baja con un dedo
T = E["63"] = nuevo(40); r = random.Random(4)
T.props.append(dict(kind="lib", prop="meme_vid_doge", pos=[1.6, 8, -0.1], scale=8.2, vis=[(0, True)]))
bicho(T, -1.9, 8.4, r, 6, (-5, 1, 7), 1.0, (-9, 6)); bicho(T, -1.5, 9.0, r, 12, (-4, 2, 6), 0.9, (-10, 12))
for f, x in ((6, -1.1), (12, -0.8)): T.e(f, "chispas", pos=(x, 9.4, 3), s=0.9, frames=4, n=6, seed=f)
bicho(T, -2.4, 8.2, r, 25, (-34, -8, 17), 1.7, (-12, 19)); pega(T, 25, -1.4, 4.2, 1.9)
T.e(25, "corona", pos=(0, 8, 0), s=4.5, frames=12); T.e(25, "piedras", pos=(-1, 8, 0), s=1.3, frames=14, n=18, fuerza=11, empuje=(-9, 0, 0), seed=5, cols=LADRILLO)
for f in (27, 30): T.e(f, "lineas", pos=(-6, 8, 0), seed=f, frames=2, n=16)
T.c(0, (0.2, 24.5, 1.6), (0.0, 8, 4.6), 46, 0).c(24, (0.4, 21.5, 1.4), (0.0, 8, 4.8), 46, 0, "lin").c(28, (-0.8, 26, 1.6), (-1.0, 8, 5.0), 48, -6, "out").c(39, (-0.8, 26, 1.6), (-1.0, 8, 5.0), 48, -5, "lin")

# ---------------------------------------------------------------- 64: Cheems: BONK
T = E["64"] = nuevo(26); r = random.Random(6)
meme(T, "cheems", 6.8, [(0, 1.2, 8, -0.1)], fijo=True)
bicho(T, -1.6, 8.6, r, 10, s=1.35, corre=(-7, 7), hunde=True); pega(T, 10, -1.4, 3.6, 1.3); T.e(10, "crater", pos=(-1.6, 8.6, 0), s=1.7, frames=16, seed=5); T.e(10, "corona", pos=(-1.6, 8.6, 0), s=2.6, frames=9)
T.c(0, (1.2, 26, 1.8), (0.9, 8, 4.2), 44, -3).c(10, (1.0, 24.5, 1.6), (0.8, 8, 4.0), 44, -3, "lin").c(13, (0.6, 23, 1.5), (0.7, 8, 3.8), 44, 5, "out").c(25, (0.6, 22.6, 1.5), (0.7, 8, 3.8), 44, 5, "lin")

# ---------------------------------------------------------------- 65: seis... siete... (los aplasta con las manos)
T = E["65"] = nuevo(32); r = random.Random(7)
meme(T, "seis_siete", 7.8, [(0, 0, 7.4, -0.1)], fijo=True)
for i, (x, g) in enumerate(((3.0, 6), (-3.0, 12), (4.3, 18), (-4.3, 24))): bicho(T, x, 8.8, r, g, s=1.05, corre=(x * 2.6, g - 1), hunde=True); pega(T, g, x, 2.4, 0.9); T.e(g, "crater", pos=(x, 8.8, 0), s=1.2, frames=32 - g, seed=i); T.e(g, "corona", pos=(x, 8.8, 0), s=1.8, frames=8)
T.c(0, (0.8, 25.5, 1.8), (0, 8, 4.4), 47, 3).c(31, (-0.6, 22.8, 1.6), (0, 8, 4.4), 47, -4, "lin")

# ---------------------------------------------------------------- 66: el Diez y el Siete patean juntos: strike
T = E["66"] = nuevo(48, -2, 2200); r = random.Random(9); K = 9
for n, y, d in (("diez", 9.6, 0), ("siete", 5.4, 1)):
    a = T.act[n] = Tr(n, x=8.2 - 2.2 * d, y=y, yaw=-90)
    a.k(0, GUARDIA).k(5, dict(PATADA, **{"rleg.swing": -50.0, "torso.pitch": 10.0}), "io", x=6.6 - 2.2 * d).k(K, PATADA, "in", x=5.6 - 2.2 * d).k(16, PATADA, "lin").k(26, CRUZ, "back", yaw=-30).k(47, CRUZ); a.caras = [(0, "angry"), (22, "smug")]
    xb = lambda f, d=d: (4.6 - 2.2 * d) - (0 if f < K else 0.95 * (f - K))
    T.props.append(dict(kind="lib", prop="soccer_ball", pos=[4.6 - 2.2 * d, y, 0], scale=1.0, vis=[(0, True)], path=[(f / 24, xb(f), y - 0.02 * max(0, f - K), 0, 0.0 if f < K else 1.0 + 0.8 * math.sin((f - K) * 0.12), 50 * max(0, f - K)) for f in range(0, 50)]))
    P = [(xb(f), y + 0.1, 1.9 + 0.8 * math.sin((f - K) * 0.12)) for f in range(K, 38)]
    T.e(K, "cinta", puntos=P, color=("#5cc8ff", "#ffb02a")[d], ancho=1.5, seed=d); T.e(K, "cinta", puntos=[(q[0], q[1] + 0.1, q[2]) for q in P], color="#ffffff", ancho=0.5, seed=d + 5)
    pega(T, K, 4.6 - 2.2 * d, 2.0, 1.0, y + 0.8)
    for i in range(7):
        x = -0.4 - 1.9 * i; g = K + round((4.6 - 2.2 * d - x - 0.6) / 0.95); bicho(T, x, y, r, g, (r.uniform(-15, -4), r.uniform(-5, 5), r.uniform(15, 25)), r.choice((1.0, 1.2)))
        if i % 2 == d: pega(T, g, x, 2.4, 0.8, y + 0.8)
T.c(0, (3.0, 25, 1.8), (6.2, 8, 3.6), 48, 5).c(K, (1.5, 26, 1.6), (4.6, 8, 3.8), 50, 5, "lin").c(18, (-4.6, 30, 1.6), (-3.8, 8, 5.4), 54, -5, "io").c(26, (-4.6, 30, 1.6), (-4.0, 8, 5.4), 54, -4, "lin").c(34, (4.0, 23.5, 1.8), (5.6, 8, 3.9), 46, 0, "io").c(47, (4.4, 22, 1.8), (5.6, 8, 3.9), 46, 0, "lin")

# ================================================================ después de la pelea contra la bestia
CHICA = lambda T, est, x, y, yaw=0, s=0.62: bestia(T, est, x, y, yaw, s=s)
TODOS = [("tung", 6.2, 10.4, 2.0), ("doge", 7.2, -10.6, 2.0), ("cheems", 5.4, 7.2, -2.0), ("seis_siete", 6.4, -7.4, -2.0), ("patryk", 5.8, 3.4, -4.6), ("aplauso", 5.4, -3.6, -4.6), ("punch", 3.8, 12.6, 6.0), ("gucci_morty", 6.2, -13.0, 5.6)]


def cielo(T, f0, L):
    for i, (x, z, s, f) in enumerate(L):
        T.props.append(dict(kind="lib", prop="meme_vid_fuegos", pos=[x, -18 - i, z], scale=s, vis=[(0, f0 + f <= 0)] + ([((f0 + f) / 24, True)] if f0 + f > 0 else []), seek=0.0))
        T.e(max(0, f0 + f + 8), "luz", pos=(x, -4, z), color=("#ff5cb8", "#ffd23f", "#4fb4ff", "#5cff9a")[i % 4], energia=9000, frames=14, radio=3)


# ---------------------------------------------------------------- 71: "¡Tres! ¡Dos! ¡Uno!" con el año de vuelta en el cielo
T = E["71"] = Tramo(61, HUECO); incendio(T, 0, [])
for i, (n, x, y) in enumerate(GENTE):
    a = T.act[n] = Tr(n, x=x, y=y + 3, yaw=180); festejo(a, 0, 61, i * 3 % 8); a.caras = [(0, "joy")]
T.e(0, "letrero", texto="2027", s=6.4, frames=62, puntos=[(0, *ANIO, 1.0)] + [q for f in (2, 17, 41) for q in ((f, *ANIO, 0.96), (f + 3, *ANIO, 1.16), (f + 9, *ANIO, 1.0))] + [(60, *ANIO, 1.2)])
T.e(0, "luz", pos=(0, -9, 14), color="#ffcf5a", energia=12000, frames=900, radio=3); RELLENO(T, 0, 30, 1500)
T.c(0, (2.0, 35, 3.0), (0, -10, 9.4), 48, 2).c(60, (0.3, 29, 2.6), (0, -10, 10.0), 48, 0, "lin")
T.tiembla = [(3, 5, 0.2), (18, 5, 0.25), (42, 5, 0.35)]

# ---------------------------------------------------------------- 72: "¡Feliz 2027!": el pueblo vuelve a estar sano y los memes vuelven a festejar
T = E["72"] = Tramo(92, FIESTA); T.look = "pueblo_noche"
for i, (n, x, y) in enumerate((("pacu", 0, 6.5), ("mia", 3.3, 5.6), ("grandma", -3.3, 5.6), ("diez", 6.4, 4.6), ("siete", -6.4, 4.6))):
    a = T.act[n] = Tr(n, x=x, y=y, yaw=0); festejo(a, 0, 92, i * 3 % 8); a.caras = [(0, "grin" if i % 2 else "joy")]
for i, (m, s_, x, y, z) in enumerate((("tung", 8.6, 6.2, -1, 1.2), ("doge", 9.4, -6.4, -1, 1.2), ("seis_siete", 8.6, 2.6, -2, 3.4), ("patryk", 8.0, -2.4, -2.2, 3.6), ("cheems", 3.6, 5.0, 10.5, -0.1), ("aplauso", 3.8, -5.0, 10.5, -0.1), ("punch", 2.8, 1.9, 11, -0.1), ("gucci_morty", 3.6, -1.9, 11, -0.1))):
    meme(T, m, s_, [(0, x, y, z)], salto=1.0, paso=9, fase=i * 2, seek=0.12 * i)
CHICA(T, "feliz", 0, -7, 0, 1.35)
A2 = (0, -15.5, 20.5)
T.e(0, "letrero", texto="2027", s=6.8, frames=93, puntos=[(0, *A2, 1.5), (6, *A2, 1.0)] + [(f, *A2, 1.0 + 0.07 * (f // 12 % 2)) for f in range(12, 93, 12)])
T.e(0, "luz", pos=(0, -9, 14), color="#ffcf5a", energia=9000, frames=900, radio=3); RELLENO(T, 0, 34, 2600)
cielo(T, 0, [(-9, 21, 15, 0), (9, 23, 16, 5), (0, 27, 19, 14), (-11, 26, 14, 26), (11, 18, 15, 34), (-4, 22, 17, 44), (6, 27, 18, 54), (-10, 19, 14, 62)])
T.c(0, (0.4, 33, 2.4), (0, -4, 8.0), 52, 0).c(8, (0.3, 36, 2.8), (0, -4, 9.6), 54, 0, "out").c(91, (-0.4, 41, 4.0), (0, -4, 10.6), 54, 0, "lin")
T.tiembla = [(0, 14, 0.4)]

# ---------------------------------------------------------------- 73: la cena: la bestia, chiquita, pide perdón
MESA = "cena_ano_nuevo"
SENT = pose(tp=6, hn=6, la=(48, 8, 14), ra=(48, 8, 14))
T = E["73"] = Tramo(58, MESA)
CHICA(T, "triste", 0, -9.9, 0, 0.72)
for n, x, y1, c in (("pacu", 3.7, -28, "smug"), ("mia", -3.7, 28, "neutral")):
    a = T.act[n] = Tr(n, x=x, y=-9.3, yaw=0); a.k(0, SENT).k(14, dict(SENT, **{"head.turn": float(y1)}), "io").k(57, dict(SENT, **{"head.turn": float(y1), "head.tilt": 5.0}), "io"); a.caras = [(0, "neutral"), (16, c)]
T.c(0, (0.6, 14.5, 7.2), (0, -9, 4.7), 50, 0).c(57, (0.2, 11.0, 6.8), (0, -9, 4.7), 48, 0, "lin")

# ---------------------------------------------------------------- 74: "¿Hay más pan dulce?"
T = E["74"] = Tramo(40, MESA)
CHICA(T, "feliz", 0, -9.9, 0, 0.72)
for n, x, y1, c in (("pacu", 3.7, -28, "smug"), ("mia", -3.7, 28, "joy")):
    a = T.act[n] = Tr(n, x=x, y=-9.3, yaw=0); a.k(0, dict(SENT, **{"head.turn": float(y1)})).k(22, dict(SENT, **{"head.turn": float(y1)})).k(27, dict(SENT, **{"head.turn": 0.0, "head.nod": 8.0}), "back").k(39, dict(SENT, **{"head.turn": 0.0, "head.nod": 8.0})); a.caras = [(0, "neutral"), (20, "shock" if n == "mia" else c)]
T.c(0, (0.2, 11.5, 6.8), (0, -9, 5.0), 47, 0).c(39, (0.0, 9.5, 6.6), (0, -9, 5.0), 46, 0, "lin")

# ---------------------------------------------------------------- 75: "Dale like y suscribite antes de que se coma el 2028" (y atrás ya lo está mirando)
T = E["75"] = Tramo(112, MESA)
p = T.act["pacu"] = Tr("pacu", x=1.7, y=0.6, yaw=0)
SENALA = pose(tp=4, hn=0, la=(96, 10, 20), ra=(12, 12), ll=(6, 9), rl=(-6, 9)); PULGAR = pose(tp=0, hn=-4, la=(12, 12), ra=(84, 16, 60), ll=(6, 9), rl=(-6, 9))
p.k(0, PARADO).k(8, PULGAR, "back").k(30, PULGAR).k(38, SENALA, "back").k(62, SENALA).k(72, dict(PARADO, **{"head.turn": -30.0}), "io").k(88, dict(PARADO, **{"head.turn": -46.0, "torso.twist": -16.0}), "io").k(94, dict(SUSTO, **{"head.turn": -40.0}), "back").k(111, dict(SUSTO, **{"head.turn": -40.0}))
p.caras = [(0, "grin"), (74, "sus"), (92, "scream")]
CHICA(T, "muerde:4.20", -3.4, -9.9, 0, 0.8)
Q = (-2.9, -4.4, 8.3)
T.e(0, "letrero", texto="2028", s=1.7, frames=102, puntos=[(0, *Q, 0.02), (38, *Q, 0.02), (44, *Q, 1.15), (48, *Q, 1.0), (96, *Q, 1.0), (101, -3.2, -6.6, 5.4, 0.2)])
T.e(100, "chispas", pos=(-3.6, -4.2, 5.8), s=1.8, frames=7, n=12, seed=3)
T.e(0, "luz", pos=(4, 9, 8), color="#fff0e0", energia=900, frames=900, radio=2)
T.c(0, (1.4, 13.5, 5.2), (1.2, 0, 4.4), 46, 0).c(36, (0.4, 17, 5.6), (-0.1, 0, 4.6), 46, 0, "io").c(111, (0.0, 15.5, 5.6), (-0.4, 0, 4.7), 46, 0, "lin")
T.tiembla = [(100, 8, 0.25)]

if __name__ == "__main__":
    for k, t in E.items():
        d = t.json("esp_" + k); d["held"] = {a: VESTIDO[a] for a in t.act if a in VESTIDO}
        os.makedirs(f"{_sal}/{k}", exist_ok=True); json.dump(d, open(f"{_sal}/{k}/bake.json", "w"))
    print("listo", {k: t.n for k, t in E.items()}, sum(t.n for t in E.values()))
