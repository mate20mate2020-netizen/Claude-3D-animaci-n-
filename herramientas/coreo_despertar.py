"""El despertar arcoíris de Pacu y su primera pelea con ese poder (estilo juego de peleas de Roblox, con efectos propios).
Uso (desde town-story-engine): python3 ../herramientas/coreo_despertar.py <carpeta>"""
import sys
_sal = sys.argv[1]; sys.argv = [sys.argv[0], "/tmp"]
from coreo_especial5 import *  # noqa: F401,F403
from coreo_especial5 import AGACHADO, CARGA, GANCHO, HUECO, LADRILLO, MANO_PISO, PARADO, PATADA, PINA_D, PINA_I, PUNOS, RELLENO, Tr, Tramo, diablo, incendio, json, math, meme, os, pose, random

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

# ---------------------------------------------------------------- 55: los monstruitos se le vienen encima: mano a mano a toda velocidad
T = E["55"] = Tramo(66, HUECO); incendio(T, 0); RELLENO(T, 0, 26, 2000); RELLENO(T, -8, 22, 1400)
p = T.act["pacu"] = Tr("pacu", x=8.5, y=8, yaw=90)
GOLPE = [(14, 3.4, 0, PINA_D), (24, -0.6, 0, PINA_I), (34, -4.2, 0, PATADA)]
p.k(0, AGACHADO).k(9, AGACHADO)
xa = 8.5
for f, x, z, q in GOLPE:
    p.k(f - 3, dict(CARGA if q is not PINA_I else dict(PINA_I, **{"torso.twist": 40.0}), **{"torso.pitch": 24.0}), "lin", x=xa).k(f, q, "in", x=x + 2.7, z=z).k(f + 4, q, "out", x=x + 2.3); xa = x + 2.3
p.k(41, AGACHADO, "io", x=-1.6).k(46, GANCHO, "in", x=-1.6, z=2.6).k(52, GANCHO, "out", z=4.6).k(65, GANCHO, "lin", z=4.4); p.caras = [(0, "furious")]
r = random.Random(4)
GIG = 1.8
for i, (f, x, s) in enumerate(((14, 3.4, 1.3), (24, -0.6, 1.5), (34, -4.2, 1.3), (46, -3.6, GIG))):      # cada uno espera, recibe y sale volando
    v = (-0.55, 0.05, 0.62) if i < 2 else (-0.75, -0.3, 0.40) if i == 2 else (-0.16, -0.1, 0.80)
    path = []
    for g in range(0, 67):
        if g < f:
            u = ((g + 3 * i) % 8) / 8; q = max(0, 1 - g / 12) if i < 3 else 0
            path.append((g / 24, x - 5 * q, 8 - (0.4 if i < 3 else 0), -58 + 8 * math.sin(g), 3.2 * u * (1 - u), 8 * math.sin(g * 0.8), s))
        else:
            d = max(0, g - f - 2)
            path.append((g / 24, x + v[0] * d * 1.6 + (0.18 * (-1) ** g if g < f + 2 else 0), 8 + v[1] * d * 3, -58 + 40 * d, max(0, v[2] * d * 1.6 - 0.012 * d * d), 50 * d, s))
    T.props.append(dict(kind="lib", prop="diablito", pos=[x, 8, 0], scale=s, vis=[(0, True)], path=path))
    z = 2.0 * s
    T.e(f, "esfera", pos=(x + 0.7, 9.2, z), s=1.5 + 0.35 * i, frames=6, seed=i, rayos=5); T.e(f, "onda", pos=(x, 9, z), yaw=0, seed=5 + i, frames=9, s=5 + i)
    T.e(f, "chispas", pos=(x, 9, z), s=1.6, frames=6, n=16, seed=i); T.e(f, "piedras", pos=(x, 8, 0), s=1.0, frames=20, n=14, fuerza=9, seed=20 + i, cols=LADRILLO)
    T.e(f - 3, "lineas", pos=(x, 8, 2), seed=i, frames=3, n=14)
for i in range(7): diablo(T, -11 + 3.6 * i, r.uniform(-7, -2), r, 0, r.uniform(0.9, 1.4))
N = [[p.cuadro(f)["loc"][0], 8, max(0.0, p.en(f)["root.z"])] for f in range(0, 67)]
T.e(0, "aura_viva", camino=N, pos=(0, 8, 0), s=0.72, frames=66, seed=4, luz=900, n=24, piso=False, **IRIS)
for j, c in enumerate(("#ff2d55", "#ff9500", "#ffe600", "#34e36a", "#22d3ff", "#c44dff")):              # estela arcoíris que deja al pasar
    T.e(9, "cinta", puntos=[(q[0], 7.7, q[2] + 1.0 + 0.72 * j) for q in N[9:56]], color=c, ancho=0.40, seed=j)
T.e(46, "crater", pos=(-2.6, 8, 0), s=2.0, frames=20, seed=9, cols=LADRILLO); T.e(46, "corona", pos=(-2.6, 8, 0), s=3.4, frames=11); T.e(46, "losas", pos=(-2.6, 8, 0), s=0.8, frames=20, cuantas=16, seed=6)
T.c(0, (7.6, 25, 1.4), (6.6, 8, 4.0), 48, -6).c(10, (6.4, 26, 1.4), (5.2, 8, 4.0), 48, -6, "lin").c(14, (4.6, 24, 1.6), (4.6, 8, 4.0), 50, 6, "out").c(24, (1.0, 24, 1.6), (0.7, 8, 4.0), 50, -6, "io").c(34, (-2.2, 24, 1.4), (-2.6, 8, 4.0), 50, 7, "io").c(42, (-1.8, 25, 1.0), (-2.4, 8, 4.2), 50, 0, "io").c(50, (-1.4, 28, 0.8), (-2.4, 8, 7.4), 54, -8, "out").c(65, (-1.0, 29, 0.8), (-2.6, 8, 8.2), 54, -5, "lin")
T.tiembla = [(14, 6, 0.35), (24, 6, 0.4), (34, 6, 0.4), (46, 14, 0.85)]

if __name__ == "__main__":
    for k, t in E.items():
        d = t.json("despertar_" + k); os.makedirs(f"{_sal}/{k}", exist_ok=True); json.dump(d, open(f"{_sal}/{k}/bake.json", "w"))
    print("listo", {k: t.n for k, t in E.items()})
