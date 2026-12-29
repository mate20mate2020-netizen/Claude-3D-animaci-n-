"""Short "En este pueblo, el 29 comemos ñoquis" (Cien hermanitos), por tramos.
Uso (desde town-story-engine): python3 ../herramientas/coreo_noquis.py <carpeta>. Cámara del lado +y; +x es la izquierda de la pantalla."""
from coreo_base import *

SALIDA = sys.argv[1]
arranca(dict(a=0, b=2.87, c=4.70, d=6.85, e=8.72, f=10.03, g=11.87, h=13.10, i=15.25, j=16.96, k=18.57, l=19.78, m=21.95, n=25.5, o=28.12, p=29.86, q=31.46, r=32.95, s=35.8, t=38.57, u=39.68, v=41.38, w=42.75,
             x=47.0, y=48.03, z=49.25, A=52.6, B=53.66, C=55.5, D=58.35, E=59.55, F=61.4, G=63.36, H=64.12, fin=66.9))
DIA, NOCHE, AULA = "living_grande", "living_grande_noche", "classroom"; BRO = "hermanito_mini"; IND = dict(exposure=.12)
MS = .82; MESA_Z = 2.94 * MS
def mesa(T, x=0, y=4.4, s=MS, plato="plato_noquis", ps=1.0, **k): obj(T, "mesa_mantel", (x, y, 0), 0, s); plato and obj(T, plato, (x, y, 2.94 * s), 0, ps, **k)
def bro(T, cara="happy", alias="bro", lleva=(), **p): return pon(T, BRO, cara, lleva, alias, **p)
def sube(T, f0, f1, y0, y1, z0, z1, x=0, s=1.0, k="io"): return [[f / 24, x, y0 + (y1 - y0) * EASE[k](min(1, max(0, (f - f0) / (f1 - f0)))), 0, z0 + (z1 - z0) * EASE[k](min(1, max(0, (f - f0) / (f1 - f0)))), 0, s] for f in range(T.n)]
AMBAS = pose(tp=10, hn=8, la=(78, -4, 8), ra=(78, -4, 8), ll=(3, 6), rl=(-3, 6)); SENALA = pose(tp=8, hn=6, la=(10, 14), ra=(80, 2, 8), ll=(4, 8), rl=(-6, 8)); GRITA = pose(tp=12, hn=-12, la=(30, 60, 10), ra=(30, 60, 10), ll=(8, 9), rl=(-8, 9)); PIENSO = pose(tp=6, hn=8, hl=10, la=(30, 0, 40), ra=(118, -6, 34), ll=(3, 6), rl=(-3, 6)); AGARRA = pose(tp=-4, hn=-8, la=(16, 152), ra=(16, 152), ll=(6, 8), rl=(-6, 8))
COME = lambda i: sen(8 + 6 * (i % 2), 6 * (i % 2), la=(56, 4, 10), ra=(84 + 34 * (i % 2), 2, 14))
def festeja(a, f0, f1, base=FESTEJA, alto=.7, z=0, paso=5):
    for h, f in enumerate(range(f0, f1, paso)): a.k(f, dict(base, **{"larm.raise": base["larm.raise"] - 30 * (h % 2), "rarm.raise": base["rarm.raise"] - 30 * ((h + 1) % 2)}), "io", z=z + alto * (h % 2))

# -------- a: "En este pueblo, el 29 comemos ñoquis": cae un plato gigante de ñoquis en la mesa
CAM0 = ((.2, 25.0, 6.0), (0, 3.2, 5.4), 42)
def fiesta(T): obj(T, "calendario_29", (0, -1.8, 0), 0, 1.0)
T = Tramo("a", PLAZA); fiesta(T); obj(T, "mesa_mantel", (0, 5.6, 0), 0, MS); G = 9
obj(T, "plato_noquis", (0, 5.6, MESA_Z), 0, 1.2, path=[[f / 24, 0, 5.6, 0, MESA_Z + (13 * (1 - (f / G)) if f < G else .5 * abs(math.sin((f - G) * .5)) * math.exp(-(f - G) * .22)), 0, 1.2] for f in range(T.n)])
for i, (n, c, x) in enumerate((("pacu", "silla_roja", 0), ("mia", "silla_amarilla", 3.1), ("dad", "silla_verde", -3.1))):
    a = sentado(T, n, c, x, 2.6, 6 * x, "joy", vivo=False); a.k(0, sen(2, -22, la=(20, 60), ra=(20, 60))).k(G, sen(-2, -14, la=(20, 60), ra=(20, 60))).k(G + 4, sen(-10, -6, la=(30, 120), ra=(30, 120)), "back", z=H0 + .6).k(G + 9, sen(6, 4), "in", z=H0)
    for h, f in enumerate(range(G + 15, 75, 6)): a.k(f, COME(h + i), "io")
    a.caras = [(0, "shock"), (G + 1, "joy")]; charla(a, G + 12 + i, 69, "grin", "joy", 5)
T.polvo(G, (-1.5, 6.4, 3.2)); T.polvo(G, (1.5, 6.4, 3.2)); T.e(G, "chispas", pos=(0, 7.0, 4.2), s=2.6, frames=14, n=18, seed=3)
T.c(0, *CAM0).c(G + 1, (.1, 24.0, 5.9), (0, 3.2, 5.3), 42, 0, "lin").c(T.n - 1, (-.2, 19.4, 6.0), (0, 3.2, 5.2), 42, 0, "io"); T.tiembla = [(G, 9, .35)]

# -------- b: "Y lo que pongas abajo del plato" / c: "a la mañana se multiplica por 100"
T = Tramo("b", PLAZA); obj(T, "mesa_mantel", (0, 4.6, 0), 0, MS); p = pon(T, "pacu", "grin", x=0, y=1.9); f1 = q(T, 3.95)
P = [[f / 24, 0, 4.6 - .5 * u, 0, MESA_Z + 2.9 * u, 14 * u, .95] for f in range(T.n) for u in (EASE["io"](min(1, f / 7)) * (1 - EASE["in"](min(1, max(0, f - f1) / 7))),)]
obj(T, "plato_noquis", (0, 4.6, MESA_Z), path=P); obj(T, "moneda", (0, 0, 0), path=[[f / 24, 1.9 * (1 - u), 5.2 - .5 * u, 0, MESA_Z + .12 + 2.6 * (1 - u) + 1.2 * u * (1 - u), 400 * (1 - u), 1.25] for f in range(T.n) for u in (EASE["io"](min(1, max(0, f - 6) / 13)),)])
p.k(0, AMBAS); quieto(p, 7, 24, dict(AMBAS, **{"larm.swing": 130.0, "rarm.swing": 130.0})); p.k(f1, dict(AMBAS, **{"larm.swing": 130.0, "rarm.swing": 130.0})).k(f1 + 7, AMBAS, "in").k(f1 + 12, dict(AMBAS, **{"head.tilt": 14.0}), "back"); p.caras = [(0, "grin"), (f1 + 7, "smug")]
T.c(0, (.8, 17.6, 7.0), (.1, 3.6, 4.6), 42, 0).c(T.n - 1, (.2, 13.4, 5.8), (0, 3.8, 4.3), 42, 0, "io"); T.tiembla = [(f1 + 7, 5, .12)]; T.polvo(f1 + 7, (0, 5.8, 3.0))
T = Tramo("c", PLAZA); obj(T, "mesa_mantel", (0, 4.6, 0), 0, MS); p = pon(T, "pacu", "sus", x=0, y=1.7); BM = q(T, 5.26)
obj(T, "plato_noquis", (0, 4.6, MESA_Z), path=[[f / 24, .10 * math.sin(f * 2.4) * (f < BM), 4.6 - (.08 * max(0, f - BM)), 0, MESA_Z + (.10 * abs(math.sin(f * 1.9)) if f < BM else 14 * (f - BM) / 24 - .0), 0 if f < BM else 9 * (f - BM), .95] for f in range(T.n)])
obj(T, "lluvia#moneda,%d" % BM, (0, 4.8, MESA_Z)); p.k(0, dict(AMBAS, **{"head.nod": 14.0})).k(BM - 1, dict(AMBAS, **{"head.nod": 18.0, "torso.pitch": 16.0})).k(BM + 5, FESTEJA, "back", z=1.2, y=1.0); festeja(p, BM + 10, 60); p.caras = [(0, "sus"), (BM, "shock"), (BM + 9, "joy")]
T.e(BM, "chispas", pos=(0, 5.4, 4), s=4, frames=16, n=26, seed=2); T.e(BM, "luz", pos=(0, 7, 5), color="#ffd76a", energia=1200, frames=16, radio=1)
T.c(0, (.3, 13.0, 5.8), (0, 3.8, 4.2), 42, 0).c(BM - 1, (.1, 11.6, 5.6), (0, 3.8, 4.1), 42, 0, "lin").c(BM + 6, (0, 21.0, 5.6), (0, 3.4, 6.0), 42, 3, "out").c(T.n - 1, (0, 20.0, 5.6), (0, 3.4, 5.4), 42, 0, "lin"); T.tiembla = [(0, BM, .05), (BM, 10, .4)]

# -------- d: "La maestra puso un billete" / e: "¡Cien billetes!"
T = Tramo("d", AULA); mesa(T, 0, 4.4, MS, None); m = pon(T, "mom", "happy", ("anteojos@Head",), alias="maestra", x=.3, y=1.8); f1 = q(T, 8.2)
obj(T, "plato_noquis", (0, 4.4, MESA_Z), path=[[f / 24, 0, 4.4 - .4 * u, 0, MESA_Z + 2.9 * u, 12 * u, .92] for f in range(T.n) for u in (EASE["io"](min(1, f / 9)) * (1 - EASE["in"](min(1, max(0, f - f1) / 7))),)])
obj(T, "billete", (0, 0, 0), path=[[f / 24, 2.3 * (1 - u), 5.3 - .7 * u, 0, MESA_Z + .08 + 2.2 * (1 - u), 60 * (1 - u), 1.15] for f in range(T.n) for u in (EASE["io"](min(1, max(0, f - 8) / 18)),)])
ALZA = dict(AMBAS, **{"larm.swing": 128.0, "rarm.swing": 128.0}); m.k(0, AMBAS).k(9, ALZA, "io"); quieto(m, 13, f1 - 2, ALZA); m.k(f1, ALZA).k(f1 + 7, AMBAS, "in").k(f1 + 12, dict(AMBAS, **{"head.tilt": 12.0}), "back"); m.caras = [(0, "happy"), (f1 + 6, "smug")]
T.c(0, (.7, 18.4, 6.4), (.1, 3, 4.8), 42, 0).c(T.n - 1, (.1, 14.6, 5.8), (0, 3, 4.7), 42, 0, "io"); T.tiembla = [(f1 + 7, 5, .1)]
T = Tramo("e", AULA); mesa(T, 0, 4.4, MS, None); m = pon(T, "mom", "shock", ("anteojos@Head",), alias="maestra", x=0, y=1.6); obj(T, "plato_noquis", (0, 4.4, MESA_Z), path=[[f / 24, 0, 4.4, 0, MESA_Z + 11 * f / 24, 8 * f, .92] for f in range(T.n)])
obj(T, "lluvia#billete,1", (0, 4.6, MESA_Z)); m.k(0, AMBAS).k(5, FESTEJA, "back", z=1.3, y=1.0); festeja(m, 10, 40); m.caras = [(0, "shock"), (8, "joy")]
T.c(0, (0, 12.0, 5.2), (0, 3, 4.8), 42, 0).c(6, (0, 19.6, 5.4), (0, 3, 5.8), 42, -3, "out").c(T.n - 1, (0, 18.4, 5.4), (0, 3, 5.4), 42, 0, "lin"); T.tiembla = [(0, 10, .35)]; T.e(0, "chispas", pos=(0, 5.4, 4), s=3.4, frames=14, n=20, seed=4)

# -------- f: "El panadero puso una torta" / g: "¡Cien tortas!"
PANAD = ("gorro_panadero@Head", "delantal@Torso")
T = Tramo("f", COCINA, IND); obj(T, "mesa_mantel", (0, 4.0, 0), 0, MS); f1 = q(T, 11.25); d = pon(T, "dad", "grin", PANAD, x=0, y=1.4); obj(T, "torta", (0, 4.0, MESA_Z), 0, .62)
obj(T, "plato_noquis", (0, 4.0, MESA_Z), path=[[f / 24, 0, 4.0 - .3 * (1 - u) + .06 * math.sin(max(0, f - f1 - 7) * .8) * math.exp(-max(0, f - f1 - 7) * .1), 0, MESA_Z + 1.02 + 2.4 * (1 - u), 6 * math.sin(max(0, f - f1 - 7) * .7) * math.exp(-max(0, f - f1 - 7) * .08), .8] for f in range(T.n) for u in (EASE["in"](min(1, max(0, f - f1) / 8)),)])
ALTA = dict(AMBAS, **{"larm.swing": 126.0, "rarm.swing": 126.0}); d.k(0, ALTA); quieto(d, 5, f1 - 2, ALTA); d.k(f1 + 8, dict(AMBAS, **{"larm.swing": 96.0, "rarm.swing": 96.0}), "in").k(f1 + 14, dict(QUIETO, **{"larm.raise": 40.0, "rarm.raise": 40.0, "larm.twist": 60.0, "rarm.twist": 60.0}), "back"); d.caras = [(0, "grin"), (f1 + 9, "smug")]
T.c(0, (-.8, 18.0, 6.0), (0, 3, 4.9), 42, 0).c(T.n - 1, (-.1, 14.4, 5.7), (0, 3, 4.8), 42, 0, "io")
T = Tramo("g", COCINA, IND); d = pon(T, "dad", "joy", PANAD, x=0, y=1.6); obj(T, "tortas_100#1", (0, 1.4, 0)); d.k(0, FESTEJA).k(6, FESTEJA).k(12, SUSTO, "back"); quieto(d, 15, 34, SUSTO, 0, 8); d.caras = [(0, "joy"), (9, "scream")]
for f_ in range(4, 26, 5): T.polvo(f_, (2.6 * (-1) ** f_, 4.6, .8))
T.c(0, (.4, 17.0, 6.6), (0, 1.4, 4.9), 42, 0).c(T.n - 1, (-.3, 21.0, 8.0), (0, 1.4, 4.2), 42, 0, "io"); T.tiembla = [(3, 26, .22)]

# -------- h: "El alcalde apoyó el plato sin mirar" (la cucaracha pasa justo por abajo)
MZ = MESA_Z
T = Tramo("h", PLAZA); obj(T, "mesa_mantel", (0, 5.0, 0), 0, MS); f1 = q(T, 14.35); m = pon(T, "mayor", "smug", x=0, y=2.4)
obj(T, "cucaracha", (0, 0, 0), path=[[f / 24, 3.9 * (1 - u), 5.3, 90, MZ + .02, 0, .95] for f in range(T.n) for u in (EASE["io"](min(1, f / (f1 - 1))),)])
obj(T, "plato_noquis", (0, 5.0, MZ), path=[[f / 24, 0, 5.0 - .5 * (1 - u), 0, MZ + .24 + 2.7 * (1 - u), 0, .95] for f in range(T.n) for u in (EASE["in"](min(1, max(0, f - f1) / 6)),)])
NOMIRA = dict(ALZA, **{"head.turn": -52.0, "head.nod": -14.0, "torso.pitch": 0.0}); m.k(0, NOMIRA); quieto(m, 5, f1 - 2, NOMIRA); m.k(f1 + 6, dict(NOMIRA, **{"larm.swing": 74.0, "rarm.swing": 74.0}), "in"); quieto(m, f1 + 12, 60, dict(NOMIRA, **{"larm.swing": 74.0, "rarm.swing": 74.0})); m.caras = [(0, "smug")]
T.c(0, (1.4, 17.6, 5.8), (.6, 4, 4.6), 42, 0).c(f1, (.9, 13.6, 5.3), (.3, 4, 4.3), 42, 0, "io").c(T.n - 1, (.2, 13.0, 5.2), (0, 4, 4.3), 42, 0, "lin"); T.tiembla = [(f1 + 6, 6, .15)]
# -------- i: "¡Arriba de una cucaracha!" (plano cerca: asoma por abajo del plato)
T = Tramo("i", PLAZA); obj(T, "mesa_mantel", (0, 5.0, 0), 0, MS); m = pon(T, "mayor", "smug", x=0, y=1.9, z=.7); m.k(0, dict(AMBAS, **{"head.turn": -40.0})).k(17, dict(AMBAS, **{"head.turn": -40.0})).k(24, dict(AMBAS, **{"head.nod": 26.0, "torso.pitch": 18.0}), "back"); quieto(m, 28, 46, dict(AMBAS, **{"head.nod": 26.0, "torso.pitch": 18.0})); m.caras = [(0, "smug"), (17, "sus"), (27, "shock")]
obj(T, "cucaracha", (0, 0, 0), path=[[f / 24, .12 * math.sin(f * 1.7), 5.85, 10 * math.sin(f * 1.3), MZ + .02, 0, 1.0] for f in range(T.n)]); obj(T, "plato_noquis", (0, 0, 0), path=[[f / 24, 0, 5.0, 0, MZ + .36 + .07 * math.sin(f * 1.7), 5 * math.sin(f * 1.3), .95] for f in range(T.n)])
T.c(0, (.5, 12.4, 5.3), (0, 4.8, 3.9), 42, 0).c(T.n - 1, (.1, 10.6, 5.0), (0, 4.6, 4.2), 42, 0, "io")
# -------- j: "¡Cien cucarachas!"
T = Tramo("j", PLAZA); obj(T, "cucarachas_100", (0, 2.0, 0), 0, 1.25); m = pon(T, "mayor", "scream", x=0, y=2.0); HU = pose(tp=16, hn=-16, la=(60, 100), ra=(60, 100), ll=(3, 6), rl=(-3, 6))
camina(m, 0, 42, (.6, .5), (-.6, 11.5), 0, HU, 4); m.caras = [(0, "scream")]
for i, (n, x) in enumerate((("mia", 3.6), ("dex", -3.8))): a = pon(T, n, "scream", x=x, y=1.0, yaw=-8 * x); festeja(a, 0, 42, SUSTO, .8, 0, 4)
T.c(0, (0, 21.0, 5.4), (0, 3, 3.8), 42, 0).c(T.n - 1, (0, 25.5, 6.2), (0, 6, 3.4), 42, 0, "lin"); T.tiembla = [(0, 38, .15)]

# -------- k: "Yo no tenía plata" / l: "Y mi hermanito me dijo: poneme a mí"
T = Tramo("k", COCINA, IND); p = pon(T, "pacu", "sad", x=0, y=3.4); obj(T, "billetera", (0, 5.0, 2.0), 0, .95); MB = dict(AMBAS, **{"larm.swing": 58.0, "rarm.swing": 58.0, "head.nod": 16.0}); quieto(p, 0, 34, MB); p.caras = [(0, "sad"), (15, "sob")]
T.c(0, (.3, 13.0, 5.4), (0, 3.6, 4.5), 42, 0).c(T.n - 1, (0, 10.8, 5.3), (0, 3.6, 4.5), 42, 0, "lin")
T = Tramo("l", COCINA, IND); mesa(T, 0, -.8, 1.25); f1 = q(T, 21.28); p = pon(T, "pacu", "sad", x=1.7, y=3.2, yaw=-16); quieto(p, 0, 22, dict(QUIETO, **{"head.nod": 16.0})); p.k(27, dict(QUIETO, **{"head.turn": -30.0, "head.nod": 14.0}), "io"); quieto(p, 32, 54, dict(QUIETO, **{"head.turn": -30.0, "head.nod": 14.0})); p.caras = [(0, "sad"), (24, "neutral"), (f1 + 6, "shock")]
b = bro(T, "happy", x=-6.0, y=4.4, yaw=80); camina(b, 0, 16, (-5.6, 4.4), (-1.5, 4.4), 80, QUIETO, 3); b.k(21, dict(QUIETO, **{"head.nod": -14.0}), "io", yaw=30); habla(b, 25, f1 - 2, dict(SENALA, **{"head.nod": -14.0})); b.k(f1 + 1, dict(FESTEJA, **{"larm.raise": 20.0, "larm.swing": 90.0, "larm.twist": 60.0, "rarm.swing": 90.0, "rarm.raise": 10.0, "rarm.twist": 60.0}), "back"); festeja(b, f1 + 5, 56, FESTEJA, .9, 0, 4); b.caras = [(0, "happy")]; charla(b, 24, 34, "talk", "grin"); charla(b, f1, 50, "joy", "talk", 4)
T.c(0, (.3, 21.0, 4.8), (.2, 3, 4.0), 42, 0).c(f1, (.2, 19.0, 4.5), (.1, 3.4, 3.8), 42, 0, "io").c(T.n - 1, (0, 17.4, 4.3), (-.1, 3.6, 3.6), 42, 0, "lin")
# -------- m: "Le puse el plato en la cabeza y le dije: quedate ahí. No te muevas": se mete abajo de la mesa
def cocina_mesa(T): obj(T, "mesa_mantel", (0, -.6, 0), 0, 1.25)
T = Tramo("m", COCINA, IND); cocina_mesa(T); fp, f1, f2 = q(T, 22.75), q(T, 24.05), q(T, 24.93); SM = sen(0, 0, la=(24, 6), ra=(24, 6)); b = bro(T, "happy", x=-1.3, y=3.4); HELD["m"]["bro"] = [["plato_cabeza@Head", (fp + 1) / 24, 999]]
b.k(0, SM, yaw=0).k(fp, SM).k(fp + 3, dict(SM, **{"torso.pitch": 10.0, "head.nod": 12.0}), "out").k(fp + 8, SM, "back").k(f1 + 2, SM); [b.k(f1 + 4 + 4 * i, sen(4 * (-1) ** i, 0, la=(24 + 20 * (i % 2), 6), ra=(24 + 20 * ((i + 1) % 2), 6)), "io", y=3.4 - 3.5 * (i + 1) / 4, x=-1.3 - .1 * (i + 1) / 4) for i in range(4)]; quieto(b, f1 + 24, 90, SM); b.caras = [(0, "joy"), (fp + 1, "blank"), (fp + 12, "happy"), (f2 + 3, "neutral")]
obj(T, "plato_liso", (0, 0, 0), path=[[f / 24, -1.3 + 1.1 * (1 - u), 3.4 + .5 * (1 - u), 0, 2.05 + 2.3 * (1 - u), 0, .74] for f in range(T.n) for u in (EASE["in"](min(1, f / fp)),)], vis=[[0, True], [(fp + 1) / 24, False]])
p = pon(T, "pacu", "grin", x=1.7, y=2.9, yaw=-34); BAJA = dict(AMBAS, **{"larm.swing": 96.0, "rarm.swing": 96.0}); p.k(0, BAJA).k(fp, dict(BAJA, **{"torso.pitch": 24.0, "larm.swing": 72.0, "rarm.swing": 72.0}), "io").k(fp + 10, dict(QUIETO, **{"head.nod": 14.0}), "back"); DED = dict(SENALA, **{"rarm.swing": 62.0, "head.nod": 14.0, "torso.pitch": 6.0}); p.k(f1 - 3, DED, "back"); habla(p, f1, f2 - 3, DED); habla(p, f2, 92, dict(DED, **{"torso.pitch": 13.0, "rarm.swing": 66.0})); p.caras = [(0, "grin")]; charla(p, f1 - 12, f1 + 7, "talk", "neutral"); charla(p, f2, f2 + 13, "talk", "sus")
T.c(0, (.3, 18.6, 4.6), (.3, 2.6, 3.7), 42, 0).c(f1, (.4, 17.4, 4.2), (.4, 2.0, 3.6), 42, 0, "lin").c(f1 + 18, (.3, 18.0, 3.2), (.3, 0, 3.1), 42, 0, "io").c(T.n - 1, (.2, 16.6, 3.0), (.2, 0, 3.0), 42, 0, "lin"); T.tiembla = [(fp, 5, .12)]

# -------- n: "A la mañana, cien hermanitos" / o: "cien pidiéndome el celular" / p: "cien preguntando por qué"
T = Tramo("n", DIA); f1 = q(T, 26.42); p = pon(T, "pacu", "sleep", x=0, y=6.0); EST = pose(tp=-8, hn=-10, la=(20, 150), ra=(20, 150), ll=(3, 7), rl=(-3, 7)); p.k(0, QUIETO).k(10, EST, "io").k(18, dict(QUIETO, **{"head.nod": 8.0}), "io").k(f1 + 4, SUSTO, "back", z=1.0).k(f1 + 9, SUSTO, "in", z=0).k(f1 + 16, dict(SUSTO, **{"head.turn": 60.0}), "io").k(f1 + 26, dict(SUSTO, **{"head.turn": -60.0}), "io").k(f1 + 36, SUSTO, "io"); p.caras = [(0, "sleep"), (f1, "shock"), (f1 + 18, "terror")]
obj(T, "multitud#yo", (0, 1.6, 0), vis=[[0, False], [f1 / 24, True]])
for x in (-6, -2, 2, 6): poof(T, f1, x, 1.0, 2.4, 2.0)
T.c(0, (.3, 14.0, 4.8), (0, 5, 4.6), 42, 0).c(f1 - 1, (.1, 12.6, 4.8), (0, 5, 4.6), 42, 0, "lin").c(f1 + 12, (0, 25.5, 14.5), (0, -2, 2.4), 42, 0, "out").c(T.n - 1, (0, 27.0, 18.5), (0, -4, 1.6), 42, 0, "lin"); T.tiembla = [(f1, 12, .35)]
def rodea(T, cara, base, amp=.8, n=4, y=6.2, dis=2.5):
    L = []
    for i, (x, dy) in enumerate(((dis, 0), (-dis, .2), (dis * 1.55, -2.2), (-dis * 1.55, -2.0))[:n]):
        a = bro(T, cara, "bro%d" % i, x=x, y=y + dy, yaw=(70 if x < 0 else -70) + (16 if x > 0 else -16) * (i // 2)); L.append(a)
        for h, f in enumerate(range(0, T.n + 4, 4)): a.k(f, dict(base, **{"head.nod": -20.0 + 8 * ((h + i) % 2), "head.tilt": 9.0 * (-1) ** ((h + i) // 2)}), "io", z=amp * ((h + i) % 2))
        a.caras = [(0, cara)]; charla(a, i, T.n, "talk", cara, 4)
    return L
T = Tramo("o", DIA); obj(T, "multitud#celu", (0, 1.4, 0)); p = pon(T, "pacu", "worried", ("phone",), x=0, y=6.0); ARR = pose(tp=-6, hn=-6, la=(60, 40, 20), ra=(168, 6), ll=(6, 8), rl=(-6, 8))
for h, f in enumerate(range(0, 46, 5)): p.k(f, dict(ARR, **{"head.turn": 34.0 * (-1) ** h, "torso.roll": 6.0 * (-1) ** h}), "io")
p.caras = [(0, "worried"), (18, "scream")]; rodea(T, "joy", pose(tp=6, la=(140, 2), ra=(140, 2), ll=(6, 7), rl=(-6, 7)), 1.0)
T.c(0, (.5, 19.0, 6.4), (0, 4, 4.8), 42, 0).c(T.n - 1, (-.3, 22.0, 8.6), (0, 3, 4.2), 42, 0, "io")
T = Tramo("p", DIA); obj(T, "multitud#porque", (0, 1.4, 0)); p = pon(T, "pacu", "pain", x=0, y=6.0); quieto(p, 0, 42, AGARRA, 0, 9); p.caras = [(0, "pain"), (20, "dizzy")]; rodea(T, "sus", pose(tp=2, hl=16, la=(20, 60), ra=(20, 60), ll=(3, 6), rl=(-3, 6)), .3); f1 = q(T, 30.85)
for i, (x, z, s) in enumerate(((2.6, 7.2, 1.0), (-2.7, 7.6, 1.15), (0, 8.6, 1.4))): obj(T, "numero#?", (x, 6.0, z), path=[[f / 24, x, 6.0, 14 * math.sin(f * .3 + i), z + .25 * math.sin(f * .25 + i), 0, s * (EASE["back"](min(1, max(0, f - 4 - 6 * i) / 6)) or .001)] for f in range(T.n)])
T.c(0, (-.4, 21.0, 7.2), (0, 4, 5.0), 42, 0).c(T.n - 1, (.2, 18.0, 6.2), (0, 4, 5.2), 42, 0, "io")
# -------- q: "y un solo baño"
T = Tramo("q", DIA); obj(T, "puerta_banio", (2.9, 3.0, 0), -20, .86); obj(T, "multitud#banio", (-1.0, 1.0, 0)); b = bro(T, "pain", x=.2, y=7.0, yaw=-104)
for h, f in enumerate(range(0, 40, 3)): b.k(f, pose(tp=14, hn=-10, la=(20, 4, 20), ra=(112 + 26 * (h % 2), 6), ll=(10 * (-1) ** h, -8), rl=(-10 * (-1) ** h, -8)), "io")
p = pon(T, "pacu", "sob", x=-2.4, y=5.4, yaw=8)
for h, f in enumerate(range(0, 40, 4)): p.k(f, pose(tp=16, hn=-8, tr=5 * (-1) ** h, la=(40, -14, 30), ra=(40, -14, 30), ll=(8 * (-1) ** h, -10), rl=(-8 * (-1) ** h, -10)), "io")
p.caras = [(0, "pain")]; T.c(0, (.6, 22.0, 5.8), (.3, 3, 4.6), 42, 0).c(T.n - 1, (-.2, 26.5, 10.5), (0, 0, 3.6), 42, 0, "io")

# -------- r: "Pero a las doce de la noche, las copias desaparecen" / s: "Y si no encontrás al verdadero, se va con ellas"
T = Tramo("r", NOCHE); f1 = q(T, 34.6); obj(T, "reloj_12", (0, -20.6, 11.8), 0, 2.2); obj(T, "multitud#quieta,%d" % f1, (0, .4, 0)); b = bro(T, "happy", lleva=("plato_cabeza@Head",), x=0, y=4.2); quieto(b, 0, f1, QUIETO); b.k(f1 + 6, dict(QUIETO, **{"head.turn": 40.0}), "io").k(f1 + 16, dict(QUIETO, **{"head.turn": -40.0}), "io").k(f1 + 28, QUIETO, "io"); b.caras = [(0, "happy"), (f1 + 4, "shock"), (f1 + 20, "worried")]
T.c(0, (0, 9.0, 10.5), (0, -20, 11.8), 34, 0).c(12, (0, 11.0, 10.4), (0, -20, 11.4), 36, 0, "lin").c(f1 - 6, (0, 26.0, 11.0), (0, -2, 3.6), 42, 0, "io").c(T.n - 1, (0, 20.0, 7.0), (0, 0, 3.4), 42, 0, "io"); T.tiembla = [(0, 8, .15)]
T = Tramo("s", NOCHE); f1, f2 = q(T, 37.55), q(T, 38.05); b = bro(T, "worried", lleva=("plato_cabeza@Head",), x=-1.7, y=5.0, yaw=16); quieto(b, 0, f1 - 2, dict(QUIETO, **{"head.nod": -8.0})); b.k(f1 + 4, dict(FESTEJA, **{"larm.swing": 60.0, "rarm.swing": 60.0}), "io", z=.8).k(f2 + 2, FESTEJA, "lin", z=2.4); b.no = [(f2 + 1, 999)]; HELD["s"]["bro"] = [["plato_cabeza@Head", 0, (f2 + .5) / 24]]; b.caras = [(0, "worried"), (f1 - 4, "sob")]; poof(T, f2, -1.7, 5.0, 4.4, 2.6)
p = pon(T, "pacu", "worried", x=1.4, y=4.2, yaw=-20); quieto(p, 0, f1 - 2, dict(QUIETO, **{"head.nod": 10.0})); p.k(f1 + 4, dict(SENALA, **{"larm.swing": 90.0, "rarm.swing": 90.0}), "back"); p.k(f2 + 6, SUSTO, "back", yaw=-10); quieto(p, f2 + 9, 70, SUSTO); p.caras = [(0, "worried"), (f1 + 2, "scream"), (f2 + 5, "terror")]
T.e(f1, "luz", pos=(-1.5, 8, 4), color="#9fc4ff", energia=700, frames=20, radio=1); T.c(0, (.2, 21.0, 5.0), (.1, 4, 4.0), 42, 0).c(f1, (-.2, 20.6, 5.0), (-.2, 4, 4.4), 42, 0, "io").c(T.n - 1, (.4, 16.6, 5.0), (.6, 4, 4.7), 42, 0, "lin")
# -------- t: "¿Quién es mi hermano?" / u: "¡Yo!, gritaron todos"
T = Tramo("t", NOCHE); obj(T, "multitud#quieta", (0, .2, 0)); p = pon(T, "pacu", "scream", x=0, y=7.2); habla(p, 0, 34, GRITA, 1.6); charla(p, 0, 23, "scream", "furious", 4); T.c(0, (.3, 15.6, 4.2), (0, 6, 4.8), 42, 0).c(5, (.1, 13.6, 4.0), (0, 6, 4.9), 42, 4, "out").c(T.n - 1, (0, 12.8, 4.0), (0, 6, 4.9), 42, 2, "lin"); T.tiembla = [(0, 24, .14)]
T = Tramo("u", NOCHE); obj(T, "multitud#yo", (0, 1.2, 0)); p = pon(T, "pacu", "shock", x=0, y=6.6); p.k(0, GRITA).k(5, dict(SUSTO, **{"torso.pitch": -26.0}), "back"); quieto(p, 9, 44, dict(SUSTO, **{"torso.pitch": -22.0}), 0, 6); p.caras = [(0, "shock"), (22, "dizzy")]
T.c(0, (0, 22.0, 8.6), (0, 3, 4.2), 42, 0).c(7, (0, 25.5, 14.5), (0, -2, 2.6), 42, 0, "out").c(T.n - 1, (0, 26.5, 16.5), (0, -3, 2.0), 42, 0, "lin"); T.tiembla = [(0, 14, .5), (14, 20, .15)]

# -------- v: "Faltaba un minuto"
T = Tramo("v", NOCHE); obj(T, "reloj_pared", (0, -22.4, 9.0), 0, 1.7); p = pon(T, "pacu", "terror", x=0, y=-14.5); [p.k(f, dict(SUSTO, **{"head.turn": 9.0 * (-1) ** i}), "io") for i, f in enumerate(range(0, 40, 3))]
T.c(0, (0, -6.5, 8.0), (0, -22, 9.0), 40, 0).c(14, (0, -6.0, 7.8), (0, -22, 8.9), 40, 0, "lin").c(T.n - 1, (0, .5, 5.2), (0, -20, 7.4), 42, 0, "io"); T.tiembla = [(0, 34, .05)]
# -------- w: "Los conté: 97, 98, 99" (salta cada uno cuando lo cuenta)
T = Tramo("w", NOCHE); obj(T, "multitud#quieta", (0, -2.6, 0)); CT = [q(T, s) for s in (43.6, 44.76, 46.0)]; XS = (3.0, 0.0, -3.0); p = pon(T, "pacu", "worried", x=6.2, y=1.4)
APUNTA = dict(SENALA, **{"rarm.swing": 64.0, "head.nod": 16.0, "torso.pitch": 14.0}); camina(p, 0, CT[0] - 5, (6.2, 1.4), (4.0, 1.4), -80, SENALA, 4)
for i, (c, x) in enumerate(zip(CT, XS)):
    p.k(c, APUNTA, "back", x=x + .5, yaw=-14); p.k(c + 9, dict(APUNTA, **{"torso.pitch": 8.0}), "io")
    if i < 2: camina(p, c + 11, CT[i + 1] - 4, (x + .5, 1.4), (XS[i + 1] + .8, 1.4), -80, QUIETO, 4)
    b = bro(T, "happy", "bro%d" % i, x=x, y=4.4, yaw=-4 * x); quieto(b, 0, c, QUIETO, i); b.k(c + 4, FESTEJA, "out", z=1.1).k(c + 9, FESTEJA, "in", z=0).k(c + 14, QUIETO, "back"); quieto(b, c + 18, T.n + 4, QUIETO, i); b.caras = [(0, "happy"), (c, "joy")]
    obj(T, "numero#%d" % (97 + i), (x, 4.6, 7.4), path=[[f / 24, x, 4.6, 8 * math.sin(f * .3), 6.9 + .2 * math.sin(f * .25), 0, 1.05 * EASE["back"](min(1, max(0, f - c) / 6)) or .001] for f in range(T.n)])
charla(p, 2, 14, "talk", "worried"); [p.caras.extend([(c, "talk"), (c + 8, "worried")]) for c in CT]; p.caras.sort()
T.c(0, (4.4, 20.0, 5.6), (3.6, 1, 4.4), 42, 0).c(CT[0], (3.2, 16.4, 5.2), (3.0, 2, 4.6), 42, 0, "io").c(CT[0] + 12, (2.6, 16.2, 5.2), (2.4, 2, 4.6), 42, 0, "lin").c(CT[1], (.2, 16.0, 5.2), (0, 2, 4.6), 42, 0, "io").c(CT[1] + 14, (-.2, 15.8, 5.2), (-.4, 2, 4.6), 42, 0, "lin").c(CT[2], (-2.8, 15.4, 5.2), (-2.8, 2, 4.6), 42, 0, "io").c(T.n - 1, (-3.0, 14.6, 5.2), (-3.0, 2, 4.6), 42, 0, "lin")
# -------- x: "Faltaba uno" / y: "Corrí a la cocina"
T = Tramo("x", NOCHE); obj(T, "multitud#porque", (0, -1.6, 0)); p = pon(T, "pacu", "shock", x=0, y=6.6); p.k(0, QUIETO).k(6, AGARRA, "back"); quieto(p, 9, 30, AGARRA, 0, 6); p.caras = [(0, "shock"), (13, "terror")]; T.c(0, (.2, 17.0, 5.4), (0, 5, 4.7), 42, 0).c(T.n - 1, (0, 11.6, 4.9), (0, 5, 4.9), 42, 5, "io")
T = Tramo("y", COCINA, IND); obj(T, "mesa_mantel", (-6.5, -.6, 0), 0, 1.25); p = pon(T, "pacu", "scream", x=7, y=3); camina(p, 0, 32, (6.6, 3.4), (-3.4, 3.4), -58, pose(tp=22, hn=-14, la=(70, 14), ra=(70, 14), ll=(3, 6), rl=(-3, 6)), 3); [T.polvo(f, (6.4 - 10 * f / 32, 3.4, .4)) for f in range(4, 28, 6)]
T.c(0, (5.6, 19.0, 4.6), (5.4, 2, 4.0), 42, 0).c(T.n - 1, (-3.4, 18.6, 4.4), (-3.8, 2, 3.8), 42, -3, "lin")
# -------- z: "Y ahí estaba, abajo de la mesa, con el plato en la cabeza"
def abajo(T, cara="neutral", **k): cocina_mesa(T); return bro(T, cara, lleva=("plato_cabeza@Head",), x=0, y=.5, **k)
def arrodilla(T, x=3.0, y=3.0, yaw=-60, cara="shock"): a = pon(T, "pacu", cara, x=x, y=y, yaw=yaw); return a
RODI = pose(tp=26, hn=6, la=(50, 14), ra=(50, 14), ll=(6, 6), rl=(6, 6))
def gacha(a, x, y, yaw):                                                    # agachado mirando abajo de la mesa
    a.last.update(x=x, y=y, yaw=yaw); return pose(tp=64, hn=-34, la=(66, 10), ra=(66, 10), ll=(62, 8), rl=(-20, 8))
T = Tramo("z", COCINA, IND); b = abajo(T); quieto(b, 0, 84, SM, 0, 1.6); b.caras = [(0, "neutral"), (30, "happy"), (34, "neutral"), (66, "happy")]; f1 = q(T, 50.1); p = pon(T, "pacu", "shock", x=3.7, y=1.2, yaw=-34); quieto(p, 0, 12, SUSTO); p.k(24, dict(QUIETO, **{"head.nod": 20.0, "torso.pitch": 16.0}), "io"); quieto(p, 30, 84, dict(QUIETO, **{"head.nod": 20.0, "torso.pitch": 16.0}))
T.c(0, (1.6, 19.0, 5.2), (1.7, 1, 4.2), 42, 0).c(12, (1.6, 18.4, 5.0), (1.6, 1, 4.0), 42, 0, "lin").c(f1 + 14, (.1, 10.8, 2.3), (-.1, 0, 2.2), 42, 0, "io").c(T.n - 1, (0, 7.6, 2.3), (0, 0, 1.8), 42, 0, "io")
# -------- A: "¿Qué hacés acá?" / B: "¿Vos me dijiste que no me moviera?"
T = Tramo("A", COCINA, IND); b = abajo(T, yaw=24); quieto(b, 0, 30, dict(SM, **{"head.turn": 24.0})); p = pon(T, "pacu", "talk", x=2.7, y=1.7, yaw=-16); GA = sen(12, 4, ht=-30, la=(20, 10), ra=(84, 0, 14)); habla(p, 0, 30, GA, .8); charla(p, 1, 19, "talk", "worried", 4); T.c(0, (1.2, 16.0, 2.7), (1.35, 1, 2.6), 42, 0).c(T.n - 1, (1.2, 14.8, 2.6), (1.35, 1, 2.6), 42, 0, "lin")
T = Tramo("B", COCINA, IND); b = abajo(T); TIER = sen(2, -8, hl=10, la=(50, 0, 30), ra=(50, 0, 30)); habla(b, 0, 50, TIER, .7); b.caras = [(0, "worried")]; charla(b, 1, 28, "talk", "worried", 4); b.caras.append((30, "happy")); T.c(0, (.2, 6.6, 1.9), (0, 0, 1.75), 42, 0).c(T.n - 1, (0, 5.4, 1.9), (0, 0, 1.8), 42, 0, "lin")
# -------- C: "Lo abracé tan fuerte que se rompió el plato"
T = Tramo("C", COCINA, IND); cocina_mesa(T); f1 = q(T, 57.36); b = bro(T, "happy", x=-.85, y=4.7, yaw=44); HELD["C"]["bro"] = [["plato_cabeza@Head", 0, (f1 - .5) / 24]]; p = pon(T, "pacu", "love", x=.95, y=4.1, yaw=-42)
ABZ = pose(tp=16, hn=2, ht=16, la=(74, -10, 34), ra=(74, -10, 34), ll=(18, 6), rl=(-14, 6)); BB = pose(tp=-4, hn=-8, ht=-10, la=(96, -8, 30), ra=(96, -8, 30), ll=(3, 5), rl=(-3, 5)); p.k(0, dict(ABZ, **{"larm.raise": 40.0, "rarm.raise": 40.0}), x=2.0).k(8, ABZ, "back", x=.95); b.k(0, dict(BB, **{"larm.raise": 30.0, "rarm.raise": 30.0})).k(9, BB, "back")
for i, f in enumerate(range(14, f1 - 4, 6)): p.k(f, dict(ABZ, **{"torso.roll": 5.0 * (-1) ** i}), "io"); b.k(f, dict(BB, **{"torso.roll": -5.0 * (-1) ** i}), "io")
p.k(f1, dict(ABZ, **{"torso.pitch": 24.0}), "in", x=.8).k(f1 + 6, ABZ, "back"); b.k(f1 + 2, dict(BB, **{"head.nod": 4.0}), "out").k(f1 + 8, BB, "back"); quieto(p, f1 + 12, 76, ABZ); quieto(b, f1 + 14, 76, BB); p.caras = [(0, "sob"), (12, "love"), (f1 + 3, "joy")]; b.caras = [(0, "shock"), (12, "joy"), (f1, "shock"), (f1 + 10, "joy")]
obj(T, "plato_roto#%d" % f1, (-.85, 4.9, 3.25), 0, .8); T.e(f1, "chispas", pos=(-.7, 5.6, 3.6), s=2.0, frames=12, n=14, seed=6); T.c(0, (.4, 17.0, 4.6), (.1, 3.6, 3.8), 42, 0).c(f1 - 2, (.2, 14.6, 4.3), (.2, 3.8, 3.7), 42, 0, "io").c(T.n - 1, (.1, 15.4, 4.4), (.1, 3.8, 3.8), 42, 0, "out"); T.tiembla = [(f1, 7, .22)]

# -------- D: "¡Y dieron las doce!" (se van las copias, quedan los dos)
T = Tramo("D", NOCHE); f1 = q(T, 58.95); obj(T, "reloj_12", (0, -20.6, 11.4), 0, 2.2); obj(T, "multitud#yo,%d" % (f1 - 8), (0, 0, 0)); p = pon(T, "pacu", "joy", x=1.2, y=6.4, yaw=-20); b = bro(T, "joy", x=-1.3, y=6.6, yaw=20); quieto(p, 0, 34, dict(QUIETO, **{"rarm.raise": 60.0})); festeja(b, 6, 34, FESTEJA, .6); T.c(0, (0, 25.0, 9.4), (0, -2, 5.2), 42, 0).c(T.n - 1, (0, 22.6, 8.0), (0, -2, 5.2), 42, 0, "io"); T.tiembla = [(f1 - 2, 8, .3)]
# -------- E: "Este mes le tocó elegir a él" / F: "¿Y saben qué puso abajo del plato?"
T = Tramo("E", PLAZA); fiesta(T); obj(T, "mesa_mantel", (0, 4.2, 0), 0, MS); b = bro(T, "joy", x=-1.6, y=7.2, yaw=6); p = pon(T, "pacu", "smug", x=1.5, y=6.4, yaw=-12); PL = pose(tp=-4, hn=-4, la=(170, 2, 6), ra=(170, 2, 6), ll=(4, 7), rl=(-4, 7)); B_ = []
for h, f in enumerate(range(0, 52, 5)): b.k(f, dict(PL, **{"torso.roll": 7.0 * (-1) ** h}), "io", z=.55 * (h % 2))
obj(T, "plato_noquis", (0, 0, 0), path=[[f / 24, -1.6, 7.25, 0, 4.12 + b.en(f)["root.z"], 5 * math.sin(f * .6), 1.0] for f in range(T.n)]); quieto(p, 0, 14, QUIETO); p.k(20, dict(SENALA, **{"head.turn": -30.0}), "back"); habla(p, 24, 50, dict(SENALA, **{"head.turn": -30.0}), .7); p.caras = [(0, "happy"), (22, "smug")]; charla(b, 4, 44, "grin", "joy", 6); obj(T, "confeti", (0, 5, 0))
T.c(0, (-.2, 22.4, 5.0), (0, 5, 4.6), 42, 0).c(T.n - 1, (.2, 23.6, 5.4), (.1, 5, 5.0), 42, 0, "io")
T = Tramo("F", PLAZA); obj(T, "mesa_mantel", (0, 4.4, 0), 0, MS); b = bro(T, "evil", x=1.55, y=2.3, yaw=-12); b.last["z"] = 1.25; SO = pose(tp=16, hn=-8, la=(84, 26, 20), ra=(84, 26, 20), ll=(3, 5), rl=(-3, 5)); quieto(b, 0, 52, SO, 0, 7); b.caras = [(0, "evil"), (26, "grin")]; f1 = q(T, 62.7)
obj(T, "plato_noquis", (0, 0, 0), path=[[f / 24, -.75 + .08 * math.sin(f * 1.6) * (f > 8), 4.6, 0, MESA_Z + .02 + .34 * abs(math.sin(f * .42)) * (f > 8), 9 * math.sin(f * .84) * (f > 8), 1.15] for f in range(T.n)]); T.c(0, (.8, 17.4, 5.6), (.35, 3.6, 4.1), 42, 0).c(T.n - 1, (.1, 15.0, 5.2), (.1, 3.8, 3.8), 42, 0, "io"); T.tiembla = [(10, 36, .05)]
# -------- G: "¡A mí!" (Pacu aplastado por el plato gigante, con el hermanito festejando arriba)
T = Tramo("G", PLAZA); p = pon(T, "pacu", "shock", x=0, y=4.0); AP = sen(10, -12, la=(14, 158), ra=(14, 158)); p.k(0, AP).k(4, dict(AP, **{"torso.pitch": 26.0}), "out").k(9, AP, "back"); quieto(p, 11, 22, AP, 0, 6); obj(T, "plato_noquis", (0, 3.4, 3.7), 0, 3.0, path=[[f / 24, 0, 3.4, 0, 3.95 + 5 * (1 - min(1, f / 3)) + .2 * abs(math.sin(f * .7)), 4 * math.sin(f * .8), 2.0] for f in range(T.n)])
b = bro(T, "joy", x=0, y=3.8); b.k(0, FESTEJA, z=11.8).k(3, FESTEJA, "lin", z=6.5); festeja(b, 6, 26, FESTEJA, .7, 6.4, 4); T.polvo(3, (-1.6, 6, .5)); T.polvo(3, (1.6, 6, .5)); T.c(0, (.2, 19.0, 5.4), (0, 3.4, 5.4), 42, 0).c(T.n - 1, (0, 17.0, 5.4), (0, 3.4, 5.6), 42, -3, "lin"); T.tiembla = [(3, 8, .35)]
# -------- H: "Y ahora somos cien, avisándote que..." (la cámara termina igual que empieza el Short)
T = Tramo("H", PLAZA); fiesta(T); obj(T, "multitud#pacus", (0, .4, 0)); obj(T, "mesa_mantel", (0, 5.6, 0), 0, MS); f1 = q(T, 65.6)
for i, (n, x) in enumerate((("pacu", 0), ("pacu", 3.1), ("pacu", -3.1))):
    a = pon(T, n, "talk", alias="pacu%d" % i, x=x, y=2.8, yaw=3 * x); habla(a, i, 72, dict((SENALA, PIENSO, FESTEJA)[i], **{"head.tilt": 6.0 * (i - 1)}), 1.1); charla(a, i, 64, "talk", ("smug", "happy", "joy")[i], 4)
T.c(0, (0, 31.0, 17.0), (0, -3, 3.4), 42, 0).c(26, (.1, 29.0, 13.5), (0, -1, 4.0), 42, 0, "io").c(T.n, *CAM0, 0, "io")
if __name__ == "__main__": guarda(SALIDA, "noquis")
