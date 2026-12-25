"""El despertar arcoíris de Pacu y su primera pelea con ese poder (estilo juego de peleas de Roblox, con efectos propios).
Uso (desde town-story-engine): python3 ../herramientas/coreo_despertar.py <carpeta>"""
import sys
_sal = sys.argv[1]; sys.argv = [sys.argv[0], "/tmp"]
from coreo_especial5 import *  # noqa: F401,F403
from coreo_pelea import mano  # noqa: E402
from coreo_especial5 import VOLANDO, bestia, AGACHADO, CARGA, GANCHO, HUECO, LADRILLO, MANO_PISO, PARADO, PATADA, PINA_D, PINA_I, PUNOS, RELLENO, Tr, Tramo, diablo, incendio, json, math, meme, os, pose, random

E = {}
IRIS = dict(arcoiris=True, aros=("#ffffff", "#ffd23f", "#ff5cb8"), rayo="#ffffff")
ABIERTO = pose(tp=-16, hn=-30, la=(18, 62), ra=(18, 62), ll=(10, 14), rl=(-10, 14))
GRITO = pose(tp=-10, hn=-22, la=(-14, 46), ra=(-14, 46), ll=(12, 18), rl=(-12, 18))
NEGRO = "arena_negra"

# ---------------------------------------------------------------- 51: los memes se deshacen y su poder vuela a Pacu
T = E["51"] = Tramo(74, HUECO); incendio(T, 0); RELLENO(T, 0, 26, 1500)
p = T.act["pacu"] = Tr("pacu", x=0, y=8, yaw=0)
p.k(0, PARADO).k(22, PARADO, "io").k(44, ABIERTO, "io", z=0.0).k(73, ABIERTO, "io", z=1.5)
p.caras = [(0, "shock"), (40, "decidido")]
r = random.Random(3)
for i, (m, s, x, y, f) in enumerate((("tung", 6.4, 5.4, 4, 4), ("doge", 7.4, -5.8, 4, 9), ("seis_siete", 6.6, 3.0, 1, 14), ("cheems", 5.6, -3.0, 1, 18), ("patryk", 6.0, 8.4, -3, 12), ("aplauso", 5.6, -8.8, -3, 16), ("gucci_morty", 6.6, 0.2, -5, 22))):
    T.props.append(dict(kind="lib", prop="meme_vid_" + m, pos=[x, y, -0.1], scale=s, vis=[(0, True)], deshace=[f / 24, (f + 20) / 24]))
    T.e(f, "esencia", meme=m, pos=(x, y, -0.1), s=s, frames=20, hasta=(0, 8, 3.8), tarda=24, seed=f, n=200)
    c = ("#ff9500", "#ffe600", "#34e36a", "#ff2d55", "#c44dff", "#22d3ff", "#3b6bff")[i]                 # una cinta de luz por meme, que da una vuelta y entra en Pacu
    g, N = r.uniform(0, 6.28), 26
    P = []
    for k in range(N + 1):
        u = k / N; R = 3.4 * math.sin(math.pi * u) ** 0.8; a = g + 7.0 * u
        P.append((x * (1 - u) + math.cos(a) * R, y + (8 - y) * u + math.sin(a) * R * 0.6, 3.0 + 0.8 * u + 2.0 * math.sin(math.pi * u) + math.sin(a * 1.3) * R * 0.3))
    T.e(f + 10, "cinta", puntos=P, color=c, ancho=0.55, seed=i)
    T.e(f + 10 + N, "luz", pos=(0, 12, 5), color=c, energia=1500, frames=8, radio=1)
T.c(0, (0.6, 34, 2.2), (0, 6, 4.9), 50, 2).c(40, (0.2, 28, 1.6), (0, 7, 4.8), 48, -2, "lin").c(73, (0, 18.5, 1.2), (0, 8, 5.4), 46, -5, "io")
T.tiembla = [(52, 22, 0.10)]

# ---------------------------------------------------------------- 52: silencio... y se le encienden los ojos
T = E["52"] = Tramo(34, NEGRO)
p = T.act["pacu"] = Tr("pacu", x=0, y=8, yaw=0)
BAJO = pose(tp=2, hn=20, la=(8, 14), ra=(8, 14), ll=(8, 9), rl=(-8, 9))
FIRME = pose(tp=2, hn=0, la=(8, 14), ra=(8, 14), ll=(8, 9), rl=(-8, 9))
p.k(0, BAJO).k(6, BAJO).k(12, FIRME, "out").k(33, FIRME); p.caras = [(0, "decidido")]
T.e(14, "ojos", pos=(0, 8.66, 4.65), frames=19)
T.e(0, "luz", pos=(3, 13, 7), color="#8f7bff", energia=260, frames=900, radio=1); T.e(14, "luz", pos=(-2.4, 11, 4.4), color="#ff5cb8", energia=210, frames=60, radio=0.6); T.e(14, "luz", pos=(2.4, 11, 4.4), color="#22d3ff", energia=210, frames=60, radio=0.6)
T.c(0, (0.3, 14.6, 4.5), (0, 8, 4.6), 34, 0).c(12, (0.2, 13.6, 4.5), (0, 8, 4.6), 32, 0, "lin").c(33, (0, 11.9, 4.55), (0, 8, 4.55), 30, -6, "io")
T.tiembla = [(14, 10, 0.05)]

# ---------------------------------------------------------------- 53: todo negro, la energía se junta
T = E["53"] = Tramo(26, NEGRO)
p = T.act["pacu"] = Tr("pacu", x=0, y=8, yaw=0)
ENCOGE = pose(tp=34, hn=20, la=(70, -6, 40), ra=(70, -6, 40), ll=(30, 10), rl=(-14, 10))
p.k(0, FIRME).k(8, ENCOGE, "io").k(25, dict(ENCOGE, **{"torso.pitch": 40.0}), "lin"); p.caras = [(0, "furious")]
r = random.Random(8)
for i in range(16):
    a, R0, f = r.uniform(0, 6.28), r.uniform(8, 13), r.randrange(0, 12)
    P = [(math.cos(a + 1.6 * u) * R0 * (1 - u), 8 + math.sin(a + 1.6 * u) * R0 * (1 - u) * 0.6, 0.4 + 6 * abs(math.sin(a * 3)) * (1 - u) + 3 * u) for u in [k / 11 for k in range(12)]]
    T.e(f, "cinta", puntos=P, color=("#ff2d55", "#ff9500", "#ffe600", "#34e36a", "#22d3ff", "#3b6bff", "#c44dff")[i % 7], ancho=0.42, seed=i)
T.e(0, "aura_viva", pos=(0, 8, 0), s=0.8, frames=26, previa=30, seed=4, luz=1400, n=10, **IRIS)
T.e(0, "luz", pos=(0, 17, 6), color="#ffffff", energia=700, frames=900, radio=1)
T.c(0, (0, 25, 1.6), (0, 8, 4.2), 48, 0).c(25, (0, 20, 1.2), (0, 8, 3.8), 46, 8, "in")
T.tiembla = [(6, 60, 0.13)]

# ---------------------------------------------------------------- 54: ¡explota! columna de luz, losas flotando, aura arcoíris
T = E["54"] = Tramo(72, HUECO); incendio(T, 0); RELLENO(T, 0, 26, 1100)
p = T.act["pacu"] = Tr("pacu", x=0, y=8, yaw=0)
p.k(0, GRITO).k(40, GRITO, "lin").k(50, PUNOS, "back").k(71, PUNOS); p.caras = [(0, "scream"), (46, "decidido")]
for f in range(4, 40, 3): p.k(f, dict(GRITO, **{"torso.pitch": -10.0 + (1.6 if f % 2 else -1.6)}), "lin")
p.keys.sort(key=lambda k: k[0])
T.e(0, "aura_viva", pos=(0, 8, 0), s=1.12, frames=72, seed=4, luz=1500, n=70, **IRIS)
T.e(0, "columna", pos=(0, 3.6, 0), s=1.0, frames=40)
T.e(0, "losas", pos=(0, 8, 0), s=1.0, frames=72, cuantas=46, seed=5)
T.e(0, "crater", pos=(0, 8, 0), s=2.6, frames=72, seed=7, cols=LADRILLO); T.e(0, "corona", pos=(0, 8, 0), s=4.2, frames=12); T.e(0, "piedras", pos=(0, 8, 0), s=1.5, frames=30, n=30, fuerza=13, seed=8, cols=LADRILLO)
T.e(1, "suelo", pos=(0, 8, 0), s=9, frames=12); T.e(12, "suelo", pos=(0, 8, 0), s=8, frames=12)
T.c(0, (0, 19, 1.0), (0, 8, 5.0), 52, 6).c(7, (1.5, 34, 2.4), (0, 8, 7.2), 52, -3, "out").c(40, (-5.0, 29, 1.6), (0, 8, 6.4), 50, 3, "lin").c(71, (-1.0, 22.0, 1.0), (0, 8, 5.2), 48, -4, "io")
T.tiembla = [(0, 16, 0.9), (16, 30, 0.12)]

# ================================================================ la pelea es contra LA BESTIA
BX, BY = 0, -30
CAB = (0.0, -17.0, 17.0)                                                # cara de la bestia
SIETE = ("#ff2d55", "#ff9500", "#ffe600", "#34e36a", "#22d3ff", "#3b6bff", "#c44dff")


def estela_iris(T, f0, P, ancho=0.42, alto=0.62):
    """Estela de siete colores que sigue los puntos P (uno por cuadro)."""
    for j, c in enumerate(SIETE):
        T.e(f0, "cinta", puntos=[(q[0], q[1] - 0.4, q[2] + 1.0 + alto * j) for q in P], color=c, ancho=ancho, seed=j)


def luces_bestia(T, e=9000):
    T.e(0, "luz", pos=(9, -4, 14), color="#ffd9c0", energia=e, frames=900, radio=4); T.e(0, "luz", pos=(-12, -8, 22), color="#ff8ad8", energia=e * 0.7, frames=900, radio=4)


# ---------------------------------------------------------------- 55: la bestia le tira un zarpazo; Pacu ya no está ahí
T = E["55"] = Tramo(46, HUECO); incendio(T, 0); RELLENO(T, 0, 26, 1300); luces_bestia(T)
bestia(T, "golpe:0.0", BX, BY)
p = T.act["pacu"] = Tr("pacu", x=0, y=2, yaw=180)
p.k(0, PUNOS).k(8, PUNOS).k(11, dict(AGACHADO), "io").k(16, GANCHO, "out", z=15, x=7.5).k(45, GANCHO, "lin", z=24, x=10); p.caras = [(0, "decidido")]
N = [[p.cuadro(f)["loc"][0], 2, max(0.0, p.en(f)["root.z"])] for f in range(0, 47)]
T.e(0, "aura_viva", camino=N, pos=(0, 0, 0), s=0.8, frames=46, seed=4, luz=900, n=26, piso=False, **IRIS)
estela_iris(T, 10, N[10:34], 0.5)
T.e(13, "crater", pos=(0, 0, 0), s=3.6, frames=32, seed=9, cols=LADRILLO); T.e(13, "corona", pos=(0, 0, 0), s=6.5, frames=12); T.e(13, "piedras", pos=(0, 0, 0), s=2.2, frames=30, n=34, fuerza=16, seed=8, cols=LADRILLO)
T.e(13, "losas", pos=(0, 0, 0), s=1.0, frames=32, cuantas=26, seed=6); T.e(14, "suelo", pos=(0, 0, 0), s=9, frames=11)
T.c(0, (2.5, 25, 1.4), (0, -10, 9.5), 56, -5).c(12, (2.0, 24, 1.3), (0, -10, 9.5), 56, -5, "lin").c(20, (0, 27, 1.6), (1.0, -10, 11.5), 58, 5, "out").c(45, (-1.5, 26, 1.6), (1.0, -10, 12.0), 58, 2, "lin")
T.tiembla = [(13, 16, 1.0)]

# ---------------------------------------------------------------- 56: ráfaga en la cara, de un lado al otro, tan rápido que solo se ve la estela
T = E["56"] = Tramo(45, HUECO); incendio(T, 0); luces_bestia(T)
bestia(T, "aturdido", BX, BY)
p = T.act["pacu"] = Tr("pacu", x=9, y=CAB[1] + 3, z=CAB[2] - 1, yaw=90); p.last["g"] = 0.0
r = random.Random(12)
p.k(0, CARGA)
GOL = list(range(4, 43, 6))
for i, f in enumerate(GOL):                                             # entra por un lado, pega y sale por el otro
    d = 1 if i % 2 == 0 else -1; h = CAB[2] - 2.4 + r.uniform(-1.8, 2.2)
    p.k(f, (PINA_D, PINA_I, PATADA, GANCHO)[i % 4], "in", x=3.4 * d, z=h, yaw=90 * d).k(f + 2, (PINA_D, PINA_I, PATADA, GANCHO)[i % 4], "lin", x=2.8 * d)
    p.k(f + 4, VOLANDO, "lin", x=-9.5 * d, z=h + r.uniform(-1, 3), yaw=90 * d)
    q = (1.6 * d, CAB[1] + 3.0, h + 3.2)
    T.e(f, "esfera", pos=q, s=2.2 + 0.25 * i, frames=5, seed=i, rayos=5); T.e(f, "onda", pos=q, yaw=0, seed=5 + i, frames=8, s=6 + 0.6 * i); T.e(f, "chispas", pos=q, s=2.4, frames=5, n=14, seed=i)
    T.e(f, "luz", pos=(q[0], q[1] + 5, q[2]), color=SIETE[i % 7], energia=6000, frames=5, radio=1)
p.caras = [(0, "furious")]
N = [[p.en(f)["root.x"], CAB[1] + 3, p.en(f)["root.z"]] for f in range(0, 46)]
T.e(0, "aura_viva", camino=N, pos=(0, 0, 0), s=0.62, frames=45, seed=4, luz=500, n=8, piso=False, **IRIS)
estela_iris(T, 0, N, 0.5, 0.66)
T.c(0, (1.5, 11, 8.0), (0, CAB[1], CAB[2]), 52, -5).c(22, (-2.5, 9, 7.0), (0, CAB[1], CAB[2]), 52, 6, "io").c(44, (1.5, 7, 6.0), (0, CAB[1], CAB[2]), 52, -7, "io")
T.tiembla = [(f, 5, 0.38 + 0.04 * i) for i, f in enumerate(GOL)]

# ---------------------------------------------------------------- 57: arriba de todo, carga el puño con los siete colores
T = E["57"] = Tramo(54, HUECO)
p = T.act["pacu"] = Tr("pacu", x=0, y=8, z=40, yaw=28); p.last["g"] = 0.0
p.k(0, dict(CARGA, **{"torso.pitch": -14.0})).k(12, dict(CARGA, **{"torso.twist": -64.0, "torso.pitch": -18.0}), "io").k(53, dict(CARGA, **{"torso.twist": -68.0, "torso.pitch": -20.0}), "lin", z=40.6); p.caras = [(0, "furious")]
T.e(0, "aura_viva", pos=(0, 8, 40), s=0.95, frames=54, seed=4, luz=1500, n=50, piso=False, **IRIS)
PU = mano(p, 20, "Right Arm")
for i in range(28):
    a, f = i * 2.4, 6 + i; P = [(PU[0] + math.cos(a + 5 * u) * 5.5 * (1 - u), PU[1] + 0.6, PU[2] + math.sin(a + 5 * u) * 5.5 * (1 - u)) for u in [k / 9 for k in range(10)]]
    T.e(f, "cinta", puntos=P, color=SIETE[i % 7], ancho=0.30, seed=i)
for f in range(10, 54, 5): T.e(f, "esfera", pos=(PU[0], PU[1] + 0.5, PU[2]), s=0.7 + 0.035 * f, frames=5, seed=f, rayos=5)
T.e(0, "luz", pos=(2, 17, 44), color="#fff0e0", energia=900, frames=900, radio=2)
T.c(0, (3.0, 22, 41.5), (0, 8, 43.4), 50, 8).c(53, (1.6, 17, 41.8), (-0.4, 8, 43.8), 48, -6, "io")
T.tiembla = [(8, 60, 0.12)]

# ---------------------------------------------------------------- 58: el golpe final: la bestia sale volando para atrás
T = E["58"] = Tramo(66, HUECO); incendio(T, 0); RELLENO(T, 0, 26, 1300); luces_bestia(T)
bestia(T, "derribo:0.3333", BX, BY)
p = T.act["pacu"] = Tr("pacu", x=6, y=6, z=30, yaw=180); p.last["g"] = 0.0
F = 8
p.k(0, CARGA).k(F, PINA_D, "in", x=0.8, z=CAB[2] - 3.5, yaw=180); p.keys[-1][1]["root.y"] = CAB[1] + 3.4; p.last["y"] = CAB[1] + 3.4
p.k(F + 6, PINA_D, "lin").k(F + 16, VOLANDO, "out", z=CAB[2] - 5, x=5.0); p.keys[-1][1]["root.y"] = -3; p.last["y"] = -3
p.k(F + 30, MANO_PISO, "in", z=0, x=0.8); p.keys[-1][1]["root.y"] = 4; p.last["y"] = 4
p.k(F + 40, MANO_PISO).k(F + 48, PUNOS, "back").k(65, PUNOS)
for q in p.keys[-3:]: q[1]["g"] = 1.0
p.caras = [(0, "furious"), (F + 40, "decidido")]
N = [[p.en(f)["root.x"], p.en(f)["root.y"], max(0.0, p.en(f)["root.z"])] for f in range(0, 67)]
T.e(0, "aura_viva", camino=N, pos=(0, 0, 0), s=0.85, frames=66, seed=4, luz=900, n=26, piso=False, **IRIS)
estela_iris(T, 0, N[:F + 1], 0.6)
q = (0.4, CAB[1] + 2.4, CAB[2])
T.e(F, "esfera", pos=q, s=6.5, frames=12, seed=4, rayos=5); T.e(F, "onda", pos=q, yaw=0, seed=8, frames=14, s=18); T.e(F + 3, "onda", pos=q, yaw=0, seed=9, frames=14, s=26); T.e(F, "chispas", pos=q, s=6, frames=10, n=40, seed=2)
T.e(F, "luz", pos=(q[0], q[1] + 8, q[2]), color="#ffffff", energia=12000, frames=10, radio=3)
T.e(F + 1, "corona", pos=(0, CAB[1], 0), s=13, frames=14); T.e(F + 1, "losas", pos=(0, CAB[1] + 4, 0), s=1.6, frames=56, cuantas=34, seed=11)
T.e(F + 19, "piedras", pos=(0, BY - 14, 0), s=4.5, frames=34, n=40, fuerza=18, seed=6, cols=LADRILLO); T.e(F + 19, "corona", pos=(0, BY - 12, 0), s=17, frames=14); T.e(F + 38, "crater", pos=(0.8, 4, 0), s=1.8, frames=20, seed=3, cols=LADRILLO)
A0 = (0, -14.5, 21.0)                                                     # y de la boca le sale volando el 2027
T.e(F + 2, "letrero", texto="2027", s=6.4, frames=58, puntos=[(0, 0.4, CAB[1] + 3, CAB[2], 0.05), (5, 0, -13, 19, 0.7), (13, 0, -14, 24, 1.25), (22, *A0, 0.95), (28, *A0, 1.0), (56, *A0, 1.04)])
T.e(F + 2, "luz", pos=(0, -7, 18), color="#ffcf5a", energia=9000, frames=60, radio=3); T.e(F + 12, "chispas", pos=(0, -13, 21), s=7, frames=14, n=30, seed=7)
T.c(0, (4.5, 21, 4.0), (0, CAB[1], CAB[2]), 54, 7).c(F, (3.0, 14, 5.0), (0, CAB[1], CAB[2]), 52, 7, "in").c(F + 10, (2.0, 27, 2.6), (0, CAB[1], 11), 58, -6, "out").c(F + 36, (1.5, 29, 1.8), (0.4, -4, 6.6), 56, -2, "io").c(65, (1.0, 25, 1.6), (0.6, 0, 5.6), 54, 0, "lin")
T.tiembla = [(F, 18, 1.3), (F + 19, 14, 0.8), (F + 30, 8, 0.4)]

if __name__ == "__main__":
    for k, t in E.items():
        d = t.json("despertar_" + k); os.makedirs(f"{_sal}/{k}", exist_ok=True); json.dump(d, open(f"{_sal}/{k}/bake.json", "w"))
    print("listo", {k: t.n for k, t in E.items()})
