"""Short "En este pueblo, si te levantás de tu silla, el que se sienta se queda con tu vida", por tramos (mismo sistema que coreo_inocentes.py).
Uso (desde town-story-engine): python3 ../herramientas/coreo_silla.py <carpeta>. Cámara del lado +y; +x es la izquierda de la pantalla."""
import json, math, os, random, sys
SALIDA = sys.argv[1]
from coreo_pelea import Tr, Tramo as _Tramo, pose, EASE

PLAZA, ESCUELA, CALLE, LILA, PARQUE, COCINA, MEDICO, COMEDOR = "plaza_pueblo", "school_front", "calle_verde", "calle_lila", "parque_pueblo", "cocina", "doctor_office", "dining_room"
SEG = dict(a=0, b=4.82, c=6.95, c2=8.55, d=9.9, e=11.65, f=14.1, g=16.28, h=17.65, i=19.13, j=22.08, k=23.48, l=25.0, m=29.9, n=31.3, n2=32.2, o=34.5, p=36.62, q=37.75, r=39.37, s=42.85, t=45.75, u=48.47, v=50.2, w=52.13,
           x=54.45, y=56.05, z=59.63, A=62.0, B=64.02, C=65.8, D=67.1, E=68.6, F=70.07, G=71.26, H=73.79, I=77.18, J=79.09, K=81.46, L=85.0, M=86.78, N=89.07, O=92.07, fin=93.21)
CORTES = {k: round(v * 24) for k, v in SEG.items()}
_K = list(CORTES)
E, HELD = {}, {}
def carpeta(k): return k if k.islower() else "z" + k.lower()               # A..O van en za..zo
def Tramo(k, fondo, look=None): T = E[k] = _Tramo(CORTES[_K[_K.index(k) + 1]] - CORTES[k], fondo); T.k = k; T.look = look; HELD[k] = {}; return T
def q(T, seg): return round(seg * 24) - CORTES[T.k]                        # segundo de la voz -> cuadro dentro del tramo
def pon(T, n, cara="neutral", lleva=(), alias=None, **p):
    al = alias or n; a = T.act[al] = Tr(n, **p); a.caras = [(0, cara)]
    if lleva: HELD[T.k][al] = [[w, 0, 999] for w in lleva]
    return a
def obj(T, prop, pos, yaw=0, scale=1.0, path=None, vis=None, **k): T.props.append(dict(k, **dict(dict(kind="lib"), **k), prop=prop, pos=list(pos), yaw=yaw, scale=scale, **({"path": path} if path else {}), **({"vis": vis} if vis else {})))
def charla(a, f0, f1, c="talk", b="neutral", paso=4): a.caras += [(f, c if i % 2 == 0 else b) for i, f in enumerate(range(f0, f1, paso))] + [(f1, b)]; a.caras.sort(key=lambda v: v[0])
def quieto(a, f0, f1, base, fase=0, amp=2.5, **p):
    for i, f in enumerate(range(f0, f1, 9)): a.k(f, dict(base, **{"torso.pitch": base["torso.pitch"] + amp * .5 * (-1) ** (i + fase), "head.tilt": base["head.tilt"] + amp * (-1) ** (i // 2 + fase)}), "io", **p)
def habla(a, f0, f1, base, amp=1.0, **p):
    for i, f in enumerate(range(f0, f1, 6)): a.k(f, dict(base, **{"head.nod": base["head.nod"] + amp * (5 if i % 2 else -4), "head.tilt": base["head.tilt"] + amp * (3 if i % 4 < 2 else -3)}), "io", **p)
def camina(a, f0, f1, p0, p1, yaw, base, paso=7, z=0):
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0); s = math.sin((f - f0) * math.pi / paso)
        a.k(f, dict(base, **{"lleg.swing": 34 * s, "rleg.swing": -34 * s, "larm.swing": base["larm.swing"] - 14 * s}), "lin", x=p0[0] + (p1[0] - p0[0]) * u, y=p0[1] + (p1[1] - p0[1]) * u, z=z + .12 * abs(s), yaw=yaw)
def poof(T, f, x, y, z=4, s=2.6, col=None):
    T.e(f, "chispas", pos=(x, y + .9, z), s=s, frames=14, n=16, seed=f + 3); T.e(f, "corona", pos=(x, y, 0), s=s * 1.3, frames=9)
    for d in (-.7, .7): T.polvo(f, (x + d, y + .6, 2.2))

H0 = 1.72                                                                 # altura del asiento: la parte de abajo de las piernas apoya ahí
def sen(tp=0, hn=0, ht=0, hl=0, la=(34, 6), ra=(34, 6), tw=0): return pose(tp=tp, hn=hn, ht=ht, hl=hl, la=la, ra=ra, tw=tw, ll=(90 + tp, 2), rl=(90 + tp, 2))
SEN = sen(); S_MANOS = sen(4, -4, la=(62, 22), ra=(62, 22)); S_SEN = sen(4, la=(30, 8), ra=(96, 4, 8)); S_SUSTO = sen(-10, -10, la=(80, 50, 10), ra=(80, 50, 10)); S_FEST = sen(-4, -10, la=(8, 140), ra=(8, 140)); S_JARRA = sen(-2, 2, la=(-8, 40, 60), ra=(-8, 40, 60)); S_TEJE = sen(5, 16, la=(76, -16, 16), ra=(76, -16, 16)); S_EMP = sen(14, -8, la=(96, 2), ra=(96, 2))
QUIETO = pose(tp=0, la=(6, 10), ra=(6, 10), ll=(3, 6), rl=(-3, 6)); SUSTO = pose(tp=-14, hn=-12, la=(60, 60, 20), ra=(60, 60, 20), ll=(16, 8), rl=(-12, 10)); FESTEJA = pose(tp=-6, hn=-10, la=(8, 142), ra=(8, 142), ll=(8, 10), rl=(-8, 10))
LLEVA = pose(tp=2, hn=2, la=(72, -10, 14), ra=(72, -10, 14), ll=(3, 5), rl=(-3, 5)); BAILA = pose(tp=-2, la=(20, 100), ra=(20, 100), ll=(6, 10), rl=(-6, 10)); LLORA = pose(tp=8, hn=-14, la=(16, 14), ra=(16, 14), ll=(4, 7), rl=(-4, 7))
def silla(T, prop, x, y, yaw=0, **k): obj(T, prop, (x, y, 0), yaw, **k)
def sentado(T, n, prop, x, y, yaw=0, cara="neutral", base=SEN, lleva=(), alias=None, fase=0, vivo=True, **k):
    a = pon(T, n, cara, lleva, alias, x=x, y=y, z=H0, yaw=yaw)
    if prop: silla(T, prop, x, y, yaw, **k)
    if vivo: quieto(a, 0, T.n + 4, base, fase)
    return a
def rueda(T, n, prop, fn, cara="joy", lleva=(), alias=None, brazos=(50, 20), rema=True, dentro=0):
    """Va rodando sentado: fn(cuadro) -> (x, y, yaw). Patalea para darse envión."""
    a = pon(T, n, cara, lleva, alias, x=fn(0)[0], y=fn(0)[1], z=H0, yaw=fn(0)[2])
    for f in range(0, T.n + 1, 2):
        s = math.sin(f * .75 + dentro); x, y, w = fn(f); a.k(f, dict(sen(8 + 5 * s * rema, -6 - 4 * s * rema, la=(brazos[0] + 26 * s * rema, brazos[1]), ra=(brazos[0] - 26 * s * rema, brazos[1])), **({"lleg.swing": 78 + 16 * s, "rleg.swing": 78 - 16 * s} if rema else {})), "lin", x=x, y=y, z=H0 + .1, yaw=w)
    obj(T, prop, (*fn(0)[:2], 0), fn(0)[2], path=[[f / 24, *fn(f), 0, 0, 1] for f in range(T.n)]); return a
def parate(a, f, x, y, base=QUIETO, d=9, salto=.7, yaw=None):              # se levanta hacia (x, y)
    x0, y0 = a.last["x"], a.last["y"]; k = {} if yaw is None else dict(yaw=yaw)
    a.k(f, dict(SEN, **{"torso.pitch": 18.0, "lleg.swing": 104.0, "rleg.swing": 104.0}), "io").k(f + d // 2, base, "out", x=x0 + (x - x0) * .6, y=y0 + (y - y0) * .6, z=H0 * .5 + salto, **k).k(f + d, base, "in", x=x, y=y, z=0)
def sentate(a, f, x, y, base=SEN, yaw=0, d=10, alto=1.5):                  # salta desde donde está y cae en la silla
    x0, y0, z0 = a.last["x"], a.last["y"], a.last["z"]
    for i in range(d + 1): u = i / d; a.k(f + i, dict(FESTEJA) if i < d * .6 else base, "lin" if i else "io", x=x0 + (x - x0) * u, y=y0 + (y - y0) * u, z=z0 + (H0 - z0) * u + alto * 4 * u * (1 - u), yaw=yaw)
    a.k(f + d + 3, dict(base, **{"torso.pitch": base["torso.pitch"] + 8, "head.nod": base["head.nod"] + 10}), "out").k(f + d + 8, base, "back")
def mece(T, f0=0, amp=7, vel=.16, x=0, y=0, yaw=0): obj(T, "mecedora", (x, y, 0), yaw, path=[[f / 24, x, y, yaw, 0, amp * math.sin(f * vel) * min(1, max(0, (f - f0) / 5)), 1] for f in range(T.n)])
ABU = ("delantal_flores@Torso", "anteojos@Head")
def cocina_reloj(T, prop="reloj_1155"): obj(T, prop, (4.4, -9.0, 8.3), 0, .95)

# -------- a: "En este pueblo, si te levantás de tu silla, el que se sienta se queda con tu vida"
def base_loop(T): return sentado(T, "pacu", "silla_roja", 1.75, 7.4, 14, "smug", vivo=False)
CAM0 = ((.1, 25.6, 5.3), (-.1, 4.4, 4.6), 42)
T = Tramo("a", PLAZA); p = base_loop(T); p.k(0, S_MANOS); habla(p, 3, 44, S_MANOS); p.k(50, sen(4, -2, ht=-34, ra=(92, 20), la=(30, 8)), "back"); quieto(p, 54, 88, sen(4, -2, ht=-34, ra=(92, 20), la=(30, 8))); p.k(92, dict(S_MANOS, **{"head.turn": 0.0}), "back"); quieto(p, 96, 118, S_MANOS); charla(p, 1, 53, "talk", "smug", 5); charla(p, 62, 111, "talk", "smug", 5)
j = sentado(T, "jax", "silla_azul", -1.9, 4.2, -8, "happy", vivo=False); j.k(0, SEN).k(16, SEN); parate(j, 20, -3.9, 5.2, FESTEJA); quieto(j, 32, 58, FESTEJA); j.k(66, dict(QUIETO, **{"head.turn": 60.0}), "io", yaw=20).k(84, dict(QUIETO, **{"head.turn": 60.0})).k(90, SUSTO, "back", yaw=30); quieto(j, 94, 118, SUSTO, 0, 5); j.caras = [(0, "happy"), (30, "joy"), (62, "sus"), (87, "scream")]
g = pon(T, "zoe", "grin", x=-6.5, y=3.4, yaw=-60); camina(g, 38, 56, (-6.8, 3.0), (-3.4, 2.6), -80, QUIETO, 4); sentate(g, 57, -1.9, 4.2, S_JARRA, -8); g.no = [(86, 999)]; g.caras = [(0, "grin"), (66, "smug")]
j2 = pon(T, "jax", "smug", alias="jax2", x=-1.9, y=4.2, z=H0, yaw=-8); j2.no = [(0, 86)]; quieto(j2, 0, 118, S_JARRA, 0, 5); poof(T, 85, -1.9, 4.2, 4.2, 2.4)
for i, (n, c, x) in enumerate((("mia", "silla_amarilla", 4.4), ("kai", "silla_verde", 1.2))): sentado(T, n, c, x, -.5, 8 if x > 2 else 0, "happy", fase=i)
T.c(0, *CAM0).c(44, (-.2, 24.8, 5.1), (-.5, 4.4, 4.6), 42, 0, "lin").c(60, (-1.0, 22.0, 4.9), (-1.5, 4.2, 4.6), 42, 0, "io").c(84, (-1.2, 21.0, 4.8), (-1.7, 4.2, 4.6), 42, 0, "lin").c(90, (-.9, 23.6, 5.0), (-1.2, 4.2, 4.6), 42, 3, "out").c(T.n - 1, (-.8, 22.6, 4.9), (-1.2, 4.2, 4.6), 42, 0, "lin"); T.tiembla = [(85, 7, .2)]

# -------- b: "El doctor se paró a buscar una curita"
T = Tramo("b", MEDICO); d = sentado(T, "doctor", "silla_doctor", -1.7, 1.6, -26, "happy", lleva=("estetoscopio@Torso", "espejo_frente@Head"), vivo=False); d.k(0, S_MANOS).k(6, S_MANOS); parate(d, 9, -3.0, 3.0, dict(QUIETO, **{"rarm.raise": 120.0}), yaw=-70); camina(d, 20, 52, (-3.0, 3.0), (-8.2, 1.0), 100, QUIETO, 5); d.caras = [(0, "happy")]; charla(d, 2, 20, "talk", "happy")
g = sentado(T, "gary", "silla_roja", 1.7, 1.6, 26, "worried", sen(6, 8, la=(70, 0, 20), ra=(20, 8))); g.caras += [(26, "sus"), (38, "smug")]; g.k(34, sen(8, 0, ht=30), "io").k(48, sen(10, 0, ht=30), "io")
T.c(0, (.4, 18.6, 5.0), (0, 1.5, 4.4), 42, 0).c(T.n - 1, (-.2, 16.6, 4.8), (-.1, 1.5, 4.4), 42, 0, "lin")
# -------- c: "Se sentó el paciente" (cae en 13, se transforma en 20)
T = Tramo("c", MEDICO); g = pon(T, "gary", "grin", x=1.7, y=2.4, yaw=26); silla(T, "silla_roja", 1.7, 1.6, 26); silla(T, "silla_doctor", -1.0, 1.6, -4); HELD["c"]["gary"] = [["estetoscopio@Torso", 21 / 24, 999], ["espejo_frente@Head", 21 / 24, 999]]
g.k(0, QUIETO, z=.5); sentate(g, 2, -1.0, 1.6, S_JARRA, -4); quieto(g, 22, 44, S_JARRA, 0, 6); g.caras = [(0, "grin"), (14, "smug"), (28, "joy")]; poof(T, 20, -1.0, 1.6)
T.c(0, (.3, 17.5, 4.8), (.2, 1.5, 4.5), 42, 0).c(14, (-.3, 16.2, 4.6), (-.5, 1.5, 4.5), 42, 0, "io").c(T.n - 1, (-.8, 11.6, 4.6), (-1.0, 1.5, 4.8), 42, 0, "io"); T.tiembla = [(12, 5, .2)]
# -------- c2: "¡Ahora opera él!": el doctor acostado en la camilla
T = Tramo("c2", MEDICO); obj(T, "exam_bed", (1.1, .6, 0), 90, 1.0); g = sentado(T, "gary", "silla_doctor", -2.0, 2.4, -58, "evil", lleva=("estetoscopio@Torso", "espejo_frente@Head", "bisturi"), vivo=False)
for i, f in enumerate(range(0, 40, 5)): g.k(f, sen(10, 0, la=(60, 20), ra=(112 - 26 * (i % 2), 10)), "io")
charla(g, 0, 28, "joy", "evil", 4); d = pon(T, "doctor", "scream", ("estetoscopio@Torso",), x=1.2, y=.8, z=2.9, yaw=0)
for i, f in enumerate(range(0, 40, 3)): d.k(f, sen(-10, -8, ht=-36 + 10 * (-1) ** i, la=(120, 30 + 20 * (i % 2)), ra=(120, 50 - 20 * (i % 2))), "io")
T.c(0, (.4, 15.0, 5.8), (-.2, 1.2, 5.0), 42, 4).c(T.n - 1, (.1, 13.2, 5.6), (-.2, 1.2, 5.2), 42, -2, "lin"); T.tiembla = [(0, 30, .08)]

# -------- d: "El novio se levantó a bailar"
def boda(T): obj(T, "wedding_arch", (0, .2, 0), 0, 1.25); silla(T, "silla_boda", 1.55, 3.2, 8); silla(T, "silla_boda", -1.55, 3.2, -8)
T = Tramo("d", PLAZA); boda(T); n = pon(T, "novio", "joy", ("monio@Torso",), x=1.55, y=3.2, z=H0, yaw=8); b = sentado(T, "lily", None, -1.55, 3.2, -8, "love", sen(2, ht=22, la=(60, 0, 20), ra=(60, 0, 20)), ("velo@Head",)); n.k(0, S_FEST); parate(n, 7, 3.0, 5.6, BAILA)
for i, f in enumerate(range(18, 48, 4)): n.k(f, dict(BAILA, **{"larm.raise": 150.0 - 70 * (i % 2), "rarm.raise": 80.0 + 70 * (i % 2), "torso.roll": 12.0 * (-1) ** i, "head.tilt": 14.0 * (-1) ** i}), "io", yaw=8 + 24 * (-1) ** i, z=.5 * (i % 2), x=3.0 + .4 * (i % 2))
b.caras += [(16, "sus")]; T.c(0, (-.1, 24.0, 5.0), (0, 3, 4.9), 42, 0).c(T.n - 1, (.7, 23.4, 5.0), (.6, 3.4, 4.9), 42, 0, "lin")
# -------- e: "Se sentó el mozo. ¡Y se casó el mozo!" (cae en 13; casamiento en 25)
T = Tramo("e", PLAZA); boda(T); m = pon(T, "mozo", "grin", ("delantal@Torso",), x=5.4, y=4.6, yaw=70); HELD["e"]["mozo"] = [["delantal@Torso", 0, 26 / 24], ["monio@Torso", 26 / 24, 999]]; b = sentado(T, "lily", None, -1.55, 3.2, -8, "sus", SEN, ("velo@Head",), vivo=False)
camina(m, 0, 4, (5.0, 4.6), (4.2, 4.4), 80, QUIETO, 4); sentate(m, 5, 1.55, 3.2, SEN, 8, 9); m.k(24, sen(ht=-30)).k(28, S_FEST, "back"); quieto(m, 32, 62, S_FEST, 0, 6); m.caras = [(0, "grin"), (15, "smug"), (26, "joy"), (44, "love")]
b.k(0, SEN).k(12, sen(ht=34), "io").k(24, sen(ht=34)).k(29, sen(2, ht=24, la=(8, 140), ra=(8, 140)), "back"); quieto(b, 33, 62, S_FEST, 1, 6); b.caras = [(0, "sus"), (13, "shock"), (27, "love")]
n = pon(T, "novio", "joy", ("monio@Torso",), x=3.7, y=5.4, yaw=30); quieto(n, 0, 20, BAILA, 0, 12); n.k(25, dict(QUIETO, **{"head.turn": 60.0}), "io").k(32, SUSTO, "back", yaw=100); quieto(n, 36, 62, SUSTO, 0, 7); n.caras = [(0, "joy"), (22, "sus"), (30, "scream")]
poof(T, 26, 1.55, 3.2); obj(T, "confeti", (0, 3, 0), vis=[[0, False], [26 / 24, True]])
T.c(0, (1.0, 24.0, 5.0), (.8, 3.2, 4.8), 42, 0).c(22, (.6, 22.0, 4.8), (.6, 3.2, 4.8), 42, 0, "lin").c(29, (.8, 25.0, 5.0), (.8, 3.2, 5.0), 42, 4, "out").c(T.n - 1, (.6, 23.6, 4.9), (.7, 3.2, 5.0), 42, 0, "lin"); T.tiembla = [(14, 5, .15), (26, 7, .2)]

# -------- f: "Por eso acá nadie se para"
FILA = (("grandma_", "silla_verde", 3.3, 3.2, 12), ("mia", "silla_amarilla", -3.3, 3.2, -12), ("kai", "silla_azul", 1.9, -.6, 5), ("zoe", "silla_roja", -1.9, -.6, -5), ("dad", "silla_verde", 5.3, -.2, 14), ("teacher", "silla_azul", -5.3, -.2, -14))
T = Tramo("f", PLAZA); p = sentado(T, "pacu", "silla_roja", 0, 6.6, 0, "smug", vivo=False); NEG = sen(4, -2, la=(60, 26), ra=(60, 26))
for i, f in enumerate(range(0, 58, 6)): p.k(f, dict(NEG, **{"head.turn": 22.0 * (-1) ** i}), "io")
charla(p, 2, 40, "talk", "smug", 5)
for i, (n, c, x, y, w) in enumerate(FILA):
    a = sentado(T, "dex" if n == "grandma_" else n, c, x, y, w, "neutral", vivo=False)
    for h, f in enumerate(range(0, 58, 6)): a.k(f, sen(ht=(20 if f > 18 else 4) * (-1) ** (h + i), la=(40, 6), ra=(40, 6)), "io")
    a.caras += [(18 + i, "sus")]
T.c(0, (.5, 20.5, 4.8), (0, 5, 4.7), 42, 0).c(T.n - 1, (-.2, 27.0, 6.6), (0, 3, 4.4), 42, 0, "io")
# -------- g: "Vamos a la escuela en silla"
T = Tramo("g", ESCUELA)
for i, (n, c, x, y, v) in enumerate((("pacu", "silla_rueda_roja", 4.2, 6.0, .20), ("mia", "silla_rueda_amarilla", 8.6, 3.2, .235), ("kai", "silla_rueda_azul", .2, 1.2, .16))): rueda(T, n, c, lambda f, x=x, y=y, v=v, i=i: (x - v * f, y + .25 * math.sin(f * .3 + i), 58 + 5 * math.sin(f * .3)), ("joy", "grin", "happy")[i], dentro=i); T.polvo(4 + 5 * i, (x - .5, y, .4))
T.c(0, (2.2, 27.0, 5.4), (2.0, 3, 4.4), 42, 0).c(T.n - 1, (-.6, 25.6, 5.2), (-.8, 3, 4.4), 42, 0, "lin")
# -------- h: "Jugamos al fútbol en silla" (patea en 12, atajada fallida en 24)
T = Tramo("h", PARQUE); rueda(T, "pacu", "silla_rueda_roja", lambda f: (3.2 - 1.5 * EASE["out"](min(1, f / 13)), 5.4, 40 + 10 * min(1, f / 13)), "joy"); k_ = rueda(T, "jax", "silla_rueda_azul", lambda f: (-2.4 - .9 * EASE["io"](min(1, max(0, f - 10) / 10)), 1.0, -20 - 90 * EASE["io"](min(1, max(0, f - 16) / 12))), "worried", brazos=(110, 40)); k_.caras += [(16, "scream")]; rueda(T, "mia", "silla_rueda_amarilla", lambda f: (4.4 - .05 * f, .2, 20), "joy", dentro=2)
B = []
for f in range(T.n):
    if f < 12: B.append([f / 24, 1.0, 6.3, 0, 0, 0, 1.25])
    else: u = (f - 12) / 12; B.append([f / 24, 1.0 - 4.4 * u, 6.3 + 5.2 * u, 40 * u, 3.6 * math.sin(min(1, u / 1.6) * math.pi * .7), 260 * u, 1.25])
obj(T, "soccer_ball", (1.0, 6.3, 0), path=B); T.e(12, "chispas", pos=(1.0, 6.8, 1.2), s=1.5, frames=10, n=10, seed=2); T.polvo(12, (1.2, 6, .4))
T.c(0, (.6, 23.0, 4.8), (.3, 3.6, 4.0), 42, 0).c(T.n - 1, (-.4, 21.0, 4.6), (-.2, 3.6, 4.2), 42, 0, "lin"); T.tiembla = [(12, 5, .12)]
# -------- i: "Y el alcalde hace treinta años que no se levanta"
T = Tramo("i", PLAZA); obj(T, "trono", (0, 3.4, 0), 0, 1.0); m = pon(T, "mayor", "smug", x=0, y=3.4, z=H0, yaw=0); S_REY = sen(-3, 2, la=(60, 26, 0), ra=(60, 26, 0)); quieto(m, 0, 76, S_REY); m.caras = [(0, "smug"), (24, "sleep"), (52, "smug")]
sentado(T, "teacher", "silla_azul", 4.0, 1.0, 16, "neutral"); sentado(T, "mia", "silla_amarilla", -4.0, 1.0, -16, "neutral", fase=1)
T.c(0, (1.4, 23.5, 3.6), (0, 3, 4.6), 42, 0).c(T.n - 1, (-.6, 14.0, 4.2), (0, 3, 5.2), 42, 0, "io")
# -------- j: "Ni para ir al baño" (baja a mostrar el rollo)
T = Tramo("j", PLAZA); obj(T, "trono", (0, 3.4, 0), 0, 1.0); obj(T, "rollo", (-2.35, 5.0, 3.6), 24, 1.15); m = pon(T, "mayor", "sus", x=0, y=3.4, z=H0, yaw=0); m.k(0, S_REY).k(6, dict(S_REY, **{"head.turn": 30.0}), "io").k(14, dict(S_REY, **{"head.turn": -34.0, "head.nod": 10.0}), "io").k(24, dict(S_REY, **{"head.turn": 0.0, "head.nod": 8.0}), "back").k(40, dict(S_REY, **{"head.turn": 6.0, "head.nod": 12.0}), "io"); m.caras = [(0, "sus"), (22, "blushing")]
T.c(0, (-.4, 13.0, 5.0), (-.2, 3.4, 5.0), 42, 0).c(9, (-.6, 13.0, 5.0), (-.4, 3.4, 5.0), 42, 0, "lin").c(19, (-1.4, 16.4, 5.2), (-1.35, 3.8, 3.9), 42, 0, "io").c(T.n - 1, (-1.4, 15.4, 5.2), (-1.35, 3.8, 4.0), 42, 0, "lin")

# -------- k: "Pero ayer me enfermé"
def abuela(T, x, y, yaw, cara="happy", lleva=("tejido@Torso",), base=S_TEJE, **k): return sentado(T, "abuela", None, x, y, yaw, cara, base, ABU + tuple(lleva), **k)
def enfermo(T, x, y, yaw, cara="worried", base=None): a = sentado(T, "pacu", "silla_roja", x, y, yaw, cara, base or sen(8, 12, hl=10, la=(50, 4), ra=(50, 4)), ("bolsa_hielo@Head",)); obj(T, "frazada", (x, y, .28), yaw); return a
T = Tramo("k", COCINA); cocina_reloj(T); p = enfermo(T, 1.7, 1.6, 12, "sob"); g = abuela(T, -1.9, -.4, -14, "worried"); mece(T, 0, 0, x=-1.9, y=-.4, yaw=-14); obj(T, "ovillo", (-3.4, 1.6, 0)); p.k(12, sen(26, 20, la=(60, 4), ra=(60, 4)), "in").k(17, sen(4, 8, la=(50, 4), ra=(50, 4)), "back").k(24, sen(26, 20, la=(60, 4), ra=(60, 4)), "in").k(30, sen(4, 8, la=(50, 4), ra=(50, 4)), "back")
T.c(0, (1.2, 14.8, 4.8), (1.2, 1.4, 4.7), 42, 0).c(T.n - 1, (.2, 20.0, 5.0), (0, 1.0, 4.4), 42, 0, "io")
# -------- l: "Y mi abuela hizo lo que no hace nadie. Se levantó... para traerme una sopa"
T = Tramo("l", COCINA); cocina_reloj(T); L0 = q(T, 27.45); p = enfermo(T, 2.0, .4, 24, "worried"); p.caras += [(L0 + 8, "shock")]; p.k(L0 + 10, dict(S_SUSTO, **{"head.turn": -20.0}), "back"); p.keys = [k for k in p.keys if k[0] <= L0 + 10]; quieto(p, L0 + 14, T.n + 4, dict(S_SUSTO, **{"head.turn": -20.0}))
g = pon(T, "abuela", "worried", ABU, x=-1.4, y=1.2, z=H0, yaw=-6); HELD["l"]["abuela"].append(["tejido@Torso", 0, 40 / 24]); mece(T, L0 + 6, 9, .22, x=-1.4, y=1.2, yaw=-6); obj(T, "ovillo", (-3.0, 3.0, 0))
quieto(g, 0, 24, S_TEJE); g.k(30, sen(2, -4, ht=30, la=(60, 0, 14), ra=(60, 0, 14)), "io").k(40, sen(2, -2, la=(60, 0), ra=(60, 0)), "io").k(L0 - 8, sen(4, -2, la=(44, 8), ra=(44, 8)), "io").k(L0, sen(22, -14, la=(20, 12), ra=(20, 12)), "io").k(L0 + 14, dict(QUIETO, **{"torso.pitch": 10.0}), "io", y=3.0, z=.2).k(L0 + 19, dict(QUIETO, **{"head.nod": -8.0}), "back", y=3.2, z=0).k(L0 + 27, dict(QUIETO, **{"head.nod": -6.0}))
camina(g, L0 + 29, T.n + 2, (-1.4, 3.2), (-6.2, .4), 118, QUIETO, 6); g.caras = [(0, "worried"), (34, "neutral"), (46, "angry"), (L0 + 20, "happy")]
T.e(L0, "corona", pos=(-1.4, 3, 0), s=4.0, frames=12); T.e(L0 + 2, "chispas", pos=(-1.4, 3.6, 5), s=2.6, frames=18, n=18, seed=5)
T.c(0, (-.9, 14.6, 4.6), (-.8, 1, 4.7), 42, 0).c(L0 - 4, (-1.3, 10.4, 4.5), (-1.4, 1, 4.8), 42, 0, "io").c(L0 + 16, (-.6, 19.0, 3.0), (-.5, 1.6, 4.7), 42, 0, "io").c(T.n - 1, (-.4, 17.0, 3.8), (-.4, 1.2, 4.6), 42, 0, "lin")
# -------- m: "Fueron diez segundos": la mecedora vacía y alguien que entra en puntas de pie
T = Tramo("m", COCINA); cocina_reloj(T); mece(T, 0, 8, .3, x=0, y=1.2, yaw=-6); obj(T, "ovillo", (-1.9, 2.9, 0)); s = pon(T, "senior", "smug", x=5.6, y=3.6, yaw=70); camina(s, 5, 36, (5.6, 3.4), (2.3, 2.8), 70, pose(tp=20, hn=-14, la=(70, 10, 20), ra=(70, 10, 20), ll=(3, 6), rl=(-3, 6)), 7)
T.c(0, (0, 14.0, 4.4), (.1, 1, 3.8), 42, 0).c(T.n - 1, (.9, 17.0, 4.6), (.9, 1, 4.0), 42, 0, "io")
# -------- n: "Cuando volvió,"
T = Tramo("n", COCINA); cocina_reloj(T); g = pon(T, "abuela", "happy", ABU, x=-6, y=2.2, yaw=70); HELD["n"]["abuela"].append(["sopa@Torso", 0, 999]); camina(g, 0, 15, (-3.6, 1.6), (-.7, 1.9), -34, LLEVA, 5); g.k(19, dict(LLEVA, **{"torso.pitch": -8.0, "head.nod": -8.0}), "back"); g.caras = [(0, "happy"), (15, "shock")]
T.c(0, (-1.0, 16.4, 4.8), (-1.2, 2, 4.4), 42, 0).c(T.n - 1, (-.2, 12.6, 4.8), (-.5, 2, 4.7), 42, 0, "io")
# -------- n2: "en su silla había un señor con bigote" / o: "con su delantal, con sus anteojos" / p: "¡Y tejiendo!"
def senior(T, x=0, y=1.2, yaw=0, cara="smug", lleva=(), base=S_JARRA, **k): return sentado(T, "senior", None, x, y, yaw, cara, base, lleva, **k)
T = Tramo("n2", COCINA); cocina_reloj(T); mece(T, 0, 5, .2, x=0, y=1.2); s = senior(T); obj(T, "ovillo", (-1.9, 2.9, 0)); s.caras = [(0, "neutral"), (38, "smug")]
g = pon(T, "abuela", "shock", ("delantal_flores@Torso", "anteojos@Head", "sopa@Torso"), x=-3.2, y=-.6, yaw=-60); quieto(g, 0, 60, dict(LLEVA, **{"torso.pitch": -8.0}))
T.c(0, (-.2, 19.0, 4.8), (-.5, 1, 4.5), 42, 0).c(34, (0, 9.8, 4.9), (0, 1, 5.0), 42, 0, "io").c(T.n - 1, (0, 7.6, 4.9), (0, 1, 5.0), 42, 0, "lin"); T.tiembla = [(q(T, 33.9), 6, .12)]
T = Tramo("o", COCINA); cocina_reloj(T); mece(T, 0, 5, .2, x=0, y=1.2); f1, f2 = q(T, 34.86), q(T, 35.85); s = senior(T, vivo=False); HELD["o"]["senior"] = [["delantal_flores@Torso", f1 / 24, 999], ["anteojos@Head", f2 / 24, 999]]; obj(T, "ovillo", (-1.9, 2.9, 0))
s.k(0, SEN).k(f1 - 2, sen(0, 6)).k(f1 + 5, S_JARRA, "back"); quieto(s, f1 + 9, f2 - 4, S_JARRA); s.k(f2 - 2, sen(0, 6)).k(f2 + 4, sen(-4, -6, hl=8, la=(20, 40, 30), ra=(20, 40, 30)), "back"); quieto(s, f2 + 8, 60, sen(-4, -6, hl=8, la=(20, 40, 30), ra=(20, 40, 30))); s.caras = [(0, "smug"), (f1, "happy"), (f2, "love")]
for f_ in (f1, f2): poof(T, f_, 0, 1.2, 4.2 if f_ == f1 else 5.6, 1.8)
T.c(0, (.4, 11.5, 4.4), (0, 1, 4.2), 42, 0).c(f2 - 5, (.1, 10.8, 4.4), (0, 1, 4.3), 42, 0, "lin").c(f2 + 4, (0, 7.6, 5.0), (0, 1, 5.1), 42, 4, "io").c(T.n - 1, (0, 7.2, 5.0), (0, 1, 5.1), 42, 4, "lin"); T.tiembla = [(f1, 5, .12), (f2, 5, .12)]
SAB = ("delantal_flores@Torso", "anteojos@Head", "tejido_largo@Torso")
T = Tramo("p", COCINA); cocina_reloj(T); mece(T, 0, 8, .5, x=0, y=1.2); senior(T, cara="joy", lleva=SAB, base=S_TEJE); obj(T, "ovillo", (-1.9, 2.9, 0), path=[[f / 24, -1.9 + .2 * math.sin(f * .6), 2.9, 30 * f, 0, 0, 1] for f in range(T.n)])
T.c(0, (.3, 15.0, 5.0), (0, 1, 4.0), 42, 0).c(T.n - 1, (0, 11.4, 4.8), (0, 1, 4.2), 42, -3, "io")
# -------- q: "¡Devolvele la silla a mi abuela!"
T = Tramo("q", COCINA); cocina_reloj(T); p = sentado(T, "pacu", "silla_roja", 1.0, 3.0, -8, "scream", vivo=False); GR = sen(12, -10, la=(30, 14), ra=(98, 2, 14)); p.k(0, dict(GR, **{"rarm.swing": 150.0})).k(4, GR, "back"); habla(p, 7, 44, GR, 1.6); charla(p, 0, 33, "scream", "furious", 5); g = pon(T, "abuela", "sob", ABU + ("sopa@Torso",), x=-1.9, y=.4, yaw=-14); quieto(g, 0, 44, LLEVA, 0, 6)
T.c(0, (.4, 19.0, 4.6), (0, 2.4, 4.6), 42, 0).c(6, (.2, 16.2, 4.2), (0, 2.4, 4.8), 42, 5, "out").c(T.n - 1, (.1, 15.2, 4.2), (0, 2.4, 4.8), 42, 3, "lin"); T.tiembla = [(0, 30, .12)]
# -------- r: "Y me contestó: Nene, abrigate, que está fresco"
T = Tramo("r", COCINA); cocina_reloj(T); R0 = q(T, 40.55); mece(T, 0, 4, .14, x=-1.2, y=1.0, yaw=-8); s = senior(T, -1.2, 1.0, -8, "neutral", SAB, S_TEJE, vivo=False); MIRA = dict(S_TEJE, **{"head.nod": -4.0, "head.turn": 24.0}); quieto(s, 0, R0 - 10, S_TEJE); s.k(R0 - 3, MIRA, "io"); habla(s, R0 + 1, 58, MIRA, .8); s.k(q(T, 42.1), sen(6, -4, ht=20, la=(72, -10, 14), ra=(116, 10, 10)), "back"); habla(s, q(T, 42.1) + 5, 90, sen(6, -4, ht=20, la=(72, -10, 14), ra=(116, 10, 10)), .8); s.caras = [(0, "neutral")]; charla(s, R0 + 1, q(T, 42.7), "talk", "happy")
p = sentado(T, "pacu", "silla_roja", 2.3, 2.6, 40, "furious", S_SEN); p.caras += [(R0 + 8, "blank")]; p.keys = [k for k in p.keys if k[0] < R0 + 8]; p.k(R0 + 22, sen(2, 4, la=(20, 8), ra=(20, 8)), "io"); quieto(p, R0 + 28, 90, sen(2, 4, la=(20, 8), ra=(20, 8)))
T.c(0, (.5, 16.4, 4.8), (.3, 1.6, 4.5), 42, 0).c(R0 - 2, (.1, 15.0, 4.7), (.1, 1.6, 4.6), 42, 0, "lin").c(R0 + 10, (-.9, 10.8, 4.7), (-1.0, 1.2, 4.8), 42, 0, "io").c(T.n - 1, (-.8, 9.8, 4.7), (-.9, 1.2, 4.9), 42, 0, "lin")

# -------- s: "Mi abuela quedó en la calle, y nadie la reconocía"
NOCHE = "pueblo_noche"
T = Tramo("s", LILA, NOCHE); g = pon(T, "abuela", "sob", ("lagrimas@Head",), x=0, y=3.8, yaw=0); ABRAZA = pose(tp=12, hn=2, la=(58, -14, 60), ra=(58, -14, 60), ll=(3, 4), rl=(-3, 4)); f1 = q(T, 44.1); g.k(0, ABRAZA)
for i, f in enumerate(range(3, f1, 4)): g.k(f, dict(ABRAZA, **{"torso.roll": 2.0 * (-1) ** i, "head.tilt": 5.0 * (-1) ** i}), "io")
RECL = pose(tp=8, hn=-6, ht=30, la=(80, 24), ra=(80, 24), ll=(4, 6), rl=(-4, 6)); g.k(f1 + 6, RECL, "back"); habla(g, f1 + 10, 74, RECL)
for i, (n, c, x0, v, y, w) in enumerate((("gary", "silla_rueda_roja", 7.0, -.24, 1.0, 80), ("dad", "silla_rueda_azul", -8.0, .24, -.8, -80), ("zoe", "silla_rueda_amarilla", 14.0, -.24, 1.4, 80))): a = rueda(T, n, c, lambda f, x0=x0, v=v, y=y, w=w: (x0 + v * f, y, w), "neutral", dentro=i); a.caras = [(0, "neutral"), (30, "sus")]
T.c(0, (.5, 21.0, 5.0), (0, 3, 4.6), 42, 0).c(T.n - 1, (-.2, 17.0, 4.6), (0, 3, 4.6), 42, 0, "lin")
# -------- t: "Si a las doce seguía parada, era para siempre"
T = Tramo("t", PLAZA, NOCHE); obj(T, "reloj_torre_antes", (0, -3.4, 0), 0, .82); g = pon(T, "abuela", "worried", x=0, y=5.4, yaw=180); quieto(g, 0, 70, pose(tp=-6, hn=-26, la=(10, 12), ra=(10, 12), ll=(3, 6), rl=(-3, 6))); f1 = q(T, 47.45)
T.e(0, "luz", pos=(0, 6, 10), color="#ffe2a0", energia=1400, frames=900, radio=2)
T.c(0, (1.4, 20.0, 2.0), (0, 1, 7.6), 46, 0).c(f1 - 4, (.8, 18.0, 2.4), (0, 0, 8.0), 46, 0, "lin").c(f1 + 7, (0, 11.0, 8.4), (0, -1, 8.6), 42, 6, "out").c(T.n - 1, (0, 9.6, 8.4), (0, -1, 8.6), 42, 8, "lin"); T.tiembla = [(f1, 10, .25)]

# -------- u: "Le ofrecí plata. Nada." / v: "Le hice cosquillas. Nada."
def nada(s, f, base=S_TEJE):                                               # niega con la cabeza sin dejar de tejer
    for i in range(3): s.k(f + 4 * i, dict(base, **{"head.nod": 2.0, "head.turn": 30.0 * (-1) ** i}), "io")
    s.k(f + 13, dict(base, **{"head.nod": 2.0}), "io")
T = Tramo("u", COCINA); cocina_reloj(T); mece(T, 0, 4, .2, x=-1.6, y=1.0, yaw=-10); s = senior(T, -1.6, 1.0, -10, "neutral", SAB, S_TEJE, vivo=False); f1 = q(T, 49.75); quieto(s, 0, f1 - 5, S_TEJE); nada(s, f1 - 2); s.caras = [(0, "neutral"), (f1 - 2, "smug")]
p = rueda(T, "pacu", "silla_rueda_roja", lambda f: (4.6 - 2.9 * EASE["out"](min(1, f / 12)), 1.6, 62), "smug", ("billetes",), rema=False); p.keys = [k for k in p.keys if k[0] <= 12]; p.k(17, sen(12, ra=(100, 6), la=(20, 8)), "back")
for i, f in enumerate(range(21, f1, 4)): p.k(f, sen(12, ra=(100 + 10 * (i % 2), 6), la=(20, 8)), "io")
p.k(f1 + 6, sen(6, 14, ra=(60, 6), la=(20, 8)), "io"); p.caras = [(0, "smug"), (18, "grin"), (f1 + 2, "blank")]
T.c(0, (.6, 18.6, 4.8), (.2, 1, 4.6), 42, 0).c(T.n - 1, (.1, 16.4, 4.7), (.1, 1, 4.6), 42, 0, "lin")
T = Tramo("v", COCINA); cocina_reloj(T); mece(T, 0, 4, .2, x=-1.3, y=1.0, yaw=0); s = senior(T, -1.3, 1.0, 0, "neutral", SAB, S_TEJE, vivo=False); f1 = q(T, 51.5); quieto(s, 0, f1 - 5, S_TEJE); nada(s, f1 - 2); s.caras = [(0, "neutral"), (10, "sus"), (f1 - 2, "smug")]
p = sentado(T, "pacu", "silla_rueda_roja", 1.75, 1.4, 58, "evil", vivo=False, lleva=("pluma",))
for i, f in enumerate(range(0, f1, 3)): p.k(f, sen(16, ra=(124 + 13 * (-1) ** i, 0), la=(20, 8), ht=14), "io")
p.k(f1 + 6, sen(4, 14, ra=(60, 6), la=(20, 8)), "io"); p.caras = [(0, "evil"), (f1 + 2, "worried")]
T.c(0, (.5, 16.0, 5.0), (.2, 1, 4.7), 42, 3).c(T.n - 1, (.1, 14.0, 4.9), (.1, 1, 4.7), 42, 0, "lin")
# -------- w: "Lo empujamos entre veinte. ¡Nada!"
T = Tramo("w", COCINA); cocina_reloj(T); mece(T, 0, 2, 2.2, x=-2.6, y=2.0, yaw=0); s = senior(T, -2.6, 2.0, 0, "neutral", SAB, S_TEJE, vivo=False); f1 = q(T, 53.75); quieto(s, 0, f1 - 4, S_TEJE); nada(s, f1); s.caras = [(0, "neutral"), (f1, "smug")]
for i, (n, x, y) in enumerate((("pacu", .1, 2.4), ("dad", 2.2, 3.4), ("mia", 2.3, 1.0), ("gary", 4.5, 3.8), ("kai", 4.5, 1.6), ("jax", 6.7, 4.2), ("zoe", 6.8, 1.9), ("teacher", 4.6, -.8), ("dex", 7.0, -.6), ("lily", 2.4, -1.4), ("theo", 8.9, 3.2), ("remy", 9.0, .6))):
    a = pon(T, n, "angry", x=x, y=y, z=H0, yaw=88); obj(T, ("silla_rueda_roja", "silla_rueda_azul", "silla_rueda_amarilla")[i % 3], (x, y, 0), 88)
    for h, f in enumerate(range(0, 62, 3)): a.k(f, dict(S_EMP, **{"torso.pitch": 16.0 + 8 * ((h + i) % 2), "head.nod": -10.0 + 8 * (h % 2)}) if f < f1 + 3 else dict(sen(18, 30, la=(20, 6), ra=(20, 6))), "io", x=x - .12 * (h % 2) * (f < f1))
    a.caras = [(0, ("angry", "scream", "furious")[i % 3]), (f1 + 3, ("blank", "worried")[i % 2])]
T.c(0, (-5.2, 18.0, 7.4), (.6, 1.6, 4.0), 46, 0).c(f1 - 2, (-5.6, 16.4, 7.0), (.2, 1.6, 4.1), 46, 0, "lin").c(T.n - 1, (-3.6, 13.0, 5.4), (-1.6, 1.8, 4.5), 44, 0, "io"); T.tiembla = [(0, 36, .1)]

# -------- x: "Faltaba un minuto"
T = Tramo("x", COCINA); obj(T, "reloj_pared", (0, -9.0, 8.3), 0, 1.5); p = sentado(T, "pacu", "silla_roja", 0, -1.6, 0, "terror", dict(S_SUSTO, **{"head.nod": -4.0}), vivo=False)
for i, f in enumerate(range(0, 42, 3)): p.k(f, dict(S_SUSTO, **{"head.turn": 9.0 * (-1) ** i}), "io")
T.c(0, (0, 4.5, 6.4), (0, -9, 8.3), 40, 0).c(16, (0, 5.0, 6.2), (0, -9, 8.0), 40, 0, "lin").c(T.n - 1, (0, 10.6, 4.4), (0, -6, 6.4), 42, 0, "io"); T.tiembla = [(0, 38, .05)]
# -------- y: "Y ahí me di cuenta. Ese señor ahora era mi abuela"
T = Tramo("y", COCINA); f1, f2 = q(T, 56.55), q(T, 57.3); mece(T, 0, 4, .2, x=-2.5, y=-1.8, yaw=-6); s = senior(T, -2.5, -1.8, -6, "happy", SAB, S_TEJE); PIENSA = sen(6, 6, hl=8, la=(40, 4, 40), ra=(116, -8, 34)); p = sentado(T, "pacu", "silla_roja", .9, 4.2, -4, "worried", vivo=False); quieto(p, 0, f1 - 2, PIENSA); p.k(f1 + 3, sen(-6, -10, la=(40, 10), ra=(160, 6)), "back"); p.k(f2 + 4, sen(2, -2, ht=-58, la=(16, 6), ra=(12, 2)), "io"); quieto(p, f2 + 8, 90, sen(2, -2, ht=-58, la=(16, 6), ra=(12, 2))); p.caras = [(0, "worried"), (f1, "shock"), (f2 + 26, "smug")]
obj(T, "lamparita", (.9, 4.2, 6.2), 0, .9, vis=[[0, False], [f1 / 24, True], [(f2 + 14) / 24, False]]); T.e(f1, "chispas", pos=(.9, 4.8, 7), s=1.6, frames=12, n=12, seed=2)
T.c(0, (.9, 14.6, 4.8), (.5, 3, 4.9), 42, 0).c(f2, (.7, 14.2, 4.9), (.3, 3, 5.1), 42, 0, "lin").c(f2 + 22, (-1.6, 14.0, 5.2), (-2.0, 0, 4.7), 42, 0, "io").c(T.n - 1, (-2.6, 10.4, 5.2), (-2.6, -1, 4.8), 42, 0, "lin")
# -------- z: "Y hay algo que ninguna abuela aguanta"
T = Tramo("z", COCINA); p = sentado(T, "pacu", "silla_roja", 0, 3.0, 0, "smug", vivo=False); DEDO = sen(8, -4, la=(30, 8), ra=(120, 6, 10)); p.k(0, SEN).k(6, DEDO, "back"); habla(p, 10, 60, DEDO, .8); charla(p, 1, 42, "talk", "smug"); p.caras.append((43, "evil"))
T.c(0, (.5, 13.0, 4.7), (0, 3, 4.8), 42, 0).c(T.n - 1, (0, 9.2, 4.6), (0, 3, 5.0), 42, 4, "lin")
# -------- A: "Me acerqué y le dije bajito" / B: "Abu... tengo hambre"
T = Tramo("A", COCINA); obj(T, "reloj_pared", (3.2, -9.0, 8.3), 0, .95); mece(T, 0, 4, .2, x=-1.5, y=.8, yaw=0); senior(T, -1.5, .8, 0, "happy", SAB, S_TEJE); p = rueda(T, "pacu", "silla_rueda_roja", lambda f: (5.2 - 3.9 * EASE["io"](min(1, f / 30)), 1.4, 78 - 14 * min(1, f / 30)), "smug", rema=False); p.keys = [k for k in p.keys if k[0] <= 28]; p.k(36, sen(18, -2, la=(20, 8), ra=(104, 4, 50), ht=10), "io"); quieto(p, 42, 52, sen(18, -2, la=(20, 8), ra=(104, 4, 50), ht=10))
T.c(0, (.6, 15.4, 4.8), (.3, 1, 4.6), 42, 0).c(T.n - 1, (0, 11.6, 4.7), (-.1, 1, 4.8), 42, 0, "io")
T = Tramo("B", COCINA); f1 = q(T, 64.8); mece(T, 0, 0, x=-2.3, y=-1.0, yaw=0); s = senior(T, -2.3, -1.0, 0, "happy", ("delantal_flores@Torso", "anteojos@Head", "tejido_quieto@Torso"), S_TEJE, vivo=False); s.k(0, S_TEJE).k(f1 + 6, S_TEJE).k(f1 + 10, dict(S_TEJE, **{"head.nod": -6.0, "torso.pitch": -2.0}), "back").k(50, dict(S_TEJE, **{"head.nod": -8.0, "torso.pitch": -2.0})); s.caras = [(0, "happy"), (f1 + 7, "shock")]
PANZA = sen(6, 2, hl=12, la=(48, 0, 18), ra=(48, 0, 18)); p = sentado(T, "pacu", "silla_rueda_roja", .7, 3.4, -10, "sob", PANZA); p.caras = [(0, "worried"), (3, "talk"), (10, "worried")]; charla(p, f1, f1 + 17, "talk", "sob")
T.c(0, (.3, 14.4, 4.5), (0, 2.6, 4.7), 42, 0).c(T.n - 1, (.1, 11.8, 4.5), (0, 2.2, 4.8), 42, 0, "lin")
# -------- C: "¡¿Cómo que no comiste?!"
T = Tramo("C", COCINA); s = senior(T, 0, 1.0, 0, "scream", ("delantal_flores@Torso", "anteojos@Head"), vivo=False); mece(T, 0, 0, x=0, y=1.0); AG = sen(16, -12, la=(120, 40, 30), ra=(120, 40, 30))
for i, f in enumerate(range(0, 34, 3)): s.k(f, dict(AG, **{"torso.pitch": 16.0 + 6 * (i % 2), "head.tilt": 7.0 * (-1) ** i}), "io")
charla(s, 0, 27, "scream", "furious", 5); T.e(0, "luz", pos=(0, 6, 2), color="#ff5a3a", energia=500, frames=900, radio=1)
T.c(0, (0, 11.0, 4.2), (0, 1.4, 4.9), 42, 0).c(5, (0, 7.6, 4.2), (0, 1.4, 5.1), 42, 7, "out").c(T.n - 1, (0, 6.7, 4.2), (0, 1.4, 5.1), 42, 7, "lin"); T.tiembla = [(0, 44, .22)]
# -------- D: "¡Se paró de un salto!"
T = Tramo("D", COCINA); obj(T, "reloj_pared", (3.4, -9.0, 8.3), 0, .95); mece(T, 4, 11, .5, x=-.4, y=.6); s = pon(T, "senior", "scream", ("delantal_flores@Torso", "anteojos@Head"), x=-.4, y=.6, z=H0, yaw=0); s.k(0, sen(20, -10, la=(10, 10), ra=(10, 10))).k(3, dict(FESTEJA), "out", y=1.6, z=3.2).k(8, dict(FESTEJA, **{"lleg.swing": 30.0, "rleg.swing": -30.0}), "out", x=-1.0, y=2.6, z=4.4).k(14, FESTEJA, "in", x=-1.8, y=3.4, z=0).k(18, dict(FESTEJA, **{"torso.pitch": 12.0}), "out").k(24, pose(tp=8, la=(-8, 42, 60), ra=(-8, 42, 60), ll=(4, 9), rl=(-4, 9)), "back"); quieto(s, 28, 44, pose(tp=8, la=(-8, 42, 60), ra=(-8, 42, 60), ll=(4, 9), rl=(-4, 9)))
p = sentado(T, "pacu", "silla_rueda_roja", 2.6, 2.4, 30, "grin", S_SUSTO); p.caras += [(16, "joy")]; p.k(18, S_FEST, "back"); p.keys = [k for k in p.keys if k[0] <= 9 or k[1] is S_FEST]; quieto(p, 24, 44, S_FEST, 0, 6)
obj(T, "ovillo", (.8, 2, 3), path=[[f / 24, .8 + .13 * f, 2 + .16 * f, 30 * f, max(0, 3 + .55 * f - .035 * f * f), 20 * f, 1] for f in range(T.n)]); T.e(14, "corona", pos=(-1.8, 3.4, 0), s=3.4, frames=10); T.polvo(14, (-1.8, 3.6, .4))
T.c(0, (.5, 17.0, 3.6), (.2, 1, 5.0), 42, 0).c(8, (.4, 19.4, 3.6), (.2, 1, 6.0), 42, -4, "out").c(16, (.3, 19.6, 4.2), (.2, 1, 4.8), 42, 0, "io").c(T.n - 1, (.3, 18.6, 4.4), (.2, 1, 4.7), 42, 0, "lin"); T.tiembla = [(14, 8, .25)]
# -------- E: "Y mi abuela se sentó": entra corriendo y se tira en la mecedora, en cámara lenta (cae en 28)
T = Tramo("E", COCINA); obj(T, "reloj_pared", (3.0, -9.0, 8.3), 0, .95); mece(T, 27, 10, .4, x=0, y=1.0); g = pon(T, "abuela", "scream", x=-6.2, y=2.6, yaw=-80); camina(g, 0, 9, (-5.8, 2.6), (-3.6, 2.4), -80, pose(tp=14, hn=-8, la=(90, 20), ra=(90, 20), ll=(3, 6), rl=(-3, 6)), 3)
for i in range(18): u = i / 17; g.k(10 + i, pose(tp=60 * (1 - u) + 4, hn=-30 * (1 - u), la=(150 - 110 * u, 20), ra=(150 - 110 * u, 20), ll=(90 * u, 6), rl=(90 * u, 6)), "lin", x=-3.6 + 3.6 * u, y=2.4 - 1.4 * u, z=H0 * u + 2.2 * 4 * u * (1 - u), yaw=-80 * (1 - u))
g.k(31, sen(12, 10)).k(36, SEN, "back"); g.caras = [(0, "scream"), (28, "shock")]
T.c(0, (-1.6, 16.0, 4.2), (-1.6, 1.6, 4.6), 42, 0).c(27, (-.2, 13.6, 4.4), (0, 1.4, 4.7), 42, -4, "io").c(T.n - 1, (0, 12.0, 4.6), (0, 1.2, 4.7), 42, 0, "lin"); T.tiembla = [(28, 6, .22)]
# -------- F: "¡Justo a las doce!" (vuelve a ser la abuela en 14)
T = Tramo("F", COCINA); obj(T, "reloj_12", (0, -9.0, 8.9), 0, 1.3); mece(T, 0, 7, .4, x=0, y=1.0); g = sentado(T, "abuela", None, 0, 1.0, 0, "shock", vivo=False); HELD["F"]["abuela"] = [[w, 13 / 24, 999] for w in ABU]; g.k(0, SEN).k(12, SEN).k(17, S_FEST, "back"); quieto(g, 21, 34, S_FEST, 0, 6); g.caras = [(0, "shock"), (13, "joy")]; poof(T, 13, 0, 1.0, 4.6, 3.0); T.e(13, "luz", pos=(0, 4, 6), color="#ffd98a", energia=900, frames=12, radio=1); obj(T, "confeti", (0, 1, 0), vis=[[0, False], [13 / 24, True]])
T.c(0, (0, 13.0, 5.0), (0, -1, 6.6), 42, 0).c(T.n - 1, (0, 14.4, 4.8), (0, -1, 6.0), 42, 0, "io"); T.tiembla = [(1, 6, .25), (13, 6, .15)]

# -------- G: "El señor nos hizo milanesas para todos"
T = Tramo("G", COMEDOR, dict(exposure=-.45)); obj(T, "mesa_mantel", (0, 3.0, 0), 0, .92); s = pon(T, "senior", "happy", ("gorro_panadero@Head", "delantal@Torso"), x=-3.4, y=1.2, yaw=-30); obj(T, "milanesa", (-2.6, 3.0, 2.72), 0, .8, path=[[f / 24, -2.9 + .3 * EASE["io"](min(1, f / 16)), 2.6 + .5 * EASE["io"](min(1, f / 16)), 0, 2.72 + 1.6 * (1 - EASE["io"](min(1, f / 16))), 0, .8] for f in range(T.n)])
s.k(0, pose(tp=4, la=(96, 6), ra=(96, 6), ll=(3, 6), rl=(-3, 6))).k(16, pose(tp=16, hn=6, la=(66, 6), ra=(66, 6), ll=(3, 6), rl=(-3, 6)), "io").k(26, pose(tp=0, la=(-8, 42, 60), ra=(-8, 42, 60), ll=(4, 9), rl=(-4, 9)), "back"); quieto(s, 32, 66, pose(tp=0, la=(-8, 42, 60), ra=(-8, 42, 60), ll=(4, 9), rl=(-4, 9)))
for i, (n, x, c) in enumerate((("pacu", 1.0, "silla_roja"), ("abuela", -1.1, "silla_verde"), ("mia", 3.2, "silla_amarilla"))):
    a = sentado(T, n, c, x, .2, 0, "joy", vivo=False, lleva=ABU if n == "abuela" else ()); a.last["y"] = .2
    for h, f in enumerate(range(0, 66, 5)): a.k(f, sen(6 + 8 * ((h + i) % 2), 4 * ((h + i) % 2), la=(86, 10), ra=(80 + 12 * ((h + i) % 2), 8, 10)), "io")
    a.caras = [(0, ("joy", "love", "grin")[i])]; charla(a, 14 + 3 * i, 58, "grin", "joy", 5); obj(T, "milanesa", (x, 3.1, 2.72), 30 * i, .8)
T.c(0, (-1.8, 14.6, 6.9), (-1.6, 1.8, 4.5), 42, 0).c(T.n - 1, (-.3, 17.4, 7.2), (-.6, 1.8, 4.5), 42, 0, "io")
# -------- H: "No era malo. Vivía solo, y quería alguien a quien cuidar" (Pacu llega en 46)
T = Tramo("H", COCINA, dict(exposure=-.35)); f1 = q(T, 75.75); obj(T, "mesa_mantel", (0, 3.4, 0), 0, .62); obj(T, "milanesa", (-.6, 3.6, 1.84), 0, .62); s = sentado(T, "senior", "silla_azul", -.8, .6, 0, "sad", vivo=False); s.k(0, sen(12, 22, la=(66, 6), ra=(66, 6))); quieto(s, 4, f1 - 2, sen(12, 22, la=(66, 6), ra=(66, 6))); s.k(f1 + 6, sen(0, -2, ht=34, la=(50, 8), ra=(50, 8)), "io"); s.k(f1 + 18, sen(2, 0, hl=10, ht=22, la=(80, 44, -10), ra=(50, 8)), "io"); quieto(s, f1 + 24, 90, sen(2, 0, hl=10, ht=22, la=(80, 44, -10), ra=(50, 8))); s.caras = [(0, "sad"), (f1 + 5, "shock"), (f1 + 16, "happy")]
p = rueda(T, "pacu", "silla_rueda_roja", lambda f: (7.0 - 5.3 * EASE["out"](min(1, max(0, f - f1 + 10) / 20)), .8, 60 - 44 * EASE["io"](min(1, max(0, f - f1 + 10) / 20))), "happy", rema=False, brazos=(40, 10)); p.k(f1 + 16, sen(4, -2, ht=-16, la=(40, 10), ra=(80, 50, -10)), "io"); p.keys = [k for k in p.keys if k[0] <= f1 + 12 or k[1]["rarm.raise"] == 50]; quieto(p, f1 + 22, 90, sen(4, -2, ht=-16, la=(40, 10), ra=(80, 50, -10)))
T.c(0, (-.6, 17.0, 5.2), (-.5, 1, 4.3), 42, 0).c(f1 - 4, (-.7, 14.0, 5.0), (-.6, 1, 4.4), 42, 0, "lin").c(T.n - 1, (.4, 14.4, 5.0), (.4, 1, 4.5), 42, 0, "io")
# -------- I: "Ahora viene todos los domingos"
T = Tramo("I", COCINA); obj(T, "mecedora", (1.9, .6, 0), 10, path=[[f / 24, 1.9, .6, 10, 0, 5 * math.sin(f * .28), 1] for f in range(T.n)]); mece(T, 0, 5, .28, x=-1.9, y=.6, yaw=-10); s = senior(T, -1.9, .6, -10, "joy", ("tejido_largo@Torso",), S_TEJE); g = sentado(T, "abuela", None, 1.9, .6, 10, "joy", S_TEJE, ABU + ("tejido_largo@Torso",), fase=1); s.k(20, dict(S_TEJE, **{"head.turn": 30.0, "head.nod": 0.0}), "io"); g.k(20, dict(S_TEJE, **{"head.turn": -30.0, "head.nod": 0.0}), "io")
obj(T, "ovillo", (.4, 3.0, 0)); obj(T, "ovillo", (-.6, 3.3, 0), 40, .8)
T.c(0, (.4, 17.0, 5.0), (0, .6, 4.3), 42, 0).c(T.n - 1, (-.1, 15.4, 4.9), (0, .6, 4.3), 42, 0, "lin")

# -------- J: "Pero el alcalde olió las milanesas"
def publico(T, cara="neutral", base=SEN, quien=range(4)):
    for i, (n, c, x, y, w) in enumerate((("mia", "silla_amarilla", 4.3, 1.0, 20), ("kai", "silla_azul", -4.3, 1.0, -20), ("zoe", "silla_verde", 3.4, -2.6, 10), ("jax", "silla_roja", -3.4, -2.6, -10))):
        if i in quien: yield i, sentado(T, n, c, x, y, w, cara, base, fase=i % 2, vivo=False)
def rey(T, limpio=False): obj(T, "trono_limpio" if limpio else "trono", (0, 3.4, 0), 0, 1.0)
T = Tramo("J", PLAZA); rey(T); m = pon(T, "mayor", "sleep", x=0, y=3.4, z=H0, yaw=0); f1 = q(T, 79.9); quieto(m, 0, f1 - 4, dict(S_REY, **{"head.nod": 22.0}))
for i, f in enumerate(range(f1, T.n + 4, 5)): m.k(f, dict(S_REY, **{"head.nod": -14.0 - 8 * (i % 2), "head.turn": 34.0, "torso.pitch": 2.0 + 5 * (i % 2)}), "io")
m.caras = [(0, "sleep"), (f1 - 2, "shock"), (f1 + 10, "love")]; obj(T, "olorcito", (.9, 4.6, 5.0), 0, 1.0, path=[[f / 24, .9 + 9 * (1 - EASE["io"](min(1, f / (f1 + 2)))), 4.6, 0, 5.0, 0, 1] for f in range(T.n)])
for i, a in publico(T): quieto(a, 0, T.n + 4, SEN, i)
T.c(0, (1.2, 18.0, 4.8), (.7, 3, 4.8), 42, 0).c(T.n - 1, (.4, 12.4, 4.9), (.4, 3, 5.2), 42, 0, "io")
# -------- K: "Y después de treinta años... se levantó"
T = Tramo("K", PLAZA); f1 = q(T, 83.5); obj(T, "trono", (0, 3.4, 0), 0); m = pon(T, "mayor", "love", x=0, y=3.4, z=H0, yaw=0); quieto(m, 0, 24, dict(S_REY, **{"head.nod": -8.0})); f0 = q(T, 82.4)
for i, f in enumerate(range(f0, f1 - 2, 3)): m.k(f, sen(12 + .35 * (f - f0), -10, hl=4 * (-1) ** i, la=(26, 24 + 5 * (-1) ** i), ra=(26, 24 - 5 * (-1) ** i)), "io", z=H0 + .012 * (f - f0))
m.k(f1 + 6, dict(FESTEJA, **{"larm.raise": 60.0, "rarm.raise": 60.0}), "back", y=6.0, z=0); quieto(m, f1 + 11, T.n + 4, dict(QUIETO, **{"head.nod": -12.0, "larm.raise": 40.0, "rarm.raise": 40.0})); m.caras = [(0, "love"), (f0, "pain"), (f1 + 4, "joy")]
for i, a in publico(T):
    quieto(a, 0, f1 + 1, SEN, i); a.k(f1 + 6 + i, S_SUSTO, "back"); quieto(a, f1 + 11 + i, T.n + 4, S_SUSTO, i, 6); a.caras = [(0, "sus"), (f1 + 4 + i, "scream")]
for f in range(f0, f1, 7): T.polvo(f, (.9 * (-1) ** f, 4.6, 2.0))
for x in (-1.6, 0, 1.6): T.polvo(f1 + 2, (x, 4.6, 2.0))
T.e(f1 + 5, "corona", pos=(0, 6, 0), s=5, frames=12); T.e(f1 + 2, "chispas", pos=(0, 5.4, 4), s=3.2, frames=16, n=20, seed=8)
T.c(0, (.3, 13.0, 4.6), (0, 3, 4.9), 42, 0).c(f1 - 3, (0, 9.8, 4.2), (0, 3.4, 5.0), 42, 4, "lin").c(f1 + 6, (0, 24.0, 3.6), (0, 3, 5.0), 42, 0, "out").c(T.n - 1, (0, 22.0, 4.0), (0, 3, 4.9), 42, 0, "lin"); T.tiembla = [(f0, f1 - f0, .1), (f1 + 5, 12, .4)]
# -------- L: "Se sentó una gallina" (cae en 12, galera en 24)
GZ, GE = 1.05, .92
def gallo(T, prop, f0, f1_, vis=None, path=None): obj(T, prop, (0, 3.6, GZ), 0, GE, path=path or [[f / 24, 0, 3.6, 4 * math.sin(f * .35), GZ + .10 * abs(math.sin(f * .4)), 0, GE] for f in range(T.n)], vis=vis)
T = Tramo("L", PLAZA); rey(T, True); P = []
for f in range(T.n): u = min(1, f / 12); P.append([f / 24, 5.2 * (1 - u), 6.0 - 2.4 * u, 100 * (1 - u), GZ * u + 3.0 * 4 * u * (1 - u) + (.25 * abs(math.sin((f - 12) * .7)) * math.exp(-(f - 12) * .2) if f > 12 else 0), 0, GE])
gallo(T, "gallina", 0, 0, [[0, True], [24 / 24, False]], P); gallo(T, "gallina_alcaldesa", 0, 0, [[0, False], [24 / 24, True]], P); poof(T, 23, 0, 3.6, 5.2, 3.0)
m = pon(T, "mayor", "love", x=-3.3, y=6.4, yaw=-150); quieto(m, 0, 12, QUIETO); m.k(18, dict(QUIETO, **{"head.turn": 10.0}), "io", yaw=-60).k(27, SUSTO, "back", yaw=-40); quieto(m, 31, 48, SUSTO, 0, 6); m.caras = [(0, "love"), (14, "sus"), (25, "scream")]
for i, a in publico(T, "shock"): quieto(a, 0, 48, S_SUSTO, i)
T.c(0, (.6, 20.0, 4.8), (.2, 3.4, 4.8), 42, 0).c(12, (0, 17.4, 4.4), (0, 3.4, 4.6), 42, 0, "io").c(T.n - 1, (-.4, 16.4, 4.4), (-.3, 3.4, 4.6), 42, 0, "lin"); T.tiembla = [(12, 6, .2), (23, 6, .2)]
# -------- M: "Y es la mejor alcaldesa que tuvimos"
T = Tramo("M", PLAZA); rey(T, True); gallo(T, "gallina_alcaldesa", 0, 0); obj(T, "confeti", (0, 3, 0))
for i, a in publico(T, "joy"):
    for h, f in enumerate(range(0, 62, 5)): a.k(f, dict(S_FEST, **{"larm.raise": 140.0 - 34 * ((h + i) % 2), "rarm.raise": 140.0 - 34 * ((h + i + 1) % 2)}), "io", z=H0 + .3 * ((h + i) % 2))
    a.caras = [(0, ("joy", "love", "grin", "joy")[i])]
p = sentado(T, "pacu", "silla_roja", 3.0, 5.4, 30, "joy", vivo=False); [p.k(f, dict(S_FEST, **{"larm.raise": 140.0 - 40 * (h % 2), "rarm.raise": 100.0 + 40 * (h % 2)}), "io") for h, f in enumerate(range(0, 62, 5))]
m = pon(T, "mayor", "sob", ("lagrimas@Head",), x=-3.4, y=5.4, yaw=-20); quieto(m, 0, 62, LLORA, 0, 6)
T.c(0, (.5, 25.0, 5.4), (0, 3, 4.8), 42, 0).c(T.n - 1, (-.2, 21.0, 4.9), (0, 3, 4.8), 42, 0, "lin")
# -------- N: "Porque una gallina sentada no se levanta nunca" (huevos en 24 y 44)
T = Tramo("N", PLAZA); rey(T, True); f1, f2 = q(T, 89.9), q(T, 90.95); gallo(T, "gallina_alcaldesa", 0, 0, path=[[f / 24, 0, 3.6, 4 * math.sin(f * .3), GZ + sum(.55 * math.sin(math.pi * (f - q_) / 7) for q_ in (f1 - 3, f2 - 3) if 0 <= f - q_ <= 7), 0, GE] for f in range(T.n)])
for q_, x in ((f1, 1.0), (f2, -1.0)): obj(T, "huevo", (x, 4.9, 1.7), 0, .75, path=[[f / 24, x * (.4 + .6 * min(1, max(0, f - q_) / 6)), 4.9, 0, 1.68 + (.5 * math.sin(math.pi * min(1, (f - q_) / 7)) if f >= q_ else 0), 0, .75 if f >= q_ else .001] for f in range(T.n)]); T.e(q_, "chispas", pos=(x * .6, 5.4, 2.6), s=1.2, frames=10, n=8, seed=q_)
T.c(0, (.5, 14.6, 4.4), (0, 3.4, 4.6), 42, 0).c(T.n - 1, (0, 11.4, 4.3), (0, 3.4, 4.5), 42, 0, "lin")
# -------- O: "Así que ya sabés...": termina igual que empieza el Short, así el final se pega con el principio
T = Tramo("O", PLAZA); p = base_loop(T); AV = sen(8, -4, la=(30, 8), ra=(112, 6, 10)); p.k(0, AV); habla(p, 4, 16, AV, .8); p.k(T.n, S_MANOS, "io"); p.caras = [(0, "smug")]; charla(p, 1, 22, "talk", "smug", 5); j = sentado(T, "jax", "silla_azul", -1.9, 4.2, -8, "happy")
for i, (n, c, x) in enumerate((("mia", "silla_amarilla", 4.4), ("kai", "silla_verde", 1.2))): sentado(T, n, c, x, -.5, 8 if x > 2 else 0, "happy", fase=i)
T.c(0, (.7, 18.0, 5.0), (.6, 5.0, 4.8), 42, 0).c(T.n, *CAM0, 0, "io")

if __name__ == "__main__":
    for k, T in E.items():
        c = carpeta(k); os.makedirs(os.path.join(SALIDA, c, "f"), exist_ok=True); d = T.json("silla_" + c); d["held"] = {a: v for a, v in HELD[k].items() if v}
        json.dump(d, open(os.path.join(SALIDA, c, "bake.json"), "w"))
    print(" ".join(f"{carpeta(k)}:{T.n}" for k, T in E.items())); print(sum(T.n for T in E.values()))
