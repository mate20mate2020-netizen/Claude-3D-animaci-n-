"""Coreografía "Pacu contra el Rojo" (piso vacío, estilo anime). Escribe un bake.json por tramo; cada uno se dibuja aparte.
Uso (desde town-story-engine): python3 ../herramientas/coreo_pelea.py <carpeta>
Mundo: Pacu a la izquierda de la pantalla (+x), el rival a la derecha (-x). Cámara del lado +y salvo que se diga."""
import json
import math
import os
import random
import sys

sys.path[:0] = ["bounce/core", "bounce/moves"]
import anim  # noqa: E402
import pelea  # noqa: E402

FPS = 24
CH = dict(tp="torso.pitch", tr="torso.roll", tw="torso.twist", hn="head.nod", ht="head.turn", hl="head.tilt")
EASE = dict(lin=lambda u: u, out=lambda u: 1 - (1 - u) ** 3, io=lambda u: u * u * (3 - 2 * u), **{"in": lambda u: u ** 3},
            back=lambda u: 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2)
BASE = {c: 0.0 for c in anim.ALL}


def pose(**k):
    q = dict(BASE, g=1.0)
    for a, v in k.items():
        if a in CH:
            q[CH[a]] = v
        elif a in ("la", "ra", "ll", "rl"):
            g = dict(la="larm", ra="rarm", ll="lleg", rl="rleg")[a]
            for n, x in zip(("swing", "raise", "twist"), v):
                q[g + "." + n] = x
        else:
            raise KeyError(a)
    return q


# brazos: twist + = hacia adentro; - = endereza el brazo cuando el torso gira
GUARDIA = pose(tp=10, tw=-22, hn=-4, ht=20, la=(78, 4, 18), ra=(52, 8, 25), ll=(30, 6), rl=(-26, 8))
PARADO = pose(tp=4, tw=0, la=(8, 14), ra=(8, 14), ll=(8, 9), rl=(-8, 9))
CARGA = pose(tp=6, tw=-55, ht=48, hn=-2, la=(80, 6, -30), ra=(-60, 34), ll=(42, 4), rl=(-40, 8))
PINA_D = pose(tp=16, tw=46, ht=-40, hn=-6, ra=(100, -2, -40), la=(-48, 24), ll=(-42, 6), rl=(44, 4))
PINA_I = pose(tp=16, tw=-46, ht=40, hn=-6, la=(100, -2, -40), ra=(-48, 24), rl=(-42, 6), ll=(44, 4))
GANCHO = pose(tp=-14, tw=40, ht=-30, hn=-18, ra=(158, 4, -20), la=(-40, 26), ll=(-30, 6), rl=(30, 6))
BLOQUEO = pose(tp=4, tw=-8, hn=14, la=(98, -6, 34), ra=(88, -6, 30), ll=(28, 8), rl=(-34, 8))
GOLPEADO = pose(tp=-34, tw=24, hn=-34, ht=26, la=(56, 40), ra=(40, 56), ll=(28, 8), rl=(-6, 12))
DOBLADO = pose(tp=52, hn=22, la=(92, 14), ra=(96, 14), ll=(74, 5), rl=(66, 7))
AGACHADO = pose(tp=54, tw=-20, hn=-40, la=(40, 18), ra=(-30, 26), ll=(112, 10), rl=(18, 12))
PATADA = pose(tp=-34, tw=34, hn=26, ra=(-30, 40), la=(50, 40), rl=(124, 4), ll=(-28, 4))
MANO_PISO = pose(tp=66, tw=-20, hn=-46, la=(98, 8), ra=(-38, 50), ll=(118, 8), rl=(24, 16))
VOLANDO = pose(tp=-62, hn=20, la=(84, 26), ra=(96, 18), ll=(52, 10), rl=(34, 12))


class Tr:
    """Pista de un personaje: k(cuadro, pose, x=, z=, yaw=, ease=); lo que no se dice queda como estaba."""
    def __init__(self, avatar, **pos):
        self.avatar, self.keys, self.last, self.caras, self.no, self.sin = avatar, [], dict(dict(x=0, y=0, z=0, yaw=0, g=1.0), **pos), [(0, "angry")], [], []

    def k(self, f, p, ease="out", **pos):
        self.last = dict(self.last, **pos)
        self.keys.append((f, dict(p, **{"root." + c: self.last[c] for c in ("x", "y", "z", "yaw")}, g=self.last["g"]), ease))
        return self

    def en(self, f):
        a = self.keys[0]
        for b in self.keys[1:]:
            if f < b[0]:
                u = EASE[b[2]](max(0.0, (f - a[0]) / (b[0] - a[0]))) if b[2] != "paso" else 0.0
                return {c: a[1][c] + (b[1][c] - a[1][c]) * u for c in a[1]}
            a = b
        return dict(a[1])

    def cuadro(self, f, cam=None, mira=0):
        p = self.en(f)
        if cam and mira:                                       # truco de animación: la cabeza se gira un poco hacia la cámara para que se vea la cara
            net = p["root.yaw"] + p["torso.twist"] + p["head.turn"] + 90
            d = math.degrees(math.atan2(cam[1] - p["root.y"], cam[0] - p["root.x"])) - net
            p["head.turn"] = max(-82, min(82, p["head.turn"] + mira * math.sin(math.radians(d))))
        e = anim.joint_eulers(p)
        z = p["root.z"] - (anim.lowest_point(e) if p["g"] > 0.5 else 0)
        st = dict(loc=(p["root.x"], p["root.y"], z), yaw=math.radians(p["root.yaw"]), joints={k: [round(x, 5) for x in v] for k, v in e.items()},
                  face=[c for t, c in self.caras if t <= f][-1], vis=not any(a <= f < b for a, b in self.no))
        oc = [q for a, b, ps in self.sin if a <= f < b for q in ps]
        return dict(st, oculta=oc) if oc else st


class Tramo:
    def __init__(self, n, fondo):
        self.n, self.set, self.act, self.cam, self.fx, self.tiembla, self.mira = n, fondo, {}, [], [], [], 0
        self.props, self.look = [], None

    def c(self, f, pos, mira, fov=45, roll=0, ease="io", corte=False):
        self.cam.append((f, list(pos) + list(mira) + [fov, roll], ease, corte))
        return self

    def e(self, f, tipo, **k):
        self.fx.append(dict(k, t=f / FPS, kind="vfx" if tipo not in ("remolino", "pina", "estela", "choque", "onda") else "pincel", tipo=tipo))

    def polvo(self, f, pos, **k):
        self.fx.append(dict(dict(n=6, spread=1.8, size=0.42), t=f / FPS, kind="dust", pos=pos, **k))

    def camara(self, f, r):
        a, cut = self.cam[0], 0
        v = a[1]
        for b in self.cam[1:]:
            if b[3]:
                cut += b[0] <= f
            if f < b[0]:
                u = 0.0 if b[3] else EASE[b[2]]((f - a[0]) / (b[0] - a[0]))
                v = [p + (q - p) * u for p, q in zip(a[1], b[1])]
                break
            a, v = b, b[1]
        A = sum(m * (1 - (f - t) / n) for t, n, m in self.tiembla if t <= f < t + n)
        j = [r.uniform(-A, A) for _ in range(4)]
        return dict(pos=[v[0] + j[0], v[1], max(0.3, v[2] + j[1])], target=[v[3] + j[2], v[4], v[5] + j[3]], fov=v[6], roll=v[7] + A * r.uniform(-4, 4), sx=0.0, sy=0.0), cut

    def json(self, nombre):
        r, fr = random.Random(5), []
        for f in range(self.n):
            cam, cut = self.camara(f, r)
            fr.append(dict(t=round(f / FPS, 5), actors={k: a.cuadro(f, cam["pos"], self.mira) for k, a in self.act.items()}, cam=cam, cut=cut))
        return dict(**(dict(look=self.look) if self.look else {}), name=nombre, fps=FPS, set=self.set, frames=fr, joint_order=anim.JOINT_ORDER, actors={k: a.avatar for k, a in self.act.items()},
                    captions=[], effects=self.fx, props=self.props, events=[], held={})


def duo(T, px=1.7, rx=-1.7, **k):
    p, r = Tr("pacu", x=px, yaw=90, **k), Tr("rival", x=rx, yaw=-90, **k)
    T.act = dict(pacu=p, rival=r)
    return p, r


def mano(a, f, brazo):
    """Punta del puño en el mundo (para las estelas)."""
    c = a.cuadro(f)
    M = lambda n: anim.joint_matrix(n, c["joints"][n])
    pv = anim.PARTS[brazo][0]
    v = anim.mat_vec(M(brazo), (-0.5 if pv[0] < 0 else 0.5, 0, -1.4) if "Arm" in brazo else (0, 0, -1.8))
    v = anim.mat_vec(M("Torso"), [p + q for p, q in zip(pv, v)])
    s_, k = math.sin(c["yaw"]), math.cos(c["yaw"])
    return [c["loc"][0] + v[0] * k - v[1] * s_, c["loc"][1] + v[0] * s_ + v[1] * k, c["loc"][2] + 3 + v[2]]


def estela(T, a, f0, f1, brazo, color="#ffffff", ancho=0.5):
    T.e(f0, "cinta", puntos=[mano(a, f, brazo) for f in range(f0, f1 + 1)], color=color, ancho=ancho, seed=f0)


def aura(T, a, f0, f1, color, color2="#ffffff", s=1.0, sin=()):
    """sin = cuadros de impacto donde el aura se apaga, así la silueta queda limpia."""
    for f in range(f0, f1, 2):
        if f not in sin:
            T.e(f, "aura", puntos=[a.cuadro(f)["loc"][:2] + (max(0.0, a.en(f)["root.z"]),)], color=color, color2=color2, s=s, seed=f)


AZUL, ROJO = "#48c8ff", "#ff3a4a"


def corre(T, a, f0, f1, x0, x1, yaw, paso=5, remolinos=True, ease="lin"):
    for f in range(f0, f1):
        q = pelea._paso((f - f0) % paso, ((f - f0) // paso) % 2)
        x = x0 + (x1 - x0) * EASE[ease]((f - f0) / (f1 - f0))
        a.k(f, dict(BASE, **{c: v for c, v in q.items()}), x=x, z=0.2 + 0.25 * math.sin(math.pi * ((f - f0) % paso) / paso), yaw=yaw, ease="lin")
        if remolinos and (f - f0) % paso == paso - 1:
            a.sin.append((f, f + 1, pelea.PIERNAS + pelea.BRAZOS))
            T.e(f, "remolino", pos=(x, a.last["y"], 0), yaw=yaw, seed=f, frames=1)


V, N = "arena_verde", "arena_negra"
S = {}

# ---------------------------------------------------------------- A: el golpe que abre
T = S["a"] = Tramo(48, V)
p, r = duo(T, 1.75, -1.75)
HONDA = pose(tp=14, tw=-74, ht=62, hn=-6, la=(84, 6, -40), ra=(-78, 40), ll=(62, 6), rl=(-52, 10))      # carga profunda
p.k(0, GUARDIA).k(7, HONDA, "out", x=2.1).k(14, dict(HONDA, **{"torso.twist": -80.0}), "lin", x=2.2).k(15, PINA_D, "lin", x=1.35).k(21, PINA_D, x=1.1).k(32, GUARDIA, "io").k(47, GUARDIA)
r.k(0, GUARDIA).k(8, BLOQUEO, "io").k(15, BLOQUEO).k(17, VOLANDO, x=-3.8, z=1.4).k(20, VOLANDO, "lin", x=-6.4, z=1.0).k(23, MANO_PISO, "in", x=-8.0, z=0).k(33, MANO_PISO, x=-10.4).k(37, pose(tp=-10, hn=-14, la=(-20, 52), ra=(-20, 52), ll=(16, 14), rl=(-16, 14)), "out").k(47, pose(tp=-14, hn=-18, la=(-26, 58), ra=(-26, 58), ll=(16, 14), rl=(-16, 14)), "lin")
r.caras += [(9, "shock"), (15, "pain"), (30, "furious")]
p.sin.append((15, 16, ["Right Arm"]))
T.e(3, "corona", pos=(2.1, 0, 0), s=2.6, frames=9, color="#bfeaff")
T.e(4, "chispas", pos=(2.8, 0, 3.0), s=1.3, frames=11, n=9, seed=4)
T.e(15, "pina", pos=(1.6, 0, 3.5), yaw=90, seed=3, lado=1, frames=1, s=1.25)
T.e(15, "fuego", pos=(-1.6, -0.5, 4.2), s=2.1, frames=16, seed=4, n=10)
T.e(15, "choque", pos=(-1.3, 0.3, 4.3), yaw=90, seed=4, frames=3, s=2.0)
T.e(16, "onda", pos=(-1.3, 0, 4.0), yaw=90, seed=5, frames=9, s=6.5)
T.e(16, "corona", pos=(-0.6, 0, 0), s=5.5, frames=12)
T.e(16, "piedras", pos=(-0.6, 0, 0), s=1.0, frames=30, n=18, fuerza=8, seed=2)
T.e(23, "crater", pos=(-8.0, 0, 0), s=1.9, frames=25, seed=6)
T.e(23, "piedras", pos=(-8.0, 0, 0), s=1.3, frames=25, n=16, fuerza=8, seed=9)
T.e(23, "corona", pos=(-8.0, 0, 0), s=4.5, frames=10)
T.mira = 42
aura(T, r, 36, 48, ROJO, "#ffc0b0")                                                      # el rojo se enoja y se prende
T.e(36, "corona", pos=(-10.4, 0, 0), s=5, frames=10, color="#ff8a8a")
T.e(36, "piedras", pos=(-10.4, 0, 0), s=0.8, frames=20, n=12, fuerza=7, seed=21)
estela(T, p, 14, 18, "Right Arm", AZUL, 0.6)
T.c(0, (3.6, 17, 2.8), (0, 0, 3.3)).c(7, (5.6, 13.0, 1.8), (0.7, 0, 3.4), 44, 6, "out").c(14, (5.0, 11.8, 1.8), (0.6, 0, 3.4), 44, 7, "lin").c(15, (3.4, 15, 2.4), (-0.8, 0, 3.4), 46, -4, "lin").c(24, (12.5, 11.5, 4.6), (-3.6, 0, 2.6), 50, -5, "out").c(33, (8.0, 10.0, 3.4), (-5.4, 0, 2.6), 46, -4).c(37, (0.5, 7.5, 1.7), (-10.7, 0, 3.5), 42, 5, "out").c(47, (-0.8, 6.8, 1.6), (-10.9, 0, 3.6), 40, 6, "lin")
T.tiembla = [(8, 7, 0.05), (15, 12, 0.6), (23, 8, 0.25), (36, 12, 0.10)]

# ---------------------------------------------------------------- B: el rayo y el golpe por la espalda
T = S["b"] = Tramo(17, V)
p, r = duo(T, 1.2, -10.4)
p.k(0, GUARDIA).k(6, GUARDIA).k(8, pose(tp=4, ht=-34, hn=-4, la=(60, 40), ra=(60, 40), ll=(10, 8), rl=(-14, 8)), "io").k(12, pose(tp=8, ht=-50, la=(80, 60), ra=(80, 60), ll=(10, 8), rl=(-14, 8)), "lin").k(14, pose(tp=48, hn=-50, la=(-20, 70), ra=(-20, 70), ll=(-6, 8), rl=(-40, 8)), x=-1.2).k(16, pose(tp=70, hn=-60, la=(-40, 80), ra=(-40, 80), ll=(-6, 8), rl=(-50, 8)), "lin", x=-3.2, z=0.8)
p.caras += [(7, "shock"), (12, "pain")]
r.k(0, GUARDIA).k(3, AGACHADO, "io").k(5, AGACHADO).k(6, CARGA, "paso", x=4.3, z=0.6, yaw=90).k(9, CARGA, x=4.1).k(12, PINA_D, "in", x=3.7).k(16, PINA_D, x=3.4)
r.no.append((4, 6))
T.e(3, "rayo", puntos=[(-10.4, 0, 2.5), (-7.5, -2.5, 6.5), (-3.5, 2.0, 1.2), (0.5, -2.6, 6.0), (4.3, 0, 3.0)], frames=5, s=1.0)
T.mira = 42
T.e(5, "chispas", pos=(4.2, 0, 3.4), s=1.8, frames=8, n=10)
T.e(12, "choque", pos=(1.6, 0.4, 4.4), yaw=90, seed=9, frames=3, s=1.7)
T.e(12, "fuego", pos=(2.2, -0.6, 4.4), s=1.6, frames=10, seed=9, n=8)
T.e(6, "luz", pos=(4.0, 2.5, 6), color="#ffd23a", energia=900, frames=8)
T.e(13, "onda", pos=(1.4, 0, 4.0), yaw=90, seed=5, frames=4, s=6)
T.e(0, "crater", pos=(-8.0, 0, 0), s=1.9, frames=5, seed=6)
T.c(0, (11.0, 9.0, 4.0), (-4.2, 0, 2.6), 48, -2).c(5, (11.4, 9.4, 4.0), (-2.4, 0, 3.0), 48).c(6, (-6.4, 5.6, 2.8), (2.2, 0, 3.7), 44, 6, corte=True).c(16, (-7.6, 5.2, 2.6), (1.4, 0, 3.7), 44, 9)
T.tiembla = [(12, 5, 0.4)]

# ---------------------------------------------------------------- C: Pacu sale volando, explota lejos y vuelve corriendo
T = S["c"] = Tramo(42, V)
p, r = duo(T, -4, 2.6)
gira = lambda n, **k: pose(tp=n, la=(60, 60), ra=(60, 60), ll=(40, 14), rl=(-20, 14), **k)
p.k(0, gira(60), z=2.6).k(9, gira(-720), "lin", x=-78, z=1.0)
p.no.append((9, 15))
corre(T, p, 15, 42, -76, -5, -90, ease="lin")
r.k(0, PINA_D, yaw=90).k(10, GUARDIA, "io").k(24, GUARDIA).k(32, pose(tp=-8, tw=-50, ht=44, la=(80, 10, -20), ra=(-70, 60), ll=(40, 6), rl=(-34, 8)), "io").k(38, pose(tp=24, tw=44, ht=-40, ra=(104, 0, -40), la=(-40, 40), ll=(-36, 6), rl=(44, 6)), "out").k(41, pose(tp=24, tw=44, ht=-40, ra=(104, 0, -40), la=(-40, 40), ll=(-36, 6), rl=(44, 6)))
T.e(1, "lineas", pos=(-10, 0, 0), seed=2, frames=3, n=20)
T.e(9, "hongo", pos=(-84, 0, 0), s=19, frames=52, seed=3)
T.e(9, "piedras", pos=(-76, 0, 0), s=4, frames=30, n=22, fuerza=26, seed=3)
T.e(9, "corona", pos=(-78, 0, 0), s=24, frames=20)
for k in range(4):
    T.e(36 + k % 2, "kunai", pos=(0.4, -0.8 + 0.5 * k, 4.2), hasta=(-34, -4 + 3 * k, 2 + k), frames=6, s=0.8, seed=k)
T.c(0, (11.0, 3.6, 5.3), (-30, -1.0, 2.0), 44).c(41, (9.4, 3.2, 4.9), (-30, -1.0, 2.4), 42)
T.tiembla = [(9, 14, 0.12)]

# ---------------------------------------------------------------- D: esquiva los kunáis a toda velocidad (cámara del otro lado, a la par)
T = S["d"] = Tramo(46, V)
p, r = duo(T)
x = lambda f: -62 + 1.35 * f
corre(T, p, 0, 12, x(0), x(12), -90)
vuelo = pose(tp=34, tw=-16, hn=-24, la=(124, 6), ra=(-50, 14), ll=(96, 5), rl=(-20, 6))
p.k(12, vuelo, "lin", x=x(12), z=0.3).k(15, dict(vuelo, **{"torso.roll": -20}), "out", x=x(15), z=1.6).k(23, dict(vuelo, **{"torso.roll": -380}), "io", x=x(23), z=0.9)
corre(T, p, 24, 34, x(24), x(34), -90)
p.k(34, AGACHADO, "lin", x=x(34), z=0).k(36, AGACHADO, "lin", x=x(36)).k(40, CARGA, x=x(40), z=5.5).k(44, PINA_D, "in", x=x(44) + 0.5, z=6.4).k(45, PINA_D, "lin", x=x(45), z=6.4)
r.k(0, CARGA, x=x(38) + 12, z=12, yaw=90).k(37, CARGA, "paso").k(41, CARGA, "lin", x=x(41) + 7, z=8.4).k(44, PINA_D, "in", x=x(44) + 4.6, z=6.5).k(45, PINA_D, "lin", x=x(45) + 3.6)
r.no.append((0, 37))
g = random.Random(8)
for k in range(24):
    f, y = 1 + int(k * 1.6), g.choice((-3.4, -2.6, -1.9, 1.8, 2.8, 4.2))
    z = g.uniform(0.9, 6.4)
    T.e(f, "kunai", pos=(x(f) + 15, y, z), hasta=(x(f + 8) - 12, y + g.uniform(-0.5, 0.5), z - 0.3), frames=8, s=g.uniform(0.8, 1.25))
for f in range(0, 45, 2):
    T.e(f, "lineas", pos=(x(f), 0, 0), seed=f + 3, frames=2, n=20)
T.e(36, "crater", pos=(x(36), 0, 0), s=1.8, frames=9, seed=3)
T.e(36, "piedras", pos=(x(36), 0, 0), s=1.2, frames=9, n=16, fuerza=11, seed=4)
T.e(36, "corona", pos=(x(36), 0, 0), s=5, frames=9)
for f in (4, 9, 28, 33):
    T.e(f, "piedras", pos=(x(f), 0, 0), s=0.7, frames=14, n=6, fuerza=6, seed=f)
T.e(39, "rayo", puntos=[(x(41) + 9, 0, 13), (x(42) + 8, 1, 10), (x(43) + 6, 0, 9)], frames=5, s=0.7)
T.e(44, "esfera", pos=(x(44) + 2.6, 1.5, 9.6), s=8, frames=6, seed=2)
T.e(44, "fuego", pos=(x(44) + 2.6, 1.0, 9.6), s=3.4, frames=8, seed=2, n=10)
cam = lambda f, d=9.5, z=2.8, m=3.3, a=1.6, b=0.1: ((x(f) + a, -d, z), (x(f) + b, 0, m))
T.mira = 38
T.e(0, "sol", desde=(0.5, -1, 0.7), energia=2.3)
fr = lambda f, dx, y, z, m: ((x(f) + dx, y, z), (x(f) - 0.4, 0, m))
T.c(0, *cam(0, 11.5), 45, 4).c(11, *cam(11, 13), 45, -2, "lin")
T.c(12, *fr(12, 9.5, -4.6, 2.2, 3.4), 46, -8, corte=True).c(23, *fr(23, 7.6, -5.0, 2.6, 3.3), 46, 8, "lin")          # de frente, los cuchillos pasan al lado
T.c(24, *cam(24, 15, 1.4, 3.6), 46, 5, corte=True).c(35, *cam(35, 14), 46, 0, "lin").c(41, *cam(41, 18, 3.4, 7.4, 1, 1.8), 48, 5, "lin").c(45, *cam(45, 18, 4.4, 8.6, 1, 2.0), 48, 6, "lin")
T.tiembla = [(0, 200, 0.05), (44, 2, 0.7)]

# ---------------------------------------------------------------- E: choques en el aire
T = S["e"] = Tramo(50, V)
p, r = duo(T, 1.4, -1.4)
pts = [(0, 6.5, 0), (-3.4, 12, 7), (3.4, 9.5, 14), (-2.6, 5.5, 21), (1.6, 14, 28), (0, 7, 36)]
PP, RR = [PINA_D, PATADA, PINA_I, GANCHO, PATADA, PINA_D], [PINA_I, PINA_D, PATADA, PINA_D, PINA_I, PINA_D]
for i, (cx, cz, f) in enumerate(pts):
    d = 1 if i % 2 == 0 else -1                                       # se cruzan de lado en cada choque
    yp, yr = (90, -90) if d > 0 else (-90, 90)
    p.k(f, CARGA if i else PP[0], "paso", x=cx + 3.4 * d, z=cz - 2.5, yaw=yp).k(f + 2, PP[i], "in", x=cx + 1.5 * d).k(f + 5, PP[i], "out", x=cx + 2.0 * d, z=cz - 2.2)
    r.k(f, CARGA if i else RR[0], "paso", x=cx - 3.4 * d, z=cz - 2.5, yaw=yr).k(f + 2, RR[i], "in", x=cx - 1.5 * d).k(f + 5, RR[i], "out", x=cx - 2.0 * d, z=cz - 2.2)
    T.e(f + 2, "esfera", pos=(cx, -1.6, cz + 1), s=3.6 + 0.7 * i, frames=8 if i < 5 else 12, seed=20 + i, rayos=5)
    T.e(f + 2, "fuego", pos=(cx, -1.9, cz + 1), s=2.4 + 0.55 * i, frames=20 if i < 5 else 14, seed=40 + i, n=11)
    T.e(f + 2, "chispas", pos=(cx, 0, cz + 1), s=3.0, frames=7, n=6, seed=i)
    T.tiembla.append((f + 2, 5, 0.35 + 0.08 * i))
    if i:
        a = pts[i - 1]
        T.e(f - 1, "rayo", puntos=[(a[0], 0.3, a[1] + 1), ((a[0] + cx) / 2 + 2 * d, 0.3, (a[1] + cz) / 2 + 1), (cx, 0.3, cz + 1)], frames=3, s=0.45)
        for q in (p, r):
            q.no.append((f - 1, f))
for a, col in ((p, AZUL), (r, ROJO)):
    for i, (cx, cz, f) in enumerate(pts):
        estela(T, a, f, f + 3, "Right Arm", col, 0.7)
T.c(0, (5, 27, 3), (0, 0, 9), 50, 5).c(20, (-4, 26, 3), (0, 0, 9.5), 50, -5, "lin").c(38, (0, 22, 4), (0, 0, 8.5), 50, 0, "lin").c(49, (0, 19, 5), (0, 0, 8), 48, 0, "lin")

# ---------------------------------------------------------------- F: mano a mano en el negro
T = S["f"] = Tramo(76, N)
p, r = duo(T, 1.75, -1.75)
hum = lambda f, x, z, s=2.6, **k: (T.e(f, "humo", pos=(x, -1.6, z), s=s, frames=11, seed=f), T.e(f, "fuego", pos=(x, -1.2, z), s=s * 0.42, frames=9, seed=f, n=8, humo="#3a3f4c"), T.e(f, "chispas", pos=(x, 0.4, z), s=1.6, frames=5, n=6, seed=f), T.tiembla.append((f, 4, 0.16)))
p.k(0, GUARDIA).k(5, CARGA, "io").k(8, PINA_D, "in", x=1.35).k(12, PINA_D).k(16, AGACHADO, "io", x=1.3).k(21, AGACHADO).k(24, GANCHO, "in", x=0.75).k(29, GANCHO, z=0.5).k(33, GUARDIA, "io", x=1.2, z=0)
r.k(0, GUARDIA).k(4, GUARDIA).k(7, BLOQUEO, "io").k(11, BLOQUEO, x=-2.2).k(14, CARGA, "io").k(18, PINA_D, "in", x=-1.6).k(22, PINA_D).k(24, PINA_D).k(26, DOBLADO, z=0.9, x=-1.9).k(31, DOBLADO, "out", z=1.3, x=-2.3).k(35, CARGA, "io", x=-1.9, z=0)
hum(8, -0.6, 4.0); hum(24, -0.9, 3.4, 3.2)
r.k(38, PINA_D, "in", x=-1.5).k(43, PINA_D)                                       # el rojo devuelve
RECIBE = pose(tp=-26, tw=-14, hn=-8, la=(-18, 48), ra=(-26, 56), ll=(34, 8), rl=(-8, 12))
p.k(37, GUARDIA).k(39, RECIBE, "out", x=1.9).k(44, RECIBE, "out", x=2.4).k(48, AGACHADO, "io", x=2.0)
hum(38, 1.0, 4.2)
r.k(46, pose(tp=-20, tw=0, la=(60, 60), ra=(60, 60), rl=(90, 20), ll=(-10, 6)), "io", yaw=90).k(51, pose(tp=-20, la=(60, 70), ra=(60, 70), rl=(96, 40), ll=(-14, 6)), "lin", yaw=270, x=-1.4).k(54, GUARDIA, x=-1.7)  # patada giratoria: pasa de largo
p.k(53, AGACHADO, x=1.7).k(56, PATADA, "in", x=1.3).k(61, PATADA)
r.k(55, GUARDIA).k(57, GOLPEADO, x=-2.1).k(63, GOLPEADO, x=-2.9)
hum(56, -0.9, 3.8, 3.4)
p.k(66, PINA_I, "in", x=0.2).k(68, PINA_I).k(70, PINA_D, "lin", x=0.0).k(73, PINA_D).k(75, CARGA, "io")
r.k(66, dict(GOLPEADO, **{"torso.twist": -30, "head.turn": -30}), "out", x=-3.0).k(70, GOLPEADO, x=-3.2).k(75, GOLPEADO, x=-3.3)
hum(66, -2.0, 4.1); hum(70, -2.2, 4.3, 3.0)
p.caras += [(39, "pain"), (45, "furious")]
r.caras += [(8, "shock"), (14, "furious"), (25, "pain"), (35, "furious"), (57, "pain")]
T.mira = 45
IMP = (8, 24, 38, 56, 66, 70)
aura(T, p, 0, 76, AZUL, sin=IMP)
aura(T, r, 0, 76, ROJO, "#ffc0b0", sin=IMP)
for q, a, b in ((p, 6, 12), (p, 22, 28), (p, 64, 72)):
    estela(T, q, a, b, "Right Arm", AZUL, 0.55)
for a, b in ((16, 21), (36, 41)):
    estela(T, r, a, b, "Right Arm", ROJO, 0.55)
estela(T, r, 46, 54, "Right Leg", ROJO, 0.6)
estela(T, p, 53, 58, "Right Leg", AZUL, 0.6)
T.c(0, (3.5, 15.5, 2.2), (0, 0, 3.5), 42, 4).c(12, (2.0, 14.0, 2.0), (-0.3, 0, 3.6), 42, -3, "lin")
T.c(13, (8.2, 7.4, 2.2), (-0.8, 0, 3.4), 44, -5, corte=True).c(22, (7.6, 6.6, 1.8), (-0.8, 0, 3.4), 44, -7, "lin")              # por atrás de Pacu: el rojo le tira a la cámara
T.c(23, (2.6, 12.5, 0.8), (-0.7, 0, 4.2), 46, 7, corte=True).c(34, (0.6, 13.0, 0.9), (-0.8, 0, 4.2), 46, 3, "lin")               # desde el piso: gancho
T.c(35, (-7.6, 8.4, 3.4), (0.6, 0, 3.5), 44, 5, corte=True).c(45, (-7.0, 7.4, 3.0), (1.0, 0, 3.4), 44, 8, "lin")                 # por atrás del rojo: Pacu la recibe
T.c(46, (3.5, 14.5, 1.6), (0, 0, 3.6), 44, -4, corte=True).c(63, (0.5, 13.5, 1.8), (-0.8, 0, 3.7), 44, 4, "lin")
T.c(64, (6.6, 9.0, 2.8), (-1.6, 0, 3.6), 44, -6, corte=True).c(75, (5.0, 8.6, 2.6), (-2.0, 0, 3.7), 44, -8, "lin")

# ---------------------------------------------------------------- G: el último golpe en cámara lenta + silueta
T = S["g"] = Tramo(38, N)
p, r = duo(T, 1.55, -1.45)
GOLPE = pose(tp=16, tw=50, ht=-44, hn=2, ra=(98, 0, -44), la=(-48, 24), ll=(-42, 6), rl=(44, 4))
p.k(0, pose(tp=0, tw=-72, ht=58, hn=2, ra=(20, 92), la=(80, 10, -20), ll=(42, 5), rl=(-40, 9))).k(9, pose(tp=2, tw=-60, ht=50, hn=2, ra=(50, 88), la=(76, 10, -20), ll=(42, 5), rl=(-40, 9)), "io").k(24, GOLPE, "io", x=1.45).k(33, dict(GOLPE, **{"torso.twist": 60}), "lin", x=1.05).k(37, dict(GOLPE, **{"torso.twist": 60}), "lin")
BR = dict(la=(-24, 22), ra=(-24, 22))
r.k(0, pose(tp=-20, hn=-20, ll=(24, 8), rl=(-10, 10), **BR), x=-1.75).k(12, pose(tp=-4, hn=0, ht=10, ll=(18, 8), rl=(-12, 10), **BR), "io").k(24, pose(tp=-6, hn=-4, ht=8, ll=(18, 8), rl=(-12, 10), **BR), "lin").k(33, pose(tp=-16, tw=14, hn=-18, ht=42, hl=14, ll=(24, 8), rl=(-4, 12), la=(-10, 40), ra=(-10, 40)), "lin", x=-1.85).k(37, pose(tp=-24, tw=18, hn=-24, ht=46, hl=16, ll=(28, 8), rl=(2, 12), la=(16, 60), ra=(16, 60)), "lin", x=-2.0)
r.caras = [(0, "pain"), (10, "shock"), (25, "pain")]
p.caras = [(0, "angry"), (24, "furious")]
T.mira = 40
T.c(0, (2.8, 12.5, 2.7), (-0.3, 0, 3.7), 42, 5).c(22, (0.8, 11.0, 2.9), (-0.6, 0, 3.9), 42, 0).c(36, (-0.4, 8.6, 3.2), (-1.0, 0, 4.1), 42, -3).c(37, (1, 21, 2.2), (-0.5, 0, 3.2), 42, 0, corte=True)

estela(T, p, 10, 26, "Right Arm", AZUL, 0.55)
aura(T, p, 0, 36, AZUL)
T.e(25, "chispas", pos=(-1.4, 0.8, 4.6), s=1.2, frames=11, n=12, seed=2)

# ---------------------------------------------------------------- H: el rojo sale disparado, carga rosa y hongo gigante; Pacu camina sin mirar
T = S["h"] = Tramo(136, V)
p, r = duo(T, 0.0, -4.0)
q = T.act["quemado"] = Tr("rival_quemado", x=1.2, y=3.3, yaw=-80)
TIRADO = pose(tp=86, hn=-72, la=(150, 34), ra=(130, 40), ll=(6, 16), rl=(-4, 14))
q.k(0, VOLANDO).k(91, dict(VOLANDO, **{"torso.pitch": -200.0}), "paso", z=26).k(98, dict(TIRADO), "lin", z=0).k(100, TIRADO, "out", z=0.7).k(102, TIRADO, "in", z=0)
for f in range(108, 136, 3):                                   # le tiembla una pierna
    q.k(f, dict(TIRADO, **{"lleg.swing": -14.0 if f % 2 else 4.0}), "io")
q.no.append((0, 91))
q.caras = [(0, "shock")]
T.e(98, "crater", pos=(1.2, 3.3, 0), s=1.6, frames=40, seed=31)
T.e(98, "piedras", pos=(1.2, 3.3, 0), s=0.9, frames=38, n=16, fuerza=8, seed=32)
T.e(98, "corona", pos=(1.2, 3.3, 0), s=3.4, frames=11)
T.e(101, "humito", pos=(1.6, 3.3, 1.3), s=0.8, frames=34, n=8)
p.k(0, PINA_D, yaw=90).k(12, PINA_D).k(24, PARADO, "io").k(40, PARADO).k(48, PARADO, "io", yaw=-90)
for f in range(52, 136):                                       # camina tranquilo hacia la cámara
    c = math.sin((f - 52) * math.pi / 7)
    p.k(f, pose(tp=2, hn=-2, la=(26 * c, 8), ra=(-26 * c, 8), ll=(-30 * c, 3), rl=(30 * c, 3), tw=5 * c), "lin", x=0.0 + 0.085 * (f - 52), yaw=-90)
p.caras += [(20, "neutral"), (50, "smug"), (99, "shock"), (112, "smug")]
for i, (f, k, e) in enumerate(p.keys):                                       # mira de reojo al que cayó
    if f >= 98:
        k["head.turn"] = 38 * min(1, (f - 98) / 3) * max(0, min(1, (122 - f) / 5))
r.k(0, VOLANDO, z=2.0).k(14, dict(VOLANDO, **{"torso.pitch": -62 - 1080}), "lin", x=-70, z=9).k(20, dict(VOLANDO, **{"torso.pitch": -62 - 1440}), "lin", x=-88, z=0)
r.no.append((21, 999))
r.caras = [(0, "pain")]
T.e(0, "lineas", pos=(-12, 0, 0), seed=2, frames=3, n=22)
T.e(0, "onda", pos=(-3.0, 0, 4), yaw=90, seed=4, frames=9, s=7)
T.e(0, "corona", pos=(-1, 0, 0), s=7, frames=12)
T.e(0, "piedras", pos=(-2, 0, 0), s=1.2, frames=30, n=16, fuerza=9, seed=5)
T.e(20, "corona", pos=(-90, 0, 0), s=14, frames=12)
T.e(20, "piedras", pos=(-90, 0, 0), s=4, frames=28, n=18, fuerza=24, seed=7)
T.e(24, "carga", pos=(-92, 9, 0), s=22, frames=18)
T.e(42, "hongo", pos=(-96, 5, 0), s=48, frames=96, seed=12, brillo=1.2)
T.e(43, "corona", pos=(-92, 5, 0), s=52, frames=24)
T.e(44, "suelo", pos=(-60, 0, 0), s=80, frames=30)
T.e(43, "piedras", pos=(-70, 0, 0), s=6, frames=60, n=26, fuerza=34, seed=8, vel=0.7)
T.e(50, "piedras", pos=(-6, -3, 0), s=1.4, frames=40, n=16, fuerza=11, seed=11, vel=0.7)
T.c(0, (9.5, 3.4, 3.4), (-30, -1.0, 6), 46, -3).c(20, (9.0, 3.0, 2.6), (-30, -1.0, 8), 46, 0, "out").c(42, (9.4, 2.4, 1.8), (-30, -0.6, 12), 50, 0).c(101, (15.5, 1.3, 2.6), (-30, 1.3, 4.6), 50, 0, "out").c(135, (17.4, 1.3, 2.6), (-30, 1.3, 4.2), 50, 0, "lin")
for f in range(43, 91):
    u = EASE["io"]((f - 42) / 67)
    T.cam.insert(-2, (f, [9.4 + 2.6 * u, 2.4 - 1.4 * u, 1.8 - 0.3 * u, -30, -0.6 + 0.4 * u, 12 + 2.5 * u, 50, 0], "lin", False))
T.tiembla = [(0, 10, 0.4), (20, 6, 0.1), (24, 18, 0.06), (42, 26, 0.45), (68, 42, 0.06), (98, 8, 0.35)]

if __name__ == "__main__":
    for k, T in S.items():
        os.makedirs(os.path.join(sys.argv[1], k), exist_ok=True)
        json.dump(T.json("pelea_" + k), open(os.path.join(sys.argv[1], k, "bake.json"), "w"))
        print(k, T.n, end="  ")
    print("total", sum(T.n for T in S.values()))
