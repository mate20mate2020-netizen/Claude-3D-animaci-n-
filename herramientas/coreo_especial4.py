"""Especial de Año Nuevo, acto 4: la pelea. Pacu vuelve con el aura encendida y le gana al comandante; "Uno menos".
Uso (desde town-story-engine): python3 ../herramientas/coreo_especial4.py <carpeta>
22, 23, 24 y 26 salen de coreo_pelea.py (la pelea ya aprobada) llevadas a la plaza en llamas, con las auras nuevas."""
import copy
from coreo_pelea import *  # noqa: F401,F403
from coreo_pelea import AGACHADO, CARGA, EASE, GUARDIA, MANO_PISO, PARADO, PINA_D, PINA_I, S, Tr, Tramo, estela, pose, math, os, json, sys
from coreo_especial import PUNOS, SUSTO, bestia, incendio
from coreo_especial2 import AURA_R, ESTRELLA, HUECO, Y

TABLAS = "plaza_ruinas_tablas"
E = {}
LADRILLO = ("#c98a78", "#5b4038")
RELLENO = lambda T, x, y, e=1400: T.e(0, "luz", pos=(x, y, 9), color="#fff0e0", energia=e, frames=900, radio=2)
FUERTE = pose(tp=-12, hn=-16, la=(-24, 56), ra=(-24, 56), ll=(16, 14), rl=(-16, 14))


def sigue(T, a, f0, f1, s=0.7, rojo=False, seed=2, piso=True, **k):
    cam = [[a.cuadro(f)["loc"][0], a.cuadro(f)["loc"][1], max(0.0, a.en(f)["root.z"])] for f in range(f0, f1 + 1)]
    T.e(f0, "aura_viva", camino=cam, s=s, frames=f1 - f0, seed=seed, piso=piso, **dict(dict(luz=900, n=18), **(AURA_R if rojo else {}), **k))


def mudar(k, fondo, dy=Y):
    """Un tramo de la pelea vieja, corrido a la línea y = dy, sin las auras de papel."""
    T = copy.deepcopy(S[k])
    T.set = fondo
    T.fx = [e for e in T.fx if e["tipo"] not in ("aura", "sol")]
    for a in T.act.values():
        for q in a.keys:
            q[1]["root.y"] += dy
    for c in T.cam:
        c[1][1] += dy; c[1][4] += dy
    for e in T.fx:
        for c in ("pos", "hasta"):
            if c in e: e[c] = (e[c][0], e[c][1] + dy, e[c][2])
        if "puntos" in e: e["puntos"] = [(q[0], q[1] + dy, q[2]) for q in e["puntos"]]
        if e["tipo"] == "piedras": e["cols"] = LADRILLO
    return T


def espejo(T):
    """Da vuelta todo el tramo en x (izquierda por derecha)."""
    for a in T.act.values():
        for i, (f, p, e) in enumerate(a.keys):
            q = dict(p)
            for c in p:
                if c[:4] in ("larm", "rarm", "lleg", "rleg"):
                    q[("r" if c[0] == "l" else "l") + c[1:]] = p[c]
            for c in ("torso.twist", "torso.roll", "head.turn", "head.tilt", "root.x", "root.yaw"):
                q[c] = -p[c]
            a.keys[i] = (f, q, e)
    for c in T.cam:
        for j in (0, 3, 7): c[1][j] *= -1
    for e in T.fx:
        for c in ("pos", "hasta"):
            if c in e: e[c] = (-e[c][0],) + tuple(e[c][1:])
        if "puntos" in e: e["puntos"] = [(-q[0],) + tuple(q[1:]) for q in e["puntos"]]
        if "yaw" in e: e["yaw"] = -e["yaw"]
    return T


# ---------------------------------------------------------------- 20: el Rojo ya festeja... y del cielo cae un cometa azul
T = E["20"] = Tramo(60, HUECO)
bestia(T, "rugido", 0, -40)
incendio(T, 0)
RELLENO(T, 1, 26)
r = T.act["rival"] = Tr("rival", x=-3.4, y=Y, yaw=-14)
SACUDE = lambda u: pose(tp=2, hn=6, la=(64 + 16 * u, -8, 26), ra=(64 - 16 * u, -8, 26), ll=(6, 9), rl=(-6, 9))      # se sacude las manos: "listo"
for f in range(0, 17, 4):
    r.k(f, SACUDE(1 if f // 4 % 2 else -1), "io")
r.k(20, pose(tp=-6, hn=-20, ht=30, la=(20, 30), ra=(20, 30), ll=(8, 9), rl=(-8, 9)), "out").k(25, pose(tp=-16, hn=-10, la=(80, 50), ra=(80, 50), ll=(30, 10), rl=(-10, 10)), "out", x=-4.8, yaw=-60).k(38, dict(GUARDIA), "io").k(59, GUARDIA)
r.caras = [(0, "smug"), (18, "shock"), (40, "furious")]
p = T.act["pacu"] = Tr("pacu", x=40, y=Y, yaw=52, z=36)
p.k(0, MANO_PISO).k(13, MANO_PISO).k(23, MANO_PISO, "lin", x=3.6, z=0).k(34, MANO_PISO).k(42, PUNOS, "back").k(59, PUNOS)
p.caras = [(0, "decidido")]
p.no.append((0, 14))
C = [(40 - 36.4 * (f - 13) / 10, Y, 38 - 36 * (f - 13) / 10) for f in range(13, 24)]
T.e(13, "cinta", puntos=C, color="#2f8dff", ancho=2.4, seed=1)
T.e(13, "cinta", puntos=[(a, b + 0.1, c) for a, b, c in C], color="#e8fbff", ancho=1.0, seed=2)
T.e(12, "luz", pos=(12, Y + 6, 14), color="#4fb4ff", energia=5000, frames=11, radio=3)
T.e(23, "crater", pos=(3.6, Y, 0), s=2.3, frames=38, seed=7)
T.e(23, "piedras", pos=(3.6, Y, 0), s=1.5, frames=36, n=28, fuerza=11, seed=8, cols=LADRILLO)
T.e(23, "corona", pos=(3.6, Y, 0), s=3.4, frames=12, color="#bfeaff")
T.e(23, "onda", pos=(3.6, Y, 2.5), yaw=0, seed=5, frames=10, s=8)
sigue(T, p, 23, 60, s=0.8, luz=1100)
T.mira = 45
T.c(0, (-1.6, 23.0, 2.6), (-3.2, Y, 3.9), 44, 4).c(12, (-1.4, 22.0, 2.6), (-3.0, Y, 4.0), 44, 4, "lin").c(19, (0.0, 34.0, 3.0), (-0.5, Y, 6.2), 50, 0, "io").c(26, (0.0, 33.0, 2.8), (-0.6, Y, 5.8), 50, -3, "lin")
T.c(38, (0.6, 33.5, 1.8), (-0.6, Y, 5.6), 48, -4, "io").c(59, (-0.4, 31.5, 1.8), (-0.6, Y, 5.4), 48, -1, "lin")
T.tiembla = [(12, 11, 0.12), (23, 15, 0.8)]

# ---------------------------------------------------------------- 21: se tiran uno contra el otro y chocan los puños
T = E["21"] = Tramo(52, HUECO)
bestia(T, "rugido", 0, -40)
incendio(T, 0)
RELLENO(T, 0, 26, 1100)
p, r = Tr("pacu", x=7.4, y=Y, yaw=90), Tr("rival", x=-7.4, y=Y, yaw=-90)
T.act = dict(pacu=p, rival=r)
for a, d in ((p, 1), (r, -1)):
    EMP = dict(PINA_D, **{"torso.pitch": 26.0})                       # empujan puño contra puño
    a.k(0, AGACHADO).k(5, AGACHADO, "io", x=7.8 * d).k(10, dict(CARGA, **{"torso.pitch": 24.0}), "lin", x=4.2 * d, z=0.5).k(12, PINA_D, "in", x=1.85 * d, z=0)
    for f in range(15, 33, 3):
        a.k(f, dict(EMP, **{"torso.pitch": 26.0 + (2 if f % 2 else -2)}), "lin", x=(1.85 + (0.10 if f % 2 else 0)) * d)
    a.k(36, pose(tp=-20, hn=-10, la=(70, 50), ra=(70, 50), ll=(40, 10), rl=(10, 12)), "out", x=4.6 * d, z=0.8).k(41, MANO_PISO, "in", x=6.2 * d, z=0).k(48, dict(MANO_PISO), "out", x=7.4 * d).k(51, AGACHADO, "io")
p.caras, r.caras = [(0, "decidido"), (14, "furious"), (34, "pain"), (41, "decidido")], [(0, "evil"), (14, "furious"), (34, "pain"), (41, "furious")]
estela(T, p, 9, 13, "Right Arm", AZUL, 0.8); estela(T, r, 9, 13, "Right Arm", ROJO, 0.8)
for f in (6, 8, 10):
    T.e(f, "lineas", pos=(0, Y, 0), seed=f, frames=2, n=16)
T.e(12, "onda", pos=(0, Y, 3.8), yaw=0, seed=5, frames=11, s=9)
T.e(12, "corona", pos=(0, Y, 0), s=3.2, frames=11)
T.e(12, "crater", pos=(0, Y, 0), s=2.7, frames=40, seed=12)
T.e(12, "piedras", pos=(0, Y, 0), s=1.3, frames=30, n=26, fuerza=11, seed=3, cols=LADRILLO)
for f in range(13, 33, 3):
    T.e(f, "chispas", pos=(0, Y + 0.7, 4.3), s=1.5, frames=4, n=8, seed=f)
    T.e(f, "luz", pos=(0, Y + 4, 5), color="#ffffff" if f % 2 else "#c9a0ff", energia=450, frames=2, radio=0.6)
T.e(33, "esfera", pos=(0, Y - 1.5, 4.4), s=4.6, frames=9, seed=4, rayos=5)
T.e(33, "onda", pos=(0, Y, 4.0), yaw=0, seed=8, frames=12, s=12)
T.e(33, "fuego", pos=(0, Y - 2.0, 4.0), s=2.6, frames=16, n=10, seed=5)
T.e(33, "piedras", pos=(0, Y, 0), s=1.5, frames=19, n=22, fuerza=13, seed=9, cols=LADRILLO)
sigue(T, p, 0, 52, s=0.66, seed=2); sigue(T, r, 0, 52, s=0.66, rojo=True, seed=8)
T.mira = 40
T.c(0, (1.6, 44.0, 2.4), (0, Y, 6.8), 48, -3).c(8, (1.0, 41.0, 2.2), (0, Y, 6.2), 48, 0, "lin").c(12, (0.8, 25.0, 1.5), (0, Y, 4.2), 46, 5, "out").c(32, (-0.8, 21.5, 1.5), (0, Y, 4.1), 44, -4, "lin").c(37, (0, 41.0, 2.2), (0, Y, 6.0), 50, 0, "out").c(51, (0, 42.5, 2.2), (0, Y, 6.2), 50, 2, "lin")
T.tiembla = [(12, 10, 0.7), (16, 17, 0.14), (33, 14, 0.85)]

# ---------------------------------------------------------------- 22: mano a mano
T = E["22"] = mudar("f", HUECO)
bestia(T, "rugido", 0, -40)
incendio(T, 0)
RELLENO(T, 2, 26, 1000); RELLENO(T, 11, 15, 600); RELLENO(T, -11, 15, 600)
p, r = T.act["pacu"], T.act["rival"]
sigue(T, p, 0, 76, s=0.58, seed=2, luz=330); sigue(T, r, 0, 76, s=0.58, rojo=True, seed=8, luz=330)
p.caras = [(0, "decidido"), (39, "pain"), (45, "decidido")]

# ---------------------------------------------------------------- 23: choques en el aire, arriba del pueblo
T = E["23"] = mudar("e", HUECO)
bestia(T, "rugido", 0, -40)
incendio(T, 0)
RELLENO(T, 0, 26, 1500)
p, r = T.act["pacu"], T.act["rival"]
for i, (cx, cz, f) in enumerate(((0, 6.5, 0), (-3.4, 12, 7), (3.4, 9.5, 14), (-2.6, 5.5, 21), (1.6, 14, 28), (0, 7, 36))):
    f1 = min(50, f + (6 if i < 5 else 14))
    sigue(T, p, f, f1, s=0.6, seed=2 + i, piso=False, n=8); sigue(T, r, f, f1, s=0.6, rojo=True, seed=9 + i, piso=False, n=8)

# ---------------------------------------------------------------- 24: el golpe final, en cámara lenta
T = E["24"] = mudar("g", "arena_negra", 0)
T.fx = [e for e in T.fx if e["tipo"] != "cinta"]
sigue(T, T.act["pacu"], 0, 34, s=0.62, seed=2, luz=500)
T.act["pacu"].caras = [(0, "decidido")]

# ---------------------------------------------------------------- 25: el vecino terminó de arreglar su casa...
T = E["25a"] = Tramo(50, TABLAS)
g = T.act["gary"] = Tr("gary", x=62.0, y=12.4, yaw=128)
MART = lambda u: pose(tp=6, hn=-4, la=(84, 10), ra=(70 + 70 * u, 6, 10), ll=(10, 8), rl=(-10, 8))
for f in range(0, 16, 5):
    g.k(f, MART(1), "io").k(f + 3, MART(0), "in")
CINTURA = pose(tp=-8, hn=-8, la=(-14, 38, 40), ra=(-14, 38, 40), ll=(6, 10), rl=(-6, 10))
g.k(24, CINTURA, "io", x=66.0, y=11.8, yaw=-82).k(31, dict(CINTURA, **{"head.tilt": 9.0}), "io").k(38, dict(CINTURA, **{"head.tilt": -7.0}), "io").k(43, dict(CINTURA, **{"head.turn": 44.0}), "io").k(49, dict(CINTURA, **{"head.turn": 50.0}))
g.caras = [(0, "neutral"), (20, "joy"), (43, "sus"), (47, "shock")]
for f in (3, 8, 13, 18):
    T.e(f, "chispas", pos=(60.3, 10.6, 5.0), s=0.7, frames=3, n=5, seed=f)
VEC = lambda T: (T.e(0, "luz", pos=(80, 18, 9), color="#fff0e0", energia=2600, frames=900, radio=2), T.e(0, "brasas", pos=(62, 8, 0), s=16, frames=60, n=24, seed=4))
VEC(T)
T.mira = 40
T.c(0, (86, 10.0, 3.2), (59, 9.6, 5.8), 48, 0).c(49, (84.0, 10.0, 3.2), (59, 9.6, 5.8), 48, 0, "lin")
T.tiembla = [(42, 8, 0.10)]

T = E["25b"] = Tramo(46, HUECO)                                       # ...y el Rojo se la vuelve a romper
g = T.act["gary"] = Tr("gary", x=66.0, y=11.8, yaw=-82)
RENDIDO = pose(tp=30, hn=30, la=(8, 6), ra=(8, 6), ll=(88, 10), rl=(80, 10))
g.k(0, dict(CINTURA, **{"head.turn": 50.0})).k(3, pose(tp=-20, hn=-16, la=(50, 80), ra=(50, 80), ll=(30, 10), rl=(-10, 12)), "out", x=66.4, y=13.0).k(12, SUSTO, "io").k(20, SUSTO).k(30, pose(tp=-4, hn=-30, la=(20, 30), ra=(20, 30), ll=(8, 10), rl=(-8, 10)), "io").k(45, pose(tp=6, hn=-34, la=(10, 14), ra=(10, 14), ll=(8, 10), rl=(-8, 10)), "io")
g.caras = [(0, "shock"), (14, "terror"), (30, "teary")]
r = T.act["rival"] = Tr("rival", x=59.0, y=Y, yaw=-90, z=1.3)
r.k(0, ESTRELLA).k(9, dict(ESTRELLA, **{"torso.roll": 30.0}), "lin", x=88.0, z=9.0)
r.caras = [(0, "scream")]
r.no.append((9, 99))
MADERA = ("#dba768", "#a86e3a")
T.e(0, "piedras", pos=(59.6, Y, 4), s=2.4, frames=46, n=52, fuerza=10, empuje=(12, -2.5, 0), seed=7, cols=MADERA)
T.e(0, "humo", pos=(60, Y, 4), s=4.0, frames=14, seed=7)
for f in (0, 2, 4):
    T.e(f, "chispas", pos=(62 + 3 * f, Y, 5), s=2.4, frames=4, n=9, seed=f)
VEC(T)
T.mira = 30
T.c(0, (84.0, 10.0, 3.2), (59, 9.6, 5.8), 48, 4).c(18, (87.0, 9.9, 5.0), (62, 9.8, 4.8), 48, -2, "out").c(45, (82.0, 11.0, 4.4), (64, 11.4, 4.2), 46, 0, "io")
T.tiembla = [(0, 18, 0.75)]

# ---------------------------------------------------------------- 26: explota allá lejos, Pacu camina sin mirar y cae el Rojo quemado (se dibuja del cuadro 34 al 131)
T = E["26"] = espejo(mudar("h", HUECO))
T.fx = [e for e in T.fx if e["t"] * 24 > 21.5]
incendio(T, 0)
T.fx = [e for e in T.fx if e["tipo"] != "brasas"]                      # que ninguna chispa le tape la cara
RELLENO(T, -8, 16, 900)
del T.act["rival"]
for c in T.cam:                                                        # Pacu más adentro del cuadro mientras explota
    k = 0.95 * (1 - EASE["io"](max(0.0, min(1.0, (c[0] - 60) / 41))))
    c[1][1] -= k; c[1][4] -= k
T.act["pacu"].caras = [(0, "decidido"), (50, "smug"), (99, "shock"), (112, "smug")]
T.mira = 35

if __name__ == "__main__":
    for k, T in E.items():
        os.makedirs(os.path.join(sys.argv[1], k), exist_ok=True)
        json.dump(T.json("esp_" + k), open(os.path.join(sys.argv[1], k, "bake.json"), "w"))
        print(k, T.n, end="  ")
    print("total", sum(T.n for T in E.values()))
