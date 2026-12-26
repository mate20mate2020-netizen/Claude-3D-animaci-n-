"""Especial de Año Nuevo, acto 5: la bestia trae su ejército y se abren los portales con los memes.
Uso (desde town-story-engine): python3 ../herramientas/coreo_especial5.py <carpeta>
Tung Tung, el 67 y Cheems salen con los tramos ya dibujados de prueba_portales.py (p1, p2, p3)."""
import random
from coreo_especial4 import *  # noqa: F401,F403
from coreo_especial4 import HUECO, LADRILLO, PARADO, PUNOS, RELLENO, SUSTO, Tr, Tramo, bestia, incendio, json, math, os, pose, sigue, sys

RUINAS = "plaza_ruinas"
E = {}
COLOR = {"dorado": "#ffb040", "azul": "#50b8ff"}
GENTIO = [("tung", 6.4), ("doge", 7.4), ("patryk", 6.0), ("aplauso", 5.6), ("seis_siete", 6.6), ("gucci_morty", 6.6), ("cheems", 5.6), ("jimothy_rueda", 4.2), ("auto", 5.4), ("punch", 4.0)]


def portal(T, x, y, z=0.0, s=1.25, f0=0, color="dorado", luz=2600):
    """Portal que se abre de golpe en el cuadro f0."""
    p = dict(kind="lib", prop="portal_" + color, pos=[x, y, z], scale=s, vis=[(0, f0 <= 0)] + ([(f0 / 24, True)] if f0 > 0 else []))
    c = lambda k: z + 3.6 * s * (1 - k)                                 # que crezca desde el centro
    K = [(f0, 0.02), (f0 + 3, 1.16), (f0 + 6, 1.0), (T.n + 4, 1.02)] if f0 >= 0 else [(0, 1.0), (T.n, 1.02)]
    p["path"] = [(f / 24, x, y, 0, c(k), 0, s * k) for f, k in K]
    T.props.append(p)
    if luz: T.e(max(0, f0), "luz", pos=(x, y + 3, z + 4), color=COLOR[color], energia=luz, frames=900, radio=2)


def meme(T, n, s, pts, f0=0, salto=0.9, paso=9, fase=0, seek=0.0, fijo=False):
    """Meme que recorre pts = [(cuadro, x, y, z)] dando saltitos (y sigue saltando en el lugar)."""
    path, f = [], f0
    def en(g):
        a = pts[0]
        for b in pts[1:]:
            if g < b[0]:
                u = (g - a[0]) / (b[0] - a[0]); return [a[i] + (b[i] - a[i]) * u for i in (1, 2, 3)]
            a = b
        return list(a[1:])
    while f <= T.n + 1:
        x, y, z = en(f); u = ((f - f0 + fase) % paso) / paso
        path.append((f / 24, x, y, 0, z + (0 if fijo else salto * 4 * u * (1 - u)), 0, s * (min(1.0, 0.35 + 0.65 * (f - f0) / 5) if f0 > 0 else 1.0))); f += 1 if not fijo else 6
    T.props.append(dict(kind="lib", prop="meme_vid_" + n, pos=list(pts[0][1:]), scale=s, vis=[(0, f0 <= 0)] + ([(f0 / 24, True)] if f0 > 0 else []), seek=seek, path=path))


def diablo(T, x, y, r, f0=0, s=1.0, alado=False, z=0.0, salto=1.1, tiembla=False, yaw=0):
    """Monstruito: si f0 > 0 salta desde abajo del piso; después brinca en el lugar."""
    paso, fase, path = r.choice((8, 9, 10)), r.randrange(8), []
    for f in range(max(0, f0), T.n + 2):
        g = f - f0; u = ((g + fase) % paso) / paso
        h = z + salto * 4 * u * (1 - u) * s if not alado else z + 0.8 * math.sin((g + fase) * 0.7)
        if tiembla: h = z
        if f0 > 0 and g < 12: h = -3.2 * s + (3.2 * s + z) * min(1, g / 6) + 3.4 * math.sin(math.pi * min(1, g / 12)); 
        path.append((f / 24, x + (0.10 * (-1) ** f if tiembla else 0), y, yaw + 10 * math.sin(f * 0.5 + fase), h, 8 * math.sin(f * 0.8 + fase), s))
    T.props.append(dict(kind="lib", prop="diablito_alado" if alado else "diablito", pos=[x, y, z], scale=s, vis=[(0, f0 <= 0)] + ([(f0 / 24, True)] if f0 > 0 else []), path=path))


def gentio(T, filas, seed=1, ancho=9.0, evita=0.0, sin=()):
    """Ejército de memes ya formado: filas = [(y, cuántos)]."""
    r = random.Random(seed); i = seed; G = [g for g in GENTIO if g[0] not in sin]
    for y, n in filas:
        for j in range(n):
            x = -ancho + 2 * ancho * (j + 0.5) / n + r.uniform(-0.6, 0.6)
            if abs(x) < evita: continue
            m, s = G[i % len(G)]; i += 1
            meme(T, m, s, [(0, x, y + r.uniform(-0.6, 0.6), -0.1)], fase=r.randrange(9), paso=r.choice((8, 9, 11)), salto=0.7, seek=r.uniform(0, 1))


# ---------------------------------------------------------------- 31: "¡Basta! ¡Ahora me enojé yo!"
T = E["31"] = Tramo(46, RUINAS)
bestia(T, "rugido", 0, -36.5)
incendio(T, 0)
T.e(0, "luz", pos=(-12, -4, 16), color="#ff5a3a", energia=9000, frames=900, radio=4)
for f, x in ((3, -9), (9, 9), (15, -12), (21, 12)):
    T.e(f, "llamas", pos=(x, -22, 0), s=11, ancho=6, frames=46 - f, seed=f)
T.e(10, "onda", pos=(0, -20, 19), yaw=0, seed=3, frames=14, s=16); T.e(24, "onda", pos=(0, -20, 19), yaw=0, seed=5, frames=14, s=20)
T.c(0, (-5.0, 9.0, 5.0), (0, -17, 15.5), 50, -6).c(10, (-4.0, 6.0, 5.5), (0, -17, 17.0), 46, 4, "out").c(45, (-2.0, 1.0, 6.5), (0, -17, 18.0), 44, 7, "lin")
T.tiembla = [(0, 46, 0.22), (10, 14, 0.5), (24, 14, 0.5)]

# ---------------------------------------------------------------- 32: el ejército sale de abajo de la tierra
T = E["32"] = Tramo(62, RUINAS)
bestia(T, "rugido", 0, -40)
incendio(T, 0)
RELLENO(T, 0, 20, 2600); T.e(0, "luz", pos=(0, -14, 12), color="#ff6a3a", energia=9000, frames=900, radio=4)
r = random.Random(4)
for i, (y, n, w) in enumerate(((6, 4, 5.5), (1, 5, 8), (-5, 6, 11), (-11, 7, 14), (-17, 8, 17), (-23, 8, 20))):
    for j in range(n):
        diablo(T, -w + 2 * w * (j + 0.5) / n + r.uniform(-0.6, 0.6), y + r.uniform(-1.2, 1.2), r, f0=30 - 5 * i + r.randrange(7), s=r.choice((0.85, 1.0, 1.0, 1.25)))
for x, z, f in ((-8, 11, 34), (7, 14, 38), (-3, 17, 42), (11, 9, 40)):
    diablo(T, x, -12, r, f0=0, s=1.2, alado=True, z=z); T.props[-1]["vis"] = [(0, False), (f / 24, True)]
for i, (x, y, f) in enumerate(((-9, -20, 4), (8, -17, 8), (-6, -10, 13), (7, -5, 19), (-3, 1, 25), (2.5, 6, 30))):
    T.e(f, "crater", pos=(x, y, 0), s=2.4, frames=62 - f, seed=20 + i); T.e(f, "fuego", pos=(x, y - 1, 1.5), s=2.6, frames=16, n=8, seed=i)
    T.e(f, "piedras", pos=(x, y, 0), s=1.4, frames=40, n=18, fuerza=11, seed=30 + i, cols=LADRILLO); T.tiembla.append((f, 8, 0.35))
T.c(0, (0, 17, 6.0), (0, -20, 13.5), 54, -3).c(24, (0, 21, 5.0), (0, -20, 11.5), 56, 0, "lin").c(61, (0, 25.5, 3.6), (0, -20, 10.5), 56, 2, "out")

# ---------------------------------------------------------------- 33: "Es gigante... Yo solo no puedo" y atrás se abre un portal
T = E["33"] = Tramo(100, RUINAS)
incendio(T, 0)
RELLENO(T, 2, 22, 1500)
p = T.act["pacu"] = Tr("pacu", x=0.4, y=8, yaw=-8)
CAIDO = pose(tp=12, hn=20, la=(6, 9), ra=(6, 9), ll=(5, 8), rl=(-5, 8))
p.k(0, dict(PUNOS, **{"head.nod": -20.0})).k(12, dict(SUSTO, **{"torso.pitch": -10.0, "head.nod": -26.0}), "io").k(26, dict(SUSTO, **{"torso.pitch": -10.0, "head.nod": -24.0})).k(38, CAIDO, "io").k(66, dict(CAIDO, **{"torso.pitch": 14.0})).k(74, dict(PARADO, **{"head.nod": 0.0, "head.turn": 30.0}), "io").k(84, dict(PARADO, **{"head.turn": 58.0, "torso.twist": 20.0}), "io").k(99, dict(PARADO, **{"head.turn": 60.0, "torso.twist": 24.0}))
p.caras = [(0, "decidido"), (8, "shock"), (36, "teary"), (68, "neutral"), (80, "shock")]
portal(T, 3.2, -5.0, 0.6, 1.5, f0=66, luz=6000)
T.e(66, "luz", pos=(4.5, 4.5, 6), color="#ffc060", energia=1400, frames=900, radio=1.5)
T.e(67, "corona", pos=(3.2, -4, 0), s=6, frames=12, color="#ffd27a")
for f in range(68, 98, 5):
    T.e(f, "chispas", pos=(3.2 + 3.4 * math.sin(f), -4, 6 + 3 * math.cos(f)), s=1.6, frames=5, n=9, seed=f)
T.c(0, (0.4, 18.5, 3.4), (0.4, 8, 4.4), 42, 0).c(40, (0.4, 17.6, 3.6), (0.4, 8, 4.0), 40, 0, "lin").c(64, (0.4, 17.2, 3.6), (0.4, 8, 4.0), 40, 0, "lin").c(76, (0.2, 21.5, 3.4), (1.4, 6, 4.8), 46, -3, "io").c(99, (0.0, 22.5, 3.2), (1.7, 5, 5.0), 46, -2, "lin")
T.tiembla = [(0, 60, 0.06), (66, 12, 0.35)]

# ---------------------------------------------------------------- 36: Doge mamado: tres pasos y el piso tiembla
T = E["36"] = Tramo(40, RUINAS)
incendio(T, 0); RELLENO(T, -1, 25, 1700)
portal(T, 0, 1.5, 0.4, 1.3, f0=0, color="azul")
T.e(1, "corona", pos=(0, 2, 0), s=6, frames=12, color="#9be8ff")
K = [(8, 2.0, 0.35), (12, 3.0, 0.8), (16, 5.0, 0.95), (24, 7.2, 1.0), (32, 9.0, 1.0), (41, 9.0, 1.0)]
T.props.append(dict(kind="lib", prop="meme_vid_doge", pos=[0, 2, -0.1], scale=7.6, vis=[(0, False), (8 / 24, True)], seek=0, path=[(f / 24, 0.25 * math.sin(f), y, 0, -0.1 + (0.5 if f in (12,) else 0), 0, 7.6 * k) for f, y, k in K]))
for f, y in ((16, 5.0), (24, 7.2), (32, 9.0)):
    T.e(f, "corona", pos=(0, y, 0), s=3.0, frames=9); T.e(f, "piedras", pos=(0, y, 0), s=0.9, frames=18, n=14, fuerza=8, seed=f, cols=LADRILLO); T.tiembla.append((f, 7, 0.5))
T.e(32, "crater", pos=(0, 9.0, 0), s=2.2, frames=20, seed=3)
T.c(0, (-3.4, 22, 2.2), (0, 2, 5.4), 50, -4).c(14, (-2.2, 22.5, 1.8), (0, 5, 4.6), 48, -2, "out").c(39, (0.6, 24.0, 1.6), (0, 8, 4.4), 46, 2, "lin")
T.tiembla.append((1, 6, 0.3))

# ---------------------------------------------------------------- 37: "¡Y después, diez! ¡Vinieron todos los memes!"
T = E["37"] = Tramo(112, HUECO)
incendio(T, 0)
RELLENO(T, 0, 30, 4200); T.e(0, "luz", pos=(0, 6, 22), color="#ffcf90", energia=9000, frames=900, radio=4)
p = T.act["pacu"] = Tr("pacu", x=0, y=16, yaw=180)
p.k(0, PARADO).k(26, dict(PARADO, **{"head.nod": -14.0}), "io").k(70, dict(PARADO, **{"head.nod": -12.0})).k(80, dict(PUNOS), "io", yaw=20).k(111, PUNOS)
p.caras = [(0, "shock"), (74, "grin")]
PUERTAS = [(0, -13, 0, 1.45), (-10.5, -14, 0.2, 1.25), (10.5, -14, 0.2, 1.25), (-5.4, -19, 8.8, 1.3), (5.4, -19, 9.2, 1.3), (-15.6, -20, 8.4, 1.25), (15.6, -20, 8.0, 1.25), (0, -25, 18.6, 1.5), (-11.4, -25, 18.0, 1.35), (11.4, -25, 17.4, 1.35)]
for i, (x, y, z, s) in enumerate(PUERTAS):
    portal(T, x, y, z, s, f0=3 + 3 * i, color="azul" if i % 3 == 1 else "dorado", luz=2600 if i < 3 else 0)
    T.e(4 + 3 * i, "corona", pos=(x, y + 1, max(0, z)), s=5, frames=9, color="#ffe6a8")
r = random.Random(7); i = 0
for y, n, w in ((8.5, 6, 8.6), (4.0, 7, 10.4), (-0.5, 8, 12.4), (-5.0, 8, 13.6), (-9.0, 8, 14.6)):
    for j in range(n):
        x = -w + 2 * w * (j + 0.5) / n + r.uniform(-0.5, 0.5); q = PUERTAS[(i * 7 + j) % 10]; f0 = 36 + r.randrange(4) + int((7.5 - y) * 1.6)
        m, s = GENTIO[i % len(GENTIO)]; i += 1; t1 = f0 + 14 + int(q[2] * 0.5)
        meme(T, m, s, [(f0, q[0], q[1] + 1, q[2]), (t1, x, y, -0.1), (T.n, x, y + 1.5, -0.1)], f0=f0, salto=1.6, fase=r.randrange(9), seek=r.uniform(0, 1))
for f in range(36, 100, 4):
    T.e(f, "chispas", pos=(r.uniform(-12, 12), -12, r.uniform(4, 22)), s=2.0, frames=5, n=9, seed=f)
T.c(0, (1.5, 29, 2.6), (0, -8, 8.0), 52, 3).c(34, (0.5, 37, 4.6), (0, -10, 13.0), 54, 0, "io").c(111, (-0.5, 41, 5.6), (0, -10, 12.6), 54, -1, "lin")
T.tiembla = [(3, 32, 0.25), (50, 40, 0.08)]

# ---------------------------------------------------------------- 38: la cámara pasa por delante de cada meme
T = E["38"] = Tramo(92, HUECO)
incendio(T, 0)
FILA = [("tung", 7.0, 13.5, 0.0), ("seis_siete", 7.0, 5.2, 0.0), ("cheems", 6.0, -3.6, 0.0), ("doge", 7.8, -12.6, 0.0)]
for m, s, x, sk in FILA:
    meme(T, m, s, [(0, x, 8, -0.1)], salto=0.5, paso=12, fase=3, fijo=m == "cheems", seek=sk)
gentio(T, [(1.5, 8), (-4.5, 9)], seed=3, ancho=20, sin=("tung", "seis_siete", "cheems", "doge"))
for x, c in ((17, "dorado"), (6, "azul"), (-5, "dorado"), (-16, "azul")):
    portal(T, x, -10, 0.3, 1.9, f0=-1, color=c, luz=2200)
for x in (12, 0, -12): RELLENO(T, x, 24, 1900)
xs = ((0, 13.0), (16, 12.4), (23, 5.4), (40, 4.6), (47, -3.7), (63, -4.3), (71, -12.2), (91, -12.9))
for f, x in xs: T.c(f, (x + 0.8, 22.5, 2.6), (x, 8, 4.0), 46, 2 if f % 2 else -2, "io")
T.tiembla = [(60, 6, 0.4), (78, 8, 0.25)]

# ---------------------------------------------------------------- 39: "No puede ser..."
T = E["39"] = Tramo(36, HUECO)
incendio(T, 0); RELLENO(T, 1, 24, 1500)
p = T.act["pacu"] = Tr("pacu", x=0, y=10, yaw=0)
p.k(0, PARADO).k(8, SUSTO, "back").k(35, dict(SUSTO, **{"torso.pitch": -12.0}))
p.caras = [(0, "neutral"), (6, "shock")]
gentio(T, [(1.5, 5), (-4, 6)], seed=5, ancho=8, evita=1.6)
portal(T, -5, -9, 0.3, 1.7, f0=-1); portal(T, 6, -10, 0.3, 1.7, f0=-1, color="azul")
T.e(4, "luz", pos=(-4, 17, 6), color="#ffe08a", energia=1500, frames=900, radio=1.5)
T.c(0, (0.8, 21.5, 3.4), (0, 10, 4.3), 42, 0).c(35, (0.2, 18.2, 3.6), (0, 10, 4.5), 40, 2, "io")

# ---------------------------------------------------------------- 40: el Diez y el Siete, juntos
T = E["40"] = Tramo(80, HUECO)
incendio(T, 0); RELLENO(T, 0, 25, 2000)
portal(T, 0, -1.0, 0.2, 1.75, f0=0, luz=5000)
T.e(1, "corona", pos=(0, 0, 0), s=8, frames=12, color="#ffe6a8")
CRUZ = pose(tp=-6, hn=-6, la=(58, -34, 60), ra=(58, -34, 60), ll=(6, 11), rl=(-6, 11))
CAMINA = lambda u: pose(tp=4, hn=0, la=(30 * u, 10), ra=(-30 * u, 10), ll=(-30 * u, 6), rl=(30 * u, 6))
for n, d in (("diez", 1), ("siete", -1)):
    a = T.act[n] = Tr(n, x=0.9 * d, y=0.2, yaw=0)
    for j, f in enumerate(range(8, 33, 6)): a.k(f, CAMINA(1 if j % 2 else -1), "io", y=0.2 + 8.2 * j / 4, x=(0.9 + 0.6 * j / 4) * d)
    a.k(40, CRUZ, "back", yaw=26 * d).k(79, dict(CRUZ, **{"torso.pitch": -8.0}))
    a.caras = [(0, "neutral"), (36, "smug")]; a.no.append((0, 8))
f0, z0 = 14, 4.0
B = [(f / 24, 0, 11.2 - 0.02 * f, f * 20, 0.0 + 6.0 * abs(math.sin(math.pi * (f - 14) / 22)) if f >= 14 else 8, f * 14) for f in range(0, 82)]
T.props.append(dict(kind="lib", prop="soccer_ball", pos=[0, 11, 0], scale=0.95, vis=[(0, False), (14 / 24, True)], path=B))
for f, d in ((36, 1), (58, -1)): T.e(f, "corona", pos=(0, 11, 0), s=1.6, frames=7)
for f in range(40, 78, 6): T.e(f, "chispas", pos=(4 * math.sin(f), 7.5, 4 + 2 * math.cos(f)), s=1.5, frames=5, n=8, seed=f)
T.e(40, "corona", pos=(0, 7.5, 0), s=4.5, frames=12, color="#ffe6a8"); T.e(40, "onda", pos=(0, 7, 4.0), yaw=0, seed=5, frames=12, s=9)
T.c(0, (-1.6, 24, 2.0), (0, 0, 5.4), 50, -3).c(34, (-0.6, 23.5, 1.8), (0, 7, 4.4), 46, 0, "io").c(79, (0.6, 21.6, 1.8), (0, 8, 4.0), 44, 2, "lin")
T.tiembla = [(1, 8, 0.4), (40, 8, 0.4)]

# ---------------------------------------------------------------- 41: "Ay, mamá..."
T = E["41"] = Tramo(42, RUINAS)
bestia(T, "llorar", 0, -36.5)
incendio(T, 0)
RELLENO(T, 0, 16, 2600); T.e(0, "luz", pos=(-10, -6, 16), color="#ffb060", energia=8000, frames=900, radio=4)
r = random.Random(8)
for y, n, w in ((-8, 5, 8), (-13, 6, 11), (-18, 6, 13)):
    for j in range(n): diablo(T, -w + 2 * w * (j + 0.5) / n, y + r.uniform(-1, 1), r, s=r.choice((0.9, 1.1)), tiembla=True)
T.c(0, (-3.0, 7.0, 5.0), (0, -20, 9.5), 50, 3).c(41, (-1.5, 3.0, 5.0), (0, -20, 9.5), 48, -2, "io")
T.tiembla = [(0, 42, 0.05)]

# ---------------------------------------------------------------- 42: "Memes... ¡al ataque!"
T = E["42"] = Tramo(80, HUECO)
incendio(T, 0); RELLENO(T, 1, 26, 1500)
p = T.act["pacu"] = Tr("pacu", x=0, y=12, yaw=0)
p.k(0, dict(PARADO, **{"head.nod": 14.0})).k(20, dict(PUNOS, **{"head.nod": 4.0}), "io").k(44, dict(PUNOS, **{"torso.pitch": -8.0})).k(50, pose(tp=16, tw=-16, ht=14, hn=-6, la=(-30, 40), ra=(104, 4), ll=(34, 10), rl=(-26, 10)), "back", y=12.6).k(79, pose(tp=18, tw=-18, ht=16, hn=-6, la=(-32, 40), ra=(106, 4), ll=(34, 10), rl=(-26, 10)))
p.caras = [(0, "decidido"), (48, "furious")]
gentio(T, [(5.5, 5), (0.5, 6), (-4.5, 7)], seed=2, ancho=8.6, evita=1.5)
for n, x in (("diez", 3.9), ("siete", -3.9)):
    a = T.act[n] = Tr(n, x=x, y=8.6, yaw=0); a.k(0, CRUZ).k(44, CRUZ).k(52, dict(PUNOS), "back").k(79, PUNOS); a.caras = [(0, "smug"), (48, "angry")]
portal(T, -6, -10, 0.3, 1.8, f0=-1); portal(T, 6, -11, 0.3, 1.8, f0=-1, color="azul"); portal(T, 0, -14, 9.0, 1.8, f0=-1)
sigue(T, p, 48, 80, s=0.62, luz=500)
T.e(49, "onda", pos=(0, 12.2, 4.0), yaw=0, seed=5, frames=12, s=10); T.e(49, "corona", pos=(0, 12, 0), s=3.4, frames=12, color="#bfeaff"); T.e(49, "crater", pos=(0, 12, 0), s=1.8, frames=31, seed=6)
T.c(0, (0.6, 22.4, 4.4), (0, 12, 5.0), 40, 2).c(44, (0.2, 20.4, 4.5), (0, 12, 5.0), 38, 0, "lin").c(53, (-0.6, 29.5, 2.2), (0, 9, 5.2), 48, -4, "out").c(79, (-0.4, 31.5, 2.0), (0, 8, 5.6), 48, -2, "lin")
T.tiembla = [(49, 31, 0.22), (49, 10, 0.6)]

VESTIDO = {"diez": [["pelo_diez@Head", 0, 99]], "siete": [["pelo_siete@Head", 0, 99]]}
if __name__ == "__main__":
    for k, T in E.items():
        os.makedirs(os.path.join(sys.argv[1], k), exist_ok=True); d = T.json("esp_" + k)
        d["held"] = {a: VESTIDO[a] for a in T.act if a in VESTIDO}
        json.dump(d, open(os.path.join(sys.argv[1], k, "bake.json"), "w")); print(k, T.n, end="  ")
    print("total", sum(T.n for T in E.values()))
