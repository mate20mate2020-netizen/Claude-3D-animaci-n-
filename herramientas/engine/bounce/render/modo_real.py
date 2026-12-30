"""Modo realista (se prende con MODO_REAL=1; sin eso todo queda como siempre): cielo fotográfico que también ilumina, pasto con hojitas 3D,
árboles con hojas, tela en la ropa, materiales con fotos (Poly Haven, CC0), polvo suave y sombras y colores más naturales."""
import math
import os
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector

import pueblo_kit as K
import sets as S

DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "real"))
CIELO = os.path.join(DIR, "kloofendal_48d_partly_cloudy_puresky.hdr")
_A, _P = {}, []                      # mallas de árbol compartidas; parches de pasto pedidos por el set


def _img(tex, que):
    i = bpy.data.images.load(f"{DIR}/{tex}_{que}.jpg", check_existing=True)
    i.colorspace_settings.name = "sRGB" if que == "diff" else "Non-Color"
    return i


def _n(nt, tipo, **k):
    n = nt.nodes.new(tipo)
    for a, v in k.items(): setattr(n, a, v)
    return n


def _mezcla(nt, modo, fac, a, b):
    x = _n(nt, "ShaderNodeMix", data_type="RGBA", blend_type=modo)
    for i, v in ((0, fac), (6, a), (7, b)):
        if hasattr(v, "node"): nt.links.new(v, x.inputs[i])
        else: x.inputs[i].default_value = v
    return x.outputs[2]


def foto(nombre, tex, escala, tinte=None, fuerza=0.6, brillo=1.0, contraste=1.0, rough=None):
    """Material con foto en coordenadas del mundo; tinte: color final (la foto solo pone el detalle)."""
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    tc = _n(nt, "ShaderNodeTexCoord"); mp = _n(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / escala,) * 3; L(tc.outputs["Object"], mp.inputs[0])
    t = {}
    for q in ("diff", "rough"):
        t[q] = _n(nt, "ShaderNodeTexImage", image=_img(tex, q), projection="BOX", projection_blend=0.2); L(mp.outputs[0], t[q].inputs[0])
    col = t["diff"].outputs[0]
    if tinte:
        bw = _n(nt, "ShaderNodeRGBToBW"); L(col, bw.inputs[0])
        mr = _n(nt, "ShaderNodeMapRange"); L(bw.outputs[0], mr.inputs[0]); px = np.empty(len(_img(tex, "diff").pixels), np.float32); _img(tex, "diff").pixels.foreach_get(px)
        md = float(px.reshape(-1, 4)[::97, :3].mean()) ** 2.2 or .2
        mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = 0, 2 * md, 1 - contraste * .5, 1 + contraste * .5
        col = _mezcla(nt, "MULTIPLY", 1.0, S.hexcol(tinte), mr.outputs[0])
    if brillo != 1.0: col = _mezcla(nt, "MULTIPLY", 1.0, col, (brillo,) * 3 + (1,))
    L(col, b.inputs["Base Color"])
    if rough is None: L(t["rough"].outputs[0], b.inputs["Roughness"])
    else: b.inputs["Roughness"].default_value = rough
    bw = _n(nt, "ShaderNodeRGBToBW"); L(t["diff"].outputs[0], bw.inputs[0])
    bp = _n(nt, "ShaderNodeBump"); bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = fuerza, 0.08; L(bw.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"])
    b.inputs["Specular IOR Level"].default_value = 0.3
    return m


# ------------------------------------------------------------------ cielo
def cielo(scene, kind, lk):
    if kind == "night":
        return _sky(scene, kind, lk)
    w = bpy.data.worlds.new("cielo_real"); scene.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear(); L = nt.links.new
    out = _n(nt, "ShaderNodeOutputWorld"); tc = _n(nt, "ShaderNodeTexCoord"); mp = _n(nt, "ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(float(os.environ.get("CIELO_GIRO", 150)))); L(tc.outputs["Generated"], mp.inputs[0])
    env = _n(nt, "ShaderNodeTexEnvironment", image=bpy.data.images.load(CIELO, check_existing=True)); L(mp.outputs[0], env.inputs[0])
    lim = _mezcla(nt, "DARKEN", 1.0, env.outputs[0], (1.6, 1.6, 1.6, 1))                 # sin el disco del sol: el sol lo pone la lámpara
    ver, luz, lp, mx = _n(nt, "ShaderNodeBackground"), _n(nt, "ShaderNodeBackground"), _n(nt, "ShaderNodeLightPath"), _n(nt, "ShaderNodeMixShader")
    L(lim, ver.inputs[0]); ver.inputs[1].default_value = 1.7
    L(_mezcla(nt, "MIX", 0.35, lim, (0.75, 0.75, 0.75, 1)), luz.inputs[0]); luz.inputs[1].default_value = 0.95
    L(lp.outputs["Is Camera Ray"], mx.inputs[0]); L(luz.outputs[0], mx.inputs[1]); L(ver.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0])
    return w


# ------------------------------------------------------------------ plantas
def _hoja_mat(nombre, cols, brillo=0.35):
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    at = _n(nt, "ShaderNodeAttribute", attribute_name="tono"); r = _n(nt, "ShaderNodeValToRGB"); e = r.color_ramp.elements
    while len(e) < len(cols): e.new(.5)
    for i, c in enumerate(cols): e[i].position, e[i].color = i / (len(cols) - 1), S.hexcol(c)
    L(at.outputs["Fac"], r.inputs[0]); L(r.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.6; b.inputs["Specular IOR Level"].default_value = 0.25
    b.inputs["Emission Strength"].default_value = brillo * .25; L(r.outputs[0], b.inputs["Emission Color"])    # la luz que atraviesa la hoja
    return m


def _malla(nombre, V, F, tono, mats, idx=None):
    me = bpy.data.meshes.new(nombre); k = F.shape[1]; n = len(F)
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(n * k); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(0, n * k, k, dtype=np.int32))
    for m in mats: me.materials.append(m)
    if idx is not None: me.polygons.foreach_set("material_index", idx.astype(np.int32))
    me.update(); a = me.attributes.new("tono", "FLOAT", "POINT"); a.data.foreach_set("value", tono.astype(np.float32)); me.validate(); return me


def _tubo(p, q, r0, r1, seg=9):
    p, q = np.array(p, float), np.array(q, float); d = q - p; d /= np.linalg.norm(d); u = np.cross(d, (0, 1, .1)); u /= np.linalg.norm(u); v = np.cross(d, u)
    a = np.arange(seg) * 2 * np.pi / seg; c = np.cos(a)[:, None] * u + np.sin(a)[:, None] * v
    return np.vstack([p + c * r0, q + c * r1]), np.array([(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)])


def _arbol(i, lejos=False):
    """Árbol redondo del pueblo, pero con hojas: bolas de follaje llenas de hojitas sobre un tronco con ramas."""
    if ("a", i, lejos) in _A: return _A["a", i, lejos]
    r = np.random.default_rng(40 + i); bolas = [((0, 0, 7.6), 3.3)]
    for k in range(9):
        a = 2 * np.pi * k / 9 + r.uniform(-.3, .3); z = r.uniform(5.6, 9.4); d = 2.3 * math.sqrt(max(.1, 1 - ((z - 7.5) / 3.6) ** 2))
        bolas.append(((math.cos(a) * d, math.sin(a) * d, z), r.uniform(1.4, 2.0)))
    V, F, T, I, o = [], [], [], [], 0
    tb = [_tubo((0, 0, 0), (0, 0, 5.4), .62, .4)] + [_tubo((0, 0, 3.6 + .3 * k), (math.cos(k * 1.7) * 2, math.sin(k * 1.7) * 2, 6.4), .24, .1, 6) for k in range(4)] + [_tubo((math.cos(k * 1.25) * 1.05, math.sin(k * 1.25) * 1.05, -.05), (math.cos(k * 1.25) * .3, math.sin(k * 1.25) * .3, 1.0), .16, .2, 6) for k in range(5)]
    for v, f in tb: V.append(v); F.append(f + o); T.append(np.zeros(len(v))); I.append(np.zeros(len(f))); o += len(v)
    for c, R in bolas:
        n = int((60 if lejos else 430) * R * R / 2.2); p = r.normal(size=(n, 3)); p /= np.linalg.norm(p, axis=1)[:, None]; s = r.uniform(.72, 1.06, n)[:, None]
        cen = np.array(c) + p * R * s * (1, 1, .92); nor = p + r.normal(size=(n, 3)) * .45; nor /= np.linalg.norm(nor, axis=1)[:, None]
        u = np.cross(nor, r.normal(size=(n, 3))); u /= np.linalg.norm(u, axis=1)[:, None]; w = np.cross(nor, u); L = r.uniform(.22, .38, n)[:, None] * (2.3 if lejos else 1.12)
        q = np.stack([cen - u * L, cen + w * L * .48 + nor * .05, cen + u * L, cen - w * L * .48 + nor * .05], 1).reshape(-1, 3)
        V.append(q); F.append(np.arange(4 * n).reshape(-1, 4) + o); T.append(np.repeat(np.clip(.18 + .5 * (s[:, 0] - .72) / .34 + .16 * p[:, 2] + r.normal(size=n) * .13, 0, 1), 4)); I.append(np.ones(n)); o += 4 * n
        nu, nv = 10, 6; th = np.linspace(.15, np.pi - .15, nv); ph = np.arange(nu) * 2 * np.pi / nu                                        # relleno oscuro: que no se vea el cielo a través
        g = np.array([[math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)] for a in th for b in ph]) * R * .74 + np.array(c)
        V.append(g); F.append(np.array([(a * nu + b, a * nu + (b + 1) % nu, (a + 1) * nu + (b + 1) % nu, (a + 1) * nu + b) for a in range(nv - 1) for b in range(nu)]) + o); T.append(np.full(len(g), .02)); I.append(np.ones((nv - 1) * nu)); o += len(g)
    cols = (("#17400f", "#2f7a22", "#4f9c30", "#86c04a"), ("#1b4a12", "#3b8a28", "#62a838", "#98c955"), ("#123a14", "#276d28", "#418c34", "#74b04a"))[i % 3]
    _A["a", i, lejos] = _malla(f"arbol{i}", np.vstack(V), np.vstack(F), np.concatenate(T), [_corteza(), _hoja_mat(f"hoja{i}", cols)], np.concatenate(I)); return _A["a", i, lejos]


def _pino():
    if "p" in _A: return _A["p"]
    r = np.random.default_rng(5); v, f = _tubo((0, 0, 0), (0, 0, 9.4), .42, .06); V, F, T, I, o = [v], [f], [np.zeros(len(v))], [np.zeros(len(f))], len(v)
    n = 900; z = 1.5 + 8.4 * r.random(n) ** 1.25; R = (10.1 - z) / 8.6 * 3.0 * (.72 + .28 * np.abs(np.sin(z * 2.6))); a = r.random(n) * 2 * np.pi; d = np.stack([np.cos(a), np.sin(a), np.full(n, -.38)], 1); s = r.uniform(.25, .75, n)[:, None]
    p0 = np.stack([np.zeros(n), np.zeros(n), z], 1) + d * R[:, None] * s; p1 = p0 + d * R[:, None] * (1 - s); w = np.stack([-np.sin(a), np.cos(a), np.zeros(n)], 1) * r.uniform(.26, .46, n)[:, None]
    V.append(np.stack([p0 - w, p0 + w, p1 + w * .25, p1 - w * .25], 1).reshape(-1, 3)); F.append(np.arange(4 * n).reshape(-1, 4) + o); T.append(np.tile([.1, .1, .75, .75], n) * np.repeat(r.uniform(.6, 1.2, n), 4)); I.append(np.ones(n))
    _A["p"] = _malla("pino", np.vstack(V), np.vstack(F), np.concatenate(T), [_corteza(), _hoja_mat("aguja", ("#0c2a17", "#1f5a30", "#3c8048"), .2)], np.concatenate(I)); return _A["p"]


def _corteza():
    if "c" not in _A: _A["c"] = foto("corteza", "bark_brown_02", 2.2, None, 1.0, 1.25)
    return _A["c"]


def _pon(me, x, y, s, giro):
    ob = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(ob); ob.location = (x, y, 0); ob.scale = (s, s, s); ob.rotation_euler = (0, 0, giro)
    if math.hypot(x, y) > 60: ob.visible_shadow = False
    return ob


def arbol(self, x, y, s=1.0, i=0): _pon(_arbol(i % 3, math.hypot(x, y) > 42), x, y, s, x * 1.3 + y)
def pino(self, x, y, s=1.0): _pon(_pino(), x, y, s, x + y * 1.7)


PISOS = {"plaza_pueblo": [(-34.3, -31, 34.3, 34)], "parque_pueblo": [(-200, -2.7, 200, 4.5)], "calle": [(-200, -4.6, 200, 45), (-2.4, -16.2, 2.4, -4)]}      # donde NO crece pasto


def pasto(nombre, camaras):
    """Hojitas de pasto reales cerca de la cámara (parches que se repiten); más lejos queda la foto."""
    r = np.random.default_rng(9); P = 5.0; mallas = []
    m = _hoja_mat("pastito", ("#1f4d14", "#3f8a24", "#6cb03a", "#a9cf62"), .3)
    for k in range(6):                                                  # 0-2: cerca; 3-5: lejos, menos hojitas y más anchas
        n = 4200 if k < 3 else 800; p = r.random((n, 2)) * P - P / 2; h = r.uniform(.13, .34, n) * (1 + .35 * np.sin(p[:, 0] * 2.1 + k) * np.cos(p[:, 1] * 1.7)); a = r.random(n) * 2 * np.pi; w = r.uniform(.020, .038, n) * (1 if k < 3 else 2.8)
        d = np.stack([np.cos(a), np.sin(a)], 1); t = np.stack([-d[:, 1], d[:, 0]], 1); caida = (h * r.uniform(.2, .8, n))[:, None]; b = np.c_[p, np.full(n, -.01)]; dz = lambda q, z: np.c_[q, z]
        v = np.stack([b - dz(d * w[:, None], 0 * h), b + dz(d * w[:, None], 0 * h), b + dz(t * caida * .35 + d * w[:, None] * .7, h * .6), b + dz(t * caida * .35 - d * w[:, None] * .7, h * .6), b + dz(t * caida, h)], 1).reshape(-1, 3)
        i0 = np.arange(n)[:, None] * 5; f = np.vstack([i0 + (0, 1, 2), i0 + (0, 2, 3), i0 + (3, 2, 4)]); tn = np.tile([.0, .0, .45, .45, .85], n) * np.repeat(r.uniform(.75, 1.15, n), 5)
        mallas.append(_malla(f"pasto{k}", v, f, tn, [m]))
    base = nombre.replace("_noche", ""); no = PISOS.get("calle" if base.startswith("calle") else base)
    if no is None: return 0
    G, c = {}, 0
    for p, t in camaras:                                                 # celdas que caen delante de alguna cámara
        p, t = Vector(p), Vector(t); d = (t - p); d.z = 0; d.normalize()
        for i in range(-12, 13):
            for j in range(-12, 13):
                x, y = (round(p.x / P) + i) * P, (round(p.y / P) + j) * P; q = Vector((x - p.x, y - p.y, 0)); L = q.length
                if L < 7 or (L < 50 and q.dot(d) / L > .80): G[x, y] = min(L, G.get((x, y), 99))
    rg = random.Random(3); col = bpy.context.scene.collection
    for x, y in sorted(G):
        toca = [z for z in no if x + P / 2 > z[0] and x - P / 2 < z[2] and y + P / 2 > z[1] and y - P / 2 < z[3]]; me = mallas[rg.randrange(3) + (3 if G[x, y] > 19 else 0)]
        if any(x - P / 2 >= z[0] and x + P / 2 <= z[2] and y - P / 2 >= z[1] and y + P / 2 <= z[3] for z in toca): continue
        if toca:                                                         # parche del borde: se sacan las hojitas que pisan el camino
            n = len(me.vertices) // 5; v = np.empty(n * 15, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 5, 3); X, Y = v[:, 0, 0] + x, v[:, 0, 1] + y; ok = np.ones(n, bool)
            for z in toca: ok &= ~((X > z[0] - .06) & (X < z[2] + .06) & (Y > z[1] - .06) & (Y < z[3] + .06))
            v = v[ok]; n = len(v)
            if not n: continue
            tn = np.empty(len(me.vertices), np.float32); me.attributes["tono"].data.foreach_get("value", tn); i0 = np.arange(n)[:, None] * 5
            me = _malla("pasto_borde", v.reshape(-1, 3), np.vstack([i0 + (0, 1, 2), i0 + (0, 2, 3), i0 + (3, 2, 4)]), tn.reshape(-1, 5)[ok].ravel(), [m])
        ob = bpy.data.objects.new("pasto", me); col.objects.link(ob); ob.location = (x, y, 0); ob.visible_shadow = False; c += 1
        if not toca: ob.rotation_euler = (0, 0, rg.randrange(4) * math.pi / 2)
    return c


# ------------------------------------------------------------------ enganche con blender_render.py
def antes(lk):
    global _sky
    _sky, S.sky = S.sky, cielo
    noche = bool(lk.get("night"))
    if noche:
        lk["sun"] = dict(lk["sun"], energy=2.5, angle=1.2, color="#c4d4ff"); lk["ambient"] = dict(color="#7f90c8", strength=0.34)
    elif lk.get("sky"):
        lk["sun"] = dict(lk["sun"], energy=4.0, angle=0.9, color="#fff0d6"); lk["haze"] = dict(color="#c4d5e4", start=80.0, scale=260.0, max=0.5)
    K.Kit.arbol, K.Kit.pino = arbol, pino
    K.Kit.suelo = lambda self: S.plane("p_pasto", -700, -700, 700, 700, 0.0, foto("p_pasto", "leafy_grass", 11.0, "#4c8a2c", .6, contraste=.9, rough=.95))
    pd = K.piedra

    def piedra(*a, **k):
        m = pd(*a, **k); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
        tc = _n(nt, "ShaderNodeTexCoord"); mp = _n(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.16,) * 3; L(tc.outputs["Object"], mp.inputs[0])
        t = _n(nt, "ShaderNodeTexImage", image=_img("concrete_floor_02", "diff")); L(mp.outputs[0], t.inputs[0])
        nz = _n(nt, "ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .22; nz.inputs["Detail"].default_value = 5; L(tc.outputs["Object"], nz.inputs["Vector"])
        mr = _n(nt, "ShaderNodeMapRange"); L(nz.outputs[0], mr.inputs[0]); mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = .35, .7, .85, 1.12
        bw = _n(nt, "ShaderNodeRGBToBW"); L(t.outputs[0], bw.inputs[0]); m2 = _n(nt, "ShaderNodeMapRange"); L(bw.outputs[0], m2.inputs[0]); m2.inputs[1].default_value, m2.inputs[2].default_value, m2.inputs[3].default_value, m2.inputs[4].default_value = .1, .5, .75, 1.35
        c0 = b.inputs["Base Color"].links[0].from_socket
        L(_mezcla(nt, "MULTIPLY", 1.0, _mezcla(nt, "MULTIPLY", 1.0, c0, m2.outputs[0]), mr.outputs[0]), b.inputs["Base Color"])
        b2 = _n(nt, "ShaderNodeBump"); b2.inputs["Strength"].default_value, b2.inputs["Distance"].default_value = .35, .04; L(bw.outputs[0], b2.inputs["Height"]); L(b.inputs["Normal"].links[0].from_socket, b2.inputs["Normal"]); L(b2.outputs[0], b.inputs["Normal"])
        b.inputs["Roughness"].default_value = .7; return m
    K.piedra = piedra


def _cambia(m, nuevo):
    """Pone el material nuevo en todos los objetos que usaban el viejo."""
    for me in bpy.data.meshes:
        for i, x in enumerate(me.materials):
            if x == m: me.materials[i] = nuevo


def interior():
    M = bpy.data.materials
    for n, a in (("lg_tablas", ("wood_floor", 14.0, "#a8693c", .4, 1.0, 1.0, .32)), ("lg_a", ("plastered_wall", 9.0, "#7fb8ac", .5, 1.0, .5, .9)), ("lg_b", ("plastered_wall", 9.0, "#97cbbf", .5, 1.0, .5, .9)),
                 ("lg_alf", ("cotton_jersey", 7.0, "#b8423d", 1.0, 1.0, .9, 1)), ("lg_alf2", ("cotton_jersey", 7.0, "#dcc596", 1.0, 1.0, .9, 1)), ("lg_cort", ("cotton_jersey", 1.6, "#cf443b", 1.0, 1.0, .9, 1))):
        for m in [m for m in M if m.name.split(".")[0] == n]: _cambia(m, foto("real_" + n, *a))


def puerta():
    """Afuera de la puerta: cielo, pasto y vereda de verdad."""
    M = bpy.data.materials
    for n, a in (("prop_8fc7bb", ("plastered_wall", 9.0, "#7fb8ac", .5, 1.0, .5, .9)), ("prop_7cc45a", ("leafy_grass", 5.0, "#5a9a35", .8, 1.0, 1.0, .95)), ("prop_d8cdb8", ("concrete_floor_02", 6.0, "#cfc6b4", .5, 1.0, .8, .8))):
        for m in [m for m in M if m.name.split(".")[0] == n]: _cambia(m, foto("real_" + n, *a))
    for m in [m for m in M if m.name.split(".")[0] == "prop_a9d4f5"]:
        nt = m.node_tree; nt.nodes.clear(); L = nt.links.new; g = _n(nt, "ShaderNodeNewGeometry"); v = _n(nt, "ShaderNodeVectorMath", operation="SCALE"); L(g.outputs["Incoming"], v.inputs[0]); v.inputs["Scale"].default_value = -1
        ad = _n(nt, "ShaderNodeVectorMath", operation="ADD"); L(v.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = (0, 0, .28)
        e = _n(nt, "ShaderNodeTexEnvironment", image=bpy.data.images.load(CIELO, check_existing=True)); L(ad.outputs[0], e.inputs[0]); em = _n(nt, "ShaderNodeEmission"); em.inputs[1].default_value = 1.7; L(_mezcla(nt, "DARKEN", 1.0, e.outputs[0], (1.6, 1.6, 1.6, 1)), em.inputs[0]); o = _n(nt, "ShaderNodeOutputMaterial"); L(em.outputs[0], o.inputs[0])


def tela(rigs):
    """Trama de tela sobre la ropa y piel menos plástica. La cara no se toca."""
    for rig in rigs.values():
        for p, ob in rig["parts"].items():
            if p == "Head": continue
            for m in ob.data.materials:
                if m is None or m.get("tela"): continue
                m["tela"] = 1; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); L = nt.links.new
                tc = _n(nt, "ShaderNodeTexCoord"); mp = _n(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.55,) * 3; L(tc.outputs["Object"], mp.inputs[0])
                t = _n(nt, "ShaderNodeTexImage", image=_img("cotton_jersey", "diff"), projection="BOX", projection_blend=.1); L(mp.outputs[0], t.inputs[0]); bw = _n(nt, "ShaderNodeRGBToBW"); L(t.outputs[0], bw.inputs[0])
                nz = _n(nt, "ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.1; nz.inputs["Detail"].default_value = 2; nz.inputs["Distortion"].default_value = 1.4; L(tc.outputs["Object"], nz.inputs["Vector"])   # arrugas suaves
                b1 = _n(nt, "ShaderNodeBump"); b1.inputs["Strength"].default_value, b1.inputs["Distance"].default_value = .2, .2; L(nz.outputs[0], b1.inputs["Height"])
                b2 = _n(nt, "ShaderNodeBump"); b2.inputs["Strength"].default_value, b2.inputs["Distance"].default_value = .55, .03; L(bw.outputs[0], b2.inputs["Height"]); L(b1.outputs[0], b2.inputs["Normal"]); L(b2.outputs[0], b.inputs["Normal"])
                b.inputs["Roughness"].default_value = .82
                try: b.inputs["Sheen Weight"].default_value = .25
                except KeyError: pass


def polvo():
    """El polvo de los pies: nubecita suave y transparente en vez de pelotas blancas."""
    for m in [m for m in bpy.data.materials if m.name.startswith("puff")]:
        nt = m.node_tree; nt.nodes.clear(); L = nt.links.new; out = _n(nt, "ShaderNodeOutputMaterial"); df = _n(nt, "ShaderNodeBsdfDiffuse"); df.inputs[0].default_value = S.hexcol("#ddd0bb"); tr = _n(nt, "ShaderNodeBsdfTransparent"); mx = _n(nt, "ShaderNodeMixShader")
        lw = _n(nt, "ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; tc = _n(nt, "ShaderNodeTexCoord"); nz = _n(nt, "ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 4; L(tc.outputs["Object"], nz.inputs["Vector"])
        a = _n(nt, "ShaderNodeMath", operation="SUBTRACT"); a.inputs[0].default_value = 1; L(lw.outputs["Facing"], a.inputs[1]); p = _n(nt, "ShaderNodeMath", operation="POWER"); L(a.outputs[0], p.inputs[0]); p.inputs[1].default_value = 1.9
        q = _n(nt, "ShaderNodeMath", operation="MULTIPLY"); L(p.outputs[0], q.inputs[0]); g = _n(nt, "ShaderNodeMapRange"); L(nz.outputs[0], g.inputs[0]); g.inputs[1].default_value, g.inputs[2].default_value = .34, .8; L(g.outputs[0], q.inputs[1]); q.use_clamp = True
        L(q.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(df.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0]); m.surface_render_method = "BLENDED"


def despues(scene, lk, rigs, frames, data):
    noche = bool(lk.get("night")); s = data.get("set", "")
    n = pasto(s, {(tuple(round(v) for v in f["cam"]["pos"]), tuple(round(v) for v in f["cam"]["target"])) for f in frames[::6] + frames[-1:]})
    interior(); tela(rigs); polvo()
    if s.startswith("living"): puerta()
    for m in bpy.data.materials:                                          # vidrios que reflejan
        if m.name.startswith("p_vidrio") and not noche and m.node_tree.nodes.get("Principled BSDF"):
            b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = S.hexcol("#2c4a66"); b.inputs["Roughness"].default_value = .06; b.inputs["Emission Strength"].default_value = 0; b.inputs["Specular IOR Level"].default_value = .9
    if noche:                                                             # de noche las hojas no brillan solas
        for m in bpy.data.materials:
            if m.name.startswith(("pastito", "hoja", "aguja")): m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0
    e = scene.eevee
    if os.environ.get("REAL_RT", "1") == "1":
        e.use_raytracing = True; e.ray_tracing_method = "SCREEN"; o = e.ray_tracing_options; o.resolution_scale = "4"; o.trace_max_roughness = 0.0; o.use_denoise = True
        e.fast_gi_method = "GLOBAL_ILLUMINATION"; e.fast_gi_distance = 9.0; e.fast_gi_ray_count = 2; e.fast_gi_step_count = 8; e.fast_gi_resolution = "4"
    v = scene.view_settings; v.view_transform = "Khronos PBR Neutral"; v.look = "None"; v.exposure = float(os.environ.get("REAL_EXPO", 0.12 if lk.get("sky") else 0.45 if not noche else 0.6))
    print("MODO REAL: parches de pasto", n)
