"""Pelea estilo anime (según el video de ejemplo del usuario): corrida inclinada con remolino, ráfaga de piñas con pinceladas,
salto y golpe final. Cada acción fija la pose cuadro por cuadro (actor.fija) y deja efectos "pincel" (render/sets.py)."""
import math

FPS = 24.0
PIERNAS, BRAZOS = ["Left Leg", "Right Leg"], ["Left Arm", "Right Arm"]


def _fijar(a, t0, t1, fn):
    if not hasattr(a, "fija"):
        a.fija = []
    a.fija.append((t0 - 1e-6, t1 - 1e-6, fn))


def _ocultar(a, t, n, partes):
    if not hasattr(a, "oculta"):
        a.oculta = []
    a.oculta.append((t - 0.4 / FPS, t + (n - 0.6) / FPS, partes))


def _q(t):
    return round(t * FPS) / FPS


def _pos(p0, p1, u):
    return [p0[i] + (p1[i] - p0[i]) * u for i in range(len(p0))]


def _yaw(p0, p1):
    return math.degrees(math.atan2(-(p1[0] - p0[0]), p1[1] - p0[1]))


def _paso(k, lado):
    """Pose de corrida: k = cuadro dentro del paso, lado = 0/1 (qué pierna va adelante)."""
    w = k * 3.5
    ad, at = ("rleg", "lleg") if lado else ("lleg", "rleg")
    ba, bt = ("larm", "rarm") if lado else ("rarm", "larm")
    return {"torso.pitch": 50, "torso.twist": 14 if lado else -14, "torso.roll": 0, "head.nod": -40, "head.turn": 0, "head.tilt": 0,
            ad + ".swing": 98 - w * 2, at + ".swing": -42 + w, ad + ".raise": 4, at + ".raise": 4,
            ba + ".swing": 138 - w, bt + ".swing": -66 + w, ba + ".raise": 10, bt + ".raise": 14}


def corre(S, a, t, desde, hasta, dur, paso=5):
    """Corre de desde a hasta ([x, y]) en dur segundos; el último cuadro de cada paso es un remolino."""
    t = _q(t)
    yaw = _yaw(desde, hasta)

    def fn(tt):
        f = int(round((tt - t) * FPS))
        x, y = _pos(desde, hasta, min(1, (tt - t) / dur))
        q = _paso(f % paso, (f // paso) % 2)
        q.update({"root.x": x, "root.y": y, "root.yaw": yaw, "root.ground": 1.0, "root.pivot": 0, "root.z": 0.18 + 0.22 * math.sin(math.pi * (f % paso) / paso)})
        return q
    _fijar(a, t, t + dur, fn)
    for f in range(paso - 1, int(dur * FPS), paso):
        tt = t + f / FPS
        x, y = _pos(desde, hasta, f / FPS / dur)
        _ocultar(a, tt, 1, PIERNAS + BRAZOS)
        S.effect(tt, "pincel", tipo="remolino", pos=(x, y, 0), yaw=yaw, seed=f, frames=1)


def salta(S, a, t, desde, hasta, dur, alto=3.0):
    """Salto en arco de desde a hasta ([x, y, z]) con el puño atrás, listo para pegar."""
    t = _q(t)
    yaw = _yaw(desde, hasta)

    def fn(tt):
        u = min(1, (tt - t) / dur)
        x, y, z = _pos(desde, hasta, u)
        g = min(1, u * 3)
        return {"root.x": x, "root.y": y, "root.z": z + alto * 4 * u * (1 - u), "root.yaw": yaw, "root.ground": 0.0, "root.pivot": 0,
                "torso.pitch": 22 - 10 * u, "torso.twist": -32 * g, "torso.roll": 0, "head.nod": -14, "head.turn": 20 * g, "head.tilt": 0,
                "lleg.swing": 72, "rleg.swing": -38, "lleg.raise": 5, "rleg.raise": 5,
                "larm.swing": 86, "rarm.swing": -70 - 20 * u, "larm.raise": 12, "rarm.raise": 26}
    _fijar(a, t, t + dur, fn)
    for k in range(2, int(dur * FPS) - 1, 3):                     # estela del salto
        x, y, z = _pos(desde, hasta, k / FPS / dur)
        z += alto * 4 * (k / FPS / dur) * (1 - k / FPS / dur)
        S.effect(t + k / FPS, "pincel", tipo="estela", pos=(x, y, z + 2.6), yaw=yaw, seed=k, frames=2)


def rafaga(S, a, t, pos, yaw, dur, paso=3):
    """Ráfaga de piñas en el aire o en el piso (pos = [x, y, z]): un cuadro de pincelada y dos con el puño estirado."""
    t = _q(t)
    fx, fy = -math.sin(math.radians(yaw)), math.cos(math.radians(yaw))

    def fn(tt):
        f = int(round((tt - t) * FPS))
        lado, k = (f // paso) % 2, f % paso
        s = 1 if lado else -1
        pega, otro = ("rarm", "larm") if lado else ("larm", "rarm")
        av = 0.18 * (k > 0)
        return {"root.x": pos[0] + fx * av, "root.y": pos[1] + fy * av, "root.z": pos[2] + 0.10 * math.sin(f * 1.3), "root.yaw": yaw, "root.ground": 0.0 if pos[2] > 0.3 else 1.0, "root.pivot": 0,
                "torso.pitch": 13, "torso.twist": s * (40 if k else 26), "torso.roll": -s * 3, "head.nod": -4, "head.turn": -s * (36 if k else 22), "head.tilt": 0,
                pega + ".swing": 104, pega + ".raise": -4, pega + ".twist": -s * -34 if k else 0, otro + ".swing": 34, otro + ".raise": 16, otro + ".twist": 0,
                "lleg.swing": 34 + 4 * s, "rleg.swing": -14 - 4 * s, "lleg.raise": 5, "rleg.raise": 7}
    _fijar(a, t, t + dur, fn)
    for n, f in enumerate(range(0, int(dur * FPS), paso)):
        lado = (f // paso) % 2
        tt = t + f / FPS
        _ocultar(a, tt, 1, ["Right Arm" if lado else "Left Arm"])
        S.effect(tt, "pincel", tipo="pina", pos=(pos[0], pos[1], pos[2] + 3.5), yaw=yaw, seed=n, lado=1 if lado else -1, frames=1)
        S.effect(tt + 1 / FPS, "pincel", tipo="pina", pos=(pos[0], pos[1], pos[2] + 3.5 + 0.55 * math.sin(n * 2.4)), yaw=yaw, seed=n + 50, lado=-1 if lado else 1, frames=1)
        S.effect(tt + 1 / FPS, "pincel", tipo="choque", pos=(pos[0] + fx * 3.0, pos[1] + fy * 3.0, pos[2] + 3.6 + 0.7 * math.sin(n * 2.1)), yaw=yaw, seed=n, frames=2, s=1.0 + 0.35 * (n % 3))


def remate(S, a, t, pos, yaw, carga=0.5, sigue=0.8):
    """Golpe final: carga hacia atrás, un cuadro de pincelada enorme y el puño clavado."""
    t = _q(t)
    th = _q(t + carga)
    fx, fy = -math.sin(math.radians(yaw)), math.cos(math.radians(yaw))

    def fn(tt):
        if tt < th - 1e-6:
            u = min(1, (tt - t) / (carga * 0.6))
            u = 1 - (1 - u) ** 2
            tem = 0.05 * math.sin(tt * 90) * u
            return {"root.x": pos[0] - fx * 0.9 * u + tem, "root.y": pos[1] - fy * 0.9 * u, "root.z": pos[2], "root.yaw": yaw, "root.ground": 0.0, "root.pivot": 0, "torso.pitch": -8 * u, "torso.twist": -58 * u, "torso.roll": 0,
                    "head.nod": 0, "head.turn": 50 * u, "head.tilt": 0, "rarm.swing": -72 * u, "rarm.raise": 30 * u, "larm.swing": 84 * u, "larm.raise": 6, "lleg.swing": 62 * u, "rleg.swing": -34 * u, "lleg.raise": 4, "rleg.raise": 8, "rarm.twist": 0, "larm.twist": 0}
        return {"root.x": pos[0] + fx * 0.9, "root.y": pos[1] + fy * 0.9, "root.z": pos[2], "root.yaw": yaw, "root.ground": 0.0, "root.pivot": 0, "torso.pitch": 26, "torso.twist": 46, "torso.roll": 0, "head.nod": -14, "head.turn": -40, "head.tilt": 0,
                "rarm.swing": 114, "rarm.raise": -2, "rarm.twist": 36, "larm.swing": -58, "larm.raise": 24, "larm.twist": 0, "lleg.swing": 48, "rleg.swing": -58, "lleg.raise": 4, "rleg.raise": 8}
    _fijar(a, t, th + sigue, fn)
    _ocultar(a, th, 1, ["Right Arm"])
    p = (pos[0] + fx * 1.0, pos[1] + fy * 1.0, pos[2] + 3.5)
    S.effect(th, "pincel", tipo="pina", pos=p, yaw=yaw, seed=99, lado=1, frames=2, s=1.9)
    S.effect(th, "pincel", tipo="choque", pos=(p[0] + fx * 2.6, p[1] + fy * 2.6, p[2]), yaw=yaw, seed=7, frames=4, s=3.6)
    S.effect(th + 1 / FPS, "pincel", tipo="onda", pos=(p[0] + fx * 2.6, p[1] + fy * 2.6, p[2]), yaw=yaw, seed=8, frames=9, s=9.0)


def cae(S, a, t, desde, dur=0.5, yaw=0.0):
    """Cae al piso y queda agachado tipo superhéroe."""
    t = _q(t)

    def fn(tt):
        u = min(1, (tt - t) / dur)
        q = {"root.x": desde[0], "root.y": desde[1], "root.yaw": yaw, "root.pivot": 0, "torso.roll": 0, "head.tilt": 0, "head.turn": 0}
        if u < 1:
            q.update({"root.z": desde[2] * (1 - u * u), "root.ground": 0.0, "torso.pitch": 8, "torso.twist": 0, "head.nod": 10, "larm.swing": 30, "rarm.swing": 30, "larm.raise": 80, "rarm.raise": 80, "lleg.swing": 30, "rleg.swing": -20, "lleg.raise": 8, "rleg.raise": 8})
        else:
            q.update({"root.z": 0.0, "root.ground": 1.0, "torso.pitch": 34, "torso.twist": 0, "head.nod": -30, "larm.swing": 40, "rarm.swing": -70, "larm.raise": 8, "rarm.raise": 30, "lleg.swing": 110, "rleg.swing": -26, "lleg.raise": 10, "rleg.raise": 10})
        return q
    _fijar(a, t, 1e9, fn)
    S.effect(t + dur, "dust", pos=(desde[0], desde[1], 0), n=9, spread=2.6, size=0.4)
