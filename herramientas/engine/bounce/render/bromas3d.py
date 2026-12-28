"""Props del Short de las bromas hechos con modelos 3D libres (CC BY, ver assets/bromas/CREDITOS.md): araña peluda,
profe gallina, gorritos, tortas; más lágrimas de agua, charcos, confeti y el pantalón caído. Miran a +y."""
import math, os, random
import bpy
import numpy as np
from mathutils import Matrix, Vector as V

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "bromas")
_C, _M = {}, {}
N = 262


def _hex(c): return tuple((v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)))


def _mat(n, color="#ffffff", rough=.5, emit=0, alpha=1, coat=0, attr=None, spec=.5):
    if n in _M: return _M[n]
    m = _M[n] = bpy.data.materials.new("br_" + n); m.use_nodes = True; nt = m.node_tree
    b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); c = (*_hex(color), 1)
    b.inputs["Base Color"].default_value = c; b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Emission Color"].default_value = c; b.inputs["Emission Strength"].default_value = emit; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .03
    if alpha < 1: b.inputs["Alpha"].default_value = alpha; m.surface_render_method = "DITHERED"
    if attr:
        a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = attr; nt.links.new(a.outputs[0], b.inputs["Base Color"]); nt.links.new(a.outputs[0], b.inputs["Emission Color"])
    return m


def _ob(me, padre, loc=(0, 0, 0), rot=(0, 0, 0), sc=(1, 1, 1)):
    o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o); o.parent = padre
    o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; o.scale = sc; return o


def _eje(padre, loc=(0, 0, 0)):
    g = bpy.data.objects.new("eje", None); bpy.context.scene.collection.objects.link(g); g.parent = padre; g.location = loc; return g


def _malla(n, vs, fs, mat, suave=True):
    me = bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in vs], [], fs); me.materials.append(mat)
    if suave: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update(); return me


def _lathe(n, perfil, mat, lados=16):
    """Sólido de revolución sobre z: perfil = [(radio, z), ...]."""
    vs, fs = [], []
    for r, z in perfil: vs += [(r * math.cos(2 * math.pi * i / lados), r * math.sin(2 * math.pi * i / lados), z) for i in range(lados)]
    for j in range(len(perfil) - 1): fs += [(j * lados + i, j * lados + (i + 1) % lados, (j + 1) * lados + (i + 1) % lados, (j + 1) * lados + i) for i in range(lados)]
    return _malla(n, vs, fs, mat)


def _bola(n, mat, r=1, lados=24):
    return _lathe(n, [(r * math.sin(math.pi * i / 14) + 1e-4, -r * math.cos(math.pi * i / 14)) for i in range(15)], mat, lados)


def _glb(n):
    """Mallas del modelo ya puestas en el mundo: {nombre: malla}. Se carga una sola vez."""
    if n in _C: return _C[n]
    sc = bpy.context.scene; f0 = sc.frame_current; antes, acc = set(bpy.data.objects), set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=os.path.join(DIR, n + ".glb"))
    new = [o for o in bpy.data.objects if o not in antes]
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); out = {}
    for o in new:
        if o.type != "MESH" or o.name.startswith("Icosphere"): continue
        e = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e); me.transform(e.matrix_world); me.name = n + "_" + o.name; out[o.name.split(".00")[0] if o.name.startswith("Object") else o.name] = me
    for o in new: bpy.data.objects.remove(o, do_unlink=True)
    for a in set(bpy.data.actions) - acc: bpy.data.actions.remove(a)
    sc.frame_set(f0); _C[n] = out; return out


def _pts(me):
    a = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", a); return a.reshape(-1, 3)


def _pelo(me, n, largo, ancho, color, peina=(0, -.5, -.35), semilla=1, evita=None):
    """Mechones de pelo sobre la malla: n conitos con color por vértice (oscuro en la raíz, claro en la punta)."""
    R = np.random.default_rng(semilla); me.calc_loop_triangles(); P = _pts(me)
    t = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
    A, B, C = P[t[:, 0]], P[t[:, 1]], P[t[:, 2]]; nn = np.cross(B - A, C - A); ar = np.linalg.norm(nn, axis=1)
    vn = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("normal", vn); vn = vn.reshape(-1, 3)
    i = R.choice(len(t), n, p=ar / ar.sum()); u, v = R.random(n), R.random(n); s = u + v > 1; u[s], v[s] = 1 - u[s], 1 - v[s]; w = 1 - u - v
    p = A[i] * w[:, None] + B[i] * u[:, None] + C[i] * v[:, None]; q = vn[t[i, 0]] * w[:, None] + vn[t[i, 1]] * u[:, None] + vn[t[i, 2]] * v[:, None]; q /= np.linalg.norm(q, axis=1)[:, None] + 1e-9
    if evita is not None: ok = ~evita(p); p, q = p[ok], q[ok]
    m = len(p); d = q + np.array(peina) + R.normal(0, .22, (m, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
    L = largo * R.uniform(.6, 1.25, m)[:, None]; x = np.cross(d, R.normal(size=(m, 3))); x /= np.linalg.norm(x, axis=1)[:, None]; y = np.cross(d, x)
    r = ancho * R.uniform(.7, 1.3, m)[:, None]; b0 = p - q * largo * .12
    vs = np.stack([b0 + x * r, b0 + (-.5 * x + .87 * y) * r, b0 + (-.5 * x - .87 * y) * r, p + d * L + np.array((0, 0, -.18)) * L], 1).reshape(-1, 3)
    k = np.arange(m)[:, None] * 4; fs = np.concatenate([k + [0, 1, 3], k + [1, 2, 3], k + [2, 0, 3]])
    h = _malla(me.name + "_pelo", vs, fs.tolist(), _mat("pelo", rough=.75, attr="col", emit=.05, spec=.2))
    c = color(p) * R.uniform(.82, 1.14, m)[:, None]; col = np.ones((m, 4, 4)); col[:, :3, :3] = (c * .55)[:, None]; col[:, 3, :3] = np.minimum(1, c * 1.45 + .02)
    h.color_attributes.new("col", "FLOAT_COLOR", "POINT").data.foreach_set("color", col.ravel())
    h.normals_split_custom_set_from_vertices(np.repeat(q + d * .35, 4, 0).tolist()); return h


VIO, ROSA, OSC, CEL = (np.array(_hex(c)) for c in ("#6a35d8", "#ff6ac2", "#36187f", "#58d6ff"))
E_ = .49                                    # el modelo mide 11.5 de ancho: queda en 5.6


def _arana_partes():
    if "arana_lista" in _C: return _C["arana_lista"]
    G = _glb("arana"); T = Matrix.Scale(E_, 4) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation((0, 0, .15)); out = []
    ojos = [np.array(((.38, 1.72, 2.25)))]
    for n, me in G.items():
        me.transform(T); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); P = _pts(me); lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2
        me.materials.clear()
        if "Eye" in n:
            me.materials.append(_mat("ojo", "#0b0616", .04, coat=1)); out.append(("ojo", me, c, (hi - lo) / 2)); continue
        if "jaws" in n:
            me.materials.append(_mat("piel_rosa", "#c23a92", .6)); h = _pelo(me, 700, .11, .022, lambda p: ROSA[None] * np.ones((len(p), 1)), (0, .3, -.7), 5); out.append(("boca", me, c, h)); continue
        me.materials.append(_mat("piel", "#2c1468", .8))
        if n.startswith("Cube.009"):                                       # panza: rayas y manchas rosas
            def col(p, lo=lo, hi=hi):
                u = (p[:, 1] - lo[1]) / (hi[1] - lo[1]); r = (np.sin(u * 19 + np.abs(p[:, 0]) * 2.2) > .55)[:, None]; return np.where(r, ROSA, np.where((p[:, 2] < lo[2] + .5)[:, None], OSC, VIO))
            h = _pelo(me, 9000, .34, .03, col, (0, -.75, .05), 2)
        elif n.startswith("Cube.003"):                                     # cabeza: flequillo más claro, sin pelo en los ojos
            h = _pelo(me, 6000, .25, .025, lambda p: np.where(((np.abs(p[:, 0]) < .16) & (p[:, 2] > 2.4))[:, None], ROSA, VIO), (0, -.35, .25), 3, lambda p: (p[:, 1] > 1.28) & (p[:, 2] > 1.75) & (p[:, 2] < 2.62) & (np.abs(p[:, 0]) < 1.05))
        else:                                                              # patas a rayas
            s = 1 if c[0] > 0 else -1; j = V((s * .72, float(np.clip(c[1], -.8, 1.0)), 1.55)); me.transform(Matrix.Translation(-j)); jj = np.array(j)
            h = _pelo(me, 1500, .17, .02, lambda p, jj=jj: np.where((np.sin((p[:, 2] + jj[2]) * 7.5) > .35)[:, None], ROSA, VIO), (0, 0, -.6), 7 + int(c[1] * 10) % 50)
            out.append(("pata", me, j, h)); continue
        out.append(("cuerpo", me, c, h))
    _C["arana_lista"] = out; return out


def _arana(k, cara="feliz", vel=1.0, gorro=False):
    r = k.root; bl = _bola("brillo", _mat("brillo", "#ffffff", .2, emit=1.2)); i = 0; cu = _eje(r)
    for f in range(1, N, 3): cu.location = (0, 0, .07 * math.sin(f * .35 * vel)); cu.rotation_euler = (0, math.radians(2.0 * math.sin(f * .22 * vel)), 0); cu.keyframe_insert("location", frame=f); cu.keyframe_insert("rotation_euler", frame=f)
    for t, me, c, x in _arana_partes():
        if t == "pata":
            g = _eje(cu, c); _ob(me, g); _ob(x, g); s = 1 if c.x > 0 else -1; i += 1
            for f in range(1, N, 2): a = f * .42 * vel + i * 2.3; g.rotation_euler = (math.radians(9 * math.sin(a)), math.radians(-s * 7 * max(0, math.cos(a))), math.radians(7 * math.cos(a))); g.keyframe_insert("rotation_euler", frame=f)
        elif t == "ojo":
            gr = max(x) > .3; e = 1.28 if gr else 1.15; o = _ob(me, cu, tuple(c * (1 - e) + (np.array((0, .06, 0)))), sc=(e,) * 3); q = max(x) * e
            _ob(bl, cu, (c[0] - .30 * q, c[1] + .06 + .80 * q, c[2] + .42 * q), sc=(.27 * q,) * 3); _ob(bl, cu, (c[0] + .30 * q, c[1] + .06 + .88 * q, c[2] - .28 * q), sc=(.12 * q,) * 3)
            if gr:                                                         # iris violeta alrededor de la pupila y cejas de pelo
                _ob(_lathe("iris", [(.52 * q, 0), (.80 * q, -.16 * q)], _mat("iris", "#b56bff", .1, emit=.55, coat=1), 28), cu, (c[0], c[1] + .06 + .885 * q, c[2]), (-90, 0, 0))
                s = 1 if c[0] > 0 else -1; ce = _C.get("ceja") or _C.setdefault("ceja", _pelo(_bola("cj", _mat("piel")), 260, .55, .13, lambda p: OSC[None] * np.ones((len(p), 1)), (0, .1, .3), 4))
                if cara == "triste": _ob(ce, cu, (c[0] * 1.05, c[1] + .22, c[2] + .56), (0, s * 28, 0), (.27, .10, .07))
        elif t == "boca": _ob(me, cu); _ob(x, cu); _ob(_lathe("colmillo", [(.001, -.32), (.05, -.2), (.09, 0), (.001, .02)], _mat("diente", "#fffdf4", .2, coat=.6)), cu, (c[0] * .8, c[1] + .10, c[2] - .30), (8, 0, 0))
        else: _ob(me, cu); _ob(x, cu)
    if cara == "triste":
        for s in (-1, 1):
            _ob(_malla_hilo([(s * .42, 1.98, 1.98), (s * .50, 2.08, 1.6), (s * .56, 2.0, 1.15), (s * .56, 1.8, .7)], (.03, .13, .13, .06)), cu)
            for q in range(4): _gota(cu, s, q, (.42, 2.05, 2.0), 1.5)
    if gorro:
        g = _eje(cu, (0, .72, 2.88)); g.rotation_euler = (math.radians(4), 0, 0); _gorro(g, "gorrito", 1.05)


def arana(k): _arana(k)
def arana_triste(k): _arana(k, "triste", .5)
def arana_gorrito(k): _arana(k, "feliz", 1.0, True)


# ------------------------------------------------------------------ agua

def _agua(): return _mat("agua", "#6cc9fb", .03, emit=.28, coat=1, spec=1)


def _malla_hilo(P, radios, lados=10):
    """Chorrito de agua chato que baja por la cara."""
    vs, fs = [], []; P = [V(p) for p in P]; Q, Rr = [], []
    for i in range(len(P) - 1):
        for u in (0, .33, .66): Q.append(P[i].lerp(P[i + 1], u)); Rr.append(radios[i] + (radios[i + 1] - radios[i]) * u)
    Q.append(P[-1]); Rr.append(.01)
    for q, r in zip(Q, Rr): vs += [(q.x + r * math.cos(2 * math.pi * i / lados), q.y + .55 * r * math.sin(2 * math.pi * i / lados), q.z) for i in range(lados)]
    for j in range(len(Q) - 1): fs += [(j * lados + i, j * lados + (i + 1) % lados, (j + 1) * lados + (i + 1) % lados, (j + 1) * lados + i) for i in range(lados)]
    return _malla("hilo", vs, fs, _agua())


def _gota(padre, s, q, ojo, e=1.0):
    """Gota con forma de gota que salta del ojo, crece, cae y apunta hacia donde va."""
    me = _C.get("gota") or _C.setdefault("gota", _lathe("gota", [(.001, 1.7), (.10, 1.35), (.28, .85), (.62, .30), (.92, -.15), (1.0, -.45), (.88, -.85), (.55, -1.15), (.001, -1.3)], _agua(), 18))
    R = random.Random(q * 7 + (3 if s > 0 else 0)); o = _ob(me, padre); vx, vz, dur, ph, tam = R.uniform(.55, 1.25), R.uniform(.55, 1.05), 20, .13 * (s > 0), R.uniform(.105, .15) * e
    for f in range(1, N):
        u = (f / dur + ph + q * .25) % 1.0; o.location = (s * (ojo[0] + e * vx * u), ojo[1] + e * .45 * u, ojo[2] + e * (vz * u - 2.9 * u * u))
        d = V((s * vx, .45, vz - 5.8 * u)); o.rotation_euler = (-d).to_track_quat("Z", "Y").to_euler(); z = tam * min(1, u * 7 + .02) * min(1, (1 - u) * 6 + .02); o.scale = (z, z, z)
        for c in ("location", "rotation_euler", "scale"): o.keyframe_insert(c, frame=f)


def lagrimas(k):
    """Llanto a chorros: dos hilos de agua por los cachetes y gotas que saltan. Para la cabeza."""
    for s in (-1, 1):
        _ob(_malla_hilo([(s * .25, .62, .60), (s * .27, .66, .42), (s * .29, .66, .22), (s * .29, .62, .02)], (.02, .10, .10, .07)), k.root)
        for q in range(4): _gota(k.root, s, q, (.30, .66, .62))


def charco(k):
    """Charco de lágrimas: borde irregular, agua clara y ondas que se abren."""
    R = random.Random(4); f = [R.uniform(0, 6.28) for _ in range(4)]; n = 64
    def rad(a): return 2.1 + .22 * math.sin(3 * a + f[0]) + .14 * math.sin(5 * a + f[1]) + .08 * math.sin(9 * a + f[2])
    vs, fs = [], []
    for u, z in ((1.0, .0), (.985, .035), (.95, .055), (.6, .06), (.02, .06)): vs += [(u * rad(2 * math.pi * i / n) * math.cos(2 * math.pi * i / n), u * rad(2 * math.pi * i / n) * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    for j in range(4): fs += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    _ob(_malla("charco", vs, fs, _mat("charco", "#4aa9e6", .03, emit=.12, coat=1, spec=1)), k.root)
    an = _lathe("onda", [(.96, 0), (.98, .015), (1.0, .02), (1.02, .015), (1.04, 0)], _mat("onda", "#a5dcfa", .05, emit=.2), 48)
    for i in range(5):
        o = _ob(an, k.root, (R.uniform(-.9, .9), R.uniform(-.9, .9), .06)); ph = R.random()
        for g in range(1, N): u = (g / 22 + ph) % 1.0; e = .06 + .8 * u; o.scale = (e, e, .9 * (1 - u) + .01); o.keyframe_insert("scale", frame=g)


# ------------------------------------------------------------------ gallina

def profe_gallina(k, profe=True):
    """El profe convertido en gallina: anteojos, pelo gris despeinado y corbata. 4.7 de alto."""
    G = _glb("gallina"); e = 1.62
    if "gal" not in _C:
        T = Matrix.Scale(e, 4) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation((-.07, 0, 1.21))
        for me in G.values():                                              # el modelo mira 28 grados al costado: se endereza la cabeza
            me.transform(T); P = _pts(me); u = np.clip((P[:, 2] - 2.9) / .8, 0, 1) * (P[:, 1] > 0); u = u * u * (3 - 2 * u) * math.radians(28); x, y = P[:, 0].copy(), P[:, 1] - 1.7
            P[:, 0], P[:, 1] = x * np.cos(u) - y * np.sin(u), x * np.sin(u) + y * np.cos(u) + 1.7; me.vertices.foreach_set("co", P.ravel()); me.update(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        _C["gal"] = 1
        print("GALLINA", {n: (_pts(m).min(0).round(2).tolist(), _pts(m).max(0).round(2).tolist()) for n, m in G.items()})
    g = _eje(k.root); ca = _eje(g)
    for n, me in G.items():
        if "20" in n or "11" in n: continue                                             # los huevos del modelo no van
        _ob(me, g)
    w = _mat("pluma", "#fffaf0", .9); w2 = _mat("pluma2", "#e9dcc6", .9)
    pl = _lathe("pl", [(.001, 0), (.16, .15), (.22, .5), (.19, .9), (.10, 1.12), (.001, 1.2)], w, 12); pl2 = _lathe("pl2", [(.001, 0), (.16, .15), (.22, .5), (.19, .9), (.10, 1.12), (.001, 1.2)], w2, 12)
    for s in (-1, 1):                                                      # alas de plumas que aletean
        al = _eje(g, (s * 1.12, .2, 2.55))
        for i in range(6): _ob(pl if i % 2 else pl2, al, (s * .05 * i, .35 - .17 * i, -.02 * i), (118 + 9 * i, 0, s * -14), (1, .32, 1.0 + .08 * i))
        for i in range(4): _ob(pl, al, (s * (.10 + .03 * i), .40 - .2 * i, .05), (122 + 8 * i, 0, s * -10), (1, .35, .62))
        for f in range(1, N, 2): al.rotation_euler = (0, math.radians(-s * (34 + 34 * math.sin(f * .9))), 0); al.keyframe_insert("rotation_euler", frame=f)
    _C["gal_cabeza"] = ca; cx, cy, cz = CAB
    mo = _mat("marco", "#14161c", .25, coat=1); aro = _aro(.27, .05, mo)
    if not profe:                                                          # gallina común: ojos grandes sin anteojos
        for s in (-1, 1): _ob(_bola("ojo_g", _mat("blanco_ojo", "#ffffff", .1, coat=1)), ca, (cx + s * .30, cy - .06, cz), sc=(.25, .14, .25)); _ob(_bola("pup", _mat("ojo", "#0b0616", .04, coat=1)), ca, (cx + s * .27, cy + .06, cz), sc=(.10, .06, .11))
        return ca
    for s in (-1, 1): _ob(aro, ca, (cx + s * .30, cy + .08, cz), (90, 0, 0)); _ob(_lathe("vidrio", [(.27, 0), (.001, .01)], _mat("vidrio", "#dff4ff", .02, alpha=.12, coat=1), 24), ca, (cx + s * .30, cy + .12, cz), (-90, 0, 0)); _ob(_bola("ojo_g", _mat("blanco_ojo", "#ffffff", .1, coat=1)), ca, (cx + s * .30, cy - .06, cz), sc=(.25, .14, .25)); _ob(_bola("pup", _mat("ojo", "#0b0616", .04, coat=1)), ca, (cx + s * .27, cy + .06, cz), sc=(.09, .06, .10))
    _ob(_aro(.09, .035, mo), ca, (cx, cy + .06, cz + .03), (90, 0, 0), (1.0, 1, .5))
    gris = lambda p: np.array(_hex("#9c9ca6"))[None] * np.ones((len(p), 1))
    pe = _C.get("pelo_g") or _C.setdefault("pelo_g", _pelo(_bola("base_pelo", _mat("gris", "#8d8d95", .9)), 420, .95, .16, gris, (0, 0, .35), 9))
    for s in (-1, 1): _ob(pe, ca, (cx + s * .46, cy - .52, cz + .12), sc=(.20, .30, .30))
    co = _mat("corbata", "#c21f2e", .6); _ob(_caja((.26, .14, .22), co), g, (cx, cy - .10, cz - .86), (14, 0, 0)); _ob(_malla("corbata", [(-.10, 0, 0), (.10, 0, 0), (.21, 0, -.85), (0, 0, -1.12), (-.21, 0, -.85), (-.10, .07, 0), (.10, .07, 0), (.21, .07, -.85), (0, .07, -1.12), (-.21, .07, -.85)], [(5, 6, 7, 8, 9), (4, 3, 2, 1, 0), (0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (3, 4, 9, 8), (4, 0, 5, 9)], co, False), g, (cx, cy - .06, cz - .94), (-4, 0, 0))


CAB = (.0, 2.42, 4.02)                       # centro de los anteojos (medido en las fotos)


def _aro(R, r, m):
    vs, fs, a, b = [], [], 28, 8
    for i in range(a):
        for j in range(b): t, q = 2 * math.pi * i / a, 2 * math.pi * j / b; vs.append(((R + r * math.cos(q)) * math.cos(t), (R + r * math.cos(q)) * math.sin(t), r * math.sin(q)))
    for i in range(a):
        for j in range(b): fs.append((i * b + j, (i + 1) % a * b + j, (i + 1) % a * b + (j + 1) % b, i * b + (j + 1) % b))
    return _malla("aro", vs, fs, m)


def _caja(t, m):
    x, y, z = (v / 2 for v in t); return _malla("caja", [(a, b, c) for a in (-x, x) for b in (-y, y) for c in (-z, z)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, False)


def huevo(k):
    o = _ob(_lathe("huevo", [(.52 * math.sin(math.pi * i / 16) * (1 - .16 * -math.cos(math.pi * i / 16)) + 1e-4, .66 - .66 * math.cos(math.pi * i / 16)) for i in range(17)], _mat("cascara", "#ffe9cf", .32, coat=.4), 32), k.root)
    R = random.Random(3); p = _bola("peca", _mat("peca", "#c99a6b", .5), 1, 10)
    for _ in range(22): a, u = R.uniform(0, 6.28), R.uniform(.3, 1.1); r = .515 * math.sqrt(max(0, 1 - ((u - .62) / .68) ** 2)); s = R.uniform(.018, .04); _ob(p, k.root, (r * math.cos(a), r * math.sin(a), u), sc=(s, s, s))


# ------------------------------------------------------------------ fiesta

def _gorro(padre, n, e=1.0, giro=0):
    """Gorrito parado en z = 0 (la base), 1.55 de alto, con pompón y borde de guirnalda."""
    if n + "_ok" not in _C:
        G = _glb(n)
        if n == "gorrito":
            cu, po = next(m for q, m in G.items() if "body" in q), next(m for q, m in G.items() if "bonbon" in q); P = _pts(cu); b = P[P[:, 2] < 3.6]; c = V((0, (P[:, 1].min() + P[P[:, 2] < 4][:, 1].max()) / 2, P[P[:, 2] < 4][:, 2].mean())); top = V(_pts(po).mean(0))
            r = (top - c).rotation_difference(V((0, 0, 1))).to_matrix().to_4x4(); T = Matrix.Diagonal((.62 / 6.75, .62 / 6.75, 1.62 / (top - c).length, 1)) @ r @ Matrix.Translation(-c); cu.transform(T); ms = [cu]
        else:
            cu = next(m for q, m in G.items() if "Hat" in q); cu.transform(Matrix.Diagonal((.0062, .0062, .0077, 1)) @ Matrix.Translation((0, 0, 100))); ms = [cu]
        for m in ms: m.polygons.foreach_set("use_smooth", [True] * len(m.polygons))
        col = {"gorrito": "#ffd53d", "gorrito_color": "#ff4fa0"}[n]; c_ = np.array(_hex(col)); f = lambda p: c_[None] * np.ones((len(p), 1))
        pom = _pelo(_bola("pom", _mat("pom")), 420, .75, .13, f, (0, 0, .1), 6); gui = _pelo(_aro(.62, .06, _mat("pom")), 520, .17, .03, f, (0, 0, 0), 8); _C[n + "_ok"] = (ms, pom, gui)
    ms, pom, gui = _C[n + "_ok"]; g = _eje(padre); g.rotation_euler = (0, math.radians(7), math.radians(giro)); g.scale = (e,) * 3
    for m in ms: _ob(m, g)
    _ob(pom, g, (0, 0, 1.60), sc=(.17,) * 3); _ob(gui, g, (0, 0, .05))


def gorrito(k): _gorro(_eje(k.root, (0, 0, 1.15)), "gorrito")
def gorrito_color(k): _gorro(_eje(k.root, (0, 0, 1.15)), "gorrito_color")


def _torta(k, n, ancho):
    if n + "_ok" not in _C:
        G = list(_glb(n).values()); P = np.concatenate([_pts(m) for m in G]); lo, hi = P.min(0), P.max(0); e = ancho / (hi[0] - lo[0]); T = Matrix.Scale(e, 4) @ Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))
        obs = []
        for m in G: m.transform(T); m.polygons.foreach_set("use_smooth", [True] * len(m.polygons)); obs.append(_ob(m, None))
        bpy.ops.object.select_all(action="DESELECT")
        for o in obs: o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); me = obs[0].data; bpy.data.objects.remove(obs[0], do_unlink=True); _C[n + "_ok"] = me
    _ob(_C[n + "_ok"], k.root)


def torta(k): _torta(k, "torta", 2.7)
def torta_fresa(k):
    _torta(k, "torta_fresa", 2.9)
    for i in range(3): a = i * 2.09 + .5; x, y = .34 * math.cos(a), .34 * math.sin(a); k.cyl(.06, .6, (x, y, 1.5), ("#1f7bff", "#22c55e", "#ff4fa0")[i]); _ob(_C.get("llama") or _C.setdefault("llama", _lathe("llama", [(.001, -.12), (.07, -.02), (.08, .05), (.04, .16), (.001, .26)], _mat("llama", "#ffb52e", .5, emit=3), 12)), k.root, (x, y, 1.92))


def confeti(k):
    """Lluvia de papelitos: 9 de ancho, 5 de fondo y 11 de alto, en ciclo."""
    R = random.Random(5); C = [_malla("papel", [(-.11, 0, -.07), (.11, 0, -.07), (.11, .03, .07), (-.11, .03, .07)], [(0, 1, 2, 3)], _mat("papel" + c, c, .5, emit=.25), False) for c in ("#ff3d6e", "#ffd53d", "#2fa8ff", "#3ddc7a", "#b45cff", "#ff8a2a")]
    for i in range(130):
        o = _ob(C[i % 6], k.root); o.visible_shadow = False; x, y, z, v, w = R.uniform(-5.5, 5.5), R.uniform(-3, 5), R.uniform(0, 12), R.uniform(.09, .16), R.uniform(.2, .5) * R.choice((-1, 1))
        for f in range(1, 90, 2): o.location = (x + .35 * math.sin(f * .13 + i), y, (z - v * f) % 12); o.rotation_euler = (w * f, w * f * .7 + i, i); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)


def tobillo_pantalon(k):
    """Pantalón violeta caído: tela arrugada sobre el zapato, con el cinturón encima."""
    R = random.Random(2); f = [R.uniform(0, 6.28) for _ in range(9)]; n, vs, fs = 40, [], []; per = [(.50, .02), (.80, .02), (.88, .14), (.74, .27), (.84, .36), (.70, .50), (.78, .60), (.63, .73), (.69, .82), (.58, .90), (.50, .80)]
    for j, (r, z) in enumerate(per):
        for i in range(n): a = 2 * math.pi * i / n; w = 1 + .045 * math.sin(4 * a + f[j % 9]) + .03 * math.sin(7 * a + f[(j + 3) % 9]); vs.append((r * w * math.cos(a), r * w * math.sin(a) + .05, z + .05 * math.sin(3 * a + f[(j + 5) % 9]) * (z > .1)))
    for j in range(len(per) - 1): fs += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    _ob(_malla("tela", vs, fs, _mat("tela", "#4a2696", .95, spec=.15)), k.root); k.box((1.02, 1.5, .34), (0, .30, .12), "#15161c", bevel=.12, rough=.25)
    ci = _ob(_aro(.66, .055, _mat("cuero", "#1b1210", .45)), k.root, (0, .05, .84), (-6, 0, 0), (1, 1, 1.7)); k.box((.30, .08, .24), (0, .77, .78), "#ffcf3a", bevel=.04, rough=.2)


def calzon_pierna(k):
    """Pierna sin pantalón: boxer de tela con patitos (estampa propia, boxer.png), elástico y vuelo abajo; piel debajo."""
    k.box((1.05, 1.05, 2.0), (0, 0, .98), "#f0c3a0", bevel=.05, rough=.8)
    if "boxer" not in _M:
        m = _mat("boxer", "#ffffff", .92, spec=.12); nt = m.node_tree; b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(DIR, "boxer.png")); nt.links.new(t.outputs[0], b.inputs["Base Color"])
    n, h0, h1 = 96, .98, 2.03; filas = [(v, 0) for v in np.linspace(1, 0, 23)] + [(.02, -.05), (.10, -.07)]; vs, fs = [], []
    per = []                                                             # contorno cuadrado con puntas redondas, recorrido parejo
    for i in range(1440): a = 2 * math.pi * i / 1440; c, s = math.cos(a), math.sin(a); r = (abs(c) ** 7 + abs(s) ** 7) ** (-1 / 7); per.append((r * c, r * s))
    L = np.cumsum([0] + [math.dist(per[i], per[(i + 1) % 1440]) for i in range(1440)]); idx = [int(np.searchsorted(L, L[-1] * i / n)) % 1440 for i in range(n)]
    for v, dr in filas:
        cin = max(0, (v - .82) / .18); vuelo = (1 - v) ** 1.6; inf = math.sin(math.pi * min(1, v / .84)) * .035 if v < .84 else 0
        for i in range(n):
            u = i / n; pl = .030 * math.sin(2 * math.pi * 7 * u + 1.3) * vuelo + .014 * math.sin(2 * math.pi * 13 * u + 5 * v) * (.3 + vuelo) + (.012 * math.sin(2 * math.pi * 24 * u) * math.exp(-((v - .80) / .07) ** 2))
            r = .565 + inf + .075 * vuelo + pl * (cin == 0) + dr; x, y = per[idx[i]]
            vs.append((r * x, r * y, h0 + (h1 - h0) * v + .022 * math.sin(2 * math.pi * 5 * u + .8) * vuelo))
    for j in range(len(filas) - 1): fs += [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for i in range(n)]
    me = _malla("boxer", vs, fs, _M["boxer"]); uv = me.uv_layers.new(name="uv")
    for p in me.polygons:
        i0 = p.index % n
        for li in p.loop_indices:
            q = me.loops[li].vertex_index; i, j = q % n, q // n; i = n if i0 == n - 1 and i == 0 else i; uv.data[li].uv = (-(i / n) * 1.0 + .25 + .125 * .25, filas[j][0])
    _ob(me, k.root)
