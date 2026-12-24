"""Efectos de pelea estilo anime: esfera de energía, rayo, chispas, humo en remolino, onda en el piso, líneas de velocidad, kunái.
Los llama sets.build_effects con kind="vfx". Todo se hace por código."""
import math
import random

import bpy
from mathutils import Vector

import sets as B

_M = {}


def _mat(n, c, s, a=1.0):
    if n not in _M:
        _M[n] = B.emit_mat("vfx_" + n, c, s, alpha=a)
    return _M[n]


def _fade(col, s, f0, n, a0=0.9, desde=0.3):
    """Material propio que se desvanece entre f0 + desde*n y f0 + n."""
    m = B.emit_mat("vfx_f", col, s, alpha=0.99)
    fac = next(x for x in m.node_tree.nodes if x.type == "MIX_SHADER").inputs[0]
    for f, v in ((f0, a0), (f0 + int(n * desde), a0), (f0 + n, 0.0)):
        fac.default_value = v
        fac.keyframe_insert("default_value", frame=f)
    return m


def _ob(V, F, mats, idx=None, padre=None):
    me = bpy.data.meshes.new("vfx")
    me.from_pydata([tuple(v) for v in V], [], F)
    for m in mats:
        me.materials.append(m)
    if idx:
        me.polygons.foreach_set("material_index", idx)
    ob = bpy.data.objects.new("vfx", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.visible_shadow = False
    ob.parent = padre
    return ob


def _pivote(pos, mira=True):
    e = bpy.data.objects.new("vfx_piv", None)
    bpy.context.scene.collection.objects.link(e)
    e.location = pos
    if mira:
        B._billboard(e)
    return e


def _arcos(r, n, r0, r1, g, largo=(50, 170)):
    """Pinceladas curvas (en el plano XY) entre los radios r0 y r1."""
    V, F = [], []
    for _ in range(n):
        R, a0, L, N = r.uniform(r0, r1), r.uniform(0, 360), r.uniform(*largo), 16
        w, dr = g * r.uniform(0.4, 1.3), r.uniform(-0.10, 0.10)
        i0 = len(V)
        for i in range(N + 1):
            u, a = i / N, math.radians(a0 + L * i / N)
            q, h = R + dr * u, w * math.sin(math.pi * min(1, u * 0.92 + 0.04)) ** 0.7
            V += [Vector((math.cos(a) * (q + h / 2), math.sin(a) * (q + h / 2), 0)), Vector((math.cos(a) * (q - h / 2), math.sin(a) * (q - h / 2), 0))]
        F += [(i0 + 2 * i, i0 + 2 * i + 1, i0 + 2 * i + 3, i0 + 2 * i + 2) for i in range(N)]
    return V, F


def _estrella(r, puntas, dentro=0.55, j=0.35):
    V = [Vector((0, 0, 0))]
    for i in range(puntas * 2):
        a, q = math.pi * i / puntas, (r.uniform(1 - j, 1 + j) if i % 2 == 0 else dentro)
        V.append(Vector((q * math.cos(a), q * math.sin(a), 0)))
    return V, [(0, 1 + i, 1 + (i + 1) % (puntas * 2)) for i in range(puntas * 2)]


def _crece(ob, f0, n, s0, s1, giro=0.0):
    for f in range(f0, f0 + n + 1):
        u = (f - f0) / max(1, n)
        ob.scale = (s0 + (s1 - s0) * (1 - (1 - u) ** 3),) * 3
        ob.keyframe_insert("scale", frame=f)
        if giro:
            ob.rotation_euler = (0, 0, math.radians(giro * (f - f0)))
            ob.keyframe_insert("rotation_euler", frame=f)
    B._key_life(ob, f0, f0 + n)


def _rayo(a, b, r, w, f0, n, partes=7, j=0.16):
    """Rayo quebrado de a a b: dos cintas cruzadas naranjas con otra clarita adentro."""
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    lat = d.normalized().cross(Vector((0, 0, 1)))
    lat = lat.normalized() if lat.length > 0.01 else Vector((1, 0, 0))
    alto = lat.cross(d.normalized())
    P = [a + d * (i / partes) + (lat * r.uniform(-1, 1) + alto * r.uniform(-1, 1)) * L * j * (0 < i < partes) for i in range(partes + 1)]
    V, F, M = [], [], []
    for k, (g, m) in enumerate(((1.0, 0), (0.45, 1))):
        for e in (lat, alto):
            i0 = len(V)
            for i, p in enumerate(P):
                q = w * g * (0.45 + 0.9 * math.sin(math.pi * (i + 0.6) / (partes + 1.2)))
                V += [p + e * q, p - e * q]
            for i in range(partes):
                F.append((i0 + 2 * i, i0 + 2 * i + 1, i0 + 2 * i + 3, i0 + 2 * i + 2))
                M.append(m)
    ob = _ob(V, F, [_mat("rayo", "#ffb01f", 2.2), _mat("rayo_in", "#fff3b0", 4.0)], M)
    B._key_life(ob, f0, f0 + n - 1)


def add(e, f0):
    r = random.Random(e.get("seed", 1) * 13 + 5)
    t, n, s, pos = e["tipo"], e.get("frames", 8), e.get("s", 1.0), Vector(e.get("pos", (0, 0, 0)))
    if t == "esfera":                                         # explosión: núcleo blanco, puntas, anillos girando y rayitos
        p = _pivote(pos)
        am, bl = e.get("color", "#ffe45c"), "#ffffff"
        for k, (col, R, z, punt) in enumerate(((am, 1.0, -0.06, 15), (bl, 0.78, 0.0, 13))):
            V, F = _estrella(r, punt, 0.62, 0.3)
            ob = _ob(V, F, [_fade(col, 2.0, f0, n, 0.95 if k else 0.8, 0.25)], padre=p)
            ob.location.z = z * s
            _crece(ob, f0, n, 0.35 * s * R, s * R, 3 if k else -4)
        for k in range(3):
            V, F = _arcos(r, 9, 0.75 + 0.2 * k, 1.05 + 0.28 * k, 0.07, (40, 130))
            ob = _ob(V, F, [_fade("#eaf6ff", 1.2, f0, n, 0.8, 0.45)], padre=p)
            ob.location.z = 0.05 * s
            _crece(ob, f0, n, 0.5 * s, s * (1.25 + 0.25 * k), (9, -7, 5)[k])
        for k in range(e.get("rayos", 6)):
            a = r.uniform(0, 6.283)
            q = Vector((math.cos(a), 0, math.sin(a)))
            _rayo(pos + q * 0.4 * s, pos + q * s * r.uniform(1.1, 1.7), r, 0.035 * s, f0 + r.randint(0, n // 2), 2, 5)
    elif t == "rayo":
        P = [Vector(q) for q in e["puntos"]]
        for k in range(0, n, 2):
            for a, b in zip(P, P[1:]):
                _rayo(a, b, r, 0.28 * s * (1 - 0.6 * k / n), f0 + k, 2)
    elif t == "chispas":
        for _ in range(e.get("n", 8)):
            q = pos + Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))) * s
            _rayo(q, q + Vector((r.uniform(-1, 1), r.uniform(-0.5, 0.5), r.uniform(-1, 1))) * 0.55 * s, r, 0.05 * s ** 0.5, f0 + r.randint(0, max(0, n - 2)), 2, 4, 0.25)
    elif t == "humo":                                         # remolino de humo gris (para el fondo negro)
        p = _pivote(pos)
        for k in range(3):
            V, F = _arcos(r, 12, 0.35 + 0.22 * k, 0.65 + 0.28 * k, 0.10, (30, 110))
            _crece(_ob(V, F, [_fade(("#ffffff", "#aab0bd", "#6d7380")[k], 0.9, f0, n, (0.75, 0.4, 0.25)[k], 0.15)], padre=p), f0, n, 0.45 * s, s * (1.0 + 0.2 * k), (8, -5, 4)[k])
        V, F = _estrella(r, 9, 0.35, 0.5)
        _crece(_ob(V, F, [_fade("#ffffff", 1.5, f0, max(3, n // 3), 0.95, 0.3)], padre=p), f0, max(3, n // 3), 0.3 * s, 0.75 * s)
    elif t == "suelo":                                        # onda que se abre pegada al piso
        for k in range(2):
            V, F = _arcos(r, 16, 0.8 - 0.25 * k, 1.0 - 0.1 * k, 0.12, (30, 90))
            ob = _ob(V, F, [_fade("#ffffff", 1.0, f0, n, 0.7 - 0.25 * k, 0.2)])
            ob.location = pos + Vector((0, 0, 0.08 + 0.12 * k))
            _crece(ob, f0, n, 0.2 * s, s * (1 + 0.15 * k), 3)
    elif t == "lineas":                                       # líneas de velocidad alrededor de pos, a lo largo de x
        V, F, M = [], [], []
        for _ in range(e.get("n", 16)):
            y, z = r.uniform(*e.get("y", (-5, 5))), r.uniform(0.2, 7.5)
            if abs(y) < 1.4 and 0.8 < z < 6:
                continue
            x, L, w = r.uniform(-9, 5), r.uniform(5, 13), r.uniform(0.02, 0.09)
            i0 = len(V)
            V += [Vector((x, y, z)), Vector((x + L * 0.6, y, z + w)), Vector((x + L, y, z + r.uniform(-.1, .1))), Vector((x + L * 0.6, y, z - w))]
            F.append((i0, i0 + 1, i0 + 2, i0 + 3))
            M.append(0 if r.random() < 0.8 else 1)
        ob = _ob(V, F, [_mat("linea", "#ffffff", 1.1, 0.8), _mat("linea_n", "#15161c", 1.0, 0.9)], M)
        ob.location = pos
        B._key_life(ob, f0, f0 + n - 1)
    elif t == "kunai":                                        # vuela de pos a hasta, punta adelante
        V = [Vector(v) for v in ((1.5, 0, 0), (0.45, 0.2, 0), (0.45, 0, 0.32), (0.45, -0.2, 0), (0.45, 0, -0.32), (0, 0, 0))]
        F = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)]
        M = [0] * 8
        for x0, x1, w, m in ((-0.75, 0.05, 0.075, 1),):
            i0 = len(V)
            V += [Vector((x, a * w, b * w)) for x in (x0, x1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            F += [(i0 + q, i0 + (q + 1) % 4, i0 + 4 + (q + 1) % 4, i0 + 4 + q) for q in range(4)]
            M += [m] * 4
        i0, N = len(V), 12
        for i in range(N):
            a = 2 * math.pi * i / N
            for R, y in ((0.24, -0.05), (0.24, 0.05), (0.14, 0.05), (0.14, -0.05)):
                V.append(Vector((-0.95 + R * math.cos(a), y, R * math.sin(a))))
        for i in range(N):
            for q in range(4):
                j = (i + 1) % N
                F.append((i0 + 4 * i + q, i0 + 4 * i + (q + 1) % 4, i0 + 4 * j + (q + 1) % 4, i0 + 4 * j + q))
                M.append(0)
        for k in ("metal", "mango"):
            if k not in _M:
                _M[k] = B.mat("kunai_" + k, "#23262e" if k == "metal" else "#6b3a24", 0.35 if k == "metal" else 0.8)
        i0 = len(V)                                           # estela blanca
        V += [Vector((0.9, 0, 0.42)), Vector((-3.6, 0, 0.05)), Vector((0.9, 0, 0.36)), Vector((0.9, 0, -0.42)), Vector((-3.6, 0, -0.05)), Vector((0.9, 0, -0.36))]
        F += [(i0, i0 + 1, i0 + 2), (i0 + 3, i0 + 4, i0 + 5)]
        M += [2, 2]
        ob = _ob(V, F, [_M["metal"], _M["mango"], _mat("linea", "#ffffff", 1.1, 0.8)], M)
        ob.scale = (s,) * 3
        b = Vector(e["hasta"])
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = (b - pos).to_track_quat("X", "Z")
        for f in range(f0, f0 + n + 1):
            ob.location = pos.lerp(b, (f - f0) / n)
            ob.keyframe_insert("location", frame=f)
        B._key_life(ob, f0, f0 + n)
