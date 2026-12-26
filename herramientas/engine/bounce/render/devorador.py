"""El Devorador (la bestia elegida por el usuario): "balrog demon rig" de KrazyKaijus / pincers60, CC BY 4.0.
Mira a +y, H = 10 de alto a escala 1, con la cola hacia atrás. Uso: "turkeys": [{"id": "b", "style": "devorador:rugido", "scale": 3}].
El GLB trae los huesos en una pose neutral torcida: acá se arma un esqueleto nuevo a partir de su pose buena (cuadro 0)."""
import math
import os

import bpy
from mathutils import Matrix, Vector

GLB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "creatures", "devorador.glb")
H = 10.0
POSES = ("quieto", "idle", "camina", "rugido", "golpe", "comer", "caido", "llorar", "feliz", "triste", "aturdido", "derribo", "muerde", "rie")
_n = lambda a, b: ["Bone.%03d" % i for i in range(a, b + 1)]
GRUPOS = dict(lomo=["Bone_01", "Bone.001", "Bone.002"], cuello=_n(3, 4), cabeza=_n(5, 5), mandibula=_n(6, 7), cola1=_n(13, 17), cola2=_n(18, 22), cola3=_n(23, 27),
              brazoR=_n(30, 31), codoR=_n(44, 45), manoR=_n(47, 48), brazoL=_n(34, 35), codoL=_n(37, 38), manoL=_n(40, 41),
              piernaR=_n(53, 54), rodillaR=_n(56, 57), pieR=_n(61, 62), piernaL=_n(65, 66), rodillaL=_n(68, 69), pieL=_n(74, 75))


def _corto(n):                                                  # "Bone.013_00" -> "Bone.013"
    return n.rsplit("_", 1)[0] if n.startswith("Bone.") else n


def _fuego(m):
    """Ojos, boca y grietas (lo naranja de la textura) brillan; el resto se lee de noche."""
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    src = b.inputs["Base Color"].links[0].from_socket
    N, L = nt.nodes.new, nt.links.new
    sp, su, mr = N("ShaderNodeSeparateColor"), N("ShaderNodeMath"), N("ShaderNodeMapRange")
    L(src, sp.inputs[0])
    su.operation = "SUBTRACT"
    L(sp.outputs[0], su.inputs[0])
    L(sp.outputs[2], su.inputs[1])
    mr.interpolation_type = "SMOOTHSTEP"
    for i, v in ((1, 0.045), (2, 0.26), (3, 0.35), (4, 5.0)):
        mr.inputs[i].default_value = v
    L(su.outputs[0], mr.inputs[0])
    L(src, b.inputs["Emission Color"])
    L(mr.outputs[0], b.inputs["Emission Strength"])
    b.inputs["Metallic"].default_value = 0
    for l in list(b.inputs["Metallic"].links):
        nt.links.remove(l)


def _pose(p, t, T0=0.5):
    s, c = math.sin, math.cos
    r = s(t * 2.0)
    q = dict(lomo=(1.5 * r, 0, 0), cuello=(-2 * r, 0, 3 * s(t * 0.8)), cabeza=(2 * r, 0, 0), mandibula=(3 * r, 0, 0),
             cola1=(0, 0, 9 * s(t * 1.3)), cola2=(0, 0, 14 * s(t * 1.3 - 0.8)), cola3=(0, 0, 18 * s(t * 1.3 - 1.6)), _z=0.0, _g=(0, 0, 0))
    if p == "quieto":
        return {}
    if p == "camina":
        w = t * 4.0
        for n, f in (("R", 0), ("L", math.pi)):
            q["brazo" + n], q["codo" + n] = (22 * s(w + f), 0, 0), (18 * max(0, c(w + f)), 0, 0)
            q["pierna" + n], q["rodilla" + n] = (20 * s(w + f + math.pi), 0, 0), (-18 * max(0, -c(w + f)), 0, 0)
        q.update(lomo=(0, 3 * s(w), 4 * s(w)), _z=0.18 * abs(c(w)))
    elif p == "rugido":                                          # se para, levanta la cabeza y ruge
        v = 1.2 * s(t * 40)
        q.update(_g=(26, 0, 0), cuello=(-20 + 8 * s(t * 1.6), 0, 9 * s(t * 2.4)), cabeza=(-12 + v, 0, 0), mandibula=(-16 + v, 0, 0), brazoR=(20, -16, 0), brazoL=(20, 16, 0), codoR=(24 + v, 0, 0), codoL=(24 - v, 0, 0),
                 piernaR=(-24, 0, 0), piernaL=(-24, 0, 0), cola1=(-30, 0, 6 * s(t * 2)))
    elif p == "golpe":                                           # levanta la garra y pega: golpe en t = 0.55, cada 1.6 s
        u = t % 1.6
        a = min(1, u / 0.4) if u < 0.42 else max(0, 1 - (u - 0.42) / 0.13)
        g = 0 if u < 0.42 else min(1, (u - 0.42) / 0.13) if u < 0.9 else max(0, 1 - (u - 0.9) / 0.6)
        q.update(_g=(20 * a - 5 * g, 0, 0), brazoR=(62 * a + 16 * g, -14 * a, 0), codoR=(34 * a, 0, 0), manoR=(24 * a - 10 * g, 0, 0), cuello=(8 * a - 8 * g, 0, 10 * a), mandibula=(-12 * max(a, g), 0, 0), lomo=(0, 0, -8 * a + 8 * g), cola1=(-20 * a, 0, 0))
    elif p == "aturdido":                                        # recibe una piña cada 3 cuadros
        f = int(t * 24 + 0.01)
        d, k = (1 if (f // 3) % 2 else -1), (0.4, 1.0, 0.7)[f % 3]
        q.update(cuello=(-4 + 2.5 * k, 0, 7 * d * k), cabeza=(-3 + 4 * k, 10 * d * k, 6 * d * k), mandibula=(6 - 12 * k, 0, 0), _g=(-2 + 1.2 * k, 0, 0), _y=-0.12 * k)
    elif p == "derribo":                                         # golpe final en t0 ("derribo:0.5"): vuela hacia atrás y cae
        u = max(0.0, t - T0)
        if u <= 0:
            q.update(cuello=(-4 + 2 * s(t * 30), 0, 5 * s(t * 22)), mandibula=(8, 0, 0))
        else:
            v, w = 1 - (1 - min(1, u / 0.55)) ** 3, min(1, max(0, (u - 0.5) / 0.3))
            q.update(_g=(34 * v * (1 - w) - 9 * w, 0, 0), _y=-6.5 * min(1, u / 0.8) ** 0.6, _z=2.2 * s(math.pi * min(1, u / 0.72)) - 2.0 * w, cuello=(24 * v * (1 - w) - 6 * w, 0, 16 * v), cabeza=(16 * v * (1 - w) - 6 * w, 14 * v, 10 * v), mandibula=(-14 * v + 26 * w, 0, 0),
                     brazoR=(50 * v - 12 * w, -20 * v, 0), brazoL=(50 * v - 12 * w, 20 * v, 0), codoR=(28 * v, 0, 0), codoL=(28 * v, 0, 0), piernaR=(26 * w, 0, 0), piernaL=(26 * w, 0, 0), rodillaR=(-26 * w, 0, 0), rodillaL=(-26 * w, 0, 0), cola1=(-26 * v * (1 - w), 0, 0))
    elif p == "muerde":                                          # se para con la boca abierta y se traga lo que tiene adelante en t0
        a = min(1, max(0, (t - T0 + 0.75) / 0.5))
        a = a * a * (3 - 2 * a) * (1 - min(1, max(0, (t - T0 + 0.13) / 0.13)))              # tomar impulso
        m = min(1, max(0, (t - T0 + 0.13) / 0.13)) * (1 - min(1, max(0, (t - T0 - 0.35) / 0.6)))  # tarascón
        ab = min(1, max(0, (t - T0 + 0.75) / 0.4)) * (1 - min(1, max(0, (t - T0) / 0.05)))
        z = max(0.0, t - T0 - 0.2)
        mas = -9 * abs(s(z * 11)) if 0 < z < 1.0 else 0                                        # mastica
        tr = s(math.pi * min(1, max(0, (z - 0.9) / 0.5)))                                     # traga: cabeza arriba
        q.update(_g=(34 * a - 7 * m, 0, 0), _y=-0.8 * a + 1.3 * m, cuello=(6 * a - 14 * m + 18 * tr, 0, 0), cabeza=(14 * a + 12 * tr, 0, 0), mandibula=(-34 * ab + mas, 0, 0),
                 brazoR=(34 * a, -12 * a, 0), brazoL=(34 * a, 12 * a, 0), codoR=(24 * a, 0, 0), codoL=(24 * a, 0, 0), piernaR=(-20 * a, 0, 0), piernaL=(-20 * a, 0, 0), cola1=(-26 * a, 0, 0))
    elif p == "rie":                                             # carcajada malvada; en t0 estira el brazo y señala
        j, a = abs(s(t * 13)), min(1, max(0, (t - T0) / 0.22))
        a = 1 + 2.7 * (a - 1) ** 3 + 1.7 * (a - 1) ** 2 if a else 0.0
        q.update(_g=(18 - 4 * a, 0, 0), _z=0.10 * j * (1 - a), cuello=(12 * (1 - a) - 10 * a + 3 * j, 0, 5 * s(t * 3) * (1 - a)), cabeza=(8 * (1 - a) - 4 * a + 4 * j, 0, 0), mandibula=(-20 * j * (1 - 0.5 * a) - 6, 0, 0),
                 brazoR=(26 + 20 * a, -10 + 12 * a, 0), codoR=(30 - 16 * a, 0, 0), brazoL=(26, 14, 0), codoL=(30 + 3 * j, 0, 0), piernaR=(-16, 0, 0), piernaL=(-16, 0, 0), cola1=(-22, 0, 8 * s(t * 3)))
    elif p == "comer":
        q.update(_g=(30, 0, 0), cuello=(4 + 4 * s(t * 5), 0, 0), cabeza=(-6, 0, 0), mandibula=(-14 + 12 * s(t * 10), 0, 0), brazoR=(42, 10, 0), brazoL=(42, -10, 0), codoR=(30, 0, 0), codoL=(30, 0, 0), piernaR=(-28, 0, 0), piernaL=(-28, 0, 0), cola1=(-34, 0, 0))
    elif p in ("caido", "llorar"):                               # echado como un perro, con la cabeza baja
        j = (2.4 if p == "llorar" else 0.8) * s(t * 9)
        q.update(_z=-1.9, _g=(-13, 0, 0), brazoR=(34, 0, 0), brazoL=(34, 0, 0), codoR=(30, 0, 0), codoL=(30, 0, 0), piernaR=(26, 0, 0), piernaL=(26, 0, 0), rodillaR=(-26, 0, 0), rodillaL=(-26, 0, 0),
                 cuello=(4 + j, 0, 3 * s(t * 1.6)), cabeza=(2 + j, 0, 0), mandibula=(24 + 3 * s(t * 9), 0, 0), cola1=(0, 0, 4 * r), cola2=(0, 0, 5 * r), cola3=(0, 0, 6 * r))
    elif p == "triste":                                          # cabizbaja, con sollozos
        j = abs(s(t * 5))
        q.update(_g=(4 + 1.5 * j, 0, 0), cuello=(-13 + 2 * j, 0, 4 * s(t * 1.7)), cabeza=(-20 + 2 * j, 0, 0), mandibula=(-3 - 3 * j, 0, 0), brazoR=(24, -14, 0), brazoL=(24, 14, 0), codoR=(34, 0, 0), codoL=(34, 0, 0), cola1=(0, 0, 3 * r))
    elif p == "feliz":                                           # salta y mueve la cola como un perro
        q.update(_z=0.9 * abs(s(t * 6)), _g=(6 * s(t * 6), 0, 0), cuello=(8, 0, 9 * s(t * 6)), mandibula=(-5, 0, 0), cola1=(0, 0, 16 * s(t * 12)), cola2=(0, 0, 22 * s(t * 12 - 0.6)), cola3=(0, 0, 26 * s(t * 12 - 1.2)))
    return q


def build(k, opts):
    pose = next((o for o in opts if o in POSES), "idle")
    T0 = next((float(o) for o in opts if o.replace(".", "", 1).isdigit()), 0.5)
    sc = bpy.context.scene
    antes, f0 = set(bpy.data.objects), sc.frame_current
    acc = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=GLB)
    new = [o for o in bpy.data.objects if o not in antes]
    arm, ob = next(o for o in new if o.type == "ARMATURE"), next(o for o in new if o.type == "MESH" and len(o.data.vertices) > 5000)
    sc.frame_set(0)
    bpy.context.view_layer.update()
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = bpy.data.meshes.new_from_object(e)
    G = Matrix.Rotation(math.radians(90), 4, "Z") @ e.matrix_world       # mira a +x -> mira a +y
    P = [G @ v.co for v in me.vertices]
    lo, hi = min(p.z for p in P), max(p.z for p in P)
    esc = H / (hi - lo)
    pies = [p for p in P if p.z < lo + 0.12 * (hi - lo)]
    cx, cy = sum(p.x for p in pies) / len(pies), sum(p.y for p in pies) / len(pies)
    T = Matrix.Scale(esc, 4) @ Matrix.Translation((-cx, -cy, -lo))
    me.transform(T @ G)
    A = T @ Matrix.Rotation(math.radians(90), 4, "Z") @ arm.matrix_world
    huesos = [(_corto(b.name), _corto(b.parent.name) if b.parent else None, (A @ b.matrix).to_translation()) for b in arm.pose.bones if "_end" not in b.name]
    nombres = [_corto(g.name) for g in ob.vertex_groups]
    pesos = [[(g.group, g.weight) for g in v.groups] for v in ob.data.vertices]
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)
    for a in set(bpy.data.actions) - acc:
        bpy.data.actions.remove(a)
    sc.frame_set(f0)
    # esqueleto nuevo: todos los huesos con ejes iguales a los del mundo, así los ángulos de _pose son directos
    ad = bpy.data.armatures.new("devorador")
    ao = bpy.data.objects.new("devorador_arm", ad)
    sc.collection.objects.link(ao)
    bpy.context.view_layer.objects.active = ao
    bpy.ops.object.mode_set(mode="EDIT")
    for n, pa, h in huesos:
        b = ad.edit_bones.new(n)
        b.head, b.tail, b.roll = h, h + Vector((0, 0.3, 0)), 0
        b.parent = ad.edit_bones.get(pa) if pa else None
    bpy.ops.object.mode_set(mode="OBJECT")
    ob = bpy.data.objects.new(k.name + "_devorador", me)
    sc.collection.objects.link(ob)
    ob.vertex_groups.clear()
    vg = [ob.vertex_groups.new(name=n) for n in nombres]
    for i, w in enumerate(pesos):
        for g, x in w:
            vg[g].add([i], x, "REPLACE")
    ob.modifiers.new("huesos", "ARMATURE").object = ao
    piv = bpy.data.objects.new("devorador_eje", None)            # gira el cuerpo entero sobre las patas de atrás
    sc.collection.objects.link(piv)
    piv.parent = k.root
    cad = next(h for n, _, h in huesos if n == "Bone.053")
    piv.location = (0, cad.y, cad.z)
    ao.parent = ob.parent = piv
    ao.location = ob.location = (0, -cad.y, -cad.z)
    for p in me.polygons:
        p.use_smooth = True
    for m in me.materials:
        if not m.get("fuego"):
            m["fuego"] = True
            _fuego(m)
    if os.environ.get("DEVORADOR_INFO"):
        for n, pa, h in huesos:
            print("H", n, pa, [round(x, 2) for x in h])
        print("caja", [round(min(v.co[i] for v in me.vertices), 2) for i in range(3)], [round(max(v.co[i] for v in me.vertices), 2) for i in range(3)])
    lu = bpy.data.lights.new("devorador_luz", "POINT")
    lu.energy, lu.color, lu.shadow_soft_size = 330, (1.0, 0.38, 0.10), 1.0
    lo_ = bpy.data.objects.new("devorador_luz", lu)
    sc.collection.objects.link(lo_)
    lo_.parent, lo_.parent_type, lo_.parent_bone = ao, "BONE", "Bone.006"
    lo_.location = (0, 1.6, 0.2)
    pb = ao.pose.bones
    for b in pb:
        b.rotation_mode = "XYZ"
    for f in range(1, 262, 1 if pose in ("rugido", "golpe", "feliz", "aturdido", "derribo", "muerde", "rie") else 2):
        q = _pose(pose, (f - 1) / 24 + (T0 if pose == "golpe" and len(opts) > 1 else 0.0), T0)
        for g, bs in GRUPOS.items():
            for n in bs:
                pb[n].rotation_euler = [math.radians(a) / len(bs) for a in q.get(g, (0, 0, 0))]
                pb[n].keyframe_insert("rotation_euler", frame=f)
        piv.rotation_euler = [math.radians(a) for a in q.get("_g", (0, 0, 0))]
        piv.location.z, piv.location.y = cad.z + q.get("_z", 0), cad.y + q.get("_y", 0)
        piv.keyframe_insert("rotation_euler", frame=f)
        piv.keyframe_insert("location", frame=f)
        if pose == "quieto":
            break
    if pose == "llorar":                                         # lágrimas desde los ojos (hueso de la cabeza)
        for s in (-1, 1):
            for g in range(3):
                l = k.sphere(0.13, (0, 0, 0), "#2f8fff", emit=0.35, rough=0.1)
                l.parent, l.parent_type, l.parent_bone = ao, "BONE", "Bone.009"
                for f in range(1, 262):
                    u = ((f / 24) * 1.2 + g / 3 + (0.15 if s > 0 else 0)) % 1.0
                    l.location = (s * (0.66 + 0.45 * u), 1.35 + 0.1 * u, 0.45 - 3.0 * u * u)
                    a = min(1, u * 6); l.scale = (0.7 * a, 0.7 * a, 1.25 * a)
                    l.keyframe_insert("location", frame=f)
                    l.keyframe_insert("scale", frame=f)
