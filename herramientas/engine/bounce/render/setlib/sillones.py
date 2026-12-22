"""sillones: the world under the hole: thousands of recliners with happy people, feet up (saved set). Double armchair at the
origin; free armchairs for actors at the seats in core/propinfo.py SEATS["sillones"]; the rest are filled by simple figures."""
import math

import bpy

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "core"))
import propinfo
import proplib
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane


def _merge(root, name):
    """All the parts of a prop as ONE mesh (so hundreds of copies stay cheap)."""
    dg = bpy.context.evaluated_depsgraph_get()
    vs, fs, ms, mats = [], [], [], []
    for o in root.children_recursive:
        me = o.evaluated_get(dg).to_mesh()
        M = o.matrix_world
        off = len(vs)
        vs += [tuple(M @ v.co) for v in me.vertices]
        m = o.data.materials[0]
        if m not in mats:
            mats.append(m)
        for p in me.polygons:
            fs.append([off + i for i in p.vertices])
            ms.append(mats.index(m))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", ms)
    me.update()
    for o in list(root.children_recursive) + [root]:
        bpy.data.objects.remove(o, do_unlink=True)
    return me


def _person(k, skin, shirt, pants, hair, up):
    k.box((2.0, 1.0, 2.0), (0, -0.1, 2.75), shirt, rot=(8, 0, 0), bevel=0.05)
    k.box((1.2, 1.15, 1.15), (0, -0.3, 4.3), skin, bevel=0.25)
    k.box((1.35, 1.25, 0.5), (0, -0.4, 4.85), hair, bevel=0.15)
    for sx in (-1, 1):
        k.box((0.95, 2.2, 0.95), (sx * 0.5, 1.3, 2.2), pants, bevel=0.05)
        k.box((0.1, 0.05, 0.25), (sx * 0.2, 0.3, 4.4), "#111111", bevel=0)
        if up:
            k.box((0.9, 0.9, 1.9), (sx * 1.35, -0.4, 4.3), shirt, rot=(0, sx * 18, 0), bevel=0.05)
        else:
            k.box((0.9, 1.9, 0.9), (sx * 1.5, 0.4, 2.7), shirt, bevel=0.05)
    k.box((0.5, 0.05, 0.1), (0, 0.3, 4.05), "#111111", bevel=0)


def build(rng, lk):
    plane("si_floor", -500, -500, 500, 500, 0.0, S._noise_mat("si_carpet", "#7b3f6b", "#6d3560", scale=30.0, rough=0.95))
    R = Batch("si_rug")
    R.box((0, 1.0, 0.04), (26.0, 14.0, 0.08), mat("si_rug1", "#fcd9a0", 0.95))
    R.box((0, 1.0, 0.06), (24.0, 12.0, 0.08), mat("si_rug2", "#2f8f8b", 0.95))
    R.build()
    skins, hairs = ("#f5cda6", "#a9714b", "#e8b48a", "#7a4b32"), ("#2b1a12", "#6b3f1d", "#e0b04a", "#9ca3af")
    shirts, pants = ("#38bdf8", "#facc15", "#fb923c", "#4ade80", "#f472b6", "#ffffff"), ("#1f2937", "#334155", "#1d4ed8", "#7c2d12")
    full, empty = [], []
    for i, c in enumerate(proplib.CHAIR_COLS):
        k = proplib.Kit("si_c%d" % i)
        proplib.sillon(k, c)
        bpy.context.view_layer.update()
        empty.append(_merge(k.root, "si_empty%d" % i))
        for j in range(2):
            k = proplib.Kit("si_f%d%d" % (i, j))
            proplib.sillon(k, c)
            _person(k, skins[(i + j) % 4], shirts[(i * 2 + j + 1) % 6], pants[(i + j) % 4], hairs[(i + 2 * j) % 4], j)
            bpy.context.view_layer.update()
            full.append(_merge(k.root, "si_full%d%d" % (i, j)))

    def put(me, x, y, yaw=0.0):
        o = bpy.data.objects.new("si_chair", me)
        bpy.context.scene.collection.objects.link(o)
        o.location = (x, y, 0.0)
        o.rotation_euler = (0, 0, math.radians(yaw))
        return o

    seats = propinfo.SEATS["sillones"]
    for i, n in enumerate(k for k in seats if k.startswith("s")):
        put(empty[(i * 5 + 1) % 6], *seats[n][:2])
    d = proplib.build("sillon_doble")
    d.location = (0, 0, 0)
    for r in range(17):                                    # behind: endless rows
        y = -18.5 - r * 7.6
        for c in range(-10 - r, 11 + r):
            put(rng.choice(full), c * 6.6 + (3.3 if r % 2 else 0) + rng.uniform(-0.5, 0.5), y + rng.uniform(-0.5, 0.5), rng.uniform(-8, 8))
    for r in range(3):                                     # both sides of the stage
        for s in (-1, 1):
            for c in range(4):
                put(rng.choice(full), s * (22.0 + c * 6.6), 1.5 - r * 6.8, -s * 8.0)
    for r in range(9):                                     # and in front (seen from behind the hero), looking back at us
        for c in range(-10, 11):
            put(rng.choice(full), c * 6.6 + (3.3 if r % 2 else 0), 50.0 + r * 7.6, 180.0 + rng.uniform(-8, 8))
    P = Batch("si_lamps")
    shade = emit_mat("si_shade", "#ffe2a0", 2.0)
    for x, y in ((-4.6, -3.6), (4.6, -5.8), (-19.0, -9.0), (20.5, -14.0), (-12.0, 44.0), (12.0, 44.0), (-30, -26), (30, -30), (0, -40)):
        P.box((x, y, 3.2), (0.25, 0.25, 6.4), mat("si_pole", "#4b2e1a", 0.5))
        P.cone((x, y, 0.0), 1.0, 0.8, 0.25, mat("si_pole", "#4b2e1a", 0.5), sides=14)
        P.cone((x, y, 6.0), 1.5, 0.9, 1.5, shade, sides=16)
    P.build(shadows=False)
    H = Batch("si_holes")                                  # the holes in the ceiling, far up, light pouring in
    for x, y, r in ((0, -26, 5.0), (-34, -60, 6.0), (36, -70, 6.5), (-8, -110, 8.0), (60, -120, 9.0)):
        H.cone((x, y, 44.0), r, r, 0.4, emit_mat("si_sky", "#e8f7ff", 3.0), sides=20)
        H.cone((x, y, 0.3), r * 1.25, r * 0.95, 43.6, emit_mat("si_beam", "#fff3cf", 0.5, alpha=0.10), sides=20)
    H.build(shadows=False)
