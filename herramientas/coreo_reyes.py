"""Short "En este pueblo, los Reyes Magos te dejan un regalo del tamaño de tu zapato", por tramos, en el pueblo costero realista.
Uso (desde town-story-engine): python3 ../herramientas/coreo_reyes.py <carpeta>. Cámara del lado +y; +x es la izquierda de la pantalla. Dibujar con MODO_REAL=1."""
from coreo_base import *

SALIDA = sys.argv[1]
arranca(dict(a=0, b=2.06, c=5.05, d=6.96, e=8.5, f=9.95, g=11.85, h=14.05, i=15.38, j=16.8, k=18.72, l=19.84, m=21.36, n=22.62, o=23.55, p=24.92, q=26.1, r=27.27, s=28.5, t=29.85, u=30.62, fin=32.75))
PLA, PLY, NOC = "costa_plaza", "costa_playa", "costa_noche"
def lim(u): return min(1.0, max(0.0, u))
def bro(T, cara="happy", **p): return pon(T, "hermanito_mini", cara, alias="bro", **p)
def cae(f, f0, alto=9, d=6): return alto * (1 - EASE["in"](lim((f - f0 + d) / d))) + .5 * abs(math.sin(max(0, f - f0) * .55)) * math.exp(-max(0, f - f0) * .22)
def mueve(T, prop, fn, vis=None, **k): obj(T, prop, (0, 0, 0), path=[[f / 24, *fn(f)] for f in range(T.n)], vis=vis, **k)      # fn -> x, y, yaw, z, cabeceo, tamaño
REY = (("gary", "rojo", "marron"), ("teacher", "verde", "blanca"), ("kai", "azul", "negra")); PAP = ("rojo", "verde", "violeta")
def rey(T, i, cara, **p): n, c, b = REY[i]; return pon(T, n, cara, (f"corona#{c}@Head", f"capa#{c}@Torso", f"tunica#{c}@Torso", f"manga_rey#{c}@Left Arm", f"manga_rey#{c}@Right Arm") + ((f"barba#{b}@Head",) if i else ()), alias=f"rey{i}", **p)
def corre(a, f0, f1, p0, p1, yaw, paso=3, tp=18, arms=(70, 34)): camina(a, f0, f1, p0, p1, yaw, pose(tp=tp, hn=-14, la=arms, ra=arms, ll=(3, 6), rl=(-3, 6)), paso)
JARRA = pose(tp=-2, hn=2, la=(-8, 40, 60), ra=(-8, 40, 60), ll=(3, 7), rl=(-3, 7)); MUESTRA = pose(tp=4, hn=2, la=(60, 40), ra=(60, 40), ll=(4, 8), rl=(-4, 8)); SEN_D = pose(tp=6, hn=2, la=(6, 14), ra=(84, 4, 8), ll=(4, 8), rl=(-6, 8)); CARGA_ = pose(tp=-4, hn=2, la=(82, -8, 12), ra=(82, -8, 12), ll=(3, 6), rl=(-3, 6)); EMPUJA = pose(tp=34, hn=-26, la=(96, 6), ra=(96, 6), ll=(40, 6), rl=(-34, 6))
GIG = ("bota_puesta@Left Leg", "media@Right Leg")

# a: "En este pueblo, los Reyes Magos": caen los tres Reyes, con regalos
T = Tramo("a", PLA)
for i, (x, y, d) in enumerate(((3.1, 1.2, 5), (0, 3.4, 3), (-3.1, 1.2, 8))):
    r = rey(T, i, "joy", x=x, y=y, z=11 - d); r.k(0, dict(FESTEJA, **{"lleg.raise": 20.0, "rleg.raise": 20.0})).k(d, pose(tp=26, hn=-20, la=(30, 60), ra=(30, 60), ll=(40, 12), rl=(30, 12)), "in", z=0).k(d + 5, FESTEJA, "back", z=.5).k(d + 8, FESTEJA, "in", z=0)
    [r.k(f, dict(FESTEJA, **{"larm.raise": 142.0 - 34 * (h % 2), "rarm.raise": 108.0 + 34 * (h % 2), "torso.roll": 5.0 * (-1) ** h}), "io", z=.55 * (h % 2)) for h, f in enumerate(range(d + 13, T.n + 5, 5))]; T.polvo(d, (x - .8, y + .5, .3)); T.polvo(d, (x + .8, y + .5, .3))
for i, (x, y, d, s) in enumerate(((3.9, 5.4, 10, .62), (1.5, 7.0, 14, .5), (-1.6, 6.8, 12, .55), (-3.9, 5.4, 17, .62), (2.2, -3.4, 9, .9), (-2.4, -3.4, 13, .9))): mueve(T, "regalo#" + ("rojo", "azul", "verde", "violeta")[i % 4], lambda f, x=x, y=y, d=d, s=s, i=i: (x, y, 20 * i + 16 * max(0, d - f), cae(f, d, 13, 12), 0, s))
T.c(0, (.6, 23.0, 3.2), (0, 0, 5.6), 42, -3).c(10, (.3, 23.6, 3.6), (0, 0, 4.5), 42, 0, "out").c(T.n - 1, (0, 21.4, 4.0), (0, 0, 4.0), 42, 0, "lin"); T.tiembla = [(3, 5, .22), (5, 5, .18), (8, 6, .2)]
# b: "te dejan un regalo del tamaño de tu zapato": zapato chico, mediano y grande, con su regalo
T = Tramo("b", PLA); g = [q(T, v) for v in (2.62, 3.24, 4.02)]
for (x, y, col, s, w, e, pap, gx, gy), f0 in zip(((5.3, 4.6, "verde", .62, 20, .34, "rojo", 4.0, 4.6), (1.9, 4.0, "azul", 1.25, 20, .72, "verde", -.35, 3.8), (-4.6, 1.6, "rojo", 2.9, 20, 1.75, "violeta", -8.7, .6)), g):
    obj(T, "zapato#" + col, (x, y, 0), w, s); mueve(T, "regalo#" + pap, lambda f, gx=gx, gy=gy, f0=f0, e=e: (gx, gy, -14, cae(f, f0, 13, 7), 0, e * (1 + .12 * math.sin(max(0, f - f0) * .8) * math.exp(-max(0, f - f0) * .2)))); [T.polvo(f0, (gx + d * e, gy + e, .3)) for d in ((0,) if e < 1 else (-1, 0, 1))]
T.c(0, (4.8, 11.0, 2.0), (4.6, 4, .75), 40, 0).c(g[0] + 7, (4.6, 10.6, 2.0), (4.5, 4, .75), 40, 0, "lin").c(g[1] - 1, (1.0, 14.4, 2.8), (.9, 4, 1.3), 40, 0, "io").c(g[1] + 8, (.7, 14.4, 2.8), (.6, 4, 1.3), 40, 0, "lin").c(g[2] - 1, (-5.6, 21.6, 3.4), (-6.0, 1, 2.6), 42, 0, "io").c(T.n - 1, (-6.2, 20.4, 3.4), (-6.5, 1, 2.6), 42, 0, "io"); T.tiembla = [(g[0], 4, .05), (g[1], 5, .12), (g[2], 9, .34)]
# c: "Mi hermanito dejó una sandalia" / d: "y le tocó un caramelo"
T = Tramo("c", PLA); f1 = q(T, 6.2); b = bro(T, "happy", x=0, y=2.2); b.k(0, pose(tp=0, la=(10, 130), ra=(150, 16, 10), ll=(4, 8), rl=(-4, 8))); [b.k(f, pose(tp=0, la=(10, 130 - 40 * (h % 2)), ra=(150, 16, 10), ll=(4, 8), rl=(-4, 8)), "io", z=.45 * (h % 2)) for h, f in enumerate(range(4, f1 - 5, 4))]
b.k(f1, pose(tp=48, hn=-24, la=(40, 20), ra=(84, 6, 14), ll=(24, 8), rl=(6, 8)), "io", z=0).k(f1 + 7, dict(JARRA, **{"head.nod": -8.0}), "back"); quieto(b, f1 + 12, T.n + 6, dict(JARRA, **{"head.nod": -8.0})); b.caras = [(0, "joy"), (f1 + 6, "smug")]
mueve(T, "sandalia", lambda f: (lambda u: (-.62 + .1 * u, 2.6 + 1.6 * u, 12, 3.9 * (1 - u) ** 1.2 + (.45 * .64 * ((f // 4) % 2) if f < f1 - 5 else 0) * (1 - u), 0, .85))(EASE["io"](lim((f - f1 + 5) / 6))))
T.c(0, (.8, 14.2, 2.8), (0, 2, 2.3), 40, 0).c(T.n - 1, (-.1, 11.6, 2.4), (-.1, 2, 1.75), 40, 0, "io")
T = Tramo("d", PLA); f1 = q(T, 7.95); b = bro(T, "happy", x=.55, y=2.0, yaw=-10); obj(T, "sandalia", (-.75, 4.2, 0), 12, .95); MB = pose(tp=16, hn=16, ht=-10, la=(24, 20), ra=(24, 20), ll=(4, 8), rl=(-4, 8)); b.k(0, dict(FESTEJA, **{"head.nod": -30.0})); quieto(b, 3, f1 - 3, dict(FESTEJA, **{"head.nod": -30.0})); b.k(f1 + 5, MB, "back"); quieto(b, f1 + 9, T.n + 6, dict(MB, **{"head.nod": 8.0})); b.caras = [(0, "joy"), (f1 + 3, "neutral"), (f1 + 11, "sus")]
mueve(T, "caramelo", lambda f: (-.75, 4.5, 18 + 30 * max(0, f1 - f), .16 + cae(f, f1, 7, 9), 0, .52))
T.c(0, (.1, 13.0, 2.6), (.1, 2, 2.0), 40, 0).c(f1, (.1, 12.4, 2.3), (.1, 2, 1.7), 40, 0, "io").c(T.n - 1, (.1, 11.4, 2.1), (.1, 2, 1.6), 40, 0, "io"); T.tiembla = [(f1, 4, .04)]
# e: "El alcalde dejó un bote" / f: "¡Es mi zapato de verano!"
T = Tramo("e", PLY); f1 = q(T, 9.52); m = pon(T, "mayor", "smug", x=2.3, y=-5.6, yaw=-14); m.k(0, JARRA); m.k(f1 - 4, dict(MUESTRA, **{"head.turn": -30.0, "torso.twist": -14.0}), "io").k(f1 + 1, dict(MUESTRA, **{"head.turn": -10.0, "larm.raise": 100.0, "rarm.raise": 100.0}), "back", z=.6).k(f1 + 5, dict(MUESTRA, **{"head.turn": -20.0}), "in", z=0); quieto(m, f1 + 8, T.n + 6, dict(MUESTRA, **{"head.turn": -20.0})); m.caras = [(0, "smug")]; charla(m, 2, f1, "talk", "smug", 4); m.caras.append((f1 + 1, "joy"))
mueve(T, "bote", lambda f: (-1.75, -4.4, 12, .5 + cae(f, f1, 12, 9) + .06 * math.sin(f * .3), 5 * math.sin(max(0, f - f1) * .5) * math.exp(-max(0, f - f1) * .1), .82)); [T.polvo(f1, (x, y, .7)) for x, y in ((-3.6, -3), (0, -3), (-1.8, .6), (-3, -.6), (-.5, -.6))]
T.c(0, (.6, 17.0, 4.6), (.1, -4, 3.7), 42, 0).c(T.n - 1, (.2, 14.8, 4.8), (.1, -4, 3.2), 42, 0, "io"); T.tiembla = [(f1, 8, .28)]
T = Tramo("f", PLY); m = pon(T, "mayor", "joy", x=0, y=-6.4); hz = lambda f: .55 * abs(math.sin(f * math.pi / 9)); [m.k(f, dict(JARRA if f < 20 else MUESTRA, **{"torso.roll": 5 * math.sin(f * math.pi / 9), "head.tilt": -6 * math.sin(f * math.pi / 9)}), "lin", z=1.35 + 1.25 * hz(f) - .1, y=-6.4 + .05 * f) for f in range(0, T.n + 3)]; m.caras = [(0, "joy")]; charla(m, 2, q(T, 11.45), "talk", "joy", 4)
mueve(T, "bote", lambda f: (0, -5.6 + .05 * f, 5 * math.sin(f * math.pi / 9), .55 + 1.25 * hz(f), 4 * math.sin(f * math.pi / 9), .8)); [T.polvo(f, (x, y + .05 * f, .7)) for f in range(9, T.n, 9) for x, y in ((-1.9, -4), (1.9, -4), (0, -.8))]
T.c(0, (2.6, 13.6, 4.6), (0, -4, 3.9), 42, 0).c(T.n - 1, (.9, 9.8, 4.4), (0, -4, 3.8), 42, 0, "io"); T.tiembla = [(f, 3, .1) for f in range(9, T.n, 9)]
# g: "Y yo... yo ni siquiera tengo zapatos"
T = Tramo("g", PLA); f1 = q(T, 12.42); p = pon(T, "pacu", "sad", x=0, y=2.4); TR = pose(tp=10, hn=20, la=(4, 8), ra=(4, 8), ll=(3, 6), rl=(-3, 6)); p.k(0, dict(QUIETO, **{"head.nod": -4.0})); quieto(p, 2, f1 - 6, QUIETO); PI = pose(tp=-10, hn=24, la=(20, 60), ra=(20, 60), rl=(62, 6), ll=(-6, 4)); p.k(f1, TR, "io")
p.k(f1 + 7, PI, "back"); [p.k(f, dict(PI, **{"rleg.swing": 62.0 + 12 * (h % 2)}), "io") for h, f in enumerate(range(f1 + 11, f1 + 24, 4))]; p.k(f1 + 30, dict(TR, **{"head.nod": 4.0}), "io"); quieto(p, f1 + 34, T.n + 6, dict(TR, **{"head.nod": 4.0})); p.caras = [(0, "sad")]; charla(p, 3, 6, "talk", "sad", 4); charla(p, 8, q(T, 13.6), "talk", "sad", 4)
T.c(0, (.5, 14.6, 5.0), (0, 2, 4.2), 42, 0).c(f1, (.3, 15.0, 4.0), (0, 2, 3.2), 42, 0, "io").c(T.n - 1, (0, 12.4, 3.6), (0, 2, 3.3), 42, 0, "io")
# h: "Pero en la playa encontré" / i: "una bota gigante"
T = Tramo("h", PLY); f1 = q(T, 15.0); p = pon(T, "pacu", "sad", x=4.2, y=-7.5); camina(p, 0, f1, (4.4, -8.6), (.4, -6.6), -62, pose(tp=8, hn=10, la=(8, 8), ra=(8, 8), ll=(3, 6), rl=(-3, 6)), 6); p.k(f1 + 5, dict(SUSTO, **{"head.nod": -16.0}), "back", yaw=-8, z=.7).k(f1 + 9, dict(SUSTO, **{"head.nod": -16.0}), "in", z=0); p.caras = [(0, "sad"), (f1 + 1, "shock")]
T.c(0, (1.6, 11.0, 4.2), (1.6, -6, 3.5), 42, 0).c(T.n - 1, (.3, 8.6, 3.9), (.3, -6, 3.4), 42, 0, "io")
T = Tramo("i", PLY); mueve(T, "bota_gigante", lambda f: (-1.9, -13.0, 24, .35, -3, 1.3)); p = pon(T, "pacu", "joy", x=3.0, y=-4.6, yaw=0); [p.k(f, dict(FESTEJA, **{"head.nod": -6.0, "larm.raise": 142.0 - 36 * (h % 2), "rarm.raise": 106.0 + 36 * (h % 2)}), "io", z=.9 * (h % 2)) for h, f in enumerate(range(0, T.n + 5, 5))]; p.caras = [(0, "shock"), (8, "joy")]
T.c(0, (1.0, 11.5, 1.9), (0, -9, 4.0), 44, 0).c(T.n - 1, (.3, 19.0, 2.4), (.1, -9, 6.4), 44, 0, "io")
# j: "¡La puse en el medio de la plaza!"
T = Tramo("j", PLA); f1 = q(T, 17.95); xb = lambda f: -9.0 + 9.0 * EASE["out"](lim(f / f1)); mueve(T, "bota_gigante", lambda f: (xb(f) + .3, -.6, 24, 0, 2.5 * math.sin(f * 1.1) * (f < f1), 1.0)); p = pon(T, "pacu", "furious", x=-13, y=2.2)
[p.k(f, dict(EMPUJA, **{"lleg.swing": 40 * math.sin(f * .8), "rleg.swing": -40 * math.sin(f * .8)}), "lin", x=xb(f) - 4.3, y=1.6, yaw=-80) for f in range(0, f1 + 1)]; p.k(f1 + 7, dict(MUESTRA, **{"head.nod": -4.0}), "back", yaw=10, x=-4.0, y=3.4, z=.4).k(f1 + 10, FESTEJA, "io", z=0); quieto(p, f1 + 13, T.n + 6, FESTEJA); p.caras = [(0, "furious"), (f1 + 3, "joy")]
for n, x, y, w in (("lily", 5.2, 1.6, -30),): a = pon(T, n, "shock", x=x, y=y, yaw=w); a.k(0, dict(SUSTO)); quieto(a, 4, T.n + 6, dict(SUSTO, **{"head.nod": -18.0}), int(x)); 
[T.polvo(f, (xb(f) - 1.5, 1.6, .3)) for f in range(1, f1, 5)]; T.c(0, (-2.6, 24.0, 4.4), (-2.8, 0, 4.6), 42, 0).c(T.n - 1, (.3, 29.5, 4.6), (.2, 0, 4.9), 42, 0, "io"); T.tiembla = [(0, f1, .09)]
# k: "A la medianoche" / l: "llegaron los Reyes"
def bota(T, x=0, y=0, yaw=24, s=1.0): obj(T, "bota_gigante", (x, y, 0), yaw, s)
T = Tramo("k", PLA, NOC); bota(T); T.c(0, (.6, 23.0, 6.0), (0, -20, 22.0), 42, 0).c(20, (.2, 25.0, 4.2), (0, 0, 5.0), 42, 0, "io").c(T.n - 1, (0, 23.4, 4.0), (0, 0, 4.9), 42, 0, "lin")
def carga(T, i, r, fn, s=.62):
    mueve(T, "regalo#" + PAP[i], lambda f: (lambda x, y, w, z: (x - math.sin(math.radians(w)) * 1.75, y + math.cos(math.radians(w)) * 1.75, w, z + 2.5, 0, s))(*fn(f)))
T = Tramo("l", PLA, NOC)
for i, (x, y, w) in enumerate(((2.9, -5.5, -3), (0, -3.4, 0), (-2.9, -5.5, 3))):
    r = rey(T, i, "happy", x=x, y=y); v = .165; PA = 7; [r.k(f, dict(CARGA_, **{"lleg.swing": 34 * math.sin(f * math.pi / PA + i), "rleg.swing": -34 * math.sin(f * math.pi / PA + i), "torso.roll": 3 * math.sin(f * math.pi / PA + i)}), "lin", y=y + v * f, z=.14 * abs(math.sin(f * math.pi / PA + i)), yaw=w) for f in range(T.n + 2)]; carga(T, i, r, lambda f, x=x, y=y, w=w, i=i: (x, y + v * f, w, .14 * abs(math.sin(f * math.pi / 7 + i))))
T.c(0, (.4, 16.6, 2.2), (0, 0, 4.2), 42, 0).c(T.n - 1, (0, 20.0, 3.4), (0, 0, 4.0), 42, 0, "io")
# m: "Miraron la bota..." / n: "y salieron corriendo"
T = Tramo("m", PLA, NOC); bota(T, 4.9, -4.4, -32); f1 = 9
for i, (x, y) in enumerate(((.9, .4), (-1.5, 2.6), (-3.9, .8))):
    r = rey(T, i, "happy", x=x, y=y, yaw=-26); L_ = dict(CARGA_, **{"head.turn": -4.0}); r.k(0, L_).k(f1 + 2 * i, dict(CARGA_, **{"head.nod": -26.0, "torso.pitch": -14.0, "head.turn": -22.0}), "back"); [r.k(f, dict(CARGA_, **{"head.nod": -26.0, "torso.pitch": -14.0, "head.turn": -22.0 + 5 * (-1) ** h}), "io") for h, f in enumerate(range(f1 + 2 * i + 5, T.n + 5, 3))]; r.caras = [(0, "happy"), (f1 + 2 * i - 2, "shock"), (f1 + 12 + i, "terror")]; carga(T, i, r, lambda f, x=x, y=y: (x, y, -26, .03 * math.sin(f * 2.2) * (f > f1)))
T.c(0, (-1.6, 18.6, 3.6), (-1.6, 0, 4.0), 42, 0).c(T.n - 1, (.2, 28.5, 2.8), (.1, 0, 5.0), 42, 0, "io")
T = Tramo("n", PLA, NOC); bota(T, 0, -7.5, 24)
for i, (x, y) in enumerate(((2.8, -1.8), (0, .6), (-2.8, -1.6))): r = rey(T, i, "scream", x=x, y=y); corre(r, 0, T.n + 2, (x, y), (x * 1.05, y + .42 * (T.n + 2)), 0, 3, 14, (60, 118)); mueve(T, "regalo#" + PAP[i], lambda f, x=x, y=y, i=i: (x + .8 * (-1) ** i, y + 1.4 + .05 * f, 14 * f, max(0, 3.2 + .55 * f - .055 * f * f), 13 * f if f < 13 else 0, .6)); [T.polvo(f, (x, y + .42 * f - .6, .3)) for f in range(2 + i, T.n, 6)]
T.c(0, (.6, 19.0, 3.6), (0, 0, 4.3), 42, 0).c(T.n - 1, (0, 27.0, 4.0), (0, 5, 4.2), 42, 0, "lin"); T.tiembla = [(0, 30, .08)]
# o: "¿Y mi regalo?" (Pacu esperaba adentro de la bota)
T = Tramo("o", PLA, NOC); bota(T, 0, 0, 14); p = pon(T, "pacu", "sus", x=0, y=.1, z=3.0); p.k(0, dict(QUIETO, **{"larm.raise": 20.0, "rarm.raise": 20.0})).k(7, dict(MUESTRA, **{"larm.raise": 80.0, "rarm.raise": 80.0}), "back", z=6.9); habla(p, 11, T.n + 6, dict(MUESTRA, **{"larm.raise": 84.0, "rarm.raise": 84.0}), 1.6); p.caras = [(0, "neutral")]; charla(p, q(T, 24.05), q(T, 24.6), "talk", "sad", 3)
T.c(0, (.5, 17.0, 8.2), (0, 0, 7.4), 42, 0).c(T.n - 1, (.1, 13.6, 9.4), (0, 0, 8.6), 42, 0, "io")
# p: "Entonces tembló" / q: "todo el pueblo"
T = Tramo("p", PLA, NOC); G = (3, 13, 23); sal = lambda f: max([0] + [1.1 * math.sin(math.pi * (f - g_) / 8) for g_ in G if g_ <= f < g_ + 8]); mueve(T, "bota_gigante", lambda f: (0, 0, 14 + 3 * math.sin(f * 1.3) * (sal(f) > 0), .5 * sal(f), 3 * math.sin(f * 1.9) * (sal(f) > 0), 1.0)); p = pon(T, "pacu", "shock", x=0, y=.1, z=6.9); [p.k(f, dict(SUSTO, **{"larm.raise": 80.0 + 14 * math.sin(f * 1.4), "rarm.raise": 80.0 - 14 * math.sin(f * 1.4), "head.turn": 26 * math.sin(f * .7)}), "lin", z=6.7 + .9 * sal(f)) for f in range(T.n + 2)]; p.caras = [(0, "shock"), (13, "terror")]
for i, (x, y) in enumerate(((5.6, 3.4), (-5.0, 3.8), (-6.8, 1.4))): mueve(T, "regalo#" + PAP[i], lambda f, x=x, y=y, i=i: (x, y, 30 * i + 5 * sal(f), 1.5 * sal(f), 9 * sal(f) * (-1) ** i, .62))
T.c(0, (.3, 18.4, 7.4), (0, 0, 6.8), 42, 0).c(T.n - 1, (0, 16.4, 7.6), (0, 0, 7.2), 42, 0, "lin"); T.tiembla = [(g_, 9, .5) for g_ in G]
def giga(T, cara, **p): return pon(T, "pizza_guy_giga", cara, GIG, alias="giga", **p)
T = Tramo("q", PLA, NOC); f1 = 8; gi = giga(T, "furious", x=-1.0, y=-9.0, z=0); PISA = pose(tp=0, la=(6, 12), ra=(6, 12), rl=(56, 4), ll=(-6, 4)); gi.k(0, PISA).k(f1, pose(tp=4, la=(8, 14), ra=(8, 14), rl=(16, 5), ll=(-10, 5)), "in"); quieto(gi, f1 + 4, T.n + 8, pose(tp=4, la=(8, 14), ra=(8, 14), rl=(16, 5), ll=(-10, 5)))
for i, (n, x, y) in enumerate((("lily", 3.6, 3.6), ("mayor", -4.2, 3.2))): a = pon(T, n, "scream", x=x, y=y); a.k(0, SUSTO).k(f1, SUSTO, "io").k(f1 + 5, FESTEJA, "out", z=2.6).k(f1 + 11, SUSTO, "in", z=0); corre(a, f1 + 13, T.n + 3, (x, y), (x * 1.2, y + 3.4), 0, 3)
[T.polvo(f1, (x, y, .4)) for x, y in ((-3.6, 1.0), (-6.2, -2.0), (.6, .5), (-2, 2.6))]
T.c(0, (1.4, 27.0, 2.4), (-.4, 0, 6.4), 46, 0).c(f1, (1.0, 27.0, 2.2), (-.4, 0, 5.6), 46, 0, "io").c(T.n - 1, (.6, 25.6, 2.0), (-.6, 0, 7.0), 46, 0, "io"); T.tiembla = [(f1, 14, .7)]
# r: "¿Quién tiene mi bota?"
T = Tramo("r", PLA, NOC); gi = giga(T, "enojo_furious", x=0, y=-15.0, z=0); INC = pose(tp=26, hn=6, la=(30, 46), ra=(30, 46), ll=(-10, 6), rl=(14, 6)); gi.k(0, dict(INC, **{"torso.pitch": 8.0})).k(6, INC, "back"); habla(gi, 9, T.n + 6, INC, 1.3); gi.caras = [(0, "enojo_furious")]; charla(gi, 2, q(T, 28.32), "enojo_scream", "enojo_furious", 3)
p = pon(T, "pacu", "terror", x=2.6, y=8.2, yaw=160); T.c(0, (1.2, 25.0, 2.6), (0, -8, 15.5), 44, 0).c(T.n - 1, (.2, 22.0, 2.8), (0, -8, 17.2), 44, 0, "io"); T.tiembla = [(2, 26, .22)]; T.act.pop("pacu"); HELD[T.k].pop("pacu", None)
# s: "Fue mi hermanito"
T = Tramo("s", PLA, NOC); f1 = q(T, 28.72); gi = giga(T, "sus", x=2.0, y=-14.0, z=0); gi.k(0, pose(tp=0, la=(6, 12), ra=(6, 12), ll=(-6, 5), rl=(8, 5))); p = pon(T, "pacu", "terror", x=1.5, y=3.4, yaw=-10); p.k(0, SUSTO).k(f1 + 3, dict(SEN_D, **{"rarm.swing": 88.0, "rarm.raise": 62.0, "head.turn": -8.0}), "back"); quieto(p, f1 + 7, T.n + 6, dict(SEN_D, **{"rarm.swing": 88.0, "rarm.raise": 62.0, "head.turn": -8.0})); p.caras = [(0, "terror")]; charla(p, f1 - 2, q(T, 29.3), "talk", "smug", 3)
f2 = q(T, 29.35); b = bro(T, "happy", x=-1.9, y=4.0, yaw=6); b.k(0, pose(tp=0, la=(8, 14), ra=(96, -8, 20), ll=(3, 6), rl=(-3, 6))); quieto(b, 3, f2 - 1, pose(tp=0, la=(8, 14), ra=(96, -8, 20), ll=(3, 6), rl=(-3, 6))); b.k(f2 + 4, dict(SUSTO, **{"head.turn": 20.0}), "back", z=.5).k(f2 + 7, dict(SUSTO, **{"head.turn": 20.0}), "in", z=0); b.caras = [(0, "happy"), (f2, "shock")]
mueve(T, "caramelo", lambda f: (lambda t: (-2.32 - .5 * t, 5.35 + .5 * t, 10 + 200 * t, max(.02, 1.85 + 3 * t - 14 * t * t), 0, .42))(min(.6, max(0, f - f2) / 24)))
T.c(0, (.6, 20.6, 4.0), (.1, 2, 3.7), 42, 0).c(f2 - 2, (.1, 19.6, 3.8), (-.1, 2, 3.5), 42, 0, "io").c(T.n - 1, (-1.4, 14.0, 3.0), (-1.3, 2, 2.7), 42, 0, "io")
# t: "¿Y vos," / u: "qué zapato dejarías?"
T = Tramo("t", PLA, NOC); gi = giga(T, "sus", x=0, y=-17.0, z=0); gi.k(0, pose(tp=74, hn=-58, la=(60, 40), ra=(60, 40), ll=(-10, 6), rl=(12, 6))); p = pon(T, "pacu", "smug", x=0, y=4.2); p.k(0, QUIETO).k(5, dict(SEN_D, **{"rarm.swing": 96.0, "rarm.raise": 10.0, "torso.pitch": 12.0}), "back"); quieto(p, 9, T.n + 8, dict(SEN_D, **{"rarm.swing": 96.0, "rarm.raise": 10.0, "torso.pitch": 12.0})); p.caras = [(0, "smug")]; charla(p, 2, 9, "talk", "smug", 3); T.c(0, (.4, 17.6, 4.2), (.1, 0, 7.4), 42, 0).c(T.n - 1, (.1, 16.0, 4.2), (0, 0, 7.4), 42, 0, "io")
T = Tramo("u", PLA, NOC); v = .24; p = pon(T, "pacu", "scream", x=1.9, y=1.0); corre(p, 0, T.n + 2, (1.9, 1.0), (1.9, 1.0 + v * (T.n + 2)), 0); p.caras = [(0, "scream")]; b = bro(T, "scream", x=-1.9, y=2.2); corre(b, 0, T.n + 2, (-1.9, 2.2), (-1.9, 2.2 + v * (T.n + 2)), 0, 2)
P_ = 13; gi = giga(T, "furious", x=0, y=-15, z=0); [gi.k(f, pose(tp=42, hn=-26, la=(60, 30), ra=(60, 30), ll=(-14 + 8 * math.sin(f * .3), 4), rl=(46, 4)), "lin", y=-17 + v * f, z=4.2 * abs(math.sin(math.pi * f / P_))) for f in range(T.n + 2)]; gi.caras = [(0, "enojo_furious")]; charla(gi, 2, 50, "enojo_scream", "enojo_furious", 5)
[T.polvo(f, (x, -13 + v * f, .4)) for f in range(P_, T.n, P_) for x in (1, 4)]; [T.polvo(f, (1.9, .4 + v * f, .3)) for f in range(2, T.n, 7)]; T.c(0, (.3, 19.0, 2.8), (0, 0, 7.6), 50, 0).c(T.n - 1, (0, 18.0 + v * T.n, 2.8), (0, v * T.n, 7.6), 50, 0, "lin"); T.tiembla = [(f, 7, .45) for f in range(P_, T.n, P_)]
if __name__ == "__main__": guarda(SALIDA, "reyes")
