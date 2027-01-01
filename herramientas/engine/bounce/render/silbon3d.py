"""El Silbón: modelo "El Silbón Model" de JoshVW (CC BY 4.0) con esqueleto, pintura, costillas, pelo, parches y bolsa de huesos agregados.
Uso: prop "silbon#archivo.json:clave". El archivo tiene {clave: [pose por cuadro]}; cada pose es un dict de ángulos (ver POSE). Mira a +y, pies en z=0, mide 10.5.
Sin dato queda en la pose de descanso. "saco_huesos" es la bolsa sola y "parlante" el parlante."""
import json, math, random
import bpy
from mathutils import Matrix, Vector as V, noise
from bromas3d import _caja, _mat, _ob, _eje, _malla, _lathe, _bola, _glb, _hex
from noquis3d import _key
from silbon_huesos import HUESOS, POSE, ESC, giros, base
rad = math.radians; C_ = {}
def _pintado(n, rough, bulto, esc=3.2, mezcla=.35):
    """Material que usa el color pintado en la malla, con manchas y relieve fino."""
    if n in C_: return C_[n]
    m = C_[n] = bpy.data.materials.new("si_" + n); m.use_nodes = True; nt = m.node_tree; b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); L, N = nt.links.new, nt.nodes.new
    at = N("ShaderNodeAttribute"); at.attribute_name = "col"; tc = N("ShaderNodeTexCoord"); no = N("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = esc; no.inputs["Detail"].default_value = 7; L(tc.outputs["Object"], no.inputs["Vector"])
    r = N("ShaderNodeMapRange"); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .3, .7, 1 - mezcla, 1 + mezcla; L(no.outputs[0], r.inputs[0])
    v = N("ShaderNodeVectorMath"); v.operation = "SCALE"; L(at.outputs["Color"], v.inputs[0]); L(r.outputs[0], v.inputs["Scale"]); L(v.outputs[0], b.inputs["Base Color"])
    bu = N("ShaderNodeBump"); bu.inputs["Strength"].default_value = bulto; bu.inputs["Distance"].default_value = .12; L(no.outputs[0], bu.inputs["Height"]); L(bu.outputs[0], b.inputs["Normal"]); b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = .35; return m


def _pinta(me, fn):
    a = me.color_attributes.get("col") or me.color_attributes.new("col", "FLOAT_COLOR", "POINT")
    for v, n in zip(me.vertices, a.data): n.color = (*fn(v.co, v.normal), 1)


def _sm(a, b, x): u = min(1, max(0, (x - a) / (b - a))); return u * u * (3 - 2 * u)
def _mx(a, b, t): return tuple(p + (q - p) * t for p, q in zip(a, b))


def _pesos(co):
    """Peso de cada hueso según dónde está el punto (la figura está en T)."""
    x, y, z = co; s = "d" if x > 0 else "i"; ax = abs(x); W = {}
    if z > 7.2 and ax > 1.9 and z < 10:                                                     # brazo
        h = _sm(1.9, 3.3, ax); c = _sm(6.4, 7.6, ax); m = _sm(11.0, 11.8, ax); W = {"pecho": 1 - h, "brazo_" + s: h * (1 - c), "ante_" + s: h * c * (1 - m), "mano_" + s: h * c * m}
    elif z < .6:                                                                           # piernas
        h = _sm(.6, -2.2, z) if z > -2.2 else 1.0; h = 1 - _sm(-2.2, .6, z); r = 1 - _sm(-7.9, -6.5, z); t = 1 - _sm(-14.0, -13.2, z); k = _sm(-.35, .35, abs(x)) if z > -2 else 1
        W = {"cadera": 1 - h, "muslo_" + s: h * (1 - r), "pierna_" + s: h * r * (1 - t), "pie_" + s: h * r * t}
    else: a, b = _sm(1.2, 3.0, z), _sm(4.6, 6.6, z); W = {"cadera": 1 - a, "panza": a * (1 - b), "pecho": a * b}
    return {k: w for k, w in W.items() if w > .002}


def _viste(ob, arm, fn):
    for h in HUESOS: ob.vertex_groups.new(name=h)
    for v in ob.data.vertices:
        for h, w in fn(v.co).items(): ob.vertex_groups[h].add([v.index], w, "REPLACE")
    ob.modifiers.new("esq", "ARMATURE").object = arm


def _tira(P, r, mat, lados=8, afina=False):
    P = [V(p) for p in P]; vs, fs = [], []; n = len(P)
    for i, p in enumerate(P):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); u = d.cross(V((.13, .31, .94))).normalized(); w = d.cross(u); q = r(i / (n - 1)) if callable(r) else r * (1 - .9 * (i / (n - 1)) if afina else 1)
        vs += [p + (u * math.cos(6.2832 * k / lados) + w * math.sin(6.2832 * k / lados)) * q for k in range(lados)]
    for j in range(n - 1): fs += [(j * lados + i, j * lados + (i + 1) % lados, (j + 1) * lados + (i + 1) % lados, (j + 1) * lados + i) for i in range(lados)]
    fs += [tuple(range(lados))[::-1], tuple((n - 1) * lados + i for i in range(lados))]; return _malla("tira", vs, fs, mat)


def _hueso(mat, l=1.6, r=.13):
    """Hueso suelto: caño con dos nudos en cada punta."""
    from mathutils import Matrix as M; import bmesh
    bm = bmesh.new(); me = _lathe("h", [(1e-3, -l / 2), (r, -l / 2), (r * .8, 0), (r, l / 2), (1e-3, l / 2)], mat, 12); bm.from_mesh(me)
    for z in (-1, 1):
        for s in (-1, 1): bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r * 1.55, matrix=M.Translation((s * r * 1.15, 0, z * l / 2)))
    me = bpy.data.meshes.new("hueso"); bm.to_mesh(me); bm.free(); me.materials.append(mat); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); return me


def _calavera(g, mat, osc, r=.62):
    _ob(_bola("calav", mat, r), g, sc=(.92, 1.08, .98)); _ob(_bola("mand", mat, r * .62), g, (0, r * .55, -r * .62), sc=(1, .8, .8))
    for s in (-1, 1): _ob(_bola("cuenca", osc, r * .27), g, (s * r * .37, r * .93, -r * .02), sc=(1, .5, 1.1))
    _ob(_bola("nariz", osc, r * .12), g, (0, r * 1.06, -r * .32), sc=(.8, .5, 1.3))
    for i in range(-2, 3): _ob(_bola("dte", osc, r * .035), g, (i * r * .15, r * 1.03, -r * .68), sc=(1, 1, 3.4))


def _parche(g, loc, rot, t, col, hilo):
    """Parche cosido: paño con puntadas alrededor."""
    e = _eje(g, loc); e.rotation_euler = [rad(a) for a in rot]; w, h = t; m = _pintado("tela", .9, .5, 9, .25); n = 7
    me = _malla("parche", [((i / (n - 1) - .5) * w, .03 - .22 * ((i / (n - 1) - .5) ** 2 + (j / (n - 1) - .5) ** 2), (j / (n - 1) - .5) * h) for j in range(n) for i in range(n)], [(j * n + i + 1, j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1) for j in range(n - 1) for i in range(n - 1)], m); _pinta(me, lambda c, q: _hex(col)); _ob(me, e)
    for i in range(6):
        u = (i + .5) / 6 - .5
        for a, b, r in ((u * w, .5 * h, 0), (u * w, -.5 * h, 0), (.5 * w, u * h, 90), (-.5 * w, u * h, 90)): _ob(_tira([(0, 0, -.11), (0, .05, 0), (0, 0, .11)], .025, hilo, 6), e, (a, -.02, b), (0, r + 8 * (-1) ** i, 0))
    return e


def _saco(padre, abierto=False, huesos=True):
    """Bolsa de arpillera remendada (modelo original), con huesos que asoman. Base en z=0; mide unos 8.5 en medidas del modelo."""
    g = _eje(padre); me = _glb("../monstruos/silbon")["Sack_sack1_0"].copy(); me.transform(Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation((7.49, 1.0, 14.49))); hi = _mat("hilo_si", "#d8c9a4", .8); R = random.Random(4)
    for v in me.vertices:
        c = v.co; k = 1.34 * (1 - .25 * _sm(5.2, 7, c.z)); c.x *= k; c.y = c.y * k * 1.06
        if c.z > 6.2: u = min(1, (c.z - 6.2) / 2.2); c.y *= 1 - .8 * u; c.z = 6.2 + (c.z - 6.2) * .55; c.x *= 1 + (1.0 if abierto else .25) * u; c.y *= 1 + (1.5 if abierto else 0) * u
        q = noise.noise(c * .55) * .28; c.x += q * (1 if c.x > 0 else -1); c.y += q * .8 * (1 if c.y > 0 else -1)
    me.materials.clear(); me.materials.append(_pintado("arpillera", .95, .45, 7, .18)); me.update(); a, b = _hex("#a8957a"), _hex("#6b5b47"); _pinta(me, lambda c, n: _mx(b, a, _sm(0, 3.2, c.z) * (.75 + .5 * noise.noise(c * .8)))); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); _ob(me, g)
    _parche(g, (-.9, 2.18, 4.1), (-4, 0, 6), (1.7, 1.7), "#7d6a52", hi); _parche(g, (1.15, 2.22, 2.2), (2, 0, -8), (1.3, 1.5), "#b49d77", hi); _parche(g, (.5, -2.2, 3.4), (4, 0, 180), (1.8, 1.7), "#7d6a52", hi)
    _ob(_tira([(.1, 2.42, 5.6), (.2, 2.5, 4.9), (.05, 2.5, 4.2)], .05, hi, 6), g); m, o = _mat("hueso_si", "#e6dcc2", .5), _mat("hueso_osc", "#1a1512", .8)
    if huesos:
        for i in range(9): _ob(_hueso(m, 2.5 + R.random(), .17), g, (R.uniform(-.75, .75), R.uniform(-.5, .5), 6.9 + R.uniform(0, .5)), (R.uniform(-34, 34), R.uniform(-40, 40), R.uniform(0, 180)))
        c = _eje(g, (.25, .55, 7.5)); c.rotation_euler = (rad(-10), rad(14), rad(-12)); _calavera(c, m, o, .78)
    return g


def saco_huesos(k): g = _saco(k.root, "abierto" in str(k.arg), "vacio" not in str(k.arg)); g.scale = (ESC,) * 3


def parlante(k):
    """Parlante de fiesta con luces: 2.6 de ancho, 1.9 de alto. Los conos laten (dato: cuadros por golpe)."""
    g = k.root; ne, go, al = _mat("parl", "#15161a", .45), _mat("goma_p", "#050506", .7), _mat("alu_p", "#b9bec8", .25); k.box((2.7, 1.1, 1.7), (0, 0, .85), "#15161a", bevel=.18); P = float(k.arg or 9.9)
    for s, col in ((-1, "#ff2fa8"), (1, "#22d3ff")):
        _ob(_lathe("aro", [(.48, 0), (.66, 0), (.69, .06), (.64, .12), (.5, .1)], _mat("aro" + col, col, .3, 5), 40), g, (s * .74, .54, .82), (-90, 0, 0)); c = _ob(_lathe("cono", [(1e-3, .02), (.17, .05), (.19, 0), (.46, .11), (.5, .08)], go, 40), g, (s * .74, .55, .82), (-90, 0, 0))
        for f in range(0, 200, 2): u = (f % P) / P; _key(c, f + 1, None, None, 1 + .14 * math.exp(-u * 5))
    _ob(_tira([(-1.0, 0, 1.68), (-.95, 0, 2.05), (-.6, 0, 2.16), (.6, 0, 2.16), (.95, 0, 2.05), (1.0, 0, 1.68)], .09, al, 12), g)
    for i in range(5): _ob(_bola("luz_p", _mat("lucp%d" % (i % 3), ("#ffe14a", "#55ff7a", "#ff5a4a")[i % 3], .3, 4), .07, 12), g, (-.4 + .2 * i, .57, 1.5))


def silbon(k):
    arg = str(k.arg or ""); poses = json.load(open(arg.rsplit(":", 1)[0]))[arg.rsplit(":", 1)[1]] if ":" in arg else [dict(trp=0)]
    sin_saco = poses[0].get("sin_saco"); G = _glb("../monstruos/silbon"); sube = _eje(k.root); g = _eje(sube); g.scale = (ESC,) * 3; gira = Matrix.Rotation(math.pi, 4, "Z")
    ad = bpy.data.armatures.new("silbon"); arm = bpy.data.objects.new("silbon_esq", ad); bpy.context.scene.collection.objects.link(arm); arm.parent = g; vl = bpy.context.view_layer; vl.objects.active = arm; arm.select_set(True); bpy.ops.object.mode_set(mode="EDIT")
    for h, (a, b, p) in HUESOS.items():
        e = ad.edit_bones.new(h); e.head, e.tail = a, b
        if p: e.parent = ad.edit_bones[p]
    bpy.ops.object.mode_set(mode="OBJECT"); arm.select_set(False); arm.hide_render = True
    gris, osc, cla, pal, can, can2 = (_hex(c) for c in ("#8f8f90", "#4b4c52", "#b5b3ad", "#c9c5ba", "#3d2c24", "#241914")); piel, tela = _pintado("piel", .55, .22, 1.9, .16), _pintado("tela", .9, .5, 9, .25)
    def pieza(n, fn, mat, pinta, pesos, corta=None):
        me = G[n].copy(); me.transform(gira)
        if corta is not None:
            import bmesh
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, corta), plane_no=(0, 0, 1), clear_outer=True); bm.to_mesh(me); bm.free()
        for v in me.vertices: v.co = fn(v.co)
        me.materials.clear(); me.materials.append(mat); me.polygons.foreach_set("material_index", [0] * len(me.polygons)); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.update(); _pinta(me, pinta); o = _ob(me, g); _viste(o, arm, pesos); return o
    # torso: la remera del modelo se vuelve piel, con la panza chupada y el pecho marcado; las mangas quedan dentro del brazo
    def torso(c):
        ax = abs(c.x); m = _sm(2.8, 5.2, ax)
        if c.z > 7 and ax > 2.8: c.y = -.75 + (c.y + .75) * (1 - .30 * m); c.z = 8.98 + (c.z - 8.98) * (1 - .30 * m); return c
        if c.z < 1.6: q_ = (1.6 - c.z); c.z -= q_ * .9; c.x *= 1 - .22 * q_; c.y *= 1 - .42 * q_
        u = _sm(7.5, 3.4, c.z) if c.z < 3.4 else 1 - _sm(3.4, 7.5, c.z); w = 1 - .34 * u * _sm(-.5, 1.6, c.z); c.x *= w * .96
        if c.y > 0: c.y *= 1 - .45 * u * _sm(0, 2, c.z)
        return c
    def p_torso(c, n):
        t = .5 + .5 * noise.noise(c * .6); q = _mx(gris, cla, .5 * t); q = _mx(q, osc, .75 * (1 - _sm(4.9, 6.0, c.z)) * _sm(0, 1.0, c.y) * _sm(1.5, 3, c.z)); return _mx(q, osc, .45 * _sm(.2, 1, -n.z))
    tor = pieza("shirt_hat_shirt_0", torso, piel, p_torso, _pesos)
    def brazo(c): ax = abs(c.x); r = .86 + .30 * math.exp(-((ax - 7.0) / .55) ** 2) + .16 * math.exp(-((ax - 11.4) / .4) ** 2); r = r * (.66 + .52 * _sm(4.1, 5.1, ax) - .10 * _sm(5.4, 6.4, ax)); c.y = -.75 + (c.y + .75) * r; c.z = 8.98 + (c.z - 8.98) * r; return c
    def p_brazo(c, n): ax = abs(c.x); q = _mx(gris, cla, .6 * (.5 + .5 * noise.noise(c * .7))); q = _mx(q, pal, .6 * math.exp(-((ax - 7) / .6) ** 2)); q = _mx(q, osc, .55 * math.exp(-((ax - 4.9) / .9) ** 2) * _sm(0, 1, -n.z)); return _mx(q, osc, .85 * _sm(13.3, 14.3, ax))
    pieza("arms_arms5_0", brazo, piel, p_brazo, _pesos)
    HEM = lambda c: -9.6 + .9 * noise.noise(V((c.x * 2.2, c.y * 2.2, 1.7))) + .5 * math.sin(math.atan2(c.y + .2, abs(c.x) - 1.2) * 7)
    def pier(c):
        s = 1 if c.x > 0 else -1; cx, cy = 1.2 * s, -.62
        if c.z > -13.2: r = .84 + .2 * math.exp(-((c.z + 7.2) / .7) ** 2); c.x = cx + (c.x - cx) * r; c.y = cy + (c.y - cy) * r
        return c
    pieza("legs_legs_shorts_0", pier, piel, lambda c, n: _mx(_mx(gris, cla, .6 * (.5 + .5 * noise.noise(c * .7))), osc, .6 * (1 - _sm(-14.6, -13.4, c.z)) * _sm(1.5, 2.9, c.y)), _pesos, -7.6)
    # pantalón roto: el short del modelo estirado hasta media pierna, con flecos
    def pant(c):
        if c.z < -2.2: u = (-2.2 - c.z) / 2.58; s = 1 if c.x > 0 else -1; c.z = -2.2 - u * 7.0; c.x = 1.2 * s + (c.x - 1.0 * s) * (1 - .10 * u); c.y = -.52 + (c.y + .38) * (1.12 - .05 * u)
        if c.z < -8.9: c.z += .75 * math.sin(math.atan2(c.y + .52, c.x - (1.2 if c.x > 0 else -1.2)) * 6 + c.x) * (1 if c.z < -9.05 else .4)
        q = .12 * noise.noise(c * V((.9, .9, 1)).length / max(.01, c.length)) if c.length else 0; d = .10 * math.sin(c.z * 2.3 + 2 * math.sin(c.x * 2)); c.x += d * (.5 if c.x > 0 else -.5); c.y += d * .6; return c
    pa = pieza("shorts_legs_shorts_0", pant, tela, lambda c, n: _mx(_mx(can, can2, .6 * (.5 + .5 * noise.noise(c * .9))), can2, .7 * (1 - _sm(-9.2, -7.6, c.z))), _pesos); so = pa.modifiers.new("g", "SOLIDIFY"); so.thickness = .1
    # cabeza
    cab = bpy.data.objects.new("cab", None); bpy.context.scene.collection.objects.link(cab); cab.parent = arm; cab.parent_type = "BONE"; cab.parent_bone = "cabeza"; bpy.context.view_layer.update(); cab.matrix_world = g.matrix_world.copy()
    def enhueso(h):
        e = bpy.data.objects.new("en_" + h, None); bpy.context.scene.collection.objects.link(e); e.parent = arm; e.parent_type = "BONE"; e.parent_bone = h; b = ad.bones[h]; e.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted(); return e
    bpy.data.objects.remove(cab); cab = enhueso("cabeza"); pec = enhueso("pecho"); mus = enhueso("muslo_i"); cad = enhueso("cadera")
    def p_cab(c, n):
        q = _mx(gris, cla, .7 * (.5 + .5 * noise.noise(c * 1.1))); ax = abs(c.x); d = math.hypot((ax - .40) / .46, (c.z - 11.97) / .40); q = _mx(q, _hex("#15151a"), (1 - _sm(.65, 1.35, d)) * _sm(.3, .8, c.y)); q = _mx(q, osc, .9 * (1 - _sm(.4, 1.2, math.hypot((ax - .78) / .38, (c.z - 11.0) / .55))) * _sm(.1, .6, c.y)); return _mx(q, osc, .5 * (1 - _sm(10.0, 10.9, c.z)))
    def caraf(c):
        ax = abs(c.x); d = math.hypot((ax - .78) / .45, (c.z - 11.0) / .6); c.x *= 1 - .20 * math.exp(-d * d) * (c.y > -.2)
        if c.z < 10.9 and c.y > .2: c.z -= .22 * _sm(.2, 1.2, c.y)
        return c
    hc = lambda c: {"cabeza": _sm(9.9, 10.7, c.z), "cuello": 1 - _sm(9.9, 10.7, c.z)}
    pieza("head_head1_0", caraf, piel, p_cab, hc); oj, pu, br = _mat("ojo_si", "#e9e6da", .2, .55), _mat("pup_si", "#050505", .15), _mat("brillo_si", "#ffffff", .2, 6)
    for s in (-1, 1): _ob(_bola("ojo", oj, .29), cab, (.39 * s, .80, 11.97)); _ob(_bola("pup", pu, .105), cab, (.385 * s, 1.055, 11.95), sc=(1, .5, 1)); _ob(_bola("br", br, .03, 10), cab, (.385 * s - .04, 1.11, 12.0))
    for s in (-1, 1): _ob(_bola("parp", piel, .33), cab, (.39 * s, .79, 12.10), (-24, s * 14, 0), (1.05, 1.0, .58)); _pinta(cab.children[-1].data, lambda c, n: osc)
    bo = _ob(_lathe("labio", [(.07, -.02), (.16, -.05), (.20, .03), (.13, .12), (.07, .07)], piel, 24), cab, (0, 1.20, 10.72), (-84, 0, 0)); _pinta(bo.data, lambda c, n: _hex("#5d5a5c")); hu = _ob(_bola("hueco", pu, .10), cab, (0, 1.22, 10.72), sc=(1, .6, 1))
    pm, r = _mat("pelo_si", "#1b1517", .55), random.Random(7)                                # mechones largos y finitos
    for i in range(46):
        a = r.uniform(38, 322); q = rad(a); x, y = 1.06 * math.sin(q), .05 + 1.12 * math.cos(q); l = r.uniform(2.3, 4.3); _ob(_tira([(x, y, 12.6), (x * 1.14, y * 1.12, 12.0), (x * 1.2 + r.uniform(-.1, .1), y * 1.15, 12 - l * .5), (x * 1.15 + r.uniform(-.25, .25), y * 1.1 + r.uniform(-.1, .1), 12 - l)], r.uniform(.05, .10), pm, 6, True), cab)
    for i in range(9): x = r.uniform(-.2, .2); _ob(_tira([(x, 1.08, 10.25), (x * 1.3, 1.16, 9.9), (x * 1.5, 1.1, 9.5 - r.random() * .5)], .04, pm, 5, True), cab)
    me = G["hat_hat_shirt_0"].copy(); me.transform(gira); cu, cb = _hex("#3b2b26"), _hex("#211716")
    for v in me.vertices: c = v.co; d = math.hypot(c.x, c.y + .2); k_ = 1.22 + .14 * _sm(1.5, 2.3, d); c.x *= k_; c.y = -.2 + (c.y + .2) * k_ * .97; c.z += .28 * math.sin(math.atan2(c.y, c.x) * 2 + .6) * _sm(1.5, 3.3, d) + (.75 * _sm(12.75, 14, c.z)) + .42 * _sm(.6, 3, c.y)
    me.materials.clear(); me.materials.append(_pintado("sombrero", .65, .3, 2.5, .2)); me.update(); _pinta(me, lambda c, n: _mx(cu, cb, .7 * (.5 + .5 * noise.noise(c * .9)))); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); _ob(me, cab, (0, 0, .12)); hi = _mat("hilo_si", "#d8c9a4", .8)
    T = [v.co for v in me.vertices]; zb = 12.98; Rb = [max([math.hypot(c.x, c.y + .1) for c in T if abs(c.z - zb - .25) < .35 and abs((math.atan2(c.y + .1, c.x) - 6.2832 * i / 32 + math.pi) % 6.2832 - math.pi) < .25 and math.hypot(c.x, c.y) < 2.1] or [1.6]) + .05 for i in range(32)]
    _ob(_malla("cinta", [(Rb[i] * math.cos(6.2832 * i / 32), -.1 + Rb[i] * math.sin(6.2832 * i / 32), zb + h) for h in (0, .32) for i in range(32)], [(i, (i + 1) % 32, 32 + (i + 1) % 32, 32 + i) for i in range(32)], _mat("cinta_si", "#120c0c", .6)), cab)
    fr = lambda x, z: max([c.y for c in T if abs(c.x - x) < .28 and abs(c.z - z) < .28] or [1.1]) + .03
    for i in range(5): x = -.15 + .17 * i; _ob(_tira([(x, fr(x, 13.75), 13.7), (x + .03, fr(x, 14.1), 14.15)], .03, hi, 6), cab, (0, 0, .12))
    for s in (-1, 1): _ob(_tira([(s * 1.15, .25, 12.6), (s * .98, .55, 11.3), (s * .55, 1.0, 10.1), (0, 1.15, 9.1 - .1)], .035, _mat("cordel", "#1a1210", .7), 6), cab)
    # costillas, esternón y cicatrices: siguen la superficie del torso
    co_, ci = _mat("cost_si", "#a19f9b", .55), _mat("cicatriz", "#6a1517", .5)
    from mathutils.bvhtree import BVHTree
    bv = BVHTree.FromPolygons([v.co.copy() for v in tor.data.vertices], [tuple(q.vertices) for q in tor.data.polygons])
    def sup(z, a): h = bv.ray_cast(V((0, -.1, z)), V((math.sin(a), math.cos(a), 0)))[0]; return h if h is not None else V((1.5 * math.sin(a), 1.2 * math.cos(a), z))
    for i in range(6):
        z0 = 8.0 - .62 * i
        for s in (-1, 1): L = [sup(z0 - .75 * u ** 1.3 + (.25 if u < .2 else 0), rad(9 + 66 * (1 - u))) for u in [j / 10 for j in range(11)]]; L = [V((q.x * s * .985, q.y * .985 - .02, q.z)) for q in L]; _ob(_tira(L, lambda u: .16 * (.25 + .75 * math.sin(math.pi * min(1, .12 + u)) ** .5), co_, 8), pec)
        if 0 < i < 6:                                                                     # tajos rojos entre costilla y costilla
            for s in (-1, 1): L = [sup(z0 + .30 - .75 * u ** 1.3, rad(9 + 66 * (1 - u))) for u in [(.18 + .1 * (i % 2)) + j / 10 * .55 for j in range(11)]]; _ob(_tira([(q.x * s, q.y - .015, q.z) for q in L], lambda u: .01 + .10 * math.sin(math.pi * u), ci, 8), pec)
    _ob(_tira([(0, sup(z, 0).y - .05, z) for z in (8.5, 7.5, 6.5, 5.4)], .17, co_, 8), pec)
    for s in (-1, 1): _ob(_tira([(q.x * s, q.y - .05, q.z) for q in (sup(8.75, rad(2)), sup(8.95, rad(28)), sup(9.1, rad(50)), sup(9.2, rad(66)))], .15, co_, 8), pec)
    for i in range(7): z = 8.2 - .55 * i; s = (-1) ** i; _ob(_tira([(-1.5 * s, sup(z, math.pi).y * .93, z), (0, sup(z, math.pi).y - .03, z - .35), (1.4 * s, sup(z, math.pi).y * .93, z - .8)], .09, ci, 6), pec)
    _parche(mus, (-1.25, .46, -5.2), (-3, 0, 4), (1.15, 1.35), "#6b5442", hi); _ob(_tira([(1.95 * math.sin(a), -.25 + 1.22 * math.cos(a), .75 + .08 * math.sin(3 * a)) for a in [6.2832 * i / 24 for i in range(25)]], .13, _mat("soga", "#8a7147", .9), 8), cad)
    for x in (-.25, .15): _ob(_tira([(x, 1.0, .7), (x * 1.6, 1.2, -.2), (x * 2.2, 1.1, -1.4)], .1, _mat("soga", "#8a7147", .9), 8), cad)
    for i, x in enumerate((-1.3, -.85, 1.0)): _ob(_hueso(_mat("hueso_si", "#e6dcc2", .5), 1.3, .1), cad, (x, 1.0, -.05), (6, 12 * (-1) ** i, 20))
    if not sin_saco:
        sa = _eje(pec, (.5, -4.1, 1.2)); sa.scale = (1.0,) * 3; sa.rotation_euler = (rad(10), rad(-9), 0); _saco(sa); _ob(_tira([(1.3, -3.2, 7.4), (1.75, -2.0, 9.8), (1.75, -.9, 10.42), (1.72, .1, 10.1)] + [(q.x, q.y + .1, q.z) for q in (sup(9.0, rad(48)), sup(8.0, rad(30)), sup(7.0, rad(10)), sup(6.0, rad(-14)), sup(5.0, rad(-42)), sup(4.1, rad(-75)))] + [(-1.7, -1.5, 3.4), (-1.2, -2.7, 3.0)], .24, _pintado("arpillera", .95, .45, 7, .18), 10), pec); _pinta(pec.children[-1].data, lambda c, n: _hex("#8a7860"))
    for h in HUESOS: arm.pose.bones[h].rotation_mode = "QUATERNION"
    M0 = {h: ad.bones[h].matrix_local.to_3x3() for h in HUESOS}; ant = {}
    for f, p in enumerate(poses):
        for h, R in giros(p).items():
            b = arm.pose.bones[h]; q = (M0[h].inverted() @ Matrix(R.tolist()) @ M0[h]).to_quaternion()
            if h in ant and ant[h].dot(q) < 0: q.negate()
            ant[h] = q; b.rotation_quaternion = q
            if len(poses) > 1: b.keyframe_insert("rotation_quaternion", frame=f + 1)
        z = base(p) * ESC + {**POSE, **p}["salto"]; w = {**POSE, **p}["silba"]
        if len(poses) > 1: _key(sube, f + 1, (0, 0, z)); _key(bo, f + 1, None, None, (1.0 + .7 * w, .8 + 1.2 * w, .7 + 1.5 * w)); _key(hu, f + 1, None, None, (.5 + 1.3 * w, .6 + .9 * w, .25 + 1.8 * w))
        else: sube.location = (0, 0, z)


BUILDERS = dict(silbon=silbon, saco_huesos=saco_huesos, parlante=parlante)


# ------------------------------------------------------------------ niebla, luces, árbol y perros
def niebla(k):
    """Bancos de niebla baja: capas paradas casi transparentes que se corren despacio. Dato: densidad."""
    d = float(k.arg or .5)
    for i, y in enumerate((-15, -10.5, -6.5, -2.6)):
        m = bpy.data.materials.new("niebla%d" % i); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; nt.nodes.clear(); ou, mx, tr, em = N("ShaderNodeOutputMaterial"), N("ShaderNodeMixShader"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeEmission")
        em.inputs[0].default_value = (*_hex("#8ea3c8"), 1); em.inputs[1].default_value = .42; tc, mp, no, se = N("ShaderNodeTexCoord"), N("ShaderNodeMapping"), N("ShaderNodeTexNoise"), N("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], mp.inputs[0]); L(mp.outputs[0], no.inputs[0]); L(tc.outputs["Object"], se.inputs[0])
        mp.inputs["Scale"].default_value = (.10, .1, .24); no.inputs["Scale"].default_value = 1.0; no.inputs["Detail"].default_value = 4; lo = mp.inputs["Location"]; lo.default_value = (i * 3.1, i, 0); lo.keyframe_insert("default_value", frame=1); lo.default_value = (i * 3.1 + (.9 if i % 2 else -.9), i, .25); lo.keyframe_insert("default_value", frame=160)
        r1, r2, mu = N("ShaderNodeMapRange"), N("ShaderNodeMapRange"), N("ShaderNodeMath"); r1.inputs[1].default_value, r1.inputs[2].default_value = .36, .66; L(no.outputs[0], r1.inputs[0]); r2.inputs[1].default_value, r2.inputs[2].default_value, r2.inputs[3].default_value, r2.inputs[4].default_value = .2, 6.5 + 1.2 * i, d, 0; r2.interpolation_type = "SMOOTHSTEP"; L(se.outputs[2], r2.inputs[0])
        mu.operation = "MULTIPLY"; L(r1.outputs[0], mu.inputs[0]); L(r2.outputs[0], mu.inputs[1]); L(mu.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], ou.inputs[0]); m.surface_render_method = "BLENDED"
        o = _ob(_malla("niebla", [(-26, 0, 0), (26, 0, 0), (26, 0, 13), (-26, 0, 13)], [(0, 1, 2, 3)], m), k.root, (0, y, .02)); o.visible_shadow = False


def _luz(padre, loc, color, w, tam=.6):
    l = bpy.data.lights.new("luz_si", "POINT"); l.energy, l.color, l.shadow_soft_size, l.use_shadow = w, _hex(color), tam, False; o = bpy.data.objects.new("luz_si", l); bpy.context.scene.collection.objects.link(o); o.parent = padre; o.location = loc; return o


def luz_suave(k):
    """Luz chica para que se lea una cara. Dato: color,fuerza."""
    a = str(k.arg or "").split(","); _luz(k.root, (0, 0, 0), a[0] or "#bcd0ff", float(a[1]) if len(a) > 1 else 60)


def luces_baile(k):
    """Luces de fiesta que cambian de color con el golpe, con haces de colores. Dato: fuerza,cuadros de los golpes separados por guion."""
    a = str(k.arg or "1,0").split(","); W = float(a[0]); G = [float(q) for q in a[1].split("-")]; COL = ("#ff2fa8", "#22d3ff", "#ffd23a", "#7dff4a", "#9b5cff"); R = random.Random(2); L_ = []
    for i, (x, y, z) in enumerate(((7, 2, 8), (-7, 2, 8), (4, 9, 9), (-4, 9, 9), (0, -5, 11))): L_.append(_luz(k.root, (x, y, z), COL[i], 1, 1.2))
    H = []
    for i in range(6):
        m = bpy.data.materials.new("haz%d" % i); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; nt.nodes.clear(); ou, mx, tr, em = N("ShaderNodeOutputMaterial"), N("ShaderNodeMixShader"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeEmission"); em.inputs[0].default_value = (*_hex(COL[i % 5]), 1); em.inputs[1].default_value = 1.6
        tc, se, r1, lw, mu = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeMapRange"), N("ShaderNodeLayerWeight"), N("ShaderNodeMath"); L(tc.outputs["Object"], se.inputs[0]); r1.inputs[1].default_value, r1.inputs[2].default_value, r1.inputs[3].default_value, r1.inputs[4].default_value = -20, -2, 0, .20; L(se.outputs[2], r1.inputs[0]); lw.inputs[0].default_value = .5
        iv = N("ShaderNodeMath"); iv.operation = "SUBTRACT"; iv.inputs[0].default_value = 1; L(lw.outputs["Facing"], iv.inputs[1]); mu.operation = "MULTIPLY"; L(r1.outputs[0], mu.inputs[0]); L(iv.outputs[0], mu.inputs[1]); L(mu.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], ou.inputs[0]); m.surface_render_method = "BLENDED"
        o = _ob(_lathe("haz", [(2.3, -21), (.12, 0)], m, 20), k.root, (-7.5 + 3 * i, -6, 19)); o.visible_shadow = False; H.append(o)
    for f in range(0, 130, 2):
        n = sum(1 for g in G if g <= f); u = f - max([g for g in G if g <= f] or [-9])
        for i, o in enumerate(L_): l = o.data; l.energy = W * (420 if (i + n) % 2 == 0 else 110) * (.55 + .9 * math.exp(-u / 4)); l.keyframe_insert("energy", frame=f + 1); l.color = _hex(COL[(i + n) % 5]); l.keyframe_insert("color", frame=f + 1)
        for i, o in enumerate(H): _key(o, f + 1, None, (-10 - 6 * math.sin(f * .09 + i), 0, 0)); o.rotation_euler[1] = rad(26 * math.sin(f * .12 + i * 1.9 + n * .5)); o.keyframe_insert("rotation_euler", frame=f + 1)


def arbol_silbon(k):
    """Árbol grande con una rama gruesa a 7.2 de alto (de x=-4 a x=3.4) para sentarse encima; la copa queda atrás y arriba."""
    import modo_real; c = modo_real._corteza(); g = k.root
    T = [(0, -.6, -.2), (.15, -.55, 2.5), (-.1, -.7, 4.8), (0, -1.3, 6.2), (.1, -2.6, 7.6), (-.2, -3.6, 10), (.1, -4.2, 14)]; o = _ob(_tira(T, lambda u: 1.25 - .65 * u + .5 * max(0, .12 - u) * 8, c, 18), g)
    _ob(_tira([(0, -.7, 6.0), (1.4, -.2, 6.8), (3.0, .2, 7.0), (4.6, .2, 7.5)], lambda u: .62 - .34 * u, c, 14), g); _ob(_tira([(0, -.7, 5.9), (-1.4, -.1, 6.8), (-3.2, .1, 7.0), (-5.2, 0, 7.9)], lambda u: .62 - .36 * u, c, 14), g)
    for a in range(6): w = a * 1.05 + .3; _ob(_tira([(math.cos(w) * .8, -.6 + math.sin(w) * .8, .9), (math.cos(w) * 1.7, -.6 + math.sin(w) * 1.7, .15), (math.cos(w) * 2.6, -.6 + math.sin(w) * 2.6, -.15)], lambda u: .42 * (1 - .8 * u), c, 10), g)
    import bmesh; R = random.Random(8); CO = []
    for i in range(3):                                                                  # copas sin tronco, chicas: así las hojas son finitas y hay muchas
        me = modo_real._arbol(i).copy(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[q for q in bm.faces if q.material_index == 0], context="FACES"); bm.to_mesh(me); bm.free(); CO.append(me)
    for j in range(30):
        w = R.uniform(0, 6.2832); d = R.uniform(.2, 1) ** .5; x, y, z = 6.4 * d * math.cos(w), -4.6 + 2.0 * d * math.sin(w), R.uniform(9.5, 17.5)
        if z > 14: x *= (18.5 - z) / 4.5
        if abs(x) < 2.6 and y > -4.6: y = -4.8 - R.random()
        e = R.uniform(.44, .58); _ob(CO[j % 3], g, (x, y, z - 7.5 * e), (0, 0, R.uniform(0, 360)), (e,) * 3)
    for x, y, z in ((-4.9, -1.3, 7.9), (4.5, -1.1, 7.8), (-5.6, -2.2, 9.2), (5.5, -2.0, 9.0), (-3.6, -2.6, 9.4), (3.5, -2.6, 9.5)): _ob(CO[1], g, (x, y, z - 7.5 * .36), (0, 0, R.uniform(0, 360)), (.36,) * 3)


def perro(k):
    """Perro del pueblo con patas que corren. Dato: color(hex sin #),paso(radianes por cuadro; 0 = quieto),desfase,abre(1 = jadea)."""
    a = (str(k.arg or "") + ",,,").split(","); col = "#" + (a[0] or "c58a50"); v = float(a[1] or 0); d = float(a[2] or 0); g = k.root; q = _hex(col); osc = "#%02x%02x%02x" % tuple(int(int(col[i:i + 2], 16) * .55) for i in (1, 3, 5)); cla = "#%02x%02x%02x" % tuple(min(255, int(int(col[i:i + 2], 16) * .5 + 125)) for i in (1, 3, 5))
    def grupo(loc, cosas):
        e = _eje(g, loc)
        for o in cosas: o.parent = e; o.location = [p - r for p, r in zip(o.location, loc)]
        return e
    k.box((1.3, 2.6, 1.2), (0, 0, 1.55), col, bevel=.3); k.box((1.2, .24, .25), (0, 1.0, 2.0), "#ef4444", bevel=.06)
    cab = [k.box((1.15, 1.1, 1.05), (0, 1.55, 2.35), col, bevel=.3), k.box((.7, .7, .36), (0, 2.25, 2.24), cla, bevel=.15), k.sphere(.16, (0, 2.62, 2.38), "#111111", rough=.3)] + [o for s in (-1, 1) for o in (k.sphere(.14, (s * .3, 2.1, 2.62), "#111111", rough=.15), k.sphere(.045, (s * .27, 2.22, 2.67), "#ffffff", rough=.2), k.box((.3, .45, .7), (s * .62, 1.4, 2.5), osc, rot=(0, s * -15, 0), bevel=.1))]
    man = [k.box((.6, .62, .16), (0, 2.18, 1.98), cla, bevel=.07), k.box((.34, .5, .07), (0, 2.34, 2.06), "#f472b6", bevel=.03)]; c = grupo((0, 1.2, 2.1), cab); mm = grupo((0, 1.95, 2.0), man); mm.parent = c; mm.location = (0, .75, -.1); co = grupo((0, -1.25, 1.95), [k.box((.22, .9, .22), (0, -1.6, 2.2), col, rot=(-40, 0, 0), bevel=.08)])
    P = [grupo((s * .4, y, 1.1), [k.box((.38, .38, 1.0), (s * .4, y, .5), col, bevel=.1), k.box((.42, .5, .18), (s * .4, y + .08, .09), cla, bevel=.06)]) for s in (-1, 1) for y in (.9, -.9)]
    for f in range(0, 130):
        w = v * f + d
        for i, p in enumerate(P): _key(p, f + 1, None, (46 * math.sin(w + (0 if i % 2 == 0 else 2.6) + (.5 if i > 1 else 0)) if v else 0, 0, 0))
        _key(co, f + 1, None, (0, 0, 32 * math.sin(f * .9 + d))); _key(c, f + 1, None, (5 * math.sin(w * 1.0 + .6) + (0 if v else 4 * math.sin(f * .5 + d)), 0, 0)); _key(mm, f + 1, None, (-16 - 12 * math.sin(f * .8 + d), 0, 0))


def metro(k):
    """Cinta de medir parada, de 0 a 3 metros (10.5 de alto), que sube en 9 cuadros."""
    g = _eje(k.root); am, ne = _mat("cinta_m", "#ffc21a", .4), _mat("raya_m", "#15120c", .6); o = _ob(_caja((.95, .06, 10.5), am), g, (0, 0, 5.25))
    for i in range(1, 31):
        z = .35 * i; w = .8 if i % 10 == 0 else .5 if i % 5 == 0 else .3; _ob(_caja((w, .02, .05), ne), g, (.475 - w / 2, .035, z - .03))
        if i % 10 == 0: t = bpy.data.curves.new("num", "FONT"); t.body = str(i // 10); t.size = 1.25; t.align_x = "CENTER"; t.extrude = .01; t.materials.append(ne); q = bpy.data.objects.new("num", t); bpy.context.scene.collection.objects.link(q); q.parent = g; q.location = (.02, .05, z - 1.15); q.rotation_euler = (rad(90), 0, rad(180))
    for f, z in ((0, .02), (9, 1.05), (12, 1)): _key(g, f + 1, None, None, (1, 1, z))


BUILDERS.update(metro=metro, niebla=niebla, luz_suave=luz_suave, luces_baile=luces_baile, arbol_silbon=arbol_silbon, perro=perro)
