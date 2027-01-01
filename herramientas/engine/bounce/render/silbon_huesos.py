"""Esqueleto del Silbón sin Blender: lo usan silbon3d.py (para dibujar) y las coreografías (para saber dónde queda una mano o la boca)."""
import math
import numpy as np
ESC = 10.5 / 28.8; rad = math.radians; V = lambda p: np.array(p, float)
# hueso: (cabeza, punta, padre) en medidas del modelo, ya mirando a +y
HUESOS = dict(cadera=((0, 0, -.6), (0, 0, 2), None), panza=((0, 0, 2), (0, 0, 5.6), "cadera"), pecho=((0, 0, 5.6), (0, 0, 9.3), "panza"), cuello=((0, 0, 9.3), (0, .1, 10.6), "pecho"), cabeza=((0, .1, 10.6), (0, .1, 14), "cuello"))
for s_, l_ in ((1, "d"), (-1, "i")):
    HUESOS.update({"brazo_" + l_: ((2.3 * s_, -.6, 8.95), (7.0 * s_, -.6, 8.95), "pecho"), "ante_" + l_: ((7.0 * s_, -.6, 8.95), (11.4 * s_, -.6, 8.95), "brazo_" + l_), "mano_" + l_: ((11.4 * s_, -.6, 8.95), (14.3 * s_, -.6, 8.95), "ante_" + l_),
                   "muslo_" + l_: ((1.05 * s_, -.1, -1.2), (1.2 * s_, -.55, -7.2), "cadera"), "pierna_" + l_: ((1.2 * s_, -.55, -7.2), (1.2 * s_, -.7, -13.6), "muslo_" + l_), "pie_" + l_: ((1.2 * s_, -.7, -13.6), (1.2 * s_, 2.4, -14.5), "pierna_" + l_)})
# tp cabeceo del torso, tr de costado, tw giro; n* cabeza; por lado (d = +x, i = -x): br levantar de costado, bs hacia adelante, bt giro del brazo, co codo, ma muñeca, ls pierna adelante, lr abrir, ro rodilla, pi pie
POSE = dict(tp=0, tr=0, tw=0, ct=0, nn=0, nt=0, ng=0, silba=0, salto=0, **{k + l: v for l in "di" for k, v in dict(br=6, bs=4, bt=0, co=8, ma=0, ls=0, lr=3, ro=2, pi=0).items()})


def _rot(a, e):
    c, s = math.cos(rad(a)), math.sin(rad(a)); i, j = ((1, 2), (2, 0), (0, 1))[e]; M = np.eye(3); M[i, i] = M[j, j] = c; M[i, j], M[j, i] = -s, s; return M


def giros(p):
    """Ángulos -> rotación de cada hueso respecto de su padre (en ejes del modelo)."""
    X, Y, Z = (lambda a: _rot(a, 0)), (lambda a: _rot(a, 1)), (lambda a: _rot(a, 2)); p = {**POSE, **p}; R = {}
    R["cadera"] = Y(p["ct"]); R["panza"] = Z(p["tw"] * .4) @ Y(p["tr"] * .5 - p["ct"]) @ X(-p["tp"] * .5); R["pecho"] = Z(p["tw"] * .6) @ Y(p["tr"] * .5) @ X(-p["tp"] * .5)
    R["cuello"] = Z(p["ng"] * .4) @ Y(p["nt"] * .5) @ X(-p["nn"] * .5); R["cabeza"] = Z(p["ng"] * .6) @ Y(p["nt"] * .5) @ X(-p["nn"] * .5)
    for s, l in ((1, "d"), (-1, "i")):
        q = l
        R["brazo_" + l] = X(p["bs" + q]) @ Y(s * (90 - p["br" + q])) @ X(p["bt" + q]); R["ante_" + l] = Z(s * p["co" + q]); R["mano_" + l] = Y(s * p["ma" + q])
        R["muslo_" + l] = Y(-s * p["lr" + q] - p["ct"]) @ X(p["ls" + q]); R["pierna_" + l] = X(-p["ro" + q]); R["pie_" + l] = Y(s * p["lr" + q] * .7) @ X(p["ro" + q] - p["ls" + q] + p["pi" + q])
    return R


def donde(p, hueso, punto=None):
    """Lugar (en unidades del mundo, sin girar) de un punto del hueso con esa pose; sirve para apoyar los pies y agarrar cosas."""
    R = giros(p); cad = []; h = hueso
    while h: cad.append(h); h = HUESOS[h][2]
    A, t = np.eye(3), np.zeros(3)
    for h in cad[::-1]: c = V(HUESOS[h][0]); t = t + A @ (c - R[h] @ c); A = A @ R[h]
    return A @ V(HUESOS[hueso][1] if punto is None else punto) + t
def base(p):
    """Cuánto hay que subir la cadera para que el pie más bajo toque el piso."""
    return -min(min(donde(p, "pie_" + l, (1.2 * s, y, -14.69))[2] for y in (-1.2, 2.9)) for s, l in ((1, "d"), (-1, "i")))
def mano(p, l, adentro=.55):
    """Centro de la palma, en unidades del mundo respecto de los pies."""
    return mundo(p, "mano_" + l, (12.6 * (1 if l == "d" else -1), -.6, 8.95 - adentro))
def mundo(p, hueso, punto):
    """Ese punto en unidades del mundo, contando desde los pies y sin girar."""
    q = donde(p, hueso, punto); q[2] += base(p); q = q * ESC; q[2] += {**POSE, **p}["salto"]; return q
BOCA, OJOS = (0, 1.25, 10.72), (0, 1.1, 11.97)
