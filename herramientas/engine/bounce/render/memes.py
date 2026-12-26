"""Vecinos meme del Short de Año Nuevo: diseños propios hechos con piezas (frente = +y, base z = 0, 1 unidad = 1 stud).

    root = memes.build("glorp")
"""
import math
import os

import bpy

import proplib

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts", "Montserrat-900.ttf")
BLK, WHT = "#111111", "#ffffff"


def ell(k, r, loc, color, rot=(0, 0, 0), rough=0.55, emit=0.0):
    o = k.sphere(1.0, loc, color, scale=r, rough=rough, emit=emit)
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    return o


def tube(k, pts, r, color, radii=None, rough=0.5, emit=0.0, flat=False):
    cu = bpy.data.curves.new(k.name + "_tube", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", r, 5, True
    sp = cu.splines.new("POLY" if flat else "NURBS")
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
        sp.points[i].radius = radii[i] if radii else 1.0
    if not flat:
        sp.use_endpoint_u, sp.order_u = True, 3
    cu.materials.append(proplib._m(color, rough, emit))
    o = bpy.data.objects.new(k.name + "_part", cu)
    bpy.context.scene.collection.objects.link(o)
    o.parent = k.root
    return o


def text(k, s, size, loc, color, rot=(90, 0, 180), emit=0.0):
    cu = bpy.data.curves.new(k.name + "_txt", "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = s, size, 0.02, "CENTER", "CENTER"
    cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.materials.append(proplib._m(color, 0.5, emit))
    o = bpy.data.objects.new(k.name + "_part", cu)
    bpy.context.scene.collection.objects.link(o)
    o.parent, o.location = k.root, loc
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    return o


def eye(k, x, y, z, r=0.3, iris=None, look=(0, 0), white=WHT, tall=1.15):
    ell(k, (r, r * .5, r * tall), (x, y, z), white, rough=.2)
    if iris:
        ell(k, (r * .72, r * .4, r * .76), (x + look[0], y + r * .2, z + look[1]), iris, rough=.2)
    ell(k, (r * .42, r * .35, r * .48), (x + look[0], y + r * .38, z + look[1]), BLK, rough=.15)
    ell(k, (r * .14, r * .1, r * .14), (x + look[0] + r * .16, y + r * .7, z + look[1] + r * .2), WHT, emit=1.0)


def arc(cx, y, cz, rx, rz, a0, a1, n=9):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / (n - 1))), y,
             cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / (n - 1)))) for i in range(n)]


def hand(k, loc, color, r=.3, s=1):
    x, y, z = loc
    ell(k, (r, r * .7, r), loc, color)
    for j in range(4):
        ell(k, (r * .26, r * .3, r * .62), (x + (j - 1.5) * r * .46, y + .04, z + r * 1.05), color)
    ell(k, (r * .28, r * .3, r * .55), (x + s * r * 1.05, y + .05, z + r * .15), color, rot=(0, s * 50, 0))


def kid(k, shirt, pants, skin="#f2c9a1", arms=((0, 0), (0, 0)), sx=1.0, face="smile"):
    """Cuerpo cuadrado de Roblox. arms = (adelante, afuera) en grados por brazo (izq en +x, der en -x)."""
    for s in (-1, 1):
        k.box((.96 * sx, .96, 1.9), (s * .5 * sx, 0, 1.0), pants, bevel=.07)
        k.box((.98 * sx, 1.04, .3), (s * .5 * sx, .03, .15), WHT, bevel=.07)
    k.box((2 * sx, 1, 2), (0, 0, 2.98), shirt, bevel=.08)
    for (fw, out), s in zip(arms, (1, -1)):
        a, b = math.radians(fw), math.radians(out)
        d = (s * math.sin(b) * math.cos(a), math.sin(a), -math.cos(a) * math.cos(b))
        p = (s * 1.5 * sx, 0, 3.75)
        k.box((.94 * sx, .94, 1.45), tuple(p[i] + d[i] * .5 for i in range(3)), shirt, rot=(fw, -s * out, 0), bevel=.07)
        k.box((.9 * sx, .9, .6), tuple(p[i] + d[i] * 1.45 for i in range(3)), skin, rot=(fw, -s * out, 0), bevel=.09)
    h = k.cyl(.62, 1.2, (0, 0, 4.6), skin, bevel=.16)
    h.scale = (sx, 1, 1)
    y = .6
    if face:
        for s in (-1, 1):
            ell(k, (.09 * max(sx, .6), .05, .15), (s * .22 * sx, y - .02, 4.72), BLK)
        tube(k, arc(0, y + .01, 4.52, .26 * sx, .2, 200, 340), .035, BLK)


def esqueleto(k):
    B, D = "#f1ead6", "#1b1a1f"
    for s in (-1, 1):
        k.cyl(.13, 1.0, (s * .42, 0, .72), B); k.ball(.2, (s * .42, 0, 1.25), B)
        k.cyl(.15, .8, (s * .38, 0, 1.68), B); ell(k, (.24, .45, .14), (s * .42, .16, .14), B)
    ell(k, (.62, .32, .3), (0, 0, 2.1), B)
    k.cyl(.13, 1.6, (0, -.08, 2.9), "#d8cfb5")
    for i, w in enumerate((.6, .72, .76, .68)):
        o = k.torus(w, .085, (0, .05, 2.62 + i * .28), B); o.scale = (1, .62, 1)
    tube(k, [(-1, 0, 3.72), (0, .1, 3.8), (1, 0, 3.72)], .12, B)
    # brazos: espada en alto y escudo adelante
    tube(k, [(-1, 0, 3.72), (-1.65, .3, 3.5), (-1.5, .9, 4.35)], .12, B, flat=True); k.ball(.2, (-1.65, .3, 3.5), B)
    hand(k, (-1.5, .95, 4.4), B, .2, 1)
    k.cyl(.1, .8, (-1.5, 1.12, 4.45), "#6b4423", rot=(0, -20, 0)); k.box((.8, .2, .15), (-1.64, 1.12, 4.86), "#c9a227", rot=(0, -20, 0))
    k.box((.32, .08, 2.0), (-2.0, 1.12, 5.85), "#cfd8e3", rot=(0, -20, 0), rough=.2, bevel=.03)
    tube(k, [(1, 0, 3.72), (1.5, .4, 3.0), (.9, 1.2, 2.9)], .12, B, flat=True); k.ball(.2, (1.5, .4, 3.0), B)
    k.cyl(1.05, .16, (.75, 1.4, 2.75), "#8a5a2b", rot=(90, 0, 0), sides=40)
    k.torus(1.05, .11, (.75, 1.44, 2.75), "#9aa5b1", rot=(90, 0, 0), seg=40)
    ell(k, (.32, .2, .32), (.75, 1.5, 2.75), "#c9d3de", rough=.25)
    for a in range(0, 360, 45):
        k.ball(.08, (.75 + .8 * math.cos(math.radians(a)), 1.5, 2.75 + .8 * math.sin(math.radians(a))), "#c9d3de", rough=.25)
    # calavera gritando
    ell(k, (.82, .8, .72), (0, .05, 4.95), B)
    k.box((.95, .7, .5), (0, .35, 4.5), B, bevel=.14)
    ell(k, (.42, .3, .36), (0, .56, 4.12), D)
    k.box((.95, .62, .24), (0, .42, 3.86), B, rot=(12, 0, 0), bevel=.08)
    for s in (-1, 1):
        ell(k, (.27, .16, .29), (s * .33, .7, 4.98), D); k.ball(.08, (s * .33, .86, 4.98), "#ff5a36", emit=5)
        k.box((.55, .14, .13), (s * .36, .78, 5.33), B, rot=(0, s * 22, 0), bevel=.05)
    ell(k, (.09, .1, .13), (0, .76, 4.68), D)
    for i in range(5):
        k.box((.13, .09, .17), ((i - 2) * .17, .7, 4.28), WHT, bevel=.03); k.box((.13, .09, .14), ((i - 2) * .17, .74, 4.0), WHT, bevel=.03)


def punch(k):
    F, S, O = "#8a6f5a", "#f3c7b0", "#d2691e"
    ell(k, (.95, .85, 1.1), (0, 0, 1.15), F)
    for s in (-1, 1):
        ell(k, (.4, .75, .36), (s * .72, .65, .4), F); ell(k, (.26, .42, .2), (s * .8, 1.3, .22), S)
        ell(k, (.42, .16, .46), (s * 1.15, -.05, 2.95), S); ell(k, (.24, .1, .28), (s * 1.17, .1, 2.95), "#e79f8a")
    ell(k, (1.1, .98, 1.0), (0, 0, 2.85), F)
    ell(k, (.8, .35, .5), (0, .75, 2.95), S); ell(k, (.55, .4, .36), (0, .85, 2.55), S)
    for s in (-1, 1):
        ell(k, (.24, .14, .28), (s * .34, 1.06, 2.98), "#3a2015", rough=.1); k.ball(.07, (s * .34 + .07, 1.19, 3.09), WHT, emit=1)
        tube(k, [(s * .14, 1.12, 3.4), (s * .36, 1.05, 3.42), (s * .56, .95, 3.3)], .04, "#5b4334"); k.ball(.035, (s * .07, 1.27, 2.68), "#7a4a3a")
    tube(k, arc(0, 1.24, 2.4, .16, .09, 160, 20), .03, "#7a4a3a")
    for i in range(5):
        ell(k, (.09, .1, .3), ((i - 2) * .14, .1, 3.86), F, rot=(0, (i - 2) * 14, 0))
    # peluche
    ell(k, (.55, .42, .62), (0, 1.15, 1.12), O); ell(k, (.5, .42, .46), (0, 1.3, 1.88), O)
    ell(k, (.34, .16, .27), (0, 1.66, 1.84), "#f6d3a8")
    for s in (-1, 1):
        k.ball(.06, (s * .14, 1.82, 1.94), BLK, rough=.1)
        tube(k, [(s * .45, 1.2, 1.4), (s * .8, 1.45, 1.1), (s * .75, 1.6, .7)], .16, O); tube(k, [(s * .3, 1.3, .7), (s * .45, 1.8, .45)], .18, O, flat=True)
        tube(k, [(s * .85, .1, 1.95), (s * 1.15, .9, 1.5), (s * .32, 1.62, 1.2 + s * .1)], .22, F); ell(k, (.24, .16, .2), (s * .24, 1.66, 1.2 + s * .1), S)
    tube(k, arc(0, 1.8, 1.8, .12, .07, 200, 340), .022, "#7a3b10")


def estres(k):
    for s in (-1, 1):
        k.cyl(.17, .8, (s * .7, 0, .5), "#374151"); ell(k, (.35, .5, .2), (s * .7, .16, .18), "#ef4444")
        tube(k, [(s * 1.7, 0, 2.3), (s * 2.25, .2, 2.7), (s * 2.0, .3, 3.5)], .13, "#374151"); hand(k, (s * 2.0, .35, 3.5), WHT, .27, -s)
    k.box((3.4, .8, 2.9), (0, 0, 2.3), "#f8fafc", bevel=.3)
    cols = ("#22c55e", "#84cc16", "#facc15", "#fb923c", "#ef4444", "#b91c1c")
    for i, c in enumerate(cols):
        tube(k, arc(0, .46, 2.45, 1.2, 1.0, i * 30 + 1, i * 30 + 29, 5), .17, c, emit=.4, flat=True)
    tube(k, [(0, .56, 2.45), (-1.02, .56, 2.72)], .075, BLK, flat=True); k.ball(.17, (0, .55, 2.45), BLK)
    for s in (-1, 1):
        eye(k, s * .42, .48, 2.05, .27, look=(0, 0)); k.box((.55, .08, .1), (s * .45, .56, 2.4), BLK, rot=(0, s * -20, 0))
    tube(k, [(-.5 + i * .125, .5, 1.5 + (.1 if i % 2 else -.06)) for i in range(9)], .05, BLK, flat=True)
    text(k, "ESTRÉS", .42, (0, .42, 1.13), "#ef4444")
    for (x, z, h) in ((-1.5, 3.2, 0), (1.45, 3.3, 0)):
        tube(k, [(x, .42, z + .4), (x * .85, .43, z + .1), (x * 1.0, .43, z - .15), (x * .8, .43, z - .45)], .035, "#475569", flat=True)
    for i, (x, r) in enumerate(((-1.1, .36), (0, .5), (1.05, .38), (-.5, .3), (.55, .3))):
        ell(k, (r, r, r), (x, 0, 3.95 + r * .6), "#fb923c" if i % 2 else "#ef4444", emit=1.2)
        ell(k, (r * .8, r * .8, r * .8), (x * 1.15, -.15, 4.55 + r), "#d1d5db")


def saxofon(k):
    G, D = "#f2b01e", "#b97a0a"
    pts = [(-1.0, 0, 5.0), (-.75, 0, 5.15), (-.55, 0, 4.7), (-.55, 0, 3.4), (-.5, 0, 1.6), (.1, 0, .72), (.95, 0, 1.2), (1.2, 0, 2.3), (1.45, .15, 3.1)]
    tube(k, pts, .52, G, radii=[.22, .26, .4, .62, .9, 1.05, 1.05, 1.15, 1.7], rough=.22)
    k.cyl(.85, .55, (1.55, .2, 3.35), G, rot=(-8, 14, 0), r2=1.25, rough=.22); k.cyl(1.08, .06, (1.62, .23, 3.64), "#4a2f05", rot=(-8, 14, 0))
    k.torus(1.2, .09, (1.62, .24, 3.62), G, rot=(-8, 14, 0), seg=36, rough=.2)
    k.box((.5, .22, .2), (-1.25, 0, 5.0), BLK, rot=(0, -20, 0))
    for z in (4.2, 3.8, 3.4):
        k.cyl(.17, .14, (-.5, .38, z), D, rot=(90, 0, 0), rough=.2)
    for s in (-1, 1):
        eye(k, -.45 + s * .3, .52, 2.72, .29); k.box((.5, .1, .1), (-.45 + s * .3, .62, 3.12), BLK, rot=(0, -s * 14, 0))
    ell(k, (.34, .12, .3), (-.4, .5, 2.0), "#7f1d1d"); ell(k, (.2, .1, .13), (-.4, .58, 1.86), "#f472b6")
    for s in (-1, 1):
        k.cyl(.13, .5, (s * .4, 0, .2), D); ell(k, (.32, .46, .17), (s * .4, .15, .16), "#1f2937")
    tube(k, [(-1.0, 0, 2.6), (-1.8, .2, 2.4), (-1.9, .4, 3.2)], .12, D); hand(k, (-1.9, .42, 3.25), WHT, .25, 1)
    for x, z, sc in ((1.3, 4.6, .8), (2.3, 5.0, 1.0), (.55, 5.4, 1.15)):
        ell(k, (.2 * sc, .1, .15 * sc), (x, .3, z), "#7c3aed", emit=.5); k.box((.06, .06, .75 * sc), (x - .17 * sc, .3, z + .36 * sc), "#7c3aed", emit=.5, bevel=.01)
        k.box((.32 * sc, .06, .12 * sc), (x - .3 * sc, .3, z + .68 * sc), "#7c3aed", rot=(0, -25, 0), emit=.5, bevel=.01)


def _gato(k, coat, belly, z=3.6, body=True, r=1.0):
    """Gato parado: cuerpo, patas de atrás, orejas y cabeza (sin ojos ni brazos)."""
    if body:
        ell(k, (.95, .75, 1.35), (0, 0, 1.55), coat); ell(k, (.62, .4, .95), (0, .45, 1.55), belly)
        for s in (-1, 1):
            ell(k, (.42, .5, .5), (s * .55, .1, .5), coat); ell(k, (.36, .6, .2), (s * .58, .4, .2), coat)
        tube(k, [(.5, -.6, .6), (1.6, -.8, .7), (1.75, -.7, 1.9), (1.45, -.7, 2.4)], .17, coat)
    ell(k, (1.12 * r, .92 * r, .95 * r), (0, .1, z), coat)
    for s in (-1, 1):
        k.cyl(.46 * r, .95 * r, (s * .68 * r, .05, z + .98 * r), coat, rot=(0, s * 17, 45 * 0), r2=.05, sides=4, bevel=.04)
        k.cyl(.27 * r, .62 * r, (s * .67 * r, .24, z + .95 * r), "#e8a0a8", rot=(-8, s * 17, 0), r2=.03, sides=4, bevel=.02)


def folk(k):
    C, W = "#8f98a3", "#eef1f4"
    _gato(k, C, W)
    ell(k, (.55, .42, .42), (0, .85, 3.25), W); ell(k, (.2, .1, .42), (0, .96, 3.75), W)
    ell(k, (.13, .08, .09), (0, 1.27, 3.42), "#d98c93")
    for s in (-1, 1):
        eye(k, s * .45, .86, 3.8, .3, look=(0, 0), white="#facc15")
        k.box((.62, .14, .14), (s * .47, 1.0, 4.2), "#16181d", rot=(0, -s * 10, 0), bevel=.05)
        for j in range(3):
            tube(k, [(s * .35, 1.15, 3.25 - j * .08), (s * 1.35, 1.0, 3.42 - j * .2)], .014, W, flat=True)
        tube(k, [(s * .7, .1, 2.35), (s * 1.3, .3, 1.7), (s * .95, .75, 1.35)], .24, C); ell(k, (.28, .28, .24), (s * .95, .8, 1.32), W); ell(k, (.34, .34, .34), (s * .72, .1, 2.3), C)
    tube(k, [(-.24, 1.2, 3.08), (0, 1.26, 3.2), (.24, 1.2, 3.08)], .03, "#3b3f46")
    # corte de pelo nuevo
    ell(k, (1.04, .86, .5), (0, .02, 4.34), "#16181d")
    for i in range(9):
        a = math.radians(200 + i * 17.5)
        ell(k, (.2, .15, .27), (.98 * math.cos(a), .06 - .82 * math.sin(a), 4.3), "#16181d")
    for x, y in ((0, 0), (.35, .1), (-.35, .1), (.15, -.25), (-.15, .35)):
        ell(k, (.28, .28, .25), (x, y, 4.75), "#16181d")
    k.torus(.72, .06, (0, .1, 2.72), "#fbbf24", rot=(18, 0, 0), rough=.2); k.cyl(.24, .08, (0, .88, 2.38), "#fbbf24", rot=(90, 0, 0), rough=.2)


def glorp(k):
    G, D = "#4fbf3a", "#2f8a28"
    ell(k, (1.75, .95, 1.25), (0, -.2, 2.3), D); ell(k, (.95, .75, .9), (0, 0, 3.2), G)       # hombros y cuello
    ell(k, (1.12, .98, 1.2), (0, .1, 4.25), G, rough=.3); ell(k, (.7, .5, .45), (0, .8, 3.75), "#66d84d", rough=.3)
    for s in (-1, 1):
        k.cyl(.36, .7, (s * .75, 0, 5.3), G, rot=(0, s * 14, 0), r2=.06, sides=4, bevel=.05)
        ell(k, (.36, .16, .2), (s * .45, .96, 4.42), "#0b1f0a", rot=(0, -s * 16, 0), rough=.08)
        k.ball(.05, (s * .45 + .1, 1.11, 4.48), WHT, emit=2)
        k.box((.75, .2, .17), (s * .46, 1.02, 4.66), "#1f5c1a", rot=(0, -s * 24, 0), bevel=.07)
    ell(k, (.12, .08, .08), (0, 1.29, 3.98), "#1f5c1a")
    ell(k, (.36, .16, .2), (0, 1.18, 3.55), "#0b1f0a")
    for s in (-1, 1):
        k.cyl(.07, .2, (s * .2, 1.3, 3.65), WHT, r2=.01, rot=(180, 0, 0), sides=8)
    # banda y sombrero de alcalde
    tube(k, [(1.25, .3, 3.05), (.4, .82, 2.55), (-.5, .82, 1.9)], .17, "#dc2626"); k.cyl(.27, .1, (-.1, 1.0, 2.2), "#fbbf24", rot=(90, 0, 0), rough=.2)
    k.cyl(.8, .1, (0, .05, 5.38), "#1f2937"); k.cyl(.52, .8, (0, .05, 5.8), "#1f2937", r2=.58); k.cyl(.545, .18, (0, .05, 5.55), "#dc2626")
    # mesa y golpe
    k.box((4.6, 2.0, .24), (0, 1.75, 1.5), "#9a5b2c", bevel=.07)
    for x in (-2, 2):
        for y in (1.0, 2.5):
            k.box((.26, .26, 1.4), (x, y, .7), "#7a4520")
    tube(k, [(1.45, -.1, 2.7), (2.05, .6, 2.6), (1.35, 1.75, 1.9)], .34, G); ell(k, (.46, .46, .36), (1.3, 1.85, 1.93), "#66d84d")
    tube(k, [(-1.45, -.1, 2.7), (-2.2, .5, 3.4), (-1.9, .9, 4.4)], .34, G); ell(k, (.46, .44, .46), (-1.88, .95, 4.6), "#66d84d")
    for j in range(3):
        k.box((.05, .3, .3), (-2.13 + j * .22, 1.3, 4.62), D, bevel=.02)
    for a in (-10, 25, 60, 120, 155, 190):
        r = math.radians(a)
        k.box((.5, .06, .13), (1.3 + .95 * math.cos(r), 2.1, 2.1 + .75 * math.sin(r)), "#fde047", rot=(0, -a, 0), emit=2.5, bevel=.02)
    tube(k, [(1.3, 1.85, 1.63), (1.0, 2.2, 1.64), (1.35, 2.45, 1.64), (1.1, 2.76, 1.64), (1.2, 2.77, 1.4)], .035, "#3b1f0c", flat=True)


def jimothy(k):
    C, L, D = "#8b8f98", "#e8eaee", "#2b2d33"
    ell(k, (1.75, 1.55, 1.5), (0, 0, 1.75), C); ell(k, (1.2, .7, 1.05), (0, .98, 1.45), "#c6c9cf")
    for s in (-1, 1):
        ell(k, (.34, .5, .24), (s * .72, .95, .24), D); ell(k, (.27, .27, .42), (s * 1.45, .95, 1.45), D, rot=(25, s * 30, 0))
        ell(k, (.36, .2, .38), (s * .82, .55, 3.72), D); ell(k, (.2, .12, .22), (s * .82, .7, 3.7), L)
    ell(k, (1.12, .9, .85), (0, .65, 2.95), C)
    ell(k, (.95, .4, .2), (0, 1.22, 3.25), L); ell(k, (.95, .4, .27), (0, 1.27, 2.92), D)
    ell(k, (.5, .5, .34), (0, 1.35, 2.62), L); ell(k, (.17, .13, .13), (0, 1.86, 2.72), BLK, rough=.1)
    for s in (-1, 1):
        ell(k, (.21, .12, .22), (s * .4, 1.6, 2.98), "#1a0f0a", rough=.05); k.ball(.065, (s * .4 + .06, 1.71, 3.05), WHT, emit=1.5)
    tube(k, arc(0, 1.8, 2.52, .16, .1, 200, 340), .028, BLK)
    for i in range(6):
        a = math.radians(-20 + i * 26)
        ell(k, (.42, .36, .36), (1.6 + .75 * math.cos(a), -.7, 1.0 + 1.3 * math.sin(a) + .3), D if i % 2 else C)


def bebe(k):
    S = "#f6cfab"
    ell(k, (.95, .75, .9), (0, 0, 1.25), S); ell(k, (1.0, .8, .52), (0, 0, .72), WHT)
    k.box((.36, .1, .22), (0, .8, .85), "#93c5fd", bevel=.05)
    for s in (-1, 1):
        ell(k, (.36, .68, .34), (s * .68, .75, .4), S); ell(k, (.27, .22, .34), (s * .75, 1.4, .46), S)
        ell(k, (.24, .18, .27), (s * 1.27, 0, 2.9), S); ell(k, (.22, .1, .16), (s * .78, .98, 2.6), "#f5a3a3")
        eye(k, s * .45, 1.0, 3.0, .33, iris="#3b82f6"); k.torus(.43, .055, (s * .47, 1.17, 3.0), BLK, rot=(90, 0, 0), rough=.2)
        tube(k, [(s * .22, 1.08, 3.52), (s * .45, 1.05, 3.6), (s * .68, .95, 3.52)], .04, "#a0673a")
    k.box((.12, .07, .07), (0, 1.2, 3.03), BLK)
    ell(k, (1.28, 1.12, 1.15), (0, 0, 2.95), S)
    ell(k, (.24, .12, .14), (0, 1.12, 2.4), "#b91c1c"); k.box((.12, .08, .1), (0, 1.21, 2.49), WHT, bevel=.03)
    tube(k, [(0, .1, 4.05), (.1, .25, 4.5), (-.25, .3, 4.6), (-.22, .3, 4.3)], .06, "#a0673a")
    tube(k, [(.8, .1, 1.75), (1.4, .4, 1.9), (1.55, .6, 2.5)], .21, S); hand(k, (1.57, .62, 2.6), S, .23, -1)
    tube(k, [(-.8, .1, 1.7), (-1.25, .7, 1.4), (-.75, 1.15, 1.5)], .21, S)
    k.box((.9, .1, 1.45), (-.75, 1.35, 1.75), BLK, bevel=.08); k.box((.8, .03, 1.3), (-.75, 1.41, 1.76), "#dbeafe", emit=.5, bevel=.01)
    for j, t in enumerate(("HOLA,", "ACABO", "DE", "NACER")):
        text(k, t, .2, (-.75, 1.44, 2.18 - j * .27), "#1d4ed8", rot=(90, 0, 180))


def chile(k):
    kid(k, "#dc2626", "#1d4ed8", sx=.3, arms=((0, 6), (0, 6)))
    for c in list(k.root.children):                          # todo flaquito y altísimo
        c.location.z *= 1.18; c.scale.z *= 1.18
    k.box((.62, 1.06, .24), (0, 0, 3.05), WHT, bevel=.03)
    k.cyl(.62, .32, (0, 0, 6.15), "#1d4ed8").scale = (.34, 1.03, 1); ell(k, (.2, .62, .28), (0, 0, 6.3), "#1d4ed8"); k.ball(.13, (0, 0, 6.65), WHT)
    # poste que casi lo tapa, perro y auto también finitos
    k.cyl(.11, 6.6, (-.95, -.3, 3.3), "#475569"); k.cyl(.3, .3, (-.95, -.3, .15), "#334155")
    k.box((.7, .4, .22), (-1.15, .0, 6.65), "#334155"); ell(k, (.25, .22, .1), (-1.25, .05, 6.52), "#fef3c7", emit=6)
    k.box((.55, 1.8, 1.0), (1.5, 0, .85), "#facc15", bevel=.12); k.box((.5, 1.1, .85), (1.5, -.2, 1.6), "#facc15", bevel=.12)
    k.box((.38, .06, .55), (1.5, .37, 1.66), "#bfe3ff", bevel=.02)
    for s in (-1, 1):
        k.ball(.09, (1.5 + s * .16, .92, .95), "#fff7d6", emit=3)
        for y in (-.55, .55):
            k.cyl(.33, .14, (1.5 + s * .25, y, .33), BLK, rot=(0, 90, 0))


def aplauso(k):
    C = "#1b1b20"
    _gato(k, C, "#2a2a31")
    for s in (-1, 1):
        eye(k, s * .45, .86, 3.86, .3, iris="#a16207", white="#fbbf24")
        ell(k, (.36, .16, .13), (s * .46, .98, 4.13), "#2c2c34", rot=(0, -s * 10, 0))
        for j in range(3):
            tube(k, [(s * .5, 1.05, 3.4 - j * .1), (s * 1.5, 1.0, 3.58 - j * .2)], .014, "#d1d5db", flat=True)
    ell(k, (.62, .4, .38), (0, .82, 3.3), "#26262c"); ell(k, (.12, .08, .08), (0, 1.22, 3.52), "#6b4a4a")
    # sonrisa humana
    pts = arc(0, 1.2, 3.4, .5, .3, 200, 340)
    ell(k, (.52, .12, .24), (0, 1.12, 3.24), "#5b1420")
    for i in range(7):
        x = (i - 3) * .125
        k.box((.115, .1, .17), (x, 1.24 - abs(x) * .22, 3.19 + x * x * .75), "#fffdf5", bevel=.03, rough=.2)
    # manos humanas aplaudiendo
    for s in (-1, 1):
        tube(k, [(s * .8, .1, 2.35), (s * 1.45, .55, 1.75), (s * .36, 1.35, 1.95)], .22, C)
        ell(k, (.13, .3, .3), (s * .19, 1.45, 2.0), "#6d6d7c", rot=(0, s * 14, 0))
        for j in range(4):
            ell(k, (.08, .085, .27), (s * (.25 + .02 * j), 1.28 + j * .14, 2.42), "#6d6d7c", rot=(0, s * 16, 0))
        ell(k, (.08, .22, .09), (s * .24, 1.75, 2.08), "#6d6d7c")
        for a in (35, 60, 85):
            r = math.radians(a)
            k.box((.36, .05, .07), (s * (.75 + .55 * math.cos(r)), 1.5, 2.25 + .55 * math.sin(r)), "#fde047", rot=(0, -s * a, 0), emit=2.5, bevel=.01)


def huss(k):
    B = "#1e40af"
    kid(k, B, "#1e3a8a", arms=((25, 14), (0, 8)), face=None)
    k.cyl(.66, .5, (0, 0, 5.12), "#f97316"); ell(k, (.66, .66, .3), (0, 0, 5.34), "#f97316"); k.torus(.66, .09, (0, 0, 4.95), WHT)
    for s in (-1, 1):
        ell(k, (.09, .05, .15), (s * .22, .6, 4.68), BLK); k.box((.3, .06, .07), (s * .24, .62, 4.88 - .02), BLK, rot=(0, s * 14, 0))
        tube(k, [(s * .2, .5, 3.95), (s * .24, .56, 3.4)], .05, "#facc15", flat=True)
    ell(k, (.17, .07, .13), (0, .6, 4.36), "#7f1d1d")
    ell(k, (.1, .06, .16), (-.48, .45, 4.75), "#7dd3fc", rough=.1)
    text(k, "HUSS", .55, (0, .53, 3.05), "#facc15")
    k.sphere(.62, (2.1, 1.5, 1.2), "#e8771a", rough=.7)
    for r in ((90, 0, 0), (0, 0, 0), (0, 90, 0)):
        k.torus(.615, .028, (2.1, 1.5, 1.2), BLK, rot=r, seg=36, ring=6)
    for j, (x, z) in enumerate(((-1.35, 5.0), (-1.75, 5.35))):
        ell(k, (.24 - j * .05, .14, .18), (x, .5, z), "#e5e7eb")


def patryk(k):
    H, L = "#9c7350", "#e9d5b7"
    ell(k, (1.05, 1.0, 1.5), (.95, 0, 1.5), H); ell(k, (.68, .45, 1.1), (.95, .7, 1.35), L)
    ell(k, (.82, .88, .85), (.95, .35, 3.45), H); ell(k, (.5, .5, .42), (.95, .95, 3.18), L)
    ell(k, (.13, .09, .09), (.95, 1.44, 3.38), "#6b3f3a")
    for s in (-1, 1):
        ell(k, (.27, .16, 1.15), (.95 + s * .4, 0, 5.05), H, rot=(-8, s * 11, 0)); ell(k, (.15, .1, .92), (.95 + s * .4, .12, 5.05), "#d9a08c", rot=(-8, s * 11, 0))
        eye(k, .95 + s * .5, .92, 3.62, .3, iris="#7a4a12", white="#f8e7c0")
        ell(k, (.24, .24, .85), (.95 + s * .42, .85, 1.0), H); ell(k, (.27, .5, .2), (.95 + s * .5, 1.05, .2), H)
        ell(k, (.5, .8, .5), (.95 + s * .85, .2, .6), H)
    k.box((.22, .06, .22), (.95, 1.38, 3.02), WHT, bevel=.03)
    # el nene con el repollo
    n = proplib.Kit("nene")
    kid(n, "#22a06b", "#334155", arms=((0, 8), (62, -14)))
    n.box((1.3, 1.25, .34), (0, -.02, 5.2), "#6b4226", bevel=.12); n.box((1.1, .2, .22), (0, .6, 5.12), "#6b4226", bevel=.07)
    n.root.scale = (.78,) * 3; n.root.parent = k.root; n.root.location = (-1.5, .1, 0)
    c = (-.35, 1.75, 2.75)
    ell(k, (.42, .42, .4), c, "#a3e06a")
    for i in range(7):
        a = i * 51
        ell(k, (.33, .1, .36), (c[0] + .3 * math.cos(math.radians(a)), c[1] + .3 * math.sin(math.radians(a)), c[2] - .02), "#6cc04a" if i % 2 else "#86d35a", rot=(25, 0, a - 90))


NAMES = ("esqueleto", "punch", "estres", "saxofon", "folk", "glorp", "jimothy", "bebe", "chile", "aplauso", "huss", "patryk")


def build(name, loc=(0, 0, 0), yaw=0.0, scale=1.0):
    k = proplib.Kit("meme_" + name)
    globals()[name](k)
    k.root.location, k.root.rotation_euler, k.root.scale = loc, (0, 0, math.radians(yaw)), (scale,) * 3
    return k.root
