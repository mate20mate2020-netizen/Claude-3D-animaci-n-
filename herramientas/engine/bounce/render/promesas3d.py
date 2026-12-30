"""Props del Short de las promesas: pelota gigante con dientes, pesa, libro y brócoli monstruos, 300 exámenes, pozo, puerta de casa,
baño por dentro, panza de la pelota, arco de fútbol y estallido. Todo mira a +y. Los datos van después de "#"."""
import math, random
import bpy
from mathutils import Matrix, Vector as V
from bromas3d import _mat, _ob, _eje, _malla, _lathe, _bola, _caja, _aro, N
from noquis3d import _una, _key, _texto

T_ = {}
rad = math.radians


def _args(k, *defs):
    a = [q for q in str(k.arg or "").split(",") if q != ""]; return [type(d)(a[i]) if i < len(a) else d for i, d in enumerate(defs)]


# ------------------------------------------------------------------ pelota de fútbol (32 gajos inflados)
def _caras_balon():
    g = (1 + 5 ** .5) / 2; ico = [V(p).normalized() for a in (1, -1) for b in (g, -g) for p in ((0, a, b), (a, b, 0), (b, 0, a))]
    vs = []
    for i, a in enumerate(ico):
        for b in ico:
            if a is not b and a.dot(b) > .4: vs.append((a * 2 + b) / 3)
    dod = []
    for i in range(12):
        for j in range(i + 1, 12):
            for l in range(j + 1, 12):
                if ico[i].dot(ico[j]) > .4 and ico[j].dot(ico[l]) > .4 and ico[i].dot(ico[l]) > .4: dod.append((ico[i] + ico[j] + ico[l]).normalized())
    out = []
    for ns, tipo in ((ico, 1), (dod, 0)):
        for n in ns:
            m = max(v.dot(n) for v in vs); P = [v for v in vs if v.dot(n) > m - 1e-3]; u = (P[0] - n * P[0].dot(n)).normalized(); w = n.cross(u); P.sort(key=lambda p: math.atan2(p.dot(w), p.dot(u))); out.append((n, P, tipo))
    return out


def _gajo(n, P, r=1.0, q=7):
    """Un gajo: abanico subdividido, apenas hundido en la costura."""
    vs, fs = [], []; c = sum(P, V()) / len(P); L = len(P)
    for s in range(L):
        a, b = P[s], P[(s + 1) % L]; ix = {}
        for i in range(q + 1):
            for j in range(i + 1):
                t = i / q; p = c.lerp(a.lerp(b, j / i if i else 0), t); h = r * (1 - .035 * max(0, (t - .80) / .20) ** 2); ix[i, j] = len(vs); vs.append(p.normalized() * h)
        for i in range(q):
            for j in range(i + 1):
                fs.append((ix[i, j], ix[i + 1, j], ix[i + 1, j + 1]))
                if j < i: fs.append((ix[i, j], ix[i + 1, j + 1], ix[i, j + 1]))
    return vs, fs


def _balon(padre, blanco="#fbfbf7", negro="#1b1c22"):
    if "balon" not in T_:
        me = bpy.data.meshes.new("balon"); V_, F_, M_ = [], [], []
        for n, P, t in _caras_balon():
            vs, fs = _gajo(n, P); b = len(V_); V_ += [tuple(v) for v in vs]; F_ += [tuple(i + b for i in f) for f in fs]; M_ += [t] * len(fs)
        me.from_pydata(V_, [], F_); me.materials.append(_mat("cuero", blanco, .32, coat=.5)); me.materials.append(_mat("cuero_n", negro, .28, coat=.5)); me.polygons.foreach_set("material_index", M_); me.polygons.foreach_set("use_smooth", [True] * len(F_)); me.update(); T_["balon"] = me
    return _ob(T_["balon"], padre)


# ------------------------------------------------------------------ cara de monstruo sobre una esfera de radio 1
def _p(az, el, r=1.0): a, e = rad(az), rad(el); return V((r * math.sin(a) * math.cos(e), r * math.cos(a) * math.cos(e), r * math.sin(e)))


ABRE = (7.0, 32.0, 60.0)


def _boca(padre, st, W=44.0, top=2.0):
    """Boca con dientes: st 0 sonrisa apretada, 1 media, 2 enorme."""
    g = _eje(padre); H = ABRE[st]; up = lambda u: top + 13 * u * u; dn = lambda u: up(u) - H * max(0.0, 1 - u * u) ** .5; vs, fs = [], []; A, B = 30, 10
    for i in range(A + 1):
        u = -1 + 2 * i / A
        for j in range(B + 1): vs.append(_p(u * W, up(u) + (dn(u) - up(u)) * j / B, 1.012))
    for i in range(A):
        for j in range(B): a = i * (B + 1) + j; fs.append((a, a + 1, a + B + 2, a + B + 1))
    _ob(_malla("boca", vs, fs, _mat("boca", "#4a0610", .6)), g)
    for f_, s in ((up, 1), (dn, -1)):                                     # labio
        Q = [_p(u * W, f_(u), 1.015) for u in (-1 + i / 14 for i in range(29))]
        lab = _bola("labio", _mat("labio", "#15161b", .3), 1, 10)
        for a, b in zip(Q, Q[1:]):
            d = b - a; o = _ob(lab, g, a.lerp(b, .5)); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = V((1, 0, 0)).rotation_difference(d); o.scale = (d.length * .62, .034, .034)
    if st:                                                                 # lengua
        o = _ob(_bola("lengua", _mat("lengua", "#ff5d73", .25, coat=.6), 1, 20), g, _p(0, dn(0) + H * .24, .985), (dn(0) + H * .24, 0, 0), (.34, .07, .15 + .05 * st))
    n = 9; L = .13 if st == 0 else .25
    for f_, s in ((up, -1), (dn, 1)):
        for i in range(n):
            u = -.84 + 1.68 * i / (n - 1); l = min(L * (1.25 if i % 2 == 0 else .9), rad(abs(up(u) - dn(u))) * (.95 if st == 0 else .55)); p = _p(u * W, f_(u), 1.02); nn = p.normalized(); d = (_p(u * W, f_(u) + s, 1) - _p(u * W, f_(u), 1)).normalized(); x = d.cross(nn).normalized()
            w = .088; M = Matrix((x * w, nn * w * .75, d * l)).transposed().to_4x4(); M.translation = p
            o = _ob(_lathe("diente", [(1, -.08), (.95, .15), (.62, .55), (.25, .88), (.001, 1)], _mat("diente", "#fffdf2", .15, coat=1), 14), g); o.matrix_local = M
    return g


def _ojos(padre, enojo=1.0, sep=21, el=33, r=.215):
    for s in (-1, 1):
        c = _p(s * sep, el, .93); _ob(_bola("ojo", _mat("ojo", "#ffffff", .08, coat=1), r, 24), padre, c); d = (_p(s * sep * .55, el * .55, 1)); _ob(_bola("pupila", _mat("pupila", "#0c0c10", .05, coat=1), r * .52, 18), padre, c + d * r * .62); _ob(_bola("brillo", _mat("brillo", "#ffffff", .1, emit=1), r * .15, 10), padre, c + d * r * 1.1 + V((.05, 0, .06)))
        _ob(_caja((.50, .13, .13), _mat("ceja", "#121217", .6)), padre, c + V((0, .10, r + .06)), (-12, -s * 24 * enojo, -s * 14))


def _estados(cara, est):
    """est(cuadro) -> 0/1/2: qué boca se ve."""
    G = [_boca(cara, s) for s in range(3)]; ant = None
    for f in range(0, N):
        e = est(f)
        if e != ant:
            for s, g in enumerate(G):
                if ant is not None: _key(g, f, sc=1 if s == ant else .0001)
                _key(g, f + 1, sc=1 if s == e else .0001)
            ant = e


def _est(modo, f0): return dict(muerde=lambda f: (0, 1, 2, 2, 1, 0)[(f // 2) % 6], cerrada=lambda f: 0, media=lambda f: 1, abierta=lambda f: 2, abre=lambda f: 0 if f < f0 else 1 if f < f0 + 2 else 2, traga=lambda f: 2 if f < f0 else 1 if f < f0 + 1 else 0, habla=lambda f: (0, 1)[(f // 3) % 2])[modo]


def pelota_monstruo(k):
    """"pelota_monstruo#modo,cuadro,giro": radio 1 y centro en el origen. giro = grados por cuadro que rueda el cuero (la cara queda quieta)."""
    modo, f0, w = _args(k, "muerde", 0, 0.0); b = _balon(k.root); b.rotation_euler = (rad(20), rad(8), rad(33))
    if w:
        e = _eje(k.root); b.parent = e
        for f in range(1, N, 3): _key(e, f, None, (-w * f, 0, 0))
        for fc in _curvas(e): 
            for q in fc.keyframe_points: q.interpolation = "LINEAR"
    c = _eje(k.root); _ojos(c); _estados(c, _est(modo, f0))
    if modo == "traga":
        for f, s in ((f0, (1, 1, 1)), (f0 + 3, (1.12, 1.12, .84)), (f0 + 7, (.93, .93, 1.10)), (f0 + 11, (1.05, 1.05, .95)), (f0 + 15, (1, 1, 1))): _key(k.root.children[0] if not w else e, f + 1, sc=s); _key(c, f + 1, sc=s)


def _curvas(o):
    a = o.animation_data.action
    try: return list(a.fcurves)
    except AttributeError: return [fc for l in a.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]


def pelota_chica(k): b = _balon(_eje(k.root)); b.scale = (.62,) * 3


def pelota_estalla(k):
    """Los 32 gajos salen volando desde el cuadro dado."""
    f0, = _args(k, 0); R = random.Random(12); wm = (_mat("cuero", "#fbfbf7", .32, coat=.5), _mat("cuero_n", "#1b1c22", .28, coat=.5))
    for i, (n, P, t) in enumerate(_caras_balon()):
        vs, fs = _gajo(n, P, 1, 4); c = n * .95; o = _ob(_malla("gajo", [v - c for v in vs], fs, wm[t]), k.root, c); v = n * R.uniform(3.2, 6.5) + V((0, .6, 2.2)); g = [R.uniform(-500, 500) for _ in range(3)]
        for f in range(f0, f0 + 60, 2): q = (f - f0) / 24; _key(o, f + 1, c + v * q + V((0, 0, -4.2 * q * q)), [w * q for w in g], max(.001, 1 - q * .22))


# ------------------------------------------------------------------ los otros monstruos
def pesa_monstruo(k):
    """Pesa de circo: dos bolas de fierro con cara unidas por una barra (eje x). Centro en el origen, bolas de radio 1.5."""
    w, = _args(k, 0.0); g = _eje(k.root)
    m = _mat("fierro", "#3a3f4c", .28, coat=.5); _ob(_lathe("barra", [(.001, -2.6), (.2, -2.6), (.2, 2.6), (.001, 2.6)], _mat("barra", "#c3cad6", .2), 18), g, (0, 0, 0), (0, 90, 0))
    for s in (-1, 1):
        e = _eje(k.root, (2.35 * s, 0, 0)); e.scale = (1.5,) * 3; _ob(_bola("bolon", m, 1, 40), e)
        c = _eje(e); c.rotation_euler = (0, 0, rad(-6 * s)); _ojos(c); _estados(c, lambda f, s=s: (0, 1, 2, 2, 1, 0)[((f + (3 if s > 0 else 0)) // 2) % 6])
    t = _texto(k.root, "1000 KG", .5, "#ffd21f", (0, .28, 0), .05); t.scale = (.62, 1, 1)


def brocoli_monstruo(k):
    """Brócoli gigante con dientes, base en z = 0, 5.4 de alto."""
    k.cyl(.95, 2.6, (0, 0, 1.3), "#a9d27a", r2=1.15, sides=24, rough=.6); R = random.Random(2); v = _mat("broco", "#3f9b3a", .8); v2 = _mat("broco2", "#57b548", .8); B = (_bola("copo", v, 1, 14), _bola("copo2", v2, 1, 14))
    for s in (-1, 1): k.cyl(.36, 1.6, (1.0 * s, 0, 2.2), "#9cc86c", rot=(0, 42 * s, 0), sides=14)
    for i in range(90):
        a, u = i * 2.4, i / 90; z = 1 - 1.35 * u; r = math.sqrt(max(0, 1 - z * z)) if z > -.6 else .8; p = V((2.15 * r * math.cos(a), 1.75 * r * math.sin(a), 3.7 + 1.45 * z))
        if p.y > .7 and abs(p.x) < 1.5 and p.z < 4.6: continue
        _ob(B[i % 2], k.root, p, sc=(R.uniform(.42, .62),) * 3)
    c = _eje(k.root, (0, .75, 3.0)); c.scale = (1.62,) * 3; _ob(_bola("cara_b", _mat("cara_b", "#b9dd8a", .6), .99, 32), c); _ojos(c); _estados(c, lambda f: (0, 1, 2, 2, 1, 0)[((f + 5) // 2) % 6])


def libro_monstruo(k):
    """Libro gigante que muerde con las tapas. "#modo,cuadro": muerde / traga (se cierra en el cuadro). Ancho 5, fondo 4, bisagra atrás."""
    modo, f0 = _args(k, "muerde", 0); W, D = 5.0, 4.0; roja, hoja, di = _mat("tapa", "#c8283c", .45, coat=.3), _mat("hojas", "#fff3d6", .85), _mat("diente", "#fffdf2", .15, coat=1); oro = _mat("oro", "#f5c02c", .3)
    te = _lathe("dientel", [(.24, 0), (.22, .2), (.12, .6), (.001, .95)], di, 14)
    for s in (0, 1):
        g = _eje(k.root, (0, -D / 2, .75)); q = 1 if s else -1
        _ob(_caja((W, D, .22), roja), g, (0, D / 2, q * .64)); _ob(_caja((W - .35, D - .2, .52), hoja), g, (0, D / 2 - .05, q * .28)); [_ob(_caja((W - .33, D - .19, .015), _mat("raya", "#d9c69a", .9)), g, (0, D / 2 - .05, q * z)) for z in (.12, .22, .32, .42)]
        [_ob(_caja((.7, .7, .26), oro), g, (x, D - .3, q * .64)) for x in (-W / 2 + .3, W / 2 - .3)]
        for i in range(9): x = -W / 2 + .45 + i * (W - .9) / 8; _ob(te, g, (x + (.12 if s else -.12), D - .22, q * .06), (0 if q < 0 else 180, 0, 0), (1, 1, 1.0 if i % 2 else .8))
        if s:
            for e in (-1, 1): _ob(_bola("ojol", _mat("ojo", "#ffffff", .08, coat=1), .62, 24), g, (1.05 * e, D + .25, .95)); _ob(_bola("pupl", _mat("pupila", "#0c0c10", .05, coat=1), .32, 18), g, (.98 * e, D + .62, .76)); _ob(_caja((1.45, .3, .3), _mat("ceja", "#121217", .6)), g, (1.05 * e, D + .72, 1.45), (0, -24 * e, 0))
        else: _ob(_bola("lenl", _mat("lengua", "#ff5d73", .25, coat=.6), 1, 20), g, (0, D * .55, .08), (0, 0, 0), (1.3, 1.7, .14))
        for f in range(0, N, 2):
            if modo == "traga": a = 58 if f < f0 - 3 else max(0, 58 * (1 - (f - f0 + 3) / 3)) if f < f0 else 3 * abs(math.sin((f - f0) * .7)) * math.exp(-(f - f0) * .08)
            else: a = 30 + 26 * math.sin(f * .62)
            _key(g, f + 1, None, (a if s else -a * .12, 0, 0))


def calendario(k):
    """Calendario gigante en un poste: "calendario#30"."""
    d, = _args(k, "30")
    for x in (-1.3, 1.3): k.cyl(.16, 7.0, (x, -.25, 3.5), "#8a5a32", sides=14)
    k.box((4.3, .3, 4.5), (0, 0, 8.2), "#ffffff", rough=.8, bevel=.1); k.box((4.4, .4, 1.2), (0, 0, 9.95), "#e3262e", rough=.5, bevel=.1)
    for x in (-1.3, 0, 1.3): k.cyl(.11, .7, (x, .15, 10.6), "#cfd6df", sides=12, rough=.2)
    _texto(k.root, "ENERO" if d == "1" else "DICIEMBRE", .56, "#ffffff", (0, .26, 9.93), .03); _texto(k.root, d, 3.1, "#22262e", (0, .2, 7.75), .06); k.torus(1.62, .1, (0, .3, 7.72), "#e3262e", rot=(90, 0, 0))


# ------------------------------------------------------------------ exámenes, pozo
def _examen(q):
    q.box((1.5, 2.0, .035), (0, 0, 0), "#ffffff", rough=.9, bevel=0); [q.box((1.15, .05, .05), (0, .5 - .19 * i, 0), "#8fa3c8", rough=.9, bevel=0) for i in range(7)]; q.box((.8, .09, .05), (-.15, .78, 0), "#33405e", rough=.9, bevel=0); q.torus(.24, .035, (.48, .72, .02), "#e3262e")


def examenes(k):
    """Pila prolija de exámenes: 2.6 de alto."""
    me = _una("examen", _examen); R = random.Random(3)
    for i in range(52): _ob(me, k.root, (R.uniform(-.06, .06), R.uniform(-.06, .06), .03 + .05 * i), (0, 0, R.uniform(-5, 5)))


def examenes_300(k):
    """Avalancha: 300 exámenes caen y arman una montaña alrededor del origen."""
    f0, = _args(k, 0); me = _una("examen", _examen); R = random.Random(30)
    for i in range(300):
        u = i / 300; r = 4.6 * math.sqrt(R.random()) * (1 - .35 * u); a = R.uniform(0, 6.283); x, y = r * math.cos(a), r * math.sin(a) * .8; z1 = max(.05, 3.3 * u * (1 - (r / 5.2) ** 1.4) + .1 * u); d = f0 + 17 * u + R.uniform(0, 3); o = _ob(me, k.root); g = (R.uniform(-28, 28), R.uniform(-28, 28), R.uniform(0, 360)); w = R.uniform(-300, 300)
        for f in range(0, 46, 2): q = min(1, max(0, (f - d + 6) / 6)); _key(o, f + 1, (x * (.35 + .65 * q), y * (.35 + .65 * q), z1 + 13 * (1 - q)), (g[0] + w * (1 - q), g[1] + w * (1 - q), g[2]), 1 if q > 0 else .001)


def pozo(k):
    """Pozo en el asfalto, radio 1.7, con el borde roto."""
    R = random.Random(9); n = 26; rr = [R.uniform(.88, 1.14) for _ in range(n)]
    for j, (r, c, z) in enumerate(((2.15, "#8b8f98", .07), (1.82, "#4a4d55", .085), (1.62, "#1a1a20", .10), (1.35, "#050507", .115))):
        _ob(_malla("pozo", [(0, 0, z)] + [(r * rr[i] * math.cos(6.283 * i / n), r * rr[i] * math.sin(6.283 * i / n), z) for i in range(n)], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], _mat("pozo%d" % j, c, 1, spec=0), False), k.root)
    for i in range(15): a = i * .42; s = R.uniform(.18, .42); k.box((s, s * .8, s * .6), (2.05 * math.cos(a), 2.05 * math.sin(a), .12), ("#9a9ea8", "#7d818b")[i % 2], rot=(R.uniform(-20, 20), R.uniform(-20, 20), R.uniform(0, 90)), rough=.95, bevel=.04)


# ------------------------------------------------------------------ puerta de casa, baño, panza, arco
def puerta_casa(k):
    """Pared con puerta que se abre hacia afuera: "puerta_casa#cuadro en que se abre,cuadros en que golpean separados por punto"."""
    fa, gs = _args(k, 999, ""); par, tr = "#8fc7bb", "#fff8ec"
    for x in (-10.5, 10.5): k.box((16.0, .5, 16.0), (x, 0, 8.0), par, rough=.85, bevel=0)
    k.box((5.0, .5, 8.4), (0, 0, 11.8), par, rough=.85, bevel=0)
    for x in (-2.7, 2.7): k.box((.5, .8, 7.9), (x, .05, 3.95), tr, bevel=.05)
    k.box((5.9, .8, .5), (0, .05, 7.85), tr, bevel=.05)
    for x in (-10.8, 10.8): k.box((15.6, .2, 2.0), (x, .3, 1.0), "#e9dcc3", rough=.7, bevel=.02)
    k.box((26, .2, 16), (0, -13, 8), "#a9d4f5", emit=.9, rough=1, bevel=0); k.box((26, 12.6, .1), (0, -6.6, .05), "#7cc45a", rough=.95, bevel=0); k.box((4.6, 12.6, .1), (0, -6.6, .09), "#d8cdb8", rough=.95, bevel=0)
    for x, r in ((-7, 2.2), (6.5, 2.6)): k.ball(r, (x, -11, 4.6), "#5fb04a", rough=.9); k.cyl(.4, 4, (x, -11, 2), "#8a5a32")
    g = _eje(k.root, (2.42, 0, 0))
    def b(t, l, c, **q): o = k.box(t, l, c, **q); o.parent = g
    b((4.8, .3, 7.55), (-2.42, 0, 3.82), "#e2574c", rough=.45, bevel=.04)
    for z in (2.0, 5.6): b((3.5, .1, 2.7), (-2.42, .17, z), "#c8443a", rough=.45, bevel=.08)
    o = k.ball(.24, (-4.35, .35, 3.6), "#f2c23a", rough=.2); o.parent = g
    for f in range(0, 70):
        a = 0.0
        for q in [int(v) for v in gs.split(".") if v]: a -= 5 * math.exp(-(f - q) * .5) * abs(math.cos((f - q) * 1.6)) if f >= q else 0
        if f >= fa: u = min(1, (f - fa) / 6); a = 108 * (1 - (1 - u) ** 3)
        _key(g, f + 1, None, (0, 0, a if a > 0 else a * .5))


def banio(k):
    """Baño por dentro: inodoro en el origen (asiento en z = 1.72), puerta atrás que sacuden y al final vuela: "banio#cuadro del estallido,golpes"."""
    fb, gs = _args(k, 999, ""); az, bl = "#8fd0ea", "#ffffff"; Y = -3.6
    k.box((40, 30, .1), (0, 4, .06), "#dfe9ee", rough=.3, bevel=0)
    for i in range(-7, 8):
        for j in range(-2, 5):
            if (i + j) % 2: k.box((1.9, 1.9, .1), (i * 1.95, j * 1.95, .08), "#9cc5d6", rough=.3, bevel=0)
    for x in (-10.4, 10.4): k.box((15.4, .5, 16), (x, Y, 8), "#f6ead7", rough=.85, bevel=0); k.box((15.4, .6, 5.0), (x, Y, 2.5), az, rough=.25, bevel=0); k.box((15.4, .8, .3), (x, Y, 5.1), bl, bevel=.04)
    k.box((5.6, .5, 8.4), (0, Y, 12.0), "#f6ead7", rough=.85, bevel=0)
    for q in range(-8, 9):
        if abs(q * 1.25) > 2.9: k.box((.05, .1, 4.9), (q * 1.25, Y + .32, 2.5), bl, bevel=0)
    for z in (1.25, 2.5, 3.75): [k.box((15.4, .1, .05), (x, Y + .32, z), bl, bevel=0) for x in (-10.4, 10.4)]
    for x in (-2.7, 2.7): k.box((.5, .8, 7.9), (x, Y + .1, 3.95), "#c9803f", bevel=.05)
    k.box((5.9, .8, .5), (0, Y + .1, 7.85), "#c9803f", bevel=.05); k.box((6, .2, 9), (0, Y - 1.2, 4.5), "#2b2530", rough=1, bevel=0)
    g = _eje(k.root, (0, Y, 3.8))
    def b(t, l, c, **q): o = k.box(t, l, c, **q); o.parent = g
    b((4.8, .3, 7.55), (0, 0, 0), "#e0a35e", rough=.5, bevel=.04); [b((3.5, .1, 2.7), (0, .17, z), "#c98944", rough=.5, bevel=.08) for z in (-1.8, 1.8)]; b((1.0, .16, .22), (-1.75, .3, -.2), "#cfd6df", rough=.2)
    for f in range(0, 70):
        if f < fb: a = sum(math.exp(-(f - q) * .45) * math.cos((f - q) * 1.7) for q in [int(v) for v in gs.split(".") if v] if f >= q); _key(g, f + 1, (0, Y + .28 * abs(a), 3.8), (4 * abs(a), 0, 2 * a), 1)
        else: q = (f - fb) / 24; _key(g, f + 1, (7 * q, Y + 12 * q, 3.8 + 9 * q - 12 * q * q), (300 * q, 160 * q, 200 * q), 1)
    w = _mat("loza", "#ffffff", .08, coat=1)                                # inodoro
    _ob(_lathe("taza", [(.001, 0), (.72, 0), (.62, .3), (.55, .7), (.95, 1.3), (1.12, 1.55), (1.12, 1.68), (.8, 1.68), (.7, 1.4)], w, 32), k.root, (0, .1, 0), sc=(1, 1.15, 1)); k.box((2.2, .7, 1.6), (0, -1.55, 2.5), "#ffffff", rough=.08, bevel=.12); k.box((2.35, .85, .22), (0, -1.55, 3.4), "#ffffff", rough=.08, bevel=.08)
    k.cyl(.5, .8, (3.6, Y + .75, 3.1), "#ffffff", rot=(0, 90, 0), rough=.95); k.box((.7, .05, 1.5), (3.6, Y + 1.24, 2.5), "#ffffff", rough=.95, bevel=0)
    k.box((2.6, .2, 3.2), (-5.2, Y + .4, 7.0), "#fff8ec", bevel=.06); k.box((2.1, .22, 2.7), (-5.2, Y + .42, 7.0), "#bfe3f5", rough=.05, bevel=.02); k.box((2.8, 1.7, .5), (-5.2, Y + 1.0, 3.7), "#ffffff", rough=.08, bevel=.15); k.cyl(.3, 3.5, (-5.2, Y + .9, 1.75), "#ffffff", rough=.1)


def panza(k):
    """Adentro de la pelota: esfera hueca de radio 9 con costuras y cosas tragadas."""
    m = (_mat("panza_a", "#5b3d6e", .75), _mat("panza_b", "#3a2550", .75))
    for i, (n, P, t) in enumerate(_caras_balon()): vs, fs = _gajo(n, P, 9, 6); _ob(_malla("gajo_i", vs, [f[::-1] for f in fs], m[t]), k.root, (0, 0, 6.4))
    k.cyl(7.6, .3, (0, 0, -.12), "#4d3360", rough=.6, sides=48)
    for x, y, s in ((-4.2, -1.5, .5), (3.9, -2.6, .7), (-2.6, 2.2, .3), (5.2, 1.2, .35)): _ob(_bola("baba", _mat("baba", "#9be86a", .08, coat=1, emit=.12), 1, 24), k.root, (x, y, .1), sc=(s * 1.9, s * 1.5, s * .35))


def arco(k):
    """Arco de fútbol: 9 de ancho, 5.6 de alto; la red se estira en el cuadro dado."""
    f0, = _args(k, 999); W, H, D = 9.0, 5.6, 2.6
    for x in (-W / 2, W / 2): k.cyl(.17, H, (x, 0, H / 2), "#ffffff", rough=.25, sides=18)
    k.cyl(.17, W + .34, (0, 0, H), "#ffffff", rot=(0, 90, 0), rough=.25, sides=18); r = _mat("red", "#f3f6ff", .8, emit=.25); g = _eje(k.root); vs, es = [], []
    def linea(a, b): vs.append(a); vs.append(b); es.append((len(vs) - 2, len(vs) - 1))
    y = lambda z: -(.7 + (D - .7) * (1 - z / H))
    for i in range(19): x = -W / 2 + W * i / 18; linea((x, y(0), 0), (x, y(H), H)); linea((x, y(H), H), (x, 0, H))
    for j in range(12): z = H * j / 11; linea((-W / 2, y(z), z), (W / 2, y(z), z)); [linea((x, 0, z), (x, y(z), z)) for x in (-W / 2, W / 2)]
    c = bpy.data.curves.new("red", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .028; c.bevel_resolution = 0; c.materials.append(r)
    for a, b in es: s = c.splines.new("POLY"); s.points.add(1); s.points[0].co = (*vs[a], 1); s.points[1].co = (*vs[b], 1)
    _ob(c, g)
    for f, e in ((0, 1), (f0, 1), (f0 + 3, 2.1), (f0 + 8, 1.3), (f0 + 12, 1.7)): _key(g, f + 1, sc=(1, e, 1))


BUILDERS = {n: f for n, f in list(globals().items()) if callable(f) and getattr(f, "__module__", "") == __name__ and not n.startswith("_")}
