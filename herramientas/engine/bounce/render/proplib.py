"""Prop library (Blender side): chunky, bevelled, Roblox-style props built from code. Sizes and hand grips:
core/propinfo.py. Every builder makes its parts around a root empty: base at z = 0, front facing +y, 1 unit = 1 stud.

    root = build("cookie_jar")            # -> empty with the parts parented to it
"""
import math
import os
import random

import bmesh
import bpy

import sets as S

_MATS = {}


def _m(color, rough=0.5, emit=0.0, spec=0.35):
    key = (color, rough, emit)
    if key not in _MATS:
        _MATS[key] = S.mat("prop_%s" % color.strip("#"), color, rough, emit, spec)
    return _MATS[key]


class Kit:
    def __init__(self, name):
        self.root = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(self.root)
        self.name = name

    def _ob(self, bm, color, loc, rot, rough, emit, bevel, smooth):
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        if smooth:
            for p in me.polygons:
                p.use_smooth = True
        me.materials.append(_m(color, rough, emit))
        ob = bpy.data.objects.new(self.name + "_part", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = self.root
        ob.location = loc
        ob.rotation_euler = tuple(math.radians(a) for a in rot)
        if bevel:
            md = ob.modifiers.new("bevel", "BEVEL")
            md.width = bevel
            md.segments = 2
            md.limit_method = "ANGLE"
        return ob

    def box(self, size, loc, color, rot=(0, 0, 0), rough=0.5, emit=0.0, bevel=0.05):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, min(size) * 0.3), False)

    def cyl(self, r, h, loc, color, rot=(0, 0, 0), r2=None, sides=24, rough=0.5, emit=0.0, bevel=0.03):
        """Cylinder / frustum centred on loc (axis = local z before rot)."""
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides, radius1=r,
                              radius2=r if r2 is None else r2, depth=h)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, h * 0.3, r * 0.3), True)

    def ball(self, r, loc, color, rough=0.6, emit=0.0):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=9, radius=r)
        return self._ob(bm, color, loc, (0, 0, 0), rough, emit, 0, True)

    def torus(self, R, r, loc, color, rot=(0, 0, 0), seg=28, ring=10, rough=0.6, emit=0.0):
        bm = bmesh.new()
        rows = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            row = []
            for j in range(ring):
                b = 2 * math.pi * j / ring
                x = (R + r * math.cos(b)) * math.cos(a)
                y = (R + r * math.cos(b)) * math.sin(a)
                z = r * math.sin(b)
                row.append(bm.verts.new((x, y, z)))
            rows.append(row)
        for i in range(seg):
            for j in range(ring):
                a, b = rows[i][j], rows[(i + 1) % seg][j]
                c, d = rows[(i + 1) % seg][(j + 1) % ring], rows[i][(j + 1) % ring]
                bm.faces.new((a, b, c, d))
        return self._ob(bm, color, loc, rot, rough, emit, 0.0, True)

    def sphere(self, r, loc, color, scale=(1, 1, 1), rough=0.5, emit=0.0):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r)
        bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
        return self._ob(bm, color, loc, (0, 0, 0), rough, emit, 0.0, True)


# ------------------------------------------------------------------ hand props

def controller(k):
    k.box((1.1, 0.55, 0.32), (0, 0, 0.16), "#2b2f3a", bevel=0.12)
    for sx in (-1, 1):
        k.box((0.36, 0.5, 0.36), (sx * 0.52, -0.15, 0.16), "#2b2f3a", rot=(0, 0, sx * 18), bevel=0.14)
    k.cyl(0.11, 0.12, (-0.28, 0.08, 0.36), "#111318")                           # sticks
    k.cyl(0.11, 0.12, (0.12, -0.1, 0.36), "#111318")
    for (x, y, c) in ((0.38, 0.14, "#ef4444"), (0.48, 0.04, "#3b82f6"), (0.28, 0.04, "#22c55e"), (0.38, -0.06, "#facc15")):
        k.cyl(0.05, 0.06, (x, y, 0.34), c, bevel=0.01)
    k.box((0.3, 0.12, 0.04), (0, 0.12, 0.33), "#60a5fa", emit=0.8, bevel=0.01)  # light bar


def mug(k):
    k.cyl(0.32, 0.8, (0, 0, 0.4), "#f8fafc", sides=24)
    k.cyl(0.27, 0.05, (0, 0, 0.78), "#5b3a1e", bevel=0.0)                       # coffee
    k.torus(0.2, 0.06, (0.36, 0, 0.42), "#f8fafc", rot=(90, 0, 0))
    k.cyl(0.325, 0.12, (0, 0, 0.5), "#ef4444", bevel=0.01)                      # stripe


def knife(k):
    k.box((0.16, 0.8, 0.12), (0, -0.55, 0.06), "#3a2416", bevel=0.05)            # handle
    k.box((0.2, 0.08, 0.16), (0, -0.13, 0.06), "#9ca3af", bevel=0.02)            # bolster
    k.box((0.22, 1.05, 0.03), (0, 0.45, 0.06), "#e5e7eb", rough=0.2, bevel=0.01)  # blade
    k.box((0.12, 0.25, 0.03), (0.04, 0.95, 0.06), "#e5e7eb", rot=(0, 0, 20), rough=0.2, bevel=0.01)


def soda(k):
    k.cyl(0.26, 0.95, (0, 0, 0.475), "#dc2626", sides=24, rough=0.3)
    k.cyl(0.2, 0.05, (0, 0, 0.97), "#d1d5db", rough=0.25)
    k.cyl(0.265, 0.25, (0, 0, 0.55), "#f8fafc", bevel=0.0)                       # label band


def toothbrush(k):
    k.box((0.12, 1.2, 0.1), (0, 0, 0.05), "#38bdf8", bevel=0.04)
    k.box((0.16, 0.32, 0.12), (0, 0.55, 0.15), "#f8fafc", bevel=0.03)            # bristles
    k.box((0.14, 0.2, 0.05), (0, 0.6, 0.24), "#7dd3fc", bevel=0.02)             # toothpaste


def ticket(k):
    k.box((1.0, 0.03, 0.5), (0, 0, 0.25), "#fbbf24", bevel=0.01)
    k.box((0.04, 0.035, 0.5), (0.3, 0, 0.25), "#b45309", bevel=0.0)
    k.box((0.5, 0.035, 0.12), (-0.15, 0, 0.32), "#7c2d12", bevel=0.0)


def remote(k):
    k.box((0.36, 1.2, 0.16), (0, 0, 0.08), "#1f2937", bevel=0.08)
    k.cyl(0.07, 0.04, (0, 0.42, 0.17), "#ef4444", bevel=0.01)
    for i in range(3):
        for j in range(2):
            k.box((0.08, 0.08, 0.03), (-0.07 + j * 0.14, 0.1 - i * 0.16, 0.17), "#9ca3af", bevel=0.01)


def remote_floor(k):
    remote(k)


def cookie(k):
    k.cyl(0.28, 0.12, (0, 0, 0.06), "#c98a4b", sides=20, bevel=0.04)
    rng = random.Random(3)
    for _ in range(5):
        k.box((0.06, 0.06, 0.04), (rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0.13), "#3b2314", bevel=0.01)


def pizza_slice(k):
    me = bmesh.new()
    v = [me.verts.new(p) for p in ((-0.5, 0.7, 0), (0.5, 0.7, 0), (0, -0.7, 0))]
    me.faces.new(v)
    ret = bmesh.ops.extrude_face_region(me, geom=me.faces[:])
    for vv in [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]:
        vv.co.z = 0.08
    k._ob(me, "#f59e0b", (0, 0, 0), (0, 0, 0), 0.6, 0.0, 0.02, False)
    k.box((1.0, 0.18, 0.14), (0, 0.66, 0.07), "#d97706", bevel=0.06)             # crust
    for (x, y) in ((-0.15, 0.3), (0.15, 0.25), (0.0, -0.05), (0.05, 0.45)):
        k.cyl(0.09, 0.03, (x, y, 0.1), "#b91c1c", bevel=0.0)                     # pepperoni


def homework(k):
    k.box((1.3, 1.7, 0.08), (0, 0, 0.04), "#2563eb", bevel=0.03)                 # notebook cover
    k.box((1.2, 1.6, 0.04), (0.02, 0, 0.09), "#f8fafc", bevel=0.01)
    for i in range(6):
        k.box((1.0, 0.025, 0.005), (0.05, 0.6 - i * 0.22, 0.112), "#93c5fd", bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.3, -0.1, 0.16), "#facc15", rot=(0, 0, 30), bevel=0.02)  # pencil


def homework_desk(k):
    for i, (dx, dy, r) in enumerate(((0, 0, 0), (0.25, 0.1, 12), (-0.3, -0.05, -9))):
        k.box((1.2, 1.55, 0.02), (dx, dy, 0.012 + i * 0.022), "#f8fafc", rot=(0, 0, r), bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.5, 0.2, 0.1), "#facc15", rot=(0, 0, 30), bevel=0.02)


# ------------------------------------------------------------------ table / floor props

def lamp(k):
    k.cyl(0.55, 0.15, (0, 0, 0.075), "#374151", bevel=0.05)
    k.cyl(0.08, 2.2, (0, 0, 1.25), "#9ca3af")
    k.cyl(0.65, 0.8, (0, 0, 2.7), "#fde68a", r2=0.38, rough=0.8, emit=0.6)
    k.sphere(0.2, (0, 0, 2.45), "#fff7d6", emit=2.0)


def lamp_broken(k):
    k.cyl(0.55, 0.15, (-0.6, 0.2, 0.075), "#374151", bevel=0.05)                  # base on its side
    k.cyl(0.08, 2.0, (0.2, -0.1, 0.12), "#9ca3af", rot=(0, 90, 25))               # pole lying down
    k.cyl(0.65, 0.8, (1.2, -0.4, 0.45), "#fde68a", r2=0.38, rot=(80, 0, 40), rough=0.8)   # shade tipped over
    rng = random.Random(7)
    for _ in range(6):                                                             # bulb glass shards
        s = rng.uniform(0.1, 0.22)
        k.box((s, s * 0.7, 0.03), (rng.uniform(-1.2, 1.4), rng.uniform(-1.0, 1.0), 0.02), "#e0f2fe",
              rot=(0, 0, rng.uniform(0, 90)), rough=0.15, bevel=0.0)


def mud(k):
    k.cyl(1.4, 0.04, (0, 0, 0.02), "#5b3a1e", sides=14, rough=0.9, bevel=0.0)
    k.cyl(0.8, 0.045, (1.2, 0.6, 0.022), "#4a2e17", sides=11, rough=0.9, bevel=0.0)
    for i in range(4):                                                              # muddy footprints leading off
        side = 0.35 if i % 2 else -0.35
        k.box((0.45, 0.75, 0.02), (1.6 + i * 0.75, -0.6 + side * 0.3, 0.012), "#5b3a1e", rot=(0, 0, -70), rough=0.9,
              bevel=0.0)


def cookie_jar(k):
    k.cyl(0.6, 1.2, (0, 0, 0.6), "#bfe3f5", rough=0.15, sides=28)                  # glass
    k.cyl(0.66, 0.2, (0, 0, 1.3), "#b45309", sides=28)                             # lid
    k.sphere(0.16, (0, 0, 1.48), "#92400e")
    k.box((0.7, 0.04, 0.35), (0, 0.6, 0.65), "#fef3c7", bevel=0.02)                # label
    k.box((0.5, 0.045, 0.08), (0, 0.61, 0.7), "#b45309", bevel=0.0)


def plates_broken(k):
    rng = random.Random(11)
    for _ in range(9):
        s = rng.uniform(0.3, 0.7)
        x, y = rng.uniform(-1.4, 1.4), rng.uniform(-1.1, 1.1)
        k.box((s, s * 0.6, 0.05), (x, y, 0.03), "#f8fafc", rot=(rng.uniform(-8, 8), 0, rng.uniform(0, 180)), rough=0.7,
              bevel=0.01)
        k.box((s * 0.9, 0.04, 0.055), (x, y + s * 0.25, 0.035), "#2563eb", rot=(0, 0, rng.uniform(0, 180)), bevel=0.0)
    k.cyl(0.5, 0.06, (1.0, -0.8, 0.03), "#f8fafc", r2=0.4, rough=0.7)               # one plate still whole


def tray(k):
    k.box((1.8, 1.3, 0.1), (0, 0, 0.05), "#ff7a59", bevel=0.05)
    for sx in (-1, 1):
        k.box((0.08, 1.3, 0.16), (sx * 0.86, 0, 0.12), "#e8663f", bevel=0.03)
    k.cyl(0.35, 0.08, (-0.45, 0.15, 0.14), "#f8fafc", rough=0.6)                     # plate
    k.sphere(0.24, (-0.45, 0.15, 0.24), "#fbbf24", scale=(1, 1, 0.5))               # mac and cheese
    k.box((0.55, 0.4, 0.22), (0.35, 0.25, 0.21), "#7cb342", bevel=0.06)              # salad cup
    k.box((0.3, 0.3, 0.45), (0.45, -0.35, 0.32), "#f8fafc", bevel=0.05)              # milk carton
    k.box((0.31, 0.31, 0.12), (0.45, -0.35, 0.4), "#3b82f6", bevel=0.02)
    k.box((0.5, 0.35, 0.1), (-0.3, -0.35, 0.15), "#c98a4b", bevel=0.04)              # cookie


def plate_stack(k):
    for i in range(5):
        k.cyl(0.75, 0.08, (0, 0, 0.05 + i * 0.1), "#f8fafc", r2=0.65, rough=0.7)
        k.cyl(0.76, 0.02, (0, 0, 0.08 + i * 0.1), "#60a5fa", bevel=0.0)


def pizza_box(k):
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)  # open lid
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    k.cyl(1.05, 0.08, (0, 0, 0.34), "#d97706")
    k.cyl(0.95, 0.06, (0, 0, 0.39), "#f59e0b")
    for a in range(8):
        r = 0.55 if a % 2 else 0.3
        k.cyl(0.13, 0.04, (r * math.cos(a), r * math.sin(a), 0.43), "#b91c1c", bevel=0.0)


def nest(k):
    for i in range(3):
        k.torus(0.7 - i * 0.05, 0.16, (0, 0, 0.18 + i * 0.13), ("#7a5230", "#8b6238", "#6b4423")[i])
    k.cyl(0.62, 0.12, (0, 0, 0.12), "#6b4423")
    for (x, y) in ((-0.18, 0.1), (0.15, 0.12), (0.0, -0.18)):
        k.sphere(0.17, (x, y, 0.32), "#bfdbfe", scale=(1, 1, 1.3))                   # eggs


def night_light(k):
    k.box((0.5, 0.15, 0.5), (0, 0, 0.25), "#f8fafc", bevel=0.06)
    k.sphere(0.2, (0, 0.1, 0.3), "#fff3a0", scale=(1, 0.6, 1), emit=4.0)


def console(k):
    k.box((3.0, 1.4, 1.2), (0, 0, 0.6), "#8b5a2b", rough=0.7)                    # TV stand
    k.box((2.8, 0.25, 1.6), (0, -0.2, 2.0), "#111318", rough=0.3, bevel=0.06)     # TV
    k.box((2.5, 0.05, 1.35), (0, -0.06, 2.0), "#38bdf8", emit=1.2, bevel=0.0)     # game on screen
    k.box((1.6, 0.06, 0.35), (0, -0.04, 2.25), "#22c55e", emit=1.4, bevel=0.0)
    k.box((0.9, 0.8, 0.25), (0.6, 0.1, 1.33), "#f8fafc", bevel=0.06)              # console


def skateboard(k):
    k.box((0.8, 2.6, 0.08), (0, 0, 0.36), "#7c3aed", bevel=0.04)
    k.box((0.78, 2.4, 0.01), (0, 0, 0.405), "#1f2937", bevel=0.0)                 # grip tape
    for y in (-0.85, 0.85):
        k.box((0.6, 0.12, 0.12), (0, y, 0.26), "#9ca3af", bevel=0.02)
        for x in (-0.33, 0.33):
            k.cyl(0.12, 0.12, (x, y, 0.13), "#facc15", rot=(0, 90, 0))


def bike(k):
    for y in (-1.6, 1.6):
        k.torus(0.8, 0.12, (0, y, 0.92), "#111318", rot=(0, 90, 0))
        k.cyl(0.08, 0.2, (0, y, 0.92), "#9ca3af", rot=(0, 90, 0))
        for a in range(0, 180, 45):                                                   # spokes
            k.box((0.03, 1.5, 0.03), (0, y, 0.92), "#d1d5db", rot=(a, 0, 0), bevel=0.0)
    col = "#ef4444"
    k.box((0.14, 2.1, 0.14), (0, 0.1, 1.75), col, rot=(-8, 0, 0), bevel=0.05)        # top tube
    k.box((0.14, 1.8, 0.14), (0, -0.6, 1.25), col, rot=(38, 0, 0), bevel=0.05)        # down tube
    k.box((0.14, 0.14, 1.3), (0, -0.55, 1.55), col, rot=(-15, 0, 0), bevel=0.05)      # seat tube
    k.box((0.14, 0.14, 1.2), (0, 1.35, 1.45), col, rot=(18, 0, 0), bevel=0.05)        # fork
    k.box((0.4, 0.8, 0.14), (0, -0.75, 2.27), "#1f2937", bevel=0.06)                   # seat
    k.box((1.4, 0.12, 0.12), (0, 1.15, 2.2), "#1f2937", bevel=0.04)                    # handlebar
    k.cyl(0.18, 0.2, (0, -0.1, 0.92), "#9ca3af", rot=(0, 90, 0))                        # pedals hub


def swing_set(k):
    wood, rope = "#8b5a2b", "#d6c4a8"
    for x in (-4.8, 4.8):
        for dy in (-1.6, 1.6):
            k.box((0.35, 0.35, 7.3), (x, dy * 0.5, 3.4), wood, rot=(math.degrees(math.atan2(dy, 7.0)) * -1, 0, 0),
                  bevel=0.06)
    k.box((10.0, 0.4, 0.4), (0, 0, 6.9), wood, bevel=0.06)
    for x in (-2.2, 2.2):
        for dx in (-0.55, 0.55):
            k.cyl(0.05, 5.2, (x + dx, 0, 4.25), rope, sides=8)
        k.box((1.4, 0.6, 0.12), (x, 0, 1.6), "#ef4444" if x < 0 else "#3b82f6", bevel=0.04)   # seats


def bleachers(k):
    for i in range(4):
        z = 0.9 + i * 1.0
        y = 2.0 - i * 1.3
        k.box((12.0, 1.0, 0.18), (0, y, z), "#cbd5e1", rough=0.3, bevel=0.03)              # bench plank
        k.box((12.0, 0.12, z - 0.1), (0, y + 0.55, (z - 0.1) / 2), "#64748b", bevel=0.0)      # riser
    for x in (-5.8, -2, 2, 5.8):
        k.box((0.2, 5.4, 0.2), (x, 0.0, 2.2), "#475569", rot=(-37, 0, 0), bevel=0.03)


def stairs(k):
    for i in range(6):
        k.box((5.0, 1.0, 0.5 * (i + 1)), (0, 2.5 - i * 1.0, 0.25 * (i + 1)), "#d6d3d1", rough=0.8, bevel=0.04)
    for x in (-2.6, 2.6):
        k.box((0.15, 6.4, 0.15), (x, 0, 3.4), "#9ca3af", rot=(-26, 0, 0), bevel=0.04)       # rails
        for i in range(4):
            k.box((0.12, 0.12, 1.2), (x, 2.2 - i * 1.6, 0.5 * (2 + i * 1.6) + 0.6), "#9ca3af", bevel=0.03)


# ------------------------------------------------------------------ cooties props (2026-11-19)

def marker(k):
    # chunky cartoon marker (about 1.7x real size, so it reads in a medium shot)
    k.cyl(0.24, 1.9, (0, 0, 0.95), "#f8fafc", sides=16, bevel=0.05)                    # barrel
    k.cyl(0.26, 0.7, (0, 0, 2.15), "#16a34a", sides=16, bevel=0.05)                     # cap
    k.cyl(0.25, 0.3, (0, 0, 0.6), "#16a34a", sides=16, bevel=0.03)                      # colour band
    k.cyl(0.11, 0.24, (0, 0, 2.62), "#16a34a", r2=0.04, sides=12, bevel=0.0)            # nib


def pool_noodle(k):
    k.cyl(0.32, 5.0, (0, 1.9, 0.32), "#f472b6", rot=(90, 0, 0), sides=10, rough=0.7, bevel=0.06)
    k.cyl(0.12, 5.02, (0, 1.9, 0.32), "#be185d", rot=(90, 0, 0), sides=10, bevel=0.0)   # hollow core


def oven_mitt(k):
    k.box((0.75, 0.6, 1.0), (0, 0, 0.5), "#ef4444", rough=0.9, bevel=0.22)
    k.box((0.3, 0.45, 0.55), (0.42, 0.05, 0.62), "#ef4444", rot=(0, 25, 0), rough=0.9, bevel=0.12)  # thumb
    k.box((0.8, 0.65, 0.25), (0, 0, 0.05), "#fde68a", rough=0.9, bevel=0.08)            # cuff


def mailbag(k):
    k.box((1.5, 0.6, 1.2), (0, 0, 0.6), "#1e3a8a", rough=0.8, bevel=0.15)
    k.box((1.52, 0.62, 0.45), (0, 0.02, 1.0), "#1e40af", rough=0.8, bevel=0.1)          # flap
    for i, c in enumerate(("#f8fafc", "#fde68a", "#f8fafc")):                            # letters poking out
        k.box((0.5, 0.06, 0.4), (-0.4 + i * 0.4, -0.1, 1.3), c, rot=(0, 0, 6 - i * 6), bevel=0.01)


def microphone(k):
    k.cyl(0.6, 0.12, (0, 0, 0.06), "#1f2937", sides=20)
    k.cyl(0.07, 4.2, (0, 0, 2.15), "#4b5563", sides=10, bevel=0.0)
    k.cyl(0.12, 0.6, (0, 0.1, 4.35), "#111827", rot=(-25, 0, 0), sides=12)
    k.sphere(0.2, (0, 0.25, 4.65), "#9ca3af", rough=0.3)


def mic(k):
    """Hand microphone (held in the fist)."""
    k.cyl(0.16, 0.95, (0, 0, 0.5), "#1f2937", r2=0.2, sides=14)
    k.sphere(0.34, (0, 0, 1.18), "#cbd5e1", rough=0.3)
    k.cyl(0.35, 0.1, (0, 0, 1.12), "#ef4444", sides=16)


def soup(k):
    """A big bowl of green soup nobody wants."""
    k.cyl(0.75, 0.6, (0, 0, 0.3), "#f8fafc", r2=1.0, sides=24, bevel=0.04)
    k.cyl(0.9, 0.08, (0, 0, 0.58), "#65a30d", sides=24, bevel=0.0)
    for x, y in ((0.3, 0.2), (-0.35, 0.1), (0.05, -0.4)):
        k.box((0.22, 0.22, 0.14), (x, y, 0.66), "#f97316", rot=(0, 0, 30 * x), bevel=0.02)
    k.box((0.12, 1.3, 0.08), (0.55, 0.3, 0.85), "#d1d5db", rot=(25, 0, -30), rough=0.25, bevel=0.02)


def car(k):
    """Family convertible, long axis x, front at -x; people stand inside it at z 0.5."""
    red, dark = "#e11d48", "#1f2937"
    k.box((13.0, 0.5, 2.0), (0, 2.75, 1.9), red, rough=0.25, bevel=0.15)
    k.box((13.0, 0.5, 2.0), (0, -2.75, 1.9), red, rough=0.25, bevel=0.15)
    k.box((3.4, 5.8, 2.0), (-5.6, 0, 1.9), red, rough=0.25, bevel=0.25)
    k.box((2.4, 5.8, 2.0), (5.8, 0, 1.9), red, rough=0.25, bevel=0.25)
    k.box((12.0, 5.2, 0.4), (0, 0, 0.75), dark)
    k.box((0.15, 5.2, 1.5), (-4.0, 0, 3.6), "#bae6fd", rot=(0, 18, 0), rough=0.1)
    for y in (-2.55, 2.55):
        k.box((0.25, 0.25, 1.7), (-4.0, y, 3.6), "#e5e7eb", rot=(0, 18, 0))
    k.box((0.3, 6.0, 0.5), (-7.3, 0, 1.1), "#e5e7eb", rough=0.25)
    k.box((0.3, 6.0, 0.5), (7.0, 0, 1.1), "#e5e7eb", rough=0.25)
    for y in (-2.0, 2.0):
        k.cyl(0.45, 0.2, (-7.35, y, 2.0), "#fef9c3", rot=(0, 90, 0), emit=1.5)
    for x in (-4.4, 4.4):
        for y in (-2.9, 2.9):
            k.cyl(1.15, 0.7, (x, y, 1.15), "#111827", rot=(90, 0, 0))
            k.cyl(0.6, 0.76, (x, y, 1.15), "#cbd5e1", rot=(90, 0, 0))


def window_broken(k):
    """A smashed gym window: dark hole with jagged glass teeth, face toward +y, base at z 0, 5 x 5."""
    k.box((5.0, 0.1, 5.0), (0, 0, 2.5), "#0b1026", bevel=0.0)
    for i in range(18):
        a = 2 * math.pi * i / 18
        r = 2.25
        L = (1.5, 0.8, 1.15)[i % 3]
        k.cyl(0.42, L, (r * math.cos(a), 0.1, 2.5 + r * math.sin(a)), "#d8f3ff", r2=0.02,
              rot=(0, -90 - math.degrees(a), 0), sides=3, emit=0.5, bevel=0.0)


def glass_shard(k):
    k.cyl(0.55, 0.08, (0, 0, 0.3), "#d8f3ff", rot=(70, 20, 0), sides=3, emit=0.6, bevel=0.0)


def moving_box(k):
    k.box((2.2, 2.0, 1.8), (0, 0, 0.9), "#c08a4e")
    k.box((0.4, 2.03, 1.83), (0, 0, 0.9), "#e8cf9f", bevel=0.0)


def soccer_ball(k):
    k.sphere(0.65, (0, 0, 0.65), "#f8fafc", rough=0.4)
    for i in range(12):                                   # small dark patches spread over the whole ball
        th = math.acos(1 - 2 * (i + 0.5) / 12)
        ph = math.pi * (1 + 5 ** 0.5) * i
        x, y, z = math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)
        k.sphere(0.13, (0.6 * x, 0.6 * y, 0.65 + 0.6 * z), "#111827", rough=0.4)


def cereal_bowl(k):
    k.cyl(0.65, 0.5, (0, 0, 0.25), "#60a5fa", r2=0.8, sides=24, bevel=0.04)
    k.cyl(0.72, 0.06, (0, 0, 0.47), "#fef3c7", sides=24, bevel=0.0)                     # milk
    for i in range(9):
        a = i * 0.7
        k.torus(0.1, 0.04, (math.cos(a) * 0.4 * (i % 3) / 2, math.sin(a) * 0.4 * (i % 3) / 2, 0.52),
                ("#f59e0b", "#ef4444", "#22c55e")[i % 3], seg=10, ring=6)
    k.box((0.12, 1.1, 0.06), (0.35, 0.2, 0.62), "#d1d5db", rot=(20, 0, 30), rough=0.25, bevel=0.02)  # spoon


def wedding_arch(k):
    for x in (-3.4, 3.4):
        k.box((0.4, 0.4, 6.0), (x, 0, 3.0), "#f8fafc", bevel=0.08)
    for i in range(9):                                                                   # arched top
        a = math.radians(180 * i / 8)
        k.box((0.5, 0.5, 0.9), (-3.4 * math.cos(a), 0, 6.0 + 1.6 * math.sin(a)), "#f8fafc", rot=(0, -90 + 180 * i / 8, 0), bevel=0.08)
    for i in range(14):                                                                  # flowers
        a = math.radians(180 * i / 13)
        k.sphere(0.32, (-3.4 * math.cos(a), 0.25, 6.0 + 1.6 * math.sin(a)), ("#f9a8d4", "#fde68a", "#f8fafc")[i % 3])
    for x in (-3.4, 3.4):
        for j in range(4):
            k.sphere(0.28, (x, 0.25, 1.2 + j * 1.3), ("#f9a8d4", "#86efac")[j % 2])


def rocking_chair(k):
    wood = "#92400e"
    for x in (-0.9, 0.9):
        k.box((0.2, 2.6, 0.2), (x, 0, 0.15), wood, rot=(0, 0, 0), bevel=0.06)           # rockers
        k.box((0.2, 0.2, 1.4), (x, 0.8, 0.85), wood, bevel=0.05)
        k.box((0.2, 0.2, 3.4), (x, -0.8, 1.9), wood, rot=(-8, 0, 0), bevel=0.05)
        k.box((0.18, 1.6, 0.18), (x, 0.05, 2.3), wood, bevel=0.05)                     # arms
    k.box((2.0, 1.8, 0.25), (0, 0, 1.55), wood, bevel=0.06)                             # seat
    k.box((1.6, 0.18, 2.0), (0, -0.85, 2.9), wood, rot=(-8, 0, 0), bevel=0.06)          # back
    k.box((1.7, 1.5, 0.2), (0, 0.05, 1.75), "#dc2626", rough=0.9, bevel=0.08)           # cushion


def shelf_photo(k):
    k.box((3.0, 0.9, 0.18), (0, 0, 0), "#a16207", bevel=0.04)
    k.box((1.0, 0.12, 1.2), (-0.6, 0.0, 0.7), "#78350f", rot=(-8, 0, 0), bevel=0.04)    # frame
    k.box((0.8, 0.04, 1.0), (-0.6, 0.07, 0.7), "#93c5fd", rot=(-8, 0, 0), bevel=0.0)    # photo
    k.box((0.3, 0.05, 0.45), (-0.6, 0.1, 0.6), "#ef4444", rot=(-8, 0, 0), bevel=0.0)    # kid in the photo
    k.box((0.22, 0.05, 0.22), (-0.6, 0.1, 0.92), "#facc15", rot=(-8, 0, 0), bevel=0.0)


def sandbox(k):
    for (sx, sy, x, y) in ((9.0, 0.6, 0, 3.9), (9.0, 0.6, 0, -3.9), (0.6, 8.4, 4.2, 0), (0.6, 8.4, -4.2, 0)):
        k.box((sx, sy, 0.9), (x, y, 0.45), "#a16207", rough=0.8, bevel=0.08)
    k.box((7.8, 7.2, 0.5), (0, 0, 0.3), "#f2d48a", rough=1.0, bevel=0.0)                # sand
    k.box((1.0, 1.0, 0.8), (-2.5, 1.5, 0.75), "#ef4444", rot=(0, 0, 20), bevel=0.12)    # toy bucket
    k.box((0.4, 1.2, 0.15), (2.0, -1.8, 0.6), "#3b82f6", rot=(10, 0, -30), bevel=0.05)  # spade
    for i in range(5):                                                                   # mounds
        k.sphere(0.9, (-2.6 + i * 1.3, -0.6 + (i % 2) * 1.4, 0.45), "#ebc877", scale=(1, 1, 0.45), rough=1.0)


def slide(k):
    k.box((3.0, 3.0, 0.3), (0, -3.0, 5.0), "#f59e0b", bevel=0.08)                       # deck
    for (x, y) in ((-1.4, -4.4), (1.4, -4.4), (-1.4, -1.6), (1.4, -1.6)):
        k.cyl(0.18, 5.0, (x, y, 2.5), "#2563eb", sides=12)
    for i in range(6):                                                                   # ladder
        k.box((2.0, 0.2, 0.2), (0, -4.6, 0.8 * (i + 1)), "#2563eb", bevel=0.05)
    k.box((2.4, 8.0, 0.25), (0, 2.4, 2.6), "#ef4444", rot=(-35, 0, 0), bevel=0.06)       # chute
    for x in (-1.25, 1.25):
        k.box((0.18, 8.0, 0.6), (x, 2.4, 2.9), "#dc2626", rot=(-35, 0, 0), bevel=0.05)
    for x in (-1.4, 1.4):
        k.box((0.15, 3.0, 0.15), (x, -3.0, 6.2), "#2563eb", bevel=0.04)                 # rails


def jungle_gym(k):
    blue, yel = "#2563eb", "#facc15"
    for x in (-3.0, 0.0, 3.0):
        for y in (-1.5, 1.5):
            k.cyl(0.14, 5.0, (x, y, 2.5), blue, sides=10)
    for z in (1.6, 3.2, 4.8):
        for y in (-1.5, 1.5):
            k.cyl(0.11, 6.0, (0, y, z), yel, rot=(0, 90, 0), sides=10)
        for x in (-3.0, 0.0, 3.0):
            k.cyl(0.11, 3.0, (x, 0, z), yel, rot=(90, 0, 0), sides=10)


def exam_bed(k):
    k.box((2.6, 6.0, 0.5), (0, 0, 2.6), "#93c5fd", rough=0.7, bevel=0.12)                # padded top
    k.box((2.7, 6.1, 0.2), (0, 0, 2.3), "#e5e7eb", bevel=0.05)
    for (x, y) in ((-1.1, -2.6), (1.1, -2.6), (-1.1, 2.6), (1.1, 2.6)):
        k.box((0.25, 0.25, 2.2), (x, y, 1.1), "#9ca3af", bevel=0.04)
    k.box((2.4, 1.6, 0.2), (0, -2.3, 3.1), "#bfdbfe", rot=(-20, 0, 0), bevel=0.08)       # pillow end
    k.box((2.5, 5.8, 0.04), (0, 0.3, 2.87), "#f8fafc", rough=0.9, bevel=0.0)           # paper sheet


def medical_cabinet(k):
    k.box((4.0, 1.6, 3.2), (0, 0, 1.6), "#f8fafc", bevel=0.06)
    k.box((4.1, 1.7, 0.15), (0, 0, 3.25), "#cbd5e1", bevel=0.04)
    for x in (-1.0, 1.0):
        k.box((1.85, 0.06, 2.8), (x, 0.82, 1.6), "#e2e8f0", bevel=0.02)
        k.box((0.12, 0.1, 0.6), (x * 0.2, 0.88, 1.8), "#94a3b8", bevel=0.02)
    k.box((1.2, 0.1, 1.2), (0, 0.85, 4.6), "#f8fafc", bevel=0.04)                       # red cross sign
    k.box((0.8, 0.12, 0.25), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.box((0.25, 0.12, 0.8), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.cyl(0.3, 0.7, (1.3, 0, 3.7), "#fbbf24", sides=12)                                  # jar of lollipops
    for i in range(4):
        k.sphere(0.13, (1.15 + i * 0.1, 0.1 * (i % 2), 4.25), ("#ef4444", "#22c55e", "#3b82f6", "#f472b6")[i])



# ------------------------------------------------------------------ the maze (2026-11-20)

STONE, STONE2, GROOVE, IVY = "#8a8e93", "#9da0a3", "#55595e", "#2f8f3a"


def maze_door(k):
    """One leaf of the great gate: a 36-stud stone slab with iron bands (slides sideways to shut)."""
    k.box((7.4, 2.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((7.5, 2.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    for z in (6.0, 18.0, 30.0):
        k.box((7.6, 2.3, 0.8), (0, 0, z), "#3a3f47", rough=0.45, bevel=0.06)
        for x in (-2.8, 0.0, 2.8):
            k.sphere(0.28, (x, 1.18, z), "#2b2f36", rough=0.4)
    k.box((1.2, 0.3, 14.0), (2.4, 1.05, 22.0), IVY, rough=0.9, bevel=0.05)


def maze_slab(k):
    """A moving maze wall segment, 16 long x 3 thick x 36 tall (slides across a hall at night)."""
    k.box((16.0, 3.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((16.1, 3.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    k.box((16.6, 3.6, 0.8), (0, 0, 36.4), "#b9bcbf", rough=0.85, bevel=0.05)
    k.box((16.5, 3.5, 1.2), (0, 0, 0.6), "#3f7d36", rough=0.95, bevel=0.05)
    for (x, L) in ((-5.0, 16.0), (3.5, 11.0)):
        k.box((2.2, 3.4, L), (x, 0, 36 - L / 2), IVY, rough=0.9, bevel=0.05)


def door_leaf(k):
    """The tiny door's wooden leaf, hinged at x = 0 and extending to +x (swing it with path yaw)."""
    k.box((3.5, 0.3, 5.5), (1.8, 0, 2.75), "#7c4a24", rough=0.7, bevel=0.06)
    for z in (1.0, 4.4):
        k.box((3.6, 0.42, 0.35), (1.8, 0, z), "#3a3f47", rough=0.45, bevel=0.04)
    k.sphere(0.2, (3.1, 0.28, 2.7), "#facc15", rough=0.3)


def statue_broken(k):
    """A broken stone statue on a pedestal: legs and half a torso standing, the head on the ground."""
    k.box((4.0, 4.0, 2.4), (0, 0, 1.2), STONE2, rough=0.9, bevel=0.15)
    k.box((4.4, 4.4, 0.4), (0, 0, 2.5), STONE, rough=0.9, bevel=0.1)
    for x in (-0.6, 0.6):
        k.box((1.0, 1.0, 3.0), (x, 0, 4.2), STONE2, rough=0.9, bevel=0.1)
    k.box((2.4, 1.2, 2.0), (0, 0, 6.6), STONE2, rough=0.9, bevel=0.1)
    k.box((1.2, 1.1, 0.8), (-0.4, 0.1, 7.9), STONE2, rot=(0, 25, 10), rough=0.9, bevel=0.1)
    k.box((1.0, 1.0, 1.0), (1.5, 0.2, 3.2), STONE2, rot=(30, 10, 0), rough=0.9, bevel=0.1)
    k.box((1.6, 1.6, 1.6), (2.6, 2.0, 0.8), STONE2, rot=(15, 0, 35), rough=0.9, bevel=0.2)
    for x in (2.3, 2.9):
        k.box((0.3, 0.1, 0.3), (x, 2.75, 1.05), "#3b3f45", rot=(15, 0, 35), rough=0.9, bevel=0.0)
    k.box((1.5, 0.35, 6.0), (-1.4, 2.0, 4.0), IVY, rough=0.9, bevel=0.05)


def puddle(k):
    """A dark, shiny puddle with two ripple rings (the stomps make it ripple)."""
    k.cyl(2.2, 0.05, (0, 0, 0.04), "#1e3a5f", rough=0.05, bevel=0.0, sides=28)
    k.cyl(1.4, 0.06, (0.4, -0.5, 0.045), "#27507d", rough=0.04, bevel=0.0, sides=24)
    k.torus(1.0, 0.05, (0.3, 0.2, 0.08), "#9cc3e6", rough=0.1)
    k.torus(1.6, 0.04, (0.3, 0.2, 0.08), "#7ea7cf", rough=0.1)


def fallen_slab(k):
    """A big wall slab fallen against the wall behind it (-y), leaving a low gap underneath to hide in."""
    k.box((9.0, 1.6, 9.5), (0, -1.8, 3.6), STONE, rot=(-48, 0, 0), rough=0.9, bevel=0.12)
    for (x, y, sz) in ((-4.0, 1.2, 1.2), (4.2, 0.8, 1.0), (3.4, 2.0, 0.7), (-3.0, 2.1, 0.6)):
        k.box((sz, sz, sz), (x, y, sz / 2), STONE2, rot=(0, 0, 25), rough=0.9, bevel=0.1)
    k.box((2.0, 0.4, 5.0), (-2.5, -0.2, 6.0), IVY, rot=(-48, 0, 0), rough=0.9, bevel=0.05)


def _maze_lines(k, w, h, y, z0, color="#3b2f2f", seed=3):
    r = random.Random(seed)
    for i in range(7):
        horiz = r.random() < 0.5
        L = r.uniform(0.25, 0.7) * (w if horiz else h)
        x, z = r.uniform(-w / 2 + 0.1, w / 2 - 0.1), r.uniform(z0 - h / 2 + 0.1, z0 + h / 2 - 0.1)
        sx, sz = (L, 0.05) if horiz else (0.05, L)
        x = max(-w / 2 + sx / 2, min(w / 2 - sx / 2, x))
        z = max(z0 - h / 2 + sz / 2, min(z0 + h / 2 - sz / 2, z))
        k.box((sx, 0.02, sz), (x, y, z), color, rough=0.8, bevel=0.0)


def map_paper(k):
    """A hand-drawn paper map of the maze (held up in the fist, face toward +y)."""
    k.box((1.5, 0.04, 1.15), (0, 0, 0.58), "#f3e3bf", rough=0.85, bevel=0.0)
    _maze_lines(k, 1.4, 1.05, 0.03, 0.58)


def map_stack(k):
    """A tall wobbly stack of paper maps (stack several to reach a ceiling)."""
    r = random.Random(9)
    z = 0.0
    while z < 9.6:
        t = r.uniform(0.25, 0.6)
        k.box((2.4, 1.8, t), (r.uniform(-0.15, 0.15), r.uniform(-0.12, 0.12), z + t / 2),
              r.choice(("#f3e3bf", "#efe0bb", "#f8ecd0", "#e9d6aa")), rot=(0, 0, r.uniform(-6, 6)), rough=0.9, bevel=0.0)
        z += t
    k.box((2.0, 0.02, 1.4), (0.1, 0.92, 9.0), "#f3e3bf", rot=(70, 0, 8), rough=0.9, bevel=0.0)


def map_pile(k):
    """Maps spread on a desk, the same corner circled in red on every one (top at z ~0.3)."""
    r = random.Random(4)
    for i in range(6):
        x, y = r.uniform(-1.1, 1.1), r.uniform(-0.6, 0.6)
        k.box((1.5, 1.15, 0.04), (x, y, 0.05 + i * 0.045), "#f3e3bf", rot=(0, 0, r.uniform(-20, 20)), rough=0.9, bevel=0.0)
        k.torus(0.18, 0.025, (x + 0.45, y - 0.3, 0.09 + i * 0.045), "#dc2626", rough=0.6)


def pizza_box_open(k):
    """An open pizza box, lid up, completely empty except crumbs."""
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.2, 2.2, 0.04), (0, 0, 0.31), "#c08a5a", rough=0.85, bevel=0.0)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    for (x, y) in ((0.3, 0.2), (-0.5, -0.1), (0.1, -0.6)):
        k.box((0.12, 0.12, 0.06), (x, y, 0.35), "#b45309", rough=0.9, bevel=0.0)


def finish_ribbon(k):
    """Two posts with a finish banner on top and a ribbon across (race finish line)."""
    for x in (-4.0, 4.0):
        k.box((0.35, 0.35, 4.6), (x, 0, 2.3), "#f8fafc", rough=0.5, bevel=0.05)
    k.box((8.4, 0.2, 1.0), (0, 0, 4.3), "#16a34a", rough=0.6, bevel=0.05)
    k.box((8.0, 0.06, 0.14), (0, 0, 2.7), "#ef4444", rough=0.6, bevel=0.0)
    for x in range(-3, 4):
        k.box((0.45, 0.22, 0.45), (x * 1.1, 0.02, 4.3), "#111827" if x % 2 else "#ffffff", rough=0.6, bevel=0.0)


def void_hole(k):
    """The floor torn open: jagged black mouth (radius ~2) with a violet glow deep inside and broken slabs round it."""
    rng = random.Random(4)
    n = 22
    rad = [2.0 * rng.uniform(0.84, 1.16) for _ in range(n)]
    for j, (f, col, em) in enumerate(((1.0, "#3a2a4d", 0.0), (0.86, "#21152f", 0.0), (0.68, "#120a1f", 0.0), (0.44, "#070410", 0.0))):
        me = bpy.data.meshes.new("void")
        vs = [(0, 0, 0)] + [(rad[i] * f * math.cos(2 * math.pi * i / n), rad[i] * f * math.sin(2 * math.pi * i / n), 0) for i in range(n)]
        me.from_pydata(vs, [], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)])
        me.materials.append(S.emit_mat("void%d" % j, col, 0.8))
        ob = bpy.data.objects.new("void", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = k.root
        ob.location = (0, 0, 0.012 * j)
        ob.visible_shadow = False
    for i in range(18):                                   # slabs of the pavement, tipped up around the edge
        a = 2 * math.pi * i / 18 + rng.uniform(-0.1, 0.1)
        r = 2.12 + rng.uniform(-0.05, 0.2)
        k.box((rng.uniform(0.5, 0.9), rng.uniform(0.35, 0.6), 0.2), (r * math.cos(a), r * math.sin(a), 0.1),
              rng.choice(("#d9c7b8", "#b9a596", "#8f7d72")), rot=(rng.uniform(-22, 22), rng.uniform(-22, 22), math.degrees(a) + 90), rough=0.85)
    for i in range(7):                                    # cracks running away from it
        a = 2 * math.pi * i / 7 + 0.3
        x, y = 2.1 * math.cos(a), 2.1 * math.sin(a)
        for s_ in range(3):
            L = 0.8 - 0.15 * s_
            a2 = a + rng.uniform(-0.5, 0.5)
            k.box((L, 0.13 - 0.03 * s_, 0.02), (x + L / 2 * math.cos(a2), y + L / 2 * math.sin(a2), 0.0), "#1b1224", rot=(0, 0, math.degrees(a2)), bevel=0)
            x, y = x + L * math.cos(a2), y + L * math.sin(a2)


def grieta(k):
    """The crack just before it opens: a dark zigzag star with a violet glow, radius ~2.2."""
    rng = random.Random(9)
    for i in range(8):
        a = 2 * math.pi * i / 8 + 0.2
        x = y = 0.0
        for s_ in range(4):
            L = 0.68 - 0.06 * s_
            a2 = a + rng.uniform(-0.6, 0.6)
            for w, z, c, e in ((0.34 - 0.07 * s_, 0.03, "#7c3aed", 1.2), (0.2 - 0.045 * s_, 0.045, "#0a0512", 0.0)):
                k.box((L + 0.1, w, 0.02), (x + L / 2 * math.cos(a2), y + L / 2 * math.sin(a2), z), c, rot=(0, 0, math.degrees(a2)), emit=e, bevel=0)
            x, y = x + L * math.cos(a2), y + L * math.sin(a2)


def _shoe(k, col, loose=False):
    k.box((1.1, 1.66, 0.2), (0, 0.18, 0.1), "#ffffff", bevel=0.07)
    k.box((1.08, 1.14, 0.55), (0, -0.04, 0.42), col, bevel=0.08)
    k.box((1.06, 0.62, 0.36), (0, 0.68, 0.34), col, bevel=0.12)
    for j in range(2):
        k.box((0.7, 0.1, 0.06), (0, 0.6 + j * 0.2, 0.55 - 0.02 * j), "#ffffff", bevel=0.02)
    if loose:                                             # laces hanging loose on both sides
        for sx in (-1, 1):
            k.box((0.13, 1.1, 0.08), (sx * 0.42, 1.0, 0.36), "#fff7a8", rot=(-28, 0, -sx * 38), emit=0.3, bevel=0.02)
            k.box((0.13, 0.9, 0.08), (sx * 0.95, 1.66, 0.06), "#fff7a8", rot=(0, 0, -sx * 60), emit=0.3, bevel=0.02)
    else:
        k.torus(0.17, 0.045, (-0.18, 0.72, 0.6), "#ffffff", seg=12, ring=6)
        k.torus(0.17, 0.045, (0.18, 0.72, 0.6), "#ffffff", seg=12, ring=6)


def zapatilla(k):
    _shoe(k, "#ef4444")


def zapatilla_suelta(k):
    _shoe(k, "#ef4444", True)


def zapato_azul(k):
    _shoe(k, "#2563eb")


def puesto_zapatos(k):
    """The mayor's shoe stand: three shelves full of shoes under a striped awning."""
    wood = "#8a5a2b"
    for x in (-4.6, 4.6):
        k.box((0.4, 0.4, 8.6), (x, -1.2, 4.3), wood)
        k.box((0.4, 0.4, 7.4), (x, 1.2, 3.7), wood)
    cols = ("#ef4444", "#2563eb", "#facc15", "#22c55e", "#ec4899", "#f97316", "#a855f7")
    for r_, (y, z) in enumerate(((0.7, 1.3), (0.0, 3.0), (-0.7, 4.7))):
        k.box((9.2, 1.7, 0.25), (0, y, z), "#c98b4b")
        for i in range(6):
            x = -3.75 + i * 1.5
            c = cols[(i + r_ * 2) % 7]
            k.box((0.95, 1.4, 0.18), (x, y + 0.1, z + 0.22), "#ffffff", bevel=0.05)
            k.box((0.92, 0.95, 0.5), (x, y - 0.1, z + 0.52), c, bevel=0.07)
            k.box((0.9, 0.5, 0.3), (x, y + 0.5, z + 0.42), c, bevel=0.1)
    for i in range(10):
        k.box((0.98, 3.6, 0.2), (-4.41 + i * 0.98, 0.3, 8.0), "#ef4444" if i % 2 else "#ffffff", rot=(-18, 0, 0), bevel=0.02)


CHAIR_COLS = ("#ef4444", "#2563eb", "#16a34a", "#f59e0b", "#a855f7", "#ec4899")


def sillon(k, col="#ef4444", w=3.0):
    """Big soft recliner; the sitter's hips are at the origin, seat top z 1.7, footrest up at the front."""
    dk = {"#ef4444": "#b91c1c", "#2563eb": "#1e40af", "#16a34a": "#166534", "#f59e0b": "#b45309", "#a855f7": "#7e22ce", "#ec4899": "#be185d"}[col]
    k.box((w + 1.5, 3.3, 0.9), (0, 0.15, 0.62), dk, rough=0.85, bevel=0.15)
    k.box((w, 2.7, 0.75), (0, 0.45, 1.32), col, rough=0.9, bevel=0.22)
    k.box((w + 0.5, 0.95, 4.3), (0, -1.25, 2.9), col, rot=(9, 0, 0), rough=0.9, bevel=0.32)
    for sx in (-1, 1):
        k.box((0.85, 3.1, 2.4), (sx * (w / 2 + 0.42), 0.15, 1.4), col, rough=0.9, bevel=0.3)
    k.box((w - 0.2, 1.7, 0.6), (0, 2.75, 1.36), col, rough=0.9, bevel=0.22)
    k.box((w - 1.2, 0.3, 1.0), (0, 2.3, 0.6), "#3f3f46")
    for sx in (-1, 1):
        k.box((0.35, 0.35, 0.3), (sx * (w / 2 + 0.3), 1.3, 0.12), "#5b3a1e")


def sillon_doble(k):
    sillon(k, "#ef4444", 5.0)


def banquito(k):
    """The sad little three-legged stool with no back (seat top z 1.7)."""
    k.cyl(0.85, 0.28, (0, 0, 1.56), "#b9854f", sides=20, bevel=0.05)
    for i in range(3):
        a = 2 * math.pi * i / 3 + 0.5
        k.cyl(0.13, 1.5, (0.52 * math.cos(a), 0.52 * math.sin(a), 0.74), "#8a5a2b", rot=(12 * math.sin(a), -12 * math.cos(a), 0), sides=8)


def mesa_alcalde(k):
    """Glorp's desk (top z 2.7): red cloth front with a gold band, so whoever is behind shows from the waist up."""
    k.box((5.8, 2.4, 0.3), (0, 0, 2.55), "#8a5a2b", bevel=0.06)
    k.box((5.4, 0.16, 2.4), (0, 1.0, 1.2), "#b91c1c", bevel=0.02)
    k.box((5.4, 0.2, 0.28), (0, 1.03, 2.2), "#facc15", bevel=0.02)
    for x in (-2.6, 2.6):
        k.box((0.24, 2.0, 2.4), (x, 0, 1.2), "#6b4220", bevel=0.03)
    k.cyl(0.75, 0.12, (0, 1.12, 1.15), "#facc15", rot=(90, 0, 0), sides=24, bevel=0.03)


def basketball(k):
    k.sphere(0.65, (0, 0, 0.65), "#f08020", rough=0.6)
    for r in ((0, 0, 0), (90, 0, 0), (0, 90, 0)):
        k.torus(0.645, 0.022, (0, 0, 0.65), "#26160c", rot=r, seg=36, ring=6)


def gorro_huss(k):
    """Huss' blue beanie with a yellow star (wear it on "Head": base at the chin)."""
    b = "#1d3fc4"
    k.sphere(0.74, (0, 0, 1.12), b, scale=(1, 1, 0.8), rough=0.8)
    k.cyl(0.77, 0.32, (0, 0, 1.1), "#1836ad", sides=32, rough=0.8, bevel=0.1)
    for i in range(5):                                    # star = 5 thin diamonds around its centre
        a = math.radians(90 + 72 * i)
        for s in (-1, 1):
            k.box((0.17, 0.05, 0.055), (0.075 * math.cos(a) + s * 0.022 * math.sin(a), 0.79, 1.12 + 0.075 * math.sin(a) - s * 0.022 * math.cos(a)),
                  "#facc15", rot=(0, -math.degrees(a) - s * 15, 0), emit=0.3, bevel=0)


def _reloj(k, z, r, h=0.0, m=0.0, y=2.12):
    """Clock face looking at +y, centre at height z; h / m = hand angles (degrees clockwise from 12)."""
    k.cyl(r * 1.12, 0.3, (0, y, z), "#caa23a", rot=(90, 0, 0), sides=40, bevel=0.05)
    k.cyl(r, 0.3, (0, y + 0.08, z), "#fff7e0", rot=(90, 0, 0), sides=40, bevel=0.02, emit=0.9)
    for i in range(12):
        a = math.radians(30 * i)
        s = (0.3 if i % 3 == 0 else 0.16) * r / 1.75
        k.box((s * 0.45, 0.06, s), (-math.sin(a) * r * 0.82, y + 0.26, z + math.cos(a) * r * 0.82), "#1f2937", rot=(0, -30 * i, 0), bevel=0)
    for a, l, w in ((h, 0.5, 0.2), (m, 0.74, 0.12)):
        q = math.radians(a)
        k.box((w, 0.07, r * l), (-math.sin(q) * r * l / 2, y + 0.3, z + math.cos(q) * r * l / 2), "#111827", rot=(0, -a, 0), bevel=0)
    k.cyl(0.16, 0.12, (0, y + 0.33, z), "#b91c1c", rot=(90, 0, 0), sides=16)


def _torre(k, h, m):
    """Torre grande de la plaza, 29 de alto. La campana va aparte (campana_torre) para que se balancee: su eje está en z = 19.6."""
    L, L2, CR, CR2, PI, PI2, OR = "#c4694c", "#a9553c", "#f1ead8", "#d9cfb6", "#7c8494", "#5f6675", "#eab308"
    for i, (w, z) in enumerate(((8.8, 0.25), (8.0, 0.75))):                   # escalones
        k.box((w, w - 0.7, 0.5), (0, 0, z), PI2 if i else PI, bevel=0.06)
    k.box((7.0, 6.2, 2.4), (0, 0, 2.1), PI, bevel=0.08)                       # zócalo de piedra
    k.box((7.3, 6.5, 0.35), (0, 0, 3.4), CR, bevel=0.05)
    k.box((6.2, 5.4, 11.2), (0, 0, 8.6), L, bevel=0.06)
    for z in range(4, 14):                                                     # hiladas y ladrillos
        k.box((6.24, 5.44, 0.07), (0, 0, z + 0.35), L2, bevel=0)
    for x, z in ((-2.0, 4.8), (1.6, 5.8), (-1.5, 12.9), (2.0, 12.7), (0.5, 4.6), (-2.1, 6.9), (2.1, 7.3)):
        k.box((0.8, 0.06, 0.34), (x, 2.73, z), "#d98a68", bevel=0.02)
    for sx in (-1, 1):                                                         # esquinas crema de sillares
        for sy in (-1, 1):
            for j in range(11):
                w = 1.15 if j % 2 else 0.8
                k.box((w, 0.7, 0.9), (sx * (3.22 - w / 2), sy * 2.5, 4.05 + j * 0.98), CR if j % 2 else CR2, bevel=0.05)
    k.box((7.0, 6.2, 0.4), (0, 0, 14.2), CR2, bevel=0.05)                      # cornisa
    k.box((7.8, 7.0, 0.45), (0, 0, 14.6), CR, bevel=0.06)
    for i in range(7):
        k.box((0.36, 0.5, 0.4), (-2.85 + i * 0.95, 3.2, 14.15), CR, bevel=0.03)
    k.box((2.5, 0.3, 3.5), (0, 3.1, 2.6), CR, bevel=0.05)                      # puerta con arco
    k.cyl(1.25, 0.3, (0, 3.1, 4.3), CR, rot=(90, 0, 0), sides=32)
    k.box((1.8, 0.34, 3.4), (0, 3.18, 2.5), "#5b3a1e", bevel=0.03)
    k.cyl(0.9, 0.34, (0, 3.18, 4.2), "#5b3a1e", rot=(90, 0, 0), sides=32)
    k.box((0.07, 0.4, 4.2), (0, 3.18, 2.9), "#3b2512", bevel=0)
    for sx in (-1, 1):
        k.ball(0.11, (sx * 0.25, 3.4, 2.5), OR)
        k.box((0.5, 0.45, 0.8), (sx * 2.2, 3.35, 3.6), "#fff0b0", emit=2.0, bevel=0.06)
        k.box((0.62, 0.55, 0.14), (sx * 2.2, 3.35, 4.07), "#23262e", bevel=0.03)
    k.cyl(3.05, 0.3, (0, 2.68, 10.4), CR, rot=(90, 0, 0), sides=48, bevel=0.06)     # marco del reloj
    k.box((7.2, 6.4, 0.35), (0, 0, 15.0), CR2, bevel=0.04)                     # campanario: piso, baranda, columnas y arcos
    for sy in (-1, 1):
        k.box((5.6, 0.16, 0.2), (0, sy * 2.75, 16.1), CR, bevel=0.03)
        for i in range(8):
            k.box((0.18, 0.16, 0.95), (-2.1 + i * 0.6, sy * 2.75, 15.6), CR, bevel=0.02)
    for sx in (-1, 1):
        k.box((0.16, 4.8, 0.2), (sx * 3.05, 0, 16.1), CR, bevel=0.03)
        for sy in (-1, 1):
            k.box((0.95, 0.95, 5.6), (sx * 2.85, sy * 2.5, 17.9), CR, bevel=0.05)
            k.box((1.2, 1.2, 0.35), (sx * 2.85, sy * 2.5, 15.3), CR2, bevel=0.04)
            k.box((1.2, 1.2, 0.35), (sx * 2.85, sy * 2.5, 20.0), CR2, bevel=0.04)
            k.box((1.3, 0.5, 0.4), (sx * 2.05, sy * 2.6, 19.9), CR, rot=(0, sx * 45, 0), bevel=0.03)
    k.box((6.0, 0.5, 0.5), (0, 0, 19.9), "#6b4220", bevel=0.05)                # viga de la campana
    k.box((4.6, 3.8, 0.12), (0, 0, 20.32), "#ffe39a", emit=1.6, bevel=0)      # luz cálida de adentro
    k.box((7.4, 6.6, 0.5), (0, 0, 20.6), CR, bevel=0.06)                       # techo de dos caídas de punta alta
    k.box((8.0, 7.2, 0.3), (0, 0, 20.98), CR2, bevel=0.05)
    k.cyl(5.5, 1.6, (0, 0, 21.9), "#35558f", r2=3.5, sides=4, rot=(0, 0, 45), bevel=0)
    k.cyl(3.5, 4.4, (0, 0, 24.9), "#3f66ab", r2=0.12, sides=4, rot=(0, 0, 45), bevel=0)
    k.ball(0.42, (0, 0, 27.2), OR)
    k.box((0.14, 0.14, 3.2), (0, 0, 28.7), "#23262e", bevel=0)
    k.box((2.1, 0.08, 1.2), (1.1, 0, 29.6), "#d33a35", bevel=0)
    _reloj(k, 10.4, 2.6, h, m, 2.8)


def campana_torre(k):
    """La campana dorada: el origen es el eje del que cuelga."""
    OR, OS = "#f2b91d", "#c98a10"
    k.box((1.5, 0.7, 0.4), (0, 0, 0), "#6b4220", bevel=0.05)
    k.cyl(0.32, 0.5, (0, 0, -0.35), OS, sides=20)
    k.cyl(0.95, 0.35, (0, 0, -0.72), OR, r2=0.45, sides=40, rough=0.25, emit=0.12, bevel=0.05)
    k.cyl(1.25, 1.2, (0, 0, -1.48), OR, r2=0.95, sides=40, rough=0.25, emit=0.12, bevel=0.02)
    k.cyl(1.85, 0.95, (0, 0, -2.52), OR, r2=1.25, sides=40, rough=0.25, emit=0.12, bevel=0.02)
    k.torus(1.27, 0.09, (0, 0, -2.05), OS, seg=40)
    k.torus(1.82, 0.16, (0, 0, -3.0), OS, seg=40)
    k.cyl(0.09, 1.6, (0, 0, -2.6), "#6b4a12", sides=12)
    k.ball(0.42, (0, 0, -3.45), OS)


def reloj_torre(k):
    _torre(k, 0, 0)


def reloj_torre_antes(k):
    _torre(k, -4, -30)


def _remolino(nombre, cols):
    """Material del centro del portal: niebla que gira en espiral y brilla."""
    m = bpy.data.materials.get(nombre)
    if m:
        return m
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes.new, nt.links.new
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc, ln, mu, ro, no, ad, ra = N("ShaderNodeTexCoord"), N("ShaderNodeVectorMath"), N("ShaderNodeMath"), N("ShaderNodeVectorRotate"), N("ShaderNodeTexNoise"), N("ShaderNodeMath"), N("ShaderNodeValToRGB")
    ln.operation, mu.operation, ad.operation = "LENGTH", "MULTIPLY", "MULTIPLY_ADD"
    mu.inputs[1].default_value = 1.5                              # cuánto se enrosca
    ro.rotation_type = "Z_AXIS"
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.25, 3.0
    L(tc.outputs["Object"], ln.inputs[0])
    L(ln.outputs["Value"], mu.inputs[0])
    L(tc.outputs["Object"], ro.inputs["Vector"])
    L(mu.outputs[0], ro.inputs["Angle"])
    L(ro.outputs["Vector"], no.inputs["Vector"])
    L(ln.outputs["Value"], ad.inputs[0])                          # más claro en el centro
    ad.inputs[1].default_value = -0.10
    L(no.outputs["Fac"], ad.inputs[2])
    L(ad.outputs[0], ra.inputs["Fac"])
    e = ra.color_ramp.elements
    lin = lambda h: tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)) + (1,)
    e[0].position, e[0].color = 0.16, lin(cols[0])
    e[1].position, e[1].color = 0.62, lin(cols[2])
    ra.color_ramp.elements.new(0.38).color = lin(cols[1])
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    L(ra.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.3
    return m


def _portal(k, c1, c3, cols, seed):
    """Portal mágico redondo, parado: centro en z = 3.6, radio 3.2, mira a +y; gira solo y larga chispas."""
    r = random.Random(seed)
    for vel, parte in ((55, "centro"), (-170, "chispas"), (90, "chispas2")):
        g = bpy.data.objects.new("portal_" + parte, None)
        bpy.context.scene.collection.objects.link(g)
        g.parent, g.location = k.root, (0, 0, 3.6)
        obs = []
        if parte == "centro":
            o = k.cyl(3.15, 0.06, (0, -0.10, 0), c1, rot=(-90, 0, 0), sides=64, bevel=0)
            o.data.materials[0] = _remolino("remolino%d" % seed, cols)
            obs.append(o)
        else:
            dos = parte == "chispas2"
            obs.append(k.torus(3.18 if dos else 3.3, 0.07 if dos else 0.13, (0, 0.05, 0), c3 if dos else c1, rot=(90, 0, 0), seg=64, emit=2.5))
            for i in range(60 if dos else 120):                   # chispas finas que salen de costado, como un esmeril
                a, L = r.uniform(0, 2 * math.pi), r.uniform(0.25, 1.0) * (0.8 if dos else 1.2)
                R = 3.25 + r.random() ** 2 * 0.75
                w = r.uniform(0.03, 0.075)
                obs.append(k.box((L, w, w), (R * math.cos(a), r.uniform(-0.2, 0.5), R * math.sin(a)), c3 if r.random() < 0.35 else c1, rot=(0, -math.degrees(a) + 90 + (1 if dos else -1) * r.uniform(5, 28), 0), emit=3.0, bevel=0))
        for o in obs:
            o.parent = g
        for f in range(1, 262, 20):
            g.rotation_euler = (0, math.radians(vel * (f - 1) / 24), 0)
            g.keyframe_insert("rotation_euler", frame=f)
        for fc in S_fcurves(g):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def S_fcurves(o):
    a = o.animation_data.action
    if hasattr(a, "fcurves"):
        return list(a.fcurves)
    return [fc for ly in a.layers for st in ly.strips for bag in st.channelbags for fc in bag.fcurves]


def portal_azul(k):
    _portal(k, "#1e90ff", "#a5f3fc", ("#050a30", "#1546c8", "#8fe9ff"), 1)


def portal_dorado(k):
    _portal(k, "#ff9d14", "#fff1a8", ("#2a0a02", "#c2500a", "#ffe08a"), 2)


def pelo_siete(k):
    """Pelo negro corto con jopo (va en "Head", base en el mentón)."""
    c = "#1b1413"
    k.box((1.32, 1.3, 0.42), (0, -0.03, 1.22), c, bevel=0.14)
    k.box((1.34, 0.42, 0.75), (0, -0.50, 0.88), c, bevel=0.12)
    for s in (-1, 1):
        k.box((0.14, 0.7, 0.42), (s * 0.62, -0.18, 0.92), c, bevel=0.05)
    for i in range(5):
        k.box((0.24, 0.62, 0.40), (-0.5 + i * 0.25, 0.40, 1.40), c, rot=(28, 0, 0), bevel=0.08)


def pelo_diez(k):
    """Pelo castaño peinado al costado."""
    c = "#6b3f1d"
    k.box((1.34, 1.34, 0.46), (0, -0.02, 1.22), c, bevel=0.18)
    k.box((1.36, 0.45, 0.85), (0, -0.50, 0.84), c, bevel=0.14)
    for s in (-1, 1):
        k.box((0.15, 0.8, 0.5), (s * 0.62, -0.14, 0.90), c, bevel=0.05)
    for i in range(4):
        k.box((0.46, 0.34, 0.30), (-0.42 + i * 0.28, 0.60, 1.16 + 0.03 * i), c, rot=(0, 24, 0), bevel=0.1)


# ---- memes "leyenda" (cuerpos en herramientas/make_leyendas.py). En "Head" la base es el mentón; en "Torso", la cintura; en un brazo, la mano. Frente = +y
def cabeza_palo(k):
    """Tronco alto con ojos saltones, nariz y boca (Tung Tung hecho a la manera del pueblo)."""
    m, o, l = "#b9814a", "#8a5a2c", "#d6a468"
    k.cyl(0.80, 2.5, (0, 0, 1.15), m, sides=28, rough=0.8, bevel=0.1)
    k.sphere(0.80, (0, 0, 2.40), m, scale=(1, 1, 0.42), rough=0.8)
    for z in (0.02, 0.62, 2.32):
        k.torus(0.80, 0.03, (0, 0, z), o, rough=0.9)
    for i in range(9):
        a = math.radians(115 + i * 38)
        k.box((0.05, 0.05, 1.7), (0.785 * math.cos(a), 0.785 * math.sin(a), 1.25), o, rot=(0, 0, math.degrees(a)), bevel=0.01)
    for s in (-1, 1):
        k.ball(0.27, (s * 0.30, 0.66, 1.72), "#ffffff", rough=0.2)
        k.ball(0.13, (s * 0.29, 0.86, 1.72), "#141414", rough=0.15)
        k.box((0.46, 0.12, 0.10), (s * 0.32, 0.78, 2.08), o, rot=(0, s * -14, 0), bevel=0.03)
    k.box((0.20, 0.42, 0.44), (0, 0.88, 1.34), l, rot=(-10, 0, 0), bevel=0.08)
    k.box((0.72, 0.10, 0.20), (0, 0.76, 0.86), "#3a1c10", bevel=0.05)
    k.box((0.60, 0.06, 0.07), (0, 0.81, 0.92), "#fff6e0", bevel=0.01)


def bate_palo(k):
    k.cyl(0.13, 1.5, (0, 0.55, 0.10), "#8a5a2c", rot=(-90, 0, 0), rough=0.8)
    k.cyl(0.17, 1.9, (0, 2.10, 0.10), "#a26c38", rot=(-90, 0, 0), r2=0.32, rough=0.8, bevel=0.05)


def bate(k):
    k.cyl(0.10, 1.4, (0, 0.55, 0.10), "#e2b77a", rot=(-90, 0, 0), rough=0.4)
    k.cyl(0.14, 1.9, (0, 2.10, 0.10), "#f0c88a", rot=(-90, 0, 0), r2=0.27, rough=0.4, bevel=0.05)
    k.cyl(0.17, 0.12, (0, -0.16, 0.10), "#c98f4d", rot=(-90, 0, 0))


def cabeza_giga(k):
    """Mandíbula cuadrada enorme, barba corta y pelo peinado para atrás, todo en gris."""
    p, b, n = "#b9b9bb", "#6d6d72", "#1d1d20"
    k.box((1.28, 1.20, 1.10), (0, 0, 0.72), p, bevel=0.10)
    k.box((1.60, 1.24, 0.60), (0, 0.06, 0.12), "#a6a6aa", bevel=0.14)                       # mandíbula de ladrillo, con sombra de barba
    k.box((0.84, 0.26, 0.40), (0, 0.66, -0.06), "#b4b4b8", bevel=0.10)
    k.box((0.05, 0.05, 0.22), (0, 0.79, -0.06), b, bevel=0.01)
    k.box((0.62, 0.08, 0.10), (0, 0.67, 0.30), "#3c3c42", rot=(0, 7, 0), bevel=0.02)
    k.box((0.24, 0.30, 0.40), (0, 0.66, 0.66), "#c6c6c8", bevel=0.05)
    for s in (-1, 1):
        k.box((0.34, 0.08, 0.09), (s * 0.32, 0.61, 0.82), "#f4f4f4", bevel=0.01)
        k.box((0.12, 0.10, 0.09), (s * 0.30, 0.62, 0.82), "#111113", bevel=0.01)
        k.box((0.50, 0.20, 0.12), (s * 0.34, 0.62, 0.97), n, rot=(0, s * -9, 0), bevel=0.03)
        k.box((0.30, 0.22, 0.16), (s * 0.52, 0.52, 0.48), "#cacacc", rot=(0, s * 24, 0), bevel=0.05)
        k.box((0.10, 0.75, 0.62), (s * 0.66, -0.12, 0.84), n, bevel=0.04)
    k.box((1.36, 1.34, 0.36), (0, -0.06, 1.38), n, bevel=0.14)
    for i in range(6):
        k.box((0.22, 1.20, 0.18), (-0.55 + 0.22 * i, 0.02, 1.58 + 0.03 * (i % 2)), "#2b2b30", rot=(9, 0, 0), bevel=0.06)
    k.box((1.34, 0.36, 0.9), (0, -0.52, 0.86), n, bevel=0.1)


def musculos(k):
    p = "#bfbfc1"
    for s in (-1, 1):
        k.box((0.98, 0.42, 0.74), (s * 0.51, 0.52, 1.50), p, bevel=0.16)
        k.box((0.66, 0.80, 0.42), (s * 0.62, 0, 2.02), p, rot=(0, s * 16, 0), bevel=0.15)
        k.box((0.42, 0.86, 1.10), (s * 0.98, -0.12, 1.26), "#adadb0", rot=(0, s * 12, 0), bevel=0.14)


def biceps(k):
    p = "#bfbfc1"
    k.sphere(0.80, (0, 0, 1.62), p, scale=(0.92, 0.86, 0.74))
    k.sphere(0.66, (0, 0.14, 1.05), p, scale=(0.94, 0.98, 0.86))
    k.sphere(0.60, (0, 0, 0.45), "#b4b4b7", scale=(0.98, 0.98, 0.80))


def _ojitos(k, x, z, y=0.36, r=0.19, dx=0.24):
    for s in (-1, 1):
        k.ball(r, (x + s * dx, y, z), "#ffffff", rough=0.2)
        k.ball(r * 0.52, (x + s * dx, y + r * 0.72, z), "#141414", rough=0.15)


def cabeza_6(k):
    """El 6 del "67": número gordo con ojitos (la cabeza del muñeco es diminuta y queda adentro)."""
    c = "#2f80ff"
    k.torus(0.72, 0.34, (0, 0, 0.98), c, rot=(90, 0, 0), seg=48, ring=16, rough=0.3)
    for i in range(22):                                          # el rabito: sube por la izquierda de quien mira y termina arriba a la derecha
        u = i / 21
        k.ball(0.34, (0.72 - 1.25 * u ** 2.2, 0, 1.0 + 1.75 * math.sin(u * math.pi / 2)), c, rough=0.3)
    _ojitos(k, 0.10, 1.74, 0.36, 0.22, 0.26)
    k.box((0.50, 0.10, 0.11), (0, 0.36, 0.30), "#10264f", bevel=0.03)


def cabeza_7(k):
    """El 7 del "67"."""
    c = "#ff8a1f"
    k.box((2.10, 0.68, 0.66), (0, 0, 2.55), c, bevel=0.2, rough=0.3)
    k.box((0.70, 0.66, 2.75), (-0.22, 0, 1.36), c, rot=(0, -23, 0), bevel=0.2, rough=0.3)
    _ojitos(k, 0.10, 2.60, 0.38, 0.22, 0.28)
    k.box((0.36, 0.10, 0.11), (-0.42, 0.36, 1.90), "#5a2a05", bevel=0.03)


def gorra_dictador(k):
    """Gorra militar, anteojos de aviador y charreteras: el futbolista dictador (inventado)."""
    v, o, n = "#4d5b31", "#ffcf3f", "#15151a"
    k.cyl(0.70, 0.34, (0, 0, 1.16), n, sides=32, bevel=0.04)
    k.cyl(0.72, 0.42, (0, 0.03, 1.50), v, r2=1.02, sides=32, rot=(6, 0, 0), bevel=0.05)
    k.cyl(1.02, 0.12, (0, 0.03, 1.75), v, sides=32, rot=(6, 0, 0), bevel=0.05)
    k.torus(0.71, 0.05, (0, 0, 1.30), o, emit=0.15)
    k.box((1.06, 0.62, 0.09), (0, 0.78, 1.02), n, rot=(-16, 0, 0), rough=0.15, bevel=0.04)
    k.ball(0.20, (0, 0.88, 1.52), "#f8f8f8", rough=0.3)
    for a in (0, 72, 144, 216, 288):
        k.ball(0.055, (0.12 * math.cos(math.radians(a + 90)), 1.06, 1.52 + 0.12 * math.sin(math.radians(a + 90))), n)
    k.box((1.24, 0.06, 0.05), (0, 0.64, 0.86), o)
    for s in (-1, 1):
        k.sphere(0.27, (s * 0.30, 0.66, 0.72), "#0c0c10", scale=(1, 0.32, 0.84), rough=0.08)
        k.box((0.05, 0.7, 0.05), (s * 0.64, 0.30, 0.86), o)
    k.box((0.40, 0.05, 0.07), (0, 0.63, 0.28), "#3a1c14", rot=(0, 7, 0), bevel=0.02)


def medallas(k):
    o = "#ffcf3f"
    for s in (-1, 1):
        k.box((0.72, 1.12, 0.16), (s * 1.12, 0, 2.06), o, bevel=0.05, emit=0.1)
        for i in range(6):
            k.box((0.09, 0.09, 0.30), (s * 1.46, -0.46 + i * 0.184, 1.90), "#e8b020", bevel=0.02)
    for i in range(3):
        for j in range(2):
            x, z = 0.34 + i * 0.27, 1.62 - j * 0.46
            k.box((0.18, 0.06, 0.16), (x, 0.53, z), ("#c1121f", "#1d4ed8", "#ffffff")[(i + j) % 3], bevel=0.01)
            k.cyl(0.11, 0.06, (x, 0.55, z - 0.17), o, rot=(90, 0, 0), emit=0.15)


def cabeza_cheems(k):
    """Shiba con cara de pícaro."""
    c, w, n = "#dfa45c", "#f7e6c8", "#1a1412"
    k.sphere(0.92, (0, 0, 0.86), c, scale=(1.05, 0.95, 0.96), rough=0.8)
    for s in (-1, 1):
        k.sphere(0.50, (s * 0.42, 0.50, 0.58), w, scale=(1, 0.8, 0.86), rough=0.8)
        k.cyl(0.36, 0.72, (s * 0.58, -0.02, 1.76), c, r2=0.04, sides=4, rot=(0, s * 14, 45), rough=0.8, bevel=0.03)
        k.cyl(0.21, 0.44, (s * 0.57, 0.17, 1.70), "#f2b8a0", r2=0.03, sides=4, rot=(-8, s * 14, 45), rough=0.8, bevel=0.02)
        k.sphere(0.17, (s * 0.36, 0.80, 1.06), "#ffffff", scale=(1.15, 0.5, 0.72), rough=0.2)
        k.ball(0.10, (s * 0.36 + 0.07, 0.86, 1.05), n, rough=0.1)
        k.box((0.42, 0.16, 0.13), (s * 0.36, 0.80, 1.20), c, rot=(-20, s * 6, 0), bevel=0.05, rough=0.8)
        k.sphere(0.13, (s * 0.30, 0.72, 1.42), w, scale=(1.2, 0.5, 0.7), rough=0.8)
    k.sphere(0.40, (0, 0.86, 0.66), w, scale=(1, 0.95, 0.72), rough=0.8)
    k.sphere(0.14, (0, 1.24, 0.80), n, scale=(1.2, 0.8, 0.8), rough=0.15)
    k.box((0.44, 0.06, 0.06), (0.06, 1.16, 0.52), n, rot=(0, -12, 0), bevel=0.02)


def cola_cheems(k):
    for i in range(8):
        a = math.radians(-60 + i * 38)
        k.ball(0.27 - 0.012 * i, (0, -0.85 - 0.34 * math.cos(a), 0.75 + 0.34 * math.sin(a)), "#dfa45c" if i < 6 else "#f7e6c8", rough=0.8)


def poste(k):
    k.cyl(0.28, 8.4, (0, 0, 4.2), "#374151", sides=20)
    k.cyl(0.5, 0.5, (0, 0, 0.25), "#1f2937", sides=20)
    k.box((0.24, 1.6, 0.2), (0, 0.6, 8.3), "#374151")
    k.box((0.7, 1.0, 0.3), (0, 1.3, 8.15), "#fff3b0", emit=2.0)


def mesa_rota(k):
    """The mayor's desk snapped in two: a V with the crack in the middle."""
    for s in (-1, 1):
        k.box((2.9, 2.4, 0.3), (s * 1.6, 0, 1.15), "#8a5a2b", rot=(0, -s * 38, 0), bevel=0.06)
        k.box((2.5, 0.16, 1.5), (s * 1.75, 1.0, 0.75), "#b91c1c", rot=(0, -s * 38, 0), bevel=0.02)
        k.box((0.24, 2.0, 1.9), (s * 2.7, 0, 0.95), "#6b4220", bevel=0.03)
    for i, (x, y, r) in enumerate(((0.3, 1.9, 20), (-0.7, 2.3, 70), (1.2, 2.2, -35), (-1.5, 1.8, 10))):
        k.box((0.8, 0.2, 0.12), (x, y, 0.08), "#a16b3a", rot=(0, 0, r), bevel=0)


def bisturi(k):
    k.box((0.2, 1.1, 0.14), (0, -0.2, 0.07), "#38bdf8", bevel=0.03)
    k.box((0.07, 0.8, 0.24), (0, 0.7, 0.1), "#f1f5f9", rough=0.15, bevel=0.0)


def pozo_pared(k):
    """Walls of the void rushing past: a tube of radius 24 with ledges, 200 tall (moved with a path)."""
    rng = random.Random(2)
    cols = ("#5b3f8f", "#4a3380", "#6d4aa8", "#3d2a6b")
    n = 20
    for j in range(34):
        z = j * 6.0
        for i in range(n):
            a = 2 * math.pi * i / n
            d = rng.uniform(0.0, 4.5)
            k.box((9.0, 7.0, 6.2), ((26 + d) * math.cos(a), (26 + d) * math.sin(a), z), cols[rng.randrange(4)], rot=(0, 0, math.degrees(a) + 90), rough=0.9, bevel=0.0)
        if j % 3 == 0:
            a = rng.uniform(0, 6.28)
            k.box((1.0, 0.4, 1.6), (22.3 * math.cos(a), 22.3 * math.sin(a), z), "#c4b5fd", rot=(0, 0, math.degrees(a) + 90), emit=2.0, bevel=0.0)


def luz_rayo(k):
    k.box((0.08, 0.08, 7.0), (0, 0, 0), "#e9d5ff", emit=2.2, bevel=0.0)


# ---------------------------------------------------------------- the stealing snowmen (Christmas Eve, 2026-12-23)

def _gorro(k, r, loc, c="#e11d48"):
    x, y, z = loc
    k.cyl(r * 1.02, r * 0.5, (x, y, z + r * 0.25), "#ffffff", bevel=r * 0.12)
    k.cyl(r * 0.96, r * 0.95, (x, y, z + r * 0.9), c, r2=r * 0.45, bevel=r * 0.1)
    k.ball(r * 0.36, (x, y, z + r * 1.55), "#ffffff")


def _bufanda(k, r, loc, tail, c="#16a34a", c2="#facc15"):
    x, y, z = loc
    k.torus(r, r * 0.24, (x, y, z), c)
    for i in range(4):
        k.box((r * 0.5, r * 0.16, tail / 4 + 0.01), (x + r * 0.5, y + r * 1.16, z - tail * (i + 0.5) / 4), c2 if i % 2 else c, bevel=0.03)


def _cara_pacu(k, w, loc):
    """A sheet of paper with Pacu's face drawn on it."""
    x, y, z = loc
    k.box((w, 0.05, w * 0.95), (x, y, z), "#ffffff", bevel=0.02)
    for s in (-1, 1):
        k.torus(w * 0.17, w * 0.018, (x + s * w * 0.2, y + 0.05, z + w * 0.08), "#111111", rot=(90, 0, 0))
        k.ball(w * 0.045, (x + s * w * 0.17, y + 0.05, z + w * 0.06), "#111111")
        k.box((w * 0.07, 0.03, w * 0.16), (x + s * w * 0.42, y + 0.03, z + w * 0.42), "#facc15", rot=(0, 45 * s, 0), bevel=0)
    k.box((w * 0.34, 0.04, w * 0.035), (x, y + 0.04, z - w * 0.24), "#111111", bevel=0)
    for s in (-1, 1):
        k.box((w * 0.12, 0.04, w * 0.035), (x + s * w * 0.2, y + 0.04, z - w * 0.205), "#111111", rot=(0, -s * 40, 0), bevel=0)


def _pantalones(k, r, loc, h):
    """Pacu's white shorts with red hearts, pulled up around a snowman."""
    x, y, z = loc
    k.cyl(r * 1.45, h, (x, y, z + h / 2), "#ffffff", r2=r * 1.2, bevel=0.05)
    k.cyl(r * 1.24, h * 0.14, (x, y, z + h * 0.97), "#cbd5e1", bevel=0.03)
    for j, zz in enumerate((0.24, 0.52, 0.78)):
        for i in range(12):
            a = math.radians(i * 30 + (15 if j % 2 else 0))
            rr = r * (1.45 - 0.25 * zz) + 0.02
            px, py = x + math.sin(a) * rr, y + math.cos(a) * rr
            d = -math.degrees(a)
            for s in (-1, 1):
                k.box((h * 0.075, 0.05, h * 0.13), (px + math.cos(a) * s * h * 0.026, py - math.sin(a) * s * h * 0.026, z + h * zz), "#dc2626", rot=(0, s * 40, d), bevel=0)


def _carta(k, u, loc):
    import sets_school
    x, y, z = loc
    k.box((2.9 * u, 0.06, 1.9 * u), (x, y, z), "#fffdf5", bevel=0.02)
    for body, dz, size, c in (("NUNCA ME", 0.42, 0.5, "#1f2937"), ("INVITARON", -0.08, 0.5, "#1f2937"), ("A CENAR", -0.58, 0.5, "#dc2626")):
        t = sets_school.text(body, (x, y + 0.06, z + (dz - 0.05) * u), size * u, c, extrude=0.01)
        t.parent = k.root


def gorro(k):
    _gorro(k, 0.78, (0, 0, 0.82))


def bufanda(k):
    _bufanda(k, 0.72, (0, 0, 1.95), 1.5)


def bota(k):
    k.box((1.12, 1.12, 1.05), (0, 0, 0.55), "#92400e", bevel=0.08)
    k.box((1.14, 1.5, 0.45), (0, 0.18, 0.24), "#92400e", bevel=0.12)
    k.box((1.2, 1.2, 0.28), (0, 0, 1.12), "#fff7ed", bevel=0.1)


def abrigo(k):
    c = "#f97316"
    for i in range(4):
        k.box((2.2, 1.24, 0.53), (0, 0, 0.28 + i * 0.5), c, bevel=0.14)
    k.box((0.08, 0.05, 2.0), (0, 0.63, 1.0), "#1f2937", bevel=0)


def manga(k):
    for i in range(3):
        k.box((1.14, 1.14, 0.52), (0, 0, 0.6 + i * 0.5), "#f97316", bevel=0.14)


def papel_carta(k):
    _carta(k, 1.0, (0, 0, 1.0))


def helado(k):
    k.cyl(0.42, 0.5, (0, 0, 0.27), "#38bdf8", r2=0.62)
    for x, y, z, c in ((-0.25, 0, 0.66, "#f9a8d4"), (0.27, 0.05, 0.66, "#fef3c7"), (0, 0, 1.02, "#a7f3d0")):
        k.ball(0.36, (x, y, z), c)
    k.ball(0.12, (0, 0, 1.4), "#dc2626")


def marco_ventana(k):
    """A window frame right in front of the lens side of someone (seen from the snowy street)."""
    w, h = 6.4, 5.6
    for x in (-w / 2, 0, w / 2):
        k.box((0.4 if x else 0.16, 0.4, h), (x, 0, h / 2 + 1.0), "#ffffff")
    for z in (1.0, h + 1.0):
        k.box((w + 0.8, 0.5, 0.4), (0, 0, z), "#ffffff")
    k.box((w, 0.16, 0.16), (0, 0, h / 2 + 1.0), "#ffffff")
    k.box((w + 1.0, 0.9, 0.35), (0, 0.2, 1.35), "#f4f9ff", bevel=0.15)
    for s in (-1, 1):
        k.box((12, 0.3, 14), (s * (w / 2 + 6.2), -0.1, 5), "#9f3a2f", rough=0.8, bevel=0)
    k.box((w + 0.4, 0.3, 8), (0, -0.1, h + 5.2), "#9f3a2f", rough=0.8, bevel=0)
    k.box((w + 0.4, 0.3, 2), (0, -0.1, 0), "#9f3a2f", rough=0.8, bevel=0)
    for i in range(9):
        k.ball(0.16, (-w / 2 + i * w / 8, 0.35, h + 1.35 - 0.2 * (i % 2)), ("#ef4444", "#facc15", "#22c55e", "#3b82f6")[i % 4], emit=2.5)


def ventana_abierta(k):
    """The dining room window thrown open: night, snow blowing in."""
    k.box((4.8, 0.1, 4.2), (0, 0, 2.1), "#16224f", emit=0.5, bevel=0)
    for s in (-1, 1):
        for z in (0.1, 2.1, 4.1):
            k.box((2.4, 0.2, 0.22), (s * 3.0, 1.0, z), "#ffffff", rot=(0, 0, s * 58))
        for d in (0.0, 2.3):
            k.box((0.22, 0.2, 4.2), (s * (2.45 + d * 0.5), 0.1 + d * 0.85, 2.1), "#ffffff")
    k.box((5.6, 1.4, 0.4), (0, 0.6, -0.1), "#f4f9ff", bevel=0.18)
    import random
    r = random.Random(4)
    for i in range(70):
        y = r.uniform(0.2, 8.0)
        k.ball(r.uniform(0.05, 0.12), (r.uniform(-2.4, 2.4) * (1 + y * 0.12), y, r.uniform(0.0, 4.4)), "#ffffff", emit=0.8)


def regalos(k):
    for x, y, s, c, c2 in ((0, 0, 1.6, "#dc2626", "#facc15"), (1.7, 0.3, 1.2, "#16a34a", "#ffffff"), (-1.6, 0.4, 1.1, "#2563eb", "#facc15")):
        k.box((s, s, s), (x, y, s / 2), c, bevel=0.05)
        k.box((s * 1.02, s * 0.2, s * 1.02), (x, y, s / 2), c2, bevel=0)
        k.box((s * 0.2, s * 1.02, s * 1.02), (x, y, s / 2), c2, bevel=0)
        k.ball(s * 0.16, (x, y, s * 1.06), c2)


_JUNTOS = {}


def _junta(k, clave):
    """Une todas las piezas en una sola malla compartida (para poner muchísimas copias sin que pese)."""
    if clave not in _JUNTOS:
        dg = bpy.context.evaluated_depsgraph_get()
        dg.update()
        bm, mats = bmesh.new(), []
        for o in list(k.root.children):
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            me.transform(o.matrix_basis)
            m = o.data.materials[0]
            if m not in mats:
                mats.append(m)
            n = len(bm.faces)
            bm.from_mesh(me)
            bm.faces.ensure_lookup_table()
            for f in bm.faces[n:]:
                f.material_index = mats.index(m)
        me = bpy.data.meshes.new(clave)
        bm.to_mesh(me)
        bm.free()
        for m in mats:
            me.materials.append(m)
        _JUNTOS[clave] = me
    for o in list(k.root.children):
        bpy.data.objects.remove(o)
    o = bpy.data.objects.new(clave, _JUNTOS[clave])
    bpy.context.scene.collection.objects.link(o)
    o.parent = k.root


def diablito(k, alas=False):
    """Monstruito del ejército de la bestia: 3 studs de alto, mira a +y, brazos arriba, ojos de fuego."""
    clave = "diablito_alado" if alas else "diablito"
    if clave in _JUNTOS:
        return _junta(k, clave)
    c, c2, fu = "#4a1f3d", "#2c1226", "#ff7a1a"
    k.box((1.7, 1.3, 1.5), (0, 0, 1.45), c, bevel=0.3)
    k.box((1.1, 0.1, 0.8), (0, 0.62, 1.05), "#7a3350", bevel=0.05)
    for s in (-1, 1):
        k.box((0.5, 0.6, 0.75), (s * 0.45, 0.05, 0.37), c2, bevel=0.1)
        k.box((0.42, 0.42, 1.0), (s * 1.12, 0.15, 1.85), c, rot=(-25, s * 32, 0), bevel=0.1)
        for d in (-1, 0, 1):
            k.cyl(0.08, 0.32, (s * 1.42 + d * 0.13, 0.42, 2.42), "#f3e3c0", r2=0.0, sides=6, bevel=0)
        k.cyl(0.24, 0.85, (s * 0.62, 0, 2.5), "#f3e3c0", rot=(0, s * 26, 0), r2=0.02, sides=10, bevel=0)
        k.ball(0.27, (s * 0.38, 0.60, 1.82), fu, emit=3.0)
        k.ball(0.10, (s * 0.34, 0.84, 1.80), "#200808")
        k.box((0.62, 0.12, 0.16), (s * 0.40, 0.72, 2.10), c2, rot=(0, s * 24, 0), bevel=0.02)
        if alas:
            for i, (a, L) in enumerate(((62, 2.3), (28, 2.0), (-4, 1.5))):
                k.box((L, 0.08, 0.62), (s * (0.7 + L * 0.42), -0.6, 1.9 + (0.9, 0.35, -0.15)[i]), "#8a2438", rot=(0, -s * a * 0.6, 0), bevel=0)
    k.box((1.0, 0.1, 0.34), (0, 0.66, 1.32), "#1a0508", bevel=0.04)
    for x in (-0.36, -0.12, 0.12, 0.36):
        k.cyl(0.10, 0.22, (x, 0.74, 1.40), "#ffffff", rot=(180, 0, 0), r2=0.0, sides=6, bevel=0)
    k.cyl(0.13, 1.1, (0, -0.95, 0.95), c2, rot=(60, 0, 0), r2=0.05, sides=8, bevel=0)
    _junta(k, clave)


def diablito_alado(k):
    diablito(k, True)


def globos_abuela(k):
    """Manojo de globos con hilos: la abuela sube flotando."""
    for i, (x, y, z, c) in enumerate(((-1.5, 0, 6.6, "#ef4444"), (1.4, 0.1, 6.9, "#3b82f6"), (0, -0.5, 8.3, "#facc15"), (-0.9, 0.5, 9.4, "#22c55e"), (1.2, -0.3, 9.6, "#f472b6"))):
        k.sphere(1.15, (x, y, z), c, scale=(1, 1, 1.18), rough=0.25)
        k.cyl(0.03, z - 1.0, (x * 0.5, y * 0.5, (z - 1.0) / 2 + 0.6), "#f8fafc")


ROSA, ROSA2 = "#ff5fb0", "#d63a8c"


def _cara(k, cara, w, y, z):
    """Una cara de los personajes (assets/generated/faces) pegada delante de un objeto."""
    if cara in ("evil", "furious", "talk", "angry", "scream"):
        cara = "enojo_" + cara                                 # con las cejas de enojado
    img = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "generated", "faces", cara + ".png"), check_existing=True)
    me = bpy.data.meshes.new("cara_" + cara)
    h = w / 2
    me.from_pydata([(h, y, z - h), (-h, y, z - h), (-h, y, z + h), (h, y, z + h)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    m = bpy.data.materials.new("cara_" + cara)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    tx = m.node_tree.nodes.new("ShaderNodeTexImage")
    tx.image, tx.extension = img, "CLIP"
    m.node_tree.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    m.node_tree.links.new(tx.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.8
    m.surface_render_method = "DITHERED"
    me.materials.append(m)
    o = bpy.data.objects.new("cara_" + cara, me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = k.root


def _brillos(k, n, w, d, h, z0, s0=0):
    for i in range(n):
        a, b, c = (math.sin((i + s0) * 12.9898) * 43758.5) % 1, (math.sin((i + s0) * 78.233) * 12543.1) % 1, i % 4
        x, z = (a - 0.5) * w * 0.86, z0 + b * h
        pos = (x, d / 2 + 0.02, z) if c < 2 else ((1 if c == 2 else -1) * (w / 2 + 0.02), (a - 0.5) * d * 0.8, z)
        k.box((0.15, 0.05, 0.15) if c < 2 else (0.05, 0.15, 0.15), pos, ("#fff6c9", "#ffffff", "#ffd1ec")[i % 3], rot=(0, 45, 0) if c < 2 else (45, 0, 0), emit=2.4, bevel=0)


def pantalon_pierna(k):
    """Una pierna del pantalón vivo: el origen es la cadera."""
    k.box((1.24, 1.3, 2.7), (0, 0, -1.3), ROSA, rough=0.7, bevel=0.14)
    k.box((1.34, 1.4, 0.34), (0, 0, -2.6), ROSA2, rough=0.7, bevel=0.08)
    _brillos(k, 12, 1.24, 1.3, 2.2, -2.4, 40)


def _pantalon(k, cara):
    """Cuerpo del pantalón vivo: cadera con cara y cintura con botón (la cadera queda en z=0)."""
    k.box((2.6, 1.45, 2.3), (0, 0, 0.95), ROSA, rough=0.7, bevel=0.16)
    k.box((2.76, 1.6, 0.5), (0, 0, 2.15), ROSA2, rough=0.7, bevel=0.1)
    k.box((2.2, 1.1, 0.06), (0, 0, 2.41), "#5e123c", bevel=0)
    for x in (-0.95, 0.95):
        k.box((0.2, 1.7, 0.66), (x, 0, 2.15), ROSA, rough=0.7, bevel=0.04)
    k.cyl(0.2, 0.12, (0, 0.84, 2.15), "#ffd84d", rot=(90, 0, 0), rough=0.25)
    _brillos(k, 9, 2.6, 1.45, 0.4, 1.4); _brillos(k, 8, 2.6, 1.45, 2.0, 0.0, 20)
    if cara:
        _cara(k, cara, 2.35, 0.79, 0.78)


for _c in ("", "evil", "furious", "sus", "talk", "smug", "sleep", "angry", "scream", "neutral"):
    globals()["pantalon_" + (_c or "nada")] = (lambda c: lambda k: _pantalon(k, c))(_c)

CAJA, MONO = "#c81e2b", "#ffd84d"


def caja_regalo(k):
    """Caja de regalo abierta (hueca) de 4 de ancho y 3 de alto; la tapa va aparte."""
    k.box((4, 4, 0.2), (0, 0, 0.1), CAJA, bevel=0.03)
    for s in (-1, 1):
        k.box((4, 0.2, 3), (0, s * 1.9, 1.5), CAJA, bevel=0.03); k.box((0.2, 4, 3), (s * 1.9, 0, 1.5), CAJA, bevel=0.03)
        k.box((0.8, 0.06, 3.0), (0, s * 2.02, 1.5), MONO, bevel=0); k.box((0.06, 0.8, 3.0), (s * 2.02, 0, 1.5), MONO, bevel=0)


def caja_tapa(k):
    k.box((4.4, 4.4, 0.6), (0, 0, 0.3), "#a81420", bevel=0.05)
    k.box((0.8, 4.46, 0.64), (0, 0, 0.3), MONO, bevel=0); k.box((4.46, 0.8, 0.64), (0, 0, 0.3), MONO, bevel=0)
    for s in (-1, 1):
        k.torus(0.55, 0.17, (s * 0.6, 0, 0.95), MONO, rot=(90, 0, 0)); k.box((0.4, 0.3, 0.9), (s * 0.45, 0.45, 0.62), MONO, rot=(75, 0, s * 25), bevel=0.04)
    k.ball(0.32, (0, 0, 0.85), MONO)


def caja_viva(k):
    """Regalo enojado: cae encima de la gente y se la lleva."""
    k.box((4, 4, 3.4), (0, 0, 1.7), "#1f6fd6", bevel=0.05)
    k.box((4.3, 4.3, 0.7), (0, 0, 3.3), "#1857ad", bevel=0.05)
    k.box((0.8, 4.36, 0.74), (0, 0, 3.3), MONO, bevel=0); k.box((4.36, 0.8, 0.74), (0, 0, 3.3), MONO, bevel=0)
    k.box((0.06, 0.8, 3.0), (2.0, 0, 1.5), MONO, bevel=0); k.box((0.06, 0.8, 3.0), (-2.0, 0, 1.5), MONO, bevel=0)
    for s in (-1, 1):
        k.torus(0.6, 0.18, (s * 0.65, 0, 4.1), MONO, rot=(90, 0, 0))
    _cara(k, "furious", 3.3, 2.05, 1.4)


def _etiqueta(k, txt, col):
    import sets_school
    w = 0.62 * len(txt) + 0.9
    k.box((w, 0.12, 1.5), (0, 0, 0), "#fffbe6", bevel=0.1, emit=0.25); k.box((w, 0.13, 0.22), (0, 0, 0.64), col, bevel=0, emit=0.3)
    sets_school.text(txt, (0, 0.1, -0.1), 1.02, col, emit=0.3).parent = k.root


def etiqueta_099(k): _etiqueta(k, "$0,99", "#d3202f")
def etiqueta_2x1(k): _etiqueta(k, "2x1", "#d3202f")
def etiqueta_oferta(k): _etiqueta(k, "OFERTA", "#d3202f")


def sueter(k):
    """Suéter doblado y ofendido (el que hizo echar al alcalde)."""
    k.box((2.6, 1.0, 2.4), (0, 0, 1.2), "#2f9e44", rough=0.9, bevel=0.2)
    for s in (-1, 1):
        k.box((0.9, 0.9, 2.1), (s * 1.6, 0, 1.25), "#2b8a3e", rot=(0, s * -14, 0), rough=0.9, bevel=0.2)
    for i in range(6):
        k.box((0.3, 0.05, 0.3), (-1.0 + i * 0.4, 0.53, 0.45), ("#ffffff", "#e03131")[i % 2], rot=(0, 45, 0), bevel=0)
    k.box((1.5, 0.9, 0.4), (0, 0, 2.5), "#237032", rough=0.9, bevel=0.15)
    _cara(k, "furious", 1.9, 0.56, 1.45)


def _spinner(k, col, loc=(0, 0, 0), e=1.0, vel=430):
    """Spinner de 2017: mira a +y, centro en loc, radio 1.15*e; gira solo."""
    g = bpy.data.objects.new("spinner_giro", None)
    bpy.context.scene.collection.objects.link(g)
    g.parent, g.location = k.root, loc
    obs = [k.cyl(0.36 * e, 0.24 * e, (0, 0, 0), col, rot=(90, 0, 0)), k.cyl(0.24 * e, 0.34 * e, (0, 0, 0), "#e9edf3", rot=(90, 0, 0), rough=0.2)]
    for i in range(3):
        a = math.radians(90 + 120 * i)
        x, z = 0.72 * e * math.cos(a), 0.72 * e * math.sin(a)
        obs += [k.box((0.72 * e, 0.2 * e, 0.42 * e), (x / 2, 0, z / 2), col, rot=(0, -math.degrees(a), 0)), k.cyl(0.43 * e, 0.24 * e, (x, 0, z), col, rot=(90, 0, 0)),
                k.torus(0.25 * e, 0.06 * e, (x, 0.1 * e, z), "#f4f6fa", rot=(90, 0, 0), rough=0.2), k.cyl(0.19 * e, 0.28 * e, (x, 0, z), "#22252d", rot=(90, 0, 0))]
    for o in obs:
        o.parent = g
    for f in (1, 301):
        g.rotation_euler = (0, math.radians(vel * (f - 1) / 24), 0)
        g.keyframe_insert("rotation_euler", frame=f)
    for fc in S_fcurves(g):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


for _n, _c in dict(rojo="#ef2b3d", azul="#1f7bff", verde="#22c55e", amarillo="#ffc61a", violeta="#a24bff").items():
    globals()["spinner_" + _n] = (lambda c: lambda k: _spinner(k, c, e=0.8))(_c)


def perro_spinner(k):
    """Perro con un spinner en la boca."""
    import creatures
    creatures.dog(k, "#d79a55")
    _spinner(k, "#1f7bff", (0, 2.95, 1.6), 0.55)


def gorro_panadero(k):
    k.cyl(0.70, 0.62, (0, 0, 1.36), "#ffffff", sides=32, rough=0.8)
    for i in range(7):
        a = 2 * math.pi * i / 7
        k.ball(0.40, (0.46 * math.cos(a), 0.46 * math.sin(a), 1.92), "#ffffff", rough=0.9)
    k.ball(0.55, (0, 0, 2.1), "#ffffff", rough=0.9)
    k.box((1.0, 0.1, 0.14), (0, 0.66, -0.02), "#5b3a1e", bevel=0.03)              # bigote
    for s in (-1, 1):
        k.box((0.3, 0.1, 0.12), (s * 0.58, 0.66, 0.05), "#5b3a1e", rot=(0, -s * 32, 0), bevel=0.03)


def delantal(k):
    """Delantal de panadero, para el torso."""
    k.box((1.75, 0.1, 1.75), (0, 0.56, 0.85), "#ffffff", bevel=0.04, rough=0.9)
    k.box((0.8, 0.12, 0.5), (0, 0.60, 0.6), "#ffd89b", bevel=0.04)
    k.box((2.06, 1.08, 0.16), (0, 0, 0.75), "#f1f1f1", bevel=0.03)


def gorra_policia(k):
    n, v, o = "#10131c", "#1d3f8f", "#ffcf3f"
    k.cyl(0.70, 0.30, (0, 0, 1.16), n, sides=32, bevel=0.04)
    k.cyl(0.72, 0.40, (0, 0.03, 1.48), v, r2=1.0, sides=32, rot=(6, 0, 0), bevel=0.05)
    k.cyl(1.0, 0.12, (0, 0.03, 1.72), v, sides=32, rot=(6, 0, 0), bevel=0.05)
    k.box((1.06, 0.62, 0.09), (0, 0.78, 1.02), n, rot=(-16, 0, 0), rough=0.15, bevel=0.04)
    k.cyl(0.24, 0.1, (0, 0.90, 1.50), o, rot=(84, 0, 0), sides=6, rough=0.2)


def uniforme_policia(k):
    k.box((2.08, 1.08, 2.04), (0, 0, 1.0), "#1d3f8f", bevel=0.05, rough=0.8)
    k.box((2.12, 1.12, 0.26), (0, 0, 0.16), "#10131c", bevel=0.03)
    k.box((0.34, 0.1, 0.24), (0, 0.56, 0.16), "#ffcf3f", bevel=0.03)
    k.box((0.22, 0.08, 1.3), (0, 0.56, 1.25), "#10131c", bevel=0.02)
    k.cyl(0.22, 0.1, (0.55, 0.57, 1.4), "#ffcf3f", rot=(90, 0, 0), sides=6, rough=0.2)


def botella(k):
    """Botella de agua para el reto: 1.9 de alto."""
    k.cyl(0.36, 0.62, (0, 0, 0.32), "#3aa9ff", rough=0.15, emit=0.15)
    k.cyl(0.36, 0.66, (0, 0, 0.95), "#d6f1ff", rough=0.12)
    k.cyl(0.375, 0.42, (0, 0, 0.86), "#ff4d5e", bevel=0.0)
    k.cyl(0.36, 0.34, (0, 0, 1.44), "#d6f1ff", r2=0.15, rough=0.12)
    k.cyl(0.17, 0.2, (0, 0, 1.70), "#1f5fd6")


def _slime(k, w):
    """Slime estirado entre dos manos separadas w; centro en z = 0."""
    c = "#5dff3b"
    n = max(5, int(w * 5))
    for i in range(n + 1):
        u = i / n * 2 - 1
        r = 0.20 + 0.36 * abs(u) ** 2.2 + 0.24 / w
        z = -0.55 * w * 0.45 * (1 - u * u)
        k.sphere(r, (u * w / 2, 0, z), c, rough=0.08, emit=0.25)
        if i % 3 == 1:
            L = 0.35 + 0.25 * ((i * 7) % 3)
            k.cyl(0.10, L, (u * w / 2, 0, z - r - L / 2 + 0.08), c, rough=0.08, emit=0.25)
            k.ball(0.16, (u * w / 2, 0, z - r - L + 0.05), c, rough=0.08, emit=0.25)


SLIMES = (1.2, 1.7, 2.2, 2.7, 3.2, 3.7)
for _i, _w in enumerate(SLIMES):
    globals()["slime_%d" % _i] = (lambda w: lambda k: _slime(k, w))(_w)


def balde_slime(k):
    k.cyl(0.75, 1.1, (0, 0, 0.55), "#ff5fa8", r2=0.95)
    k.sphere(0.9, (0, 0, 1.1), "#5dff3b", scale=(1, 1, 0.5), rough=0.08, emit=0.25)
    for a, L in ((60, 0.7), (100, 0.45), (135, 0.8)):
        k.cyl(0.14, L, (0.9 * math.cos(math.radians(a)), 0.9 * math.sin(math.radians(a)), 1.05 - L / 2), "#5dff3b", rough=0.08, emit=0.25)


def _ficha(k, txt, x, z):
    import sets_school
    k.box((2.2, 0.5, 3.2), (x, 0, z), "#1c2440", bevel=0.12)
    k.box((2.0, 0.56, 3.0), (x, 0, z), "#fff7e0", bevel=0.10)
    sets_school.text(txt, (x, 0.32, z), 3.3, "#e11d48", emit=0.5).parent = k.root


def cartel_anio(k):
    """Cartel de Año Nuevo con el año en fichas: 2 0 _ 7 (la tercera ficha va aparte, en x = -1.2, z = 6.6). Mira a +y."""
    import sets_school
    k.box((10.6, 0.5, 6.4), (0, -0.35, 7.3), "#23356e", bevel=0.2)
    k.box((10.9, 0.4, 6.7), (0, -0.5, 7.3), "#ffcf3f", bevel=0.2, emit=0.2)
    for s in (-1, 1):
        k.box((0.6, 0.6, 10.4), (s * 4.6, -0.95, 5.2), "#8a5a30")
        for i in range(8):
            k.ball(0.2, (s * 5.25, 0.0, 4.4 + i * 0.83), "#fff2b0", emit=3.0)
    for i in range(13):
        for z in (4.2, 10.4):
            k.ball(0.2, (-4.8 + i * 0.8, 0.0, z), "#fff2b0", emit=3.0)
    sets_school.text("FELIZ", (0, 0, 9.35), 1.9, "#ffffff", emit=0.9).parent = k.root
    for t, x in (("2", 3.6), ("0", 1.2), ("7", -3.6)):
        _ficha(k, t, x, 6.6)


def ficha_2(k): _ficha(k, "2", 0, 0)
def ficha_1(k): _ficha(k, "1", 0, 0)
def ficha_0(k): _ficha(k, "0", 0, 0)


def nube_idea(k):
    """Globo de pensamiento (chato, mira a +y), centro en z = 0, 7 de ancho; adentro va el auto volador."""
    for x, z, r in ((0, 0, 2.3), (-1.9, 0.2, 1.7), (1.9, 0.1, 1.7), (-1.0, 1.2, 1.6), (1.1, 1.2, 1.6), (-1.0, -1.0, 1.5), (1.1, -1.0, 1.5)):
        k.sphere(r, (x, -1.0, z), "#ffffff", scale=(1, 0.18, 1), rough=0.9, emit=0.45)
    for x, z, r in ((0.8, -2.9, 0.42), (1.2, -3.7, 0.26)):
        k.sphere(r, (x, -1.0, z), "#ffffff", scale=(1, 0.4, 1), rough=0.9, emit=0.45)


def auto_volador(k):
    car(k)
    for x in (-4.4, 4.4):
        for y in (-2.0, 2.0):
            k.cyl(0.9, 1.6, (x, y, -0.5), "#ffd84d", r2=0.1, rot=(180, 0, 0), emit=2.5, bevel=0)
            k.cyl(0.55, 1.1, (x, y, -0.3), "#ff7a2a", r2=0.05, rot=(180, 0, 0), emit=3.0, bevel=0)
    for y in (-3.6, 3.6):
        k.box((4.0, 2.2, 0.25), (0.8, y, 1.9), "#ffffff", rot=(10 if y > 0 else -10, 0, 0))


def _anima(k, partes, fn, n=262, paso=2):
    """Cuelga las partes de un eje y lo anima: fn(cuadro) -> (rotación en grados, posición)."""
    g = bpy.data.objects.new("eje", None)
    bpy.context.scene.collection.objects.link(g)
    g.parent = k.root
    for f in range(1, n, paso):
        r, p = fn(f)
        g.rotation_euler, g.location = tuple(math.radians(a) for a in r), p
        g.keyframe_insert("rotation_euler", frame=f)
        g.keyframe_insert("location", frame=f)
    for o in partes:
        o.parent = g
    return g


def _arana(k, triste=False, rapido=1.0):
    """Araña gorda y simpática: 5.4 de ancho con las patas, mira a +y; las patas se mueven solas."""
    c, d = "#4b3aa8", "#33277a"
    k.sphere(1.45, (0, -1.3, 2.3), c, scale=(1, 1.05, 0.95), rough=0.8)
    for x, z, r in ((0, 3.45, .35), (-.75, 3.2, .25), (.75, 3.2, .25)):
        k.sphere(r, (x, -1.35, z + .1), "#ff7ac0", scale=(1, 1, .5), rough=0.8)
    k.sphere(1.15, (0, 0.55, 2.2), c, rough=0.8)
    for x, z, r in ((-.45, 2.55, .42), (.45, 2.55, .42), (-1.0, 2.75, .22), (1.0, 2.75, .22)):
        k.sphere(r, (x, 1.42 if r > .3 else 1.05, z), "#ffffff", rough=0.15)
        k.sphere(r * .5, (x * .94, (1.42 if r > .3 else 1.05) + r * .72, z - (.10 if triste else 0)), "#111111", rough=0.1)
    if triste:
        for s in (-1, 1):
            k.box((.62, .14, .15), (s * .5, 1.72, 3.1), d, rot=(0, s * 26, 0))
            for q, L in enumerate((.9, 1.3)):
                _anima(k, [k.sphere(.16, (0, 0, 0), "#5ec8ff", scale=(1, 1, 1.5), rough=0.05, emit=0.3)], lambda f, s=s, q=q: ((0, 0, 0), (s * (.5 + .1 * q), 1.85, 2.35 - ((f * .10 + q * 1.1) % 2.2))))
        k.torus(.32, .07, (0, 1.62, 1.45), "#1a1238", rot=(90, 0, 0)); k.box((.8, .5, .34), (0, 1.7, 1.24), c, bevel=.1)
    else:
        k.box((.9, .12, .3), (0, 1.62, 1.72), "#1a1238", bevel=.12)
        for s in (-1, 1):
            k.box((.18, .12, .3), (s * .22, 1.68, 1.62), "#ffffff", bevel=.03)
    for s in (-1, 1):
        for i in range(4):
            a = math.radians((-48, -14, 18, 50)[i])
            ux, uy = s * math.cos(a), math.sin(a)
            m, p = (ux * 2.0, uy * 2.0), (ux * 3.0, uy * 3.0)
            pa = [k.cyl(.20, 2.3, (ux * 1.25, uy * 1.25, .85), d, rot=(0, 62, math.degrees(math.atan2(uy, ux))), sides=10),
                  k.ball(.27, (ux * 2.2, uy * 2.2, 1.40), "#ff7ac0"),
                  k.cyl(.16, 3.3, (ux * 2.62, uy * 2.62, -.18), d, rot=(0, 166, math.degrees(math.atan2(uy, ux))), sides=10, r2=.10)]
            _anima(k, pa, lambda f, i=i, s=s: ((9 * math.sin(f * .42 * rapido + i * 2.2 + s), 0, 8 * math.cos(f * .42 * rapido + i * 2.2 + s)), (0, 0, 1.85)))


def arana(k): _arana(k)
def arana_triste(k): _arana(k, True, .4)


def profe_gallina(k):
    """El profe convertido en gallina: anteojos, pelo gris y corbata. 4.6 de alto, mira a +y."""
    b, w = "#fff8ec", "#efe2cc"
    k.sphere(1.35, (0, -.2, 1.95), b, scale=(1, 1.15, .95), rough=0.9)
    k.box((1.0, 1.0, 1.5), (0, .75, 3.0), b, bevel=.3, rough=0.9)
    k.box((1.25, 1.15, 1.15), (0, .85, 4.0), b, bevel=.3, rough=0.9)
    k.box((.46, .62, .30), (0, 1.62, 3.88), "#f39a1e", bevel=.08)
    k.box((.28, .2, .5), (0, 1.5, 3.5), "#e02f35", bevel=.09)
    for i, (x, z) in enumerate(((-.5, 4.55), (-.2, 4.75), (.15, 4.8), (.48, 4.6), (-.66, 4.25), (.66, 4.25))):
        k.box((.5, .8, .5), (x, .7, z), "#a6a6ab", rot=(20 * i, 30 * i, 25 * i), bevel=.08, rough=0.9)
    for s in (-1, 1):
        k.sphere(.25, (s * .33, 1.42, 4.12), "#ffffff", scale=(1, .5, 1), rough=.2); k.sphere(.11, (s * .30, 1.56, 4.12), "#111111")
        k.torus(.32, .055, (s * .34, 1.56, 4.12), "#22252d", rot=(90, 0, 0))
        k.cyl(.11, .95, (s * .45, .1, .45), "#f39a1e"); k.box((.6, .8, .14), (s * .45, .35, .07), "#f39a1e", bevel=.04)
        _anima(k, [k.box((.28, 1.7, 1.2), (s * .12, -.1, -.45), w, bevel=.12, rough=0.9)], lambda f, s=s: ((0, -s * (26 + 24 * math.sin(f * .9)), 0), (s * 1.25, -.1, 2.5)))
    k.box((.3, .12, .3), (0, 1.32, 3.05), "#1f2430", bevel=.03); k.box((.42, .12, 1.1), (0, 1.36, 2.4), "#1f2430", rot=(-6, 0, 0), bevel=.05)
    for i in (-1, 0, 1):
        k.box((.5, .3, 1.4), (i * .4, -1.65, 2.7), w, rot=(28, i * 16, 0), bevel=.1, rough=0.9)


def huevo(k):
    k.sphere(.52, (0, 0, .62), "#fff1da", scale=(1, 1, 1.28), rough=.35)


def torta(k):
    """Torta de cumpleaños con velitas: 2.6 de ancho."""
    k.cyl(1.35, .12, (0, 0, .06), "#ffffff")
    k.cyl(1.15, .85, (0, 0, .52), "#ff8fc4", sides=32); k.cyl(1.17, .22, (0, 0, .5), "#fff6e6", sides=32, bevel=0)
    k.cyl(.75, .7, (0, 0, 1.28), "#fff6e6", sides=32)
    for i in range(10):
        a = i * .628
        k.ball(.17, (1.02 * math.cos(a), 1.02 * math.sin(a), .97), "#ffffff"); k.ball(.12, (.66 * math.cos(a), .66 * math.sin(a), 1.66), ("#ef2b3d", "#1f7bff", "#ffc61a")[i % 3])
    for i in range(3):
        a = i * 2.09
        k.cyl(.07, .5, (.32 * math.cos(a), .32 * math.sin(a), 1.88), ("#1f7bff", "#22c55e", "#ef2b3d")[i]); k.sphere(.10, (.32 * math.cos(a), .32 * math.sin(a), 2.24), "#ffb52e", scale=(1, 1, 1.7), emit=3.0)


def gorrito(k):
    """Gorrito de cumpleaños, para la cabeza."""
    k.cyl(.62, 1.5, (0, 0, 1.92), "#ff3d8b", r2=.05, sides=28, rot=(0, 7, 0)); k.ball(.2, (.09, 0, 2.72), "#ffd84d", emit=.3)
    for i in range(7):
        a, u = i * 2.4, i / 7
        k.ball(.09, ((.58 - .5 * u) * math.cos(a) + .1 * u, (.58 - .5 * u) * math.sin(a), 1.3 + 1.2 * u), "#ffd84d")


def calzon_pierna(k):
    """Pierna sin pantalón: calzón a lunares arriba y piel abajo; tapa la pierna del personaje."""
    k.box((1.06, 1.06, 2.03), (0, 0, 1.0), "#f0c3a0", bevel=.03, rough=.8)
    k.box((1.12, 1.12, .95), (0, 0, 1.56), "#ffffff", bevel=.03, rough=.9)
    for x, z in ((-.28, 1.8), (.22, 1.62), (-.2, 1.35), (.3, 1.25)):
        k.cyl(.11, .04, (x, .57, z), "#ef2b3d", rot=(90, 0, 0), bevel=0)


def tobillo_pantalon(k):
    """Pantalón violeta caído, hecho un bollo en el tobillo."""
    for i, (r, z) in enumerate(((.78, .16), (.70, .42), (.62, .64))):
        k.torus(r * .82, .24, (0, .05, z), ("#3b1e78", "#2e1760")[i % 2], rot=(5 * i, -4 * i, 0), rough=.9)
    k.box((1.3, 1.3, .3), (0, .05, .2), "#2e1760", bevel=.1)


def lagrimas(k):
    """Chorros de lágrimas a los costados, para la cabeza."""
    for s in (-1, 1):
        for q in range(6):
            _anima(k, [k.sphere(.15, (0, 0, 0), "#5ec8ff", scale=(1, 1, 1.35), rough=0.05, emit=0.3)], lambda f, s=s, q=q: ((0, 0, 0), (lambda u: (s * (.28 + 1.5 * u), .72 + .25 * u, .72 + 1.5 * u - 3.4 * u * u))(((f * .055 + q / 6) % 1.0))), paso=1)


def plato_vacio(k):
    k.cyl(1.1, .14, (0, 0, .07), "#ffffff", r2=1.25, sides=32); k.cyl(.8, .04, (0, 0, .15), "#dfe8f5", sides=32, bevel=0)
    for x, y in ((.2, .1), (-.35, -.2), (.1, -.4)):
        k.ball(.07, (x, y, .2), "#b5712f")


from bromas3d import (arana, arana_triste, arana_gorrito, profe_gallina, huevo, torta, torta_fresa, gorrito, gorrito_color, lagrimas, calzon_pierna,  # noqa: E402
                      charco, confeti, tobillo_pantalon)

BUILDERS = {name: fn for name, fn in globals().items() if callable(fn) and name in (
    "controller mug knife soda toothbrush ticket remote remote_floor cookie pizza_slice homework homework_desk lamp "
    "lamp_broken mud cookie_jar plates_broken plate_stack tray pizza_box nest night_light console skateboard bike "
    "swing_set bleachers stairs marker pool_noodle oven_mitt mailbag microphone soccer_ball cereal_bowl wedding_arch "
    "rocking_chair shelf_photo sandbox slide jungle_gym exam_bed medical_cabinet maze_door maze_slab door_leaf "
    "statue_broken puddle fallen_slab map_paper map_stack map_pile pizza_box_open finish_ribbon "
    "pantalon_pierna pantalon_nada pantalon_evil pantalon_furious pantalon_sus pantalon_talk pantalon_smug pantalon_sleep pantalon_angry pantalon_scream pantalon_neutral "
    "caja_regalo caja_tapa caja_viva etiqueta_099 etiqueta_2x1 etiqueta_oferta sueter globos_abuela mic soup car window_broken glass_shard moving_box void_hole grieta zapatilla zapatilla_suelta zapato_azul puesto_zapatos sillon "
    "sillon_doble banquito bisturi pozo_pared luz_rayo gorro bufanda bota abrigo manga papel_carta helado marco_ventana "
    "ventana_abierta regalos mesa_alcalde basketball gorro_huss reloj_torre reloj_torre_antes campana_torre poste mesa_rota portal_azul portal_dorado pelo_siete pelo_diez "
    "spinner_rojo spinner_azul spinner_verde spinner_amarillo spinner_violeta perro_spinner gorro_panadero delantal gorra_policia uniforme_policia botella "
    "slime_0 slime_1 slime_2 slime_3 slime_4 slime_5 balde_slime cartel_anio ficha_0 ficha_1 ficha_2 nube_idea auto_volador "
    "arana_gorrito torta_fresa gorrito_color charco confeti arana arana_triste profe_gallina huevo torta gorrito calzon_pierna tobillo_pantalon lagrimas plato_vacio "
    "cabeza_palo bate_palo bate cabeza_giga musculos biceps cabeza_6 cabeza_7 gorra_dictador medallas cabeza_cheems cola_cheems diablito diablito_alado").split()}
import sillas3d  # noqa: E402
BUILDERS.update(sillas3d.BUILDERS)
import noquis3d  # noqa: E402
BUILDERS.update(noquis3d.BUILDERS)
import promesas3d  # noqa: E402
BUILDERS.update(promesas3d.BUILDERS)
import monstruos3d  # noqa: E402
BUILDERS.update(monstruos3d.BUILDERS)
import reyes3d  # noqa: E402
BUILDERS.update(reyes3d.BUILDERS)
import silbon3d  # noqa: E402
BUILDERS.update(silbon3d.BUILDERS)


def deshace(root, t0, t1, fps):
    """El meme se deshace en cuadraditos, de arriba para abajo, con el borde brillando (de t0 a t1)."""
    for o in root.children:
        m = o.data.materials[0]
        nt = m.node_tree
        N, L = nt.nodes, nt.links
        b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
        tx = next(n for n in N if n.type == "TEX_IMAGE")

        def M(op, *v):
            q = N.new("ShaderNodeMath")
            q.operation = op
            for i, x in enumerate(v):
                if isinstance(x, (int, float)):
                    q.inputs[i].default_value = x
                else:
                    L.new(x, q.inputs[i])
            return q.outputs[0]
        sn = N.new("ShaderNodeVectorMath")
        sn.operation = "SNAP"
        a = 2 * max(v.co.x for v in o.data.vertices)
        L.new(N.new("ShaderNodeTexCoord").outputs["UV"], sn.inputs[0])
        sn.inputs[1].default_value = (0.032 / a, 0.032, 1)
        wn, se, th = N.new("ShaderNodeTexWhiteNoise"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeValue")
        L.new(sn.outputs[0], wn.inputs["Vector"])
        L.new(sn.outputs[0], se.inputs[0])
        d = M("ADD", M("MULTIPLY", se.outputs[1], -0.72), M("MULTIPLY", wn.outputs["Value"], 0.28))        # -0.72 arriba .. 0.28 abajo
        for t, v in ((t0, -0.80), (t1, 0.32)):
            th.outputs[0].default_value = v
            th.outputs[0].keyframe_insert("default_value", frame=int(round(t * fps)) + 1)
        vivo = M("GREATER_THAN", d, th.outputs[0])
        L.new(M("MULTIPLY", tx.outputs["Alpha"], vivo), b.inputs["Alpha"])
        borde = M("MULTIPLY", M("LESS_THAN", M("SUBTRACT", d, th.outputs[0]), 0.09), M("GREATER_THAN", th.outputs[0], -0.79))
        L.new(M("ADD", b.inputs["Emission Strength"].default_value, M("MULTIPLY", borde, 3.0)), b.inputs["Emission Strength"])


def meme(k, name):
    """Meme recortado (assets/memes/<name>.png) de pie como un cartón: mira a +y, 1 stud de alto (el tamaño va en "scale")."""
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "memes")
    vid = name.startswith("vid_")                               # meme_vid_<name>: cuadros en assets/memes/vid/<name>/0001.png (24 fps, en ciclo)
    seq = os.path.join(d, "vid", name[4:])
    img = bpy.data.images.load(os.path.join(seq, "0001.png") if vid else os.path.join(d, name + ".png"), check_existing=not vid)
    w = img.size[0] / max(1, img.size[1]) / 2
    me = bpy.data.meshes.new("meme_" + name)
    me.from_pydata([(w, 0, 0), (-w, 0, 0), (-w, 0, 1), (w, 0, 1)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    m = bpy.data.materials.new("meme_" + name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image, tx.extension = img, "CLIP"
    if vid:
        img.source = "SEQUENCE"
        u = tx.image_user
        u.frame_duration, u.frame_start, u.use_cyclic, u.use_auto_refresh = len(os.listdir(seq)), 1, True, True
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"])
    nt.links.new(tx.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Emission Strength"].default_value = 0.2 if "glorp" in name or "gucci" in name or name == "pacu" else 0.45          # que se lea también de noche
    b.inputs["Roughness"].default_value = 0.9
    m.surface_render_method = "DITHERED"
    me.materials.append(m)
    o = bpy.data.objects.new("meme_" + name, me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = k.root


def build(name, parent=None):
    name, _, dato = name.partition("#")          # "prop#dato": el dato le llega al que lo construye
    k = Kit("prop_" + name)
    k.arg = dato
    if name.startswith("meme_"):
        meme(k, name[5:])
    else:
        BUILDERS[name](k)
    if parent is not None:
        k.root.parent = parent
    return k.root

