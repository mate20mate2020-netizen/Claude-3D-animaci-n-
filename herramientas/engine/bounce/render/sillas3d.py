"""Props del Short "no te levantes de la silla": sillas (asiento a 1.7, el que se sienta mira a +y con la cadera en el origen),
lo que se pasa de una vida a otra (delantal, anteojos, estetoscopio, moño), el tejido, la sopa, las milanesas y la gallina alcaldesa."""
import math, random
import bpy
from bromas3d import _mat, _ob, _eje, _malla, _lathe, _bola, _caja, _aro, _malla_hilo, profe_gallina, CAB, N
from mathutils import Vector as V

ORO, MAD, MAD2 = "#e9b530", "#a9672f", "#7d4820"


def _giro(o, f, r): o.rotation_euler = [math.radians(a) for a in r]; o.keyframe_insert("rotation_euler", frame=f)


# ------------------------------------------------------------------ sillas
def _silla(k, col, osc, ruedas=False):
    """Silla de madera torneada con almohadón de color."""
    b = .42 if ruedas else 0
    for x in (-.85, .85):
        k.cyl(.13, 1.5 - b, (x, 1.05, .75 + b / 2), MAD, r2=.17, sides=14); k.cyl(.13, 1.5 - b, (x, -.8, .75 + b / 2), MAD, r2=.17, sides=14)
        k.cyl(.12, 2.9, (x, -.92, 3.0), MAD, rot=(6, 0, 0), sides=14); k.ball(.18, (x, -1.08, 4.5), MAD)
        k.box((.12, 1.8, .14), (x, .12, .75), MAD2, bevel=.04)
        if ruedas:
            for y in (1.05, -.8): k.cyl(.27, .2, (x, y, .27), "#20242c", rot=(0, 90, 0), sides=20, rough=.4); k.cyl(.12, .24, (x, y, .27), "#cfd6df", rot=(0, 90, 0), sides=14, rough=.25); k.box((.32, .3, .14), (x, y, .56), "#9aa3b0", bevel=.03)
    k.box((1.75, .12, .14), (0, 1.05, .95), MAD2, bevel=.04)
    k.box((2.1, 2.15, .2), (0, .1, 1.45), MAD, bevel=.07)
    k.box((1.95, 1.95, .26), (0, .12, 1.6), col, rough=.92, bevel=.12)
    for x in (-.5, .5): k.ball(.07, (x, .12, 1.74), osc)
    k.box((1.9, .2, .5), (0, -1.08, 4.15), MAD, rot=(6, 0, 0), bevel=.08); k.box((1.7, .14, .3), (0, -.96, 3.1), MAD, rot=(6, 0, 0), bevel=.05)
    for x in (-.42, 0, .42): k.cyl(.07, 1.6, (x, -.95, 2.5), MAD, rot=(6, 0, 0), sides=10)


def silla_roja(k): _silla(k, "#e0413f", "#a32524")
def silla_azul(k): _silla(k, "#3f7fe0", "#2553a3")
def silla_verde(k): _silla(k, "#43b35c", "#23793a")
def silla_amarilla(k): _silla(k, "#f5c02c", "#b5860e")
def silla_rueda_roja(k): _silla(k, "#e0413f", "#a32524", True)
def silla_rueda_azul(k): _silla(k, "#3f7fe0", "#2553a3", True)
def silla_rueda_amarilla(k): _silla(k, "#f5c02c", "#b5860e", True)


def silla_doctor(k):
    """Sillón giratorio de consultorio."""
    c, m, n = "#1f9d94", "#cfd6df", "#23272f"
    for i in range(5):
        a = 2 * math.pi * i / 5 + .3; x, y = math.cos(a), math.sin(a)
        k.box((1.25, .24, .16), (x * .62, y * .62, .36), m, rot=(0, 0, math.degrees(a)), rough=.25, bevel=.05); k.ball(.2, (x * 1.2, y * 1.2, .2), n, rough=.3)
    k.cyl(.13, 1.0, (0, 0, .85), m, sides=16, rough=.2); k.cyl(.26, .4, (0, 0, .6), n, sides=16)
    k.box((2.3, 2.1, .38), (0, .1, 1.5), c, rough=.45, bevel=.16); k.box((2.1, .36, 2.5), (0, -1.0, 3.2), c, rot=(6, 0, 0), rough=.45, bevel=.16)
    k.box((1.4, .32, .7), (0, -1.2, 4.75), c, rot=(6, 0, 0), rough=.45, bevel=.14)
    for z in (2.6, 3.3, 4.0): k.box((1.9, .06, .05), (0, -.80 - (z - 2.6) * .1, z), "#157a73", bevel=.02)
    for s in (-1, 1): k.box((.14, .2, .9), (s * 1.22, -.1, 2.0), m, rough=.25, bevel=.04); k.box((.34, 1.4, .18), (s * 1.22, .1, 2.5), n, bevel=.07)


def silla_boda(k):
    """Silla blanca y dorada de fiesta, con moño atrás y flores."""
    for x in (-.85, .85):
        for y in (1.0, -.8): k.cyl(.1, 1.45, (x, y, .73), ORO, sides=14, rough=.3)
        k.cyl(.1, 3.0, (x, -.92, 3.0), ORO, rot=(6, 0, 0), sides=14, rough=.3); k.ball(.17, (x, -1.08, 4.55), ORO, rough=.3)
    for x in (-.42, 0, .42): k.cyl(.06, 2.6, (x, -.95, 3.0), ORO, rot=(6, 0, 0), sides=10, rough=.3)
    k.box((1.9, .18, .2), (0, -1.08, 4.35), ORO, rot=(6, 0, 0), rough=.3, bevel=.05); k.box((2.1, 2.0, .16), (0, .1, 1.45), ORO, rough=.3, bevel=.05); k.box((1.95, 1.9, .24), (0, .12, 1.6), "#fffaf3", rough=.9, bevel=.11)
    for i, x in enumerate((-.7, -.35, 0, .35, .7)): k.ball(.24, (x, -.95, 4.6 + .08 * (i % 2)), ("#f9a8c9", "#ffffff", "#f472a8")[i % 3], rough=.9)


def _trono(k, viejo=True):
    r, r2 = "#b3202c", "#8a1420"
    k.box((3.6, 3.2, .35), (0, .1, .2), "#6d2a86", bevel=.06); k.box((3.7, 3.3, .1), (0, .1, .1), ORO, rough=.3, bevel=.03)
    for x in (-1.25, 1.25):
        for y in (1.15, -.95): k.cyl(.2, 1.0, (x, y, .85), ORO, r2=.28, sides=16, rough=.3)
        k.box((.44, 2.2, .3), (x * 1.08, .1, 2.75), r, rough=.85, bevel=.12); k.box((.3, .3, 1.3), (x * 1.08, 1.0, 2.0), ORO, rough=.3, bevel=.06); k.ball(.27, (x * 1.08, 1.25, 2.8), ORO, rough=.3)
        k.box((.32, .4, 5.0), (x, -1.1, 3.8), ORO, rough=.3, bevel=.08); k.ball(.32, (x, -1.1, 6.5), ORO, rough=.3)
    k.box((2.6, 2.3, .4), (0, .1, 1.45), r, rough=.9, bevel=.15); k.box((2.3, .3, 3.9), (0, -1.0, 3.9), r, rough=.9, bevel=.12)
    k.cyl(1.25, .34, (0, -1.1, 5.9), ORO, rot=(90, 0, 0), sides=36, rough=.3); k.cyl(1.0, .4, (0, -1.05, 5.9), r2, rot=(90, 0, 0), sides=36, rough=.9)
    for i in range(5): a = math.radians(-60 + 30 * i); k.ball(.15, (1.45 * math.sin(a), -1.1, 5.9 + 1.45 * math.cos(a)), "#4fc3f7" if i % 2 else "#ff5a6a", rough=.1)
    for x in (-.6, 0, .6):
        for z in (3.0, 3.9, 4.8): k.ball(.08, (x, -.83, z), ORO, rough=.3)
    if viejo:                                                              # 30 años sin levantarse: telarañas en las esquinas
        w = _mat("tela", "#f4f6fa", .8, emit=.25)
        for s in (-1, 1):
            c = V((s * 1.45, -.82, 6.2)); P = [c + V((-s * 1.7 * math.sin(a), .25 * math.sin(2 * a), -1.9 * math.cos(a))) for a in [math.radians(v) for v in (0, 22, 45, 68, 90)]]
            for p in P: _ob(_malla_hilo([c, p], [.022, .022], 5), k.root)
            for q in (.3, .52, .75, .95):
                A = [c.lerp(p, q) for p in P]; L = []
                for u, v in zip(A, A[1:]): L += [u, u.lerp(v, .5).lerp(c, .10)]
                L.append(A[-1]); o = _ob(_malla_hilo(L, [.018] * len(L), 5), k.root)
        for o in k.root.children:
            if o.type == "MESH" and o.data.name.startswith("hilo"): o.data.materials.clear(); o.data.materials.append(w)


def trono(k): _trono(k)
def trono_limpio(k): _trono(k, False)


def rollo(k):
    """Rollo de papel con su soporte y una tira larga hasta el piso."""
    k.cyl(.09, 3.9, (-.62, -.1, -1.75), ORO, rough=.3, sides=14); k.cyl(.5, .12, (-.62, -.1, -3.6), ORO, rough=.3, sides=24); k.ball(.15, (-.62, -.1, .25), ORO, rough=.3); k.cyl(.07, 1.4, (0, 0, 0), ORO, rot=(0, 90, 0), sides=12, rough=.3)
    k.cyl(.42, .82, (0, 0, 0), "#ffffff", rot=(0, 90, 0), sides=32, rough=.95, bevel=.03); k.cyl(.14, .86, (0, 0, 0), "#b08a5a", rot=(0, 90, 0), sides=20)
    k.box((.78, .03, 2.2), (0, .42, -1.1), "#ffffff", rough=.95, bevel=0); k.box((.78, 1.3, .03), (0, 1.05, -2.2), "#ffffff", rough=.95, bevel=0)


def mecedora(k):
    """La silla de la abuela: mecedora con almohadón de flores y manta de cuadraditos tejidos."""
    for x in (-1.05, 1.05):
        L = [V((x, 2.3 * math.sin(a), 3.6 - 3.45 * math.cos(a))) for a in [math.radians(-36 + 6 * i) for i in range(13)]]
        for u, v in zip(L, L[1:]): d = v - u; k.box((.2, d.length + .05, .2), tuple((u + v) / 2), MAD2, rot=(math.degrees(math.atan2(d.z, d.y)), 0, 0), bevel=.05)
        k.cyl(.12, 2.3, (x, 1.0, 1.5), MAD, sides=14); k.cyl(.12, 1.4, (x, -.85, 1.1), MAD, sides=14); k.box((.34, 2.3, .16), (x, .12, 2.72), MAD, bevel=.07); k.cyl(.13, 3.5, (x, -1.1, 3.2), MAD, rot=(8, 0, 0), sides=14); k.ball(.2, (x, -1.36, 5.0), MAD)
    k.box((2.2, 2.1, .2), (0, .1, 1.42), MAD, bevel=.06); k.box((2.0, 1.95, .28), (0, .12, 1.58), "#f7a8bd", rough=.95, bevel=.13)
    k.box((2.2, .2, .7), (0, -1.33, 4.7), MAD, rot=(8, 0, 0), bevel=.1)
    for x in (-.6, -.2, .2, .6): k.cyl(.07, 2.6, (x, -1.1, 3.1), MAD, rot=(8, 0, 0), sides=10)
    C = ("#e05263", "#f2b63c", "#4fa7a0", "#6c7fd1", "#f08fb0")
    for i in range(5):                                                       # manta sobre el respaldo
        for j in range(3): k.box((.44, .1, .5), (-.88 + .44 * i, -1.0 - .07 * j, 3.6 + .5 * j), C[(i * 2 + j) % 5], rot=(8, 0, 0), rough=.98, bevel=.03); k.box((.2, .12, .22), (-.88 + .44 * i, -.99 - .07 * j, 3.6 + .5 * j), "#fff6e6", rot=(8, 0, 0), rough=.98, bevel=.03)


# ------------------------------------------------------------------ cosas que se usan puestas (@Torso / @Head: la base va abajo)
def delantal_flores(k):
    c = "#ff9fb8"
    k.box((1.62, .08, 1.5), (0, .56, .72), c, rough=.95, bevel=.04); k.box((1.1, .08, .7), (0, .56, 1.62), c, rough=.95, bevel=.04); k.box((2.08, 1.08, .16), (0, 0, .95), "#ffffff", rough=.95, bevel=.04)
    for s in (-1, 1): k.box((.14, .08, .34), (s * .48, .56, 1.95), "#ffffff", bevel=.02); k.box((.5, .1, .26), (s * .28, -.6, .95), "#ffffff", rot=(0, s * 18, 0), bevel=.05)
    k.box((.8, .06, .46), (0, .62, .38), "#ffffff", rough=.95, bevel=.04)
    for i in range(9): k.ball(.13, (-.8 + .2 * i, .57, .0), "#ffffff", rough=.95)
    for x, z in ((-.55, 1.2), (.55, 1.25), (0, 1.55), (-.6, .55), (.62, .62), (0, 1.15)):
        for a in range(5): k.ball(.055, (x + .08 * math.cos(a * 1.257), .60, z + .08 * math.sin(a * 1.257)), "#ffffff")
        k.ball(.05, (x, .63, z), "#ffd23f")


def anteojos(k):
    """Anteojos redondos de abuela con cadenita."""
    m = _mat("marco_abuela", "#d6336c", .25, coat=1); a = _aro(.255, .045, m); L = _lathe("lente_a", [(.255, 0), (.001, .01)], _mat("lente_a", "#e8f6ff", .02, alpha=.16, coat=1), 24)
    for s in (-1, 1): _ob(a, k.root, (s * .29, .66, .70), (90, 0, 0)); _ob(L, k.root, (s * .29, .67, .70), (-90, 0, 0)); _ob(_caja((.05, .75, .06), m), k.root, (s * .575, .30, .74))
    _ob(_aro(.07, .035, m), k.root, (0, .66, .74), (90, 0, 0), (1, 1, .6))
    for s in (-1, 1):
        for i in range(9): u = i / 8; k.ball(.035, (s * (.61 + .03 * math.sin(math.pi * u)), .55 - 1.0 * u, .70 - .42 * math.sin(math.pi * u)), ORO, rough=.2)


def estetoscopio(k):
    n = _mat("tubo", "#1d2430", .35, coat=.6); P = []
    for i in range(25): a = math.pi * (i / 24); P.append(V((-.62 * math.cos(a), .56 if i in range(2, 23) else .3, 1.75 - .95 * math.sin(a))))
    P = [V((-.62, -.3, 2.02)), V((-.66, .3, 2.02))] + P[1:-1] + [V((.66, .3, 2.02)), V((.62, -.3, 2.02))]
    o = _ob(_malla_hilo(P, [.07] * len(P), 10), k.root); o.data.materials.clear(); o.data.materials.append(n)
    k.cyl(.07, .7, (0, .58, .55), "#1d2430", sides=10); k.cyl(.24, .12, (0, .62, .2), "#d5dbe3", rot=(90, 0, 0), sides=24, rough=.15); k.cyl(.17, .14, (0, .64, .2), "#8fa1b5", rot=(90, 0, 0), sides=24, rough=.2)


def espejo_frente(k):
    k.cyl(.665, .16, (0, 0, .98), "#f8fafc", sides=36); k.cyl(.26, .07, (0, .70, 1.06), "#dfe8f2", rot=(80, 0, 0), sides=28, rough=.08); k.cyl(.08, .09, (0, .72, 1.06), "#394556", rot=(80, 0, 0), sides=16)


def monio(k):
    """Moño de novio y flor en la solapa."""
    for s in (-1, 1): k.cyl(.26, .42, (s * .24, .58, 1.80), "#d81f3a", r2=.07, rot=(0, -s * 90, 0), sides=4, rough=.6)
    k.box((.16, .16, .18), (0, .60, 1.80), "#a3142a", bevel=.04)
    for a in range(6): k.ball(.09, (.58 + .10 * math.cos(a * 1.047), .58, 1.35 + .10 * math.sin(a * 1.047)), "#ffffff", rough=.9)
    k.ball(.07, (.58, .64, 1.35), "#ffd23f")


def galera(k):
    k.cyl(.95, .1, (0, 0, 1.1), "#16181f", sides=36); k.cyl(.62, 1.0, (0, 0, 1.62), "#16181f", r2=.68, sides=36); k.cyl(.66, .2, (0, 0, 1.26), "#d81f3a", sides=36)


def velo(k):
    """Velo de novia con coronita de flores."""
    m = _mat("tul", "#ffffff", .9, alpha=.72, emit=.12); n, vs, fs = 18, [], []
    for j in range(9):
        z = 1.42 - .42 * j; r = (.30, .74, .86, .95, 1.04, 1.13, 1.22, 1.32, 1.42)[j]
        for i in range(n + 1): a = math.radians(-200 + 220 * i / n); q = r * (1 + .05 * math.sin(i * 2.3)); vs.append((q * math.cos(a), q * math.sin(a) - .06 * j, z))
    for j in range(8):
        for i in range(n): a = j * (n + 1) + i; fs.append((a, a + 1, a + n + 2, a + n + 1))
    _ob(_malla("tul", vs, fs, m), k.root)
    for i in range(13): a = math.radians(-10 + 200 * i / 12); k.ball(.13, (.72 * math.cos(a), .68 * math.sin(a), 1.12), ("#ffffff", "#f9a8c9", "#f472a8")[i % 3], rough=.9)


def bolsa_hielo(k):
    """Bolsa de hielo arriba de la cabeza y termómetro en la boca."""
    _ob(_bola("bolsa", _mat("bolsa", "#58b6f2", .45, coat=.3)), k.root, (0, .02, 1.34), sc=(.62, .6, .30)); k.cyl(.17, .22, (0, .02, 1.68), "#e23b4a", sides=20); k.cyl(.24, .08, (0, .02, 1.62), "#ffffff", sides=20)
    k.cyl(.05, .75, (.34, .92, .34), "#ffffff", rot=(-78, 0, -18), sides=12, rough=.15); k.cyl(.03, .5, (.35, .97, .38), "#e21d2f", rot=(-78, 0, -18), sides=8); k.ball(.08, (.47, 1.28, .42), "#e21d2f", rough=.2)


def frazada(k):
    """Frazada sobre las piernas del que está sentado (va suelta, en el mismo lugar que la silla)."""
    C = ("#5b8def", "#ffffff")
    for i in range(6): k.box((2.5, .36, .16), (0, .72 + .34 * i, 2.76), C[i % 2], rough=.98, bevel=.05)
    for s in (-1, 1):
        for i in range(6): k.box((.14, .36, 1.3), (s * 1.24, .72 + .34 * i, 2.12), C[i % 2], rough=.98, bevel=.05)
    for i in range(6): k.box((.40, .14, 1.0), (-1.03 + .41 * i, 2.72, 2.28), C[1 - i % 2] if i % 2 else C[0], rough=.98, bevel=.05)


# ------------------------------------------------------------------ el tejido
def _tejido(k, largo, vel=1.0):
    """Va en el torso (@Torso): agujas que se mueven delante de las manos y la bufanda que cuelga."""
    C = ("#e05263", "#ffd9a0"); g = _eje(k.root, (0, 1.75, .95))
    for i in range(largo):
        z, y = (-.16 - .16 * i, 0) if i < 4 else (-.8 - .02 * (i % 2), .0 + .24 * (i - 3)) if i < 9 else (-.8 - .2 * (i - 8), 1.3)
        _ob(_caja((1.0, .13, .19) if i < 4 or i >= 9 else (1.0, .25, .12), _mat("lana%d" % (i // 2 % 2), C[i // 2 % 2], .98)), g, (0, y, z))
    pt = _mat("punto", "#fff3dc", .98)
    for i in range(6): _ob(_bola("punto", pt, 1, 8), g, (-.4 + .16 * i, 0, 0), sc=(.09, .10, .10))
    for s in (-1, 1):
        a = _eje(g, (s * .42, .05, .0)); me = _lathe("aguja", [(.001, -.9), (.05, -.8), (.05, .75), (.001, .95)], _mat("aguja", "#c9d2de", .15, coat=1), 10); _ob(me, a, (0, 0, 0), (0, -s * 58, 0)); _ob(_bola("tope", _mat("tope", "#3f7fe0", .3)), a, (s * .76, 0, -.48), sc=(.11,) * 3)
        if vel:
            for f in range(1, N, 2): _giro(a, f, (14 * math.sin(f * .9 * vel + (s > 0) * math.pi), 20 * math.sin(f * .9 * vel + (s > 0) * math.pi), 0))


def tejido(k): _tejido(k, 6)
def tejido_largo(k): _tejido(k, 13)
def tejido_quieto(k): _tejido(k, 13, 0)


def ovillo(k):
    c = "#e05263"; k.ball(.5, (0, 0, .5), c, rough=.98)
    for i in range(9): k.torus(.485, .05, (0, 0, .5), ("#e05263", "#c23d4f")[i % 2], rot=(40 * i, 25 * i, 0), rough=.98)


# ------------------------------------------------------------------ objetos
def sopa(k):
    """Sopa de fideos bien caliente, en las dos manos (@Torso)."""
    g = _eje(k.root, (0, 1.75, .55)); b = _lathe("bol", [(.001, 0), (.45, 0), (.5, .08), (.85, .55), (.92, .72), (.86, .72), (.8, .58), (.001, .56)], _mat("bol", "#4f86e8", .2, coat=1), 36); _ob(b, g); _ob(_lathe("caldo", [(.83, .60), (.001, .61)], _mat("caldo", "#f2a33a", .08, coat=1), 32), g)
    R = random.Random(4)
    for i in range(12): a, r = R.uniform(0, 6.28), R.uniform(.05, .6); _ob(_aro(.12, .035, _mat("fideo", "#ffe9a8", .6)), g, (r * math.cos(a), r * math.sin(a), .63), (R.uniform(-20, 20), R.uniform(-20, 20), 0))
    for i in range(6): a, r = R.uniform(0, 6.28), R.uniform(.1, .6); _ob(_caja((.14, .14, .08), _mat("zana%d" % (i % 2), ("#ff7a2f", "#58b04a")[i % 2], .5)), g, (r * math.cos(a), r * math.sin(a), .64), (0, 0, 40 * i))
    v = _mat("vapor", "#ffffff", 1, alpha=.22, emit=.4)
    for i in range(7):
        o = _ob(_bola("vapor", v, 1, 14), g)
        for f in range(1, N, 3): u = ((f + 17 * i) % 60) / 60; o.location = (.28 * math.sin(i * 2 + u * 5), .15 * math.cos(i * 3 + u * 4), .75 + 1.0 * u); s = .04 + .17 * math.sin(math.pi * u); o.scale = (s, s, s * 1.2); o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)


def milanesa(k):
    """Plato con milanesa dorada, papas fritas y limón."""
    _ob(_lathe("plato", [(.001, 0), (.7, 0), (1.15, .14), (1.2, .2), (1.1, .19), (.75, .08), (.001, .08)], _mat("losa", "#ffffff", .15, coat=1), 40), k.root)
    R = random.Random(5); vs = [(0, 0, .30)]; n = 26
    for r_, z in ((.55, .33), (.9, .27), (.95, .15), (.8, .08)):
        for i in range(n): a = 2 * math.pi * i / n; q = r_ * (1 + .09 * math.sin(3 * a + 1) + .05 * math.sin(7 * a)); vs.append((q * .92 * math.cos(a) - .1, q * .66 * math.sin(a) + .1, z + R.uniform(-.018, .018)))
    fs = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for j in range(3): fs += [(1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n) for i in range(n)]
    _ob(_malla("mila", vs, fs, _mat("mila", "#d18a2c", .8)), k.root)
    mg = [_bola("miga", _mat("miga%d" % i, c, .85), 1, 8) for i, c in enumerate(("#e8a83f", "#b56a1c", "#f3c062"))]
    for i in range(90): a, r = R.uniform(0, 6.28), math.sqrt(R.random()) * .88; s = R.uniform(.03, .06); _ob(mg[i % 3], k.root, (r * .92 * math.cos(a) - .1, r * .66 * math.sin(a) + .1, .33 - .07 * r * r), sc=(s, s, s * .6))
    for i in range(12): k.box((.11, .55, .11), (.35 + .06 * (i % 5), -.55 + .07 * (i % 3), .2 + .07 * (i // 4)), "#ffd34d", rot=(6 * (i % 3), 0, 35 * i), rough=.6, bevel=.02)
    k.cyl(.24, .07, (-.45, .25, .40), "#ffe14a", rot=(12, 0, 0), sides=24); k.cyl(.19, .08, (-.45, .25, .405), "#fff4a8", rot=(12, 0, 0), sides=24)


def mesa_mantel(k):
    """Mesa larga con mantel a cuadros (tapa a 2.9)."""
    for x in (-3.6, 3.6):
        for y in (-1.1, 1.1): k.cyl(.2, 2.7, (x, y, 1.35), MAD, sides=14)
    k.box((8.8, 3.5, .2), (0, 0, 2.78), MAD, bevel=.05)
    for i in range(18):
        for j in range(8): k.box((.5, .46, .06), (-4.25 + .5 * i, -1.61 + .46 * j, 2.91), ("#e0413f", "#ffffff", "#f3a09f")[0 if (i % 2 and j % 2) else 1 if not (i % 2 or j % 2) else 2], rough=.95, bevel=0)
        for s in (-1, 1): k.box((.5, .05, .8), (-4.25 + .5 * i, s * 1.84, 2.54), ("#e0413f", "#ffffff")[i % 2], rough=.95, bevel=0)


def billetes(k):
    """Abanico de billetes en la mano."""
    for i in range(5): a = -36 + 18 * i; k.box((.62, .04, 1.25), (.62 * math.sin(math.radians(a)), .03 * i, .62 * math.cos(math.radians(a)) + .1), ("#5fbf6a", "#7fd38a")[i % 2], rot=(0, a, 0), rough=.8, bevel=.02); k.cyl(.17, .05, (.75 * math.sin(math.radians(a)), .03 * i + .01, .75 * math.cos(math.radians(a)) + .1), "#e6ffe4", rot=(90, 0, 0), sides=20, bevel=0)


def pluma(k):
    """Pluma para hacer cosquillas."""
    vs, fs = [], []
    for i in range(15): u = i / 14; w = .34 * math.sin(math.pi * min(1, .12 + u * .9)) ** .7; y = .35 * u * u; z = .5 + 1.7 * u; vs += [(-w, y - .04, z + .1), (0, y, z), (w, y - .04, z + .1)]
    for i in range(14): a = 3 * i; fs += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]
    _ob(_malla("pluma_c", vs, fs, _mat("pluma_c", "#ff6fb1", .9, emit=.1)), k.root)
    for i in range(12): u = i / 12; k.box((.05, .05, .19), (0, .35 * u * u + .02, .35 + 1.75 * u), "#ffffff", bevel=.01)


def bandeja(k):
    k.cyl(1.0, .08, (0, 0, .04), "#d5dbe3", sides=36, rough=.12); k.torus(1.0, .05, (0, 0, .09), "#eef2f7", rough=.12)
    for x, y in ((-.4, .2), (.35, .3), (0, -.4)): k.cyl(.2, .5, (x, y, .5), "#fff0b8", r2=.26, sides=20, rough=.05); k.cyl(.03, .3, (x, y, .2), "#eef2f7", sides=8); k.cyl(.17, .03, (x, y, .1), "#eef2f7", sides=16)


def _pared(k, h, m):
    from proplib import _reloj
    _reloj(k, 0, 1.3, h, m, 0)


def reloj_1155(k): _pared(k, -2.5, -30)
def reloj_12(k): _pared(k, 0, 0)


def reloj_pared(k):
    """Reloj a las 23:59 con segundero que corre."""
    _pared(k, -.5, -6); g = _eje(k.root, (0, .42, 0)); _ob(_caja((.05, .05, 1.1), _mat("segundero", "#e21d2f", .4, emit=.3)), g, (0, 0, .45))
    for f in range(1, N, 6): _giro(g, f, (0, -24 * (f // 6), 0)); _giro(g, f + 4, (0, -24 * (f // 6), 0))


def olorcito(k):
    """Olor de milanesa: cinta dorada que ondula desde +x hasta el origen."""
    m = _mat("olor", "#ffc23d", .9, alpha=.62, emit=.9); n = 46
    for q in range(2):
        vs = [(9 * i / n, 0, 0) for i in range(n + 1) for _ in (0, 1)]; me = _malla("olor", vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], m); o = _ob(me, k.root); o.shape_key_add(name="b"); K = []
        for s in range(8):
            sk = o.shape_key_add(name=str(s)); K.append(sk)
            for i in range(n + 1):
                u = i / n; c = .42 * math.sin(u * 11 + 2 * math.pi * s / 8 + q * 1.4) * (.35 + u) + q * .5 - .2; w = .20 * math.sin(math.pi * min(1, u * 1.05 + .02)) ** .6
                sk.data[2 * i].co = (9 * u, .1 * q, c - w); sk.data[2 * i + 1].co = (9 * u, .1 * q, c + w)
        for f in range(1, N, 4):
            for s, sk in enumerate(K): sk.value = float((f // 4) % 8 == s); sk.keyframe_insert("value", frame=f)


def lamparita(k):
    """Foco de idea."""
    k.ball(.62, (0, 0, 1.0), "#ffe45c", rough=.1, emit=2.2); k.cyl(.3, .5, (0, 0, .28), "#cfd6df", r2=.36, sides=20, rough=.25)
    for i in range(8): a = i * math.pi / 4; k.box((.12, .12, .42), (1.05 * math.cos(a), 0, 1.0 + 1.05 * math.sin(a)), "#fff2a0", rot=(0, 90 - math.degrees(a), 0), emit=2.2, bevel=.03)


def gallina(k): profe_gallina(k, False)


def gallina_alcaldesa(k):
    """La gallina con galera y banda de alcaldesa."""
    ca = profe_gallina(k, False); cx, cy, cz = CAB; g = _eje(ca, (cx, cy - .62, cz + .62)); n, r = _mat("galera", "#5b2a86", .55), _mat("cinta_g", "#ffd23f", .4)
    _ob(_lathe("ala_g", [(.001, 0), (.82, 0), (.86, .05), (.82, .1), (.001, .1)], n, 36), g); _ob(_lathe("copa_g", [(.52, .05), (.50, .5), (.58, 1.15), (.55, 1.22), (.001, 1.22)], n, 36), g); _ob(_lathe("cinta_g", [(.535, .1), (.525, .32), (.50, .32)], r, 36), g); g.rotation_euler = (math.radians(-6), math.radians(9), 0)


BUILDERS = {n: f for n, f in list(globals().items()) if callable(f) and getattr(f, "__module__", "") == __name__ and not n.startswith("_")}
