"""Especial de Año Nuevo, acto 2: la bestia manda a su comandante (el Rojo), la patada, y Pacu atraviesa la única casa sana del pueblo.
Uso (desde town-story-engine): python3 ../herramientas/coreo_especial2.py <carpeta>
Todo pasa sobre la línea y = 8: Pacu a la izquierda de la pantalla (+x), el Rojo a la derecha, cámara del lado +y."""
from coreo_pelea import *  # noqa: F401,F403
from coreo_pelea import AGACHADO, BASE, CARGA, DOBLADO, GUARDIA, MANO_PISO, PARADO, PATADA, Tr, Tramo, estela, pose, math, os, json, sys
from coreo_especial import FUEGOS, PUNOS, RUINAS, SUSTO, bestia, incendio

VECINO, HUECO, COMEDOR = "plaza_ruinas_vecino", "plaza_ruinas_hueco", "cena_navidad"
E, Y = {}, 8.0
ROSA = ("#f0a9b4", "#8a5a48")
AURA_R = dict(colores=("#7a0010", "#ff2438", "#ff9a6a", "#fff2de"), color_luz="#ff3a34", rayo="#ffb09a", aros=("#ffe0d0", "#ff5a4a", "#ff3a3a"))
ESTRELLA = pose(tp=-8, hn=-14, la=(4, 92), ra=(4, 92), ll=(10, 26), rl=(10, 26))
RELLENO = lambda T, x, y, e=1600: T.e(0, "luz", pos=(x, y, 9), color="#fff0e0", energia=e, frames=900, radio=2)


def pacu(T, x, f=0, **k):
    p = T.act["pacu"] = Tr("pacu", x=x, y=Y, yaw=90, **k)
    p.caras = [(0, "decidido")]
    return p


def rojo(T, x, **k):
    r = T.act["rival"] = Tr("rival", x=x, y=Y, yaw=-90, **k)
    r.caras = [(0, "evil")]
    return r


# ---------------------------------------------------------------- 9: la bestia se ríe y manda a su comandante
T = E["9"] = Tramo(56, RUINAS)
bestia(T, "rie:1.35", 0, -36.5)
incendio(T, 0)
T.e(0, "luz", pos=(-12, -4, 16), color="#ff9a6a", energia=6000, frames=900, radio=4)
T.c(0, (-8.0, 12.0, 6.0), (0, -17, 17.0), 46, -5).c(30, (-6.0, 9.0, 6.5), (0, -17, 17.0), 46, -2, "lin").c(36, (3.0, 9.0, 4.5), (1.5, -17, 15.6), 52, 5, "out").c(55, (3.6, 8.0, 4.2), (1.5, -17, 15.6), 52, 6, "lin")
T.tiembla = [(0, 32, 0.05), (33, 8, 0.25)]

# ---------------------------------------------------------------- 10: el Rojo cae como un meteorito
T = E["10"] = Tramo(66, VECINO)
bestia(T, "rugido", 0, -40)
incendio(T, 0)
RELLENO(T, 2, 24)
p, r = pacu(T, 4.2), rojo(T, -4.2)
p.last["yaw"], r.last["yaw"] = 50, -42
p.k(0, dict(PUNOS, **{"head.nod": -22.0})).k(11, dict(PUNOS, **{"head.nod": -16.0})).k(14, pose(tp=-10, tw=10, hn=-4, la=(70, 20, 20), ra=(84, 14, 20), ll=(26, 8), rl=(-20, 8)), "out", x=4.8).k(28, GUARDIA, "io").k(65, GUARDIA)
ENOJO = pose(tp=-12, hn=-16, la=(-24, 56), ra=(-24, 56), ll=(16, 14), rl=(-16, 14))
r.k(0, MANO_PISO, x=-26, z=34).k(11, MANO_PISO, "lin", x=-4.2, z=0).k(33, MANO_PISO).k(42, pose(tp=8, hn=10, la=(6, 16), ra=(6, 16), ll=(10, 10), rl=(-10, 10)), "io").k(47, ENOJO, "back").k(65, ENOJO)
r.no.append((0, 3))
T.e(2, "cinta", puntos=[(-26 + 21.8 * f / 11, Y, 36 - 34 * f / 11) for f in range(2, 12)], color="#ff4a2a", ancho=2.2, seed=1)
T.e(2, "cinta", puntos=[(-26 + 21.8 * f / 11, Y + 0.1, 36 - 34 * f / 11) for f in range(2, 12)], color="#fff0c0", ancho=0.9, seed=2)
T.e(11, "crater", pos=(-4.2, Y, 0), s=2.6, frames=56, seed=7)
T.e(11, "piedras", pos=(-4.2, Y, 0), s=1.6, frames=50, n=30, fuerza=11, seed=8, cols=("#c98a78", "#5b4038"))
T.e(11, "fuego", pos=(-4.2, Y - 1.5, 2.5), s=3.6, frames=20, n=11, seed=6)
T.e(11, "corona", pos=(-4.2, Y, 0), s=3.4, frames=12)
T.e(35, "aura_viva", pos=(-4.2, Y, 0), s=0.85, previa=12, frames=33, seed=8, luz=1300, **AURA_R)
T.c(0, (2.0, 34, 3.4), (0.3, Y, 6.4), 50, 0).c(11, (1.4, 33, 3.0), (0.3, Y, 5.8), 50, -2, "lin").c(27, (0.4, 30, 2.8), (0.4, Y, 5.2), 52, 0, "lin")
T.c(28, (-1.6, 18.0, 1.4), (-4.2, Y, 2.8), 44, 7, corte=True).c(46, (-1.0, 19.0, 1.2), (-4.2, Y, 3.4), 44, 5, "lin").c(50, (-0.6, 23.5, 1.4), (-4.2, Y, 4.8), 46, -3, "out").c(65, (-1.2, 21.5, 1.4), (-4.2, Y, 4.6), 46, -4, "lin")
T.tiembla = [(11, 14, 0.8), (47, 12, 0.3)]
T.mira = 45

# ---------------------------------------------------------------- 11: cara a cara, con la bestia en el medio
T = E["11"] = Tramo(38, VECINO)
bestia(T, "rugido", 0, -40)
incendio(T, 0)
RELLENO(T, 0, 26, 1200)
p, r = pacu(T, 4.4), rojo(T, -4.4)
p.last["yaw"], r.last["yaw"] = 55, -55
p.k(0, GUARDIA).k(20, dict(GUARDIA, **{"torso.pitch": 14.0}), "io").k(37, dict(GUARDIA, **{"torso.pitch": 16.0}), "lin")
r.k(0, ENOJO).k(12, GUARDIA, "io").k(37, dict(GUARDIA, **{"torso.pitch": 14.0}), "lin")
T.e(0, "aura_viva", pos=(4.4, Y, 0), s=0.72, frames=39, seed=2, luz=1000)
T.e(0, "aura_viva", pos=(-4.4, Y, 0), s=0.72, frames=39, seed=8, luz=1000, **AURA_R)
T.e(0, "brasas", pos=(0, 4, 0), s=16, frames=40, n=60, seed=2)
T.mira = 30
T.c(0, (2.0, 38.0, 2.4), (0, Y, 6.8), 48, -3).c(37, (-0.6, 34.0, 2.0), (0, Y, 6.2), 48, 2, "lin")
T.tiembla = [(0, 38, 0.05)]

# ---------------------------------------------------------------- 12: desaparece... ¡y patada!
T = E["12"] = Tramo(28, VECINO)
bestia(T, "rugido", 0, -40)
incendio(T, 0)
RELLENO(T, 3, 24)
p, r = pacu(T, 5.0), rojo(T, -4.0)
p.last["yaw"] = 66
p.k(0, GUARDIA).k(8, GUARDIA).k(9, pose(tp=0, tw=-10, hn=-4, la=(60, 40), ra=(60, 40), ll=(14, 8), rl=(-14, 8)), "out").k(10, DOBLADO, "in", x=5.4, z=0.6).k(13, DOBLADO, "lin", x=5.7, z=0.8).k(17, ESTRELLA, "lin", x=20.0, z=2.0)
p.caras += [(8, "shock"), (10, "pain")]
p.no.append((17, 99))
r.k(0, GUARDIA).k(4, AGACHADO, "io").k(5, AGACHADO).k(6, pose(tp=-20, tw=-30, ht=24, hn=10, la=(60, 50), ra=(-40, 50), rl=(-50, 10), ll=(10, 6)), "paso", x=1.4, z=0.4).k(9, pose(tp=-20, tw=-36, ht=28, hn=10, la=(60, 50), ra=(-40, 50), rl=(-60, 10), ll=(10, 6)), x=1.6).k(10, PATADA, "lin", x=2.3, z=0.5).k(16, PATADA, "lin", x=2.7, z=0.5).k(24, PARADO, "io", x=2.4, z=0).k(27, PARADO)
r.no.append((5, 6))
T.e(0, "aura_viva", pos=(5.0, Y, 0), s=0.8, frames=9, seed=2, luz=900)
T.e(5, "rayo", puntos=[(-4.0, Y, 2.5), (-3.0, Y - 1.5, 5.6), (-1.6, Y + 1.2, 1.4), (0.2, Y - 1, 5.0), (1.6, Y, 3.0)], frames=5, s=0.8)
estela(T, r, 9, 14, "Right Leg", "#ff4a3a", 0.9)
T.e(10, "fuego", pos=(4.8, Y - 3.0, 3.8), s=2.4, frames=16, n=10, seed=5)
T.e(10, "choque", pos=(4.4, Y + 0.5, 3.8), yaw=-90, seed=4, frames=3, s=2.6)
T.e(10, "onda", pos=(5.2, Y, 3.8), yaw=-90, seed=5, frames=10, s=8)
T.e(13, "onda", pos=(8.5, Y, 3.8), yaw=-90, seed=6, frames=9, s=5)
T.e(10, "corona", pos=(3.8, Y, 0), s=2.6, frames=9)
T.e(10, "piedras", pos=(4, Y, 0), s=1.0, frames=18, n=16, fuerza=9, seed=3, cols=("#c98a78", "#5b4038"))
T.e(13, "lineas", pos=(12, Y, 0), seed=2, frames=5, n=22)
T.mira = 40
T.c(0, (1.2, 32.0, 2.6), (0.6, Y, 5.4), 48, 2).c(6, (1.8, 30.0, 2.4), (1.2, Y, 5.0), 48, 3, "lin").c(9, (3.8, 23.0, 1.8), (3.9, Y, 3.9), 44, 7, "out").c(13, (4.0, 22.0, 1.7), (4.1, Y, 3.9), 44, 8, "lin").c(18, (4.0, 26.0, 2.4), (5.0, Y, 4.2), 48, -4, "out").c(27, (3.6, 24.6, 2.4), (3.6, Y, 4.0), 48, -3, "lin")
T.tiembla = [(10, 16, 0.75)]

# ---------------------------------------------------------------- 13: el vuelo, derechito a la casa
T = E["13"] = Tramo(24, VECINO)
incendio(T, 0)
p = pacu(T, 10.0, z=2.4)
xv = lambda f: 10 + 1.43 * f
for f in range(0, 24, 3):
    g = math.sin(f * 1.4)
    p.k(f, pose(tp=-22, hn=-10 + 8 * g, ht=18 * g, la=(20 + 40 * g, 84), ra=(20 - 40 * g, 84), ll=(30 + 26 * g, 20), rl=(30 - 26 * g, 20)), "lin", x=xv(f), z=2.6 - 0.05 * f)
p.k(23, ESTRELLA, "lin", x=xv(23), z=1.3)
p.caras = [(0, "scream"), (17, "terror")]
for k in p.keys:
    k[1]["root.yaw"] = 38
for f in range(0, 24, 2):
    T.e(f, "lineas", pos=(xv(f), Y, 0), seed=f + 3, frames=2, n=20)
T.e(0, "luz", pos=(24, 24, 8), color="#fff0e0", energia=3000, frames=900, radio=3)
T.e(0, "luz", pos=(38, 24, 8), color="#fff0e0", energia=3000, frames=900, radio=3)
T.mira = 60
T.c(0, (xv(0) - 5, 19, 3.0), (xv(0) + 1.5, Y, 4.2), 50, 6).c(23, (xv(23) - 9, 21, 3.4), (xv(23) + 2.0, Y, 5.0), 52, -5, "lin")
T.tiembla = [(0, 24, 0.10)]

# ---------------------------------------------------------------- 14: el vecino, feliz: es la única casa que zafó
T = E["14"] = Tramo(34, VECINO)
g = T.act["gary"] = Tr("gary", x=66.0, y=11.8, yaw=-82)
CINTURA = pose(tp=-6, hn=-6, la=(-14, 38, 40), ra=(-14, 38, 40), ll=(6, 10), rl=(-6, 10))
g.k(0, CINTURA).k(8, dict(CINTURA, **{"torso.pitch": -9.0, "head.tilt": 8.0}), "io").k(16, dict(CINTURA, **{"head.tilt": -8.0}), "io").k(24, CINTURA, "io").k(28, dict(CINTURA, **{"head.turn": 40.0}), "io").k(33, dict(CINTURA, **{"head.turn": 46.0}))
g.caras = [(0, "joy"), (25, "sus")]
T.e(0, "luz", pos=(80, 18, 9), color="#fff0e0", energia=2600, frames=900, radio=2)
T.e(0, "brasas", pos=(62, 8, 0), s=16, frames=36, n=24, seed=4)
T.mira = 40
T.c(0, (87, 10.0, 3.2), (59, 9.6, 6.6), 48, 0).c(33, (84.5, 10.0, 3.2), (59, 9.6, 6.2), 48, 0, "lin")
T.tiembla = [(24, 10, 0.05)]

# ---------------------------------------------------------------- 15: adentro, la familia cenando
T = E["15"] = Tramo(34, COMEDOR)
for i, (n, x) in enumerate((("mia", 3.6), ("dad", 0.0), ("kai", -3.6))):
    a = T.act[n] = Tr(n, x=x, y=-9.2, yaw=0)
    COME = lambda u: pose(tp=8, hn=10 + 8 * u, la=(40, 10, 10), ra=(62 + 40 * u, 6, 30))
    for f in range(0, 10, 4):
        a.k(f, COME((f // 4 + i) % 2), "io")
    VIENTO = pose(tp=-6, tr=14, hn=-8, ht=50, hl=14, la=(70, 60), ra=(70, 60))
    a.k(11, VIENTO, "out").k(17, VIENTO).k(23, pose(tp=4, hn=0, la=(40, 10, 10), ra=(62, 6, 30)), "back").k(33, pose(tp=4, hn=0, ht=-6, la=(40, 10, 10), ra=(62, 6, 30)))
    a.caras = [(0, "happy"), (9, "shock"), (28, "neutral")]
p = pacu(T, -10.0, z=1.9)
p.k(8, ESTRELLA, x=-9.5).k(15, dict(ESTRELLA, **{"torso.pitch": -14.0}), "lin", x=9.5)
p.caras = [(0, "scream")]
p.no += [(0, 8), (16, 99)]
for k in p.keys:
    k[1]["root.yaw"] = 30
    k[1]["root.y"] = 0.5
T.e(8, "piedras", pos=(-17.5, 0.5, 4), s=2.0, frames=26, n=26, fuerza=8, empuje=(26, 0, 0), seed=4, cols=ROSA)
T.e(8, "humo", pos=(-17, 0.5, 4), s=4.5, frames=12, seed=4)
T.e(14, "piedras", pos=(17.5, 0.5, 4), s=2.0, frames=20, n=22, fuerza=8, empuje=(18, 0, 0), seed=5, cols=ROSA)
for f in range(8, 16, 2):
    T.e(f, "lineas", pos=(-20 + 5.8 * (f - 8), 0.5, 0), seed=f, frames=2, n=18)
T.c(0, (1.0, 13.5, 6.0), (0, -8.0, 5.0), 48, 0).c(33, (0.6, 11.5, 5.8), (0, -8.0, 5.0), 48, 0, "lin")
T.tiembla = [(8, 14, 0.5)]

# ---------------------------------------------------------------- 16: sale por el otro lado y deja su agujero
T = E["16"] = Tramo(72, "plaza_ruinas_cruza")
T.e(0, "derrumbe", archivo="vecino", pos=(52, Y, 0), yaw=90, cols=("#f0a9b4", "#a03c32"), frames=72, hollin=0.0, corre=-8)      # la casa se le viene abajo de verdad
for q in ((0, 61, Y, 1.5, 5), (8, 60, Y + 3, 0, 6), (18, 60.5, Y - 3, 0, 7), (30, 60, Y + 1, 0, 7)):
    T.e(q[0], "polvo_real", pos=q[1:4], s=q[4], frames=72 - q[0], n=3, seed=q[0], color="#d9b8b0")
g = T.act["gary"] = Tr("gary", x=66.0, y=11.8, yaw=-82)
MANOS = pose(tp=-10, hn=-12, la=(150, 20, 30), ra=(150, 20, 30), ll=(10, 10), rl=(-8, 10))
g.k(0, dict(CINTURA, **{"head.turn": 46.0})).k(3, pose(tp=-20, hn=-16, la=(50, 80), ra=(50, 80), ll=(30, 10), rl=(-10, 12)), "out", x=66.4, y=13.0).k(16, SUSTO, "io").k(26, SUSTO).k(34, dict(MANOS), "back", yaw=60).k(46, MANOS).k(52, pose(tp=20, hn=-20, la=(110, 40), ra=(110, 40), ll=(16, 10), rl=(-14, 10)), "out", yaw=-60)
for f in range(56, 72, 3):
    g.k(f, pose(tp=20, hn=-20, la=(118 if f % 2 else 96, 40), ra=(96 if f % 2 else 118, 40), ll=(16, 10), rl=(-14, 10)), "io")
g.caras = [(0, "sus"), (1, "shock"), (30, "terror"), (50, "scream")]
p = pacu(T, 59.0, z=1.3)
DE_ESPALDAS = pose(tp=-84, hn=30, la=(10, 78), ra=(-6, 84), ll=(8, 20), rl=(2, 18))
p.k(0, ESTRELLA).k(5, dict(ESTRELLA, **{"torso.pitch": -50.0}), "lin", x=66.5, z=1.6).k(8, DE_ESPALDAS, "in", x=68.5, z=0).k(12, dict(DE_ESPALDAS, **{"lleg.swing": 50.0, "rleg.swing": 40.0}), "out", x=70.0, z=1.2).k(16, DE_ESPALDAS, "in", x=71.2, z=0).k(28, DE_ESPALDAS, "out", x=72.6).k(40, DE_ESPALDAS).k(43, dict(DE_ESPALDAS, **{"lleg.swing": 20.0}), "io").k(47, DE_ESPALDAS, "io").k(71, DE_ESPALDAS)
p.caras = [(0, "pain"), (28, "dizzy")]
T.e(0, "piedras", pos=(59.5, Y, 4), s=1.5, frames=72, n=16, fuerza=9, empuje=(13, 0, 0), seed=6, cols=ROSA)
T.e(8, "corona", pos=(68.5, Y, 0), s=1.7, frames=10)
T.e(8, "piedras", pos=(68.5, Y, 0), s=0.9, frames=40, n=12, fuerza=7, seed=9, cols=("#8a6a58", "#5b4038"))
T.e(16, "corona", pos=(71.2, Y, 0), s=1.3, frames=9)
T.e(0, "luz", pos=(80, 18, 9), color="#fff0e0", energia=2600, frames=900, radio=2)
T.e(0, "brasas", pos=(62, 8, 0), s=16, frames=74, n=24, seed=4)
T.mira = 30
T.c(0, (84.5, 10.0, 3.2), (59, 9.6, 6.0), 48, 4).c(20, (89.5, 9.8, 6.4), (62, 9.6, 4.4), 48, -2, "out").c(71, (87.5, 9.8, 6.4), (62, 9.7, 4.2), 46, 0, "lin")
T.tiembla = [(0, 16, 0.7), (8, 6, 0.4)]

if __name__ == "__main__":
    for k, T in E.items():
        os.makedirs(os.path.join(sys.argv[1], k), exist_ok=True)
        json.dump(T.json("esp_" + k), open(os.path.join(sys.argv[1], k, "bake.json"), "w"))
        print(k, T.n, end="  ")
    print("total", sum(T.n for T in E.values()))
