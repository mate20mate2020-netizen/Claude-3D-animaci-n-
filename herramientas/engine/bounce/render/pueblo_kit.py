"""Piezas para un pueblito de Roblox: casas de tablas de colores con techo a dos aguas, arboles redondos, plaza de piedra,
fuente, faroles negros, municipalidad blanca. Lo usan los sets plaza_pueblo, calle_* y parque_pueblo (render/setlib)."""
import math

import bpy

import sets as S
import sets_school as K
from sets import Batch, emit_mat, hexcol, mat, plane


def _nt(name, rough=0.8):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.25
    return m, m.node_tree, b


def _ramp(nt, fac, stops, const=False):
    r = nt.nodes.new("ShaderNodeValToRGB")
    if const:
        r.color_ramp.interpolation = "CONSTANT"
    els = r.color_ramp.elements
    while len(els) < len(stops):
        els.new(0.5)
    for e, (p, c) in zip(els, stops):
        e.position, e.color = p, hexcol(c)
    nt.links.new(fac, r.inputs[0])
    return r.outputs[0]


def piedra(name="piedra", tile=2.3, cols=("#a9aab0", "#bcbdc2", "#cdced2"), junta="#85868d"):
    """Piso de piedras irregulares."""
    m, nt, b = _nt(name, 0.85)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    v = []
    for feat in ("F1", "DISTANCE_TO_EDGE"):
        n = nt.nodes.new("ShaderNodeTexVoronoi")
        n.voronoi_dimensions, n.feature = "2D", feat
        n.inputs["Scale"].default_value = 1.0 / tile
        n.inputs["Randomness"].default_value = 0.85
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        v.append(n)
    sc = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(v[0].outputs["Color"], sc.inputs[0])
    col = _ramp(nt, sc.outputs[0], [(0.0, cols[0]), (0.5, cols[1]), (1.0, cols[2])])
    edge = _ramp(nt, v[1].outputs["Distance"], [(0.02, "#000000"), (0.05, "#ffffff")])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(edge, mix.inputs[0])
    mix.inputs[6].default_value = hexcol(junta)
    nt.links.new(col, mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.5, 0.06
    nt.links.new(edge, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def tablas(color, alto=0.62):
    """Pared de tablas horizontales: cada tabla mas oscura en el borde de abajo."""
    m, nt, b = _nt("tablas" + color, 0.75)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sp.inputs[0])
    d = nt.nodes.new("ShaderNodeMath")
    d.operation = "DIVIDE"
    nt.links.new(sp.outputs["Z"], d.inputs[0])
    d.inputs[1].default_value = alto
    f = nt.nodes.new("ShaderNodeMath")
    f.operation = "FRACT"
    nt.links.new(d.outputs[0], f.inputs[0])
    sh = _ramp(nt, f.outputs[0], [(0.0, "#a8a8b4"), (0.10, "#c4c4cc"), (0.16, "#ffffff"), (1.0, "#f3f3f3")])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs[0].default_value = 1.0
    mix.inputs[6].default_value = hexcol(color)
    nt.links.new(sh, mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return m


def poly(B, verts, faces, m):
    vs, fs = B.parts.setdefault(m, ([], []))
    o = len(vs)
    vs.extend(verts)
    fs.extend(tuple(o + i for i in f) for f in faces)


def esfera(B, c, r, m, seg=10, rings=6, squash=0.92):
    vs, fs = [(c[0], c[1], c[2] - r * squash)], []
    for i in range(1, rings):
        a = math.pi * i / rings
        for j in range(seg):
            p = 2 * math.pi * (j + 0.5 * (i % 2)) / seg
            vs.append((c[0] + r * math.sin(a) * math.cos(p), c[1] + r * math.sin(a) * math.sin(p), c[2] - r * squash * math.cos(a)))
    vs.append((c[0], c[1], c[2] + r * squash))
    top = len(vs) - 1
    for j in range(seg):
        fs.append((0, 1 + (j + 1) % seg, 1 + j))
        fs.append((top, top - seg + j, top - seg + (j + 1) % seg))
    for i in range(rings - 2):
        for j in range(seg):
            a, b = 1 + i * seg + j, 1 + i * seg + (j + 1) % seg
            c0, d = a + seg, b + seg
            fs.append((a, b, d, c0))
    poly(B, vs, fs, m)


class Kit:
    def __init__(self, night):
        self.night = night
        self.B = Batch("pueblo")
        self.white = mat("p_blanco", "#f4f3ee", 0.6)
        self.base = mat("p_zocalo", "#b9bac0", 0.8)
        self.glass = emit_mat("p_vidrio", "#ffd27a", 1.35) if night else mat("p_vidrio", "#4f86c6", 0.2, emit=0.08, spec=0.7)
        self.dark = mat("p_farol", "#23262e", 0.45)
        self.bulb = emit_mat("p_foco", "#ffe9b0" if night else "#fff6dc", 3.0 if night else 1.0)
        self.wood = mat("p_puerta", "#5d3a22", 0.6)
        self.leaf = [mat("p_hoja%d" % i, c, 0.85) for i, c in enumerate(("#3f9f45", "#4fb04c", "#358c43"))]
        self.pine = mat("p_pino", "#2f7a4c", 0.85)
        self.trunk = mat("p_tronco", "#6b4227", 0.9)
        self.m = {}

    def siding(self, c):
        if c not in self.m:
            import realista
            self.m[c] = realista.pbr("painted_brick", c, 8.0, self.hollin)
        return self.m[c]

    hollin = 0.0

    def teja(self, c):
        import realista
        return realista.pbr("clay_roof_tiles_02", c, 7.0, self.hollin)

    def color(self, c):
        k = "c" + c
        if k not in self.m:
            self.m[k] = mat("p_col" + c, c, 0.8)
        return self.m[k]

    def casa(self, x, y, w, d, h, c, techo, yaw=0.0, frente="alero", puerta=0.0):
        """Casa con el frente hacia +y local. frente: "alero" (techo paralelo a la calle) o "punta" (triangulo al frente)."""
        B, cs, sn = self.B, math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        T = lambda p: (x + p[0] * cs - p[1] * sn, y + p[0] * sn + p[1] * cs, p[2])
        bx = lambda p, s, m: B.box(T(p), s, m, yaw)
        wall, roof = self.siding(c), self.teja(techo)
        bx((0, 0, h / 2 + 0.3), (w, d, h), wall)
        bx((0, 0, 0.4), (w + 0.5, d + 0.5, 0.8), self.base)
        for a in (-1, 1):
            for b in (-1, 1):
                bx((a * w / 2, b * d / 2, h / 2 + 0.3), (0.55, 0.55, h), self.white)
        bx((0, 0, h + 0.2), (w + 0.4, d + 0.4, 0.45), self.white)
        z0, o, t = h + 0.4, 1.1, 0.45                       # techo a dos aguas con alero
        L, H = (w, d) if frente == "alero" else (d, w)        # L: largo de la cumbrera; H: ancho que cubre
        rise = H * 0.40
        U = (lambda u, v, z: T((u, v, z))) if frente == "alero" else (lambda u, v, z: T((v, u, z)))
        for s in (-1, 1):
            e = H / 2 + o
            zl = z0 - rise * o / (H / 2)
            q = [U(-L / 2 - o, s * e, zl), U(L / 2 + o, s * e, zl), U(L / 2 + o, 0, z0 + rise), U(-L / 2 - o, 0, z0 + rise)]
            q += [(a, b, z + t) for a, b, z in q]
            poly(B, q, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (3, 2, 6, 7), (0, 3, 7, 4)], roof)
            r = [U(s * L / 2, -H / 2, z0), U(s * L / 2, H / 2, z0), U(s * L / 2, 0, z0 + rise)]
            poly(B, r, [(0, 1, 2)], wall)
            for v in (-1, 1):                                # borde blanco del techo
                a, b = (s * (L / 2 + o), v * e, zl), (s * (L / 2 + o), 0, z0 + rise)
                k = s * 0.14
                p = [U(a[0], a[1], a[2] - 0.3), U(b[0], b[1], b[2] - 0.3), U(b[0], b[1], b[2] + t + 0.08), U(a[0], a[1], a[2] + t + 0.08)]
                p += [U(a[0] + k, a[1], a[2] - 0.3), U(b[0] + k, b[1], b[2] - 0.3), U(b[0] + k, b[1], b[2] + t + 0.08), U(a[0] + k, a[1], a[2] + t + 0.08)]
                poly(B, p, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (2, 6, 7, 3), (1, 5, 6, 2), (0, 3, 7, 4)], self.white)
        f = d / 2

        def ventana(px, pz, ww=2.6, hh=3.2, lado=0):
            for sz, off, mm in (((ww + 0.7, 0.3, hh + 0.7), 0.1, self.white), ((ww, 0.2, hh), 0.2, self.glass),
                                ((0.18, 0.12, hh), 0.32, self.white), ((ww, 0.12, 0.18), 0.32, self.white)):
                if lado:
                    bx((lado * (w / 2 + off), px, pz), (sz[1], sz[0], sz[2]), mm)
                else:
                    bx((px, f + off, pz), sz, mm)
            if not lado:
                bx((px, f + 0.4, pz - hh / 2 - 0.45), (ww + 1.1, 0.8, 0.3), self.white)

        pisos = max(1, int(h // 7))
        n = max(2, int(w // 5))
        for j in range(pisos):
            zc = 4.2 + j * 6.6
            for i in range(n):
                px = (i + 0.5) * w / n - w / 2
                if j == 0 and puerta is not None and abs(px - puerta * w) < 2.9:
                    continue
                ventana(px, zc)
            for lado in (-1, 1):
                for py in (-d * 0.25, d * 0.25):
                    ventana(py, zc, lado=lado)
        if puerta is not None:
            px = puerta * w
            bx((px, f + 0.12, 4.0), (3.9, 0.35, 7.0), self.white)
            bx((px, f + 0.28, 3.8), (3.0, 0.3, 6.2), self.wood)
            for zz in (2.6, 5.3):
                bx((px, f + 0.45, zz), (2.0, 0.08, 1.9), self.color("#4b2d19"))
            bx((px + 1.1, f + 0.5, 3.7), (0.28, 0.28, 0.28), self.color("#e0b040"))
            bx((px, f + 1.2, 0.35), (4.6, 2.4, 0.7), self.base)
            bx((px, f + 0.5, 8.1), (0.8, 0.7, 0.8), self.bulb)
            if self.night:
                p = T((px, f + 2.2, 7.6))
                S.point(p, "#ffd9a0", 130.0, 0.4)

    def arbol(self, x, y, s=1.0, i=0):
        B, m = self.B, self.leaf[i % 3]
        B.cone((x, y, 0), 0.62 * s, 0.46 * s, 5.2 * s, self.trunk, 8)
        esfera(B, (x, y, 7.6 * s), 3.5 * s, m)
        esfera(B, (x + 1.5 * s, y + 0.9 * s, 6.5 * s), 2.3 * s, self.leaf[(i + 1) % 3])
        esfera(B, (x - 1.6 * s, y + 0.5 * s, 6.9 * s), 2.2 * s, m)

    def pino(self, x, y, s=1.0):
        self.B.cone((x, y, 0), 0.5 * s, 0.4 * s, 2.0 * s, self.trunk, 6)
        for r, z, h in ((3.0, 1.6, 4.4), (2.4, 4.0, 4.0), (1.7, 6.3, 3.8)):
            self.B.cone((x, y, z * s), r * s, 0.0, h * s, self.pine, 8)

    def farol(self, x, y, h=10.0, luz=True):
        B = self.B
        B.cone((x, y, 0), 0.6, 0.45, 1.0, self.dark, 10)
        B.cone((x, y, 1.0), 0.24, 0.2, h - 1.0, self.dark, 10)
        B.box((x, y, h + 0.05), (1.3, 1.3, 0.2), self.dark)
        B.cone((x, y, h + 0.15), 0.42, 0.6, 1.4, self.bulb, 8)
        B.cone((x, y, h + 1.55), 0.95, 0.1, 0.8, self.dark, 8)
        if self.night and luz:
            S.point((x, y + 1.2, h), "#ffd9a0", 420.0, 0.8)

    def banco(self, x, y, yaw=0.0):
        w = self.color("#a8683a")
        for k in range(3):
            self.B.box((x, y + k * 0.55, 1.5), (5.2, 0.45, 0.22), w, yaw)
        for k in range(2):
            self.B.box((x, y - 0.35, 2.3 + k * 0.65), (5.2, 0.2, 0.5), w, yaw)
        for s in (-2.1, 2.1):
            self.B.box((x + s, y + 0.5, 0.75), (0.3, 1.7, 1.5), self.dark, yaw)

    def fuente(self, x, y, s=1.0):
        B, st = self.B, self.color("#e9ebee")
        agua = mat("p_agua", "#5cc0ee", 0.08, emit=0.25 if self.night else 0.1, spec=0.8)
        chorro = emit_mat("p_chorro", "#cdefff", 0.8 if self.night else 1.0, alpha=0.6)
        for r0, r1, z, h, m in ((5.6, 5.6, 0, 0.5, st), (5.2, 5.2, 0.5, 1.2, st), (5.5, 5.5, 1.7, 0.3, st), (4.7, 4.7, 1.72, 0.32, agua),
                                (0.9, 0.7, 1.9, 3.2, st), (0.8, 2.6, 5.1, 0.7, st), (2.3, 2.3, 5.78, 0.08, agua), (0.5, 0.4, 5.8, 1.7, st), (0.4, 1.2, 7.5, 0.45, st)):
            B.cone((x, y, z * s), r0 * s, r1 * s, h * s, m, 28)
        for j in range(8):
            a = 2 * math.pi * j / 8
            for (r, z), (r2, z2) in zip([(1.0, 7.9), (1.8, 8.7), (2.6, 8.3), (3.2, 6.6), (3.6, 4.4)], [(1.8, 8.7), (2.6, 8.3), (3.2, 6.6), (3.6, 4.4), (3.8, 2.0)]):
                p, q, n = (x + r * s * math.cos(a), y + r * s * math.sin(a)), (x + r2 * s * math.cos(a), y + r2 * s * math.sin(a)), 0.13 * s
                tx, ty = -math.sin(a) * n, math.cos(a) * n
                poly(B, [(p[0] - tx, p[1] - ty, z * s), (p[0] + tx, p[1] + ty, z * s), (q[0] + tx, q[1] + ty, z2 * s), (q[0] - tx, q[1] - ty, z2 * s)], [(0, 1, 2, 3)], chorro)
        if self.night:
            S.point((x, y + 5.0 * s, 5.0 * s), "#a8dcff", 260.0, 1.0)

    def municipalidad(self, x, y):
        B, w, g = self.B, self.color("#f4efe2"), self.color("#e6dcc6")
        B.box((x, y - 7, 6.5), (30, 14, 13), self.siding("#e8a06c"))
        B.box((x, y - 7, 13.4), (31.4, 15.4, 0.9), g)
        for k in range(4):
            B.box((x, y + 3.2 - k * 0.9, 0.3 + k * 0.5), (18 - k * 0.4, 5.0, 0.6), g)
        for k in range(6):
            cx = x - 7.5 + k * 3.0
            B.cone((cx, y + 2.2, 2.0), 0.6, 0.55, 9.0, w, 14)
            B.box((cx, y + 2.2, 11.2), (1.6, 1.6, 0.5), g)
        B.box((x, y + 1.4, 12.0), (18.4, 4.0, 1.3), w)
        poly(B, [(x - 9.4, y + 3.4, 12.6), (x + 9.4, y + 3.4, 12.6), (x, y + 3.4, 16.4), (x - 9.4, y - 2, 12.6), (x + 9.4, y - 2, 12.6), (x, y - 2, 16.4)],
             [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (1, 4, 5, 2)], w)
        for cx in (-12.2, 12.2):
            for z in (4.6, 9.6):
                B.box((x + cx, y + 0.12, z), (3.5, 0.3, 3.7), g)
                B.box((x + cx, y + 0.25, z), (2.8, 0.2, 3.0), self.glass)
                B.box((x + cx, y + 0.38, z), (0.18, 0.12, 3.0), w)
        B.box((x, y + 0.2, 5.2), (3.6, 0.3, 6.4), self.wood)

    def valla(self, x0, x1, y):
        self.B.box(((x0 + x1) / 2, y, 1.1), (x1 - x0, 0.15, 0.3), self.white)
        self.B.box(((x0 + x1) / 2, y, 2.1), (x1 - x0, 0.15, 0.3), self.white)
        for k in range(int((x1 - x0) / 0.95)):
            cx = x0 + 0.5 + k * 0.95
            self.B.box((cx, y + 0.12, 1.35), (0.55, 0.15, 2.7), self.white)
            self.B.cone((cx, y + 0.12, 2.7), 0.36, 0.0, 0.4, self.white, 4, math.pi / 4)

    def guirnalda(self, a, b, n=16, baja=2.2):
        fc = [self.color(c) for c in ("#e5484d", "#f5c542", "#3fae5a", "#3f7fe0", "#e56ba8")]
        for k in range(n):
            u = (k + 0.5) / n
            p = [a[i] + (b[i] - a[i]) * u for i in range(3)]
            p[2] -= baja * math.sin(math.pi * u)
            poly(self.B, [(p[0] - 0.55, p[1], p[2]), (p[0] + 0.55, p[1], p[2]), (p[0], p[1], p[2] - 1.3)], [(0, 1, 2), (2, 1, 0)], fc[k % 5])

    def flores(self, rng, x0, x1, y0, y1, n):
        cs = [self.color(c) for c in ("#ff9ec4", "#ffe066", "#ffffff", "#b79cff")]
        for _ in range(n):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            self.B.box((x, y, 0.35), (0.07, 0.07, 0.7), self.leaf[2])
            self.B.cone((x, y, 0.65), 0.1, 0.26, 0.16, rng.choice(cs), 6)

    def fondo(self, rng, r0=70, r1=190, n=70, frente=True):
        """Arboles y casitas lejos, para que el pueblo siga hasta el horizonte."""
        pal = (("#f3d98b", "#c4483a"), ("#8fc1ea", "#3f5f94"), ("#a9d79a", "#6b7280"), ("#f0a9b4", "#8a4636"), ("#c3b0ea", "#4a6fae"), ("#f4c08a", "#a03c32"))
        for i in range(n):
            a, r = rng.uniform(0, 2 * math.pi), rng.uniform(r0, r1)
            x, y = math.cos(a) * r, math.sin(a) * r
            (self.arbol(x, y, rng.uniform(1.2, 2.0), i) if i % 3 else self.pino(x, y, rng.uniform(1.6, 2.6)))
        for i in range(14):
            a = 2 * math.pi * i / 14 + 0.2
            c, t = pal[i % 6]
            self.casa(math.cos(a) * 82, math.sin(a) * 82, 17, 13, 13, c, t, yaw=math.degrees(a) + 90, puerta=None)

    def suelo(self):
        plane("p_pasto", -700, -700, 700, 700, 0.0, S.tex_mat("p_pasto", "grass", tile=9.0, tint="#63bf48", tint_mix=0.6, bright=1.22, rough=0.95, normal=0.8))

    def fin(self):
        self.B.build()


def calle(rng, lk, casas):
    """Vereda con casas de colores atras y la calle adelante. casas: [(color, techo, frente)] de la de atras y sus vecinas."""
    k = Kit(bool(lk.get("night")))
    k.suelo()
    G = Batch("calle_piso")
    losa, junta = S.concrete_mat("c_losa", "#cfd0d6"), mat("c_junta", "#8f9098", 0.9)
    G.box((0, 2.0, 0.03), (400, 13.0, 0.06), junta)
    for i in range(-14, 15):
        for j in range(2):
            G.box((i * 6.4, -1.2 + j * 6.4, 0.05), (6.28, 6.28, 0.1), losa)
    G.box((0, 23.0, 0.02), (400, 29.0, 0.04), S.asphalt_mat("c_asfalto"))
    G.box((0, 8.75, 0.12), (400, 0.5, 0.24), k.base)
    for i in range(-16, 17):
        G.box((i * 9.0, 23.0, 0.05), (4.5, 0.4, 0.03), k.white)
    G.box((0, 41.0, 0.06), (400, 7.0, 0.12), losa)
    G.box((0, -10.0, 0.05), (4.6, 12.0, 0.1), losa)
    G.build()
    (c, t, f), izq, der = casas
    k.casa(0, -23.0, 20, 14, 14, c, t, frente=f)
    k.casa(25.5, -24.5, 18, 14, 13.5, izq[0], izq[1], frente=izq[2], puerta=0.2)
    k.casa(-25.5, -24.5, 18, 14, 13.5, der[0], der[1], frente=der[2], puerta=-0.2)
    k.arbol(10.8, -10.5, 1.15, 0)
    k.arbol(-11.4, -11.5, 1.05, 1)
    k.arbol(36.5, -12, 1.2, 2)
    k.arbol(-37, -12, 1.2, 0)
    for x in (-9.2, 9.4, 30, -30):
        k.farol(x, -5.6, luz=abs(x) < 12)
    for s in (-1, 1):
        k.valla(min(s * 3.2, s * 8.2), max(s * 3.2, s * 8.2), -9.0)
        k.flores(rng, min(s * 3, s * 9), max(s * 3, s * 9), -14.5, -10.0, 16)
    for i, x in enumerate((-50, -25, 0, 25, 50)):
        q = casas[i % 3]
        k.casa(x, 57, 18, 14, 13.5, q[0], q[1], yaw=180, frente=q[2], puerta=0.1)
    k.fondo(rng)
    k.fin()


def plaza(rng, lk):
    k = Kit(bool(lk.get("night")))
    k.suelo()
    plane("p_plaza", -34, -31, 34, 34, 0.05, piedra())
    k.fuente(0, -17.5, 1.05)
    k.municipalidad(0, -39)
    for x, y, c, t, f, yaw in ((25, -31, "#f2dd8c", "#b8433a", "punta", -8), (-25, -31, "#86bdea", "#3f5f94", "punta", 8),
                               (44, -20, "#a5d69a", "#5a6b80", "alero", -50), (-44, -20, "#c3aeec", "#4a6fae", "alero", 50)):
        k.casa(x, y, 17, 14, 14, c, t, yaw=-yaw, frente=f)
    for i, (x, c, t) in enumerate(((-48, "#f0a9b4", "#8a4636"), (-28, "#a5d69a", "#5a6b80"), (-8, "#f4c08a", "#a03c32"), (12, "#86bdea", "#3f5f94"), (32, "#f2dd8c", "#b8433a"), (52, "#c3aeec", "#4a6fae"))):
        k.casa(x, 60, 16, 13, 13.5, c, t, yaw=180, frente=("punta", "alero")[i % 2])
    for s in (-1, 1):
        k.casa(s * 52, 8, 18, 14, 13.5, ("#f4c08a", "#f0a9b4")[s > 0], "#a03c32", yaw=s * 90, frente="punta")
        k.farol(s * 12.5, -12.0)
        k.farol(s * 22, 4.0, luz=False)
        k.arbol(s * 15.5, -23.5, 1.25, s + 1)
        k.arbol(s * 34, -10, 1.3, s + 2)
        k.arbol(s * 37, 20, 1.3, s + 1)
        k.banco(s * 9.4, -13.4)
    for s in (-1, 1):
        k.guirnalda((s * 12.5, -12, 10.4), (s * 34, -22, 13.0), 16)
    k.guirnalda((-12.5, -12, 10.6), (12.5, -12, 10.6), 18, 1.6)
    k.fondo(rng, 85, 200)
    k.fin()


def parque(rng, lk):
    k = Kit(bool(lk.get("night")))
    k.suelo()
    plane("p_camino", -200, -2.6, 200, 4.4, 0.05, piedra(tile=1.9, cols=("#c9bda6", "#d6cbb5", "#e0d7c4"), junta="#a3977f"))
    k.casa(17, -34, 18, 14, 13.5, "#f0a9b4", "#8a4636", frente="punta")
    k.casa(-7, -36, 19, 14, 14, "#86bdea", "#3f5f94")
    k.casa(-33, -34, 18, 14, 13.5, "#f2dd8c", "#b8433a", frente="punta")
    k.casa(41, -34, 18, 14, 13.5, "#a5d69a", "#5a6b80")
    k.valla(-60, 60, -23.0)
    for i, (x, y, s) in enumerate(((11, -12, 1.2), (-12.5, -13, 1.3), (25, -17, 1.4), (-25, -9, 1.3), (30, 14, 1.3), (-29, 16, 1.3), (1.5, -20.5, 0.9))):
        k.arbol(x, y, s, i)
    for x in (-8.6, 8.8, 27, -27):
        k.farol(x, -4.6, luz=abs(x) < 10)
    k.banco(5.0, -7.6)
    k.banco(-4.6, -7.6)
    k.flores(rng, -24, 24, -20, -5.5, 90)
    k.fondo(rng, 60, 180)
    k.fin()
