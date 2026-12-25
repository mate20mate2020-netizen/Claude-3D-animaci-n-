"""Especial de Año Nuevo, acto 4: la pelea. Pacu vuelve con el aura encendida y le gana al comandante; "Uno menos".
Uso (desde town-story-engine): python3 ../herramientas/coreo_especial4.py <carpeta>
22, 23, 24 y 26 salen de coreo_pelea.py (la pelea ya aprobada) llevadas a la plaza en llamas, con las auras nuevas."""
import copy
from coreo_pelea import *  # noqa: F401,F403
from coreo_pelea import AGACHADO, BLOQUEO, CARGA, DOBLADO, EASE, GANCHO, GUARDIA, MANO_PISO, PARADO, PINA_D, PINA_I, S, VOLANDO, Tr, Tramo, estela, pose, math, os, json, sys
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


from casas import COLORES, casa, pide  # noqa: E402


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
for i, sx in enumerate((1, -1)):
    casa(T, 11.0 * sx, -14, i + 1, seed=3 + i)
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
for i, sx in enumerate((1, -1)):                                        # la onda se lleva puestas las dos casas de atrás
    casa(T, 11.0 * sx, -14, i + 1, dict(f=35, de=[-5.5 * sx, 5.5, 3.0], a=[4.5 * sx, -4.0, 6.0], tarda=4, r=6.2, fuerza=420), seed=3 + i, cae=0.95)
    T.e(37, "polvo_real", pos=(9.0 * sx, -8, 0), s=8, frames=15, n=3, seed=i)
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

T.n = 74

# ---------------------------------------------------------------- 27: el Rojo sale volando y atraviesa tres casas, una atrás de otra
T = E["27"] = Tramo(54, HUECO)
incendio(T, 0)
r = T.act["rival"] = Tr("rival", x=-4, y=Y + 3.2, yaw=-90, z=2.6)
xr = lambda f: -4 - 1.24 * f
for f in range(0, 31, 2):
    r.k(f, dict(VOLANDO, **{"torso.pitch": -62.0 - 14 * f, "torso.roll": 10.0 * math.sin(f)}), "lin", x=xr(f), z=2.7 - 0.02 * f)
r.k(33, MANO_PISO, "lin", x=-42.5, z=0).k(53, dict(MANO_PISO, **{"head.nod": -30.0}), "out", x=-43.5)
r.caras = [(0, "scream"), (32, "pain"), (44, "furious")]
for i, cx in enumerate((-15.0, -25.5, -36.0)):
    g = round((abs(cx) - 4 - 4.9) / 1.24)
    casa(T, cx, Y, (0, 3, 4)[i], dict(f=g, de=[4.9, 3.4, 4.4], a=[-4.9, 3.4, 4.0], tarda=8, r=3.7, fuerza=340), seed=11 + i, w=8.5, d=9, h=8.5, cae=0.85)
    for q in ((0, 4.5, 4.6, 2, 4.5), (8, -4.5, 4.6, 2, 5.5), (15, 0, 5.4, 0, 6.5)):
        if g + q[0] < 50: T.e(g + q[0], "polvo_real", pos=(cx + q[1], Y + q[2], q[3]), s=q[4], frames=54 - g - q[0], n=3, seed=g + q[0])
    T.e(g, "fuego", pos=(cx + 3, Y + 1, 4.0), s=2.2 + 0.3 * i, frames=18, n=10, seed=20 + i)
    T.e(g, "onda", pos=(cx + 4.5, Y + 4.6, 4.0), yaw=0, seed=5 + i, frames=9, s=7)
    T.e(g, "luz", pos=(cx + 2, Y + 8, 6), color="#ffb060", energia=1300, frames=6, radio=1.5)
    T.tiembla.append((g, 9, 0.7))
T.e(33, "crater", pos=(-42.5, Y + 3.2, 0), s=2.4, frames=22, seed=4)
T.e(33, "piedras", pos=(-42.5, Y + 3.2, 0), s=1.6, frames=22, n=26, fuerza=11, empuje=(-8, 0, 0), seed=5, cols=LADRILLO)
T.e(33, "corona", pos=(-42.5, Y + 3.2, 0), s=3.4, frames=12)
for f in range(0, 30, 2):
    T.e(f, "lineas", pos=(xr(f), Y, 0), seed=f + 3, frames=2, n=14)
for x in (-14, -28, -42):
    RELLENO(T, x, 26, 2600)
Q = [(xr(f), Y + 3.2, 4.4) for f in range(0, 32)]
T.e(0, "cinta", puntos=Q, color="#ff3a2a", ancho=1.5, seed=1); T.e(0, "cinta", puntos=[(a, b + 0.1, c) for a, b, c in Q], color="#ffd9b0", ancho=0.5, seed=2)
RL = dict(colores=AURA_R["colores"], color_luz=AURA_R["color_luz"], rayo=AURA_R["rayo"], aros=AURA_R["aros"])
T.e(44, "aura_viva", pos=(-43.5, Y + 3.2, 0), s=0.8, frames=10, seed=8, luz=1200, **RL)
T.mira = 50
T.c(0, (xr(0) + 3, 39, 4.0), (xr(0) - 3.5, Y, 7.0), 50, 5).c(30, (xr(30) + 7, 39, 4.0), (xr(30) - 0.5, Y, 7.0), 50, -4, "lin").c(37, (-37.0, 35.0, 2.8), (-41.5, Y, 5.6), 50, 0, "out").c(53, (-39.0, 27.5, 2.0), (-43.2, Y, 5.0), 48, 3, "lin")
T.tiembla += [(0, 30, 0.08), (33, 12, 0.7), (44, 10, 0.3)]

# ---------------------------------------------------------------- 28: vuelve hecho un cometa rojo y se la devuelve
T = E["28"] = Tramo(34, HUECO)
bestia(T, "rugido", 0, -40)
incendio(T, 0)
RELLENO(T, 2, 26)
p, r = Tr("pacu", x=2.4, y=Y, yaw=70), Tr("rival", x=-50, y=Y, yaw=-90, z=1.0)
T.act = dict(pacu=p, rival=r)
p.k(0, PARADO).k(7, dict(PARADO, **{"torso.pitch": -4.0, "head.nod": -4.0}), "io").k(11, BLOQUEO, "out").k(13, BLOQUEO).k(14, DOBLADO, "lin", x=3.0, z=0.8).k(17, dict(DOBLADO), "lin", x=3.5, z=1.4).k(22, VOLANDO, "lin", x=30.0, z=12.0)
p.caras = [(0, "smug"), (7, "shock"), (14, "pain")]
p.no.append((22, 99))
r.k(0, CARGA).k(6, CARGA, "lin", x=-30).k(12, dict(CARGA, **{"torso.pitch": 24.0}), "lin", x=-3.0, z=0.8).k(14, GANCHO, "in", x=0.9, z=0).k(18, GANCHO, "lin", x=1.3, z=0.4).k(26, GUARDIA, "io", z=0).k(33, GUARDIA)
r.caras = [(0, "furious"), (20, "evil")]
Q = [(-50 + 47 * f / 12, Y, 3.6) for f in range(3, 14)]
T.e(3, "cinta", puntos=Q, color="#ff3a2a", ancho=2.2, seed=1); T.e(3, "cinta", puntos=[(a, b + 0.1, c) for a, b, c in Q], color="#fff0c0", ancho=0.8, seed=2)
sigue(T, r, 9, 34, s=0.72, rojo=True, seed=8); sigue(T, p, 0, 13, s=0.62, seed=2)
T.e(14, "fuego", pos=(2.6, Y - 2.4, 4.0), s=2.8, frames=16, n=11, seed=5)
T.e(14, "choque", pos=(2.0, Y + 0.6, 4.0), yaw=-90, seed=4, frames=3, s=2.6)
T.e(14, "onda", pos=(3.0, Y, 4.0), yaw=0, seed=5, frames=11, s=10)
T.e(14, "corona", pos=(2, Y, 0), s=3.2, frames=10)
T.e(14, "crater", pos=(1.6, Y, 0), s=2.4, frames=20, seed=9)
T.e(14, "piedras", pos=(1.6, Y, 0), s=1.4, frames=20, n=24, fuerza=12, seed=3, cols=LADRILLO)
T.e(18, "onda", pos=(9, Y, 5.0), yaw=-70, seed=6, frames=8, s=6)
T.mira = 40
T.c(0, (0.6, 32.0, 2.4), (0.2, Y, 5.4), 48, 2).c(11, (0.8, 30.0, 2.2), (0.4, Y, 5.2), 48, 3, "lin").c(14, (1.6, 24.0, 1.6), (1.6, Y, 4.4), 46, 8, "out").c(17, (1.8, 23.5, 1.6), (1.8, Y, 4.5), 46, 8, "lin").c(23, (0.6, 30.0, 2.4), (2.0, Y, 6.2), 50, -4, "out").c(33, (0.4, 29.0, 2.4), (1.0, Y, 5.6), 50, -2, "lin")
T.tiembla = [(6, 8, 0.15), (14, 14, 0.9)]

# ---------------------------------------------------------------- 29: Pacu se incrusta en una montaña... la hace volar y vuelve
T = E["29"] = Tramo(80, HUECO)
MX, MZ = 122.0, 13.0
p = T.act["pacu"] = Tr("pacu", x=74, y=Y + 3, yaw=90, z=11.0)
CLAVADO = pose(tp=-4, hn=20, la=(14, 88), ra=(14, 88), ll=(14, 24), rl=(14, 24))
p.k(0, dict(VOLANDO, **{"torso.pitch": -40.0})).k(10, dict(ESTRELLA, **{"torso.pitch": -4.0}), "lin", x=MX - 0.4, y=Y, z=MZ).k(26, dict(CLAVADO, **{"head.nod": 30.0}), "out").k(33, CLAVADO, "io").k(38, dict(CLAVADO, **{"head.nod": -2.0}), "io").k(46, dict(PUNOS, **{"torso.pitch": 14.0, "head.nod": 6.0}), "io", x=MX - 2.0).k(63, dict(PUNOS), "io", x=MX - 3.0, z=MZ + 1.0).k(66, dict(CARGA, **{"torso.pitch": 30.0}), "out").k(72, dict(PINA_D, **{"torso.pitch": 60.0}), "in", x=84.0, y=Y + 3, z=11.0)
p.caras = [(0, "scream"), (10, "pain"), (18, "dizzy"), (34, "neutral"), (38, "decidido")]
p.no.append((72, 99))
T.e(0, "rompe", forma="montana", pos=(MX, Y, 0), w=74.0, h=44.0, frames=80, seed=6, demora=3, g=38.0,
    golpes=[(10, (MX - 1, Y, MZ + 3), 5.6, 12, (-14, 0, -30)), (47, (MX + 2, Y, MZ), 90, 54, (6, 0, 20))])
for f, k in ((10, 1.0), (13, 0.7)):
    T.e(f, "onda", pos=(MX - 3.5, Y, MZ + 3), yaw=90, seed=5 + f, frames=12, s=15 * k)
T.e(10, "fuego", pos=(MX - 3, Y, MZ + 3), s=4.4, frames=15, n=12, seed=3)
T.e(10, "piedras", pos=(MX - 3, Y, MZ + 3), s=4.0, frames=44, n=34, fuerza=12, empuje=(-12, 0, 0), seed=4, cols=("#7d6268", "#4b3a47"), piso=False)
for i, (dy, dz) in enumerate(((0, 9.5), (-8, 5), (8, 6), (-7, -5), (7, -4))):                # rajaduras de luz antes de explotar
    T.e(38, "rayo", puntos=[(MX - 3.2, Y + dy * 0.35, MZ + 3 + dz * 0.35), (MX - 3.2, Y + dy * 0.7 + 0.8, MZ + 3 + dz * 0.7), (MX - 3.2, Y + dy * 1.3, MZ + 3 + dz * 1.3)], frames=9, s=0.6, seed=i)
T.e(38, "aura_viva", camino=[[p.cuadro(f)["loc"][0], Y, p.en(f)["root.z"]] for f in range(38, 67)], s=1.0, previa=9, frames=28, seed=5, luz=2600, piso=False)
T.e(47, "esfera", pos=(MX + 6, Y, MZ + 4), s=17, frames=9, seed=4, rayos=7)
T.e(47, "fuego", pos=(MX + 10, Y, MZ + 4), s=13, frames=30, n=16, seed=8)
T.e(47, "onda", pos=(MX - 4, Y, MZ + 4), yaw=90, seed=9, frames=14, s=34)
T.e(66, "onda", pos=(MX - 4, Y, MZ + 3), yaw=90, seed=12, frames=9, s=9)
V2 = [(p.en(f)["root.x"], p.en(f)["root.y"], p.en(f)["root.z"] + 3) for f in range(66, 73)]
T.e(66, "cinta", puntos=V2, color="#2f8dff", ancho=2.4, seed=1); T.e(66, "cinta", puntos=[(a, b, c + 0.1) for a, b, c in V2], color="#e8fbff", ancho=1.0, seed=2)
T.e(0, "luz", pos=(92, 24, 30), color="#ffd8c4", energia=30000, frames=900, radio=5)
T.e(0, "luz", pos=(100, -16, 14), color="#ff9a7a", energia=16000, frames=900, radio=4)
T.mira = 30
T.c(0, (72, 12.0, 8.0), (MX, Y, 17.0), 52, 4).c(10, (76, 11.5, 8.5), (MX, Y, 17.0), 52, 0, "lin").c(24, (92, 10.0, 13.5), (MX, Y, 16.6), 46, -3, "io").c(46, (97, 9.4, 14.0), (MX, Y, 16.8), 44, 2, "lin").c(53, (76, 11.0, 8.0), (MX, Y, 19.0), 54, -3, "out").c(79, (74, 11.0, 8.0), (MX, Y, 19.0), 54, 0, "lin")
T.tiembla = [(10, 14, 1.0), (38, 9, 0.2), (47, 24, 1.2)]

# ---------------------------------------------------------------- 23: choques en el aire, arriba del pueblo
T = E["23"] = mudar("e", HUECO)
bestia(T, "rugido", 0, -40)
incendio(T, 0)
RELLENO(T, 0, 26, 1500)
for i, (x, g, f) in enumerate(((13.0, 12, 10), (-13.0, 10, 24), (0.5, 0, 38))):          # y las casas de abajo pagan los platos rotos
    casa(T, x, -13, (3, 0, 4)[i], dict(f=f + 1, de=[-x * 0.35, 6.0, 7.5], a=[x * 0.25, -4.0, 3.5], tarda=4, r=5.4, fuerza=380), seed=31 + i, cae=0.9)
    T.e(f + 4, "polvo_real", pos=(x, -7, 0), s=8, frames=T.n - f - 4, n=3, seed=i)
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
T.e(0, "polvo_real", pos=(61, Y, 1), s=5, frames=46, n=4, seed=7, color="#d9b8b0")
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
