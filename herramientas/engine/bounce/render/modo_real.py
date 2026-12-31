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
    L(_mezcla(nt, "MIX", 0.35, lim, (0.75, 0.75, 0.75, 1)), luz.inputs[0]); luz.inputs[1].default_value = 0.55 if lk.get("costa") else 0.95 if lk.get("haze") else 0.55      # adentro casi no entra luz de cielo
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
    m = _hoja_mat("pastito", ("#26401a", "#4a7030", "#769447", "#b3b873"), .3)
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


# ------------------------------------------------------------------ objetos reales (props.blend: Poly Haven, CC0)
def _props():
    if "props" not in _A:
        with bpy.data.libraries.load(DIR + "/props.blend") as (de, a): a.objects = list(de.objects)
        _A["props"] = {o.name.split(".")[0]: o for o in a.objects}
    return _A["props"]


def real(nombre, x, y, z=0.0, yaw=0.0, s=1.0, sombra=True):
    o = _props()[nombre].copy(); bpy.context.scene.collection.objects.link(o); o.rotation_mode = "XYZ"
    o.location, o.rotation_euler, o.scale = (x, y, z), (0, 0, math.radians(yaw)), (s if isinstance(s, tuple) else (s, s, s)); o.visible_shadow = sombra; return o


def arbol2(self, x, y, s=1.0, i=0):
    if math.hypot(x, y) > 42: return arbol(self, x, y, s, i)
    real("tree_small_02", x, y, 0, i * 97 + x * 13, .86 * s)


def farol(self, x, y, h=10.0, luz=True):
    real("street_lamp_01", x, y, 0, 90, h / 10.2)
    if self.night and luz: S.point((x, y + 1.2, h), "#ffb765", 1500.0, 0.6)


def banco(self, x, y, yaw=0.0): real("painted_wooden_bench", x, y + .4, 0, yaw + 180, (1.5, 1.25, 1.2))


def flores(self, rng, x0, x1, y0, y1, n):
    for _ in range(n): real(f"flower_gazania_{rng.randrange(3)}", rng.uniform(x0, x1), rng.uniform(y0, y1), 0, rng.uniform(0, 360), rng.uniform(1.6, 2.6), False)
    for _ in range(n // 5): real(f"shrub_03_{rng.randrange(3)}", rng.uniform(x0, x1), y0 + rng.uniform(0, 1.5), 0, rng.uniform(0, 360), rng.uniform(1.5, 2.3))


def pared(self, c):
    """Pared pintada vieja: el mismo color de la casa pero menos chillón, con suciedad abajo y chorreado."""
    if c in self.m: return self.m[c]
    import colorsys
    a = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]; h, l, st = colorsys.rgb_to_hls(*a); a = colorsys.hls_to_rgb(h, l * .93, st * .55); c2 = "#" + "".join("%02x" % round(v * 255) for v in a)
    m = foto("pared" + c, "distressed_painted_planks", 6.0, c2, .7, 1.0, 1.1, .75); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    tc = _n(nt, "ShaderNodeTexCoord"); sp = _n(nt, "ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sp.inputs[0]); mp = _n(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.9, .9, .09); L(tc.outputs["Object"], mp.inputs[0])
    nz = _n(nt, "ShaderNodeTexNoise"); nz.inputs["Detail"].default_value = 6; L(mp.outputs[0], nz.inputs["Vector"]); ch = _n(nt, "ShaderNodeMapRange"); L(nz.outputs[0], ch.inputs[0]); ch.inputs[1].default_value, ch.inputs[2].default_value, ch.inputs[3].default_value, ch.inputs[4].default_value = .35, .62, .72, 1.0
    ab = _n(nt, "ShaderNodeMapRange"); L(sp.outputs[2], ab.inputs[0]); ab.inputs[1].default_value, ab.inputs[2].default_value, ab.inputs[3].default_value, ab.inputs[4].default_value = .6, 4.5, .55, 1.0
    L(_mezcla(nt, "MULTIPLY", 1.0, _mezcla(nt, "MULTIPLY", 1.0, b.inputs["Base Color"].links[0].from_socket, ch.outputs[0]), ab.outputs[0]), b.inputs["Base Color"]); self.m[c] = m; return m


def casa(self, x, y, w, d, h, c, techo, yaw=0.0, frente="alero", puerta=0.0):
    """La casa de siempre más lo que tiene una casa de verdad: cortinas, canteros en las ventanas, plantas contra la pared, chimenea y caños."""
    _casa(self, x, y, w, d, h, c, techo, yaw, frente, puerta)
    if math.hypot(x, y) > 62: return
    B, cs, sn = self.B, math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); T = lambda p: (x + p[0] * cs - p[1] * sn, y + p[0] * sn + p[1] * cs, p[2]); f = d / 2; rg = random.Random(int(x * 7 + y)); n = max(2, int(w // 5))
    tela_ = self.m.setdefault("cortina", foto("cortina", "cotton_jersey", 3.0, "#efe6d2", 1.0, 1.0, .8, 1)); cano = S.mat("cano", "#8d9194", .4); lad = foto("ladrillo_ch", "red_brick", 4.0, None, .8)if os.path.exists(DIR + "/red_brick_diff.jpg") else self.siding("#a65b45")
    for j in range(max(1, int(h // 7))):
        for i in range(n):
            px = (i + .5) * w / n - w / 2; zc = 4.2 + j * 6.6
            if j == 0 and puerta is not None and abs(px - puerta * w) < 2.9: continue
            for l in (-1, 1): B.box(T((px + l * .98, f + .33, zc)), (.62, .06, 3.15), tela_, yaw)
            if (i + j) % 2 == 0: q = T((px, f + 1.0, zc - 2.55)); real("planter_box_01", *q, yaw, (1.15, .8, .75))
    k = (w / 2 + .35)
    for l in (-1, 1): B.box(T((l * k, f + .32, h / 2)), (.28, .28, h), cano, yaw)
    B.box(T((w * .24, -d * .12, h + 4.6)), (1.9, 1.9, 5.0), lad, yaw); B.box(T((w * .24, -d * .12, h + 7.2)), (2.3, 2.3, .4), self.base, yaw)
    px = -w / 2 + .8
    while px < w / 2 - .5:
        if puerta is None or abs(px - puerta * w) > 3.2: q = T((px, f + 1.2 + rg.uniform(-.2, .5), 0)); real(rg.choice(("shrub_04_0", "shrub_03_0", "shrub_03_1", "shrub_04_0")), *q, rg.uniform(0, 360), rg.uniform(1.7, 2.6))
        px += rg.uniform(1.1, 2.0)


def muebles():
    """El living con muebles de verdad y luz de tardecita: una lámpara cálida manda y el resto queda en penumbra."""
    Y = -23.0
    real("sofa_02", 0, Y + 3.2, 0, 0, 1.6); real("coffee_table_round_01", 0.5, Y + 8.0, .1, 0, 1.35); real("potted_plant_02", 7.3, Y + 2.0, 0, 30, 1.7); real("modern_arm_chair_01", -8.4, Y + 5.0, 0, 55, 1.5); real("painted_wooden_cabinet", -17.4, Y + 1.9, 0, 0, 1.5); real("potted_plant_04", -17.0, Y + 1.8, 5.33, 0, 1.7)
    for q, x, z, k in (("fancy_picture_frame_01", -4.6, 8.7, 2.35), ("hanging_picture_frame_02", 4.8, 8.9, 1.75), ("fancy_picture_frame_01", 18.5, 8.6, 2.35)):
        real(q, x, Y + .52, z - k * .72, 180, (k, 1, k))
    real("painted_wooden_cabinet", 17.2, Y + 1.9, 0, 0, 1.5); real("desk_lamp_arm_01", 16.8, Y + 1.8, 5.33, 200, 1.1); real("vintage_oil_lamp", 1.0, Y + 8.0, 2.08, 0, .8)
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "AREA": o.data.energy *= 1.0; o.data.color = (1.0, .84, .66)
    S.point((16.4, Y + 3.4, 8.0), "#ffa850", 1500.0, .7); S.point((-16.0, Y + 4, 9.0), "#ffa850", 900.0, .7)


# ------------------------------------------------------------------ enganche con blender_render.py
def antes(lk):
    global _sky
    _sky, S.sky = S.sky, cielo
    noche = bool(lk.get("night"))
    if noche:
        lk["sun"] = dict(lk["sun"], energy=1.5, angle=1.2, color="#a9c0ff"); lk["ambient"] = dict(color="#5f74b8", strength=0.26)
    elif lk.get("costa"): lk["haze"] = dict(color="#c9bfb8", start=70.0, scale=420.0, max=0.45)
    elif lk.get("sky"):
        lk["sun"] = dict(lk["sun"], energy=4.0, angle=0.9, color="#fff0d6"); lk["haze"] = dict(color="#c4d5e4", start=80.0, scale=260.0, max=0.5)
    global _casa
    _casa = K.Kit.casa; K.Kit.casa, K.Kit.siding = casa, pared
    K.Kit.arbol, K.Kit.pino, K.Kit.farol, K.Kit.banco, K.Kit.flores = arbol2, pino, farol, banco, flores
    lk["dof"] = ((18.0, 2.0), (10.0, 5.0), (5.5, 8.0))                    # fondo un poco desenfocado, como una cámara de verdad
    K.Kit.suelo = lambda self: S.plane("p_pasto", -700, -700, 700, 700, 0.0, foto("p_pasto", "leafy_grass", 11.0, "#567a38", .6, contraste=.9, rough=.95))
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
    for n, a in (("lg_tablas", ("wood_floor", 9.0, "#9a6238", .6, 1.0, 1.0, .32)), ("lg_a", ("plastered_wall", 9.0, "#7fb8ac", .5, 1.0, .5, .9)), ("lg_b", ("plastered_wall", 9.0, "#97cbbf", .5, 1.0, .5, .9)),
                 ("lg_alf", ("cotton_jersey", 7.0, "#b8423d", 1.0, 1.0, .9, 1)), ("lg_alf2", ("curly_teddy_checkered", 11.0, None, .9, 1.0, 1.0, 1)), ("lg_cort", ("cotton_jersey", 1.6, "#cf443b", 1.0, 1.0, .9, 1))):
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
    interior()
    if os.environ.get("REAL_TELA") == "1": tela(rigs)                    # los personajes quedan como en Roblox, salvo que se pida
    polvo()
    if s.startswith("living"): puerta(); muebles()
    for m in bpy.data.materials:                                          # vidrios que reflejan
        if m.name.startswith("p_vidrio") and not noche and m.node_tree.nodes.get("Principled BSDF"):
            b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = S.hexcol("#2c4a66"); b.inputs["Roughness"].default_value = .06; b.inputs["Emission Strength"].default_value = 0; b.inputs["Specular IOR Level"].default_value = .9
    if noche and lk.get("costa"):                                         # algunas ventanas prendidas
        import costa_kit as C
        for m in [m for m in bpy.data.materials if m.name.startswith("costa_vid")]:
            nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = S.hexcol("#ffb45e"); nt.links.new(C.rango(nt, C.ruido(nt, .16, 1), .50, .52, 0, 1.5), b.inputs["Emission Strength"])
    if noche or lk.get("costa"):                                          # de noche (y con sol bajo) las hojas no brillan solas
        for m in bpy.data.materials:
            if m.name.startswith(("pastito", "hoja", "aguja")): m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0
    e = scene.eevee
    if os.environ.get("REAL_RT", "1") == "1":
        e.use_raytracing = True; e.ray_tracing_method = "SCREEN"; o = e.ray_tracing_options; o.resolution_scale = "4"; o.trace_max_roughness = 0.25 if lk.get("costa") else 0.0; o.use_denoise = True
        e.fast_gi_method = "GLOBAL_ILLUMINATION"; e.fast_gi_distance = 9.0; e.fast_gi_ray_count = 2; e.fast_gi_step_count = 8; e.fast_gi_resolution = "4"
    v = scene.view_settings; v.view_transform = "Khronos PBR Neutral"; v.look = "None"; v.exposure = float(os.environ.get("REAL_EXPO", 0.12 if lk.get("sky") else 0.45 if not noche else 0.6))
    print("MODO REAL: parches de pasto", n)
