"""Casas realistas: materiales con fotos de ladrillo, teja y madera (Poly Haven, CC0), derrumbes ya simulados con física (herramientas/simula_casa.py),
fuego y polvo simulados (herramientas/simula_fuego.py)."""
import glob
import math
import os
import random

import bpy
from mathutils import Matrix, Vector

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets"))
_M = {}


def _hex(c):
    import sets
    return sets.hexcol(c)


def pbr(tex, tinte=None, escala=8.0, hollin=0.0, orig=False, brillo=1.0, gris=True, relieve=0.5):
    """Foto de material proyectada en caja. tinte: color de la pintura; hollin: 0 limpio, 1 quemado."""
    k = (tex, tinte, escala, round(hollin, 2), orig, brillo, gris, relieve)
    if k in _M:
        return _M[k]
    m = bpy.data.materials.new("pbr_" + tex)
    m.use_nodes = True
    nt = m.node_tree
    b, N, L = nt.nodes["Principled BSDF"], nt.nodes.new, nt.links.new
    b.inputs["Specular IOR Level"].default_value = 0.25
    if orig:
        co = N("ShaderNodeUVMap"); co.uv_map = "UVMap"; vec = co.outputs["UV"]
        at = N("ShaderNodeAttribute"); at.attribute_name = "orig"; vec3 = at.outputs["Vector"]
    else:
        co = N("ShaderNodeTexCoord"); vec = vec3 = co.outputs["Object"]
    mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / escala,) * 3
    L(vec, mp.inputs["Vector"])

    def foto(que, dato):
        t = N("ShaderNodeTexImage")
        t.image = bpy.data.images.load(f"{RAIZ}/pbr/{tex}_{que}.jpg", check_existing=True)
        t.image.colorspace_settings.name = "Non-Color" if dato else "sRGB"
        if not orig:
            t.projection, t.projection_blend = "BOX", 0.15
        L(mp.outputs[0], t.inputs["Vector"])
        return t.outputs["Color"]
    col = dif = foto("diff", False)
    bw = N("ShaderNodeRGBToBW"); L(dif, bw.inputs[0])

    def mezcla(modo, fac, a, c):
        x = N("ShaderNodeMix"); x.data_type, x.blend_type = "RGBA", modo
        for i, v in ((0, fac), (6, a), (7, c)):
            if hasattr(v, "node"): L(v, x.inputs[i])
            else: x.inputs[i].default_value = v
        return x.outputs[2]
    if tinte:
        rp = N("ShaderNodeValToRGB"); e = rp.color_ramp.elements
        e[0].position, e[0].color, e[1].position, e[1].color = 0.03, (0.10, 0.09, 0.09, 1), 0.42, (1.0, 1.0, 1.0, 1)
        L(bw.outputs[0], rp.inputs[0])
        col = mezcla("MULTIPLY", 1.0, rp.outputs[0] if gris else dif, _hex(tinte))
    if brillo != 1.0:
        col = mezcla("MULTIPLY", 1.0, col, (brillo, brillo, brillo, 1))
    if hollin > 0:                                              # manchas de quemado
        nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 0.16, 6.0
        L(vec3, nz.inputs["Vector"])
        r2 = N("ShaderNodeValToRGB"); e = r2.color_ramp.elements
        a = 0.72 - 0.42 * hollin
        e[0].position, e[0].color, e[1].position, e[1].color = max(0, a - 0.10), (0, 0, 0, 1), a + 0.14, (0.93, 0.93, 0.93, 1)
        L(nz.outputs[0], r2.inputs[0])
        col = mezcla("MIX", r2.outputs[0], col, (0.012, 0.010, 0.010, 1))
    L(col, b.inputs["Base Color"])
    L(foto("rough", True), b.inputs["Roughness"])
    if relieve:
        bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = relieve, 0.10
        L(bw.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"])
    _M[k] = m
    return m


def vidrio(prendido="#ffb45a", fuerza=1.6):
    k = ("vid", prendido, fuerza)
    if k not in _M:
        import sets
        _M[k] = sets.emit_mat("rv_vidrio", prendido, fuerza)
    return _M[k]


def materiales(pared, techo, hollin=0.35, ventana="#ff9a38", fuerza=1.1):
    return dict(pared=pbr("painted_brick", pared, 8.0, hollin, True), adentro=pbr("damaged_plaster", None, 7.0, hollin * 0.8, True), corte=pbr("red_brick_03", None, 3.0, 0, True, 1.5),
                teja=pbr("clay_roof_tiles_02", techo, 7.0, hollin, True), tejab=pbr("clay_roof_tiles_02", None, 6.0, hollin, True, 0.7), madera=pbr("dark_wooden_planks", None, 5.0, hollin, True, 1.9),
                marco=pbr("dark_wooden_planks", "#e9e4d8", 5.0, hollin * 0.7, True), vidrio=vidrio(ventana, fuerza), mueble=pbr("dark_wooden_planks", "#b98a5c", 4.0, hollin, True))


def derrumbe(archivo, pos=(0, 0, 0), yaw=0.0, pared="#f4c08a", techo="#a03c32", hollin=0.35, f0=None, fijo=None, espejo=False, escala=1.0, **k):
    """Trae una casa simulada. f0: cuadro del video en que arranca su animación; fijo: deja la casa quieta como estaba en ese cuadro de la simulación."""
    ruta = archivo if os.path.isabs(archivo) else f"{RAIZ}/casas/{archivo}.blend"
    with bpy.data.libraries.load(ruta) as (de, a):
        a.objects = [o for o in de.objects if o.startswith("pz_")]
    M = {}
    base = materiales(pared, techo, hollin, **k)
    guia = bpy.data.objects.new("casa_guia", None)
    bpy.context.scene.collection.objects.link(guia)
    guia.location, guia.rotation_euler = pos, (0, 0, math.radians(yaw))
    guia.scale = (-escala if espejo else escala, escala, escala)
    for ob in a.objects:
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = guia
        for i, m in enumerate(ob.data.materials):
            q = m.name.split("cr_")[-1].split(".")[0]
            ob.data.materials[i] = base[q]
        ad = ob.animation_data
        if ad and ad.action:
            fcs = ad.action.layers[0].strips[0].channelbags[0].fcurves
            if fijo is not None:
                for fc in fcs:
                    v = fc.evaluate(fijo)
                    if fc.data_path == "location": ob.location[fc.array_index] = v
                    else: ob.rotation_quaternion[fc.array_index] = v
                ob.animation_data_clear()
            elif f0:
                for fc in fcs:
                    n = len(fc.keyframe_points); co = [0.0] * (2 * n)
                    fc.keyframe_points.foreach_get("co", co)
                    co[::2] = [x + f0 for x in co[::2]]
                    fc.keyframe_points.foreach_set("co", co); fc.update()
    if fijo is not None and len(a.objects) > 1:                      # todo en una malla: se dibuja más rápido
        with bpy.context.temp_override(active_object=a.objects[0], selected_editable_objects=a.objects, selected_objects=a.objects):
            bpy.ops.object.join()
    return guia


def _cartel(carpeta, frames, luz, sumar, ciclo, corr=0, desde=1, humo=None, alfa=1.0):
    """Material de una secuencia PNG. sumar: el negro es transparente (fuego)."""
    fs = sorted(glob.glob(f"{RAIZ}/fx/{carpeta}/*.png"))
    m = bpy.data.materials.new("cartel_" + carpeta)
    m.use_nodes = True
    m["no_haze"] = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    t = N("ShaderNodeTexImage")
    t.image = bpy.data.images.load(fs[0])
    t.image.source = "SEQUENCE"
    t.extension = "CLIP"
    u = t.image_user
    u.frame_duration, u.frame_start, u.frame_offset, u.use_cyclic, u.use_auto_refresh = len(fs), desde - corr, int(os.path.basename(fs[0])[:4]) - 1, ciclo, True
    em, tr, mx, out = N("ShaderNodeEmission"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeMixShader"), N("ShaderNodeOutputMaterial")
    if sumar:
        L(t.outputs[0], em.inputs[0]); em.inputs[1].default_value = luz
        sp = N("ShaderNodeSeparateColor"); L(t.outputs[0], sp.inputs[0])
        r = N("ShaderNodeMapRange"); r.inputs[1].default_value, r.inputs[2].default_value = 0.02, 0.75; L(sp.outputs[0], r.inputs[0]); fac = r.outputs[0]
    else:
        if humo:
            x = N("ShaderNodeMix"); x.data_type, x.blend_type = "RGBA", "MULTIPLY"; x.inputs[0].default_value = 1; L(t.outputs[0], x.inputs[6]); x.inputs[7].default_value = _hex(humo); L(x.outputs[2], em.inputs[0])
        else:
            L(t.outputs[0], em.inputs[0])
        em.inputs[1].default_value = luz; fac = t.outputs[1]
    mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; L(fac, mu.inputs[0]); mu.inputs[1].default_value = alfa
    L(mu.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0])
    m.surface_render_method = "BLENDED"
    return m, mu.inputs[1]


def _plano(w, h, base=0.0):
    me = bpy.data.meshes.new("cartel")
    me.from_pydata([(-w / 2, -base, 0), (w / 2, -base, 0), (w / 2, h - base, 0), (-w / 2, h - base, 0)], [], [(0, 1, 2, 3)])
    me.uv_layers.new().data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
    ob = bpy.data.objects.new("cartel", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.visible_shadow = False
    return ob


def fuego(e, r, pos, f0, n, pivote, vida):
    """Fuego de verdad: dos o tres llamas simuladas cruzadas, humo que sube y luz que tiembla."""
    s, w = 0.66 * e.get("s", 6.0), 0.55 * e.get("ancho", e.get("s", 6.0))
    k = max(1, round(w / (s * 0.62)))
    for i in range(k + 1):
        m, _ = _cartel("fuego", 0, 1.7, True, True, r.randrange(56), 1)
        q = pivote(pos + Vector(((i / max(1, k) - 0.5) * w * 0.72, r.uniform(-0.6, 0.6) - 0.4 * (i % 2), -0.06 * s)))
        ob = _plano(s * 1.12, s * 1.68 * r.uniform(0.8, 1.15), 0.0); ob.data.materials.append(m); ob.parent = q
        if r.random() < 0.5: ob.scale.x = -1
        ob.location.z = 0.12 * i
        if not e.get("ya", True) or e.get("prende"):
            for f, v in ((f0, 0.05), (f0 + 10, 1.0)): ob.scale.y = v; ob.keyframe_insert("scale", frame=f)
        vida(ob, f0, f0 + n)
    for i in range(e.get("humo", 2)):                                # humo negro que sube despacio
        per = 46; 
        for a in range(f0 - r.randrange(per), f0 + n, per // 2):
            m, al = _cartel("polvo", 46, 0.5, False, False, 0, a, "#3a3034", 0.0)
            q = pivote(pos + Vector((r.uniform(-.3, .3) * w, -2.0, s * 0.8))); ob = _plano(s * 2.4, s * 1.9, 0.0); ob.data.materials.append(m); ob.parent = q
            for f in range(max(f0, a), min(a + per, f0 + n) + 1, 3):
                u = (f - a) / per; ob.location.y = s * 1.5 * u; ob.scale = (0.6 + 0.8 * u,) * 3; al.default_value = 0.55 * math.sin(math.pi * min(1, u))
                ob.keyframe_insert("location", frame=f); ob.keyframe_insert("scale", frame=f); al.keyframe_insert("default_value", frame=f)
            vida(ob, max(f0, a), min(a + per, f0 + n))
    if e.get("luz", True):
        d = bpy.data.lights.new("fuego_luz", "POINT"); d.color, d.shadow_soft_size = _hex("#ff7a2a")[:3], 0.35 * s
        ob = bpy.data.objects.new("fuego_luz", d); bpy.context.scene.collection.objects.link(ob); ob.location = pos + Vector((0, 0.8 * s, 0.5 * s))
        for f in range(f0, f0 + n + 1, 2): d.energy = 100 * s * s * r.uniform(0.75, 1.2); d.keyframe_insert("energy", frame=f)


def polvo(e, r, pos, f0, n, pivote, vida):
    """Nube de polvo del derrumbe: varias nubes simuladas que se abren y se van."""
    s = e.get("s", 6.0)
    for i in range(e.get("n", 4)):
        a = f0 + (i * 2 if i else 0)
        m, al = _cartel("polvo", 46, e.get("luz", 0.62), False, False, 0, a, e.get("color", "#c9a894"), 0.0)
        q = pivote(pos + Vector((r.uniform(-.45, .45) * s, r.uniform(-.3, .3) * s, 0))); g = r.uniform(0.8, 1.3)
        ob = _plano(s * 2.6 * g, s * 2.05 * g, 0.12 * s); ob.data.materials.append(m); ob.parent = q
        if i % 2: ob.scale.x = -1
        sx = ob.scale.x; T = min(44, n - (a - f0))
        for f in range(a, a + T + 1, 2):
            u = (f - a) / 44; ob.location.y = s * 0.35 * u; ob.scale = (sx * (0.75 + 0.7 * u ** 0.6), 0.75 + 0.7 * u ** 0.6, 1); al.default_value = e.get("alfa", 0.85) * (1 - u) ** 0.8
            ob.keyframe_insert("location", frame=f); ob.keyframe_insert("scale", frame=f); al.keyframe_insert("default_value", frame=f)
        vida(ob, a, a + T)
