"""Herramientas comunes de las coreografías por tramos: poses, caminar, hablar, sentarse, objetos (salió de coreo_silla.py).
Uso: from coreo_base import *; arranca(dict(a=0, b=1.5, ..., fin=60))   # segundos en que empieza cada tramo"""
import json, math, os, random, sys
from coreo_pelea import Tr, Tramo as _Tramo, pose, EASE

PLAZA, ESCUELA, CALLE, LILA, PARQUE, COCINA, MEDICO, COMEDOR = "plaza_pueblo", "school_front", "calle_verde", "calle_lila", "parque_pueblo", "cocina", "doctor_office", "dining_room"
SEG, CORTES, _K = {}, {}, []
def arranca(seg): SEG.update(seg); CORTES.update({k: round(v * 24) for k, v in seg.items()}); _K[:] = list(CORTES)
E, HELD = {}, {}
def carpeta(k): return k if k.islower() else "z" + k.lower()               # A..O van en za..zo
def Tramo(k, fondo, look=None): T = E[k] = _Tramo(CORTES[_K[_K.index(k) + 1]] - CORTES[k], fondo); T.k = k; T.look = look; HELD[k] = {}; return T
def q(T, seg): return round(seg * 24) - CORTES[T.k]                        # segundo de la voz -> cuadro dentro del tramo
class Mini(Tr):                                                          # personajes "_mini": miden 0.64, los pies igual quedan en el piso
    def cuadro(self, f, *a, **k):
        st = super().cuadro(f, *a, **k); z = self.en(f)["root.z"]; x, y, q = st["loc"]; st["loc"] = (x, y, z + (q - z) * .64); return st
class Giga(Tr):                                                          # personajes "_giga": miden 5 veces más
    def cuadro(self, f, *a, **k):
        st = super().cuadro(f, *a, **k); z = self.en(f)["root.z"]; x, y, q = st["loc"]; st["loc"] = (x, y, z + (q - z) * 5); return st
def pon(T, n, cara="neutral", lleva=(), alias=None, **p):
    al = alias or n; a = T.act[al] = (Mini if n.endswith("_mini") else Giga if n.endswith("_giga") else Tr)(n, **p); a.caras = [(0, cara)]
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


def guarda(salida, nombre):
    for k, T in E.items():
        c = carpeta(k); os.makedirs(os.path.join(salida, c, "f"), exist_ok=True); d = T.json(nombre + "_" + c); d["held"] = {a: v for a, v in HELD[k].items() if v}
        json.dump(d, open(os.path.join(salida, c, "bake.json"), "w"))
    print(" ".join(f"{carpeta(k)}:{T.n}" for k, T in E.items())); print(sum(T.n for T in E.values()))
