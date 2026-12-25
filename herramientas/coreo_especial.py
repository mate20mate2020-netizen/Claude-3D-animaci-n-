"""Especial de Año Nuevo "La bestia que se comió el Año Nuevo", por tramos (mismo sistema que coreo_pelea.py).
Uso (desde town-story-engine): python3 ../herramientas/coreo_especial.py <carpeta>
Acto 1: cuenta regresiva, cae la bestia, se traga el 2027 y prende fuego el pueblo. Cámara del lado +y; la gente mira a -y (yaw 180)."""
from coreo_pelea import *  # noqa: F401,F403
from coreo_pelea import AZUL, aura, BASE, pelea, Tr, Tramo, pose, GUARDIA, PARADO, math, os, json, sys, random

FIESTA, RUINAS = "plaza_pueblo", "plaza_ruinas"
E = {}
GENTE = [("pacu", 0.2, 0.6), ("grandma", -4.6, 1.6), ("mia", 4.6, 1.8), ("mayor", -8.2, 4.0), ("kai", 8.4, 4.2), ("mom", -2.9, 6.4), ("dad", 3.0, 6.6), ("holly", -7.4, 9.0), ("gary", 7.2, 9.4)]
R = random.Random(9)
FESTEJA = lambda b: pose(tp=-4, hn=-14, la=(168 if b else 140, 16), ra=(140 if b else 168, 16), ll=(10, 8), rl=(-8, 8))
SUSTO = pose(tp=-16, hn=-26, la=(60, 40, 20), ra=(60, 40, 20), ll=(18, 8), rl=(-14, 10))
MIRA_ARRIBA = pose(tp=-6, hn=-30, la=(10, 14), ra=(10, 14), ll=(8, 9), rl=(-8, 9))


def bestia(T, estilo, x, y, yaw=0, s=3.2, path=None, vis=None):
    p = dict(kind="turkey", style="devorador:" + estilo, pos=[x, y, 0], yaw=yaw, scale=s)
    if path:
        p["path"] = path
    if vis:
        p["vis"] = vis
    T.props.append(p)


def gente(T, lista=GENTE, yaw=180):
    for n, x, y in lista:
        T.act[n] = Tr(n, x=x, y=y, yaw=yaw)
    return T.act


def festejo(a, f0, f1, fase):
    """Saltitos con los brazos arriba, cada uno a su ritmo."""
    f, b = f0 - fase, 0
    while f < f1:
        a.k(max(f0, f), FESTEJA(b), "io", z=0.0)
        a.k(max(f0, f) + 4, FESTEJA(1 - b), "out", z=0.55)
        f, b = f + 8, 1 - b
    return a


ANIO = (0, -14.5, 15.0)
FUEGOS = [(-25, -25, 9), (-44, -16, 9), (44, -16, 9), (0, -36, 8), (25, -30, 8), (-14, -26, 5)]     # dónde arde el pueblo


def incendio(T, f0=0, cuales=FUEGOS, paso=0):
    for i, (x, y, s) in enumerate(cuales):
        f = f0 + i * paso
        T.e(f, "llamas", pos=(x, y + 2, 3.0), s=s * 1.6, ancho=s * 1.7, frames=T.n - f + 2, seed=i + 3)
    T.e(f0, "brasas", pos=(0, 2, 0), s=16, frames=T.n - f0 + 2, n=60, seed=2)


# ---------------------------------------------------------------- 1: la cuenta regresiva, desde atrás de la gente
T = E["1"] = Tramo(60, FIESTA)
T.look = "pueblo_noche"
for i, a in enumerate(gente(T).values()):
    festejo(a, 0, 60, i * 3 % 8)
    a.caras = [(0, "grin")]
T.e(0, "letrero", texto="2027", s=6.4, frames=61, puntos=[(0, *ANIO, 0.96), (14, *ANIO, 1.05), (28, *ANIO, 0.96), (42, *ANIO, 1.05), (56, *ANIO, 0.96)])
T.e(0, "luz", pos=(0, -9, 14), color="#ffcf5a", energia=9000, frames=900, radio=3)
T.c(0, (3.0, 30, 3.2), (0, -12, 9.6), 46, 2).c(59, (0.6, 25, 2.6), (0, -12, 10.2), 46, 0, "lin")

# ---------------------------------------------------------------- 2: las caras; algo tapa la luz
T = E["2"] = Tramo(46, FIESTA)
T.look = "pueblo_noche"
for i, a in enumerate(gente(T).values()):
    festejo(a, 0, 22, i * 3 % 8)
    a.k(26, MIRA_ARRIBA, "io", z=0).k(32 + i % 3, SUSTO, "out", y=a.last["y"] + 0.4).k(45, SUSTO)
    a.caras = [(0, "grin"), (23, "neutral"), (30 + i % 3, "shock")]
T.e(0, "luz", pos=(0, -9, 14), color="#ffcf5a", energia=9000, frames=78, radio=3)
T.c(0, (-2.6, -15.0, 4.6), (0.2, 5, 3.8), 46, -3).c(22, (-1.4, -13.0, 4.4), (0.2, 5, 3.8), 46, 0, "lin").c(45, (0.2, -9.4, 6.4), (0.2, 4, 3.4), 44, 3)
T.tiembla = [(24, 22, 0.10)]

# ---------------------------------------------------------------- 3: cae del cielo, aplasta la municipalidad y se traga el año
T = E["3"] = Tramo(78, RUINAS)
bestia(T, "muerde:2.0", 0, -36.5, path=[[0, 0, -36.5, 0, 60], [0.21, 0, -36.5, 0, 0]])
for i, a in enumerate(gente(T).values()):
    a.k(0, SUSTO).k(6, SUSTO, z=0.0).k(9, SUSTO, "out", z=0.9).k(13, SUSTO, "in", z=0).k(30, SUSTO, "io", y=a.last["y"] + 1.5).k(50 + i % 4, SUSTO).k(56, pose(tp=-26, hn=-20, la=(110, 40), ra=(110, 40), ll=(26, 8), rl=(-10, 10)), "out", y=a.last["y"] + 2.6)
    a.caras = [(0, "shock")]
T.e(0, "letrero", texto="2027", s=6.4, frames=48, puntos=[(0, *ANIO, 1.0), (5, *ANIO, 1.0), (7, 0, -14.5, 16.2, 1.03), (11, *ANIO, 1.0), (45, *ANIO, 1.0), (48, 0, -19, 15.4, 0.35)])
T.e(5, "corona", pos=(0, -30, 0), s=15, frames=16)
T.e(5, "piedras", pos=(0, -24, 0), s=3.2, frames=60, n=34, fuerza=19, seed=4)
T.e(5, "crater", pos=(0, -22, 0), s=7, frames=74, seed=5)
T.e(0, "luz", pos=(0, -9, 14), color="#ffcf5a", energia=9000, frames=70, radio=3)
T.e(48, "chispas", pos=(0, -13, 15), s=6, frames=12, n=16, seed=3)
T.e(48, "onda", pos=(0, -13, 15), yaw=0, seed=5, frames=12, s=17)
T.c(0, (0.8, 28, 3.6), (0, -14, 12.0), 54, 0).c(30, (-1.6, 26, 4.0), (0, -14, 14.0), 56, -3, "lin").c(48, (-0.6, 24, 5.0), (0, -14, 13.6), 52, 0).c(77, (0.0, 22.5, 5.6), (0, -14, 13.6), 50, 3, "lin")
T.e(0, "luz", pos=(-16, -8, 12), color="#ff8a5a", energia=9000, frames=900, radio=4)
T.e(0, "luz", pos=(18, -12, 26), color="#8aa0ff", energia=12000, frames=900, radio=4)
T.tiembla = [(5, 18, 0.9), (48, 12, 0.5)]

# ---------------------------------------------------------------- 4: primer plano: mastica, traga y le baja la luz por la garganta
T = E["4"] = Tramo(44, RUINAS)
bestia(T, "muerde:0.0", 0, -36.5)
for f in range(2, 26, 6):
    T.e(f, "luz", pos=(0, -13.5, 14.8), color="#ffcf3a", energia=5200, frames=8, radio=0.8)
    T.e(f, "chispas", pos=(0, -12, 14.4), s=3.4, frames=7, n=8, seed=f)
T.e(27, "luz", pos=(0, -19, 10), color="#ffcf3a", energia=6000, frames=16, radio=1.0)
T.c(0, (-9.0, 8.0, 10.0), (0, -17, 16.6), 46, -6).c(43, (-6.0, 4.0, 11.0), (0, -17, 17.4), 46, 5, "lin")
T.e(0, "luz", pos=(-14, -4, 14), color="#ff9a6a", energia=5000, frames=900, radio=4)

# ---------------------------------------------------------------- 5: ruge y el pueblo se prende casa por casa; la gente corre
T = E["5"] = Tramo(56, RUINAS)
bestia(T, "rugido", 0, -36.5)
incendio(T, 6, paso=5)
for i, (x, y, s) in enumerate(FUEGOS):
    T.e(6 + 5 * i, "fuego", pos=(x, y + 4, 7), s=9, frames=16, seed=i, n=9)
for i, (n, x, y) in enumerate(GENTE[1:]):
    a = T.act[n] = Tr(n, x=x, y=y - 2, yaw=0)
    for f in range(0, 56):
        q = pelea._paso((f + i * 2) % 7, ((f + i * 2) // 7) % 2)
        a.k(f, dict(BASE, **{c: v for c, v in q.items() if not c.startswith("root")}), "lin", y=y - 2 + 0.26 * max(0, f - i), x=x * (1 + 0.010 * f), z=0.15 + 0.25 * math.sin(math.pi * ((f + i * 2) % 7) / 7))
    a.caras = [(0, "scream")]
T.c(0, (2.5, 31, 3.0), (0, -12, 11.5), 56, -3).c(55, (-2.0, 28, 2.6), (0, -12, 12.5), 56, 4, "lin")
T.tiembla = [(0, 56, 0.16)]

# ---------------------------------------------------------------- 6: el zarpazo que revienta una casa
for nom, n, d, fondo in (("6a", 13, 0, "plaza_ruinas_casa"), ("6b", 38, 13, "plaza_ruinas_sin")):          # d = cuadros que ya pasaron
    T = E[nom] = Tramo(n, fondo)
    bestia(T, "golpe:%.4f" % (d / 24), 10.5, -47, yaw=-14)
    incendio(T, 0, [q for q in FUEGOS if q[0] != 25])
    if d:
        T.e(0, "derrumbe", archivo="zarpazo", pos=(25, -31, 0), yaw=8, cols=("#f2dd8c", "#b8433a"), frames=38, hollin=0.45)
        for q in ((2, 25, -22, 2, 9), (9, 20, -21, 0, 11), (16, 29, -21, 0, 11)):
            T.e(q[0], "polvo_real", pos=q[1:4], s=q[4], frames=38 - q[0], n=3, seed=q[0])
        T.e(0, "fuego", pos=(27, -25, 8), s=6, frames=12, n=9, seed=2)
        T.e(0, "corona", pos=(24, -25, 0), s=9, frames=9)
        T.e(1, "onda", pos=(24, -22, 7), yaw=0, seed=5, frames=11, s=16)
        T.e(12, "llamas", pos=(25, -26, 2.5), s=15, ancho=17, frames=28, prende=1, seed=9)
        T.c(0, (31, 13, 2.6), (20, -28, 10.6), 56, -3).c(37, (28, 15, 3.0), (19, -28, 11.0), 56, 1)
        T.tiembla = [(0, 18, 0.9)]
    else:
        T.c(0, (31, 11, 2.6), (19, -28, 11.4), 56, 5).c(12, (30, 10, 2.4), (19, -28, 11.0), 56, 5, "lin")

# ---------------------------------------------------------------- 7: el pueblo en llamas; Pacu aprieta los puños
T = E["7"] = Tramo(64, RUINAS)
bestia(T, "rugido", 0, -40)
incendio(T, 0)
p = T.act["pacu"] = Tr("pacu", x=-1.3, y=6.0, yaw=180)
PUNOS = pose(tp=6, hn=6, la=(-8, 20), ra=(-8, 20), ll=(12, 12), rl=(-12, 12))
p.k(0, PARADO).k(24, PARADO).k(32, PUNOS, "out").k(40, PUNOS).k(63, PUNOS)
p.caras = [(0, "angry")]
T.c(0, (3.0, 27, 9.5), (0, -14, 10.6), 54, 0).c(63, (0.4, 22.0, 3.2), (-0.4, -14, 11.4), 52, -2)
T.tiembla = [(0, 64, 0.05)]

# ---------------------------------------------------------------- 8: la cara de Pacu, con el fuego atrás
T = E["8"] = Tramo(58, RUINAS)
p = T.act["pacu"] = Tr("pacu", x=0, y=4.0, yaw=180)
p.k(0, dict(PUNOS, **{"head.nod": 24.0})).k(12, dict(PUNOS, **{"head.nod": 24.0})).k(18, dict(PUNOS, **{"head.nod": -4.0}), "back").k(57, dict(PUNOS, **{"head.nod": -5.0}), "lin")
p.caras = [(0, "sad"), (15, "decidido")]
T.e(0, "luz", pos=(3.5, -7, 8), color="#fff0e0", energia=1500, frames=900, radio=2)
for i, (x, y, s) in enumerate(((-13, 48, 11), (12, 48, 12), (0, 50, 9), (-30, 50, 12), (30, 50, 12))):
    T.e(0, "llamas", pos=(x, y, 3), s=s * 1.6, ancho=s * 1.7, frames=18, seed=i + 13)
    T.e(19, "llamas", pos=(x, y, 2), s=s * 0.8, ancho=s * 1.7, frames=41, seed=i + 13)      # el estallido achica el fuego
T.e(0, "brasas", pos=(0, 6, 0), s=9, frames=60, n=50, seed=5)
T.e(6, "aura_viva", pos=(0, 4, 0), s=1.0, previa=12, frames=54, seed=2)
T.c(0, (1.6, -7.5, 4.6), (0, 4, 4.4), 44, 4).c(17, (1.0, -6.0, 4.6), (0, 4, 4.5), 44, 2, "lin").c(22, (0.5, -12.0, 2.4), (0, 4, 5.0), 48, -4, "out").c(57, (-0.3, -8.6, 2.8), (0, 4, 4.9), 48, -2, "lin")
T.tiembla = [(18, 14, 0.22), (32, 26, 0.035)]

if __name__ == "__main__":
    for k, T in E.items():
        os.makedirs(os.path.join(sys.argv[1], k), exist_ok=True)
        json.dump(T.json("esp_" + k), open(os.path.join(sys.argv[1], k, "bake.json"), "w"))
        print(k, T.n, end="  ")
    print("total", sum(T.n for T in E.values()))
