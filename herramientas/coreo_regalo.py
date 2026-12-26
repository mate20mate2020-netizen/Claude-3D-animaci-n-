"""Short "En este pueblo, si no te gusta tu regalo, el regalo te devuelve a vos", por tramos (mismo sistema que coreo_cabeza.py).
Uso (desde town-story-engine): python3 ../herramientas/coreo_regalo.py <carpeta>. Cámara del lado +y; +x es la izquierda de la pantalla."""
import json, math, os, sys
SALIDA = sys.argv[1]
from coreo_pelea import Tr, Tramo as _Tramo, pose, EASE

SALA, TIENDA, CALLE = "sala_regalos", "tienda_regalos", "calle_verde"
E, HELD = {}, {}
def Tramo(k, n, fondo): T = E[k] = _Tramo(n, fondo); return T
def pon(T, n, cara="neutral", *a, **k): T.act[n] = Tr(n, **k); T.act[n].caras = [(0, cara)]; return T.act[n]
def habla(a, f0, f1, base, amp=1.0, **p):
    for i, f in enumerate(range(f0, f1, 6)): a.k(f, dict(base, **{"head.nod": base["head.nod"] + amp * (5 if i % 2 else -4), "head.tilt": base["head.tilt"] + amp * (3 if i % 4 < 2 else -3)}), "io", **p)
def obj(T, prop, pos, yaw=0, scale=1.0, path=None, vis=None): T.props.append(dict(kind="lib", prop=prop, pos=list(pos), yaw=yaw, scale=scale, **({"path": path} if path else {}), **({"vis": vis} if vis else {})))
def tr(claves, f):                                                       # interpola [(cuadro, valor, suavizado)]
    a = claves[0]
    for b in claves[1:]:
        if f < b[0]: return a[1] + (b[1] - a[1]) * EASE[b[2]]((f - a[0]) / (b[0] - a[0]))
        a = b
    return a[1]
def pantalon(T, x, y, z=((0, 0, "io"),), yaw=((0, 0, "io"),), pi=((0, 0, "io"),), pd=((0, 0, "io"),), incl=((0, 0, "io"),), caras=((0, "evil"),), camina=None, e=1.0):
    """Pantalón vivo: cuerpo + dos piernas. pi/pd = balanceo de cada pierna en grados (+ hacia adelante); camina = [(a, b)]."""
    c, L, R = [], [], []
    for f in range(T.n):
        X, Y, Z, W, A, B, I = (tr(q, f) for q in (x, y, z, yaw, pi, pd, incl))
        if any(a <= f < b for a, b in camina or ()): s = math.sin(f * 0.85); A, B, Z, I = A + 34 * s, B - 34 * s, Z + 0.25 * abs(math.cos(f * 0.85)), I + 4 * math.cos(f * 0.85)
        w, h = math.radians(W), 2.75 * e
        c.append([f / 24, X, Y, W, Z + h, I])
        for l, s, g in ((L, 1, A), (R, -1, B)): l.append([f / 24, X + s * 0.66 * e * math.cos(w), Y + s * 0.66 * e * math.sin(w), W, Z + h, g])
    for i, (f0, q) in enumerate(caras):
        f1 = caras[i + 1][0] if i + 1 < len(caras) else 9999
        obj(T, "pantalon_" + q, c[0][1:3] + [c[0][4]], scale=e, path=c, vis=None if len(caras) == 1 else ([[0, True]] if f0 == 0 else [[0, False], [f0 / 24, True]]) + ([[f1 / 24, False]] if f1 < 9999 else []))
    for l in (L, R): obj(T, "pantalon_pierna", l[0][1:3] + [l[0][4]], scale=e, path=l)
def parla(f0, f1, a, b, paso=4): return tuple((f, a if i % 2 else b) for i, f in enumerate(range(f0, f1, paso)))
def camino(T, *claves): return [[f / 24, *(tr([(k[0], k[1 + i], k[6] if len(k) > 6 else "io") for k in claves], f) for i in range(3)), *(tr([(k[0], k[4 + i], k[6] if len(k) > 6 else "io") for k in claves], f) for i in range(2))] for f in range(T.n)]  # (cuadro, x, y, yaw, z, incl)

QUIETO = pose(tp=0, la=(6, 10), ra=(6, 10), ll=(3, 6), rl=(-3, 6))
SOSTIENE = pose(tp=4, hn=8, la=(74, 2, 14), ra=(74, 2, 14), ll=(5, 7), rl=(-5, 7))
FESTEJA = pose(tp=-6, hn=-10, la=(168, -22), ra=(168, -22), ll=(8, 10), rl=(-8, 10))
SUSTO = pose(tp=-14, hn=-16, la=(60, 60, 20), ra=(60, 60, 20), ll=(16, 8), rl=(-12, 10))
ASCO = pose(tp=-10, hn=-4, ht=16, hl=12, la=(66, 10, 24), ra=(66, 10, 24), ll=(6, 7), rl=(-8, 7))
RUEGA = pose(tp=8, hn=-4, la=(84, -8, 40), ra=(84, -8, 40), ll=(3, 6), rl=(-3, 6))
SOLDADO = pose(tp=0, la=(2, 6), ra=(2, 6), ll=(0, 5), rl=(0, 5))
SENAL = pose(tp=4, la=(10, 16), ra=(92, 6, 12), ll=(6, 7), rl=(-6, 7))

# -------- a: "si no te gusta tu regalo... el regalo te devuelve a vos"
T = Tramo("a", 98, SALA); a = pon(T, "kai", "neutral", x=-2.6, y=-1.5, yaw=34)
a.k(0, SOLDADO).k(18, SOLDADO).k(26, ASCO, "back"); habla(a, 32, 52, ASCO, 0.8); a.k(58, SUSTO, "back").k(66, SUSTO)
for i, f in enumerate(range(70, 98, 4)): a.k(f, pose(tp=0, la=(4, 4), ra=(4, 4), ll=(50 * (-1) ** i, 8), rl=(-50 * (-1) ** i, 8)), "lin", x=-2.6 if f < 76 else -2.6 - (f - 76) * 0.6, z=0 if f < 76 else 1.2 * abs(math.sin((f - 76) * 0.55)))
a.caras = [(0, "happy"), (18, "sus"), (56, "shock")]; a.sin = [(66, 200, ("Left Arm", "Right Arm"))]
KX, SAL = (lambda f: 0 if f < 76 else -(f - 76) * 0.6), (lambda f: 0 if f < 76 else 1.2 * abs(math.sin((f - 76) * 0.55)))
P = []
for f in range(98):
    if f < 48: v = (2.6, -1.5, -14 + (4 * math.sin(f * 1.6) if f > 24 else 0), 0.05 * abs(math.sin(f * 1.6)) if f > 24 else 0)
    elif f < 66: u = (f - 48) / 18; v = (2.6 - 5.2 * u, -1.5, -14 + 14 * u, 2.05 * u + 7.5 * math.sin(math.pi * u))
    else: v = (-2.6 + KX(f), -1.5, 5 * math.sin(f * 0.7), 2.05 + SAL(f) + 0.35 * math.exp(-(f - 66) / 4) * math.cos((f - 66)))
    P.append([f / 24, v[0], v[1], v[2], v[3]])
obj(T, "caja_viva", P[0][1:3] + [0], path=P, scale=0.95)
T.c(0, (0.4, 21.5, 5.4), (0, -2, 4.0), 43, 0).c(46, (0.2, 19.5, 5.2), (0, -2, 4.2), 44, 0, "lin").c(64, (-0.8, 24, 5.4), (-1.2, -2, 5.2), 46, 2, "io").c(76, (-1.6, 21, 5.0), (-2.4, -2, 4.4), 44, 0, "io").c(97, (-10.0, 21, 5.0), (-11.6, -2, 4.4), 44, 0, "lin"); T.tiembla = [(66, 9, 0.35)]

# -------- b: "Soy Pacu, y anoche abrí el mío. ¡Un pantalón! ¡Por fin!"
T = Tramo("b", 100, SALA); p = pon(T, "pacu", "grin", x=0, y=-4.4, yaw=0)
p.k(0, QUIETO); habla(p, 4, 30, QUIETO); p.k(40, pose(tp=26, hn=6, la=(52, 10, 10), ra=(52, 10, 10), ll=(6, 7), rl=(-6, 7)), "io").k(48, pose(tp=26, hn=6, la=(52, 10, 10), ra=(52, 10, 10), ll=(6, 7), rl=(-6, 7))).k(53, FESTEJA, "back")
for i, f in enumerate(range(58, 100, 5)): p.k(f, FESTEJA, "io", z=1.0 * (i % 2)); 
p.caras = [(0, "grin"), (36, "happy"), (53, "shock"), (62, "love"), (78, "joy")]
obj(T, "caja_regalo", (0, 0, 0), scale=0.85)
obj(T, "caja_tapa", (0, 0, 2.5), scale=0.85, path=camino(T, (0, 0, 0, 0, 2.5, 0), (48, 0, 0, 0, 2.5, 0), (58, 5, 1, 120, 7, 0, "out"), (68, 9, 2, 220, -4, 0, "in")))
T.c(0, (1.0, 15.5, 5.2), (0, -3, 3.6), 42, 2).c(44, (0.4, 14.2, 5.4), (0, -3, 3.7), 42, 0, "lin").c(56, (0, 17, 5.6), (0, -3, 4.6), 42, 0, "back").c(99, (-0.6, 15.5, 5.2), (0, -3, 4.7), 42, -3, "lin")

# -------- c: "Pero era rosa... y con brillitos"
T = Tramo("c", 62, SALA)
pantalon(T, ((0, 0, "io"),), ((0, 0, "io"),), z=((0, -1.6, "io"), (12, 2.2, "back"), (61, 2.4, "io")), yaw=((0, -30, "io"), (34, 24, "io"), (61, -16, "io")), caras=((0, "sleep"),)); obj(T, "caja_regalo", (0, 0, 0), scale=0.85)
T.c(0, (0.8, 11.5, 6.0), (0, 0, 4.6), 42, 0).c(30, (0.4, 10.4, 5.8), (0, 0, 5.0), 42, 0, "lin").c(36, (0.2, 7.6, 5.8), (0, 0, 5.7), 42, 4, "back").c(61, (-0.4, 7.2, 5.8), (0, 0, 5.8), 42, 4, "lin")

# -------- d: "Y sin querer... puse una cara"
T = Tramo("d", 54, SALA); p = pon(T, "pacu", "worried", x=0, y=-4.4, yaw=0)
p.k(0, QUIETO); habla(p, 3, 22, QUIETO, 0.8); p.k(30, ASCO, "back"); habla(p, 34, 53, ASCO, 0.8); p.caras = [(0, "worried"), (28, "sus"), (42, "pain")]
T.c(0, (0.4, 9.5, 5.0), (0, -4, 4.2), 40, 0).c(26, (0.3, 8.6, 5.0), (0, -4, 4.2), 40, 0, "lin").c(31, (0, 5.0, 4.9), (0, -4, 4.6), 40, -5, "back").c(53, (0, 4.6, 4.9), (0, -4, 4.6), 40, -5, "lin")

# -------- e: "El pantalón me miró"   f: "Se paró solo"
T = Tramo("e", 32, SALA)
pantalon(T, ((0, 0, "io"),), ((0, 0, "io"),), z=((0, 2.4, "io"),), yaw=((0, 12, "io"), (18, 0, "io")), caras=((0, "sleep"), (9, "neutral"), (17, "furious"))); obj(T, "caja_regalo", (0, 0, 0), scale=0.85)
T.c(0, (0.3, 8.0, 5.9), (0, 0, 5.8), 40, 0).c(16, (0.2, 7.4, 5.9), (0, 0, 5.8), 40, 0, "lin").c(21, (0, 5.6, 5.9), (0, 0, 5.9), 40, 5, "back").c(31, (0, 5.4, 5.9), (0, 0, 5.9), 40, 5, "lin")
T = Tramo("f", 26, SALA)
p = pon(T, "pacu", "shock", x=-3.4, y=-3.6, yaw=42); p.k(0, ASCO).k(8, SUSTO, "back", x=-3.9).k(25, SUSTO)
pantalon(T, ((0, 1.6, "io"), (12, 0.4, "out")), ((0, -3.6, "io"),), z=((0, 2.6, "io"), (6, 4.2, "out"), (12, 0, "in")), yaw=((0, -20, "io"), (12, -52, "io")), pi=((0, 40, "io"), (12, 8, "io")), pd=((0, -30, "io"), (12, -8, "io")), caras=((0, "furious"),))
obj(T, "caja_regalo", (4.6, -4.4, 0), scale=0.85)
T.c(0, (0.4, 13.5, 4.6), (-0.8, -3, 3.4), 42, 0).c(25, (0.2, 12.3, 3.6), (-0.8, -3, 3.4), 42, -3, "lin"); T.tiembla = [(12, 8, 0.3)]

# -------- g: "...y me metió en la caja"  (patada)
T = Tramo("g", 34, SALA)
p = pon(T, "pacu", "shock", x=-1.4, y=-3.6, yaw=60); p.k(0, SUSTO).k(9, SUSTO)
VUELO = pose(tp=-40, hn=16, la=(120, 40), ra=(140, 30), ll=(70, 14), rl=(40, 14))
p.k(13, VUELO, "out", x=0.4, z=3.6).k(20, VUELO, "lin", x=3.6, z=6.0).k(26, dict(VUELO, **{"torso.pitch": 0.0}), "in", x=5.2, z=-0.3).k(33, pose(la=(170, 10), ra=(170, 10)), "io", z=-1.0); p.caras = [(0, "shock"), (9, "pain"), (14, "scream")]; p.act = None
pantalon(T, ((0, -4.6, "io"), (9, -3.4, "in"), (33, -3.2, "io")), ((0, -3.6, "io"),), yaw=((0, -90, "io"), (33, -84, "io")), pd=((0, -10, "io"), (5, -46, "out"), (10, 98, "in"), (18, 80, "io"), (28, 0, "io")), incl=((0, 0, "io"), (5, 14, "out"), (10, -26, "in"), (28, 0, "io")), caras=((0, "furious"),))
obj(T, "caja_regalo", (5.2, -3.6, 0), scale=0.85)
T.c(0, (0.4, 21, 5.2), (-0.4, -3, 4.2), 46, 0).c(9, (0.4, 20.4, 5.2), (-0.2, -3, 4.2), 46, 0, "lin").c(20, (1.0, 23.5, 5.8), (0.9, -3, 5.0), 48, 4, "out").c(33, (1.6, 22.0, 5.6), (1.4, -3, 4.4), 48, 0, "io"); T.tiembla = [(10, 8, 0.5), (26, 7, 0.3)]
T.polvo(10, [-1.4, -3, 3.0])

# -------- h: "¡Ey! ¡Era broma!" (asoma de la caja y le cierran la tapa)
T = Tramo("h", 42, SALA); p = pon(T, "pacu", "scream", x=0, y=0, yaw=0, z=-3.2, g=0)
p.k(0, QUIETO).k(6, FESTEJA, "back", z=0.4 + 2.6); habla(p, 9, 30, RUEGA, 1.4, z=3.0); p.k(33, QUIETO, "in", z=-1.2).k(41, QUIETO); p.caras = [(0, "scream"), (13, "worried"), (28, "terror")]; p.no = [(34, 99)]
obj(T, "caja_regalo", (0, 0, 0), scale=0.95)
obj(T, "caja_tapa", (0, 0, 12), scale=0.95, path=camino(T, (0, 0, 0, 0, 13, 0), (27, 0, 0, 0, 12, 0), (33, 0, 0, 0, 2.8, 0, "in"), (35, 0, 0, 3, 3.3, 5, "out"), (38, 0, 0, 0, 2.8, 0, "in"), (41, 0, 0, 0, 2.8, 0)))
T.c(0, (0.5, 13.5, 6.0), (0, 0, 4.0), 44, 0).c(28, (0.3, 12.2, 6.0), (0, 0, 4.2), 44, 0, "lin").c(41, (0.2, 13.5, 5.4), (0, 0, 3.6), 44, 0, "io"); T.tiembla = [(33, 7, 0.4)]

# -------- i: "Me llevó a la tienda y dijo"
T = Tramo("i", 42, CALLE)
X = ((0, -5.5, "io"), (41, 4.5, "lin")); pantalon(T, X, ((0, 5, "io"),), yaw=((0, -62, "io"),), camina=[(0, 99)], caras=((0, "angry"),))
YF = [(f, tr(X, f), 5, -62 + 3 * math.sin(f * 0.85), 5.2 + 0.25 * abs(math.cos(f * 0.85))) for f in range(42)]
obj(T, "caja_regalo", (0, 5, 5.2), scale=0.8, path=[[f / 24, x, y, w, z] for f, x, y, w, z in YF])
p = pon(T, "pacu", "sad", x=-5.5, y=5, z=5.0, yaw=0, g=0)
for f, x, y, w, z in YF[::3]: p.k(f, dict(RUEGA, **{"head.tilt": 8 * math.sin(f * 0.85), "larm.swing": 60.0, "rarm.swing": 60.0, "larm.raise": 40.0, "rarm.raise": 40.0}), "lin", x=x, z=z - 0.9, yaw=-10)
T.c(0, (-2.0, 25, 5.6), (-2.6, 5, 5.0), 42, 0).c(41, (2.0, 24, 5.6), (1.8, 5, 5.0), 42, 0, "lin")

# -------- j: "Vengo a devolver esto. Está fallado."
T = Tramo("j", 54, TIENDA); g = pon(T, "teacher", "neutral", x=18.7, y=-7.9, z=0.6, g=0, yaw=0); g.k(0, QUIETO); habla(g, 6, 26, QUIETO, 0.4); g.k(34, pose(tp=10, hn=4, ht=26, la=(20, 12), ra=(20, 12)), "io").k(53, pose(tp=12, hn=4, ht=30, la=(20, 12), ra=(20, 12))); g.caras = [(0, "neutral"), (30, "sus")]
obj(T, "caja_regalo", (21.9, -5.0, 3.45), scale=0.62)
p = pon(T, "pacu", "sad", x=21.9, y=-5.0, z=2.3, yaw=-14, g=0); p.k(0, QUIETO); habla(p, 4, 28, dict(QUIETO, **{"larm.raise": 2.0, "rarm.raise": 2.0}), 0.6); p.k(32, SUSTO, "back").k(53, SUSTO, "io"); p.caras = [(0, "sad"), (30, "shock")]; p.sin = [(0, 99, ("Left Leg", "Right Leg"))]
pantalon(T, ((0, 15.6, "io"),), ((0, -4.4, "io"),), z=((0, 3.45, "io"),), yaw=((0, -38, "io"), (29, -30, "io")), pd=((0, 0, "io"), (30, 0, "io"), (35, 70, "back"), (44, 60, "io"), (50, 0, "io")), incl=((0, 0, "io"), (6, 6, "io"), (12, -3, "io"), (18, 6, "io"), (24, 0, "io"), (36, -8, "io"), (50, 4, "io")), caras=parla(0, 26, "furious", "talk") + ((26, "furious"),) + parla(29, 46, "furious", "talk") + ((46, "smug"),), e=0.78)
T.c(0, (18.7, 15, 6.6), (18.7, -5, 6.2), 46, 0).c(27, (18.7, 13.8, 6.6), (18.7, -5, 6.2), 46, 0, "lin").c(53, (18.8, 12.8, 6.6), (18.8, -5, 6.2), 46, -2, "lin")

# -------- k: "Me pusieron en un estante. Noventa y nueve centavos."
Z = 3.22
def estante(T, tags=(True, True)):
    if tags[0]: obj(T, "etiqueta_099", (3.4, -8.05, 2.4))
    if tags[1]: obj(T, "etiqueta_2x1", (-3.4, -8.05, 2.4))
T = Tramo("k", 82, TIENDA); p = pon(T, "pacu", "sad", x=3.4, y=-9.9, z=Z + 6, yaw=0); estante(T, (False, True))
p.k(0, SUSTO).k(8, pose(tp=14, hn=8, la=(30, 40), ra=(30, 40), ll=(18, 12), rl=(18, 12)), "in", z=Z).k(16, SOLDADO, "back"); habla(p, 20, 40, SOLDADO, 0.7); p.k(50, pose(tp=24, hn=26, la=(-6, 12), ra=(-6, 12)), "io"); p.k(62, pose(tp=24, hn=26, la=(-6, 12), ra=(-6, 12))).k(68, pose(tp=0, hn=-6, la=(40, 40), ra=(40, 40)), "back").k(81, pose(tp=0, hn=-4, la=(36, 38), ra=(36, 38)), "io"); p.caras = [(0, "scream"), (8, "pain"), (16, "sad"), (66, "sob")]
obj(T, "etiqueta_099", (3.4, -8.05, 2.4), path=camino(T, (0, 3.4, 2, 0, -3, 0), (40, 3.4, 2, 0, -3, 0), (47, 3.4, -8.05, 0, 2.4, 0, "back"), (81, 3.4, -8.05, 0, 2.4, 0)))
T.c(0, (3.6, 8.5, 6.2), (3.4, -10, 5.6), 44, 0).c(38, (3.6, 7.6, 6.0), (3.4, -10, 5.4), 44, 0, "lin").c(50, (3.4, 6.0, 4.6), (3.4, -10, 4.4), 44, 0, "io").c(81, (3.4, 5.4, 4.8), (3.4, -10, 4.8), 44, 0, "lin"); T.tiembla = [(8, 6, 0.25), (47, 5, 0.2)]

# -------- l: "Al lado estaba el alcalde. En oferta. ¿Y vos qué hiciste?"
def alc(T, cara="sad", **k): return pon(T, "mayor", cara, **dict(dict(x=-3.4, y=-9.9, z=Z, yaw=0), **k))
T = Tramo("l", 80, TIENDA); p = pon(T, "pacu", "sad", x=3.4, y=-9.9, z=Z, yaw=0); m = alc(T, "neutral"); estante(T)
p.k(0, SOLDADO).k(8, dict(SOLDADO, **{"head.turn": -46.0}), "io", yaw=-14).k(54, dict(SOLDADO, **{"head.turn": -46.0})); habla(p, 57, 79, dict(SOLDADO, **{"head.turn": -44.0, "rarm.swing": 50.0, "rarm.raise": 24.0}), 1.0); p.caras = [(0, "sad"), (8, "shock"), (54, "worried")]
m.k(0, SOLDADO).k(36, SOLDADO).k(43, dict(SENAL, **{"rarm.swing": 34.0, "head.nod": 16.0}), "back").k(58, SOLDADO, "io").k(70, dict(SOLDADO, **{"head.turn": 40.0}), "io").k(79, dict(SOLDADO, **{"head.turn": 40.0})); m.caras = [(0, "neutral"), (36, "sad")]
T.c(0, (3.0, 7.2, 5.8), (3.0, -10, 5.4), 44, 0).c(14, (0, 15.5, 5.8), (0, -10, 5.8), 45, 0, "io").c(34, (0, 15, 5.8), (0, -10, 5.8), 45, 0, "lin").c(42, (-3.0, 7.4, 5.6), (-3.2, -10, 5.4), 44, 3, "io").c(56, (-3.0, 7.2, 5.6), (-3.2, -10, 5.4), 44, 3, "lin").c(57, (0, 15, 5.8), (0, -10, 5.8), 45, 0, corte=True).c(79, (0, 14, 5.8), (0, -10, 5.8), 45, 0, "lin")

# -------- m: "Le dije feo a un suéter."
T = Tramo("m", 50, TIENDA); m = alc(T, "sad"); obj(T, "etiqueta_2x1", (-3.4, -8.05, 2.4))
m.k(0, dict(SOLDADO, **{"head.nod": 16.0})); habla(m, 3, 32, dict(SOLDADO, **{"head.nod": 8.0}), 0.9); m.k(38, dict(SOLDADO, **{"head.turn": 40.0}), "back").k(49, dict(SOLDADO, **{"head.turn": 40.0})); m.caras = [(0, "sad"), (36, "terror")]
obj(T, "sueter", (-0.2, -9.6, Z), scale=0.95, yaw=-24, path=camino(T, (0, 3.4, -9.6, -24, Z, 0), (28, 3.4, -9.6, -24, Z, 0), (34, 0.6, -9.6, -24, Z, 0, "out"), (49, 0.3, -9.6, -24, Z, 0)))
T.c(0, (-3.0, 5.4, 6.4), (-3.2, -10, 6.4), 42, 0).c(28, (-2.8, 4.6, 6.4), (-3.0, -10, 6.4), 42, 0, "lin").c(37, (-1.8, 7.2, 6.2), (-1.8, -10, 6.0), 42, -3, "back").c(49, (-1.8, 7.0, 6.2), (-1.8, -10, 6.0), 42, -3, "lin")

# -------- n: "Y de repente... ¡entró mi abuela!"   o: "¡Abuela, comprame!"
CAM_A = pose(tp=6, la=(30, 10), ra=(-30, 10), ll=(-26, 6), rl=(26, 6)); CAM_B = pose(tp=6, la=(-30, 10), ra=(30, 10), ll=(26, 6), rl=(-26, 6))
def anda(a, f0, f1, x0, x1, y0, y1, yaw):
    for i, f in enumerate(range(f0, f1 + 1, 5)): u = (f - f0) / (f1 - f0); a.k(f, CAM_A if i % 2 else CAM_B, "lin", x=x0 + (x1 - x0) * u, y=y0 + (y1 - y0) * u, yaw=yaw)
T = Tramo("n", 52, TIENDA); b = pon(T, "grandma", "happy", x=-16, y=-11.5, yaw=0); anda(b, 0, 40, -16, -15.4, -11.5, -2.5, 0); b.k(46, SENAL, "back").k(51, SENAL); b.caras = [(0, "happy"), (40, "joy")]
T.c(0, (-15.2, 10, 3.0), (-16, -9, 4.4), 46, 0).c(51, (-15.4, 9, 3.6), (-15.6, -5, 4.0), 44, 0, "lin"); T.tiembla = [(0, 6, 0.15)]
T = Tramo("o", 38, TIENDA); p = pon(T, "pacu", "joy", x=3.4, y=-9.9, z=Z, yaw=0); estante(T); m = alc(T, "happy"); m.k(0, SOLDADO); habla(m, 4, 36, SOLDADO, 0.6)
for i, f in enumerate(range(0, 38, 4)): p.k(f, pose(tp=4, hn=-8, la=(168, -10 - 28 * (i % 2)), ra=(168, -38 + 28 * (i % 2)), ll=(6, 9), rl=(-6, 9)), "io", z=Z + 0.6 * (i % 2))
T.c(0, (2.4, 8.4, 5.6), (2.6, -10, 6.0), 46, 0).c(37, (2.6, 6.8, 5.6), (2.8, -10, 6.2), 46, -3, "lin")

# -------- p: "Me miró... miró el precio..."   q: "Uy, no. Muy caro."
T = Tramo("p", 52, TIENDA); p = pon(T, "pacu", "love", x=3.4, y=-9.9, z=Z, yaw=0); estante(T); b = pon(T, "grandma", "happy", x=-0.7, y=-4.8, yaw=138)
p.k(0, RUEGA); habla(p, 3, 50, RUEGA, 0.7); p.caras = [(0, "love"), (30, "worried")]
b.k(0, dict(PARADO := pose(tp=2, hn=-22, la=(8, 12), ra=(8, 12), ll=(4, 7), rl=(-4, 7)), **{})).k(20, PARADO).k(28, dict(PARADO, **{"torso.pitch": 26.0, "head.nod": 6.0, "rarm.swing": 60.0}), "io").k(51, dict(PARADO, **{"torso.pitch": 28.0, "head.nod": 8.0, "rarm.swing": 64.0}), "io")
T.c(0, (1.2, 12, 5.8), (1.4, -9, 5.4), 46, 0).c(20, (1.2, 11.4, 5.8), (1.4, -9, 5.4), 46, 0, "lin").c(27, (3.6, 3.0, 3.8), (3.3, -9, 3.4), 44, 0, "io").c(51, (3.6, 1.8, 3.6), (3.3, -9, 3.2), 44, 0, "lin")
T = Tramo("q", 46, TIENDA); b = pon(T, "grandma", "shock", x=2.4, y=-4.4, yaw=0); NO = pose(tp=-4, hn=-4, la=(70, 34), ra=(70, 34), ll=(6, 8), rl=(-6, 8))
b.k(0, SUSTO)
for i, f in enumerate(range(6, 46, 5)): b.k(f, dict(NO, **{"head.turn": 24.0 * (-1) ** i}), "io")
b.caras = [(0, "shock"), (14, "sad"), (26, "neutral")]
p = pon(T, "pacu", "shock", x=5.2, y=-9.9, z=Z, yaw=0); p.k(0, SOLDADO).k(22, SOLDADO).k(28, SUSTO, "back").k(45, SUSTO); p.caras = [(0, "worried"), (24, "shock"), (34, "cry")]
T.c(0, (2.9, 8.0, 4.9), (3.0, -5, 4.9), 44, 0).c(45, (3.1, 6.8, 5.0), (3.2, -5, 5.1), 44, 2, "lin")

# -------- r: "Y se llevó al alcalde"
T = Tramo("r", 38, TIENDA); p = pon(T, "pacu", "sob", x=3.4, y=-9.9, z=Z, yaw=0); estante(T, (True, False)); b = pon(T, "grandma", "joy", x=1.5, y=-4, yaw=-100); m = pon(T, "mayor", "joy", x=1.5, y=-4, z=5, yaw=0, g=0)
for i, f in enumerate(range(0, 41, 4)):
    u = f / 40; b.k(f, dict(CAM_A if i % 2 else CAM_B, **{"larm.swing": 172.0, "rarm.swing": 172.0, "larm.raise": 8.0, "rarm.raise": 8.0}), "lin", x=1.5 - 7 * u, y=-4 + u, yaw=-60)
    m.k(f, pose(tp=0, la=(168, -10 - 26 * (i % 2)), ra=(168, -36 + 26 * (i % 2)), ll=(80, 8), rl=(80, 8)), "lin", x=1.5 - 7 * u, y=-4 + u, z=4.35 + 0.25 * (i % 2), yaw=-20)
for i, f in enumerate(range(0, 38, 6)): p.k(f, pose(tp=8, hn=-6, ht=-30, la=(20, 10), ra=(96, 14 + 14 * (i % 2)), ll=(3, 6), rl=(-3, 6)), "io")
T.c(0, (0.4, 13.5, 6.2), (0.6, -8, 6.0), 48, 0).c(37, (-0.4, 14, 6.2), (-0.4, -8, 6.0), 48, 0, "lin")

# -------- s: "¿Y a vos qué te regalaron? Comentalo."   t: "Pero decí que te gustó... porque te está escuchando."
T = Tramo("s", 48, TIENDA); p = pon(T, "pacu", "neutral", x=3.4, y=-9.9, z=Z, yaw=0); estante(T, (True, False)); p.k(0, SENAL); habla(p, 3, 28, SENAL); p.k(34, QUIETO, "io"); habla(p, 37, 47, QUIETO); p.caras = [(0, "talk"), (14, "neutral"), (30, "grin")]
T.c(0, (3.5, 4.6, 6.4), (3.4, -10, 6.2), 42, 2).c(47, (3.4, 3.4, 6.4), (3.4, -10, 6.4), 42, -2, "lin")
T = Tramo("t", 78, TIENDA); p = pon(T, "pacu", "worried", x=4.6, y=-9.9, z=Z, yaw=0); estante(T, (True, False)); SH = pose(tp=12, hn=2, la=(10, 10), ra=(128, -14, 40), ll=(3, 6), rl=(-3, 6))
p.k(0, SH); habla(p, 3, 34, SH, 0.6); p.k(42, dict(SH, **{"head.turn": -40.0}), "io").k(50, dict(SUSTO, **{"head.turn": -30.0}), "back").k(77, dict(SUSTO, **{"head.turn": -20.0})); p.caras = [(0, "worried"), (44, "terror"), (62, "scream")]
pantalon(T, ((0, 0.6, "io"),), ((0, -9.8, "io"),), z=((0, 12, "io"), (30, 12, "io"), (42, Z, "in"), (77, Z, "io")), yaw=((0, 26, "io"), (54, 26, "io"), (60, 0, "back")), pi=((0, 20, "io"), (42, 0, "io")), pd=((0, -20, "io"), (42, 0, "io")), caras=((0, "sus"), (58, "evil")))
T.c(0, (4.2, 5.0, 6.3), (4.2, -10, 6.2), 42, 0).c(30, (4.0, 4.6, 6.3), (4.0, -10, 6.2), 42, 0, "lin").c(42, (2.6, 7.6, 6.2), (2.6, -10, 6.0), 42, 0, "io").c(56, (2.6, 7.4, 6.2), (2.6, -10, 6.0), 42, 0, "lin").c(77, (0.9, 0.2, 7.2), (0.7, -10, 7.1), 42, 5, "in"); T.tiembla = [(42, 7, 0.3)]

if __name__ == "__main__":
    for k, T in E.items():
        os.makedirs(os.path.join(SALIDA, k, "f"), exist_ok=True); d = T.json("reg_" + k); d["held"] = HELD.get(k, {})
        json.dump(d, open(os.path.join(SALIDA, k, "bake.json"), "w"))
    print({k: T.n for k, T in E.items()}, sum(T.n for T in E.values()))
