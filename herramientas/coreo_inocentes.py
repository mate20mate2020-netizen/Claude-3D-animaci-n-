"""Short "En este pueblo las bromas se hacen realidad" (Día de los Inocentes), por tramos (mismo sistema que coreo_2017.py).
Uso (desde town-story-engine): python3 ../herramientas/coreo_inocentes.py <carpeta>. Cámara del lado +y; +x es la izquierda de la pantalla."""
import json, math, os, random, sys
SALIDA = sys.argv[1]
from coreo_pelea import Tr, Tramo as _Tramo, pose, EASE, mano

PLAZA, AULA, CALLE, COCINA, VACIA = "plaza_pueblo", "classroom", "calle_verde", "cocina", "cocina_vacia"
CORTES = dict(a=0, b=93, c=162, d=236, e=305, f=393, g=460, h=540, i=582, j=674, k=797, l=854, m=895, n=933, o=978, p=1012, q=1096, r=1146, s=1192, t=1240, u=1272, v=1338, fin=1392)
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

def charla(a, f0, f1, q="talk", b="neutral", paso=4): a.caras += [(f, q if i % 2 == 0 else b) for i, f in enumerate(range(f0, f1, paso))] + [(f1, b)]; a.caras.sort(key=lambda c: c[0])
def salta(T, prop, x, y, yaw=0, s=1.0, h=.5, vel=.4, fase=0, z=0, **k): obj(T, prop, (x, y, z), yaw, s, path=[[f / 24, x, y, yaw + 5 * math.sin(f * vel * .5 + fase), z + h * abs(math.sin(f * vel + fase)), 0, s] for f in range(T.n)], **k)
def crece(T, prop, claves, yaw=0, **k):                                   # claves = (cuadro, x, y, z, tamaño, suavizado)
    P = []
    for f in range(T.n):
        a = claves[0]
        for b in claves[1:]:
            if f < b[0]: u = EASE[b[5]](max(0, (f - a[0]) / (b[0] - a[0]))); v = [a[j] + (b[j] - a[j]) * u for j in range(1, 5)]; break
            a = b
        else: v = list(a[1:5])
        P.append([f / 24, v[0], v[1], yaw, v[2], 0, max(.001, v[3])])
    obj(T, prop, P[0][1:3] + [P[0][4]], path=P, **k)
QUIETO = pose(tp=0, la=(6, 10), ra=(6, 10), ll=(3, 6), rl=(-3, 6))
SUSTO = pose(tp=-14, hn=-12, la=(60, 60, 20), ra=(60, 60, 20), ll=(16, 8), rl=(-12, 10))
FESTEJA = pose(tp=-6, hn=-10, la=(8, 142), ra=(8, 142), ll=(8, 10), rl=(-8, 10))
MANOS = pose(tp=6, hn=-4, la=(58, 26), ra=(58, 26), ll=(6, 7), rl=(-6, 7))
SENALA = pose(tp=6, la=(10, 14), ra=(94, 4, 10), ll=(8, 7), rl=(-8, 7))
RIE = pose(tp=16, hn=-6, la=(52, 6, 34), ra=(52, 6, 34), ll=(6, 9), rl=(-6, 9))
LLORA = pose(tp=8, hn=-14, la=(16, 14), ra=(16, 14), ll=(4, 7), rl=(-4, 7))
JARRA = pose(tp=-2, hn=4, la=(-8, 42, 60), ra=(-8, 42, 60), ll=(4, 9), rl=(-4, 9))
def rie(a, f0, f1, base=RIE):
    for i, f in enumerate(range(f0, f1, 4)): a.k(f, dict(base, **{"torso.pitch": base["torso.pitch"] + 7 * (-1) ** i, "head.nod": base["head.nod"] - 9 * (-1) ** i}), "io", z=.12 * (i % 2))
PIES = ("calzon_pierna@Left Leg", "calzon_pierna@Right Leg", "tobillo_pantalon@Left Leg", "tobillo_pantalon@Right Leg")
def corre_en(a, f0, f1, x0, x1, y, yaw): camina(a, f0, f1, (x0, y), (x1, y), yaw, pose(tp=10, hn=-10, la=(150, 20), ra=(150, 20), ll=(3, 6), rl=(-3, 6)), 4)

# -------- a: "En este pueblo, hoy, todas las bromas se hacen realidad": Pacu adelante, atrás es un caos
T = Tramo("a", PLAZA); p = pon(T, "pacu", "smug", x=0.3, y=9, yaw=0); p.k(0, MANOS); habla(p, 4, 40, MANOS)
p.k(46, pose(tp=4, hn=-2, la=(10, 14), ra=(20, 112), ll=(5, 7), rl=(-5, 7)), "back").k(66, pose(tp=4, hn=-2, la=(10, 14), ra=(20, 116), ll=(5, 7), rl=(-5, 7)), "io").k(74, dict(MANOS, **{"head.turn": 10.0}), "back"); quieto(p, 80, 100, MANOS); p.caras = [(0, "smug")]; charla(p, 2, 78, "talk", "smug", 5)
for n, d, x0 in (("mia", 0, 7), ("gary", 9, 9.5)): corre_en(pon(T, n, "scream", x=x0, y=-1), 0, 92, x0 + d * .2, x0 - 17, -1 - d * .15, 90)
obj(T, "arana", (14, -2, 0), 100, 1.35, path=[[f / 24, 14 - .19 * f, -2.4, 92, .3 * abs(math.sin(f * .5))] for f in range(T.n)])
salta(T, "profe_gallina", 3.9, 1.5, 15, .85, 1.0, .45)
T.c(0, (1.0, 25.5, 5.6), (0, 4, 4.4), 42, 0).c(92, (-.6, 22.0, 5.2), (0, 4, 4.6), 42, 0, "lin")

# -------- b: "Le dije a mi vecino: tenés una araña en la cabeza"
T = Tramo("b", CALLE); p, g = pon(T, "pacu", "smug", x=1.95, y=5, yaw=34), pon(T, "gary", "neutral", x=-1.95, y=5, yaw=-30)
p.k(0, QUIETO); habla(p, 3, 24, MANOS); p.k(32, SENALA, "back"); habla(p, 36, 66, dict(SENALA, **{"rarm.swing": 112.0})); charla(p, 2, 62, "talk", "smug")
g.k(0, QUIETO).k(30, QUIETO).k(48, dict(QUIETO, **{"head.nod": -34.0, "head.turn": 16.0}), "io").k(68, dict(QUIETO, **{"head.nod": -36.0, "head.turn": -10.0}), "io"); g.caras = [(0, "neutral"), (34, "sus"), (52, "worried")]
T.c(0, (.8, 22, 5.0), (0, 5, 4.4), 42, 0).c(68, (-.3, 19.5, 4.8), (0, 5, 4.6), 42, 0, "lin")

# -------- c: "Y apareció. ¡Gigante!" (chiquita en el 10, gigante en el 36)
T = Tramo("c", CALLE); g, p = pon(T, "gary", "worried", x=-.5, y=4, yaw=0), pon(T, "pacu", "shock", x=3.2, y=6.6, yaw=50)
g.k(0, dict(QUIETO, **{"head.nod": -20.0})).k(12, dict(QUIETO, **{"head.nod": 0.0}), "io").k(32, dict(QUIETO, **{"head.nod": -8.0}), "io").k(40, pose(tp=14, hn=-4, la=(20, 60), ra=(20, 60), ll=(60, 18), rl=(-50, 18)), "back")
for i, f in enumerate(range(45, 74, 4)): g.k(f, pose(tp=10, hn=-4 - 8 * (i % 2), la=(30 + 40 * (i % 2), 64), ra=(70 - 40 * (i % 2), 64), ll=(50, 16), rl=(-40, 16)), "io")
g.caras = [(0, "worried"), (12, "shock"), (38, "scream")]; p.k(0, QUIETO).k(38, QUIETO).k(43, SUSTO, "back"); quieto(p, 46, 74, SUSTO); p.caras = [(0, "smug"), (14, "grin"), (38, "shock")]
crece(T, "arana", ((0, -.5, 4, 5.2, .001, "io"), (9, -.5, 4, 5.2, .001, "io"), (15, -.5, 4, 5.25, .30, "back"), (35, -.5, 4, 5.25, .32, "io"), (43, -.5, 3.6, 4.3, 1.45, "back"), (73, -.5, 3.6, 4.5, 1.5, "io")))
T.e(10, "chispas", pos=(-.5, 4.6, 6), s=1.0, frames=8, n=8, seed=3); T.e(36, "corona", pos=(-.5, 4, 0), s=4.4, frames=10); T.e(36, "chispas", pos=(-.5, 5, 7), s=3.6, frames=14, n=16, seed=5)
T.c(0, (-.4, 13.4, 5.6), (-.5, 4, 5.4), 42, 0).c(33, (-.4, 12.4, 5.8), (-.5, 4, 5.6), 42, 0, "lin").c(43, (.4, 29, 6.0), (.3, 3, 5.6), 42, 3, "out").c(73, (.2, 26, 5.6), (.2, 3, 5.6), 42, 0, "lin"); T.tiembla = [(36, 14, .5)]

# -------- d: "Le dije al alcalde: ¡se te cayó el pantalón!"
T = Tramo("d", PLAZA); p, m = pon(T, "pacu", "smug", x=2.0, y=6, yaw=34), pon(T, "mayor", "neutral", x=-1.9, y=6, yaw=-20)
p.k(0, QUIETO); habla(p, 3, 22, MANOS); p.k(28, dict(SENALA, **{"rarm.swing": 72.0}), "back"); habla(p, 32, 52, dict(SENALA, **{"rarm.swing": 70.0})); rie(p, 54, 72); p.caras = [(0, "smug")]; charla(p, 2, 50, "talk", "smug"); p.caras.append((52, "joy"))
m.k(0, JARRA); quieto(m, 4, 26, JARRA); m.k(36, dict(QUIETO, **{"head.nod": 26.0, "head.turn": 8.0}), "io").k(50, dict(QUIETO, **{"head.nod": 30.0, "head.turn": -8.0}), "io").k(68, dict(JARRA, **{"head.nod": -6.0}), "io"); m.caras = [(0, "smug"), (28, "sus"), (52, "smug")]
T.c(0, (.8, 23, 5.2), (0, 6, 4.8), 42, 0).c(68, (-.3, 20.5, 5.0), (0, 6, 4.9), 42, 0, "lin")

# -------- e: "Y se le cayó. Con toda la plaza mirando" (cae en el cuadro 12)
T = Tramo("e", PLAZA); m = pon(T, "mayor", "smug", x=0, y=7, yaw=0); HELD["e"]["mayor"] = [[q, 12 / 24, 999] for q in PIES]
TAPA = pose(tp=14, hn=-6, la=(34, -4, 40), ra=(34, -4, 40), ll=(3, 1), rl=(-3, 1))
m.k(0, JARRA).k(10, JARRA).k(16, dict(QUIETO, **{"head.nod": 30.0}), "io").k(24, dict(QUIETO, **{"head.nod": 34.0})).k(30, SUSTO, "back", z=.8).k(35, SUSTO, "in", z=0).k(42, TAPA, "back"); m.caras = [(0, "smug"), (13, "blank"), (26, "scream"), (42, "blushing")]
for i, f in enumerate(range(46, 88, 7)): m.k(f, dict(TAPA, **{"head.turn": 24.0 * (-1) ** i, "torso.pitch": 14.0 + 3 * (i % 2)}), "io")
for i, (n, x, y, w) in enumerate((("pacu", 3.5, 2.6, 18), ("mia", -3.5, 2.6, -18), ("kai", 1.8, -.6, 6), ("grandma", -1.8, -.6, -6), ("dad", 5.4, -1.0, 20), ("zoe", -5.4, -1.0, -20))):
    a = pon(T, n, "neutral", x=x, y=y, yaw=w); quieto(a, 0, 26, QUIETO, i % 2); a.k(28 + i, dict(SENALA, **{"rarm.swing": 88.0}), "back"); rie(a, 38 + i % 3, 90, SENALA if i % 2 else RIE); a.caras = [(0, "neutral"), (14, "shock"), (32 + i, "joy")]
obj(T, "arana", (0, -7, 0), 0, 1.3, path=[[f / 24, 0, -6.5, 0, .5 * abs(math.sin(f * .35)) if f > 34 else 0] for f in range(T.n)])
T.e(12, "corona", pos=(0, 7, 0), s=2.4, frames=8)
T.c(0, (.5, 17.5, 3.2), (0, 7, 3.0), 42, 0).c(20, (.3, 16.6, 2.6), (0, 7, 2.4), 42, 0, "io").c(32, (0, 27.5, 6.4), (0, 3, 4.4), 42, 0, "io").c(87, (0, 24.0, 5.8), (0, 3, 4.5), 42, 0, "lin"); T.tiembla = [(12, 6, .15)]

# -------- f: "En la escuela grité: ¡el profe es una gallina!"
T = Tramo("f", AULA); p = pon(T, "pacu", "smug", x=3.5, y=-3, z=2.72, yaw=0); q = pon(T, "teacher", "neutral", x=-.6, y=-13.6, yaw=0); a, b = pon(T, "mia", "neutral", x=-3.5, y=-5.2, yaw=0), pon(T, "jax", "neutral", x=6.6, y=1, yaw=30)
GRITA = pose(tp=8, hn=-10, la=(104, 4, 60), ra=(104, 4, 60), ll=(8, 10), rl=(-8, 10))
p.k(0, dict(QUIETO, **{"torso.pitch": 20.0}), z=1.4).k(8, QUIETO, "back", z=2.72).k(20, dict(QUIETO, **{"torso.pitch": -10.0}), "io").k(26, SENALA, "back"); habla(p, 29, 66, dict(SENALA, **{"rarm.swing": 104.0, "torso.pitch": 14.0}), 1.2); p.caras = [(0, "smug"), (26, "scream"), (60, "joy")]
q.k(0, JARRA); quieto(q, 4, 30, JARRA); q.k(36, dict(QUIETO, **{"head.tilt": 14.0}), "back"); quieto(q, 40, 68, dict(QUIETO, **{"head.tilt": 14.0})); q.caras = [(0, "neutral"), (34, "sus")]
for z_ in (a, b): z_.k(0, QUIETO).k(28, QUIETO).k(34, SUSTO, "back"); quieto(z_, 38, 68, SUSTO); z_.caras = [(0, "neutral"), (30, "shock")]
T.c(0, (2.4, 14.5, 6.6), (2.0, -3, 6.0), 42, 0).c(24, (2.4, 13.5, 6.6), (2.1, -3, 6.2), 42, 0, "lin").c(30, (2.6, 11.0, 6.4), (2.3, -3, 6.4), 42, 5, "out").c(66, (2.5, 10.2, 6.4), (2.2, -3, 6.4), 42, 3, "lin"); T.tiembla = [(27, 10, .14)]

# -------- g: "Y puso un huevo... arriba de mi examen" (salta en el 24, el huevo queda en el 40)
T = Tramo("g", AULA); p = pon(T, "pacu", "shock", x=3.9, y=-6.6, yaw=0); p.k(0, SUSTO); quieto(p, 3, 30, SUSTO); p.k(42, pose(tp=20, hn=12, la=(20, 20), ra=(20, 20), ll=(3, 6), rl=(-3, 6)), "io"); quieto(p, 46, 82, pose(tp=20, hn=12, la=(20, 20), ra=(20, 20), ll=(3, 6), rl=(-3, 6))); p.caras = [(0, "shock"), (44, "blank"), (62, "sob")]
b = pon(T, "mia", "shock", x=-.2, y=-8.2, yaw=-10); quieto(b, 0, 30, QUIETO); rie(b, 46, 82, SENALA); b.caras = [(0, "shock"), (44, "joy")]
crece(T, "profe_gallina", ((0, 3.4, -3.0, 2.72, 1.0, "io"), (3, 3.4, -3, 3.3, 1.0, "out"), (6, 3.4, -3, 2.72, 1.0, "in"), (12, 3.4, -3, 3.1, 1.0, "out"), (16, 3.4, -3, 2.72, 1.0, "in"), (24, 3.4, -3, 2.72, .92, "io"), (31, 1.7, -2.4, 5.6, 1.0, "out"), (40, .5, -2.6, 0, 1.0, "in"), (50, .5, -2.6, .5, 1.0, "out"), (56, .5, -2.6, 0, 1.0, "in"), (66, .5, -2.6, .5, 1.0, "out"), (72, .5, -2.6, 0, 1.0, "in")))
crece(T, "huevo", ((0, 3.4, -2.9, 2.74, .001, "io"), (25, 3.4, -2.9, 2.74, .001, "io"), (33, 3.4, -2.9, 2.74, .95, "back"), (79, 3.4, -2.9, 2.74, .95, "io")))
T.e(0, "chispas", pos=(3.4, -2.4, 5.5), s=2.2, frames=10, n=14, seed=3); T.e(33, "chispas", pos=(3.4, -2.3, 3.8), s=1.3, frames=14, n=10, seed=7)
T.c(0, (3.0, 13.0, 6.0), (2.8, -3, 5.4), 42, 0).c(24, (2.8, 12.0, 5.8), (2.6, -3, 5.2), 42, 0, "lin").c(46, (2.1, 13.0, 7.2), (2.0, -3, 4.8), 42, 0, "io").c(79, (3.0, 7.6, 7.0), (3.1, -3.4, 4.5), 42, 0, "io"); T.tiembla = [(0, 6, .25)]

# -------- h: "Me empezó a gustar"
T = Tramo("h", PLAZA); p = pon(T, "pacu", "smug", x=0, y=6, yaw=0); FROTA = pose(tp=10, hn=10, la=(72, -4, 46), ra=(72, -4, 46), ll=(4, 7), rl=(-4, 7))
for i, f in enumerate(range(0, 44, 4)): p.k(f, dict(FROTA, **{"larm.swing": 72.0 + 9 * (-1) ** i, "rarm.swing": 72.0 - 9 * (-1) ** i, "head.nod": 10.0 - .4 * f}), "io")
p.caras = [(0, "smug"), (18, "evil")]; T.c(0, (.8, 21.5, 4.6), (0, 6, 4.6), 40, 0).c(41, (.2, 17.6, 4.2), (0, 6, 4.9), 40, 5, "lin")

# -------- i: "Entonces le dije a mi abuela: ¡me comí todo, no quiero más!"
T = Tramo("i", COCINA); p, g = pon(T, "pacu", "smug", x=2.0, y=0, yaw=30), pon(T, "grandma", "happy", x=-2.0, y=0, yaw=-28); obj(T, "torta", (-3.4, -7.4, 3.2), 0, .9)
p.k(0, QUIETO); habla(p, 3, 34, MANOS); p.k(40, dict(MANOS, **{"rarm.swing": 80.0}), "back"); habla(p, 44, 60, MANOS); neg = pose(tp=-6, hn=-6, la=(66, 34), ra=(66, 34), ll=(6, 8), rl=(-6, 8))
for i, f in enumerate(range(63, 92, 5)): p.k(f, dict(neg, **{"head.turn": 24.0 * (-1) ** i}), "io")
p.caras = [(0, "smug")]; charla(p, 2, 84, "talk", "smug"); g.k(0, QUIETO); quieto(g, 3, 40, QUIETO, 1); g.k(48, dict(QUIETO, **{"head.tilt": 10.0}), "io").k(66, dict(QUIETO, **{"head.tilt": 0.0}), "io").k(78, JARRA, "back"); quieto(g, 82, 94, JARRA); g.caras = [(0, "happy"), (44, "neutral"), (66, "blank"), (78, "sus")]
T.c(0, (.8, 17.0, 5.2), (0, 0, 4.4), 42, 0).c(91, (-.3, 14.5, 5.0), (0, 0, 4.5), 42, 0, "lin")

# -------- j: "Y ella me contestó: ah, ¿sí? Entonces hoy no cocino nunca más"
T = Tramo("j", COCINA); g, p = pon(T, "grandma", "sus", x=-1.3, y=1.4, yaw=-14), pon(T, "pacu", "worried", x=2.6, y=-1.0, yaw=40)
g.k(0, JARRA); quieto(g, 4, 28, JARRA); habla(g, 30, 46, dict(JARRA, **{"head.tilt": 12.0}), .7); DEDO = pose(tp=8, hn=2, la=(-8, 42, 60), ra=(116, 8, 10), ll=(4, 9), rl=(-4, 9)); g.k(58, DEDO, "back"); habla(g, 62, 112, DEDO); g.k(122, dict(JARRA, **{"head.nod": -8.0}), "back"); g.caras = [(0, "sus")]; charla(g, 30, 46, "talk", "sus"); g.caras.append((52, "furious")); charla(g, 56, 114, "scream", "furious")
p.k(0, QUIETO).k(40, QUIETO).k(52, dict(QUIETO, **{"torso.pitch": -8.0}), "io").k(80, dict(SUSTO, **{"torso.pitch": -10.0}), "back"); quieto(p, 84, 124, SUSTO); p.caras = [(0, "smug"), (34, "worried"), (76, "terror")]
T.e(0, "luz", pos=(-1, 6, 1.2), color="#ff4a2a", energia=700, frames=900, radio=1)
T.c(0, (0, 14.0, 4.8), (.2, 0, 4.5), 42, 0).c(50, (-.4, 12.2, 4.2), (-.3, 0, 4.6), 42, 3, "lin").c(122, (-.8, 9.0, 3.6), (-.7, 0, 4.9), 42, 6, "lin"); T.tiembla = [(56, 60, .05)]

# -------- k: "¡Era broma, abuela! ¡Era broma!"
T = Tramo("k", COCINA); p, g = pon(T, "pacu", "sob", x=1.0, y=2.0, yaw=26), pon(T, "grandma", "furious", x=-1.9, y=-.6, yaw=-10); RUEGA = pose(tp=2, hn=-16, la=(98, -10, 44), ra=(98, -10, 44), ll=(-84, 5), rl=(-84, 5))
p.k(0, SUSTO).k(8, RUEGA, "back")
for i, f in enumerate(range(12, 58, 4)): p.k(f, dict(RUEGA, **{"larm.swing": 98.0 + 14 * (-1) ** i, "rarm.swing": 98.0 + 14 * (-1) ** i, "torso.pitch": 4.0 + 6 * (i % 2)}), "io")
p.caras = [(0, "scream")]; charla(p, 4, 44, "scream", "sob", 5); HELD["k"]["pacu"] = [["lagrimas@Head", 10 / 24, 999]]; quieto(g, 0, 60, dict(JARRA, **{"head.turn": -26.0, "head.nod": -10.0})); g.caras = [(0, "furious"), (30, "smug")]
T.c(0, (.6, 15.0, 4.6), (0, 0, 4.0), 42, 0).c(56, (.2, 12.4, 4.2), (.1, 0, 3.8), 42, 0, "lin")

# -------- l: "Pero ya era tarde": la cocina tiembla
T = Tramo("l", COCINA); p, g = pon(T, "pacu", "terror", x=1.9, y=0, yaw=10), pon(T, "grandma", "smug", x=-1.9, y=0, yaw=-6); p.k(0, QUIETO).k(10, dict(SUSTO, **{"head.turn": 34.0}), "back").k(22, dict(SUSTO, **{"head.turn": -34.0}), "io").k(34, dict(SUSTO, **{"head.turn": 10.0}), "io"); quieto(g, 0, 44, JARRA); p.caras = [(0, "shock"), (14, "terror")]
T.e(4, "chispas", pos=(0, -4, 5), s=5.5, frames=38, n=40, seed=4); T.e(0, "luz", pos=(0, 2, 7), color="#a5c8ff", energia=350, frames=900, radio=1)
T.c(0, (.4, 16.5, 5.0), (0, 0, 4.8), 42, 0).c(40, (.1, 14.5, 5.0), (0, 0, 5.0), 42, 4, "lin"); T.tiembla = [(0, 80, .22)]

# -------- m: "La cocina desapareció"
T = Tramo("m", VACIA); p, g = pon(T, "pacu", "shock", x=1.9, y=0, yaw=10), pon(T, "grandma", "smug", x=-1.9, y=0, yaw=-6); obj(T, "plato_vacio", (0, 1.6, .05), 0, .9)
p.k(0, SUSTO).k(12, QUIETO, "io").k(20, dict(QUIETO, **{"head.turn": 46.0}), "io").k(30, dict(QUIETO, **{"head.nod": 24.0, "head.turn": -16.0}), "io").k(38, dict(QUIETO, **{"head.nod": 26.0, "head.turn": -16.0}), "io"); quieto(g, 0, 40, JARRA); p.caras = [(0, "shock"), (24, "blank")]
T.e(0, "corona", pos=(0, -4, 0), s=7, frames=9); T.e(0, "luz", pos=(0, 2, 7), color="#ffffff", energia=2600, frames=4, radio=1)
for x in (-7, 0, 7): T.polvo(1, (x, -7, 1))
T.c(0, (.1, 17.5, 5.4), (0, 0, 4.6), 42, 0).c(37, (0, 20.0, 5.6), (0, 0, 4.6), 42, 0, "lin"); T.tiembla = [(0, 6, .3)]

# -------- gente en la plaza
GENTE = (("mayor", 0, 5.2, 0), ("mia", 3.0, 3.6, 12), ("gary", -3.0, 3.6, -12), ("kai", 1.7, -.4, 6), ("dad", -1.8, -.4, -6), ("jax", 4.8, .2, 16), ("zoe", -4.8, .2, -16))
def gente(T, cara, extra=(), quien=None):
    for i, (n, x, y, w) in enumerate(GENTE):
        if quien is None or n in quien: a = pon(T, n, cara, extra, x=x, y=y, yaw=w); yield i, a
# -------- n: "Todo el pueblo se puso a llorar"
T = Tramo("n", PLAZA)
for i, a in gente(T, "sob", ("lagrimas@Head",)):
    for j, f in enumerate(range(0, 50, 5)): a.k(f, dict(LLORA, **{"torso.pitch": 8.0 + 6 * (-1) ** (i + j), "head.nod": -14.0 + 6 * (-1) ** (i + j)}), "io")
for x, y, s_ in ((0, 7.4, 1.6), (3.0, 5.6, 1.3), (-3.2, 5.6, 1.4)): obj(T, "charco", (x, y, .07), 0, s_)
T.c(0, (.6, 26.5, 7.4), (0, 2, 3.9), 42, 0).c(44, (-.3, 23.0, 6.4), (0, 2, 4.0), 42, 0, "lin")
# -------- o: "¡Hasta la araña!"
T = Tramo("o", PLAZA); obj(T, "arana_triste", (0, 4, 0), 0, 1.5, path=[[f / 24, 0, 4, 6 * math.sin(f * .3), .12 * abs(math.sin(f * .6))] for f in range(T.n)]); a = pon(T, "gary", "sob", ("lagrimas@Head",), x=-3.4, y=2.4, yaw=-20); a.k(0, dict(LLORA, **{"rarm.raise": 60.0})); quieto(a, 3, 40, dict(LLORA, **{"rarm.raise": 60.0}), 0, 6); obj(T, "charco", (0, 7.2, .07), 0, 2.2)
T.c(0, (.4, 26.0, 5.2), (-.2, 4, 4.0), 42, 0).c(33, (.1, 22.0, 4.8), (-.1, 4, 3.9), 42, 0, "lin")

# -------- p: "Así que pensé rápido, y grité la mejor broma de todas"
T = Tramo("p", PLAZA); p = pon(T, "pacu", "worried", x=0, y=7.6, yaw=0); PIENSA = pose(tp=6, hn=8, hl=10, la=(40, 4, 40), ra=(112, -8, 34), ll=(4, 7), rl=(-4, 7)); p.k(0, PIENSA)
for i, f in enumerate(range(5, 26, 5)): p.k(f, dict(PIENSA, **{"head.tilt": 10.0 * (-1) ** i, "rarm.swing": 112.0 + 6 * (-1) ** i}), "io")
p.k(32, pose(tp=-6, hn=-10, la=(10, 14), ra=(172, 8), ll=(6, 8), rl=(-6, 8)), "back", z=.5).k(37, pose(tp=-6, hn=-10, la=(10, 14), ra=(172, 8), ll=(6, 8), rl=(-6, 8)), "in", z=0).k(50, GRITA, "io"); habla(p, 54, 84, GRITA); p.caras = [(0, "worried"), (14, "sus"), (30, "joy"), (48, "smug")]; charla(p, 52, 80, "talk", "grin")
for i, a in gente(T, "sob", ("lagrimas@Head",), ("mia", "gary", "kai", "dad")): quieto(a, 0, 92, LLORA, i % 2, 5)
T.e(30, "chispas", pos=(0, 7.4, 7.6), s=1.6, frames=14, n=14, seed=3)
T.c(0, (.8, 20.5, 5.0), (0, 5, 4.6), 42, 0).c(28, (.4, 19.0, 4.8), (0, 5, 4.7), 42, 0, "lin").c(34, (0, 21.0, 4.8), (0, 5, 5.2), 42, -3, "out").c(83, (-.2, 18.4, 4.6), (0, 5, 5.0), 42, 2, "lin")

# -------- q: "¡Hoy es el cumpleaños de todos!" (gorritos en el cuadro 30)
T = Tramo("q", PLAZA); p = pon(T, "pacu", "scream", x=0, y=8.4, yaw=0); p.k(0, GRITA).k(5, FESTEJA, "back"); quieto(p, 8, 28, FESTEJA, 0, 5); p.k(32, FESTEJA, "back", z=.9).k(38, FESTEJA, "in", z=0); quieto(p, 41, 54, FESTEJA, 0, 5); p.caras = [(0, "scream"), (30, "joy")]; HELD["q"]["pacu"] = [["gorrito@Head", 30 / 24, 999]]
for i, a in gente(T, "sob", (), ("mia", "gary", "kai", "dad", "jax", "zoe")):
    HELD["q"][a.avatar] = [["lagrimas@Head", 0, 28 / 24], [("gorrito", "gorrito_color")[i % 2] + "@Head", 30 / 24, 999]]; quieto(a, 0, 26, LLORA, i % 2, 4); a.k(30, SUSTO, "back", z=.6).k(35, FESTEJA, "io", z=0); quieto(a, 38, 54, FESTEJA, i % 2, 6); a.caras = [(0, "sob"), (28, "shock"), (36, "joy")]
for x, y in ((0, 8), (3, 3.6), (-3, 3.6)): T.e(29, "chispas", pos=(x, y, 6.6), s=1.6, frames=14, n=9, seed=int(x) + 9)
obj(T, "confeti", (0, 4, 0), vis=[[0, False], [30 / 24, True]])
T.c(0, (0, 24.5, 4.8), (0, 5, 5.2), 42, 0).c(6, (0, 22.0, 4.4), (0, 5, 5.4), 42, 3, "out").c(28, (0, 23.5, 4.8), (0, 5, 5.2), 42, 0, "lin").c(49, (0, 27.0, 6.2), (0, 3, 5.0), 42, 0, "io"); T.tiembla = [(3, 14, .16), (30, 6, .2)]

# -------- r: "Y empezaron a llover tortas"
T = Tramo("r", PLAZA); R = random.Random(12)
obj(T, "confeti", (0, 4, 0))
for i, a in gente(T, "joy"):
    HELD["r"][a.avatar] = [[("gorrito", "gorrito_color")[i % 2] + "@Head", 0, 999]]
    for j, f in enumerate(range(0, 52, 5)): a.k(f, dict(FESTEJA, **{"larm.raise": 142.0 - 24 * ((i + j) % 2), "rarm.raise": 142.0 - 24 * ((i + j + 1) % 2), "head.nod": -20.0}), "io", z=.6 * ((i + j) % 2))
    a.caras = [(0, ("joy", "love", "grin")[i % 3])]
obj(T, "arana_gorrito", (0, -6.5, 0), 0, 1.7, path=[[f / 24, 0, -6.5, 8 * math.sin(f * .4), .8 * abs(math.sin(f * .33))] for f in range(T.n)])
for i in range(26):
    x, y = R.uniform(-6.5, 6.5), R.choice((R.uniform(6.6, 10.5), R.uniform(-4, 2))); f0 = R.uniform(-14, 34); e_ = R.uniform(.55, .85)
    if y > 6 and abs(x) < 1.4: x += 2.4 * (1 if x > 0 else -1)
    P = []
    for f in range(T.n): u = max(0, (f - f0) / 14); z = max(.06, 15 * (1 - u * u)) if u < 1 else .06 + .5 * abs(math.sin((u - 1) * 5)) * math.exp(-(u - 1) * 3); P.append([f / 24, x, y, 20 * i, z, 0, e_])
    obj(T, ("torta", "torta_fresa")[i % 2], P[0][1:3] + [P[0][4]], scale=e_, path=P)
T.c(0, (.4, 25.5, 4.2), (0, 2, 6.4), 42, 0).c(45, (-.3, 23.0, 5.0), (0, 2, 4.8), 42, 0, "io")

# -------- s: "Y a vos, que estás mirando esto"
T = Tramo("s", PLAZA); p = pon(T, "pacu", "smug", ("gorrito@Head",), x=0, y=6, yaw=0); APUNTA = pose(tp=14, hn=-4, la=(8, 14), ra=(64, 22, 14), ll=(14, 7), rl=(-10, 7)); p.k(0, QUIETO).k(6, APUNTA, "back"); habla(p, 10, 50, APUNTA, .8); p.caras = [(0, "smug")]; charla(p, 2, 38, "talk", "smug")
for x, y in ((3.4, 2), (-3.2, 1.4), (-5.2, 4)): obj(T, "torta_fresa" if x < -4 or x > 0 else "torta", (x, y, .06), 0, .9)
obj(T, "confeti", (0, 4, 0))
T.c(0, (.4, 19.6, 4.8), (0, 6, 4.9), 40, 0).c(47, (.1, 15.2, 4.7), (0, 6, 5.1), 40, 0, "lin")

# -------- t: "tenés algo atrás": la que tiene algo atrás es Pacu
T = Tramo("t", PLAZA); p = pon(T, "pacu", "evil", ("gorrito@Head",), x=0, y=6, yaw=0); SUSURRA = pose(tp=18, hn=-6, la=(108, 6, 60), ra=(20, 14), ll=(12, 7), rl=(-10, 7)); p.k(0, dict(SUSURRA, **{"larm.swing": 40.0})).k(5, SUSURRA, "back"); habla(p, 8, 36, SUSURRA, .6); p.caras = [(0, "smug"), (12, "evil")]
crece(T, "arana_gorrito", ((0, 0, .4, -7, 1.7, "io"), (5, 0, .4, -7, 1.7, "io"), (24, 0, .4, 2.9, 1.7, "io"), (31, 0, .6, 3.1, 1.7, "io")))
T.c(0, (.2, 15.6, 4.4), (0, 6, 5.0), 42, 0).c(31, (.1, 14.6, 4.3), (0, 6, 5.4), 42, 4, "lin"); T.look = None

# -------- u: "¡Que la inocencia te valga!" (se ríe; la araña lo abraza)
T = Tramo("u", PLAZA); p = pon(T, "pacu", "joy", ("gorrito@Head",), x=0, y=6, yaw=0); rie(p, 0, 26); p.k(28, FESTEJA, "back"); quieto(p, 32, 44, FESTEJA, 0, 5); p.k(48, dict(QUIETO, **{"head.turn": 38.0}), "io").k(55, dict(SUSTO, **{"torso.pitch": -6.0}), "back", z=.6).k(60, SUSTO, "in", z=0).k(66, SUSTO); p.caras = [(0, "joy"), (28, "grin"), (46, "sus"), (54, "scream")]
obj(T, "arana_gorrito", (0, .6, 3), 0, 1.7, path=[[f / 24, 0, .2 + .9 * min(1, f / 50), 5 * math.sin(f * .3), 4.0 + .25 * math.sin(f * .5)] for f in range(T.n)])
for i in range(8): x = (-1) ** i * (2.6 + .5 * i); obj(T, ("torta", "torta_fresa")[i // 2 % 2], (x, 3 + i % 3, .06), 0, .8)
obj(T, "confeti", (0, 4, 0))
T.e(28, "chispas", pos=(0, 6, 7), s=3, frames=16, n=18, seed=2)
T.c(0, (.1, 18.5, 4.4), (0, 5, 5.4), 42, 0).c(46, (0, 21.0, 4.8), (0, 5, 5.4), 42, 0, "io").c(65, (0, 17.5, 4.6), (0, 5, 5.4), 42, 4, "in"); T.tiembla = [(54, 8, .25)]

# -------- v: cartel final "¡FELIZ DÍA DE LOS INOCENTES!" (todo el pueblo saluda; las letras las pone armar_inocentes.py)
T = Tramo("v", PLAZA); SALUDA = pose(tp=-4, hn=-8, la=(8, 14), ra=(20, 128), ll=(6, 8), rl=(-6, 8))
p = pon(T, "pacu", "joy", ("gorrito@Head",), x=0, y=6.4, yaw=0); p.caras = [(0, "joy"), (24, "grin"), (40, "joy")]
for j, f in enumerate(range(0, 60, 5)): p.k(f, dict(SALUDA, **{"rarm.raise": 146.0 - 34 * (j % 2), "head.tilt": 5.0 * (-1) ** (j // 2)}), "io", z=.35 * (j % 2))
for i, a in gente(T, "joy"):
    HELD["v"][a.avatar] = [[("gorrito", "gorrito_color")[i % 2] + "@Head", 0, 999]]
    for j, f in enumerate(range(0, 60, 6)): a.k(f, dict(FESTEJA, **{"larm.raise": 142.0 - 28 * ((i + j) % 2), "rarm.raise": 142.0 - 28 * ((i + j + 1) % 2), "head.nod": -12.0}), "io", z=.6 * ((i + j) % 2))
    a.caras = [(0, ("joy", "love", "grin")[i % 3])]
obj(T, "arana_gorrito", (0, -5, 3), 0, 1.7, path=[[f / 24, 0, -5, 6 * math.sin(f * .35), 3.4 + .5 * abs(math.sin(f * .33))] for f in range(T.n)])
salta(T, "profe_gallina", 3.7, 6.2, 12, .8, .8, .42)
for x, y, q in ((-3.4, 6.6, "torta"), (-4.6, 4.6, "torta_fresa"), (4.9, 4.4, "torta_fresa")): obj(T, q, (x, y, .06), 0, .85)
obj(T, "confeti", (0, 4, 0))
T.e(2, "chispas", pos=(-4, 3, 9), s=2.6, frames=14, n=14, seed=4); T.e(20, "chispas", pos=(4, 3, 9.5), s=2.6, frames=14, n=14, seed=7)
T.c(0, (0, 24.0, 5.0), (0, 3, 6.6), 42, 0).c(8, (0, 27.5, 5.2), (0, 3, 6.9), 42, 0, "out").c(53, (0, 26.0, 5.1), (0, 3, 6.8), 42, 0, "lin")

if __name__ == "__main__":
    for k, T in E.items():
        os.makedirs(os.path.join(SALIDA, k, "f"), exist_ok=True); d = T.json("ino_" + k); d["held"] = {a: q for a, q in HELD[k].items() if q}
        json.dump(d, open(os.path.join(SALIDA, k, "bake.json"), "w"))
    print({k: T.n for k, T in E.items()}, sum(T.n for T in E.values()))
