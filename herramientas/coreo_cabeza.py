"""Short "En este pueblo, si decís que no, te crece la cabeza", por tramos (mismo sistema que coreo_pelea.py).
Uso (desde town-story-engine): python3 ../herramientas/coreo_cabeza.py <carpeta>. Cámara del lado +y; yaw 0 mira a cámara."""
import json, math, os, sys
SALIDA = sys.argv[1]
from coreo_pelea import Tr as _Tr, Tramo as _Tramo, pose, EASE

CALLE, CASA, PLAZA, PARQUE = "calle_rosa", "cena_navidad", "plaza_pueblo", "parque_pueblo"


class Tr(_Tr):
    """Además: inf = [(cuadro, tamaño de la cabeza), ...]; cada crecida dura 7 cuadros y rebota."""
    inf = ((0, 1.0),)

    def cuadro(self, f, *a):
        st, s = super().cuadro(f, *a), self.inf[0][1]
        for (f0, x), (_, ant) in zip(self.inf[1:], self.inf):
            if f >= f0:
                u = min(1, (f - f0) / 7); s = ant + (x - ant) * (EASE["back"](u) if u < 1 else 1 + 0.05 * math.exp(-(f - f0 - 7) / 5) * math.sin((f - f0 - 7) * 1.1))
        st["escala"] = {"Head": round(s, 4)}
        return st


YAW_AUTO = 0
E, HELD = {}, {}
def Tramo(k, n, fondo): T = E[k] = _Tramo(n, fondo); return T
def pon(T, n, *a, **k): T.act[n] = Tr(n, **k); T.act[n].caras = [(0, "neutral")]; return T.act[n]
def habla(a, f0, f1, base, amp=1.0):                                     # cabeceo y manos mientras habla
    for i, f in enumerate(range(f0, f1, 6)): a.k(f, dict(base, **{"head.nod": base["head.nod"] + amp * (5 if i % 2 else -4), "head.tilt": base["head.tilt"] + amp * (3 if i % 4 < 2 else -3)}), "io")
QUIETO = pose(tp=0, la=(6, 10), ra=(6, 10), ll=(3, 6), rl=(-3, 6))
PIDE = pose(tp=8, hn=-4, la=(64, 30), ra=(70, 30), ll=(8, 7), rl=(-8, 7))
PULGAR = pose(tp=-4, hn=-6, la=(12, 14), ra=(92, 14, 40), ll=(6, 9), rl=(-6, 9))
NEGAR = pose(tp=-4, hn=-4, la=(70, 34), ra=(70, 34), ll=(6, 8), rl=(-6, 8))
SUSTO = pose(tp=-14, hn=-20, la=(60, 60, 20), ra=(60, 60, 20), ll=(16, 8), rl=(-12, 10))
TAPA = pose(tp=16, hn=10, la=(44, -8, 40), ra=(44, -8, 40), ll=(4, 1), rl=(-4, 1))
SENT = pose(tp=6, hn=4, la=(48, 10, 14), ra=(48, 10, 14))

# -------- a: "En este pueblo, si decís que no... te crece la cabeza"
T = Tramo("a", 92, CALLE)
m, d = pon(T, "mia", x=2.7, y=4.4, yaw=52), pon(T, "dad", x=-1.5, y=3.6, yaw=-22)
m.k(0, PIDE); habla(m, 4, 40, PIDE); m.k(46, QUIETO, "io").k(60, QUIETO).k(68, SUSTO, "back", x=3.3).k(91, SUSTO); m.caras = [(0, "happy"), (44, "neutral"), (62, "shock")]
d.k(0, QUIETO).k(24, QUIETO)
for i, f in enumerate(range(30, 56, 5)): d.k(f, dict(NEGAR, **{"head.turn": 26.0 * (-1) ** i}), "io")
d.k(62, dict(NEGAR, **{"head.nod": 6.0}), "io").k(70, pose(tp=-10, hn=-4, la=(150, 40), ra=(150, 40), ll=(12, 14), rl=(-10, 14)), "back").k(80, pose(tp=8, hn=4, la=(140, 46), ra=(140, 46), ll=(6, 14), rl=(-14, 14)), "io").k(91, pose(tp=-6, hn=0, la=(146, 44), ra=(146, 44), ll=(12, 14), rl=(-8, 14)), "io")
d.caras = [(0, "neutral"), (28, "smug"), (60, "shock"), (74, "scream")]; d.inf = ((0, 1), (60, 1.7), (68, 2.6), (76, 3.7))
T.c(0, (1.4, 26.5, 5.4), (0.6, 0, 4.2), 40, 0).c(56, (0.8, 23.5, 5.2), (0.5, 0, 4.6), 40, 0, "lin").c(70, (0.4, 27, 6.0), (0.2, 0, 6.8), 42, -2, "out").c(91, (0.3, 26, 6.0), (0.1, 0, 7.0), 42, 0, "lin"); T.tiembla = [(60, 26, 0.12)]

# -------- b: "Soy Pacu, y yo digo que sí a todo"
T = Tramo("b", 68, CALLE)
p = pon(T, "pacu", x=0, y=6, yaw=0); p.caras = [(0, "grin"), (40, "joy")]
p.k(0, QUIETO).k(7, dict(PULGAR), "back").k(18, PULGAR); habla(p, 22, 36, PULGAR, 0.7)
for i, f in enumerate(range(38, 66, 5)): p.k(f, pose(tp=-4, hn=-14 if i % 2 else 12, la=(120, 26), ra=(120, 26), ll=(6, 9), rl=(-6, 9)), "io", z=0.45 * (i % 2))
T.c(0, (1.0, 17.5, 4.6), (0, 6, 4.0), 40, 2).c(67, (-0.5, 15.2, 4.5), (0, 6, 4.2), 40, -2, "lin")

# -------- c: tres favores, tres "sí"
T = Tramo("c", 132, CALLE)
g, p = pon(T, "gary", x=-1.95, y=6, yaw=-42), pon(T, "pacu", x=1.95, y=6, yaw=42)
g.k(0, PIDE); habla(g, 2, 24, PIDE); g.k(30, QUIETO, "io").k(42, PIDE, "back"); habla(g, 44, 62, PIDE); g.k(68, QUIETO, "io").k(80, PIDE, "back"); habla(g, 82, 104, PIDE); g.k(110, QUIETO, "io").k(131, QUIETO)
g.caras = [(0, "happy"), (28, "grin"), (42, "happy"), (66, "grin"), (80, "sus"), (108, "evil")]
p.k(0, QUIETO).k(27, QUIETO).k(32, PULGAR, "back").k(40, QUIETO, "io").k(65, QUIETO).k(70, PULGAR, "back", z=0.4).k(78, QUIETO, "io", z=0).k(96, dict(QUIETO, **{"head.nod": 10.0}), "io").k(108, dict(QUIETO, **{"head.nod": 26.0, "torso.pitch": 12.0}), "io").k(131, dict(QUIETO, **{"head.nod": 28.0, "torso.pitch": 14.0}))
p.caras = [(0, "neutral"), (27, "joy"), (42, "neutral"), (65, "joy"), (80, "shock"), (106, "sad")]
T.c(0, (-0.6, 27, 5.2), (0, 5, 4.2), 38, 0).c(41, (-0.3, 26, 5.1), (0, 5, 4.2), 38, 0, "lin").c(42, (-0.6, 24.2, 5.0), (0, 5, 4.3), 38, 2, corte=True).c(79, (-0.3, 23.4, 4.9), (0, 5, 4.3), 38, 2, "lin").c(80, (-0.8, 22.6, 4.9), (0, 5, 4.4), 38, -3, corte=True).c(131, (0.4, 21.0, 4.8), (0.3, 5, 4.4), 38, -3, "lin")

# -------- d: "Por eso ando en calzones"
T = Tramo("d", 40, CALLE)
p = pon(T, "pacu", x=0, y=6, yaw=0); p.caras = [(0, "sad"), (24, "blushing")]
p.k(0, TAPA); habla(p, 3, 22, TAPA, 0.6); p.k(28, dict(TAPA, **{"head.turn": 24.0}), "io").k(39, dict(TAPA, **{"head.turn": -20.0}), "io")
T.props.append(dict(kind="lib", prop="car", pos=[-9, -1.5, 0.1], yaw=YAW_AUTO, scale=1.0, path=[[0, -9, -1.5, YAW_AUTO], [1.65, 11, -1.5, YAW_AUTO]]))
T.c(0, (0.3, 13.5, 3.2), (0, 6, 2.6), 40, 0).c(16, (0.0, 17.5, 4.2), (0, 6, 3.6), 40, 0, "back").c(39, (0, 18.2, 4.2), (0, 6, 3.6), 40, 0, "lin")

# -------- e: el alcalde y la puerta
T = Tramo("e", 66, CALLE)
a = pon(T, "mayor", x=0.0, y=1.0, yaw=0); a.inf = ((0, 3.4),); a.caras = [(0, "neutral"), (34, "sad")]
a.k(0, QUIETO); habla(a, 4, 60, QUIETO, 1.6); a.k(65, QUIETO, "io")
T.c(0, (0.6, 12, 3.6), (0, 0, 3.4), 40, 0).c(9, (0.5, 12, 3.6), (0, 0, 3.4), 40, 0).c(26, (0, 24, 6), (0, 0, 7.0), 42, 0, "io").c(65, (-0.5, 22.5, 6), (0, 0, 7.2), 42, 0, "lin")
T = Tramo("f", 78, CALLE)
a = pon(T, "mayor", x=0.0, y=0.0, yaw=180); a.inf = ((0, 3.4),); a.caras = [(0, "furious")]
q = lambda i: pose(tp=16, la=(40 * i, 14), ra=(-40 * i, 14), ll=(-40 * i, 6), rl=(40 * i, 6))
a.k(0, q(1)).k(5, q(-1), "lin", y=-3.6).k(10, q(1), "lin", y=-7.2).k(14, q(-1), "lin", y=-12.6).k(17, SUSTO, "out", y=-11.2).k(23, QUIETO, "io", y=-8.4).k(28, q(1), "io").k(33, q(-1), "in", y=-12.6).k(36, SUSTO, "out", y=-10.8).k(44, QUIETO, "io", y=-7.6).k(48, QUIETO, "io", yaw=180)
T.c(0, (7.5, 19, 7.0), (0, -9, 6.8), 44, 0).c(77, (6.0, 17, 6.8), (0, -9, 6.8), 44, 0, "lin"); T.tiembla = [(14, 7, 0.35), (33, 7, 0.4)]
a.k(56, pose(tp=0, la=(10, 24), ra=(10, 24), ll=(6, 10), rl=(-6, 10)), "io", yaw=20, y=-6.8).k(77, pose(tp=0, hn=16, la=(10, 24), ra=(10, 24), ll=(6, 10), rl=(-6, 10)), "io"); a.caras = [(0, "furious"), (48, "sad"), (64, "sleep")]

# -------- g: la mesa de la abuela, catorce platos
T = Tramo("g", 96, CASA)
p, b = pon(T, "pacu", x=0, y=-9.3, yaw=0), pon(T, "grandma", x=-3.9, y=-9.3, yaw=0)
p.k(0, SENT); habla(p, 4, 46, SENT, 0.7); p.k(56, pose(tp=-10, hn=-14, la=(30, 24), ra=(30, 24)), "io").k(95, pose(tp=-14, hn=-20, ht=6, la=(24, 26), ra=(24, 26)), "io"); p.caras = [(0, "happy"), (52, "dizzy")]
b.k(0, dict(SENT, **{"head.turn": 34.0})); habla(b, 10, 90, dict(SENT, **{"head.turn": 34.0}), 0.8); b.caras = [(0, "happy"), (50, "joy")]
PLATOS = []
for i in range(6):
    for j, x in enumerate((1.9, 3.4)[: 2 if i < 4 else 1]): PLATOS.append(dict(kind="lib", prop="plate_stack", pos=[x + 0.08 * (i % 2), -5.4 - 0.6 * j, 3.1 + 0.5 * i], yaw=20 * i, scale=1.0))
T.c(0, (-0.6, 10.5, 7.4), (-1.3, -9, 5.4), 44, 0).c(48, (-0.6, 8.6, 7.2), (-1.2, -9, 5.3), 44, 0, "lin").c(60, (1.0, 6.0, 6.6), (1.0, -9, 5.0), 44, 3, "io").c(95, (1.0, 5.2, 6.5), (1.0, -9, 5.0), 44, 3, "lin")

# -------- h: "¿Querés un poquito más?"   i: "Abuela... no."   j: "¿No te gustó?"   k: "¡No, no, no! Digo... no"  y sale volando
OFRECE = pose(tp=0, hn=-12, la=(84, 10, 20), ra=(98, 6, 16)); L2 = dict(OFRECE)
T = Tramo("h", 32, CASA); HELD["h"] = {"grandma": [["tray", 0, 99]]}
b = pon(T, "grandma", x=-4.6, y=-9.3, yaw=22); b.k(0, SENT).k(7, OFRECE, "back"); habla(b, 10, 31, OFRECE, 0.8); b.caras = [(0, "joy"), (14, "happy")]
T.c(0, (-2.4, 2.4, 5.2), (-4.5, -9, 5.0), 42, 2).c(31, (-2.6, 1.2, 5.1), (-4.5, -9, 5.0), 42, 2, "lin")
T = Tramo("i", 48, CASA)
p = pon(T, "pacu", x=0, y=-9.3, yaw=0); p.k(0, SENT).k(8, dict(SENT, **{"head.turn": -28.0}), "io").k(18, dict(SENT, **{"head.turn": 20.0}), "io").k(24, dict(SENT, **{"head.turn": 0.0}), "io").k(29, dict(NEGAR, **{"head.nod": 4.0}), "back").k(47, NEGAR)
p.caras = [(0, "worried"), (24, "worried"), (31, "shock")]; p.inf = ((0, 1), (31, 1.75))
T.c(0, (0.4, 3.2, 5.8), (0, -9, 4.9), 42, 0).c(28, (0.2, 1.6, 5.7), (0, -9, 5.0), 42, 0, "lin").c(36, (0.1, 4.0, 5.9), (0, -9, 5.4), 42, -3, "back").c(47, (0.1, 3.9, 5.9), (0, -9, 5.4), 42, -3, "lin")
T = Tramo("j", 26, CASA); HELD["j"] = HELD["h"]
b = pon(T, "grandma", x=-4.6, y=-9.3, yaw=22); b.k(0, OFRECE).k(8, pose(tp=2, hn=-6, hl=10, la=(70, 10, 20), ra=(84, 6, 16)), "io").k(25, pose(tp=3, hn=-4, hl=14, la=(64, 10, 20), ra=(80, 6, 16)), "io"); b.caras = [(0, "worried"), (6, "teary")]
T.c(0, (-2.8, 0.4, 5.0), (-4.6, -9, 5.0), 40, 0).c(25, (-3.0, -1.0, 4.9), (-4.6, -9, 5.1), 40, 0, "lin")
T = Tramo("k", 80, CASA)
p, b = pon(T, "pacu", x=0, y=-9.3, yaw=0), pon(T, "grandma", x=-5.2, y=-9.3, yaw=0)
p.inf = ((0, 1.75), (2, 2.15), (8, 2.6), (14, 3.1), (30, 4.1)); p.k(0, NEGAR)
for i, f in enumerate(range(3, 27, 4)): p.k(f, dict(NEGAR, **{"head.turn": 15.0 * (-1) ** i}), "io")
p.k(34, dict(SUSTO, **{"head.turn": 0.0, "head.nod": 0.0}), "back").k(46, dict(SUSTO, **{"head.nod": 0.0}), z=0.0).k(66, pose(la=(150, 30), ra=(150, 30), ll=(20, 12), rl=(-20, 12)), "in", z=9.0).k(79, pose(la=(160, 20), ra=(160, 20), ll=(-20, 12), rl=(20, 12)), "lin", z=20.0)
p.caras = [(0, "scream"), (22, "worried"), (31, "terror"), (44, "scream")]
b.k(0, dict(SENT, **{"head.turn": 30.0})).k(28, dict(SENT, **{"head.turn": 30.0})).k(36, dict(SUSTO, **{"head.turn": 20.0}), "back").k(60, dict(SUSTO, **{"head.turn": 10.0, "head.nod": -34.0}), "io").k(79, dict(SUSTO, **{"head.turn": 10.0, "head.nod": -38.0})); b.caras = [(0, "teary"), (31, "shock")]
T.c(0, (0.2, 6.5, 6.0), (0, -9, 5.8), 46, 0).c(24, (0.2, 8.0, 6.1), (0, -9, 6.4), 46, 0, "lin").c(34, (0, 11, 6.2), (-0.4, -9, 7.0), 48, -3, "back").c(79, (0, 11.5, 6.0), (-0.6, -9, 7.2), 48, 0, "lin"); T.tiembla = [(2, 20, 0.07), (30, 14, 0.22), (44, 34, 0.10)]

# -------- l: rompe el techo (afuera)   m: "Salí volando como un globo"
CC, H = (0, -20), 11
T = Tramo("l", 30, PARQUE)
p = pon(T, "pacu", x=0, y=-20, z=2, yaw=0, g=0); p.inf = ((0, 4.1),); p.caras = [(0, "scream")]; p.no = [(0, 4)]
FLOTA = lambda i: pose(tp=4, hn=-2, la=(24 + 14 * i, 34), ra=(24 - 14 * i, 34), ll=(16 * i, 8), rl=(-16 * i, 8))
p.k(0, FLOTA(1)).k(4, FLOTA(1), z=6.0).k(29, FLOTA(-1), "lin", z=34.0)
T.e(0, "rompe", pos=(CC[0], CC[1], 0), w=17, d=13, h=H, cols=("#f2dd8c", "#b8433a"), frames=31, linda=1, seed=3, g=34, demora=2, golpes=[(5, (0, -20, H + 2), 7.5, 17, (0, 4, 13))])
T.c(0, (4, 24, 5.0), (0, -20, 12.0), 50, 3).c(6, (4, 24, 5.0), (0, -20, 12.5), 50, 3).c(29, (3, 26, 4.0), (0, -20, 21.0), 54, 0, "io"); T.tiembla = [(5, 16, 0.6)]
T.polvo(5, [0, -19, H + 3])
Z = 30
T = Tramo("m", 56, PLAZA)
p = pon(T, "pacu", x=0, y=2, z=Z - 7, yaw=0, g=0); p.inf = ((0, 4.1),); p.caras = [(0, "terror"), (26, "dizzy"), (42, "blushing")]
for i, f in enumerate(range(0, 56, 11)): p.k(f, FLOTA(1 - 2 * (i % 2)), "io", z=Z - 7 + 7 * EASE["out"](f / 55), yaw=10 * (-1) ** i)
T.c(0, (3, 27, Z + 9), (0, 0, Z + 0.5), 48, 5).c(55, (-3, 25, Z + 10), (0, 0, Z + 2.2), 48, -4, "lin")

# -------- n: "Y allá arriba... no estaba solo"   o: "Estaban todos los que le dijeron que no a mi abuela"
def flotante(T, n, x, y, z, yaw=0, s=3.4, cara="happy", fase=0, saluda=False):
    a = pon(T, n, x=x, y=y, z=z, yaw=yaw, g=0); a.inf = ((0, s),); a.caras = [(0, cara)]
    for i, f in enumerate(range(0, T.n + 12, 12)):
        q = FLOTA(1 - 2 * (i % 2))
        if saluda: q = dict(q, **{"rarm.swing": 150.0, "rarm.raise": 20.0 + 24 * (i % 2)})
        a.k(f, q, "io", z=z + 0.5 * math.sin(f * 0.13 + fase), yaw=yaw + 5 * math.sin(f * 0.1 + fase))
    return a
T = Tramo("n", 60, PLAZA)
p = flotante(T, "pacu", 0, 4, Z, 0, 4.1, "blushing")
p.keys = [(f, dict(q, **{"root.yaw": 0.0 if f < 24 else -34.0 if f < 48 else 24.0}), e) for f, q, e in p.keys]; p.caras = [(0, "neutral"), (22, "sus"), (44, "shock")]
T.c(0, (0, 25, Z + 4), (0, 0, Z + 2.6), 44, 0).c(59, (0, 22, Z + 3.6), (0, 0, Z + 2.8), 44, 0, "lin")
GENTE = [("mia", 9.5, -6, 1.5, "happy"), ("dad", -9.5, -5, 3.0, "sleep"), ("mayor", 7.6, -18, 10, "smug"), ("mom", -8.5, -17, 12, "neutral"), ("kai", 0.4, -24, 17, "joy"), ("holly", 17.5, -20, 3.5, "worried"), ("gary", -18, -20, 4.5, "happy"), ("teacher", 16, -30, 17, "happy"), ("ben", -15, -30, 20, "neutral")]
T = Tramo("o", 82, PLAZA)
p = flotante(T, "pacu", 0, 4, Z - 1.5, 180, 4.1, "shock")
for i, (n, x, y, z, c) in enumerate(GENTE): flotante(T, n, x, y, Z + z - 5, 0, 3.6, c, i * 1.3, i % 2 == 0)
T.c(0, (1.5, 19, Z + 2.5), (0, 0, Z + 2.5), 50, 0).c(12, (1.5, 20, Z + 2.6), (0, 0, Z + 2.8), 50, 0).c(48, (0.5, 38, Z + 5), (0, -10, Z + 5.5), 52, 0, "io").c(81, (-1, 40, Z + 5), (0, -10, Z + 6.0), 52, 0, "lin")

# -------- p: "¿Y vos, le dirías que no a tu abuela? Comentá sí o no."   q: "Pero cuidado con lo que ponés" (y sube la abuela con otro plato)
T = Tramo("p", 78, PLAZA)
p = flotante(T, "pacu", 0, 6, Z, 0, 3.0, "neutral"); p.caras = [(0, "sus"), (44, "grin")]
SEN = {"rarm.swing": 92.0, "rarm.raise": 6.0, "rarm.twist": 14.0}
p.keys = [(f, dict(q, **(SEN if f < 44 else {})), e) for f, q, e in p.keys]
flotante(T, "mia", 7.2, -15, Z + 5, -14, 3.4, "happy", 1); flotante(T, "dad", -7.6, -16, Z + 8, 14, 3.4, "neutral", 2, True)
T.c(0, (0.8, 25, Z + 3.4), (0, 2, Z + 2.2), 44, 2).c(77, (-0.6, 22.5, Z + 3.2), (0, 2, Z + 2.4), 44, -2, "lin")
T = Tramo("q", 72, PLAZA); HELD["q"] = {"grandma": [["tray", 0, 99]]}
p = flotante(T, "pacu", 2.5, 5, Z, 0, 3.0, "sus"); p.caras = [(0, "sus"), (46, "shock"), (54, "scream")]
p.keys = [(f, dict(q, **(dict(SUSTO, **{k: v for k, v in q.items() if k.startswith("root") or k == "g"}, **{"head.turn": -16.0, "head.nod": 0.0}) if f >= 48 else {})), e) for f, q, e in p.keys]
b = pon(T, "grandma", x=-3.6, y=5.5, z=Z - 14, yaw=24, g=0); G = dict(OFRECE, **{"rarm.swing": 66.0, "larm.swing": 58.0, "head.nod": -6.0, "lleg.swing": 14.0, "rleg.swing": -10.0})
b.k(0, G).k(26, G, z=Z - 14).k(44, G, "out", z=Z + 0.6).k(56, G, "io", z=Z + 0.2).k(71, G, "io", z=Z + 0.6); b.caras = [(0, "joy")]
GL = lambda f: b.en(f)["root.z"] - 1.0
T.props.append(dict(kind="lib", prop="globos_abuela", pos=[-3.6, 4.4, GL(0)], yaw=0, scale=0.8, path=[[f / 24, -3.6, 4.4, 0, GL(f)] for f in range(0, 72, 3)]))
T.c(0, (1.2, 26, Z + 3.4), (1.6, 2, Z + 2.4), 44, 0).c(24, (0.9, 25.5, Z + 3.4), (1.4, 2, Z + 2.4), 44, 0, "lin").c(42, (0, 31, Z + 3.6), (-0.2, 2, Z + 3.4), 46, 0, "io").c(71, (0, 30, Z + 3.6), (-0.2, 2, Z + 3.6), 46, 0, "lin"); T.tiembla = [(48, 8, 0.2)]

for k in "gik": E[k].props += PLATOS

if __name__ == "__main__":
    for k, T in E.items():
        os.makedirs(os.path.join(SALIDA, k, "f"), exist_ok=True); d = T.json("cab_" + k); d["held"] = HELD.get(k, {})
        json.dump(d, open(os.path.join(SALIDA, k, "bake.json"), "w"))
    print({k: T.n for k, T in E.items()}, sum(T.n for T in E.values()))
