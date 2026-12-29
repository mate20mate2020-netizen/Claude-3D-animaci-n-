"""Props del Short de los ñoquis del 29: plato de ñoquis, lluvias de 100 cosas, cucarachas, calendario, billetera, y multitudes
de personajes hechas con copias livianas (una malla por pose). Algunos reciben un dato después de "#": "lluvia#billete,2"."""
import math, os, random, sys
import bpy
from bromas3d import _mat, _ob, _eje, _malla, _lathe, _bola, _caja, _aro, _torta, _C, N

AQ = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(AQ, "..", ".."); T_ = {}


def _une(k):
    """Junta todo lo hecho en un Kit en una sola malla."""
    obs = [o for o in k.root.children_recursive if o.type == "MESH"]; bpy.context.view_layer.update(); bpy.ops.object.select_all(action="DESELECT")
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.convert(target="MESH"); bpy.ops.object.join(); o = bpy.context.view_layer.objects.active
    me = o.data; me.transform(o.matrix_world); bpy.data.objects.remove(o, do_unlink=True); return me


def _una(n, f):                                                            # malla única de un prop, hecha una sola vez
    if n not in T_:
        from proplib import Kit
        q = Kit("molde_" + n); f(q); T_[n] = _une(q)
    return T_[n]


def _key(o, f, loc=None, rot=None, sc=None):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_euler = [math.radians(a) for a in rot]; o.keyframe_insert("rotation_euler", frame=f)
    if sc is not None: o.scale = (sc,) * 3 if isinstance(sc, (int, float)) else sc; o.keyframe_insert("scale", frame=f)


# ------------------------------------------------------------------ platos
def _plato(padre, r=1.2, z=0):
    e = r / 1.2; g = _eje(padre, (0, 0, z)); g.scale = (e,) * 3
    _ob(_lathe("plato", [(.001, 0), (.7, 0), (1.15, .14), (1.2, .2), (1.1, .19), (.75, .08), (.001, .08)], _mat("losa", "#ffffff", .15, coat=1), 40), g)
    _ob(_lathe("borde", [(1.205, .197), (1.16, .206), (1.05, .176), (1.06, .165)], _mat("borde_a", "#2f6fe0", .15, coat=1), 40), g); return g


def plato_liso(k): _plato(k.root)
def plato_cabeza(k): _ob(_aro(1.17, .075, _mat("borde_a", "#2f6fe0", .15, coat=1)), _plato(k.root, 1.15, 1.18), (0, 0, .19))


def plato_noquis(k):
    """Montaña de ñoquis con tuco y queso."""
    _plato(k.root); R = random.Random(29); m = _mat("noqui", "#ffe2a0", .55, coat=.15); s = _mat("tuco", "#d8321c", .18, coat=.8)
    vs = [(.27 * math.sin(math.pi * i / 10) ** .7 + 1e-4, -.36 + .72 * i / 10) for i in range(11)]; me = _lathe("noqui", [(r * (1 - .10 * (i % 2)), z) for i, (r, z) in enumerate(vs)], m, 14)
    for q, (n, r, z) in enumerate(((14, .78, .24), (10, .50, .50), (6, .26, .76), (1, 0, .96))):
        for i in range(n): a = 6.283 * i / n + q; _ob(me, k.root, (r * math.cos(a), r * math.sin(a), z), (90 + R.uniform(-20, 20), R.uniform(-15, 15), R.uniform(0, 180)), (.9,) * 3)
    n = 28; v2 = [(0, 0, 1.24)] + [(r * (1 + .16 * math.sin(5 * a + r)) * math.cos(a), r * (1 + .16 * math.sin(5 * a + r)) * math.sin(a), z) for r, z in ((.3, 1.16), (.52, .92), (.72, .60)) for a in (6.283 * i / n for i in range(n))]
    f2 = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n) for j in range(2) for i in range(n)]
    _ob(_malla("tuco", v2, f2, s), k.root); q = _caja((.05, .16, .03), _mat("queso", "#fff6cf", .7))
    for _ in range(46): a, r = R.uniform(0, 6.28), R.uniform(0, .5); _ob(q, k.root, (r * math.cos(a), r * math.sin(a), 1.27 - .62 * r), (R.uniform(-30, 30), R.uniform(-30, 30), R.uniform(0, 180)))
    h = _malla("hoja", [(0, -.2, 0), (.12, 0, .04), (0, .22, .02), (-.12, 0, .04)], [(0, 1, 2, 3)], _mat("albahaca", "#3f9a3a", .5))
    for a in (20, 140, 260): _ob(h, k.root, (.12 * math.cos(math.radians(a)), .12 * math.sin(math.radians(a)), 1.30), (12, 0, a), (1.4,) * 3)


def plato_roto(k):
    """El plato estalla en pedazos en el cuadro dado."""
    f0 = int(k.arg or 0); R = random.Random(8); m = _mat("losa", "#ffffff", .15, coat=1); b = _mat("borde_a", "#2f6fe0", .15, coat=1)
    for i in range(16):
        a, da = i * .3927, .36; vs = [(0, 0, 0), (1.1 * math.cos(a), 1.1 * math.sin(a), 0), (1.1 * math.cos(a + da), 1.1 * math.sin(a + da), 0)]; c = [sum(v[j] for v in vs) / 3 for j in range(3)]
        P = [(v[0] - c[0], v[1] - c[1], z) for z in (-.04, .04) for v in vs]; o = _ob(_malla("casco", P, [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], (m, m, b)[i % 3], False), k.root)
        v = (R.uniform(2.5, 5) * math.cos(a), R.uniform(2.5, 5) * math.sin(a), R.uniform(5, 9)); g = [R.uniform(-900, 900) for _ in range(3)]
        for f in range(0, 60, 2): t = max(0, f - f0) / 24; z = v[2] * t - 13 * t * t; _key(o, f + 1, (c[0] + v[0] * t, c[1] + v[1] * t, z), [w * t for w in g], 1 if f >= f0 else .001)


# ------------------------------------------------------------------ 100 cosas
def _moneda(q):
    q.cyl(.42, .12, (0, 0, 0), "#f5b91e", sides=28, rough=.22); q.cyl(.31, .15, (0, 0, 0), "#ffdc5a", sides=24, rough=.25); q.box((.09, .32, .18), (0, 0, 0), "#d08e10", bevel=.02)
def _billete(q):
    q.box((1.5, .78, .03), (0, 0, 0), "#63bd6c", rough=.85, bevel=.01); q.box((1.32, .62, .04), (0, 0, 0), "#9fe0a4", rough=.85, bevel=.01); q.cyl(.23, .05, (0, 0, 0), "#e9ffe6", sides=22, rough=.85)
    q.box((.07, .3, .06), (0, 0, 0), "#2f8a3d", bevel=0); [q.box((.2, .07, .06), (0, y, 0), "#2f8a3d", bevel=0) for y in (-.1, 0, .1)]; [q.box((.16, .12, .05), (x, y, 0), "#3b9a48", bevel=0) for x in (-.55, .55) for y in (-.2, .2)]
def _cucaracha(q):
    """Cucaracha brillante de 1.5 de largo, mira a +y."""
    c, c2, o = "#7a3a14", "#5a270c", "#2a1206"
    q.sphere(.5, (0, -.12, .26), c, (.68, 1.3, .42), rough=.12); q.sphere(.34, (0, .46, .28), c2, (1.05, .72, .6), rough=.12); q.sphere(.2, (0, .72, .22), o, (1, .8, .8), rough=.2)
    q.box((.02, .95, .03), (0, -.22, .475), o, bevel=0)
    for s in (-1, 1):
        q.ball(.085, (s * .13, .83, .30), "#ffffff", rough=.1); q.ball(.045, (s * .14, .90, .31), "#111111", rough=.1)
        q.cyl(.018, .9, (s * .22, 1.16, .5), o, rot=(-62, s * 22, 0), sides=6)
        for i, y in enumerate((.35, .02, -.32)): q.cyl(.035, .42, (s * .42, y, .26), o, rot=(0, s * 68, s * (18 - 22 * i)), sides=8); q.cyl(.025, .36, (s * .68, y + .09 - .1 * i, .13), o, rot=(0, s * 142, 0), sides=8)


def moneda(k): _ob(_una("moneda", _moneda), k.root)
def billete(k): _ob(_una("billete", _billete), k.root)
def cucaracha(k):
    o = _ob(_una("cucaracha", _cucaracha), k.root)
    for f in range(1, N, 2): _key(o, f, None, (0, 5 * (-1) ** (f // 2), 5 * (-1) ** (f // 2)))


def lluvia(k):
    """100 cosas que estallan desde el origen en el cuadro dado y caen: "lluvia#billete,2"."""
    n, f0 = (k.arg + ",0").split(",")[:2]; f0 = int(f0); me = _una(n, dict(moneda=_moneda, billete=_billete)[n]); R = random.Random(29); pap = n == "billete"
    for i in range(100):
        o = _ob(me, k.root); a = R.uniform(0, 6.283); vh, vz = R.uniform(1.5, 7.5), R.uniform(9, 19); g = [R.uniform(-420, 420) for _ in range(3)]; d = R.uniform(0, 9); e = R.uniform(.85, 1.15)
        for f in range(0, 84, 2):
            t = max(0, f - f0 - d) / 24; G = 11 if pap else 17; z = vz * t - G * t * t
            if pap and t > vz / G / 2: q = t - vz / G / 2; z = vz * vz / G / 4 - 3.4 * q                              # los billetes bajan planeando
            y = vh * math.sin(a) * t; _key(o, f + 1, (vh * math.cos(a) * t + (.5 * math.sin(t * 5 + i) if pap else 0), y, max(-2.7 + .12 * (i % 4), z)), [w * min(t, 1.6) for w in g], e if f >= f0 + d else .001)


def tortas_100(k):
    """100 tortas que caen del cielo y se amontonan alrededor del origen (queda un hueco al medio)."""
    if "torta_ok" not in _C: _torta(k, "torta", 2.7)
    me = _C["torta_ok"]; [bpy.data.objects.remove(o, do_unlink=True) for o in list(k.root.children)]; R = random.Random(3); f0 = int(k.arg or 0); q = 0
    for piso, (n, r0, r1) in enumerate(((34, 2.0, 7.2), (28, 2.0, 6.0), (22, 2.1, 4.8), (16, 2.2, 3.8))):
        for i in range(n):
            a = 6.283 * i * .382
            if piso >= 2 and math.sin(a) > .2: continue                       # adelante más bajo: se ve al panadero
            r = r0 + (r1 - r0) * math.sqrt((i + .5) / n); o = _ob(me, k.root); d = f0 + piso * 4 + R.uniform(0, 7); z1 = 1.15 * piso; e = R.uniform(.85, 1.05); w = R.uniform(0, 360); q += 1
            for f in range(0, 50, 2): u = (f - d) / 6; z = z1 + 14 * (1 - min(1, max(0, u))) ** 1.0 + (.35 * abs(math.sin((u - 1) * 3)) * math.exp(-(u - 1) * 1.6) if u > 1 else 0); _key(o, f + 1, (r * math.cos(a), r * math.sin(a) * .8, z), (8 * math.sin(i), 8 * math.cos(i), w), e if u > -.4 else .001)


def cucarachas_100(k):
    """Estampida hacia +y."""
    me = _una("cucaracha", _cucaracha); R = random.Random(7)
    for i in range(100):
        o = _ob(me, k.root); x, y, v, e = R.uniform(-7, 7), -R.uniform(0, 22), R.uniform(6.5, 9.5), R.uniform(.8, 1.25); p = R.uniform(0, 6)
        for f in range(1, 62, 2): t = f / 24; w = 16 * math.sin(t * 9 + p); _key(o, f, (x + .5 * math.sin(t * 4 + p), y + v * t, .02), (0, 6 * (-1) ** (f // 2), w + 6 * (-1) ** (f // 2)), e)


# ------------------------------------------------------------------ cartel, reloj, billetera
def _texto(padre, s, alto, color, loc=(0, 0, 0), prof=.12, emit=0):
    c = bpy.data.curves.new("txt", "FONT"); c.body = s; c.size = alto; c.extrude = prof; c.bevel_depth = .012; c.align_x = c.align_y = "CENTER"
    c.font = bpy.data.fonts.load(os.path.join(RAIZ, "assets", "fonts", "Montserrat-900.ttf"), check_existing=True); c.materials.append(_mat("txt" + color, color, .45, emit=emit))
    return _ob(c, padre, loc, (90, 0, 180))


def calendario_29(k):
    """Calendario gigante en un poste: 29."""
    for x in (-1.3, 1.3): k.cyl(.16, 7.0, (x, -.25, 3.5), "#8a5a32", sides=14)
    k.box((4.3, .3, 4.5), (0, 0, 8.2), "#ffffff", rough=.8, bevel=.1); k.box((4.4, .4, 1.2), (0, 0, 9.95), "#e3262e", rough=.5, bevel=.1)
    for x in (-1.3, 0, 1.3): k.cyl(.11, .7, (x, .15, 10.6), "#cfd6df", sides=12, rough=.2)
    _texto(k.root, "DICIEMBRE", .56, "#ffffff", (0, .26, 9.93), .03); _texto(k.root, "29", 3.1, "#22262e", (0, .2, 7.75), .06); k.torus(1.62, .1, (0, .3, 7.72), "#e3262e", rot=(90, 0, 0))


def numero(k):
    """Número o signo 3D amarillo que se balancea."""
    o = _texto(k.root, k.arg, 1.9, "#ffd21f", prof=.2, emit=.35); s = _texto(k.root, k.arg, 1.9, "#1c1c22", (0, -.16, 0), .2); s.scale = (1.09, 1.07, 1)


def billetera(k):
    """Billetera abierta y vacía, con una polilla que sale volando."""
    for s in (-1, 1):
        g = _eje(k.root); g.rotation_euler = (0, 0, math.radians(-14 * s)); f = lambda t, l, c, r=.7: _ob(_caja(t, _mat("bi" + c, c, r)), g, l)
        f((1.4, .12, 1.7), (.72 * s, 0, .85), "#7b4a26"); f((1.26, .06, 1.5), (.72 * s, .09, .86), "#d9b07c", .85); f((1.26, .08, .95), (.72 * s, .13, .56), "#a8703c"); f((1.26, .09, .07), (.72 * s, .14, 1.02), "#5b3418")
        f((1.26, .08, .55), (.72 * s, .18, .36), "#8f5a2e")
    c = _eje(k.root); b = _bola("pol", _mat("pol", "#b9a58a", .9), 1, 12); _ob(b, c, sc=(.09, .2, .09)); al = _malla("ala", [(0, .12, 0), (.42, .25, 0), (.5, -.05, 0), (.25, -.28, 0), (0, -.1, 0)], [(0, 1, 2, 3, 4)], _mat("ala", "#e6d6b8", .9)); L = []
    for s in (1, -1): g = _eje(c, (.05 * s, 0, .05)); _ob(al, g, sc=(s, 1, 1)); L.append((g, s))
    for f in range(1, N):
        t = f / 24; _key(c, f, (.75 * math.sin(t * 5), .5 + .4 * t, .7 + 1.3 * t + .15 * math.sin(t * 13)), (35, 0, 40 * math.sin(t * 5)))
        for g, s in L: _key(g, f, None, (0, -s * (15 + 50 * (f % 3) / 2), 0))


def puerta_banio(k):
    """Puerta de baño en su pedazo de pared: cartel BAÑO y OCUPADO."""
    k.box((5.6, .5, 9.0), (0, -.2, 4.5), "#9fd0c4", rough=.85, bevel=.03); k.box((5.7, .6, .5), (0, -.18, .25), "#fff8ec", bevel=.04)
    for x in (-1.75, 1.75): k.box((.4, .7, 7.1), (x, -.1, 3.55), "#fff8ec", bevel=.05)
    k.box((3.9, .7, .4), (0, -.1, 7.2), "#fff8ec", bevel=.05); k.box((3.1, .3, 6.9), (0, .1, 3.5), "#c9803f", rough=.55, bevel=.04)
    for z in (1.9, 5.1): k.box((2.3, .1, 2.5), (0, .27, z), "#b06a2e", rough=.55, bevel=.08)
    k.ball(.2, (-1.2, .45, 3.4), "#f2c23a", rough=.2); k.box((2.7, .14, .95), (0, .36, 5.9), "#2f6fe0", rough=.4, bevel=.06); _texto(k.root, "BAÑO", .72, "#ffffff", (0, .46, 5.88), .03)
    k.box((2.1, .14, .6), (0, .36, 4.55), "#e3262e", rough=.4, bevel=.06); _texto(k.root, "OCUPADO", .36, "#ffffff", (0, .46, 4.54), .02)


# ------------------------------------------------------------------ multitudes
def _figura(av, base, cara, esc):
    """Personaje entero en una pose, como una sola malla."""
    n = f"{av}_{cara}_{hash(tuple(sorted(base.items())))}"
    if n in T_: return T_[n]
    sys.path[:0] = [p for p in (os.path.join(AQ, "..", "core"),) if p not in sys.path]
    import anim, rbx_import
    from mathutils import Matrix
    q = rbx_import.import_avatar(os.path.join(RAIZ, "assets", "avatars_classic", av), "molde" + str(len(T_)))
    for p, e in anim.joint_eulers(base).items(): j = q["joints"][p]; j.rotation_mode = anim.JOINT_ORDER.get(p, "XYZ"); j.rotation_euler = e
    im = os.path.join(RAIZ, "assets", "generated", "faces", cara + ".png")
    for nd in q["parts"]["Head"].data.materials[0].node_tree.nodes:
        if nd.type == "TEX_IMAGE" and os.path.exists(im): nd.image = bpy.data.images.load(im, check_existing=True)
    class K: root = q["root"]
    me = _une(K); me.transform(Matrix.Scale(esc, 4)); z = min(v.co.z for v in me.vertices); me.transform(Matrix.Translation((0, 0, -z))); T_[n] = me; return me


def _pose(**k):
    sys.path[:0] = [p for p in (os.path.join(AQ, "..", "core"),) if p not in sys.path]
    import anim
    q = {c: 0.0 for c in anim.ALL}; ch = dict(tp="torso.pitch", tr="torso.roll", hn="head.nod", ht="head.turn", hl="head.tilt"); g = dict(la="larm", ra="rarm", ll="lleg", rl="rleg")
    for a, v in k.items():
        if a in ch: q[ch[a]] = float(v)
        else:
            for n, x in zip(("swing", "raise", "twist"), v): q[g[a] + "." + n] = float(x)
    return q


def _modo(m):
    P = _pose
    return dict(
        quieta=[(P(la=(6, 12), ra=(6, 12)), "happy"), (P(hl=14, la=(0, 20), ra=(0, 20)), "grin"), (P(la=(8, 110), ra=(4, 12), hl=-8), "joy"), (P(hn=-6, la=(-8, 40), ra=(-8, 40)), "smug"), (P(ht=20, la=(4, 10), ra=(4, 10)), "neutral")],
        celu=[(P(tp=8, hn=-14, la=(112, -4), ra=(112, -4)), "talk"), (P(tp=4, hn=-16, la=(140, 0), ra=(60, 6)), "joy"), (P(hn=-12, la=(60, 6), ra=(150, 0), hl=10), "sob"), (P(tp=10, hn=-14, la=(126, -8), ra=(126, -8), hl=-8), "talk")],
        porque=[(P(hl=20, la=(10, 60), ra=(10, 60), hn=-8), "talk"), (P(hl=-20, la=(120, 0, 40), ra=(6, 10)), "sus"), (P(hl=14, hn=-10, la=(20, 80), ra=(20, 80)), "talk"), (P(hl=-12, ht=10, la=(6, 14), ra=(130, 4, 30)), "worried")],
        yo=[(P(tp=-6, hn=-10, la=(8, 150), ra=(8, 150)), "scream"), (P(tp=-4, hn=-8, la=(160, 6), ra=(6, 14)), "joy"), (P(tp=4, hn=-10, la=(6, 14), ra=(170, 4)), "scream"), (P(tp=-6, hn=-12, la=(8, 140), ra=(8, 160)), "talk")],
        banio=[(P(tp=18, hn=-10, la=(38, -16, 30), ra=(38, -16, 30), ll=(10, -10), rl=(-6, -10)), "pain"), (P(tp=10, hn=-14, tr=8, la=(34, -14, 30), ra=(34, -14, 30), ll=(4, -12), rl=(14, -8)), "worried"), (P(tp=22, hn=-20, tr=-8, la=(40, -16, 30), ra=(40, -16, 30), ll=(-6, -10), rl=(10, -10)), "scream")],
        pacus=[(P(la=(6, 12), ra=(6, 12)), "talk"), (P(la=(8, 130), ra=(8, 20), hl=8), "joy"), (P(hl=-10, la=(-8, 40, 60), ra=(-8, 40, 60)), "smug"), (P(la=(10, 60), ra=(110, 6), hl=6), "talk"), (P(hn=-6, la=(8, 150), ra=(8, 150)), "grin")])[m]


def multitud(k):
    """100 copias en fila de a 10: "multitud#<modo>[,cuadro en que empiezan a desaparecer]". El frente queda en y = 0."""
    m, fin = (k.arg + ",").split(",")[:2]; pac = m == "pacus"; av, esc = ("pacu", 1.0) if pac else ("hermanito", .64); R = random.Random(100); F = [_figura(av, b, c, esc) for b, c in _modo(m)]
    dx, dy = (3.3, 2.7) if pac else (2.25, 1.75); pf = _bola("nubecita", _mat("nubecita", "#ffffff", 1, alpha=.5, emit=.5), 1, 12) if fin else None; amp, vel = dict(quieta=(.10, .30), celu=(.45, .55), porque=(.12, .35), yo=(1.0, .55), banio=(.12, .9), pacus=(.30, .42))[m]
    for i in range(100):
        r, c = divmod(i, 10); x, y = (c - 4.5 + (.5 if r % 2 else 0) - .25) * dx + R.uniform(-.2, .2), -r * dy + R.uniform(-.2, .2); o = _ob(F[R.randrange(len(F))], k.root); p, w = R.uniform(0, 6.28), R.uniform(-14, 14) - x * 1.6
        d = int(fin) + R.uniform(0, 14) if fin else 999
        for f in range(1, 112, 2 if amp > .4 or m == "banio" else 3):
            if f > d + 5: break
            _key(o, f, (x, y, amp * abs(math.sin(f * vel + p))), (0, 5 * math.sin(f * vel + p) * (2 if m == "banio" else 1), w + 5 * math.sin(f * .2 + p)), None)
        if fin:
            d = int(d); _key(o, d, sc=1); _key(o, d + 2, sc=(1.25, 1.25, .8)); _key(o, d + 5, sc=(.05, .05, 1.6)); _key(o, d + 6, sc=.0001); b = _ob(pf, k.root, (x, y + .3, 1.6)); _key(b, d + 1, sc=.001); _key(b, d + 5, sc=1.0); _key(b, d + 12, (x, y + .3, 2.6), None, .001)


BUILDERS = {n: f for n, f in list(globals().items()) if callable(f) and getattr(f, "__module__", "") == __name__ and not n.startswith("_")}
