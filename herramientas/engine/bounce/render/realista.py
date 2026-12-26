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


def _anima(ob, npz, f0):
    """Mueve los pedazos cuadro por cuadro en una sola malla (mucho más rápido que miles de objetos)."""
    import numpy as np
    d = np.load(npz); tr, ce = d["tr"], d["ce"]
    me = ob.data; n = len(me.vertices)
    co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3) + np.array(ob.location, np.float32)
    ob.location = (0, 0, 0)
    pz = np.empty(n, np.int32); me.attributes["pz"].data.foreach_get("value", pz)
    rel = co - ce[pz]
    nombre = me.name

    def pon(sc, dg=None):
        t = tr[max(0, min(len(tr) - 1, sc.frame_current - f0))][pz]
        w, u = t[:, 3:4], t[:, 4:7]
        c = 2 * np.cross(u, rel)
        m = bpy.data.meshes[nombre]
        m.vertices.foreach_set("co", (rel + w * c + np.cross(u, c) + t[:, :3]).ravel()); m.update()
    pon.__name__ = "casa_" + nombre
    bpy.app.handlers.frame_change_pre.append(pon)
    pon(bpy.context.scene)


def derrumbe(archivo, pos=(0, 0, 0), yaw=0.0, pared="#f4c08a", techo="#a03c32", hollin=0.35, f0=None, fijo=None, espejo=False, escala=1.0, **k):
    """Trae una casa simulada. f0: cuadro del video en que arranca su animación; fijo: deja la casa quieta como estaba en ese cuadro de la simulación."""
    ruta = archivo if os.path.isabs(archivo) else f"{RAIZ}/casas/{archivo}.blend"
    if ruta not in _M:
        with bpy.data.libraries.load(ruta) as (de, a):
            a.objects = [o for o in de.objects if o.startswith("pz_")]
        _M[ruta] = list(a.objects)
    obs = [o.copy() for o in _M[ruta]]                                   # la misma malla sirve para todas las casas iguales
    if fijo is None and os.path.exists(ruta[:-6] + ".npz"):
        for o in obs: o.data = o.data.copy()
    M = {}
    base = materiales(pared, techo, hollin, **k)
    guia = bpy.data.objects.new("casa_guia", None)
    bpy.context.scene.collection.objects.link(guia)
    guia.location, guia.rotation_euler = pos, (0, 0, math.radians(yaw))
    guia.scale = (-escala if espejo else escala, escala, escala)
    for ob in obs:
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = guia
        for i, m in enumerate(ob.data.materials):
            q = m.name.split("cr_")[-1].split(".")[0]
            ob.material_slots[i].link = "OBJECT"; ob.material_slots[i].material = base[q]
    if fijo is None and os.path.exists(ruta[:-6] + ".npz"):
        _anima(obs[0], ruta[:-6] + ".npz", f0 or 0)
    return guia


LAMINAS = {"fuego": (58, 8, 8), "polvo": (46, 7, 7)}                       # cuadros, columnas, filas


def _cartel(tipo, luz, sumar, tinte=None):
    """Un solo material para todas las llamas (o nubes): la lámina tiene todos los cuadros. El color del objeto dice qué cuadro (rojo, /100) y cuánto se ve (verde)."""
    k = ("cartel", tipo, luz, tinte)
    if k in _M:
        return _M[k]
    _, C, F = LAMINAS[tipo]
    m = bpy.data.materials.new("cartel_" + tipo)
    m.use_nodes = True
    m["no_haze"] = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new

    def mate(op, a, b):
        x = N("ShaderNodeMath"); x.operation = op
        for q, v in ((0, a), (1, b)):
            if hasattr(v, "node"): L(v, x.inputs[q])
            else: x.inputs[q].default_value = v
        return x.outputs[0]
    oi, uv = N("ShaderNodeObjectInfo"), N("ShaderNodeUVMap")
    sc, su = N("ShaderNodeSeparateColor"), N("ShaderNodeSeparateXYZ")
    L(oi.outputs["Color"], sc.inputs[0]); L(uv.outputs[0], su.inputs[0])
    n = mate("ROUND", mate("MULTIPLY", sc.outputs[0], 100.0), 0)
    fila = mate("FLOOR", mate("DIVIDE", mate("ADD", n, 0.01), C), 0)
    col = mate("SUBTRACT", n, mate("MULTIPLY", fila, C))
    u = mate("DIVIDE", mate("ADD", col, mate("ADD", mate("MULTIPLY", su.outputs[0], 0.99), 0.005)), C)
    v = mate("SUBTRACT", 1.0, mate("DIVIDE", mate("SUBTRACT", mate("ADD", fila, 1.0), mate("ADD", mate("MULTIPLY", su.outputs[1], 0.99), 0.005)), F))
    cv = N("ShaderNodeCombineXYZ"); L(u, cv.inputs[0]); L(v, cv.inputs[1])
    t = N("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{RAIZ}/fx/{tipo}_lamina.png", check_existing=True); L(cv.outputs[0], t.inputs[0])
    em, tr, mx, out = N("ShaderNodeEmission"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeMixShader"), N("ShaderNodeOutputMaterial")
    L(t.outputs[0], em.inputs[0]); em.inputs[1].default_value = luz
    if sumar:
        sp = N("ShaderNodeSeparateColor"); L(t.outputs[0], sp.inputs[0])
        r = N("ShaderNodeMapRange"); r.inputs[1].default_value, r.inputs[2].default_value = 0.02, 0.75; L(sp.outputs[0], r.inputs[0]); fac = r.outputs[0]
    else:
        fac = t.outputs[1]
        if tinte:
            x = N("ShaderNodeMix"); x.data_type, x.blend_type = "RGBA", "MULTIPLY"; x.inputs[0].default_value = 1; L(t.outputs[0], x.inputs[6]); x.inputs[7].default_value = _hex(tinte); L(x.outputs[2], em.inputs[0])
    L(mate("MULTIPLY", fac, sc.outputs[1]), mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0])
    m.surface_render_method = "BLENDED"
    _M[k] = m
    return m


def _cuadro(ob, f, n, alfa=1.0):
    ob.color = (n / 100.0, alfa, 0, 1); ob.keyframe_insert("color", frame=f)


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
        m, ini = _cartel("fuego", 1.7, True), r.randrange(58)
        q = pivote(pos + Vector(((i / max(1, k) - 0.5) * w * 0.72, r.uniform(-0.6, 0.6) - 0.4 * (i % 2), -0.06 * s)))
        ob = _plano(s * 1.12, s * 1.68 * r.uniform(0.8, 1.15), 0.0); ob.data.materials.append(m); ob.parent = q
        if r.random() < 0.5: ob.scale.x = -1
        ob.location.z = 0.12 * i
        for f in range(max(0, f0 - 1), f0 + n + 1): _cuadro(ob, f, (f + ini) % 58)
        if not e.get("ya", True) or e.get("prende"):
            for f, v in ((f0, 0.05), (f0 + 10, 1.0)): ob.scale.y = v; ob.keyframe_insert("scale", frame=f)
        vida(ob, f0, f0 + n)
    for i in range(e.get("humo", 2)):                                # humo negro que sube despacio
        per = 46; 
        for a in range(f0 - r.randrange(per), f0 + n, per // 2):
            m = _cartel("polvo", 0.5, False, "#3a3034")
            q = pivote(pos + Vector((r.uniform(-.3, .3) * w, -2.0, s * 0.8))); ob = _plano(s * 2.4, s * 1.9, 0.0); ob.data.materials.append(m); ob.parent = q
            for f in range(max(f0, a), min(a + per, f0 + n) + 1):
                u = (f - a) / per; ob.location.y = s * 1.5 * u; ob.scale = (0.6 + 0.8 * u,) * 3; _cuadro(ob, f, min(45, f - a), 0.55 * math.sin(math.pi * min(1, u)))
                ob.keyframe_insert("location", frame=f); ob.keyframe_insert("scale", frame=f)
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
        m = _cartel("polvo", e.get("luz", 0.62), False, e.get("color", "#c9a894"))
        q = pivote(pos + Vector((r.uniform(-.45, .45) * s, r.uniform(-.3, .3) * s, 0))); g = r.uniform(0.8, 1.3)
        ob = _plano(s * 2.6 * g, s * 2.05 * g, 0.12 * s); ob.data.materials.append(m); ob.parent = q
        if i % 2: ob.scale.x = -1
        sx = ob.scale.x; T = min(44, n - (a - f0))
        for f in range(a, a + T + 1):
            u = (f - a) / 44; ob.location.y = s * 0.35 * u; ob.scale = (sx * (0.75 + 0.7 * u ** 0.6), 0.75 + 0.7 * u ** 0.6, 1); _cuadro(ob, f, min(45, f - a), e.get("alfa", 0.85) * (1 - u) ** 0.8)
            ob.keyframe_insert("location", frame=f); ob.keyframe_insert("scale", frame=f)
        vida(ob, a, a + T)
