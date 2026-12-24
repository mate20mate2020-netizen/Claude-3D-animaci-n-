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


def _mat_fuego(f0, n, brillo=1.0, humo="#1a0d10", deshace=0.55):
    """Fuego de dibujito: blanco -> amarillo -> naranja -> rojo -> humo negro, y al final se deshace en pedacitos."""
    m = bpy.data.materials.new("vfx_fuego")
    m.use_nodes = True
    m["no_haze"] = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    tc, inf = N("ShaderNodeTexCoord"), N("ShaderNodeObjectInfo")
    nz = N("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.7, 3.0
    L(tc.outputs["Object"], nz.inputs["Vector"])

    def cuenta(op, a, b):
        k = N("ShaderNodeMath")
        k.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                k.inputs[i].default_value = v
            else:
                L(v, k.inputs[i])
        return k.outputs[0]
    L(cuenta("MULTIPLY", inf.outputs["Random"], 40.0), nz.inputs["W"])
    lw = N("ShaderNodeLayerWeight")
    calor, corte = N("ShaderNodeValue"), N("ShaderNodeValue")
    p = cuenta("ADD", calor.outputs[0], cuenta("MULTIPLY", cuenta("SUBTRACT", nz.outputs[0], 0.5), 1.5))
    p = cuenta("SUBTRACT", p, cuenta("MULTIPLY", lw.outputs["Facing"], 0.30))
    p = cuenta("ADD", p, cuenta("MULTIPLY", cuenta("SUBTRACT", inf.outputs["Random"], 0.5), 0.22))
    rp = N("ShaderNodeValToRGB")
    el = rp.color_ramp.elements
    el[0].position, el[0].color = 0.0, B.hexcol(humo)
    el[1].position, el[1].color = 1.0, (1, 1, 1, 1)
    for x, c in ((0.16, humo), (0.24, "#5c0c0a"), (0.38, "#d92b0a"), (0.52, "#ff7a12"), (0.66, "#ffc62a"), (0.82, "#fff3b8")):
        q = el.new(x)
        q.color = B.hexcol(c)
    L(p, rp.inputs[0])
    em = N("ShaderNodeEmission")
    L(rp.outputs[0], em.inputs["Color"])
    L(cuenta("ADD", 0.9, cuenta("MULTIPLY", cuenta("MAXIMUM", p, 0.0), 1.5 * brillo)), em.inputs["Strength"])
    nz2 = N("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value, nz2.inputs["Detail"].default_value = 2.6, 4.0
    L(tc.outputs["Object"], nz2.inputs["Vector"])
    tr, mx, out = N("ShaderNodeBsdfTransparent"), N("ShaderNodeMixShader"), N("ShaderNodeOutputMaterial")
    L(cuenta("GREATER_THAN", nz2.outputs[0], corte.outputs[0]), mx.inputs[0])
    L(tr.outputs[0], mx.inputs[1])
    L(em.outputs[0], mx.inputs[2])
    L(mx.outputs[0], out.inputs["Surface"])
    for u, v in ((0, 1.35), (0.10, 1.05), (0.28, 0.72), (0.5, 0.38), (0.72, 0.10), (1, -0.2)):
        calor.outputs[0].default_value = v
        calor.outputs[0].keyframe_insert("default_value", frame=f0 + u * n)
    for u, v in ((0, 0.0), (deshace, 0.22), (1, 0.80)):
        corte.outputs[0].default_value = v
        corte.outputs[0].keyframe_insert("default_value", frame=f0 + u * n)
    return m


def _bola(r):
    """Nube redonda con bultos (una de seis, repetidas)."""
    k = r.randrange(6)
    if ("bola", k) not in _M:
        from mathutils import noise
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1)
        ob = bpy.context.object
        for v in ob.data.vertices:
            q = v.co.normalized()
            v.co = q * (0.80 + 0.36 * (1 - abs(noise.noise(q * 1.7 + Vector((k * 9, 0, 0))))) ** 2 - 0.22 * abs(noise.noise(q * 4 + Vector((0, k * 5, 0)))))
        for f in ob.data.polygons:
            f.use_smooth = True
        _M["bola", k] = ob.data
        bpy.data.objects.remove(ob)
    return _M["bola", k]


def _nubes(lista, m, f0, n, arranque=0.35, achica=0.0):
    """lista de (posición inicial, final, radio). Salen disparadas, frenan y siguen subiendo despacito."""
    for r, p0, p1, R in lista:
        me = _bola(r).copy()
        me.materials.clear()
        me.materials.append(m)
        ob = bpy.data.objects.new("vfx_nube", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.visible_shadow = False
        ob.rotation_euler = [r.uniform(0, 6.28) for _ in range(3)]
        for f in range(f0, f0 + n + 1, 1 if n < 20 else 2):
            u = (f - f0) / n
            k = 1 - (1 - min(1, u / arranque)) ** 3
            ob.location = p0.lerp(p1, k) + Vector((0, 0, R * 0.7 * u))
            ob.scale = (R * (0.25 + 0.75 * k + 0.12 * u) * (1 - achica * max(0.0, u - 0.45) / 0.55),) * 3
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("scale", frame=f)
        B._key_life(ob, f0, f0 + n)


def _luz(pos, col, energia, f0, n, radio=1.0):
    d = bpy.data.lights.new("vfx_luz", "POINT")
    d.color, d.shadow_soft_size = B.hexcol(col)[:3], radio
    ob = bpy.data.objects.new("vfx_luz", d)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = pos
    for f, v in ((f0 - 1, 0), (f0, energia), (f0 + max(1, n // 3), energia * 0.55), (f0 + n, 0)):
        d.energy = v
        d.keyframe_insert("energy", frame=f)


def _corona(r, N, alto, abre):
    """Pared en redondo con borde de llamas, para salpicaduras de aire y auras."""
    V, F = [], []
    for i in range(N + 1):
        a = 2 * math.pi * i / N
        h = alto * (r.uniform(0.7, 1.25) if i % 2 else r.uniform(0.25, 0.6))
        V += [Vector((math.cos(a), math.sin(a), 0)), Vector((math.cos(a) * abre, math.sin(a) * abre, h))]
    F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(N)]
    return V, F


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
    elif t == "hongo":                                        # explosión nuclear: anillo de abajo, columna y sombrero
        U = lambda a, q, z: pos + Vector((math.cos(a) * q, math.sin(a) * q, z)) * s
        c = pos + Vector((0, 0, 0.15 * s))
        base = [(r, c, U(6.283 * i / 11 + r.uniform(-.2, .2), r.uniform(0.42, 0.62), r.uniform(0.04, 0.12)), s * r.uniform(0.15, 0.23)) for i in range(11)]
        col = [(r, c, U(r.uniform(0, 6.3), 0.06, 0.16 + 0.13 * i), s * r.uniform(0.13, 0.18)) for i in range(5)]
        som = [(r, c + Vector((0, 0, 0.3 * s)), U(6.283 * i / 10, r.uniform(0.28, 0.42), r.uniform(0.84, 1.0)), s * r.uniform(0.19, 0.27)) for i in range(10)]
        som += [(r, c + Vector((0, 0, 0.3 * s)), U(r.uniform(0, 6.3), r.uniform(0, 0.2), r.uniform(1.0, 1.16)), s * r.uniform(0.2, 0.28)) for i in range(5)]
        m = _mat_fuego(f0, n, e.get("brillo", 1.0))
        _nubes(base + col + som, m, f0, n, 0.25)
        for k, (z, R) in enumerate(((0.62, 0.75), (0.95, 0.62), (0.05, 1.5))):   # anillos de aire
            V, F = _arcos(r, 12, 0.92, 1.05, 0.05, (60, 160))
            ob = _ob(V, F, [_fade("#ffffff", 1.1, f0, int(n * 0.8), 0.6, 0.3)])
            ob.location = pos + Vector((0, 0, z * s))
            _crece(ob, f0 + 1, int(n * 0.8), 0.2 * s, R * s, (3, -4, 2)[k])
        _luz(pos + Vector((0, 0, 0.5 * s)), "#ff9a3c", 900 * s * s, f0, int(n * 0.7), 0.4 * s)
    elif t == "fuego":                                        # bola de fuego redonda, para golpes
        m = _mat_fuego(f0, n, e.get("brillo", 1.0), e.get("humo", "#4a3036"), 0.75)
        L = []
        for i in range(e.get("n", 9)):
            d = Vector((r.gauss(0, 1), r.gauss(0, 0.6), r.gauss(0, 1))).normalized()
            L.append((r, pos + d * 0.1 * s, pos + d * r.uniform(0.25, 0.68) * s, s * r.uniform(0.28, 0.50)))
        _nubes(L, m, f0, n, 0.35, 0.8)
        _luz(pos, "#ffb050", 260 * s * s, f0, max(3, n // 2), 0.3 * s)
    elif t == "sol":                                          # luz de relleno pareja, para que la cámara no vea el lado en sombra
        d = bpy.data.lights.new("vfx_sol", "SUN")
        d.energy, d.color, d.use_shadow = e.get("energia", 1.6), B.hexcol(e.get("color", "#fff4e4"))[:3], False
        ob = bpy.data.objects.new("vfx_sol", d)
        bpy.context.scene.collection.objects.link(ob)
        ob.rotation_euler = (-Vector(e["desde"])).to_track_quat("-Z", "Y").to_euler()
    elif t == "humito":                                       # columnita de humo que sale de algo quemado
        m = _mat("humito", "#4b4650", 0.7, 0.75)
        for k in range(e.get("n", 7)):
            a = f0 + k * max(1, n // 10)
            _nubes([(r, pos, pos + Vector((r.uniform(-0.5, 0.5), r.uniform(-0.5, 0.5), r.uniform(2.4, 3.8) * s)), s * r.uniform(0.28, 0.5))], m, a, n * 2 // 3, 1.0, 0.95)
    elif t == "llamas":                                       # fuego de dibujito que sigue prendido: cambia de forma cada 3 cuadros
        w, picos = e.get("ancho", s), e.get("n", 9)
        ms = [_mat("llama%d" % i, c, k, a) for i, (c, k, a) in enumerate((("#e8320c", 1.25, 0.92), ("#ff8a1e", 1.6, 1.0), ("#ffdc5a", 2.0, 1.0)))]
        alt = [r.uniform(0.55, 1.0) for _ in range(picos)]
        for c, f in enumerate(range(f0, f0 + n, 3)):
            p = _pivote(pos)
            g = min(1.0, 0.35 + c * 0.22)                              # crece al prenderse
            for j, (kw, kh) in enumerate(((1.0, 1.0), (0.80, 0.66), (0.56, 0.36))):
                V = [Vector((-w * kw / 2, -0.12 * s, 0.25 * j))]
                for k in range(picos):
                    u = (k + 0.5) / picos
                    env = 0.35 + 0.65 * math.sin(math.pi * u)
                    h = s * kh * env * alt[k] * r.uniform(0.75, 1.2) * g
                    x, dx = (u - 0.5) * w * kw, w * kw / picos
                    vaiven = 0.35 * dx * math.sin(c * 1.3 + k)
                    V += [Vector((x - 0.36 * dx, 0.42 * h, 0.25 * j)), Vector((x + vaiven, h, 0.25 * j)), Vector((x + 0.26 * dx, 0.50 * h, 0.25 * j)), Vector((x + 0.5 * dx, 0.24 * h, 0.25 * j))]
                V.append(Vector((w * kw / 2, -0.12 * s, 0.25 * j)))
                ob = _ob(V, [tuple(range(len(V)))], [ms[j]], padre=p)
                ob.visible_shadow = False
                B._key_life(ob, f, min(f + 2, f0 + n))
        hm = _mat("humo_negro", "#1b1418", 0.55, 0.62)                      # columna de humo
        for k in range(e.get("humo", 0)):
            per = 40
            for a in range(f0 + k * per // 5 - per, f0 + n, per):
                if a >= f0 - 20:
                    _nubes([(r, pos + Vector((0, -1.5, s * 0.5)), pos + Vector((r.uniform(-0.3, 0.6) * s, -3, s * r.uniform(1.5, 2.2))), s * r.uniform(0.20, 0.34))], hm, a, per, 1.0, 0.6)
        if e.get("luz", True):
            _luz(pos + Vector((0, 0.8 * s, 0.5 * s)), "#ff7a2a", 45 * s * s, f0, n * 40, 0.4 * s)
    elif t == "brasas":                                       # chispitas de fuego que suben flotando
        m = _mat("brasa", "#ff9a3a", 4.0)
        for _ in range(e.get("n", 40)):
            bpy.ops.mesh.primitive_cube_add(size=1)
            ob = bpy.context.object
            ob.data.materials.append(m)
            ob.visible_shadow = False
            w = r.uniform(0.05, 0.13)
            ob.scale = (w, w, w)
            q, v, fa = pos + Vector((r.uniform(-1, 1) * s, r.uniform(-1, 1) * s * 0.7, 0)), r.uniform(2.5, 6), r.uniform(0, 14)
            for f in range(f0, f0 + n + 1, 2):
                x = (f - f0) / 24
                ob.location = q + Vector((math.sin(x * 2 + fa) * 0.8, 0, (fa + v * x) % 14))
                ob.keyframe_insert("location", frame=f)
            B._key_life(ob, f0, f0 + n)
    elif t == "letrero":                                      # el año en números gigantes de luz; puntos = [(cuadro, x, y, z, escala), ...]
        import sets_school
        piv = bpy.data.objects.new("letrero", None)
        bpy.context.scene.collection.objects.link(piv)
        for off, sz, c, em, ex in ((0.0, 1.0, "#ffd23f", 2.6, 0.16), (-0.25, 1.0, "#b45309", 0.7, 0.30)):
            ob = sets_school.text(e["texto"], (0, off * s * 0.3, 0), s, c, extrude=ex * s * 0.5, emit=em)
            ob.parent = piv
            ob.visible_shadow = False
            B._key_life(ob, f0, f0 + n)
        for f, x, y, z, k in e["puntos"]:
            piv.location, piv.scale = (x, y, z), (k, k, k)
            piv.keyframe_insert("location", frame=f0 + f)
            piv.keyframe_insert("scale", frame=f0 + f)
    elif t == "luz":
        _luz(pos, e.get("color", "#ffffff"), e.get("energia", 800), f0, n, e.get("radio", 0.6))
    elif t == "piedras":                                      # el piso salta en pedazos, con peso
        gs, tierra = B.mat("trozo", "#3f9a3c", 0.8), B.mat("trozo_t", "#5b4433", 0.95)
        v0, G = e.get("fuerza", 9.0), 26.0
        for _ in range(e.get("n", 16)):
            w = s * r.uniform(0.12, 0.42)
            bpy.ops.mesh.primitive_cube_add(size=1)
            ob = bpy.context.object
            for v in ob.data.vertices:
                v.co = Vector([c * r.uniform(0.6, 1.15) for c in v.co])
            ob.data.materials.append(gs)
            ob.data.materials.append(tierra)
            for f in ob.data.polygons:
                f.material_index = 0 if f.normal.z > 0.7 else 1
            a, q = r.uniform(0, 6.283), r.uniform(0.2, 0.9) * s
            vel = Vector((math.cos(a) * v0 * r.uniform(0.25, 0.8), math.sin(a) * v0 * r.uniform(0.25, 0.8), v0 * r.uniform(0.8, 1.7)))
            p0, gi = pos + Vector((math.cos(a) * q, math.sin(a) * q, 0.1)), [r.uniform(-9, 9) for _ in range(3)]
            ob.scale = (w * 1.3, w, w * 0.8)
            for f in range(f0, f0 + n + 1):
                x = (f - f0) / 24 * e.get("vel", 1.0)
                q = p0 + vel * x + Vector((0, 0, -G * x * x / 2))
                q.z = max(q.z, w * 0.3 if e.get("piso", True) else -99)
                ob.location, ob.rotation_euler = q, [k * min(x, 2 * vel.z / G) for k in gi]
                ob.keyframe_insert("location", frame=f)
                ob.keyframe_insert("rotation_euler", frame=f)
            B._key_life(ob, f0, f0 + n)
    elif t == "crater":                                       # placas del piso levantadas en redondo y grietas
        V, F = [], []
        for i in range(13):
            a, i0, N = 6.283 * i / 13 + r.uniform(-.15, .15), len(V), 6
            Lg = s * r.uniform(1.2, 2.1)
            for k in range(N + 1):
                q, w = 0.25 * s + Lg * k / N, 0.085 * s * (1 - k / N)
                b = a + r.uniform(-0.09, 0.09)
                V += [Vector((math.cos(b) * q - math.sin(b) * w, math.sin(b) * q + math.cos(b) * w, 0.03)), Vector((math.cos(b) * q + math.sin(b) * w, math.sin(b) * q - math.cos(b) * w, 0.03))]
            F += [(i0 + 2 * k, i0 + 2 * k + 1, i0 + 2 * k + 3, i0 + 2 * k + 2) for k in range(N)]
        i0 = len(V)
        V += [Vector((math.cos(6.283 * i / 18) * s * r.uniform(0.55, 0.75), math.sin(6.283 * i / 18) * s * r.uniform(0.55, 0.75), 0.025)) for i in range(18)]
        F.append(tuple(range(i0, i0 + 18)))
        ob = _ob(V, F, [B.mat("grieta", "#1c241b", 1.0)])
        ob.location = pos
        _crece(ob, f0, n, 0.5, 1.0) if n < 6 else (_crece(ob, f0, 5, 0.4, 1.0), B._key_life(ob, f0, f0 + n))
        gs, tierra = B.mat("trozo", "#4db648", 0.8), B.mat("trozo_t", "#5b4433", 0.95)
        for i in range(14):
            a, w = 6.283 * i / 14 + r.uniform(-.1, .1), s * r.uniform(0.28, 0.42)
            bpy.ops.mesh.primitive_cube_add(size=1)
            ob = bpy.context.object
            ob.data.materials.append(gs)
            ob.data.materials.append(tierra)
            for f in ob.data.polygons:
                f.material_index = 0 if f.normal.z > 0.7 else 1
            ob.scale = (w, w * 1.25, w * 0.35)
            q = s * r.uniform(0.75, 0.95)
            inc = r.uniform(0.5, 0.95)
            for f, k in ((f0, 0.0), (f0 + 2, 1.15), (f0 + 4, 1.0)):
                ob.location = pos + Vector((math.cos(a) * q, math.sin(a) * q, -0.15 * s + 0.27 * s * k))
                ob.rotation_euler = (0, -inc * k, a)
                ob.keyframe_insert("location", frame=f)
                ob.keyframe_insert("rotation_euler", frame=f)
            B._key_life(ob, f0, f0 + n)
    elif t == "corona":                                       # salpicadura de aire que se abre desde el piso
        for k in range(2):
            V, F = _corona(r, 34, 0.55 - 0.2 * k, 1.25)
            ob = _ob(V, F, [_fade(e.get("color", "#ffffff"), 1.0, f0 + k, n, 0.55, 0.2)])
            ob.location = pos
            _crece(ob, f0 + k, n, 0.25 * s, s * (1.0 + 0.3 * k), 4)
    elif t == "aura":                                         # llamas alrededor de un personaje: puntos = [[x, y, z], ...] uno por cuadro
        c1, c2 = e.get("color", "#5ad1ff"), e.get("color2", "#eaffff")
        P = e["puntos"]
        for k in range(0, len(P), 2):
            for j, (g, c, al) in enumerate(((1.0, c1, 0.75), (0.80, c2, 0.70))):    # llama plana detrás del cuerpo
                V, M_ = [], 44
                for i in range(M_):
                    a = 6.283 * i / M_
                    x, z = math.sin(a), -math.cos(a)                  # empieza abajo
                    pico = (r.uniform(1.0, 1.55) if i % 2 else r.uniform(0.80, 0.95)) if z > -0.55 else 1.0
                    V.append(Vector((x * 2.0 * g * (pico ** 0.6) * (1 - 0.25 * max(0, z)), (z * 3.1 + 0.35) * g * (pico if z > 0 else 1.0), 0.05 * j - 1.7)))
                p = _pivote(Vector(P[k]) + Vector((0, 0, 3.0)))
                ob = _ob(V, [tuple(range(M_))], [_mat("aura" + c, c, 1.7, al)], padre=p)
                ob.scale = (s,) * 3
                B._key_life(ob, f0 + k, f0 + k + 1)
    elif t == "carga":                                        # luz rosa que se junta antes de la explosión
        p = _pivote(pos + Vector((0, 0, 0.55 * s)))
        ros, bl = _mat("rosa", "#ff4fae", 2.4), _mat("blanco", "#ffffff", 3.0)
        for f in range(f0, f0 + n):
            u = (f - f0) / n
            for k, (m, g) in enumerate(((ros, 1.0), (bl, 0.72))):
                w, h = s * g * (0.22 + 0.10 * math.sin(f * 2.1) + 0.12 * u), s * g * (0.75 + 0.35 * math.sin(f * 1.7))
                ob = _ob([(w * math.cos(a * 0.262), h * math.sin(a * 0.262), 0.02 * k * s) for a in range(24)], [tuple(range(24))], [m], padre=p)
                B._key_life(ob, f, f)
            if f % 2 == 0:
                V, F = _estrella(r, 9, 0.35, 0.55)
                ob = _ob(V, F, [_mat("rosa_t", "#ff5cb8", 1.4, 0.85)])
                ob.location, ob.scale = pos + Vector((0, 0, 0.06)), (s * r.uniform(0.6, 1.0),) * 3
                B._key_life(ob, f, f + 1)
        for k in range(4):                                    # aros que suben
            V, F = [], []
            for i in range(49):
                a = 6.283 * i / 48
                V += [Vector((math.cos(a), math.sin(a), 0)), Vector((math.cos(a), math.sin(a), 0.16))]
            ob = _ob(V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(48)], [_mat("aro", "#ff3158", 1.8)])
            a, b = f0 + k * max(1, n // 6), f0 + n
            for f, z, q in ((a, 0.05, 0.25), (b, 1.25 - 0.28 * k, 0.55)):
                ob.location, ob.scale = pos + Vector((0, 0, z * s)), (q * s, q * s, 0.5 * s)
                ob.keyframe_insert("location", frame=f)
                ob.keyframe_insert("scale", frame=f)
            B._key_life(ob, a, b)
        _luz(pos + Vector((0, 0, 0.5 * s)), "#ff4fae", 500 * s * s, f0, n * 2, 0.3 * s)
    elif t == "cinta":                                        # estela del puño: puntos por cuadro
        P, w = [Vector(q) for q in e["puntos"]], e.get("ancho", 0.5)
        for f in range(1, len(P) + 3):
            Q = P[max(0, f - 5):min(f + 1, len(P))]
            if len(Q) < 2 or sum((b - a).length for a, b in zip(Q, Q[1:])) < 0.8:
                continue
            for eje in (Vector((0, 0, 1)), Vector((0, 1, 0))):
                V = []
                for i, q in enumerate(Q):
                    h = w * ((i + 0.15) / len(Q)) ** 0.8
                    V += [q + eje * h * r.uniform(0.8, 1.1), q - eje * h * r.uniform(0.8, 1.1)]
                ob = _ob(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(Q) - 1)], [_mat("cinta" + e.get("color", "#ffffff"), e.get("color", "#ffffff"), 1.6, 0.55)])
                B._key_life(ob, f0 + f, f0 + f)
