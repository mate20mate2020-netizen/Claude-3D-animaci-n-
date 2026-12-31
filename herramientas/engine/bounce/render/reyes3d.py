"""Props del Short de los Reyes Magos: bota de gigante, bote-zapato, sandalia, caramelo, regalos, coronas, capas y barbas.
Todo mira a +y y apoya en z=0. Los materiales usan las fotos CC0 de assets/real. Los datos van después de "#"."""
import math, random
import bpy
from mathutils import Vector as V
from bromas3d import _mat, _ob, _eje, _malla, _lathe, _bola

_F = {}
def _foto(n, *a, **k):
    if n not in _F:
        import modo_real as R
        _F[n] = R.foto("reyes_" + n, *a, **k)
    return _F[n]


def _cuero(n="cuero", c="#6b3a1c", rough=.42):
    """Cuero gastado: grano fino, arrugas y bordes más claros."""
    if n in _F: return _F[n]
    import modo_real as R
    m = _F[n] = bpy.data.materials.new("reyes_" + n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new; N = nt.nodes.new
    tc = N("ShaderNodeTexCoord"); a = N("ShaderNodeTexNoise"); a.inputs["Scale"].default_value = .55; a.inputs["Detail"].default_value = 7; g = N("ShaderNodeTexVoronoi"); g.inputs["Scale"].default_value = 5.5
    for q in (a, g): L(tc.outputs["Object"], q.inputs["Vector"])
    h = R.S.hexcol(c); r = N("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[1].position = .32, .72; e[0].color = (h[0] * .45, h[1] * .42, h[2] * .4, 1); e[1].color = (min(1, h[0] * 1.55), min(1, h[1] * 1.6), min(1, h[2] * 1.7), 1); L(a.outputs[0], r.inputs[0]); L(r.outputs[0], b.inputs["Base Color"])
    b1, b2 = N("ShaderNodeBump"), N("ShaderNodeBump"); b1.inputs["Strength"].default_value, b1.inputs["Distance"].default_value = .5, .35; b2.inputs["Strength"].default_value, b2.inputs["Distance"].default_value = .3, .05
    L(a.outputs[0], b1.inputs["Height"]); L(g.outputs["Distance"], b2.inputs["Height"]); L(b1.outputs[0], b2.inputs["Normal"]); L(b2.outputs[0], b.inputs["Normal"]); b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = .5; return m


def _loft(n, S, mat, lados=44, p=2.6, tapa=True):
    """Superficie por rebanadas (z, atrás, adelante, medio ancho): superelipse redondeada."""
    vs, fs = [], []
    for z, a, d, w in S:
        c, l = (a + d) / 2, (d - a) / 2
        for i in range(lados): t = 2 * math.pi * i / lados; q, s = math.cos(t), math.sin(t); vs.append((w * math.copysign(abs(q) ** (2 / p), q), c + l * math.copysign(abs(s) ** (2 / p), s), z))
    for j in range(len(S) - 1): fs += [(j * lados + i, j * lados + (i + 1) % lados, (j + 1) * lados + (i + 1) % lados, (j + 1) * lados + i) for i in range(lados)]
    if tapa: fs.append(tuple(range(lados))[::-1]); fs.append(tuple((len(S) - 1) * lados + i for i in range(lados)))
    return _malla(n, vs, fs, mat)


def _tubo(padre, P, r, mat, lados=10):
    """Cordón que pasa por los puntos P."""
    P = [V(p) for p in P]; vs, fs = [], []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = d.cross(V((0, .3, 1))).normalized(); w = d.cross(u)
        vs += [p + (u * math.cos(2 * math.pi * k / lados) + w * math.sin(2 * math.pi * k / lados)) * r for k in range(lados)]
    for j in range(len(P) - 1): fs += [(j * lados + i, j * lados + (i + 1) % lados, (j + 1) * lados + (i + 1) % lados, (j + 1) * lados + i) for i in range(lados)]
    fs += [tuple(range(lados)), tuple((len(P) - 1) * lados + i for i in range(lados))]; return _ob(_malla("cordon", vs, fs, mat), padre)


# bota: perfil del frente según la altura (empeine), para apoyar los cordones encima
CORTE = [(.62, -2.75, 5.35, 2.55), (1.0, -2.85, 5.75, 2.72), (1.7, -2.85, 5.75, 2.72), (2.4, -2.8, 5.35, 2.62), (2.9, -2.75, 4.7, 2.5), (3.35, -2.72, 3.85, 2.4), (3.8, -2.7, 3.1, 2.35), (4.4, -2.68, 2.65, 2.33), (5.2, -2.72, 2.5, 2.38), (6.4, -2.8, 2.55, 2.48), (7.6, -2.88, 2.65, 2.56), (8.6, -2.95, 2.75, 2.62)]
def _frente(z):
    for a, b in zip(CORTE, CORTE[1:]):
        if a[0] <= z <= b[0]: u = (z - a[0]) / (b[0] - a[0]); return a[2] + (b[2] - a[2]) * u
    return CORTE[-1][2]


def bota_gigante(k):
    """Bota de gigante: 5.6 de ancho, 8.9 de largo y 9.4 de alto."""
    g = k.root; cu, cl, su = _cuero(), _cuero("cuero_claro", "#a8703c", .5), _mat("suela", "#1d1713", .8)
    _ob(_loft("suela", [(0, -2.9, 5.7, 2.6), (.12, -3.05, 5.95, 2.85), (.62, -3.05, 5.95, 2.85), (.74, -2.95, 5.85, 2.75)], su), g); _ob(_loft("vira", [(.72, -2.98, 5.9, 2.82), (.9, -2.98, 5.9, 2.82)], cl), g)
    for y in [-2.7 + .62 * i for i in range(14)]:                                                              # tacos de la suela
        for s in (-1, 1): k.box((.35, .34, .5), (s * (2.72 if -2 < y < 4 else 2.2), y, .3), "#15100d", bevel=.05)
    _ob(_loft("cana", CORTE + [(8.6, -2.6, 2.4, 2.3), (6.0, -2.45, 2.2, 2.1), (3.0, -2.4, 2.2, 2.05)], cu), g)
    pt = [(z, a, d, w) for z, a, d, w in CORTE if z < 3]; _ob(_loft("puntera", [(z, 2.9, d + .1, w * (.98 if z < 2 else .93)) for z, a, d, w in pt] + [(3.05, 3.1, 4.3, 1.9)], cl, p=2.3), g)       # puntera de cuero claro
    _ob(_loft("talon", [(.8, -2.98, -1.6, 2.2), (2.6, -2.95, -1.6, 2.1), (3.6, -2.84, -1.7, 1.5)], cl), g)
    pe = _foto("piel", "cotton_jersey", 1.6, "#e9dcc3", 1.0, 1.0, 1.0, 1)
    _ob(_loft("doblez", [(8.0, -2.95, 2.75, 2.62), (7.9, -3.2, 3.0, 2.88), (8.3, -3.35, 3.15, 3.02), (9.0, -3.35, 3.15, 3.02), (9.4, -3.15, 2.95, 2.82), (9.3, -2.6, 2.4, 2.3), (8.4, -2.55, 2.35, 2.25)], pe, tapa=False), g)
    co, oj = _mat("cordon", "#d9b25a", .8), _mat("ojal", "#c8a24a", .25)
    for m in [m for m in (oj,)]: m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1
    Z = [3.45, 4.1, 4.8, 5.6, 6.4, 7.2]; ap = _ob(_loft("lengueta", [(z, _frente(z) - .5, _frente(z) + .10, .95) for z in (3.1, 3.5, 4, 4.5, 5, 5.6, 6.4, 7.2, 7.9)], _cuero("cuero_osc", "#4a2612", .5)), g)
    for i, z in enumerate(Z):
        y = _frente(z)
        for s in (-1, 1): _ob(_lathe("ojal", [(.09, -.06), (.24, -.05), (.24, .06), (.09, .07)], oj, 14), g, (s * 1.25, y - .06, z), (-70, 0, 0))
        if i: z0 = Z[i - 1]; y0 = _frente(z0); [_tubo(g, [(s * 1.25, y0 + .02, z0), (s * .6, max(y0, y) + .22, z0 + (z - z0) * .28), (0, (y + y0) / 2 + .32 + .1 * (s > 0), (z + z0) / 2), (-s * .6, max(y, y0) + .22, z0 + (z - z0) * .72), (-s * 1.25, y + .02, z)], .13, co) for s in (-1, 1)]
    z, y = 7.35, _frente(7.35) + .3                                                                              # moño
    for s in (-1, 1): _tubo(g, [(0, y, z)] + [(s * (.2 + 1.35 * math.sin(math.pi * u) ** .8 * (.6 + .4 * u)), y + .22, z + .75 * math.sin(2 * math.pi * u) - .25 * u) for u in [i / 12 for i in range(1, 13)]], .13, co); _tubo(g, [(0, y, z), (s * .5, y + .2, z - .5), (s * .85, y + .15, z - 1.25), (s * .95, y + .12, z - 1.9)], .13, co)
    _ob(_bola("nudo", co, .26), g, (0, y + .12, z)); k.box((1.6, .12, 1.4), (2.62, .6, 5.0), "#8d5426", rot=(0, 3, 90), bevel=.04)


def bota_puesta(k):
    """La misma bota, del tamaño de una pierna de personaje (va en la pierna del gigante)."""
    e = _eje(k.root, (0, .1, -.02)); r = k.root; k.root = e; bota_gigante(k); k.root = r; e.scale = (.235, .235, .2)


def media(k):
    """Media a rayas con un agujero por donde sale el dedo."""
    m1, m2 = _foto("media_r", "cotton_jersey", .5, "#b3262c", 1.0, 1.0, .9, 1), _foto("media_b", "cotton_jersey", .5, "#efe6d2", 1.0, 1.0, .9, 1)
    for i in range(6): _ob(_loft("media", [(.30 + .22 * i, -.56, .56, .56), (.33 + .22 * i, -.59, .59, .59), (.49 + .22 * i, -.59, .59, .59), (.52 + .22 * i, -.56, .56, .56)], m1 if i % 2 else m2, p=5), k.root)
    _ob(_loft("pie", [(0, -.56, 1.0, .56), (.05, -.6, 1.1, .6), (.3, -.6, 1.08, .6), (.42, -.58, .8, .57), (.5, -.55, .56, .55)], m1, p=3.6), k.root); pi = _mat("piel_g", "#e8b48e", .55)
    _ob(_bola("dedo", pi, .21), k.root, (.2, 1.08, .2), sc=(1, .95, .85)); _ob(_bola("una", _mat("una_g", "#ffe9d8", .25), .11), k.root, (.2, 1.24, .27), (20, 0, 0), (1, .5, .8))


def bote(k):
    """Bote de remos convertido en zapato: 4 de ancho, 10.5 de largo, con cordones. Mira a +y (la proa)."""
    ro, ma, bo = _foto("bote", "old_planks_02", 2.4, "#b5402f", .8, 1.0, 1.0, .5), _foto("bote_in", "old_planks_02", 2.2, "#b98a55", .8, 1.0, 1.0, .7), _foto("bote_b", "old_planks_02", 2.0, "#e8dcc2", .6, 1.0, .8, .6)
    Y = [-4.6 + 9.8 * i / 26 for i in range(27)]; an = lambda y: 2.05 * max(0, 1 - max(0, (y - .2) / 5.0) ** 2.3) ** .7 * (1 - .22 * max(0, (-y - 1.5) / 3.1) ** 2) + .03; al = lambda y: 1.75 + .75 * max(0, (y) / 5.2) ** 2; B = 9
    def casco(off, mat, n):
        vs, fs = [], []
        for y in Y:
            w, h = max(.03, an(y) - off), al(y)
            for j in range(2 * B + 1): t = math.pi * (j / (2 * B)); vs.append((-w * math.copysign(abs(math.cos(t)) ** .62, math.cos(t)), y - off * (y > 4.5), h - (h - .05 - off) * math.sin(t) ** .62))
        L = 2 * B + 1
        for i in range(len(Y) - 1): fs += [(i * L + j, i * L + j + 1, (i + 1) * L + j + 1, (i + 1) * L + j) for j in range(L - 1)]
        fs.append(tuple(range(L))); _ob(_malla(n, vs, fs, mat), k.root)
    casco(0, ro, "casco"); casco(.14, ma, "casco_in")
    for s in (-1, 1): _tubo(k.root, [(s * an(y), y, al(y) + .03) for y in Y], .15, bo, 8)
    k_ = [(-3.0, .5), (-.3, .5)]
    for y, d in k_: o = k.box((2 * an(y) - .2, .95, .14), (0, y, 1.25), "#b98a55"); o.data.materials[0] = ma
    o = k.box((2 * an(-4.6) + .1, .2, 1.8), (0, -4.62, .95), "#b98a55"); o.data.materials[0] = bo; co = _mat("cordon_b", "#f6f1e3", .8)
    for i, y in enumerate((1.3, 2.05, 2.8, 3.5)):                                                               # cordones de proa a proa
        y2 = y + .75; w, w2 = an(y), an(y2); h, h2 = al(y), al(y2)
        for s in (-1, 1): _tubo(k.root, [(s * w, y, h + .12), (s * w * .4, y + .25, h + .42), (-s * w2 * .4, y2 - .25, h2 + .42), (-s * w2, y2, h2 + .12)], .11, co)
    y, h = 1.35, al(1.35) + .55
    for s in (-1, 1): _tubo(k.root, [(0, y, h)] + [(s * 1.7 * math.sin(math.pi * u) ** .8 * (.6 + .4 * u), y - .2 - .4 * u, h + .85 * math.sin(math.pi * u) * (1.2 - u)) for u in [i / 12 for i in range(1, 13)]], .15, co)
    _ob(_bola("nudo", co, .28), k.root, (0, y, h))


def sandalia(k):
    """Sandalia chiquita: 1 de ancho, 2 de largo."""
    s = _mat("sand_suela", "#8a5a34", .7); t = _cuero("sand", "#2f6fb0", .5); _ob(_loft("suela", [(0, -.95, 1.0, .44), (.05, -1, 1.05, .5), (.2, -1, 1.05, .5), (.25, -.96, 1.0, .46)], s, p=2.3), k.root)
    for y, a in ((.42, .42), (-.55, .55)): _tubo(k.root, [(.46 * math.cos(q), y, .2 + a * math.sin(q)) for q in [math.pi * i / 12 for i in range(13)]], .085, t)
    _tubo(k.root, [(-.42, -.55, .3), (-.44, 0, .42), (-.40, .42, .32)], .07, t); _tubo(k.root, [(.42, -.55, .3), (.44, 0, .42), (.40, .42, .32)], .07, t); _ob(_bola("hebilla", _mat("ojal", "#c8a24a", .25), .11), k.root, (.44, 0, .42))


def caramelo(k):
    """Caramelo envuelto en papel brilloso, acostado: 2.2 de ancho, 1 de alto."""
    r, b = _mat("car_r", "#e0243a", .18, coat=1), _mat("car_b", "#fff3ea", .2, coat=1); vs, fs = [], []; n, L = 14, 32
    for q in range(2):
        vs, fs = [], []
        for j in range(n + 1):
            u = -1 + 2 * j / n; R = .5 * (1 - abs(u) ** 2.6) ** .5 + .02; vs += [(u * .58, R * math.cos(2 * math.pi * i / L), .5 + R * math.sin(2 * math.pi * i / L)) for i in range(L)]
        for j in range(n): fs += [(j * L + i, j * L + (i + 1) % L, (j + 1) * L + (i + 1) % L, (j + 1) * L + i) for i in range(L) if ((i + j) // 4) % 2 == q]
        _ob(_malla("car", vs, fs, (r, b)[q]), k.root)
    for s in (-1, 1):
        vs, fs = [], []; L = 28
        for j, (x, R) in enumerate(((.52, .08), (.62, .13), (.85, .32), (1.12, .5))): vs += [(s * (x + (.05 if i % 2 else 0) * j), R * (1 + (.16 if i % 2 else -.12) * (j > 0)) * math.cos(2 * math.pi * i / L), .5 + R * (1 + (.16 if i % 2 else -.12) * (j > 0)) * math.sin(2 * math.pi * i / L)) for i in range(L)]
        for j in range(3): fs += [(j * L + i, j * L + (i + 1) % L, (j + 1) * L + (i + 1) % L, (j + 1) * L + i) for i in range(L)]
        _ob(_malla("car_punta", vs, fs, r, False), k.root)


PAPEL = dict(rojo=("#b8202e", "#f2d27a"), verde=("#1f7a4a", "#f6efe0"), azul=("#2350a0", "#f2d27a"), violeta=("#6a2f94", "#f2d27a"))
def regalo(k):
    """Regalo de 2x2x2 con papel y moño. "#color"."""
    p, c = PAPEL[k.arg or "rojo"]; pa = _mat("papel_" + p, p, .32, coat=.3); ci = _mat("cinta_" + c, c, .28, coat=.5)
    for q, z, m in (((2, 2, 1.7), .85, pa), ((2.14, 2.14, .42), 1.8, pa), ((.42, 2.04, 1.74), .86, ci), ((2.04, .42, 1.74), .86, ci), ((.42, 2.18, .46), 1.8, ci), ((2.18, .42, .46), 1.8, ci)): o = k.box(q, (0, 0, z), "#ffffff", bevel=.05); o.data.materials[0] = m
    for a in range(0, 360, 60):
        e = _eje(k.root, (0, 0, 2.02)); e.rotation_euler.z = math.radians(a + 20); vs, fs = [], []; n = 14
        for i in range(n + 1): t = 2 * math.pi * i / n; x, z = .42 - .42 * math.cos(t), .30 * math.sin(t) * (1 if i <= n / 2 else .35) + .12; vs += [(x, -.17 * (1 - .5 * abs(math.cos(t / 2)) ** 4), z), (x, .17 * (1 - .5 * abs(math.cos(t / 2)) ** 4), z)]
        fs = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]; _ob(_malla("mono", vs, fs, ci), e)
    _ob(_bola("nudo", ci, .2), k.root, (0, 0, 2.15))


def _oro():
    m = _mat("oro", "#f0b93c", .22); m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .9; return m
def corona(k):
    """Corona de rey (va en la cabeza; base en el mentón). "#color" de las piedras."""
    o, L = _oro(), 60; z0 = 1.02; ge = _mat("gema_" + (k.arg or "rojo"), dict(rojo="#d4102a", verde="#0fa35a", azul="#1f5fe0").get(k.arg or "rojo"), .08, emit=.25, coat=1); te = _mat("forro_" + (k.arg or "rojo"), dict(rojo="#8d1220", verde="#11603a", azul="#1d3c8a").get(k.arg or "rojo"), .9); vs, fs = [], []
    alto = lambda i: .42 + .55 * abs(math.cos(math.pi * i / 10)) ** 2.2
    for j, R in enumerate((.86, .92, .84, .78)): vs += [(R * math.cos(2 * math.pi * i / L), R * math.sin(2 * math.pi * i / L), z0 + (alto(i) if j in (1, 2) else 0)) for i in range(L)]
    for j in range(3): fs += [(j * L + i, j * L + (i + 1) % L, (j + 1) * L + (i + 1) % L, (j + 1) * L + i) for i in range(L)]
    _ob(_malla("corona", vs, fs, o, False), k.root); _ob(_lathe("aro", [(.84, z0), (.97, z0 + .02), (.97, z0 + .2), (.84, z0 + .22)], o, 48), k.root)
    _ob(_bola("forro", te, .8), k.root, (0, 0, z0 + .12), sc=(1, 1, .62))
    for i in range(12): a = 2 * math.pi * (i + .5) / 12; _ob(_bola("gema", ge if i % 2 else _mat("perla", "#fff6e6", .15, coat=1), .09 if i % 2 else .07), k.root, (.97 * math.cos(a), .97 * math.sin(a), z0 + .11))
    for i in range(6): a = 2 * math.pi * i / 6; _ob(_bola("punta", o, .1), k.root, (.9 * math.cos(a), .9 * math.sin(a), z0 + 1.0))


def capa(k):
    """Capa con borde de piel blanca (va en el torso, base en la cintura). "#color"."""
    c = dict(rojo="#a3172a", verde="#17683f", azul="#24489c")[k.arg or "rojo"]; m = _foto("capa_" + c, "cotton_jersey", 1.4, c, .8, 1.0, .6, .8); w = _foto("armino", "cotton_jersey", .7, "#f1ead9", 1.0, 1.0, 1.0, 1); vs, fs = [], []; A, B = 26, 12
    for j in range(B + 1):
        u = j / B; z = 2.08 - 3.7 * u
        for i in range(A + 1): t = -1 + 2 * i / A; x = t * (1.12 + .75 * u); vs.append((x, -.62 - .62 * u - (1 - abs(t) ** 3) * .12 - .11 * u * math.cos(t * 15) + .5 * abs(t) ** 6 * (1 - u), z))
    fs = [(j * (A + 1) + i, j * (A + 1) + i + 1, (j + 1) * (A + 1) + i + 1, (j + 1) * (A + 1) + i) for j in range(B) for i in range(A)]; o = _ob(_malla("capa", vs, fs, m), k.root); md = o.modifiers.new("g", "SOLIDIFY"); md.thickness = .07
    b = vs[-(A + 1):]; _tubo(k.root, b, .15, w, 8); [_tubo(k.root, [vs[j * (A + 1) + i] for j in range(B + 1)], .11, w, 8) for i in (0, A)]
    _tubo(k.root, [(1.08 * math.cos(a), .0 + .57 * math.sin(a), 2.0 - .22 * max(0, math.sin(a))) for a in [2 * math.pi * i / 28 for i in range(29)]], .13, w, 10); _ob(_bola("broche", _oro(), .14), k.root, (0, .68, 1.74), sc=(1, .6, 1))


TUN = dict(rojo="#c9b48a", verde="#d8cdb0", azul="#c6a56a")
def tunica(k):
    """Túnica de rey con faja dorada (va en el torso). "#color"."""
    c = TUN[k.arg or "rojo"]; m = _foto("tun_" + c, "cotton_jersey", 1.3, c, .8, 1.0, .7, .85); g = k.root
    _ob(_loft("tunica", [(-.75, -.60, .60, 1.12), (-.7, -.62, .62, 1.14), (.25, -.56, .56, 1.06), (.45, -.55, .55, 1.045), (1.9, -.55, .55, 1.045), (2.03, -.5, .5, 1.0)], m, p=7, lados=56), g); _ob(_loft("faja", [(.28, -.58, .58, 1.08), (.32, -.61, .61, 1.11), (.52, -.61, .61, 1.11), (.56, -.58, .58, 1.08)], _oro(), p=7, lados=56), g)
    d = dict(rojo="#a3172a", verde="#17683f", azul="#24489c")[k.arg or "rojo"]; b = _foto("tun_b" + d, "cotton_jersey", 1.0, d, .8, 1.0, .6, .8); _ob(_loft("banda", [(-.76, .56, .64, .2), (.3, .52, .6, .2), (1.9, .5, .575, .2)], b, p=6), g); _ob(_loft("ruedo", [(-.78, -.63, .63, 1.15), (-.55, -.625, .625, 1.145)], b, p=7, lados=56), g)


def manga_rey(k):
    """Manga de la túnica con puño dorado (va en el brazo). "#color"."""
    c = TUN[k.arg or "rojo"]; m = _foto("tun_" + c, "cotton_jersey", 1.3, c, .8, 1.0, .7, .85); _ob(_loft("manga", [(.42, -.55, .55, .55), (.6, -.545, .545, .545), (1.95, -.535, .535, .535), (2.04, -.5, .5, .5)], m, p=7), k.root); _ob(_loft("puno", [(.36, -.55, .55, .55), (.4, -.58, .58, .58), (.56, -.58, .58, .58), (.6, -.55, .55, .55)], _oro(), p=7), k.root)


def zapato(k):
    """Zapatilla de lona: 1.05 de ancho, 2.5 de largo. "#color"."""
    c = dict(rojo="#c4252b", azul="#2456a8", verde="#2d7d4b")[k.arg or "rojo"]; lo = _foto("lona_" + c, "denim_fabric", .5, c, .7, 1.0, .6, .85); go, co, g = _mat("goma", "#f1ece0", .45), _mat("cordon_z", "#faf7ee", .8), k.root
    _ob(_loft("goma", [(0, -1.02, 1.42, .48), (.04, -1.08, 1.5, .54), (.30, -1.08, 1.5, .54), (.34, -1.04, 1.44, .5)], go), g); _ob(_loft("raya", [(.2, -1.09, 1.51, .55), (.24, -1.09, 1.51, .55)], _mat("raya_" + c, c, .5)), g)
    P = [(.3, -1.02, 1.36, .49), (.5, -1.03, 1.3, .49), (.7, -1.0, 1.0, .47), (.86, -.98, .62, .455), (1.02, -.97, .34, .45), (1.3, -.98, .16, .45), (1.45, -1.0, .14, .46)]; _ob(_loft("lona", P + [(1.45, -.92, .06, .39), (1.0, -.88, .1, .36)], lo), g); _ob(_loft("punta", [(.3, .85, 1.42, .47), (.5, .87, 1.36, .45), (.66, .9, 1.16, .36)], go), g)
    fr = lambda z: next(a[2] + (b[2] - a[2]) * (z - a[0]) / (b[0] - a[0]) for a, b in zip(P, P[1:]) if a[0] <= z <= b[0]); Z = [.74, .86, .98, 1.12, 1.27]
    for a, b in zip(Z, Z[1:]):
        for s in (-1, 1): _tubo(g, [(s * .24, fr(a) + .03, a), (0, (fr(a) + fr(b)) / 2 + .07, (a + b) / 2 + .02), (-s * .24, fr(b) + .03, b)], .032, co, 8)
    z, y = 1.3, fr(1.3) + .06
    for s in (-1, 1): _tubo(g, [(0, y, z)] + [(s * (.05 + .36 * math.sin(math.pi * u) ** .8 * (.6 + .4 * u)), y + .1, z + .16 * math.sin(2 * math.pi * u) - .08 * u) for u in [i / 10 for i in range(1, 11)]], .032, co, 8)


def barba(k):
    """Barba rizada (cabeza, base en el mentón). "#blanca|marron|negra"."""
    c = dict(blanca="#e9e4da", marron="#5a3419", negra="#1c1614")[k.arg or "blanca"]; m = _foto("barba_" + c, "cotton_jersey", .35, c, 1.0, 1.0, 1.2, .95); r = random.Random(3)
    for i in range(46): x = r.uniform(-.56, .56); z = r.uniform(-.55, .30); q = 1 - .55 * abs(z + .1) if z < -.1 else 1; _ob(_bola("rulo", m, 1, 12), k.root, (x * q, .52 + .13 * r.random() - .16 * abs(x), min(z, .22 if abs(x) < .33 else .4)), sc=(r.uniform(.13, .2),) * 3)
    for s in (-1, 1): _ob(_bola("bigote", m, 1, 14), k.root, (s * .2, .67, .40), (0, s * 14, 0), (.23, .1, .085))


BUILDERS = dict(bota_gigante=bota_gigante, bota_puesta=bota_puesta, media=media, bote=bote, sandalia=sandalia, caramelo=caramelo, regalo=regalo, corona=corona, capa=capa, tunica=tunica, manga_rey=manga_rey, zapato=zapato, barba=barba)
