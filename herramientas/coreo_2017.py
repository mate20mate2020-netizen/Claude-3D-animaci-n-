"""Short "En este pueblo volvimos al 2017", por tramos (mismo sistema que coreo_regalo.py).
Uso (desde town-story-engine): python3 ../herramientas/coreo_2017.py <carpeta>. Cámara del lado +y; +x es la izquierda de la pantalla.
Los tramos van pegados uno atrás del otro y siguen la voz: el primer cuadro del tramo es el que dice INI."""
import json, math, os, random, sys
SALIDA = sys.argv[1]
from coreo_pelea import Tr, Tramo as _Tramo, pose, EASE, mano

PLAZA, AULA, C1, C2, C3 = "plaza_pueblo", "classroom", "calle_rosa", "calle_verde", "calle_amarilla"
CORTES = dict(a=0, b=70, c=127, d=158, e=240, f=317, g=341, h=365, i=408, j=490, k=552, l=624, m=674, n=744, o=842, p=871, q=929, r=977, s=1042, t=1085, u=1164, v=1183, w=1241, fin=1319)
_K = list(CORTES)
E, HELD = {}, {}
def Tramo(k, fondo): T = E[k] = _Tramo(CORTES[_K[_K.index(k) + 1]] - CORTES[k], fondo); T.k = k; HELD[k] = {}; return T
def pon(T, n, cara="neutral", lleva=(), **p):
    a = T.act[n] = Tr(n, **p); a.caras = [(0, cara)]
    if lleva: HELD[T.k][n] = [[q, 0, 999] for q in lleva]
    return a
def habla(a, f0, f1, base, amp=1.0, **p):
    for i, f in enumerate(range(f0, f1, 6)): a.k(f, dict(base, **{"head.nod": base["head.nod"] + amp * (5 if i % 2 else -4), "head.tilt": base["head.tilt"] + amp * (3 if i % 4 < 2 else -3)}), "io", **p)
def quieto(a, f0, f1, base, fase=0, amp=2.5):                             # respira y se balancea, nunca congelado
    for i, f in enumerate(range(f0, f1, 9)): a.k(f, dict(base, **{"torso.pitch": base["torso.pitch"] + amp * 0.5 * (-1) ** (i + fase), "head.tilt": base["head.tilt"] + amp * (-1) ** (i // 2 + fase)}), "io")
def obj(T, prop, pos, yaw=0, scale=1.0, path=None, vis=None, **k): T.props.append(dict(k, **dict(dict(kind="lib"), **k), prop=prop, pos=list(pos), yaw=yaw, scale=scale, **({"path": path} if path else {}), **({"vis": vis} if vis else {})))
def camina(a, f0, f1, p0, p1, yaw, base, paso=7, z=0):
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0); s = math.sin((f - f0) * math.pi / paso)
        a.k(f, dict(base, **{"lleg.swing": 34 * s, "rleg.swing": -34 * s, "larm.swing": base["larm.swing"] - 22 * s}), "lin", x=p0[0] + (p1[0] - p0[0]) * u, y=p0[1] + (p1[1] - p0[1]) * u, z=z + 0.12 * abs(s), yaw=yaw)

QUIETO = pose(tp=0, la=(6, 10), ra=(6, 10), ll=(3, 6), rl=(-3, 6))
GIRA = pose(tp=2, hn=2, la=(6, 12), ra=(60, -10, 6), ll=(4, 7), rl=(-4, 7))                       # spinner en la mano derecha, adelante
SUSTO = pose(tp=-14, hn=-12, la=(60, 60, 20), ra=(60, 60, 20), ll=(16, 8), rl=(-12, 10))
FESTEJA = pose(tp=-6, hn=-10, la=(168, -14), ra=(168, -14), ll=(8, 10), rl=(-8, 10))
MANOS = pose(tp=6, hn=-4, la=(58, 26), ra=(58, 26), ll=(6, 7), rl=(-6, 7))
SALUDA = pose(tp=0, hn=-4, la=(8, 12), ra=(150, 24), ll=(5, 7), rl=(-5, 7))
DAB = pose(tp=6, hn=16, ht=20, hl=12, la=(0, 120), ra=(110, 0, 70), ll=(8, 14), rl=(-8, 14))
ENCOGE = pose(tp=-4, hn=-4, la=(52, 52), ra=(52, 52), ll=(5, 7), rl=(-5, 7))
SY = -7.0                                                                # el cartel del año está en (0, SY)
def cartel(T, tercera="1", rueda=None, y=SY, pre=None):
    """rueda = (cuadro en que se clava, ficha de antes, vueltas): gira y frena; si no, quieta."""
    obj(T, "cartel_anio", (0, y, 0))
    P = [-1.2, y, 0, 6.6]
    if not rueda: return obj(T, "ficha_" + tercera, (-1.2, y, 6.6))
    fin, antes, v0 = rueda; cam = max(2, fin - 9); A, B = [], []
    for f in range(T.n):
        g = 0 if f >= fin else -(fin - f) * v0 * (0.35 + 0.65 * min(1, (fin - f) / 10))
        if f >= fin: g = 26 * math.exp(-(f - fin) / 4) * math.sin((f - fin) * 1.1)
        A.append([f / 24, *P, g]); B.append([f / 24, *P, g])
    obj(T, "ficha_" + antes, (-1.2, y, 6.6), path=A, vis=[[0, True], [cam / 24, False]])
    obj(T, "ficha_" + tercera, (-1.2, y, 6.6), path=B, vis=[[0, False], [cam / 24, True]])

# -------- a: "En este pueblo le pegué tan fuerte al año nuevo..." (golpe en el cuadro 37)
T = Tramo("a", PLAZA); T.mira = 60; p = pon(T, "pacu", "decidido", x=2.4, y=3.4, yaw=40)
CARGA = pose(tp=12, tw=-60, ht=44, hn=-10, la=(80, 8, -30), ra=(-70, 38), ll=(46, 6), rl=(-44, 9)); PINA = pose(tp=10, tw=46, ht=-34, hn=-8, ra=(112, -2, -40), la=(-48, 24), ll=(-46, 6), rl=(50, 6))
p.k(0, dict(CARGA, **{"torso.twist": -30.0}), z=0).k(14, CARGA, "out").k(26, dict(CARGA, **{"torso.pitch": 24.0, "torso.twist": -74.0}), "io").k(33, dict(CARGA, **{"torso.pitch": -6.0}), "out", x=1.9, y=-3.0, z=3.4, yaw=112).k(37, PINA, "in", x=1.6, y=-5.2, z=3.2, yaw=118).k(43, PINA, "out", x=1.3, y=-5.2, z=3.1)
p.k(54, pose(tp=-40, hn=-20, la=(120, 40), ra=(120, 40), ll=(50, 14), rl=(20, 14)), "out", x=3.4, y=1.5, z=4.6, yaw=60).k(69, pose(tp=-70, hn=-10, la=(140, 50), ra=(120, 50), ll=(60, 16), rl=(20, 14)), "lin", x=5.4, y=7, z=2.6, yaw=20)
p.caras = [(0, "decidido"), (30, "enojo_scream" if False else "scream"), (44, "shock")]
obj(T, "cartel_anio", (0, SY, 0)); G = [[f / 24, -1.2, SY, 0, 6.6, 0 if f < 37 else (f - 37) * 47] for f in range(T.n)]
obj(T, "ficha_2", (-1.2, SY, 6.6), path=G)
T.e(4, "chispas", pos=(2.8, 3.6, 3.6), s=1.4, frames=22, n=14, seed=4); T.e(6, "corona", pos=(2.4, 3.4, 0), s=2.6, frames=10, color="#ffe9a8")
T.e(37, "esfera", pos=(-0.6, -5.6, 6.6), s=2.6, frames=9, seed=2); T.e(37, "fuego", pos=(-0.8, -5.8, 6.6), s=1.7, frames=15, seed=4, n=9); T.e(38, "chispas", pos=(-1, -5.6, 6.8), s=3.4, frames=20, n=22, seed=8)
T.e(37, "luz", pos=(0, -2, 8), color="#ffd27a", energia=2200, frames=8, radio=1)
T.c(0, (3.6, 17.5, 3.4), (1.7, 0, 4.4), 44, 3).c(26, (3.0, 14.5, 3.2), (1.6, 0, 4.4), 44, 5, "io").c(36, (1.0, 20, 5.0), (0.2, -5, 6.0), 46, 0, "in").c(69, (0.2, 22, 6.2), (0.2, -5, 6.2), 46, -3, "out"); T.tiembla = [(37, 16, 0.6)]

# -------- b: "que volvimos al 2017" (la ficha se clava en el cuadro 21)
T = Tramo("b", PLAZA); cartel(T, "1", (21, "2", 52)); p = pon(T, "pacu", "shock", x=9, y=1, z=9, yaw=20); LOCO = pose(tp=-60, hn=-20, la=(150, 50), ra=(130, 60), ll=(70, 16), rl=(10, 20))
p.k(0, LOCO).k(33, LOCO, x=5.5, y=1, z=13)
for i in range(1, 9): p.k(33 + 2 * i, dict(LOCO, **{"torso.pitch": -60.0 - 40 * i, "torso.roll": 20.0 * (-1) ** i}), "lin", x=5.5 - 0.55 * i, y=1, z=13 - 1.75 * i)
p.no = [(0, 33)]
T.e(21, "esfera", pos=(-1.2, SY + 1, 6.6), s=2.4, frames=8, seed=5, color="#8fe9ff"); T.e(21, "chispas", pos=(-1.2, SY + 1, 6.8), s=3.2, frames=22, n=20, seed=3); T.e(21, "luz", pos=(0, -2, 8), color="#bfeaff", energia=5000, frames=6, radio=1)
T.e(49, "corona", pos=(1, 1, 0), s=4, frames=8); T.polvo(49, (1.1, 1.5, 0.3), )
T.c(0, (-1.4, 6.5, 6.4), (-1.2, SY, 6.6), 42, -4).c(20, (-1.2, 5.0, 6.6), (-1.2, SY, 6.6), 42, 2, "in").c(27, (0, 16.0, 6.4), (0, SY, 6.6), 44, 0, "out").c(56, (0, 18.5, 5.6), (0, SY, 6.0), 46, 0, "lin"); T.tiembla = [(0, 20, 0.12), (21, 9, 0.45), (49, 8, 0.4)]

# -------- c: "Me desperté"
T = Tramo("c", PLAZA); p = pon(T, "pacu", "dizzy", x=0, y=4, yaw=62); ACOSTADO = pose(tp=-86, hn=-4, la=(20, 60), ra=(20, 60), ll=(6, 14), rl=(-2, 14)); SENTADO = pose(tp=-6, hn=8, la=(-20, 20), ra=(-20, 20), ll=(86, 14), rl=(86, 14))
p.k(0, ACOSTADO).k(5, dict(ACOSTADO, **{"head.tilt": 10.0})).k(15, SENTADO, "back", yaw=30).k(20, dict(SENTADO, **{"head.turn": 28.0}), "io").k(25, dict(SENTADO, **{"head.turn": -28.0}), "io").k(30, dict(SENTADO, **{"head.turn": 0.0, "head.nod": -16.0}), "io"); p.caras = [(0, "dizzy"), (13, "shock"), (22, "worried")]
T.e(0, "crater", pos=(0, 4, 0.05), s=2.4, frames=60, seed=3); T.e(0, "humito", pos=(1.6, 3, 0.2), s=1.0, frames=40, n=5)
T.c(0, (0.6, 17, 8.4), (0, 4, 1.2), 40, 4).c(14, (0.4, 16, 4.6), (0, 4, 2.6), 38, 0, "io").c(30, (0.2, 14.5, 4.0), (0, 4, 2.8), 38, 0, "lin")

# -------- d: "y el cartel decía: Feliz 2017"
T = Tramo("d", PLAZA); T.mira = 45; cartel(T); p = pon(T, "pacu", "worried", x=2.1, y=2.6, yaw=96); MIRA = pose(tp=-6, hn=-24, ht=20, la=(10, 14), ra=(10, 14), ll=(5, 7), rl=(-5, 7))
p.k(0, dict(MIRA, **{"head.nod": 0.0})).k(12, MIRA, "io").k(46, dict(MIRA, **{"torso.pitch": -10.0}), "io").k(58, dict(SUSTO, **{"torso.pitch": -8.0}), "back", yaw=8, z=0.0).k(81, dict(SUSTO, **{"torso.pitch": -12.0}), "io"); p.caras = [(0, "neutral"), (14, "sus"), (38, "shock"), (58, "scream")]
for f, x in ((38, -4), (46, 4), (54, 0)): T.e(f, "chispas", pos=(x, SY + 1, 10), s=2.0, frames=12, n=9, seed=f)
T.c(0, (2.6, 14, 4.2), (1.8, -1, 5.0), 46, 0).c(16, (0.6, 18.5, 4.4), (0.3, -4, 6.0), 47, 0, "io").c(46, (0.2, 16.5, 4.6), (0.1, -4, 6.2), 47, 0, "lin").c(60, (0.5, 17.6, 4.6), (0.3, -4, 6.0), 47, 3, "io").c(81, (0.5, 16.4, 4.6), (0.3, -4, 5.9), 47, 3, "lin"); T.tiembla = [(58, 7, 0.2)]

# -------- e: "Salí a la calle, y todos tenían un spinner en la mano"
T = Tramo("e", C1); p = pon(T, "pacu", "worried", x=0, y=-4.4, yaw=0)
camina(p, 0, 40, (-0.3, -2), (-0.2, 5.4), 0, QUIETO); p.k(46, dict(QUIETO, **{"head.turn": 40.0}), "io").k(56, dict(QUIETO, **{"head.turn": -40.0}), "io").k(68, SUSTO, "back").k(76, SUSTO); p.caras = [(0, "neutral"), (30, "sus"), (62, "shock")]
for i, (n, x, y, w, c) in enumerate((("mia", 3.1, 3.4, -14, "rojo"), ("grandma", -2.9, 3.4, 14, "amarillo"), ("jax", 4.3, 0.2, -14, "verde"), ("remy", -5.0, 0.2, 14, "azul"), ("tess", 1.6, -4.4, -4, "violeta"), ("milo", -2.6, -4.4, 4, "rojo"))):
    a = pon(T, n, ("joy", "love", "grin")[i % 3], ("spinner_" + c,), x=x, y=y, yaw=w); quieto(a, 0, 77, GIRA if i < 2 else dict(GIRA, **{"rarm.swing": 122.0, "rarm.raise": 6.0}), i % 2, 5)
T.c(0, (0.6, 27, 9.6), (0, 0, 4.0), 40, 0).c(76, (-0.2, 24.0, 8.4), (0, 0, 4.0), 41, 0, "lin")

# -------- f, g, h: "El panadero. El policía. ¡Hasta el perro!"
def solo(k, fondo, n, cara, color, extra):
    T = Tramo(k, fondo); a = pon(T, n, cara, ("spinner_" + color,) + extra, x=0, y=4, yaw=8)
    a.k(0, dict(GIRA, **{"rarm.swing": 20.0})).k(6, GIRA, "back"); quieto(a, 10, T.n + 9, GIRA, 0, 6)
    T.c(0, (1.0, 19.2, 4.6), (0.4, 4, 4.3), 40, 3).c(T.n - 1, (0.6, 16.6, 4.6), (0.4, 4, 4.4), 40, 0, "lin"); return T
solo("f", C3, "dad", "joy", "rojo", ("gorro_panadero@Head", "delantal@Torso")); solo("g", C2, "principal", "smug", "azul", ("gorra_policia@Head", "uniforme_policia@Torso"))
T = Tramo("h", C1); p = pon(T, "pacu", "neutral", x=2.1, y=0.6, yaw=-24)
p.k(0, QUIETO).k(8, dict(QUIETO, **{"head.nod": 22.0, "head.turn": -14.0}), "io").k(16, SUSTO, "back", z=0.7).k(21, SUSTO, "in", z=0); quieto(p, 24, 52, SUSTO); p.caras = [(0, "sus"), (13, "shock"), (30, "scream")]
obj(T, "perro_spinner", (-0.9, 4.0, 0), -14, 1.2, path=[[f / 24, -0.9, 4.0, -14 + 7 * math.sin(f * 0.5), 0.35 * abs(math.sin(f * 0.42)) + 0.05] for f in range(T.n)])
T.c(0, (-0.6, 16.6, 2.8), (-0.5, 4, 2.6), 40, 0).c(13, (0.2, 19.6, 3.4), (0.5, 3, 3.3), 41, 0, "io").c(42, (0.2, 18.4, 3.6), (0.5, 3, 3.5), 42, 2, "lin"); T.tiembla = [(16, 6, 0.15)]

# -------- i: "Le dije hola a mi vecino, y me contestó con un dab" (dab en el cuadro 60)
T = Tramo("i", C2); p, g = pon(T, "pacu", "happy", x=1.95, y=5, yaw=-28), pon(T, "gary", "neutral", x=-1.95, y=5, yaw=24)
p.k(0, QUIETO).k(6, SALUDA, "back")
for i, f in enumerate(range(11, 36, 5)): p.k(f, dict(SALUDA, **{"rarm.raise": 38.0 if i % 2 else 8.0}), "io")
p.k(44, QUIETO, "io").k(60, QUIETO).k(65, pose(tp=-10, hn=-8, la=(20, 30), ra=(20, 30), ll=(10, 8), rl=(-10, 8)), "back"); quieto(p, 68, 91, pose(tp=-10, hn=-8, la=(20, 30), ra=(20, 30), ll=(10, 8), rl=(-10, 8))); p.caras = [(0, "joy"), (40, "neutral"), (60, "shock"), (72, "sus")]
g.k(0, QUIETO).k(22, dict(QUIETO, **{"head.turn": 24.0}), "io").k(42, dict(QUIETO, **{"head.turn": 24.0})).k(52, pose(tp=-6, hn=-6, la=(-20, 20), ra=(-20, 20), ll=(6, 10), rl=(-6, 10)), "io", yaw=6).k(60, DAB, "back", yaw=0).k(70, DAB).k(74, dict(DAB, **{"torso.pitch": 20.0}), "io").k(81, DAB, "io"); g.caras = [(0, "neutral"), (24, "smug")]
T.e(59, "corona", pos=(-1.95, 5, 0), s=3.4, frames=10, color="#ffe9a8"); T.e(60, "chispas", pos=(-2.1, 4, 5), s=3.0, frames=16, n=14, seed=6)
T.c(0, (0.6, 23.5, 5.0), (0.2, 5, 4.0), 42, 0).c(48, (0, 21.5, 4.8), (0, 5, 4.0), 42, 0, "lin").c(59, (-1.5, 20.6, 4.6), (-2.1, 5, 4.6), 42, -4, "in").c(81, (-1.4, 19.4, 4.6), (-2.1, 5, 4.6), 42, -4, "lin"); T.tiembla = [(59, 8, 0.3)]

# -------- j: "Fui a la escuela, y nadie estudiaba"
def tiro(T, x0, y0, z0, x1, y1, z1, f0, f1, alto, vueltas, s=1.0, sale=None):
    """Botella que da vueltas (de costado) y cae parada en f1; pos = base."""
    P, h = [], 0.95 * s
    for f in range(T.n):
        u = min(1, max(0, (f - f0) / (f1 - f0))); a = 360 * vueltas * u
        if f > f1: a = 13 * math.exp(-(f - f1) / 5) * math.sin((f - f1) * 1.0)
        r = math.radians(a); cx, cy, cz = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z0 + (z1 - z0) * u + alto * 4 * u * (1 - u) + h
        P.append([f / 24, cx - h * math.sin(r), cy, 90, cz - h * math.cos(r), a])
    obj(T, "botella", P[0][1:3] + [P[0][4]], scale=s, path=P, vis=[[0, False], [f0 / 24, True]])          # aparece recién cuando la tiran
LANZA0, LANZA1 = pose(tp=8, la=(6, 12), ra=(40, 8), ll=(5, 7), rl=(-5, 7)), pose(tp=-6, hn=-22, la=(20, 24), ra=(150, 8), ll=(5, 7), rl=(-5, 7))
T = Tramo("j", AULA); p = pon(T, "pacu", "neutral", x=0, y=2.6, yaw=0)
camina(p, 0, 18, (0, 0.6), (0, 2.6), 0, QUIETO); p.k(24, dict(QUIETO, **{"head.turn": 44.0}), "io").k(32, dict(QUIETO, **{"head.turn": -44.0}), "io").k(42, ENCOGE, "back"); quieto(p, 45, 70, ENCOGE); p.caras = [(0, "happy"), (20, "sus"), (40, "shock")]
for i, (n, x, y, z, f0) in enumerate((("mia", 3.6, -3, 2.72, 0), ("jax", -3.6, -3, 2.72, 12), ("kai", 4.7, 1.2, 0, 20), ("zoe", -4.7, 1.2, 0, 6), ("theo", 0.0, -8, 0, 16))):
    a = pon(T, n, ("joy", "grin")[i % 2], x=x, y=y, z=z, yaw=(-10 if x > 0 else 10)); HELD["j"][n] = []
    if z: a.last["g"] = 1.0
    a.k(0, LANZA0)
    for t in range(f0 - 28 if f0 > 28 else f0, 70, 28): a.k(max(1, t), LANZA0, "io").k(max(2, t + 5), LANZA1, "out").k(t + 16, dict(LANZA0, **{"head.nod": -16.0}), "io")
    s = 0.62 if z else -0.62 if x < 0 else 0.62
    for t in range(f0, 62, 28): pass
    B = []
    for f in range(T.n):
        u = ((f - f0 - 3) % 28) / 26; u = min(1, u); g = 720 * u; r = math.radians(g); c = z + 5.0 + 11 * u * (1 - u) + 0.0
        B.append([f / 24, x + 1.25 - 0.95 * math.sin(r), y + 1.5, 90, c - 0.95 * math.cos(r), g])
    obj(T, "botella", B[0][1:3] + [B[0][4]], path=B)
T.c(0, (0.8, 29, 6.2), (0, -2, 5.0), 42, 0).c(61, (0, 25.0, 5.6), (0, -2, 5.0), 42, 0, "lin")

# -------- k: "Estaban todos tirando botellas para que cayeran paradas"
T = Tramo("k", AULA); a, b = pon(T, "kai", "grin", x=5.2, y=-5.0, yaw=0), pon(T, "red", "joy", x=1.7, y=-5.0, yaw=0)
tiro(T, 4.6, -3.6, 4.0, 4.55, -2.7, 2.72, 2, 19, 3.2, 1); tiro(T, 1.8, -3.6, 4.0, 2.3, -2.6, 2.72, 14, 36, 3.8, 2); tiro(T, 5.2, 0.5, 2.2, 3.45, -2.3, 2.72, 26, 56, 6.0, 3)
a.k(0, LANZA0).k(4, LANZA1, "out").k(18, dict(LANZA0, **{"head.nod": 14.0}), "io").k(24, FESTEJA, "back").k(34, QUIETO, "io"); b.k(0, LANZA0).k(12, LANZA0).k(17, LANZA1, "out").k(34, dict(LANZA0, **{"head.nod": 14.0}), "io").k(40, QUIETO, "io")
for q, d in ((a, 0), (b, 2)):
    q.k(46 + d, dict(QUIETO, **{"head.nod": 10.0, "larm.swing": 70.0, "rarm.swing": 70.0}), "io").k(56, dict(QUIETO, **{"head.nod": 12.0, "larm.swing": 74.0, "rarm.swing": 74.0})).k(60 + d, FESTEJA, "back", z=0.8).k(65 + d, FESTEJA, "io", z=0).k(69 + d, FESTEJA, "io", z=0.6)
a.caras = [(0, "grin"), (42, "shock"), (57, "scream" if False else "joy")]; b.caras = [(0, "happy"), (42, "shock"), (57, "joy")]
T.e(56, "chispas", pos=(3.4, -2.2, 3.8), s=1.8, frames=14, n=14, seed=2); T.e(56, "suelo", pos=(3.45, -2.3, 2.75), s=1.4, frames=7)
T.c(0, (3.5, 12.4, 5.8), (3.4, -4, 5.0), 42, 0).c(38, (3.5, 11.0, 5.6), (3.4, -4, 5.0), 42, 0, "lin").c(55, (3.5, 5.4, 4.3), (3.4, -3, 4.0), 42, 0, "io").c(71, (3.5, 11.6, 5.4), (3.4, -4, 5.0), 42, 2, "out"); T.tiembla = [(56, 7, 0.2)]

# -------- l: "Y la profesora hacía slime"
T = Tramo("l", AULA); a = pon(T, "teacher", "love", x=11.5, y=-4.5, z=0.9, yaw=0); AN = [0.0] * 50
for f in range(T.n): AN[f] = 6 + 34 * (0.5 - 0.5 * math.cos(f * 2 * math.pi / 25)); a.k(f, pose(tp=4, hn=8, hl=5 * math.sin(f * 0.25), la=(82, AN[f], 0), ra=(82, AN[f], 0), ll=(4, 7), rl=(-4, 7)), "lin")
AB = [(mano(a, f, "Left Arm"), mano(a, f, "Right Arm")) for f in range(T.n)]; W = (1.2, 1.7, 2.2, 2.7, 3.2, 3.7); EL = [min(range(6), key=lambda i: abs(W[i] - abs(q[0][0] - q[1][0]) - 0.2)) for q in AB]
for i in range(6):
    if i in EL: obj(T, "slime_%d" % i, (11.5, -2.2, 4.4), path=[[f / 24, (q[0][0] + q[1][0]) / 2, (q[0][1] + q[1][1]) / 2, 0, (q[0][2] + q[1][2]) / 2] for f, q in enumerate(AB)], vis=[[f / 24, EL[f] == i] for f in range(T.n) if f == 0 or EL[f] != EL[f - 1]])
obj(T, "balde_slime", (13.5, -2.6, 3.1), 0, 0.75)
T.c(0, (12.0, 11.5, 6.4), (11.6, -4, 5.0), 42, 3).c(49, (11.3, 9.4, 6.0), (11.6, -4, 5.1), 42, -2, "lin")

# -------- gente de la plaza
GENTE = (("mia", 3.2, 3.2, -14, ("spinner_rojo",)), ("grandma", -3.2, 3.2, 14, ("spinner_amarillo",)), ("dad", 5.4, 0.4, -20, ("spinner_verde", "gorro_panadero@Head", "delantal@Torso")), ("principal", -5.4, 0.4, 20, ("spinner_azul", "gorra_policia@Head", "uniforme_policia@Torso")), ("kai", 1.7, -0.6, -6, ()), ("gary", -1.7, -0.6, 6, ("spinner_violeta",)))
def gente(T, cara, base, quien=None, amp=4):
    for i, (n, x, y, w, l) in enumerate(GENTE):
        if quien is None or n in quien: a = pon(T, n, cara, l, x=x, y=y, yaw=w); quieto(a, 0, T.n + 9, base, i % 2, amp)

# -------- m: "Entonces les conté que yo venía del futuro"
T = Tramo("m", PLAZA); cartel(T); gente(T, "neutral", GIRA); p = pon(T, "pacu", "talk", x=0, y=7.4, yaw=0)
p.k(0, MANOS); habla(p, 4, 34, MANOS); p.k(40, FESTEJA, "back"); quieto(p, 43, 80, FESTEJA, 0, 5); p.caras = [(0, "talk"), (10, "neutral"), (18, "talk"), (28, "neutral"), (38, "joy")]
for q in T.act.values():
    if q is not p: q.caras = [(0, "neutral"), (44, "shock")]
T.c(0, (0.8, 27.5, 6.4), (0, 2, 4.6), 41, 0).c(69, (-0.4, 23.5, 5.6), (0, 2, 4.7), 41, 0, "lin")

# -------- n: "Me preguntaron: ¿y en el 2027 ya hay autos voladores?" (el globo aparece en el cuadro 48)
T = Tramo("n", PLAZA); cs = [pon(T, "mia", "happy", ("spinner_rojo",), x=2.7, y=4, yaw=-10), pon(T, "kai", "neutral", x=0, y=5.0, yaw=0), pon(T, "zoe", "happy", ("spinner_azul",), x=-2.7, y=4, yaw=10)]
quieto(cs[0], 0, 107, GIRA, 0, 5); quieto(cs[2], 0, 107, GIRA, 1, 5); k = cs[1]; k.k(0, MANOS); habla(k, 4, 44, MANOS); k.k(50, pose(tp=-4, hn=-20, la=(20, 20), ra=(160, 10), ll=(5, 7), rl=(-5, 7)), "back"); habla(k, 56, 96, pose(tp=-4, hn=-20, la=(20, 20), ra=(160, 10), ll=(5, 7), rl=(-5, 7)), 0.8)
for q in cs: q.caras = [(0, "happy"), (50, "love")]
k.caras = [(f, "talk" if i % 2 else "happy") for i, f in enumerate(range(0, 96, 5))]
es = lambda f: 0.001 if f < 46 else max(0.001, EASE["back"](min(1, (f - 46) / 9)))
obj(T, "nube_idea", (0, 2.4, 10.4), path=[[f / 24, 0, 2.4, 0, 10.4 + 0.15 * math.sin(f * 0.2), 0, es(f)] for f in range(T.n)]); obj(T, "auto_volador", (0, 2.4, 10.0), path=[[f / 24, 1.5 - 3.0 * min(1, max(0, (f - 50) / 48)), 2.6, -22, 9.9 + 0.35 * math.sin(f * 0.35), 0, 0.27 * es(f)] for f in range(T.n)])
T.c(0, (0.4, 21.5, 5.0), (0, 4, 4.5), 42, 0).c(40, (0.2, 19.5, 5.0), (0, 4, 4.6), 42, 0, "lin").c(54, (0, 22.0, 5.6), (0, 4, 7.4), 42, 0, "io").c(97, (0, 19.6, 5.6), (0, 4, 7.6), 42, 0, "lin")

# -------- o: "Les dije que no"
T = Tramo("o", PLAZA); gente(T, "love", GIRA, ("mia", "grandma", "kai", "gary")); p = pon(T, "pacu", "neutral", x=0, y=7.4, yaw=0); p.k(0, ENCOGE)
for i, f in enumerate(range(5, 29, 5)): p.k(f, dict(ENCOGE, **{"head.turn": 32.0 * (-1) ** i, "head.nod": 6.0}), "io")
p.caras = [(0, "worried")]; T.c(0, (0.6, 21.5, 5.2), (0, 6, 4.5), 41, 0).c(28, (0.2, 19.0, 5.0), (0, 6, 4.6), 41, 0, "lin")

# -------- p: "Que gritamos seis, siete" (seis en el 14, siete en el 34)
T = Tramo("p", PLAZA); gente(T, "neutral", GIRA, ("mia", "grandma", "kai", "gary")); p = pon(T, "pacu", "talk", x=0, y=7.4, yaw=0)
def balanza(d): return pose(tp=0, tr=5 * d, hl=8 * d, hn=-4, la=(84 + 34 * d, 14, -8), ra=(84 - 34 * d, 14, -8), ll=(5, 8), rl=(-5, 8))
p.k(0, balanza(0)).k(8, balanza(0.4), "io")
for i, f in enumerate(range(14, 60, 5)): p.k(f, balanza((-1) ** (i + 1)), "io", z=0.25 * (i % 2)).k(f + 1, balanza((-1) ** (i + 1)), "lin")
p.caras = [(0, "talk"), (14, "joy"), (24, "grin"), (34, "scream" if False else "joy")]
for f0, t, x in ((14, "6", 2.0), (34, "7", -2.0)): T.e(f0, "letrero", texto=t, s=2.7, frames=58 - f0, puntos=[(0, x, 7.0, 7.4, 0.05), (4, x, 7.0, 8.2, 1.2), (7, x, 7.0, 8.2, 1.0)] + [(q, x, 7.0, 8.2 + 0.4 * ((q // 5) % 2), 1.0) for q in range(10, 58 - f0, 5)]); T.e(f0, "chispas", pos=(x, 6.6, 8.2), s=1.6, frames=10, n=10, seed=f0)
T.c(0, (0, 25.0, 5.2), (0, 6, 5.3), 41, 0).c(57, (0, 23.0, 5.0), (0, 6, 5.3), 41, 0, "lin"); T.tiembla = [(14, 6, 0.2), (34, 6, 0.25)]

# -------- q: "Se quedaron todos callados"
T = Tramo("q", PLAZA); gente(T, "blank", GIRA, None, 0.8)
for q in T.act.values(): q.caras = [(0, "blank"), (30, "neutral")]
P = []
for f in range(T.n): u = min(1, max(0, (f - 22) / 9)); g = -90 * u ** 2; P.append([f / 24, 0.2 - 0.36 * u, 6.6, 90, 0.08 + 0.30 * u, g])
obj(T, "botella", (0.2, 6.6, 0.08), path=P); T.c(0, (0, 27.0, 6.0), (0, 2, 3.9), 41, 0).c(47, (0, 23.0, 5.2), (0, 2, 3.8), 41, 0, "lin")

# -------- r: "Y el alcalde dijo: mejor quédate acá"
T = Tramo("r", PLAZA); cartel(T); m, p = pon(T, "mayor", "talk", x=-1.75, y=6, yaw=0), pon(T, "pacu", "worried", x=1.75, y=6, yaw=-6); AB = pose(tp=0, hn=-2, ht=-26, la=(8, 12), ra=(20, 84), ll=(5, 7), rl=(-5, 7))
m.k(0, QUIETO).k(9, AB, "back"); habla(m, 14, 34, AB, 0.6); m.k(38, dict(AB, **{"head.turn": -14.0, "head.nod": 12.0}), "io"); habla(m, 42, 66, dict(AB, **{"head.turn": -20.0}), 0.8)
p.k(0, QUIETO).k(9, dict(QUIETO, **{"torso.roll": -4.0}), "back").k(30, dict(QUIETO, **{"head.turn": 26.0}), "io").k(54, dict(QUIETO, **{"head.turn": 24.0, "head.nod": 6.0}), "io").k(64, dict(QUIETO, **{"head.nod": 10.0}), "io"); m.caras = [(f, "talk" if i % 2 else "neutral") for i, f in enumerate(range(0, 62, 4))]; p.caras = [(0, "worried"), (34, "shock"), (52, "worried")]
T.c(0, (0.4, 21.5, 4.8), (-0.1, 6, 4.8), 42, 0).c(64, (-0.2, 19.0, 4.8), (-0.1, 6, 4.9), 42, 0, "lin")

# -------- s: "Pero yo tenía que volver"
T = Tramo("s", PLAZA); p = pon(T, "pacu", "worried", ("spinner_amarillo",), x=0, y=6, yaw=0); p.k(0, dict(GIRA, **{"head.nod": 20.0, "rarm.swing": 60.0})).k(14, dict(GIRA, **{"head.nod": 16.0, "rarm.swing": 66.0}), "io").k(24, dict(GIRA, **{"head.nod": -4.0, "rarm.swing": 84.0, "rarm.raise": 26.0}), "back").k(42, dict(GIRA, **{"head.nod": -6.0, "rarm.swing": 88.0, "rarm.raise": 26.0}), "io"); p.caras = [(0, "sad"), (20, "decidido")]
T.c(0, (1.4, 19.0, 4.4), (0.4, 6, 4.4), 40, 0).c(42, (0.8, 16.6, 4.0), (0.6, 6, 4.8), 40, 3, "lin")

# -------- t: "Así que giré mil spinners a la vez, y se abrió un portal" (portal desde el cuadro 54)
T = Tramo("t", PLAZA); p = pon(T, "pacu", "scream", x=0, y=6.4, yaw=0); p.k(0, pose(tp=20, hn=10, la=(40, 20), ra=(40, 20), ll=(20, 12), rl=(-10, 12))).k(9, dict(FESTEJA, **{"larm.swing": 8.0, "rarm.swing": 8.0, "larm.raise": 142.0, "rarm.raise": 142.0}), "back"); quieto(p, 12, 56, dict(FESTEJA, **{"larm.swing": 8.0, "rarm.swing": 8.0, "larm.raise": 142.0, "rarm.raise": 142.0}), 0, 6); p.k(62, SUSTO, "back", x=2.0, yaw=-10).k(78, dict(SUSTO, **{"torso.pitch": -18.0}), "io"); p.caras = [(0, "decidido"), (8, "scream"), (40, "grin"), (58, "shock")]
R = random.Random(7); COL = ("rojo", "azul", "verde", "amarillo", "violeta")
for i in range(46):
    an, al, ra, f0, e_ = R.uniform(0, 6.283), R.uniform(0.8, 11.5), R.uniform(3.4, 6.0), R.uniform(0, 14), R.uniform(0.6, 1.1); Q = []
    for f in range(T.n):
        u = max(0, f - f0); z = min(1, u / 14); w = an + 0.035 * u + 0.0011 * u * u; g = ra * (1 if f < 50 else 1 + 0.10 * max(0, min(1, (f - 50) / 8)))
        Q.append([f / 24, g * math.cos(w), 2.6 + 0.62 * g * math.sin(w), 0, 0.3 + (al - 0.3) * EASE["out"](z) + 0.25 * math.sin(f * 0.2 + i), 0, max(0.001, e_ * z)])
    obj(T, "spinner_" + COL[i % 5], Q[0][1:3] + [Q[0][4]], path=Q)
PT = lambda f: 0.001 if f < 54 else 1.25 * max(0.001, EASE["back"](min(1, (f - 54) / 9)))
obj(T, "portal_azul", (0, -1.5, 5), path=[[f / 24, 0, -1.5, 0, 5.4 - 3.6 * PT(f), 0, PT(f)] for f in range(T.n)]); T.e(54, "esfera", pos=(0, -0.8, 5.4), s=4.2, frames=8, seed=3, color="#8fe9ff"); T.e(54, "luz", pos=(0, 1, 6), color="#5ab8ff", energia=3500, frames=40, radio=1.5); T.e(8, "corona", pos=(0, 6.4, 0), s=4, frames=12, color="#ffe9a8"); T.e(8, "chispas", pos=(0, 6.4, 5), s=3.4, frames=50, n=30, seed=9)
T.c(0, (0.8, 17.6, 3.0), (0, 5, 4.6), 44, 0).c(50, (-0.4, 22, 3.8), (0, 3, 5.4), 45, 0, "io").c(60, (0, 20.5, 4.2), (0, 2, 5.2), 45, 3, "in").c(78, (0.2, 19.5, 4.2), (0, 2, 5.0), 45, 0, "lin"); T.tiembla = [(8, 8, 0.2), (30, 24, 0.08), (54, 14, 0.45)]

# -------- u: "Salté"
T = Tramo("u", PLAZA); T.mira = 60; p = pon(T, "pacu", "decidido", x=-5.4, y=3.2, yaw=-70); SALTO = pose(tp=24, hn=-24, la=(120, 14), ra=(160, 10), ll=(40, 8), rl=(-50, 8))
camina(p, 0, 5, (-5.4, 3.2), (-2.9, 2.5), -74, dict(QUIETO, **{"torso.pitch": 14.0, "rarm.swing": 40.0}), 4); p.k(10, SALTO, "out", x=-0.6, y=1.6, z=2.0).k(15, SALTO, "lin", x=1.9, y=0.7, z=1.7); p.caras = [(0, "scream")]; p.no = [(15, 99)]
obj(T, "portal_azul", (2.4, 0.2, 0.3), 42, 1.0); T.e(15, "esfera", pos=(2.0, 1.2, 4.5), s=3.8, frames=4, seed=6, color="#8fe9ff"); T.e(0, "luz", pos=(1, 3, 5), color="#5ab8ff", energia=2500, frames=30, radio=1.5)
for i in range(14): an = R.uniform(0, 6.283); ra = R.uniform(4.4, 5.4); obj(T, "spinner_" + COL[i % 5], (2.4, 0, 4.5), path=[[f / 24, 2.2 + ra * math.cos(an + f * 0.12), -0.6, 0, 4.6 + ra * math.sin(an + f * 0.12), 0, 0.7] for f in range(T.n)])
T.c(0, (-0.6, 25.5, 4.4), (-0.2, 1, 4.3), 44, 0).c(18, (1.0, 19.5, 4.4), (1.4, 1, 4.4), 44, -4, "in"); T.tiembla = [(15, 5, 0.4)]

# -------- v: "caí en mi pueblo, y miré el cartel" (aterriza en el cuadro 9)
T = Tramo("v", PLAZA); p = pon(T, "pacu", "scream", x=0, y=3, z=8.5, yaw=20); PLANO = pose(tp=80, hn=-30, la=(150, 40), ra=(150, 40), ll=(6, 20), rl=(-4, 20)); RODILLA = pose(tp=30, hn=-6, la=(40, 14), ra=(40, 14), ll=(90, 8), rl=(10, 10)); OJO = pose(tp=-6, hn=-26, ht=24, la=(10, 14), ra=(14, 18), ll=(5, 7), rl=(-5, 7))
p.k(0, dict(LOCO, **{"torso.pitch": 60.0})).k(9, PLANO, "in", z=0).k(15, dict(PLANO, **{"head.nod": -40.0}), "io").k(22, RODILLA, "io").k(30, QUIETO, "back", yaw=10).k(36, dict(QUIETO, **{"head.turn": 18.0, "head.nod": 4.0}), "io").k(44, OJO, "back", yaw=24).k(57, dict(OJO, **{"torso.pitch": -10.0}), "io"); p.caras = [(0, "scream"), (9, "pain"), (20, "dizzy"), (30, "joy"), (42, "sus"), (50, "shock")]
obj(T, "portal_azul", (0, 1.8, 7.6), 0, 0.9, path=[[f / 24, 0, 1.8, 0, 7.6, 0, 0.9 * max(0.001, min(1, (18 - f) / 5)) if f > 12 else 0.9] for f in range(T.n)])
T.e(9, "crater", pos=(0, 3, 0.05), s=2.6, frames=60, seed=6); T.e(9, "corona", pos=(0, 3, 0), s=5, frames=10); T.e(9, "piedras", pos=(0, 3, 0), s=1.6, frames=24, n=14, cols=("#bcbdc2", "#85868d")); T.polvo(9, (0, 3.4, 0.3)); T.polvo(12, (1, 3.6, 0.3))
T.c(0, (0.4, 23, 5.4), (0, 3, 6.8), 46, 0).c(9, (0.4, 21, 6.0), (0, 3, 3.4), 44, 0, "in").c(28, (0.2, 18.5, 4.8), (0, 3, 3.6), 42, 0, "io").c(57, (0.3, 15.6, 4.2), (0, 3, 4.4), 42, 0, "lin"); T.tiembla = [(9, 12, 0.6)]

# -------- w: "Decía: Feliz 2007" (la ficha se clava en el 0 en el cuadro 37)
T = Tramo("w", PLAZA); T.mira = 45; cartel(T, "0", (37, "1", 40)); p = pon(T, "pacu", "worried", x=2.1, y=2.6, yaw=96); p.k(0, MIRA).k(34, dict(MIRA, **{"torso.pitch": -10.0}), "io").k(48, dict(MIRA, **{"torso.pitch": -12.0})).k(54, dict(SUSTO, **{"torso.pitch": -8.0}), "back", yaw=4, z=0).k(77, dict(SUSTO, **{"torso.pitch": -14.0}), "io"); p.caras = [(0, "sus"), (37, "shock"), (53, "scream")]
T.e(37, "esfera", pos=(-1.2, SY + 1, 6.6), s=2.4, frames=8, seed=5, color="#ffe45c"); T.e(37, "chispas", pos=(-1.2, SY + 1, 6.8), s=3.4, frames=24, n=24, seed=3)
T.c(0, (0.4, 18.0, 4.4), (0.2, -4, 6.0), 47, 0).c(35, (0.0, 14.6, 5.2), (-0.1, -5, 6.3), 47, 0, "io").c(50, (0.1, 18.0, 4.6), (0.1, -4, 6.0), 47, 0, "out").c(77, (0.4, 16.6, 4.6), (0.3, -4, 5.9), 47, 3, "lin"); T.tiembla = [(37, 9, 0.45), (54, 7, 0.25)]

if __name__ == "__main__":
    for k, T in E.items():
        os.makedirs(os.path.join(SALIDA, k, "f"), exist_ok=True); d = T.json("a17_" + k); d["held"] = {a: q for a, q in HELD[k].items() if q}
        json.dump(d, open(os.path.join(SALIDA, k, "bake.json"), "w"))
    print({k: T.n for k, T in E.items()}, sum(T.n for T in E.values()))
