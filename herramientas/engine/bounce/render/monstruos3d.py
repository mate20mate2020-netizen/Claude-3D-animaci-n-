"""Monstruos de las promesas hechos con modelos 3D libres (CC BY, ver assets/monstruos/CREDITOS.md) y modificados:
boca hueca de verdad (el cuero se vuelve transparente ahí), encías, colmillos torcidos, lengua, baba, ojos de dragón y párpados.
Reemplazan a los de promesas3d con los mismos nombres y datos. Todo mira a +y."""
import math, random
import bpy, bmesh
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree
from bromas3d import _mat, _hex, _ob, _eje, _malla, _lathe, _bola, _caja, _glb, N
from noquis3d import _key, _texto
from promesas3d import _p, _args, _curvas, _caras_balon, _gajo

rad = math.radians; K_ = {}


def _modelo(n, fn=None):
    """Una sola malla con todo el modelo; fn(malla) la acomoda. Se arma una vez."""
    if n not in K_:
        bm = bmesh.new(); mats = []
        for me in _glb("../monstruos/" + n).values():
            b0 = len(bm.faces); bm.from_mesh(me); bm.faces.ensure_lookup_table()
            idx = [mats.index(m) if m in mats else (mats.append(m) or len(mats) - 1) for m in me.materials]
            for f in bm.faces[b0:]: f.material_index = idx[f.material_index] if idx else 0
        me = bpy.data.meshes.new("mo_" + n)
        if fn: fn(bm)
        bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats]; me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.update(); K_[n] = me
    return K_[n]


def _caja_de(bm): P = [v.co for v in bm.verts]; return V([min(p[i] for p in P) for i in range(3)]), V([max(p[i] for p in P) for i in range(3)])


def _piel(n, a, b, rough=.5, esc=6, bulto=.25, coat=.2):
    """Piel con manchas y rugosidad."""
    k = "piel_" + n
    if k in K_: return K_[k]
    m = K_[k] = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; p = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = esc; no.inputs["Detail"].default_value = 5; L(tc.outputs["Object"], no.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .36; r.color_ramp.elements[1].position = .64; r.color_ramp.elements[0].color = (*_hex(a), 1); r.color_ramp.elements[1].color = (*_hex(b), 1); L(no.outputs[0], r.inputs[0]); L(r.outputs[0], p.inputs["Base Color"])
    bu = nt.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = bulto; bu.inputs["Distance"].default_value = .1; L(no.outputs[0], bu.inputs["Height"]); L(bu.outputs[0], p.inputs["Normal"]); p.inputs["Roughness"].default_value = rough; p.inputs["Coat Weight"].default_value = coat; return m


def _agujero(me, cara, W, top, curva, luz=1.0):
    """Copia los materiales de la malla y les abre la boca: transparente donde la dirección vista desde "cara" cae dentro. Devuelve los nodos con la apertura."""
    out = []
    for i, m0 in enumerate(me.materials):
        m = m0.copy(); me.materials[i] = m; nt = m.node_tree; L = nt.links.new; sal = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output); sh = sal.inputs["Surface"].links[0].from_socket
        def op(t, a, b=None, c=None):
            q = nt.nodes.new("ShaderNodeMath"); q.operation = t
            for j, v in enumerate((a, b, c)):
                if v is None: continue
                if isinstance(v, (int, float)): q.inputs[j].default_value = v
                else: L(v, q.inputs[j])
            return q.outputs[0]
        if luz != 1:
            for p in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
                if p.inputs["Base Color"].links:
                    s = p.inputs["Base Color"].links[0].from_socket; hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Value"].default_value = luz; hs.inputs["Saturation"].default_value = 1.12; L(s, hs.inputs["Color"]); L(hs.outputs[0], p.inputs["Base Color"])
        tc = nt.nodes.new("ShaderNodeTexCoord"); tc.object = cara; no = nt.nodes.new("ShaderNodeVectorMath"); no.operation = "NORMALIZE"; L(tc.outputs["Object"], no.inputs[0]); se = nt.nodes.new("ShaderNodeSeparateXYZ"); L(no.outputs[0], se.inputs[0]); x, y, z = se.outputs
        H = nt.nodes.new("ShaderNodeValue"); H.name = "ABRE"; u = op("DIVIDE", op("ARCTAN2", x, y), rad(W)); u2 = op("MULTIPLY", u, u); el = op("DEGREES", op("ARCSINE", z))
        up = op("ADD", op("MULTIPLY", u2, curva), top); dn = op("SUBTRACT", up, op("MULTIPLY", H.outputs[0], op("SQRT", op("MAXIMUM", 0.0, op("SUBTRACT", 1.0, u2)))))
        k = op("MULTIPLY", op("MULTIPLY", op("LESS_THAN", el, up), op("GREATER_THAN", el, dn)), op("LESS_THAN", u2, 1.0)); mx = nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); L(k, mx.inputs[0]); L(sh, mx.inputs[1]); L(tr.outputs[0], mx.inputs[2]); L(mx.outputs[0], sal.inputs["Surface"]); m.surface_render_method = "DITHERED"; out.append(H)
    return out


def _tubo(P, R, cerr=True, n=8, tapa=False):
    """Caño por los puntos P; R(i) = radio o (radio normal, radio lateral)."""
    vs, fs = [], []; L = len(P)
    for i, p in enumerate(P):
        a, b = P[(i - 1) % L] if cerr or i else P[0], P[(i + 1) % L] if cerr or i < L - 1 else P[-1]; t = (b - a).normalized(); nn = p.normalized(); nn = (nn - t * nn.dot(t)).normalized(); s = t.cross(nn); r = R(i); r = r if isinstance(r, tuple) else (r, r)
        for j in range(n): q = 2 * math.pi * j / n; vs.append(p + nn * math.cos(q) * r[0] + s * math.sin(q) * r[1])
    for i in range(L if cerr else L - 1):
        for j in range(n): fs.append((i * n + j, i * n + (j + 1) % n, ((i + 1) % L) * n + (j + 1) % n, ((i + 1) % L) * n + j))
    return vs, fs


def _colmillo(base, dir_, nor, w, l, dobla, q=9, h=6):
    """Diente curvo: base ancha, punta fina, doblado hacia nor*dobla y hacia el costado."""
    x = dir_.cross(nor).normalized(); vs, fs = [], []
    for j in range(h + 1):
        t = j / h; r = w * (1 - t ** 1.7) * (1 + .18 * math.sin(math.pi * min(1, t * 1.6))) + .002; c = base + dir_ * l * (t - .12) + nor * dobla * l * math.sin(t * math.pi * .55) * t
        for i in range(q): a = 2 * math.pi * i / q; vs.append(c + x * math.cos(a) * r + nor * math.sin(a) * r * .8)
    for j in range(h):
        for i in range(q): fs.append((j * q + i, j * q + (i + 1) % q, (j + 1) * q + (i + 1) % q, (j + 1) * q + i))
    return vs, fs


def _mat_diente():
    k = "marfil"
    if k in K_: return K_[k]
    m = K_[k] = _mat("marfil", "#f3e6c4", .2, coat=.8).copy(); nt = m.node_tree; b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"; nt.links.new(a.outputs[0], b.inputs["Base Color"]); return m


def _boca(cara, sup, labio, W, top, curva, abre, dientes=(9, 8), fondo=.62, lengua=True, sem=1, largo=1.0):
    """Boca en una sola malla con tres posturas (cerrada, media, abierta) como formas, para que mastique de corrido."""
    mats = [_mat("fauce", "#6d0a18", .3, coat=.6, attr="Col"), labio, _mat("encia", "#c93a52", .18, coat=1), _mat_diente(), _mat("lengua2", "#e8455f", .22, coat=.9), _mat("baba2", "#e9f6ff", .05, coat=1, alpha=.55)]
    def arma(st):
        R = random.Random(sem); H = abre[st]; ab = st / 2; up = lambda u: top + curva * u * u; dn = lambda u: up(u) - H * max(0.0, 1 - u * u) ** .5; vs, fs, mi, co = [], [], [], []
        def pon(v, f, m, c=(1, 1, 1)): b = len(vs); vs.extend(v); fs.extend(tuple(i + b for i in q) for q in f); mi.extend([m] * len(f)); co.extend(c if isinstance(c, list) else [c] * len(v))
        S = lambda u, el, r=1.0: sup(u * W, el) * r
        A, B = 28, 12; v, c = [], []                                       # garganta
        for i in range(A + 1):
            u = math.sin(math.pi / 2 * (-1 + 2 * i / A))
            for j in range(B + 1):
                t = j / B; d = math.sin(math.pi * t) ** .55 * max(0, 1 - u * u) ** .4; prof = fondo * (.30 + .70 * ab) * d; v.append(S(u, up(u) + (dn(u) - up(u)) * t, 1.0 - prof)); k = 1 - .93 * d; c.append((.42 * k + .012, .022 * k + .002, .05 * k + .004))
        pon(v, [(i * (B + 1) + j, i * (B + 1) + j + 1, (i + 1) * (B + 1) + j + 1, (i + 1) * (B + 1) + j) for i in range(A) for j in range(B)], 0, c)
        n = 30; US = [math.sin(math.pi / 2 * (-1 + 2 * i / n)) for i in range(n + 1)]; arr = [S(u, up(u)) for u in US]; aba = [S(u, dn(u)) for u in US[::-1]][1:-1]; P = arr + aba; g = [R.uniform(.86, 1.16) for _ in P]
        pon(*_tubo(P, lambda i: (.062 * g[i], .070 * g[i])), 1)            # labios
        for f_, s, q in ((up, -1, dientes[0]), (dn, 1, dientes[1])):        # encías con lomos y colmillos
            UG = [-.93 + 1.86 * i / 48 for i in range(49)]; hueco = lambda u: abs(up(u) - dn(u)); off = min(3.6, .3 * H)
            Q = [S(u, f_(u) + s * min(off, hueco(u) * .3), .965) for u in UG]; pon(*_tubo(Q, lambda i: (.060, .062 + .016 * abs(math.sin((UG[i] + .86) / 1.72 * (q - 1) * math.pi + math.pi / 2)))  , False), 2)
            for i in range(q):
                u = -.86 + 1.72 * i / (q - 1) + R.uniform(-.025, .025); col = abs(u) > .40 and abs(u) < .75; l = largo * (.40 if col and s < 0 else .33 if col else .25) * R.uniform(.82, 1.16); ap = R.uniform(-.22, .22); w = .078 * R.uniform(.9, 1.2) * (1.2 if col else 1) * (9 / q) ** .5
                l = min(l, rad(hueco(u)) * ((1.55 if s < 0 else .85) if st == 0 else .72 if st == 1 else .62) + (.05 * (1 - u * u) if st == 0 else 0)) * (1 if st else .55 + .45 * (1 - u ** 4)); b = S(u, f_(u) + s * min(off, hueco(u) * .3), 1.0 + (.03 if s < 0 else .0)); nn = b.normalized(); d = (S(u + ap * .06, f_(u) + s * 6) - S(u, f_(u))).normalized(); v, f = _colmillo(b, d, nn, w, l, .10); pon(v, f, 3, [((.74, .52, .26) if j < 9 else (.86, .74, .50) if j < 18 else (.90, .84, .68)) for j in range(len(v))])
        if lengua:                                                          # lengua: adentro si está cerrada, afuera colgando si abre
            m, a = 22, 10; e0 = dn(0); v = []
            for i in range(m + 1):
                t = i / m
                if st == 2: r = .42 + .72 * min(1, t / .62) + (.07 * math.sin(math.pi * lim_((t - .5) / .5))); el = (top - H * .55) + (e0 + 5 - (top - H * .55)) * min(1, t / .62) - 26 * max(0, t - .62) / .38
                else: r = (.40 + (.50 if st else .44) * t); el = top - H * (.55 + .28 * t)
                c0 = S(0, el, r); c1 = S(0, el + .5, r); tt = max(0, t - .62) / .38
                if st == 2 and tt > 0: bo = S(0, e0 + 5, 1.14); c0 = bo + V((0, .05 * math.sin(math.pi * tt), -.62 * tt)); c1 = c0 + V((0, 0, .01))
                up_ = V((0, -(c1 - c0).z, (c1 - c0).y)); fw = S(0, el, 1).normalized(); t2 = V((0, 0, 1)) if t * (st == 2) < .5 else fw; wd = .30 * (.75 + .25 * math.sin(math.pi * t)) * max(.02, 1 - max(0, (t - .60) / .40) ** 2.2) ** .5 * (1 if st else .8)
                mix = 0 if st < 2 else lim_((t - .45) / .25); nu = (V((0, 0, 1)) * (1 - mix) + fw * mix).normalized()
                for j in range(a):
                    q = 2 * math.pi * j / a; x = math.cos(q); z = math.sin(q); v.append(c0 + V((x * wd, 0, 0)) + nu * (z * .062 * (1 if st else .6) - (.045 * (1 - abs(x)) if z > .3 else 0)))
            pon(v, [(i * a + j, i * a + (j + 1) % a, (i + 1) * a + (j + 1) % a, (i + 1) * a + j) for i in range(m) for j in range(a)] + [tuple(range(m * a, (m + 1) * a))], 4)
        for u in (-.62, -.22, .47):                                         # hilos de baba
            a_, b_ = S(u, up(u) - 2, .99), S(u + .03, dn(u) + 2, .99); pon(*_tubo([a_.lerp(b_, i / 8) for i in range(9)], lambda i: (.011 + .018 * abs(i / 4 - 1) ** 2) * (1 if st else .3), False, 6), 5)
        return vs, fs, mi, co
    X = [arma(s) for s in range(3)]; me = bpy.data.meshes.new("boca2"); me.from_pydata([tuple(v) for v in X[0][0]], [], X[0][1]); [me.materials.append(m) for m in mats]; me.polygons.foreach_set("material_index", X[0][2]); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); ca.data.foreach_set("color", [x for c in X[0][3] for x in (*c, 1)]); me.update(); o = _ob(me, cara); o.shape_key_add(name="base")
    for s in (1, 2): k = o.shape_key_add(name="s%d" % s); k.data.foreach_set("co", [x for v in X[s][0] for x in v])
    return o


def lim_(x): return max(0.0, min(1.0, x))


def _anima(boca, hs, abre, est):
    """est(cuadro) -> 0..2, cuánto abre. Anima las formas y el agujero juntos."""
    K = boca.data.shape_keys.key_blocks; ant = None
    for f in range(0, N):
        e = est(f)
        if e == ant and est(min(N - 1, f + 1)) == e: continue
        a, b = (e, 0) if e <= 1 else (2 - e, e - 1); K["s1"].value = a; K["s2"].value = b; [K[n].keyframe_insert("value", frame=f + 1) for n in ("s1", "s2")]; H = abre[0] * (1 - e) + abre[1] * e if e <= 1 else abre[1] * (2 - e) + abre[2] * (e - 1)
        for h in hs: h.outputs[0].default_value = H; h.outputs[0].keyframe_insert("default_value", frame=f + 1)
        ant = e


def _est(modo, f0, fase=0):
    muerde = lambda f: 1 - math.cos((f + fase) * 2 * math.pi / 12) if True else 0
    su = lambda a, b, t: a + (b - a) * (lambda q: q * q * (3 - 2 * q))(lim_(t))
    return dict(muerde=muerde, cerrada=lambda f: .10 + .10 * math.sin(f * .35), media=lambda f: 1 + .16 * math.sin(f * .4), abierta=lambda f: 2 - .12 + .12 * math.sin(f * .6), abre=lambda f: su(0, 1.9, (f - f0) / 4) + (.1 * math.sin(f * 1.5) if f > f0 + 4 else 0), traga=lambda f: su(1.95, 0, (f - f0 + 1) / 3), habla=lambda f: .5 + .5 * math.sin(f * 1.0))[modo]


def _ojo(n):
    def fn(bm):
        a, b = _caja_de(bm); c, r = (a + b) / 2, max(b - a) / 2; bmesh.ops.transform(bm, matrix=Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Scale(1 / r, 4) @ Matrix.Translation(-c), verts=bm.verts)
    nuevo = n not in K_; me = _modelo(n, fn)
    if nuevo:
        for i, m in enumerate(me.materials):
            m = me.materials[i] = m.copy(); nt = m.node_tree; b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = .08
            [nt.links.remove(l) for l in list(b.inputs["Roughness"].links)]
            if b.inputs["Base Color"].links: nt.links.new(b.inputs["Base Color"].links[0].from_socket, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .75
    return me


def _pupila(e): _ob(_bola('pupi', _mat('pupi', '#050304', .05, coat=1), 1, 16), e, (0, .94, 0), sc=(.17, .10, .40)); _ob(_bola('brillo', _mat('brillo', '#ffffff', .1, emit=1), .11, 10), e, (.17, 1.0, .22))


def _parpado(b0, R=1.10, g=.07, n=22, m=12, arr=True):
    """Casquete que tapa el ojo desde el ángulo b0 hacia arriba (o abajo), con el borde grueso."""
    k = "parp%s%s" % (b0, arr)
    if k in K_: return K_[k]
    vs, fs = [], []; s = 1 if arr else -1; pt = lambda a, b, r: V((math.sin(a) * r, math.cos(a) * math.cos(b) * r, s * math.cos(a) * math.sin(b) * r))
    for i in range(n + 1):
        a = rad(-88 + 176 * i / n); vs.append(pt(a, rad(b0), R - g * 1.3))
        for j in range(m + 1): t = j / m; vs.append(pt(a, rad(b0 + (175 - b0) * t), R + g * 1.5 * math.exp(-(t * 9) ** 2) * math.cos(a)))
    q = m + 2
    for i in range(n):
        for j in range(m + 1): fs.append((i * q + j, i * q + j + 1, (i + 1) * q + j + 1, (i + 1) * q + j))
    me = K_[k] = bpy.data.meshes.new("parpado"); me.from_pydata([tuple(v) for v in vs], [], fs); me.polygons.foreach_set("use_smooth", [True] * len(fs)); return me


def _ojos(cara, sup, piel, ojo, sep=21, el=32, r=.25, enojo=24, sem=0, mira=(0, 0), sale=.55, ceja=None):
    for s in (-1, 1):
        d = sup(s * sep, el); c = d - d.normalized() * r * (1 - sale); g = _eje(cara, c); g.scale = (r,) * 3; g.rotation_euler = (0, 0, rad(-s * sep * .45)); e = _ob(_ojo(ojo), g); _pupila(e)
        for f in range(0, N, 4): _key(e, f + 1, None, (-7 + mira[1] + 2.5 * math.sin(f * .9 + sem), 0, s * sep * .35 + mira[0] + 5 * math.sin(f * .21 + sem)))
        for arr, b0 in ((True, 32), (False, 38)):
            me = _parpado(b0, arr=arr); o = bpy.data.objects.new("parpado", me.copy()); o.data.materials.append(piel); bpy.context.scene.collection.objects.link(o); o.parent = g; ro = -s * enojo if arr else s * enojo * .3
            for t in range(18 + sem * 5 % 23, N, 47):                      # parpadeo
                for f, a in ((t, 0), (t + 2, 42 if arr else -24), (t + 4, 0)): _key(o, f + 1, None, (-a if arr else -a, ro, 0))
            o.rotation_euler = (0, rad(ro), 0) if not o.animation_data else o.rotation_euler
        if ceja: _ob(_ceja(), g, (0, .55, 1.12), (18, -ro_(s, enojo), 0)).data.materials.append(ceja)


def ro_(s, a): return -s * -a


def _ceja():
    P = [V((x, .20 * (1 - x * x), .16 * (1 - x * x))) for x in [-1.25 + 2.5 * i / 14 for i in range(15)]]; C = [V((0, 5, 0)) + p for p in P]; v, f = _tubo(C, lambda i: (.05 + .15 * math.sin(math.pi * i / 14) ** .6, .06 + .19 * math.sin(math.pi * i / 14) ** .6), False, 10); me = bpy.data.meshes.new("ceja2"); me.from_pydata([tuple(q - V((0, 5, 0))) for q in v], [], f); me.polygons.foreach_set("use_smooth", [True] * len(f)); return me


def _sup(bvh, c, R, suave=5):
    """Punto de la superficie del modelo en la dirección (az, el) vista desde c, en unidades de R."""
    me = {}
    def rr(a, e):
        k = (round(a), round(e))
        if k not in me: d = _p(k[0], k[1]); h = bvh.ray_cast(c + d * R * 6, -d); me[k] = (h[0] - c).length / R if h[0] else 1.0
        return me[k]
    def s(a, e): L = [rr(a + i, e + j) for i in (-suave, 0, suave) for j in (-suave, 0, suave)]; return _p(a, e, sum(L) / len(L))
    return s


def _bvh(me): return BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])


# ------------------------------------------------------------------ pelota
def _pelota(padre):
    def fn(bm):
        a, b = _caja_de(bm); bmesh.ops.transform(bm, matrix=Matrix.Translation(-(a + b) / 2), verts=bm.verts); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=1, use_grid_fill=True)
        for v in bm.verts: v.co = v.co.normalized()
    return _ob(_modelo("pelota", fn).copy(), padre)


def pelota_monstruo(k):
    """"pelota_monstruo#modo,cuadro,giro": radio 1 y centro en el origen. giro = grados por cuadro que rueda el cuero (la cara queda quieta)."""
    modo, f0, w = _args(k, "muerde", 0, 0.0); g = _eje(k.root); e = _eje(g); b = _pelota(e); b.rotation_euler = (rad(20), rad(8), rad(33)); c = _eje(g); ab = (13.0, 34.0, 62.0)
    if w:
        for f in range(1, N, 3): _key(e, f, None, (-w * f, 0, 0))
        for fc in _curvas(e):
            for q in fc.keyframe_points: q.interpolation = "LINEAR"
    H = _agujero(b.data, c, 46.0, 3.0, 14.0, 1.18); cu = _piel("cuero", "#5a3a22", "#2b1c14", .55, 5); sup = lambda a, e_: _p(a, e_)
    _ojos(c, sup, cu, "ojo_rojo", 22, 35, .30, ceja=_piel("cejap", "#17120f", "#2a201a", .7, 9)); _anima(_boca(c, sup, cu, 46.0, 3.0, 14.0, ab, sem=4), H, ab, _est(modo, f0))
    if modo == "traga":
        for f, s in ((f0, (1, 1, 1)), (f0 + 3, (1.12, 1.12, .84)), (f0 + 7, (.93, .93, 1.10)), (f0 + 11, (1.05, 1.05, .95)), (f0 + 15, (1, 1, 1))): _key(g, f + 1, sc=s)


def pelota_estalla(k):
    """Los 32 gajos, los ojos y los colmillos salen volando desde el cuadro dado."""
    f0, = _args(k, 0); R = random.Random(12); wm = (_piel("gajo_b", "#d9d4c6", "#9a8f7c", .5, 7), _piel("gajo_n", "#1b1a1c", "#3a2f28", .5, 7))
    def vuela(o, c, v, g, enc=.22):
        for f in range(f0, f0 + 60, 2): q = (f - f0) / 24; _key(o, f + 1, c + v * q + V((0, 0, -4.2 * q * q)), [w * q for w in g], max(.001, 1 - q * enc))
    for i, (n, P, t) in enumerate(_caras_balon()): vs, fs = _gajo(n, P, 1, 4); c = n * .95; vuela(_ob(_malla("gajo", [v - c for v in vs], fs, wm[t]), k.root, c), c, n * R.uniform(3.2, 6.5) + V((0, .6, 2.2)), [R.uniform(-500, 500) for _ in range(3)])
    for s in (-1, 1): e = _eje(k.root); o = _ob(_ojo("ojo_rojo"), e, sc=(.26,) * 3); c = _p(21 * s, 34); vuela(e, c, V((2.1 * s, 2.6, 3.4)), (120, 40 * s, 300 * s), .05)
    di = _mat("marfil_s", "#f1e4c2", .2, coat=.8); v, f = _colmillo(V(), V((0, 0, 1)), V((0, 1, 0)), .09, .36, .1); me = _malla("colm", v, f, di)
    for i in range(12): d = _p(R.uniform(-60, 60), R.uniform(-40, 40)); vuela(_ob(me, k.root, d), d, d * R.uniform(2.5, 5) + V((0, .8, 2.4)), [R.uniform(-600, 600) for _ in range(3)], .1)


# ------------------------------------------------------------------ pesa rusa
def pesa_monstruo(k):
    """Pesa rusa oxidada: el centro de la bola está en el origen, radio 2.7; el asa sube hasta ~4.9."""
    fase, = _args(k, 0)
    def fn(bm): bmesh.ops.transform(bm, matrix=Matrix.Scale(1 / .175, 4) @ Matrix.Translation((0, 0, .065)), verts=bm.verts)
    base = _modelo("pesa", fn); g = _eje(k.root); g.scale = (2.7,) * 3; o = _ob(base.copy(), g); c = _eje(g); ab = (13.0, 34.0, 56.0); sup = _sup(_bvh(base), V(), 1.0); H = _agujero(o.data, c, 47.0, 2.0, 14.0, 1.12)
    ox = _piel("oxido", "#8a3d14", "#3b4148", .6, 6, .5); _ojos(c, sup, ox, "ojo_verde", 22, 33, .30, 26, 3, ceja=_piel("cejaf", "#23272d", "#4a2a18", .5, 8)); _anima(_boca(c, sup, ox, 47.0, 2.0, 14.0, ab, (8, 7), sem=9), H, ab, _est("muerde", 0, fase))
    t = _texto(g, "1000 KG", .24, "#ffd21f", (0, .30, 1.62), .03)


# ------------------------------------------------------------------ brócoli
def brocoli_monstruo(k):
    """Brócoli gigante: el modelo con el tallo inflado para que entre la cara. Base en z = 0, ~5.7 de alto."""
    def fn(bm):
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if (e.verts[0].co.z + e.verts[1].co.z) / 2 < 3.4], cuts=1, use_grid_fill=True); T = [v.co for v in bm.verts if v.co.z < 1.4]; cx, cy = (sum(p[i] for p in T) / len(T) for i in (0, 1))
        for v in bm.verts:
            x, y, z = v.co.x - cx, v.co.y - cy, v.co.z; r = math.hypot(x, y) or 1e-4; q = 1 - lim_((z - 2.0) / 1.5); q = q * q * (3 - 2 * q) * (1 - lim_((r - 1.15) / .5)); d = 1.78 - .16 * math.cos(z * 1.5) + .10 * math.sin(3 * math.atan2(y, x)); n = r + q * (.8 * d + .2 * r * 1.7 - r); v.co = V((x * n / r, y * n / r, z * .95))
    base = _modelo("brocoli", fn); o = _ob(base.copy(), k.root); C = V((0, .15, 1.95)); R = 1.75; c = _eje(k.root, C); c.scale = (R,) * 3; ab = (12.0, 30.0, 48.0); sup = _sup(_bvh(base), C, R); H = _agujero(o.data, c, 46.0, 6.0, 12.0, 1.45)
    ta = _piel("tallo", "#8fb84a", "#5f8f2e", .5, 5); _ojos(c, sup, ta, "ojo_rojo", 23, 34, .31, 25, 7, sale=.95, ceja=_piel("cejab", "#1f5a22", "#2f7a2c", .8, 14, .8)); _anima(_boca(c, sup, ta, 46.0, 6.0, 12.0, ab, sem=6), H, ab, _est("muerde", 0, 5))


# ------------------------------------------------------------------ libro
def libro_monstruo(k):
    """Libro gigante que muerde con las tapas. "#modo,cuadro": muerde / traga (se cierra en el cuadro). Ancho 5, fondo ~3.8, bisagra atrás."""
    modo, f0 = _args(k, "muerde", 0)
    def fn(bm):
        a, b = _caja_de(bm); c = (a + b) / 2; s = 5.0 / (b.y - a.y); bmesh.ops.transform(bm, matrix=Matrix.Diagonal((1, 1, 1.45, 1)) @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Scale(s, 4) @ Matrix.Translation(-c), verts=bm.verts)
    base = _modelo("libro", fn); D = max(v.co.y for v in base.vertices) * 2; T = max(v.co.z for v in base.vertices); hoja = _piel("hoja", "#efe0b8", "#d9c08c", .9, 3, .1, 0); enc = _mat("encia", "#c93a52", .18, coat=1); fau = _mat("fauce_l", "#5a0815", .3, coat=.6); cuero = _piel("tapa2", "#5b2a1c", "#7d3b22", .55, 5); pal = _mat("renglon", "#7a5a3c", .95)
    for s in (0, 1):
        q = 1 if s else -1; g = _eje(k.root, (0, -D / 2, .75))
        if "libro%d" % s not in K_:
            bm = bmesh.new(); bm.from_mesh(base); r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, q), clear_inner=True); me = bpy.data.meshes.new("libro_m"); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in base.materials]; K_["libro%d" % s] = me
        _ob(K_["libro%d" % s], g, (0, D / 2, 0)); pw, pd = 4.45, D - .55; _ob(_caja((pw, pd, .06), hoja), g, (0, D / 2 - .02, q * .03))
        for i in range(7): _ob(_caja((pw * (.36 if i % 3 else .30), .05, .02), pal), g, (-pw * .24, D * .30 + i * .28, q * -.005)); _ob(_caja((pw * (.36 if i % 2 else .27), .05, .02), pal), g, (pw * .24, D * .30 + i * .28, q * -.005))
        R = random.Random(20 + s); y1 = D - .42; x1 = pw / 2 - .02; C = [V((-x1, D * .28, 0)), V((-x1, y1 - .25, 0)), V((-x1 + .25, y1, 0)), V((x1 - .25, y1, 0)), V((x1, y1 - .25, 0)), V((x1, D * .28, 0))]; P = []
        for a, b in zip(C, C[1:]): L = max(2, int((b - a).length / .12)); P += [a.lerp(b, i / L) for i in range(L)]
        vs, fs = _tubo([p + V((0, 0, 20)) for p in P + [C[-1]]], lambda i: (.17 + .03 * math.sin(i * 1.1), .20 + .03 * math.sin(i * 1.1)), False, 9); _ob(_malla("encial", [v - V((0, 0, 20)) for v in vs], fs, enc), g)
        dv, df = [], []; n = 9
        for i in range(n): x = -x1 + .25 + (2 * x1 - .5) * i / (n - 1) + (.10 if s else -.10); l = (1.15 if i in (2, 6) else .78) * R.uniform(.85, 1.12); v, f = _colmillo(V((x, y1 + .03, 0)), V((R.uniform(-.1, .1), .06, -q)).normalized(), V((0, 1, 0)), .20 * R.uniform(.9, 1.15), l, .12); b = len(dv); dv += v; df += [tuple(j + b for j in t) for t in f]
        for e in (-1, 1):
            for i in range(4): v, f = _colmillo(V((e * x1, D * .38 + i * .55, 0)), V((0, 0, -q)), V((e, 0, 0)), .17, .62 * R.uniform(.8, 1.1), .1); b = len(dv); dv += v; df += [tuple(j + b for j in t) for t in f]
        _ob(_malla("dientes_l", dv, df, _mat("marfil_s", "#f1e4c2", .2, coat=.8)), g)
        if s:
            for e in (-1, 1):
                z = T; gg = _eje(g, (1.12 * e, D - .62, z + .30)); gg.scale = (.68,) * 3; gg.rotation_euler = (rad(-14), 0, rad(-6 * e)); o = _ob(_ojo("ojo_verde"), gg); _pupila(o)
                for f in range(0, N, 4): _key(o, f + 1, None, (-24 + 3 * math.sin(f * .8), 0, 9 * e + 6 * math.sin(f * .2)))
                for arr, b0 in ((True, 32), (False, 38)):
                    m = _parpado(b0, arr=arr).copy(); m.materials.append(cuero); p = _ob(m, gg, (0, 0, 0), (0, -e * 24 if arr else e * 8, 0))
                    if arr: [_key(p, f + 1, None, (a, -e * 24, 0)) for t in (20, 66, 112) for f, a in ((t, 0), (t + 2, -42), (t + 4, 0))]
                ce = _ceja(); ce.materials.append(_piel("cejal", "#d98a2b", "#8a4d18", .35, 5)); _ob(ce, gg, (0, .55, 1.12), (18, -e * 24, 0))
        else:
            L = []; m = 20                                                  # lengua larga que sale por adelante y cuelga
            for i in range(m + 1): t = i / m; L.append(V((.25 * math.sin(t * 5), .5 + (D + .15) * min(1, t / .72) + .5 * max(0, t - .72), .20 + .42 * math.sin(math.pi * min(1, t / .78)) - 5.2 * max(0, t - .72) ** 1.35)))
            v, a = [], 10
            for i, p in enumerate(L):
                t = i / m; q_ = (L[min(m, i + 1)] - L[max(0, i - 1)]).normalized(); nu = V((1, 0, 0)).cross(q_).normalized(); w = .92 * (.8 + .3 * t) * max(.03, 1 - max(0, (t - .82) / .18) ** 2.3) ** .5
                for j in range(a): x, z = math.cos(6.2832 * j / a), math.sin(6.2832 * j / a); v.append(p + V((x * w, 0, 0)) + nu * (z * .16 - (.12 * (1 - abs(x)) if z > .3 else 0)))
            le = _ob(_malla("lengua_l", v, [(i * a + j, i * a + (j + 1) % a, (i + 1) * a + (j + 1) % a, (i + 1) * a + j) for i in range(m) for j in range(a)] + [tuple(range(m * a, (m + 1) * a))], _mat("lengua2", "#e8455f", .22, coat=.9)), g)
            for f in range(0, N, 3): _key(le, f + 1, None, (0, 0, 5 * math.sin(f * .5)), (1, 1, 1) if modo != "traga" else (1, max(.05, 1 - .75 * lim_((f - f0 + 7) / 5)), max(.05, 1 - .8 * lim_((f - f0 + 7) / 5))))
            _ob(_bola("garg", fau, 1, 24), g, (0, .35, .1), sc=(2.0, .5, .8))
        for f in range(0, N, 2):
            if modo == "traga": a = 58 if f < f0 - 3 else max(0, 58 * (1 - (f - f0 + 3) / 3)) if f < f0 else 3 * abs(math.sin((f - f0) * .7)) * math.exp(-(f - f0) * .08)
            else: a = 32 + 24 * math.sin(f * .62)
            _key(g, f + 1, None, (a if s else -a * .12, 0, 0))


BUILDERS = {f.__name__: f for f in (pelota_monstruo, pelota_estalla, pesa_monstruo, brocoli_monstruo, libro_monstruo)}
