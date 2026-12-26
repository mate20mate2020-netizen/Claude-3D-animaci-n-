"""Efectos de pelea estilo anime: esfera de energía, rayo, chispas, humo en remolino, onda en el piso, líneas de velocidad, kunái.
Los llama sets.build_effects con kind="vfx". Todo se hace por código."""
import colorsys
import math
import random

import bpy
from mathutils import Vector

import sets as B

_M = {}


ARCOIRIS = ("#ff2d55", "#ff9500", "#ffe600", "#34e36a", "#22d3ff", "#3b6bff", "#c44dff")
COLOR_SOLO = {"diez": ("#74c0fc", "#ffffff", "#ffd25a"), "siete": ("#e5162a", "#19b45a", "#ffd23f"), "pueblo": ("#ffe07a", "#ffffff", "#ffb3c7")}


def _cubo():
    """Cubo de 1 sin pasar por bpy.ops (que recalcula toda la escena cada vez)."""
    v = [(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]
    me = bpy.data.meshes.new("cubo")
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.update()
    ob = bpy.data.objects.new("cubo", me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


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


def _mat_aura(nombre, semilla, colores, frente, f0, n, arcoiris=False):
    """Energía que fluye hacia arriba, dibujada con ruido animado sobre un plano de x en [-1, 1], y en [0, 1]."""
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    m.use_backface_culling = False
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()

    def M(op, *v):
        q = N.new("ShaderNodeMath")
        q.operation = op
        for i, x in enumerate(v):
            if isinstance(x, (int, float)):
                q.inputs[i].default_value = x
            else:
                L.new(x, q.inputs[i])
        return q.outputs[0]

    def R(x, a, b):                                           # rampa suave 0..1
        q = N.new("ShaderNodeMapRange")
        q.interpolation_type = "SMOOTHSTEP"
        q.inputs[1].default_value, q.inputs[2].default_value = a, b
        L.new(x, q.inputs[0])
        return q.outputs[0]

    def ruido(ex, ey, vel, z):
        c = N.new("ShaderNodeCombineXYZ")
        L.new(M("MULTIPLY", x, ex), c.inputs[0])
        L.new(M("SUBTRACT", M("MULTIPLY", y, ey), M("MULTIPLY", t, vel)), c.inputs[1])
        c.inputs[2].default_value = z + semilla
        q = N.new("ShaderNodeTexNoise")
        q.inputs["Scale"].default_value, q.inputs["Detail"].default_value = 1.0, 1.0
        L.new(c.outputs[0], q.inputs["Vector"])
        return M("SUBTRACT", q.outputs[0], 0.5)

    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(N.new("ShaderNodeTexCoord").outputs["Object"], sep.inputs[0])
    x, y = sep.outputs[0], sep.outputs[1]
    v = N.new("ShaderNodeValue")
    t = v.outputs[0]
    for f in (f0, f0 + n):
        t.default_value = (f - f0) / 24
        t.keyframe_insert("default_value", frame=f)
    ac = m.node_tree.animation_data.action
    try:
        curvas = ac.fcurves
    except AttributeError:
        curvas = ac.layers[0].strips[0].channelbags[0].fcurves
    for c in curvas:
        for k in c.keyframe_points:
            k.interpolation = "LINEAR"
    n1, n2, n3 = ruido(1.8, 1.5, 2.2, 0.0), ruido(5.0, 2.6, 4.2, 7.0), ruido(6.5, 0.9, 2.6, 15.0)
    x2 = M("ADD", x, M("MULTIPLY", M("ADD", M("MULTIPLY", n1, 0.62), M("MULTIPLY", n2, 0.30)), M("ADD", y, 0.18)))
    y2 = M("ADD", y, M("MULTIPLY", n3, M("ADD", 0.12, M("MULTIPLY", y, 0.95))))          # lenguas verticales
    y2 = M("MAXIMUM", y2, M("SUBTRACT", 1.0, M("POWER", M("MULTIPLY", M("MAXIMUM", M("SUBTRACT", M("ADD", 0.97, M("MULTIPLY", n1, 0.35)), y), 0.0001), 2.0), 2.0)))   # siempre termina en punta
    w = M("MULTIPLY", 0.80, M("POWER", M("MAXIMUM", M("SUBTRACT", 1.0, y2), 0.0001), 0.80))
    w = M("MULTIPLY", w, M("ADD", 0.62, M("MULTIPLY", R(y, 0.0, 0.22), 0.38)))
    I = M("ADD", M("SUBTRACT", 1.0, M("DIVIDE", M("ABSOLUTE", x2), w)), M("MULTIPLY", M("ADD", n2, n3), 0.55))
    cr = N.new("ShaderNodeValToRGB")
    cr.color_ramp.interpolation = "EASE"
    e = cr.color_ramp.elements
    for i, (pos, c) in enumerate(zip((0.02, 0.24, 0.52, 0.98), colores)):
        q = e[i] if i < 2 else e.new(pos)
        q.position, q.color = pos, B.hexcol(c)
    L.new(I, cr.inputs[0])
    al = M("MULTIPLY", R(I, 0.0, 0.07), M("ADD", 0.62, M("MULTIPLY", R(I, 0.10, 0.45), 0.30)))
    al = M("MULTIPLY", M("MULTIPLY", al, R(y, 0.0, 0.05)), M("SUBTRACT", 1.0, R(y, 0.86, 0.99)))
    if frente:                                                # capa de adelante: solo unas lenguas finitas sobre las piernas y los costados
        al = M("MULTIPLY", M("MULTIPLY", R(n2, 0.02, 0.16), R(I, 0.0, 0.10)), M("MULTIPLY", M("MULTIPLY", R(y, 0.04, 0.16), M("SUBTRACT", 1.0, R(y, 0.16, 0.36))), 0.42))
    em, tr, mx, out = (N.new("ShaderNode" + k) for k in ("Emission", "BsdfTransparent", "MixShader", "OutputMaterial"))
    if arcoiris:                                              # el color da la vuelta entera al arcoíris y corre hacia arriba; el centro queda blanco
        hs = N.new("ShaderNodeCombineColor")
        hs.mode = "HSV"
        L.new(M("FRACT", M("ADD", M("SUBTRACT", M("ADD", M("MULTIPLY", y, 1.15), M("MULTIPLY", x2, 0.42)), M("MULTIPLY", t, 0.85)), 20.0)), hs.inputs[0])
        L.new(M("SUBTRACT", 0.95, M("MULTIPLY", R(I, 0.10, 0.42) if arcoiris == "blanca" else R(I, 0.62, 1.05), 0.90 if arcoiris == "blanca" else 0.80)), hs.inputs[1])
        hs.inputs[2].default_value = 1.0
        L.new(hs.outputs[0], em.inputs[0])
    else:
        L.new(cr.outputs[0], em.inputs[0])
    L.new(M("ADD", 0.95, M("MULTIPLY", R(I, 0.3, 1.0), 0.45)), em.inputs[1])
    for a, b in ((al, mx.inputs[0]), (tr.outputs[0], mx.inputs[1]), (em.outputs[0], mx.inputs[2]), (mx.outputs[0], out.inputs[0])):
        L.new(a, b)
    return m


def _corona(r, N, alto, abre):
    """Pared en redondo con borde de llamas, para salpicaduras de aire y auras."""
    V, F = [], []
    for i in range(N + 1):
        a = 2 * math.pi * i / N
        h = alto * (r.uniform(0.7, 1.25) if i % 2 else r.uniform(0.25, 0.6))
        V += [Vector((math.cos(a), math.sin(a), 0)), Vector((math.cos(a) * abre, math.sin(a) * abre, h))]
    F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(N)]
    return V, F


def _bloques_casa(e, r, pos):
    """Paredes en paneles, ventanas prendidas y techo a dos aguas. cols = (pared, techo); w (en x), d (en y), h."""
    w, d, h = e.get("w", 9.0), e.get("d", 9.0), e.get("h", 9.0)
    pared, techo = e.get("cols", ("#f4c08a", "#a03c32"))
    P, Q, T, I, L = B.mat("rp" + pared, pared, 0.85), B.mat("rq" + pared, "#6e4a3a", 0.9), B.mat("rt" + techo, techo, 0.8), B.mat("ri", "#f1e4c4", 0.9), B.emit_mat("rv", "#ffc05a", 1.6)
    out, nx, ny, nz = [], max(3, round(w / 1.5)), max(3, round(d / 1.5)), max(3, round(h / 1.5))
    a, b, c = w / nx, d / ny, h / nz
    for k in range(nz):
        for eje, N, u, otro in ((0, nx, a, d), (1, ny, b, w)):
            for lado in (-1, 1):
                for i in range(N):
                    v = (i + 0.5) * u - N * u / 2
                    q = (v, lado * (otro / 2 - 0.2)) if eje == 0 else (lado * (otro / 2 - 0.2), v)
                    vent = i in (1, N - 2) and k % 3 == 1
                    m = L if vent else (Q if k == 0 else P)
                    out.append((pos + Vector((q[0], q[1], (k + 0.5) * c)), (u, 0.4, c) if eje == 0 else (0.4, u, c), m, 0.0))
    inc = math.atan2(h * 0.42, d / 2 + 0.6)
    L0 = math.hypot(h * 0.42, d / 2 + 0.6)
    for lado in (-1, 1):
        for i in range(nx):
            for j in range(3):
                g = (j + 0.5) / 3
                out.append((pos + Vector(((i + 0.5) * a - w / 2, lado * (d / 2 + 0.6) * (1 - g), h + h * 0.42 * g + 0.1)), (a * 1.02, L0 / 3 * 1.03, 0.4), T, -lado * inc))
    for i in range(ny):                                        # triángulos de los costados
        v = (i + 0.5) * b - d / 2
        z = h * 0.40 * (1 - abs(v) / (d / 2))
        for lado in (-1, 1):
            out.append((pos + Vector((lado * (w / 2 - 0.2), v, h + z / 2)), (0.4, b, max(0.3, z)), P, 0.0))
    if e.get("linda"):                                         # puerta y ventanas de verdad en el frente (+y)
        BL, PU, V = B.mat("rbl", "#f8fafc", 0.6), B.mat("rpu", "#6b3a22", 0.7), B.mat("rvi", "#4f8fdc", 0.25)
        out = [x for x in out if x[2] is not L] + [(q, t, P, i_) for q, t, m, i_ in out if m is L]
        y = d / 2 + 0.05
        for x, z, a_, b_, m in [(0, 3.2, 3.6, 6.4, BL), (0, 3.0, 2.8, 5.8, PU)] + [(sx * w * 0.32, 5.6, *t, m) for sx in (-1, 1) for t, m in (((3.6, 3.8), BL), ((2.9, 3.1), V))]:
            out.append((pos + Vector((x, y + (0.12 if m in (PU, V) else 0), z)), (a_, 0.3, b_), m, 0.0))
    for _ in range(16):                                        # muebles y vigas: lo de adentro
        out.append((pos + Vector((r.uniform(-0.35, 0.35) * w, r.uniform(-0.35, 0.35) * d, r.uniform(0.5, h * 0.8))), (r.uniform(0.4, 2.6), r.uniform(0.4, 1.2), r.uniform(0.3, 1.0)), I, 0.0))
    return out


def _bloques_montana(e, r, pos):
    """Montaña de bloques mirando hacia -x: ancho w (en y), alto h."""
    w, h, g = e.get("w", 60.0), e.get("h", 38.0), 4.2
    ms = [B.mat("mo%d" % i, c, 0.95) for i, c in enumerate(e.get("cols", ("#6d5560", "#59444f", "#7d6268", "#4b3a47")))]
    nieve, out, N = B.mat("mo_n", "#e8dfee", 0.8), [], int(w / g / 2) + 1
    for capa in range(4):
        for i in range(-N, N + 1):
            y = i * g + (capa % 2) * 1.3
            alto = h * max(0.0, math.exp(-((y / (w * 0.27)) ** 2)) - 0.05) * (0.72 + 0.10 * capa) + 2.2 * math.sin(i * 2.7 + capa)
            for k in range(max(0, int(alto / g) + 1)):
                m = nieve if (k + 1) * g > h * 0.74 else r.choice(ms)
                out.append((pos + Vector((capa * g + r.uniform(-0.6, 0.6), y + r.uniform(-0.3, 0.3), (k + 0.5) * g + r.uniform(-0.3, 0.3))), tuple(g * r.uniform(1.0, 1.22) for _ in range(3)), m, 0.0))
    return out


def _rompe(e, r, pos, f0, n):
    G, golpes, base = e.get("g", 30.0), e.get("golpes", ()), {}
    for q, tam, m, inc in (_bloques_montana if e.get("forma") == "montana" else _bloques_casa)(e, r, pos):
        if m.name not in base:
            bpy.ops.mesh.primitive_cube_add(size=1)
            me = bpy.context.object.data
            bpy.data.objects.remove(bpy.context.object)
            me.materials.append(m)
            base[m.name] = me
        ob = bpy.data.objects.new("rompe", base[m.name])
        bpy.context.scene.collection.objects.link(ob)
        ob.location, ob.scale, ob.rotation_euler = q, tam, (inc, 0, 0)
        B._key_life(ob, f0, f0 + n)
        for (fg, c, R, F, emp) in golpes:
            dist = (q - Vector(c)).length
            if dist > R:
                continue
            fg = f0 + fg + int(dist / R * e.get("demora", 3))               # la rotura se propaga desde el golpe
            u = 1 - 0.65 * dist / R
            dire = (q - Vector(c)).normalized() + Vector((r.uniform(-0.4, 0.4), r.uniform(-0.4, 0.4), r.uniform(0.1, 0.8)))
            v = dire * F * u * r.uniform(0.5, 1.15) + Vector(emp) * u * r.uniform(0.3, 1.1)
            gi, piso = [r.uniform(-8, 8) for _ in range(3)], min(tam) * 0.5
            p, quieto = q.copy(), False
            ob.keyframe_insert("location", frame=fg)
            ob.keyframe_insert("rotation_euler", frame=fg)
            rot = Vector((inc, 0, 0))
            for f in range(fg + 1, f0 + n + 1):
                if quieto:
                    break
                v.z -= G / 24
                p = p + v / 24
                rot = rot + Vector(gi) / 24
                if p.z < piso and v.z < 0:
                    p.z = piso
                    v = Vector((v.x * 0.45, v.y * 0.45, -v.z * 0.28))
                    gi = [k * 0.4 for k in gi]
                    quieto = v.length < 1.5
                if (f - fg) % 2 == 0 or quieto or f - fg < 3:
                    ob.location, ob.rotation_euler = p, rot
                    ob.keyframe_insert("location", frame=f)
                    ob.keyframe_insert("rotation_euler", frame=f)
            break


def add(e, f0):
    if e.get("camino"):                                       # el efecto entero viaja con el personaje: camino = [(x, y, z), ...] uno por cuadro
        antes = set(bpy.data.objects)
        _add(dict(e, pos=(0, 0, 0)), f0)
        guia = bpy.data.objects.new("vfx_guia", None)
        bpy.context.scene.collection.objects.link(guia)
        for i, q in enumerate(e["camino"]):
            guia.location = q
            guia.keyframe_insert("location", frame=f0 + i)
        for ob in set(bpy.data.objects) - antes - {guia}:
            if ob.parent is None:
                ob.parent = guia
        return
    _add(e, f0)


def _add(e, f0):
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
    elif t == "derrumbe":                                     # casa real que se rompe (simulada antes con herramientas/simula_casa.py)
        import realista
        realista.derrumbe(e["archivo"], pos, e.get("yaw", 0.0), *e.get("cols", ("#f4c08a", "#a03c32")), hollin=e.get("hollin", 0.35), f0=f0 + e.get("corre", 0), fijo=e.get("fijo"), espejo=e.get("espejo", False))
    elif t == "polvo_real":
        import realista
        realista.polvo(e, r, pos, f0, n, _pivote, B._key_life)
    elif t == "llamas" and not e.get("dibujo"):
        import realista
        realista.fuego(e, r, pos, f0, n, _pivote, B._key_life)
    elif t == "llamas":                                       # fuego de dibujito que sigue prendido: cambia de forma cada 3 cuadros
        w, picos = e.get("ancho", s), e.get("n", 9)
        ms = [_mat("llama%d" % i, c, k, a) for i, (c, k, a) in enumerate((("#e8320c", 1.25, 0.92), ("#ff8a1e", 1.6, 1.0), ("#ffdc5a", 2.0, 1.0)))]
        alt = [r.uniform(0.55, 1.0) for _ in range(picos)]
        for c, f in enumerate(range(f0, f0 + n, 3)):
            p = _pivote(pos)
            g = 1.0 if e.get("ya") else min(1.0, 0.35 + c * 0.22)                              # crece al prenderse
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
            ob = _cubo()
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
        c1, c2 = e.get("cols", ("#3f9a3c", "#5b4433"))
        gs, tierra = B.mat("trozo" + c1, c1, 0.8), B.mat("trozo_t" + c2, c2, 0.95)
        if c1 in ("#c98a78", "#f0a9b4", "#8a6a58", "#dba768"):               # ladrillo, piso y madera con foto de verdad
            import realista
            gs = realista.pbr("dark_wooden_planks", None, 0.8, brillo=2.2) if c1 == "#dba768" else realista.pbr("concrete_debris" if c1 != "#f0a9b4" else "painted_brick", c1, 1.6)
            tierra = gs if c1 == "#dba768" else realista.pbr("red_brick_03", None, 0.7, brillo=1.4)
        v0, G = e.get("fuerza", 9.0), 26.0
        for _ in range(e.get("n", 16)):
            w = s * r.uniform(0.12, 0.42)
            ob = _cubo()
            for v in ob.data.vertices:
                v.co = Vector([c * r.uniform(0.6, 1.15) for c in v.co])
            ob.data.materials.append(gs)
            ob.data.materials.append(tierra)
            for f in ob.data.polygons:
                f.material_index = 0 if f.normal.z > 0.7 else 1
            a, q = r.uniform(0, 6.283), r.uniform(0.2, 0.9) * s
            vel = Vector((math.cos(a) * v0 * r.uniform(0.25, 0.8), math.sin(a) * v0 * r.uniform(0.25, 0.8), v0 * r.uniform(0.8, 1.7))) + Vector(e.get("empuje", (0, 0, 0))) * r.uniform(0.3, 1.0)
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
    elif t == "rompe":                                        # casa o montaña de bloques que se hace pedazos: golpes = [(cuadro, (x, y, z), radio, fuerza, (empuje)), ...]
        _rompe(e, r, pos, f0, n)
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
        e = dict({"cols": ("#c98a78", "#5b4038")}, **e)
        gs, tierra = (B.mat("trozo" + e["cols"][0], e["cols"][0], 0.8), B.mat("trozo_t" + e["cols"][1], e["cols"][1], 0.95)) if e.get("cols") else (B.mat("trozo", "#4db648", 0.8), B.mat("trozo_t", "#5b4433", 0.95))
        for i in range(14):
            a, w = 6.283 * i / 14 + r.uniform(-.1, .1), s * r.uniform(0.28, 0.42)
            ob = _cubo()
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
    elif t == "aura_viva":                                    # aura grande: energía que fluye, luz sobre el cuerpo, rayos, chispas y piedritas que levitan
        cols = e.get("colores", ("#0a3cff", "#1f9bff", "#7fe4ff", "#f2feff"))
        previa = e.get("previa", 0)                                # cuadros de "junta fuerza" antes del estallido
        g0 = f0 + previa
        for frente in (0, 1):
            V, F = [(-1, 0, 0), (1, 0, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)]
            p = _pivote(pos + Vector((0, 0, 3.0 * s)))
            ob = _ob(V, F, [_mat_aura("aura_viva%d" % frente, 3.0 + 20 * frente + e.get("seed", 0), (cols[0], cols[1], cols[1], cols[2]) if frente else cols, frente, f0, n, e.get("arcoiris", False))], padre=p)
            ob.location = (0, -3.5 * s, (2.0 if frente else -1.9) * s)
            claves = [(g0, 1.30, 0.80), (g0 + 1, 1.25, 1.40), (g0 + 3, 1.12, 1.30), (g0 + 8, 1.0, 1.0)]
            claves = ([(f0, 0.45, 0.05), (g0 - 1, 0.70, 0.42)] if previa else []) + claves + [(f, 1 + 0.03 * math.sin(f), 1 + 0.05 * math.sin(f * 1.7)) for f in range(g0 + 11, f0 + n + 1, 3)]
            for f, a, h in claves:
                ob.scale = (6.2 * s * a, 11.0 * s * h, 1)
                ob.keyframe_insert("scale", frame=f)
            B._key_life(ob, f0, f0 + n)
        for dx, dy, dz, k in ((-4.2, 2.2, 4.6, 1.0), (4.2, 2.2, 4.6, 1.0), (0, -3.6, 0.7, 0.55)):      # la luz del aura le pinta los bordes
            d = bpy.data.lights.new("aura_luz", "POINT")
            d.color, d.shadow_soft_size = B.hexcol(e.get("color_luz", "#2f9dff"))[:3], 0.8 * s
            ob = bpy.data.objects.new("aura_luz", d)
            bpy.context.scene.collection.objects.link(ob)
            ob.location = pos + Vector((dx, dy * e.get("atras", 1), dz)) * s
            for f in range(f0 - 1, f0 + n + 1):
                u = 0 if f < f0 else 0.12 * (f - f0 + 1) / max(1, previa) if f < g0 else (1.9 if f < g0 + 3 else 1.0 + 0.18 * math.sin(f * 2.3))
                d.energy = e.get("luz", 1500) * k * u * s * s
                d.keyframe_insert("energy", frame=f)
                if e.get("arcoiris"):
                    d.color = colorsys.hsv_to_rgb((f / 24 * 0.85 + 0.33 * (dx > 0) + 0.6 * (dx == 0)) % 1, 0.75, 1)
                    d.keyframe_insert("color", frame=f)
        c_ray = e.get("rayo", "#9fe8ff")
        ray, bl = _mat("aura_rayo" + c_ray, c_ray, 3.2), _mat("aura_rayo_b", "#ffffff", 4.0)
        IRIS = [_mat("iris" + c, c, 2.6) for c in ARCOIRIS] if e.get("arcoiris") else []
        for f in range(g0, f0 + n, 2):                               # rayitos que saltan por el cuerpo
            for _ in range(3 if f < g0 + 6 else r.choice((1, 2, 2))):
                p = _pivote(pos + Vector((0, 0, 3.0 * s)))
                lado = r.choice((-1, 1))
                q, V, dire = Vector((lado * r.uniform(1.6, 3.3), r.uniform(-2.6, 2.2), 0)), [], Vector((lado * r.uniform(0.1, 0.8), r.choice((-1, 1)), 0)).normalized()
                P = [q]
                for _k in range(r.randrange(4, 7)):
                    q = q + dire * r.uniform(0.35, 0.75) + Vector((r.uniform(-0.45, 0.45), r.uniform(-0.2, 0.2), 0))
                    P.append(q)
                for m, g, dz in ((ray, 0.085, 0.0), (bl, 0.035, 0.03)):
                    V = []
                    for i, a in enumerate(P):
                        d = (P[min(i + 1, len(P) - 1)] - P[max(0, i - 1)]).normalized()
                        w = g * (1 - 0.85 * i / (len(P) - 1))
                        V += [a + Vector((-d.y * w, d.x * w, dz)), a + Vector((d.y * w, -d.x * w, dz))]
                    ob = _ob([v * s + Vector((0, 0, 1.6 * s)) for v in V], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P) - 1)], [m], padre=p)
                    B._key_life(ob, f, min(f + 1, f0 + n))
        for _ in range(e.get("n", 34)):                              # chispas alargadas que suben
            a, R0, fa, vel = r.uniform(0, 6.283), s * r.uniform(1.8, 5.0), r.uniform(0, 1), r.uniform(9, 17)
            ob = _cubo()
            ob.data.materials.append(r.choice(IRIS or (ray, ray, bl)))
            ob.visible_shadow = False
            w = s * r.uniform(0.025, 0.055)
            ob.scale = (w, w, w * r.uniform(5, 12))
            alto = 10.0 * s
            for f in range(g0, f0 + n + 1):
                u = (fa + vel * (f - g0) / 24 / alto) % 1.0
                ob.location = pos + Vector((math.cos(a) * R0 * (1 - 0.35 * u), math.sin(a) * R0 * (1 - 0.35 * u) + 0.6, u * alto))
                ob.keyframe_insert("location", frame=f)
            B._key_life(ob, g0, f0 + n)
        pie = _mat("aura_piedra", "#6a4a50", 0.35)
        for _ in range(16):                                          # piedritas que se despegan del piso y flotan
            a, R0 = r.uniform(0, 6.283), s * r.uniform(2.6, 6.0)
            me = _bola(r).copy()
            me.materials.clear()
            me.materials.append(pie)
            ob = bpy.data.objects.new("aura_piedra", me)
            bpy.context.scene.collection.objects.link(ob)
            w, h, g = s * r.uniform(0.08, 0.24), s * r.uniform(1.2, 5.5), r.uniform(1, 4)
            for f in range(g0 - 1, f0 + n + 1, 2):
                u = max(0, (f - g0) / 24)
                ob.location = pos + Vector((math.cos(a) * R0, math.sin(a) * R0, 0.05 + h * (1 - math.exp(-1.5 * u)) + 0.1 * math.sin(f * 0.3 + g)))
                ob.rotation_euler = (g * u, g * u * 0.7, a)
                ob.scale = (w, w * 0.8, w * 0.7)
                for c in ("location", "rotation_euler", "scale"):
                    ob.keyframe_insert(c, frame=f)
            B._key_life(ob, f0, f0 + n)
        for k, (R1, dur, w) in enumerate(((15, 13, 0.16), (9, 16, 0.10), (5.2, n, 0.05)) if e.get("piso", True) else ()):   # aros de luz en el piso
            V, F = [], []
            for i in range(65):
                a = 6.283 * i / 64
                V += [Vector((math.cos(a), math.sin(a), 0)), Vector((math.cos(a) * (1 - w), math.sin(a) * (1 - w), 0))]
            m = _fade(e.get("aros", ("#d8f6ff", "#4fbcff", "#3fa8ff"))[k], 2.2, g0, dur, 0.85, 0.15 if k < 2 else 0.95)
            ob = _ob(V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(64)], [m])
            ob.location = pos + Vector((0, 0, 0.07 + 0.02 * k))
            for i in range(0, min(dur, f0 + n - g0) + 1):
                u = 1 - (1 - min(1, i / min(dur, 13))) ** 3
                q = R1 * s * (0.12 + 0.88 * u) * (1 + (0.03 * math.sin(i * 1.3) if k == 2 else 0))
                ob.scale = (q, q, 1)
                ob.keyframe_insert("scale", frame=g0 + i)
            B._key_life(ob, g0, min(g0 + dur, f0 + n))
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
    elif t == "ojos":                                         # ojos que se encienden: camino = [(x, y, z), ...] centro de la cara por cuadro; mira hacia +y
        P = e.get("camino") or [tuple(pos)] * (n + 1)
        piv = bpy.data.objects.new("ojos", None)
        bpy.context.scene.collection.objects.link(piv)
        for i in range(n + 1):
            piv.location = Vector(P[min(i, len(P) - 1)])
            piv.keyframe_insert("location", frame=f0 + i)
        dx, w, h = e.get("sep", 0.205), 0.150, 0.128
        for lado in (-1, 1):
            for k, (g, m) in enumerate([(1.34 - 0.07 * j, _mat("iris" + c, c, 2.6)) for j, c in enumerate(ARCOIRIS[::-1][1:6])] + [(0.80, _mat("aura_rayo_b", "#ffffff", 4.0))]):
                V = []
                for i in range(28):                                  # medio almendrado con el borde de arriba inclinado (enojado)
                    a = 6.283 * i / 28
                    x, z = math.cos(a) * w * g, math.sin(a) * h * g
                    tope = 0.075 * g + 0.34 * x * lado
                    V.append((lado * dx + x, 0.004 * k, min(z, tope)))
                ob = _ob(V, [tuple(range(28))], [m], padre=piv)
                for f in range(f0, f0 + n + 1):
                    u = min(1, (f - f0 + 1) / 4)
                    ob.scale = (1, 1, 1)
                    ob.scale.z = u * (1 + 0.05 * math.sin(f * 1.9 + k))
                    ob.keyframe_insert("scale", frame=f)
                B._key_life(ob, f0, f0 + n)
            V = [(lado * dx + q * 1.9, 0.03, z) for q, z in ((-1, 0), (0, 0.022), (1, 0), (0, -0.022))]      # destello finito que cruza el ojo
            ob = _ob(V, [(0, 1, 2, 3)], [_mat("aura_rayo_b", "#ffffff", 4.0)], padre=piv)
            for f in range(f0, f0 + n + 1):
                u = (f - f0) / 10
                ob.scale = (max(0.02, 1.5 * math.sin(min(3.1, 3.14 * u))) if u < 1 else 0.02, 1, 1)
                ob.keyframe_insert("scale", frame=f)
            B._key_life(ob, f0, f0 + min(n, 10))
    elif t == "columna":                                      # columna de luz hasta el cielo con siete cintas de colores que suben girando
        H, dur = 46.0, n
        for k, (R0, c, a0) in enumerate(((0.55, "#ffffff", 0.95), (1.0, "#fff2b0", 0.42), (1.7, "#ff7ad9", 0.22), (2.5, "#5ad1ff", 0.07))):
            V = [(math.cos(6.283 * i / 28) * R0, math.sin(6.283 * i / 28) * R0, z) for z in (0, H) for i in range(28)]
            ob = _ob(V, [(i, (i + 1) % 28, 28 + (i + 1) % 28, 28 + i) for i in range(28)], [_fade(c, 2.4 if k == 0 else 1.6, f0, dur, a0, 0.45)])
            ob.location = pos
            for f in range(f0, f0 + dur + 1):
                u = (f - f0) / dur
                q = s * (0.25 + 1.5 * min(1, (f - f0) / 3)) * (1 - 0.72 * min(1, max(0, u - 0.12) / 0.88)) * (1 + 0.07 * math.sin(f * 2.3 + k))
                ob.scale = (q, q, 1)
                ob.keyframe_insert("scale", frame=f)
            B._key_life(ob, f0, f0 + dur)
        for k, c in enumerate(ARCOIRIS):
            V, N = [], 90
            for i in range(N + 1):
                a, z = 6.283 * k / 7 + i * 0.16, H * i / N
                R0 = 2.5 + 0.9 * math.sin(i * 0.11 + k)
                g = 0.32 * math.sin(math.pi * min(1, i / 8 + 0.05) / 2)
                V += [(math.cos(a) * R0, math.sin(a) * R0, z - g), (math.cos(a) * R0, math.sin(a) * R0, z + g)]
            ob = _ob(V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(N)], [_mat("iris" + c, c, 2.6)])
            ob.location = pos
            for f in range(f0, f0 + dur + 1):
                u = (f - f0) / dur
                q = s * (0.4 + 0.9 * min(1, (f - f0) / 4)) * (1 - 0.35 * u)
                ob.scale = (q, q, min(1, (f - f0 + 1) / 3) * max(0.01, 1 - max(0, u - 0.7) / 0.3))
                ob.rotation_euler = (0, 0, -0.33 * (f - f0))
                ob.keyframe_insert("scale", frame=f)
                ob.keyframe_insert("rotation_euler", frame=f)
            B._key_life(ob, f0, f0 + dur)
    elif t == "losas":                                        # el piso se quiebra en losas grandes que se despegan y quedan flotando, girando lento
        arr, tie = B.mat("losa", e.get("col", "#c79a86"), 0.9), B.mat("losa_t", "#8d6257", 0.95)
        for i in range(e.get("cuantas", 22)):
            a = r.uniform(0, 6.283)
            R0 = s * r.uniform(3.8, 14.0)
            if math.sin(a) * R0 > 4.5 * s and abs(math.cos(a) * R0) < 5 * s:       # que no tapen a la cámara
                a = -a
            w, h = s * r.uniform(0.5, 1.7) * (1 if R0 > 7 * s else 0.6), r.uniform(1.2, 9.5) * s
            m = r.randrange(4, 7)
            V = [(math.cos(6.283 * j / m + 0.3 * math.sin(j * 7 + i)) * w * q, math.sin(6.283 * j / m + 0.3 * math.sin(j * 7 + i)) * w * q, z) for q, z in ((1, 0), (0.62, -0.75 * w)) for j in range(m)]
            ob = _ob(V, [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(j, m + j, m + (j + 1) % m, (j + 1) % m) for j in range(m)], [arr, tie], [0, 1] + [1] * m)
            ob.visible_shadow = True
            t0, g, ej = f0 + int(R0 / s * 0.35), r.uniform(0.25, 0.8) * r.choice((-1, 1)), r.uniform(-1, 1)
            for f in range(f0, f0 + n + 1, 2):
                u = max(0, (f - t0) / 24)
                ob.location = pos + Vector((math.cos(a) * R0, math.sin(a) * R0, 0.02 + h * (1 - math.exp(-2.6 * u)) + (0.18 * math.sin(f * 0.13 + i) if u > 0 else 0)))
                ob.rotation_euler = (g * u * 0.8, g * ej * u, a + g * u)
                ob.keyframe_insert("location", frame=f)
                ob.keyframe_insert("rotation_euler", frame=f)
            B._key_life(ob, f0, f0 + n)
    elif t == "anillos":                                      # siete aros de luz, uno de cada color, que giran alrededor del personaje
        for k, c in enumerate(ARCOIRIS):
            V, F, R0, g = [], [], s * (2.7 + 0.28 * k), 0.075 * s
            for i in range(73):
                a = 6.283 * i / 72
                h = g * (0.35 + 0.65 * abs(math.sin(a / 2 * 3)))
                for q in ((-h, -h), (h, -h), (h, h), (-h, h)):
                    V.append((math.cos(a) * (R0 + q[0]), math.sin(a) * (R0 + q[0]), q[1]))
            F = [(4 * i + j, 4 * i + 4 + j, 4 * i + 4 + (j + 1) % 4, 4 * i + (j + 1) % 4) for i in range(72) for j in range(4)]
            ob = _ob(V, F, [_mat("iris" + c, c, 2.6)])
            incl, vel = 0.25 + 0.17 * k, (1 if k % 2 else -1) * (2.2 + 0.35 * k)
            for f in range(f0, f0 + n + 1):
                u = min(1, (f - f0 + 1) / 8)
                a = vel * (f - f0) / 24
                ob.location = pos + Vector((0, 0, 3.0 * s + 0.15 * math.sin(f * 0.3 + k)))
                ob.rotation_euler = (incl * math.cos(a), incl * math.sin(a), a)
                ob.scale = ((0.2 + 0.8 * u) * (1 + 0.02 * math.sin(f + k)),) * 3
                for c2 in ("location", "rotation_euler", "scale"):
                    ob.keyframe_insert(c2, frame=f)
            B._key_life(ob, f0, f0 + n)
    elif t == "alas":                                         # alas de energía arcoíris: siete plumas por lado, aletean
        for lado in (-1, 1):
            piv = bpy.data.objects.new("alas", None)
            bpy.context.scene.collection.objects.link(piv)
            piv.location = pos + Vector((lado * 0.5 * s, -0.9 * s, 3.4 * s))
            for f in range(f0, f0 + n + 1):
                u = min(1, (f - f0 + 1) / 7)
                piv.rotation_euler = (0, -lado * (0.10 + 0.20 * math.sin((f - f0) * 0.42)), lado * 0.30 * math.sin((f - f0) * 0.42 + 0.7))
                piv.scale = ((0.05 + 0.95 * (1 - (1 - u) ** 3)) * s,) * 3
                piv.keyframe_insert("rotation_euler", frame=f)
                piv.keyframe_insert("scale", frame=f)
            for k, c in enumerate(ARCOIRIS):
                a, L, w = math.radians(66 - 19 * k), 6.6 - 0.52 * k, 0.95
                for m, g, dy in ((_mat("iris" + c, c, 2.2), 1.0, 0.0), (_mat("aura_rayo_b", "#ffffff", 4.0), 0.22, 0.04)):
                    d, q = Vector((lado * math.cos(a), 0, math.sin(a))), Vector((-lado * math.sin(a), 0, math.cos(a)))
                    P = [(0.0, 0.10), (0.25, 0.75), (0.55, 1.0), (0.82, 0.62), (1.0, 0.0)]
                    V = [d * L * x + q * w * g * y * 0.5 + Vector((0, dy - 0.05 * k, -0.7 * x * x)) for x, y in P] + [d * L * x - q * w * g * y * 0.5 + Vector((0, dy - 0.05 * k, -0.7 * x * x)) for x, y in P]
                    ob = _ob(V, [(i, i + 1, i + 6, i + 5) for i in range(4)], [m], padre=piv)
                    B._key_life(ob, f0, f0 + n)
    elif t == "esencia":                                      # un meme se deshace en cubitos de sus colores y todo vuela en remolino hasta "hasta"
        import os
        import numpy as np
        d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "memes", "vid", e["meme"])
        if e["meme"] in COLOR_SOLO:
            A, W = None, 0.5
        else:
            im = bpy.data.images.load(os.path.join(d, "%04d.png" % (1 + e.get("cuadro", 0) % len(os.listdir(d)))), check_existing=False)
            W, H = im.size
            A = np.array(im.pixels[:], np.float32).reshape(H, W, 4)
            ys, xs = np.nonzero(A[..., 3] > 0.6)
        hasta, tarda, N = Vector(e["hasta"]), e.get("tarda", 26), e.get("n", 150)
        me0 = {}
        for i in range(N):
            if A is None:
                u, v, col = r.uniform(-0.25, 0.25), r.random(), r.choice(COLOR_SOLO[e["meme"]])
            else:
                k = r.randrange(len(xs))
                u, v = (xs[k] / W - 0.5) * W / H, ys[k] / H
                c = A[ys[k], xs[k], :3]
                col = "#%02x%02x%02x" % tuple(int(round(float(q) * 5) * 51) for q in c)          # pocos colores distintos
            if col not in me0:
                me = bpy.data.meshes.new("esencia")
                me.from_pydata([(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
                me.materials.append(_mat("esencia" + col, col, 1.5))
                me0[col] = me
            ob = bpy.data.objects.new("esencia", me0[col])
            bpy.context.scene.collection.objects.link(ob)
            ob.visible_shadow = False
            P = pos + Vector((-u * s, 0.15, v * s))                                       # la carta mira a +y: su izquierda es +x
            ini = f0 + int((1 - v) * n + r.uniform(0, 4))                                  # se deshace de arriba para abajo
            T, g, giro = int(tarda * r.uniform(0.8, 1.25)), s * r.uniform(0.009, 0.022), r.uniform(0, 6.28)
            R0, sube = r.uniform(0.6, 2.4), r.uniform(2.0, 6.5)
            for j in range(0, T + 1, 2):
                q = j / T
                w = q * q * (3 - 2 * q)
                a = giro + q * 9
                ob.location = P.lerp(hasta, w) + Vector((math.cos(a) * R0, math.sin(a) * R0 * 0.6, math.sin(a) * R0)) * math.sin(math.pi * q) + Vector((0, 0, sube * math.sin(math.pi * q)))
                ob.rotation_euler = (a, a * 1.3, 0)
                ob.scale = (g * (1.0 + 0.5 * math.sin(math.pi * q)) * (1 - 0.6 * q),) * 3
                for c in ("location", "rotation_euler", "scale"):
                    ob.keyframe_insert(c, frame=ini + j)
            B._key_life(ob, ini, ini + T)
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
