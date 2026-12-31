"""Pueblo costero realista (necesita MODO_REAL=1): casas viejas con postigos y tejas, escalera, adoquines, cerro lleno de casas, playa y agua que refleja.
Todo está hecho con código y con fotos y modelos de Poly Haven (CC0). Lo usan los sets costa_plaza y costa_playa."""
import math
import random

import bpy
import numpy as np

import modo_real as R
import sets as S

n_, mez = R._n, R._mezcla
COL = ("#d3b08c", "#dccaa6", "#c79a80", "#d6bfae", "#cbb27e", "#dbcfb8", "#bd8b78", "#bdb69f")
POST = ("#3f5f4a", "#54708a", "#6b4a35", "#7f8f78", "#8a4b3a")


def rango(nt, v, a, b, c, d):
    m = n_(nt, "ShaderNodeMapRange"); nt.links.new(v, m.inputs[0])
    for i, x in enumerate((a, b, c, d)): m.inputs[i + 1].default_value = x
    return m.outputs[0]


def ruido(nt, esc, det=5, scale=(1, 1, 1)):
    tc = n_(nt, "ShaderNodeTexCoord"); mp = n_(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = scale; nt.links.new(tc.outputs["Object"], mp.inputs[0])
    z = n_(nt, "ShaderNodeTexNoise"); z.inputs["Scale"].default_value = esc; z.inputs["Detail"].default_value = det; nt.links.new(mp.outputs[0], z.inputs["Vector"]); return z.outputs[0]


def relieve(m, tex, escala, fuerza, dist):
    """Relieve con el mapa de altura de la foto."""
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new; tc = n_(nt, "ShaderNodeTexCoord"); mp = n_(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / escala,) * 3; L(tc.outputs["Object"], mp.inputs[0])
    t = n_(nt, "ShaderNodeTexImage", image=R._img(tex, "alto"), projection="BOX", projection_blend=.2); L(mp.outputs[0], t.inputs[0]); bp = n_(nt, "ShaderNodeBump"); bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = fuerza, dist
    L(t.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"]); return m


def sucio(m, a=.72, esc=.13):
    """Manchas grandes, para que ninguna superficie quede de un solo color."""
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; c = b.inputs["Base Color"].links[0].from_socket
    nt.links.new(mez(nt, "MULTIPLY", 1.0, c, rango(nt, ruido(nt, esc, 6), .33, .68, a, 1.12)), b.inputs["Base Color"]); return m


def revoque(c, base=0.0):
    """Pared pintada vieja: manchas, chorreado bajo las ventanas y pedazos caídos que muestran el ladrillo."""
    m = relieve(R.foto("rev" + c, "yellow_plaster", 9.0, c, .4, 1.0, 1.0, .9), "damaged_plaster", 13.0, .5, .1); sucio(m, .74); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    c0 = mez(nt, "MULTIPLY", 1.0, b.inputs["Base Color"].links[0].from_socket, rango(nt, ruido(nt, .5, 7, (1.1, 1.1, .16)), .36, .64, .86, 1.03))
    tc = n_(nt, "ShaderNodeTexCoord"); mp = n_(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / 13,) * 3; L(tc.outputs["Object"], mp.inputs[0]); t = n_(nt, "ShaderNodeTexImage", image=R._img("damaged_plaster", "diff"), projection="BOX", projection_blend=.2); L(mp.outputs[0], t.inputs[0])
    sp = n_(nt, "ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sp.inputs[0]); abajo = rango(nt, sp.outputs[2], base + .5, base + 7, .13, 0); s = n_(nt, "ShaderNodeMath", operation="ADD"); L(ruido(nt, .32, 9), s.inputs[0]); L(abajo, s.inputs[1])
    L(mez(nt, "MIX", rango(nt, s.outputs[0], .63, .66, 0, .85), c0, t.outputs[0]), b.inputs["Base Color"]); return m


def madera(c):
    return sucio(R.foto("mad" + c, "old_planks_02", 3.0, c, .6, 1.0, 1.0, .75), .7, .5)


def toldo_mat(c):
    m = R.foto("toldo" + c, "cotton_jersey", 3.0, "#f1e8d6", .4, 1.0, .5, .95); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; tc = n_(nt, "ShaderNodeTexCoord"); sp = n_(nt, "ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    q = n_(nt, "ShaderNodeMath", operation="PINGPONG"); q.inputs[1].default_value = .55; nt.links.new(sp.outputs[0], q.inputs[0]); nt.links.new(mez(nt, "MIX", rango(nt, q.outputs[0], .27, .28, 0, 1), b.inputs["Base Color"].links[0].from_socket, S.hexcol(c)), b.inputs["Base Color"]); return sucio(m, .8, .3)


class Costa:
    def __init__(self, seed=4):
        self.B, self.L, self.g = S.Batch("costa"), S.Batch("costa_lejos"), random.Random(seed)
        self.rev = {c: revoque(c) for c in COL}; self.pos = {c: madera(c) for c in POST}
        self.teja = sucio(relieve(R.foto("teja", "clay_roof_tiles_02", 7.0, "#a8705a", .5, 1.0, 1.1, .85), "clay_roof_tiles_02", 7.0, 1.0, .35), .62, .2)
        self.piedra = sucio(relieve(R.foto("murop", "rustic_stone_wall", 9.0, "#b8a58a", .5, 1.0, 1.1, .92), "rustic_stone_wall", 9.0, 1.0, .4), .7)
        self.borde = sucio(R.foto("borde", "concrete_floor_02", 6.0, "#cbb99d", .5, 1.0, .9, .85), .75, .4)
        self.hierro = S.mat("hierro", "#24221f", .5); self.vid = S.mat("costa_vid", "#1c2a33", .07, spec=.9); self.marco = R.foto("marcov", "old_planks_02", 3.0, "#e6dcc8", .4, 1.0, .5, .7); self.cort = R.foto("cort2", "cotton_jersey", 3.0, "#e9dfca", .6, 1.0, .5, 1)

    def cara(self, B, m, *caras):
        v, f = B.parts.setdefault(m, ([], []))
        for c in caras: o = len(v); v.extend(c); f.append(tuple(range(o, o + len(c))))

    def casa(self, x, y, z, w, d, h, c=None, yaw=0.0, cerca=False, toldo=None, puerta=None, balcon=()):
        """Frente hacia +y. cerca=True: con todos los detalles."""
        g = self.g; B = self.B if cerca else self.L; cs, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); T = lambda a, b, e: (x + a * cs - b * sn, y + a * sn + b * cs, z + e); f = d / 2
        rev = self.rev[c or g.choice(COL)]; pos = self.pos[g.choice(POST)]; bx = lambda p, s, m: B.box(T(*p), s, m, yaw)
        bx((0, 0, h / 2 - 3), (w, d, h + 6), rev); al, a = w * .0 + min(3.2, d * .22), .75                                  # techo a dos aguas con alero
        A = [T(-w / 2 - a, f + a, h - .3), T(w / 2 + a, f + a, h - .3), T(w / 2 + a, 0, h + al), T(-w / 2 - a, 0, h + al), T(w / 2 + a, -f - a, h - .3), T(-w / 2 - a, -f - a, h - .3)]
        self.cara(B, self.teja, (A[0], A[1], A[2], A[3]), (A[3], A[2], A[4], A[5])); self.cara(B, rev, (T(w / 2, f, h), T(w / 2, -f, h), T(w / 2, 0, h + al - .2)), (T(-w / 2, -f, h), T(-w / 2, f, h), T(-w / 2, 0, h + al - .2)))
        bx((0, f + .35, h - .45), (w + 1.3, .9, .3), self.borde)
        if cerca:
            for i in range(int((w + 1.4) / .62)): q = -w / 2 - .6 + i * .62; self._teja(T(q, f + a + .08, h - .27), T(q, f + a - 1.2, h - .27 + 1.2 * (al + .3) / (f + a)))
            bx((0, f + .06, .9), (w + .1, .2, 1.8), self.piedra)
            for k in (-1, 1): bx((k * (w / 2 - .25), f + .05, h / 2), (.55, .18, h), self.borde)
            bx((w / 2 - 1.0, f + .25, h / 2), (.22, .22, h), self.hierro)
        P = 6.4; n = max(1, int(w // 4.4)); pisos = max(1, int(h // P))
        for j in range(pisos):
            if j and cerca: bx((0, f + .07, j * P + .1), (w, .2, .28), self.borde)
            for i in range(n):
                a0 = (i + .5) * w / n - w / 2; zc = j * P + 3.5
                if j == 0 and puerta is not None and i == puerta: self.puerta(bx, a0, f, pos); continue
                if j == 0 and toldo: self.vidriera(B, bx, T, a0, f, w / n, toldo); continue
                self.ventana(bx, a0, f, zc, pos, cerca, (i, j) in balcon)

    def _teja(self, p, q):
        """Teja curva en el borde del techo."""
        m = self.teja; r = .27; s = []
        for k in range(5): a = math.pi * k / 4; s.append((math.cos(a) * r, math.sin(a) * r))
        for k in range(4): self.cara(self.B, m, tuple((c[0] + u[0], c[1], c[2] + u[1]) for c, u in ((p, s[k]), (q, s[k]), (q, s[k + 1]), (p, s[k + 1]))))

    def ventana(self, bx, a, f, z, pos, cerca, balcon):
        g = self.g; w, h = 1.7, 3.0 if not balcon else 4.2; z = z - .6 if balcon else z; ab = g.random() < .85
        bx((a, f + .02, z), (w, .06, h), self.vid)
        if not cerca:
            bx((a, f + .07, z), (.12, .06, h), self.marco); bx((a, f + .07, z + .35), (w, .06, .12), self.marco)
            for l in (-1, 1): bx((a + l * (w / 2 - .06), f + .07, z), (.14, .06, h), self.marco); bx((a, f + .07, z + l * (h / 2 - .06)), (w, .06, .14), self.marco)
            for l in (-1, 1): bx((a + l * (w / 2 + .45 if ab else w / 4), f + .1, z), (.85, .14, h + .1), pos)
            bx((a, f + .12, z - h / 2 - .1), (w + .4, .3, .18), self.borde); return
        for l in (-1, 0, 1): bx((a + l * (w / 2 - .06), f + .1, z), (.13, .1, h), self.marco)
        for q in (-.5, .1, .5): bx((a, f + .1, z + q * (h - .1)), (w, .1, .11), self.marco)
        for l in (-1, 1): bx((a + l * .58, f + .055, z), (.42, .03, h - .1), self.cort)
        for p, s in (((a, z + h / 2 + .2), (w + .7, .34)), ((a, z - h / 2 - .13), (w + .8, .24))): bx((p[0], f + .16, p[1]), (s[0], .36, s[1]), self.borde)
        for l in (-1, 1):                                                        # postigos con listones
            c = a + l * (w / 2 + .52); bx((c, f + .1, z), (.92, .08, h), pos)
            for e in (-.41, .41): bx((c + e, f + .17, z), (.1, .08, h), pos)
            for k in range(int(h / .22)): bx((c, f + .165, z - h / 2 + .12 + k * .22), (.76, .07, .13), pos)
        if balcon:
            bx((a, f + 1.0, z - h / 2 - .1), (4.4, 2.1, .3), self.borde)
            for k in range(17): bx((a - 2.1 + k * .2625, f + 1.95, z - h / 2 + 1.1), (.07, .07, 2.1), self.hierro)
            for k in range(7):
                for l in (-1, 1): bx((a + l * 2.1, f + .3 + k * .27, z - h / 2 + 1.1), (.07, .07, 2.1), self.hierro)
            bx((a, f + 1.95, z - h / 2 + 2.15), (4.35, .14, .12), self.hierro); self.flor(bx, a, f + 2.15, z - h / 2 + 1.5, 3.4)
        elif g.random() < .55: self.flor(bx, a, f + .55, z - h / 2 + .12, 1.8)

    def flor(self, bx, a, f, z, w):
        self._fl.append((a, f, z, w, bx)); bx((a, f, z), (w, .5, .45), self.maceta if hasattr(self, "maceta") else self.teja)

    def puerta(self, bx, a, f, pos):
        bx((a, f + .03, 2.7), (2.5, .1, 5.4), pos); bx((a, f + .1, 5.6), (3.5, .4, .5), self.borde); bx((a, f + .6, .2), (3.6, 1.4, .4), self.borde)
        for l in (-1, 1):
            bx((a + l * 1.5, f + .1, 2.7), (.5, .3, 5.4), self.borde)
            for q, h in ((1.4, 1.7), (3.8, 2.3)): bx((a + l * .6, f + .11, q), (.85, .08, h), pos)
        bx((a + .15, f + .2, 2.6), (.14, .16, .3), self.hierro)

    def vidriera(self, B, bx, T, a, f, w, c):
        bx((a, f + .03, 2.8), (w - .9, .08, 4.4), self.vid)
        for l in (-1, 0, 1): bx((a + l * (w / 2 - .5), f + .1, 2.8), (.2, .16, 4.4), self.marco)
        for q in (.75, 3.9, 5.0): bx((a, f + .1, q), (w - .8, .16, .2), self.marco)
        m = c if not isinstance(c, str) else toldo_mat(c); P = [T(a - w / 2, f + .1, 6.1), T(a + w / 2, f + .1, 6.1), T(a + w / 2, f + 2.9, 4.9), T(a - w / 2, f + 2.9, 4.9)]; self.cara(B, m, (P[3], P[2], P[1], P[0]))
        n = max(2, round(w / .55))
        for k in range(n): u = a - w / 2 + k * w / n; v = u + w / n; self.cara(B, m, (T(u, f + 2.9, 4.9), T(u, f + 2.9, 4.45), T(u + .14, f + 2.9, 4.28), T(v - .14, f + 2.9, 4.28), T(v, f + 2.9, 4.45), T(v, f + 2.9, 4.9)))

    def altura(self, x, y):
        """Forma del cerro: sube hacia el fondo."""
        t = np.clip((-y - self.y0) / 150.0, 0, 1); return self.z0 + 66 * t ** 1.05 * (.80 + .2 * np.cos((x + 25) / 70.0)) + 2.2 * np.sin(x / 13.0) * np.sin(y / 17.0) * np.minimum(1, t * 6)

    def cerro(self, y0=44.0, z0=0.0, filas=9, bosque=260):
        self.y0, self.z0 = y0, z0; g = self.g; nx, ny = 90, 60; X, Y = np.meshgrid(np.linspace(-260, 260, nx), np.linspace(-y0 + 2, -y0 - 210, ny)); Z = self.altura(X, Y) - .4; V = np.stack([X, Y, Z], -1).reshape(-1, 3); i = np.arange(nx * ny).reshape(ny, nx)
        F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); me = R._malla("cerro", V, F, np.zeros(len(V)), [sucio(R.foto("cerro", "leafy_grass", 14.0, "#5b5f36", .8, 1.0, 1.0, 1), .6, .06)]); bpy.context.scene.collection.objects.link(bpy.data.objects.new("cerro", me)); ocup = []
        for k in range(filas):                                                  # terrazas de casas
            y = -y0 - 4 - k * 9.5; x = -90 + g.uniform(0, 6)
            while x < 90:
                w = g.uniform(8, 14); p = 2 if k in (0, 1) else g.choice((2, 2, 3, 3)) if k < 6 else 2
                if g.random() < (.95 if k < 6 else .55): yy = y + g.uniform(-2, 2); self.casa(x + w / 2, yy, float(self.altura(x + w / 2, yy)), w, 8.5, p * 6.4 + g.uniform(.3, 1.6), yaw=g.uniform(-7, 7)); ocup.append((x + w / 2, yy))
                x += w + g.uniform(-.3, 2.8 if k < 5 else 8)
        for _ in range(bosque):
            x, y = g.uniform(-130, 130), -y0 - g.uniform(8, 165)
            if y > -y0 - filas * 9.5 - 4 and any(abs(x - a) < 7 and abs(y - b) < 6 for a, b in ocup): continue
            R._pon(R._arbol(g.randrange(3), True), x, y, g.uniform(.9, 1.5), g.uniform(0, 6)); bpy.context.scene.collection.objects[-1].location.z = float(self.altura(x, y)) - 2.5

    def fin(self):
        self.B.build(); self.L.build(); g = self.g
        for a, f, z, w, bx in self._fl:
            T = bx.__closure__; d = dict(zip(bx.__code__.co_freevars, (c.cell_contents for c in T))); k = -w / 2 + .3
            while k < w / 2: R.real(g.choice(("shrub_03_0", "shrub_03_1", "flower_gazania_1", "shrub_04_0")), *d["T"](a + k, f, z + .15), g.uniform(0, 360), g.uniform(.9, 1.3)); k += .45

    _fl = []


def suelo(tex, esc, tinte, x0, y0, x1, y1, z=0.0, fuerza=1.0, dist=.3, rough=.8):
    m = sucio(relieve(R.foto("suelo_" + tex, tex, esc, tinte, .4, 1.0, 1.15, rough), tex, esc, fuerza, dist), .68, .16); return S.plane("suelo_" + tex, x0, y0, x1, y1, z, m)


def agua(x0, y0, x1, y1, z, orilla):
    """Agua con olitas que se mueven, reflejo del cielo y espuma en la orilla."""
    m = bpy.data.materials.new("agua_costa"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new; b.inputs["Roughness"].default_value = .05; b.inputs["Specular IOR Level"].default_value = .8; b.inputs["IOR"].default_value = 1.4
    tc = n_(nt, "ShaderNodeTexCoord"); sp = n_(nt, "ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sp.inputs[0]); hs = []
    for esc, sc, v in ((.55, (1, 1.9, 1), .018), (2.1, (1, 1.6, 1), .035)):
        mp = n_(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = sc; L(tc.outputs["Object"], mp.inputs[0]); z_ = n_(nt, "ShaderNodeTexNoise", noise_dimensions="4D"); z_.inputs["Scale"].default_value = esc; z_.inputs["Detail"].default_value = 3; L(mp.outputs[0], z_.inputs["Vector"])
        d = z_.inputs["W"].driver_add("default_value").driver; d.expression = f"frame*{v}"; hs.append(z_.outputs[0])
    b1, b2 = n_(nt, "ShaderNodeBump"), n_(nt, "ShaderNodeBump")
    for q, h, f, k in ((b1, hs[0], .35, .3), (b2, hs[1], .25, .07)): q.inputs["Strength"].default_value, q.inputs["Distance"].default_value = f, k; L(h, q.inputs["Height"])
    L(b1.outputs[0], b2.inputs["Normal"]); L(b2.outputs[0], b.inputs["Normal"])
    s = n_(nt, "ShaderNodeMath", operation="ADD"); L(sp.outputs[1], s.inputs[0]); w = n_(nt, "ShaderNodeMath", operation="MULTIPLY"); L(ruido(nt, .22, 6), w.inputs[0]); w.inputs[1].default_value = 7; L(w.outputs[0], s.inputs[1]); o = orilla + 3.5
    col = mez(nt, "MIX", rango(nt, s.outputs[0], o, o + 22, 0, 1), S.hexcol("#4f5a48"), S.hexcol("#0d3b56")); esp = n_(nt, "ShaderNodeMath", operation="MULTIPLY"); L(rango(nt, s.outputs[0], o - .2, o + 4.5, 1, 0), esp.inputs[0]); L(rango(nt, ruido(nt, 1.7, 9), .40, .52, 0, 1), esp.inputs[1])
    L(mez(nt, "MIX", esp.outputs[0], col, (.9, .9, .87, 1)), b.inputs["Base Color"]); L(rango(nt, esp.outputs[0], 0, .5, .05, .8), b.inputs["Roughness"])
    L(rango(nt, s.outputs[0], o - 1.2, o + 5, 0, .93), b.inputs["Alpha"]); m.surface_render_method = "DITHERED"; return S.plane("agua", x0, y0, x1, y1, z, m)
