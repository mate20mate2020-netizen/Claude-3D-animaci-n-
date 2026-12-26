"""La Bestia de lava (diseño propio, hecha de rocas): unos 10 de alto a escala 1, mira a +y.
Uso en el plan: "turkeys": [{"id": "b", "style": "bestia:rugido", "scale": 2.4, ...}].
Poses con movimiento: idle camina rugido golpe comer rodillas llorar feliz."""
import math
import random

import bmesh
import bpy
from mathutils import Vector, noise

POSES = ("idle", "camina", "rugido", "golpe", "comer", "rodillas", "llorar", "feliz")


def _lava(nombre="lava", brillo=2.6, ancho=0.026):
    m = bpy.data.materials.get("bestia_" + nombre)
    if m:
        return m
    m = bpy.data.materials.new("bestia_" + nombre)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    N = nt.nodes.new
    tc, ns, mix, vo, ra, r2 = N("ShaderNodeTexCoord"), N("ShaderNodeTexNoise"), N("ShaderNodeVectorMath"), N("ShaderNodeTexVoronoi"), N("ShaderNodeValToRGB"), N("ShaderNodeValToRGB")
    ns.inputs["Scale"].default_value = 1.3
    mix.operation = "MULTIPLY_ADD"
    mix.inputs[1].default_value = (0.55, 0.55, 0.55)
    vo.feature, vo.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", 0.62
    L = nt.links.new
    L(tc.outputs["Object"], ns.inputs["Vector"])
    L(ns.outputs["Color"], mix.inputs[0])
    L(tc.outputs["Object"], mix.inputs[2])
    L(mix.outputs[0], vo.inputs["Vector"])
    e = ra.color_ramp.elements
    e[0].position, e[0].color = 0.0, (1.0, 0.62, 0.10, 1)
    e[1].position, e[1].color = ancho * 1.7, (0, 0, 0, 1)
    k = ra.color_ramp.elements.new(ancho)
    k.color = (0.95, 0.10, 0.01, 1)
    L(vo.outputs["Distance"], ra.inputs["Fac"])
    e = r2.color_ramp.elements
    e[0].position, e[0].color = 0.3, (0.012, 0.010, 0.016, 1)
    e[1].position, e[1].color = 0.75, (0.050, 0.038, 0.050, 1)
    L(ns.outputs["Fac"], r2.inputs["Fac"])
    L(r2.outputs["Color"], b.inputs["Base Color"])
    L(ra.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = brillo
    b.inputs["Roughness"].default_value = 0.85
    return m


def _roca(padre, size, loc, mat, seed, rot=(0, 0, 0), rug=0.16, cuad=0.55):
    """Roca facetada con forma de bloque redondeado (cuad: 0 esfera, 1 cubo)."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    off = Vector((seed * 7.3, seed * 3.1, seed * 1.7))
    for v in bm.verts:
        d = v.co.normalized()
        c = d / max(abs(d.x), abs(d.y), abs(d.z))
        p = d.lerp(c, cuad)
        p *= 1 + rug * noise.cell(d * 2.1 + off) + rug * 0.8 * noise.noise(d * 2.4 + off)
        v.co = Vector((p.x * size[0] / 2, p.y * size[1] / 2, p.z * size[2] / 2))
    me = bpy.data.meshes.new("bestia_roca")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new("bestia_roca", me)
    bpy.context.scene.collection.objects.link(o)
    o.parent, o.location = padre, loc
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


HUESOS = dict(cuerpo=(None, (0, 0, 4.0)), pecho=("cuerpo", (0, 0, 0.9)), cabeza=("pecho", (0, 1.15, 3.3)), boca=("cabeza", (0, 0.1, -0.25)))
for _s, _n in ((1, "R"), (-1, "L")):
    HUESOS["hombro" + _n] = ("pecho", (_s * 2.75, 0.2, 2.7))
    HUESOS["codo" + _n] = ("hombro" + _n, (_s * 0.45, 0, -2.2))
    HUESOS["cadera" + _n] = ("cuerpo", (_s * 1.25, 0, -0.2))
    HUESOS["rodilla" + _n] = ("cadera" + _n, (0, 0, -1.9))


def _pose(p, t):
    """Ángulos (grados) de cada hueso en el segundo t; "_z"/"_y" mueven el cuerpo entero."""
    s, c = math.sin, math.cos
    r = s(t * 2.2)
    q = dict(pecho=(-14 + 2 * r, 0, 0), cabeza=(12 - 2 * r, 0, 5 * s(t * 0.9)), boca=(-6, 0, 0),
             hombroR=(14 + 3 * r, -16, 0), hombroL=(14 + 3 * r, 16, 0), codoR=(28, 0, 0), codoL=(28, 0, 0),
             caderaR=(10, -6, 0), caderaL=(10, 6, 0), rodillaR=(-12, 0, 0), rodillaL=(-12, 0, 0), _z=0.05 * r, _y=0)
    if p == "camina":
        w = s(t * 4.2)
        q.update(caderaR=(10 + 26 * w, -6, 0), caderaL=(10 - 26 * w, 6, 0), rodillaR=(-16 - 20 * max(0, c(t * 4.2)), 0, 0), rodillaL=(-16 - 20 * max(0, -c(t * 4.2)), 0, 0),
                 hombroR=(14 - 24 * w, -16, 0), hombroL=(14 + 24 * w, 16, 0), pecho=(-16, 5 * w, 0), _z=-0.12 + 0.22 * abs(c(t * 4.2)))
    elif p == "rugido":
        v = s(t * 38) * 1.5
        q.update(pecho=(12 + v * 0.4, 0, 0), cabeza=(20 + v, 0, 8 * s(t * 3)), boca=(-46 + v, 0, 0), hombroR=(35, -78 + v, 0), hombroL=(35, 78 - v, 0), codoR=(75, 0, 0), codoL=(75, 0, 0))
    elif p == "golpe":                                              # sube los dos brazos y pega contra el piso (golpe en t = 0.55, cada 1.6 s)
        u = t % 1.6
        a = min(1, u / 0.42) if u < 0.42 else max(0, 1 - (u - 0.42) / 0.13) if u < 0.95 else 0
        g = 0 if u < 0.42 else min(1, (u - 0.42) / 0.13) if u < 0.95 else max(0, 1 - (u - 0.95) / 0.6)
        q.update(pecho=(-14 + 22 * a - 34 * g, 0, 0), cabeza=(12 + 6 * a + 26 * g, 0, 0), boca=(-14 - 26 * max(a, g), 0, 0),
                 hombroR=(14 + 146 * a + 58 * g, -14, 0), hombroL=(14 + 146 * a + 58 * g, 14, 0), codoR=(28 - 5 * g, 0, 0), codoL=(28 - 5 * g, 0, 0),
                 caderaR=(10 + 34 * g, -8, 0), caderaL=(10 + 34 * g, 8, 0), rodillaR=(-12 - 48 * g, 0, 0), rodillaL=(-12 - 48 * g, 0, 0), _z=-0.75 * g)
    elif p == "comer":                                              # agarra algo alto con las dos manos y abre la boca
        q.update(pecho=(-20 + 3 * r, 0, 0), cabeza=(26 + 5 * s(t * 5), 0, 0), boca=(-44 + 9 * s(t * 10), 0, 0), hombroR=(82, -20, 14), hombroL=(82, 20, -14), codoR=(26, 0, 22), codoL=(26, 0, -22))
    elif p in ("rodillas", "llorar"):
        j = s(t * 9) * (2.2 if p == "llorar" else 0.6)
        q.update(caderaR=(20, -12, 0), caderaL=(20, 12, 0), rodillaR=(-104, 0, 0), rodillaL=(-104, 0, 0), _z=-1.75, pecho=(-12 + j, 0, 0), cabeza=(-12 + j, 0, 0), boca=(-10, 0, 0),
                 hombroR=(10, -14, 0), hombroL=(10, 14, 0), codoR=(24, 0, 0), codoL=(24, 0, 0))
        if p == "llorar":
            q.update(cabeza=(6 + j, 0, 6 * s(t * 1.7)), boca=(-16 + 4 * s(t * 9), 0, 0), hombroR=(30, -8, 8), hombroL=(30, 8, -8), codoR=(48, 0, 26), codoL=(48, 0, -26))
    elif p == "feliz":
        h = abs(s(t * 5))
        q.update(pecho=(0, 6 * s(t * 5), 0), cabeza=(14, 8 * s(t * 5), 0), boca=(-26, 0, 0), hombroR=(20, -138 + 14 * s(t * 10), 0), hombroL=(20, 138 - 14 * s(t * 10), 0), codoR=(12, 0, 0), codoL=(12, 0, 0), _z=0.35 * h)
    return q


def build(k, opts):
    pose = next((o for o in opts if o in POSES), "idle")
    triste = pose in ("rodillas", "llorar")
    M, R = _lava(), random.Random(5)
    MC = _lava("cara", 2.2, 0.010)                                  # la cara casi sin grietas, para que se lean los ojos
    J = {}
    for n, (pa, loc) in HUESOS.items():
        e = bpy.data.objects.new("bestia_" + n, None)
        bpy.context.scene.collection.objects.link(e)
        e.parent, e.location = (J[pa] if pa else k.root), loc
        J[n] = e

    def roca(h, size, loc, rot=(0, 0, 0), **a):
        return _roca(J[h], size, loc, MC if h in ("cabeza", "boca") else M, R.random() * 9, rot, **a)

    def pieza(h, o):                                                # pieza de Kit colgada de un hueso
        o.parent = J[h]
        return o
    roca("cuerpo", (3.5, 2.5, 1.9), (0, 0, 0))
    roca("pecho", (5.0, 3.5, 3.5), (0, 0, 1.9), cuad=0.5)
    roca("pecho", (3.0, 1.2, 1.7), (0, 1.35, 1.0))                  # panza
    for i, (x, y, z, h, a) in enumerate(((0, -1.6, 3.5, 2.6, 30), (-1.3, -1.35, 3.3, 1.9, 24), (1.3, -1.35, 3.3, 1.9, 24), (0, -1.8, 1.9, 1.7, 55))):
        roca("pecho", (1.1, 1.1, h), (x, y, z), (a, x * 14, 0), cuad=0.1)       # púas de la espalda
    roca("cabeza", (2.5, 2.2, 1.75), (0, 0.45, 0.75), cuad=0.6, rug=0.10)
    roca("cabeza", (2.7, 0.8, 0.62), (0, 1.45, 1.32), (-14, 0, 0), cuad=0.6, rug=0.08)        # cejas
    pieza("cabeza", k.box((1.8, 1.5, 0.5), (0, 0.62, -0.12), "#ff4a05", emit=1.6, bevel=0.1))    # fuego de la garganta
    roca("boca", (2.3, 2.1, 0.75), (0, 0.6, -0.35), cuad=0.7, rug=0.08)
    for s, n in ((1, "R"), (-1, "L")):
        o = pieza("cabeza", k.box((0.86, 0.26, 0.56), (s * 0.64, 1.56, 0.84), "#ffd21f", rot=(0, s * (24 if triste else -20), 0), emit=1.6, bevel=0.1))
        pieza("cabeza", k.box((0.24, 0.12, 0.5), (s * 0.55, 1.72, 0.80), "#3a0d02", bevel=0.03))
        for j, (dx, dz, dy, r1, r2, L, a) in enumerate(((1.25, 1.55, 0, 0.44, 0.34, 1.0, 50), (1.95, 2.15, 0.05, 0.34, 0.2, 1.0, 22), (2.12, 2.95, 0.2, 0.2, 0.03, 1.0, -8))):
            pieza("cabeza", k.cyl(r1, L, (s * dx, 0.1 + dy, dz), "#2a1c1c" if j < 2 else "#5b3a34", rot=(0, s * a, 0), r2=r2, sides=9, rough=0.7))       # cuernos
        for x in (0.3, 0.72, 1.02):
            pieza("cabeza", k.cyl(0.15, 0.46, (s * x, 1.5 - 0.25 * (x > 1), -0.18), "#f3e3c0", rot=(180, 0, 0), r2=0.01, sides=6, rough=0.4))
            pieza("boca", k.cyl(0.17, 0.55, (s * (x - 0.08), 1.48 - 0.25 * (x > 1), 0.14), "#f3e3c0", r2=0.01, sides=6, rough=0.4))
        roca("hombro" + n, (2.2, 2.3, 2.1), (s * 0.35, 0, 0.1))
        roca("hombro" + n, (0.8, 0.8, 1.7), (s * 0.8, 0, 1.25), (0, s * 28, 0), cuad=0.1)
        roca("hombro" + n, (1.4, 1.4, 1.9), (s * 0.45, 0, -1.4))
        roca("codo" + n, (2.0, 2.0, 2.1), (s * 0.05, 0.1, -1.0))
        roca("codo" + n, (2.3, 2.2, 1.6), (s * 0.05, 0.2, -2.5), cuad=0.75)                      # puño
        for f in range(3):
            roca("codo" + n, (0.66, 0.9, 1.0), (s * 0.05 + (f - 1) * 0.72, 1.0, -2.85), cuad=0.6, rug=0.08)
        roca("cadera" + n, (1.7, 1.8, 2.1), (0, 0, -0.8))
        roca("rodilla" + n, (1.8, 1.9, 1.7), (0, 0, -0.8))
        roca("rodilla" + n, (2.1, 2.8, 0.9), (0, 0.45, -1.5), cuad=0.75)
        if pose == "llorar":                                        # lágrimas
            for g in range(3):
                l = pieza("cabeza", k.sphere(0.2, (0, 0, 0), "#7dd3fc", scale=(1, 1, 1.35), emit=1.2, rough=0.1))
                for f in range(1, 262):
                    u = ((f / 24) * 1.3 + g / 3 + (0.15 if s > 0 else 0)) % 1.0
                    l.location = (s * (0.72 + 0.35 * u), 1.85 + 0.35 * u, 0.6 - 3.4 * u * u)
                    l.scale = (min(1, u * 6),) * 3
                    l.keyframe_insert("location", frame=f)
                    l.keyframe_insert("scale", frame=f)
    lu = bpy.data.lights.new("bestia_fuego", "POINT")
    lu.energy, lu.color, lu.shadow_soft_size = 350, (1.0, 0.36, 0.08), 1.5
    o = bpy.data.objects.new("bestia_fuego", lu)
    bpy.context.scene.collection.objects.link(o)
    o.parent, o.location = J["cabeza"], (0, 4.0, -0.5)
    for f in range(1, 262, 1 if pose in ("rugido", "golpe") else 2):
        q = _pose(pose, (f - 1) / 24)
        for n, e in J.items():
            e.rotation_euler = [math.radians(a) for a in q.get(n, (0, 0, 0))]
            e.keyframe_insert("rotation_euler", frame=f)
        e = J["cuerpo"]
        e.location = Vector(HUESOS["cuerpo"][1]) + Vector((0, q["_y"], q["_z"]))
        e.keyframe_insert("location", frame=f)
