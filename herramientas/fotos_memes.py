# Una foto de cada vecino meme.  Uso (desde town-story-engine):
#   blender -b -P ../herramientas/fotos_memes.py -- <carpeta> <ancho> <alto> <muestras> [nombres separados por coma]
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path[:0] = [os.path.abspath("bounce/render"), os.path.abspath("blender")]
out, W, H, N, *rest = sys.argv[sys.argv.index("--") + 1:]
import memes  # noqa: E402
import proplib  # noqa: E402

BG = dict(esqueleto="#7f1d3a", punch="#5fb3a1", estres="#3b4a7a", saxofon="#3aa6b9", folk="#c9853f", glorp="#8b3fa8",
          jimothy="#5a9e4b", bebe="#7aa7e8", chile="#e0a53a", aplauso="#c94f6d", huss="#d9b43a", patryk="#7a9c52")


def lin(h):
    return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)) + (1,)


for n in (rest[0].split(",") if rest else memes.NAMES):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    proplib._MATS.clear()
    getattr(proplib.S, "_MATS", {}).clear()
    sc = bpy.context.scene
    R = sc.render
    R.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = int(N)
    for a, v in (("use_raytracing", True), ("use_shadows", True), ("use_fast_gi", True)):
        try:
            setattr(sc.eevee, a, v)
        except Exception:
            pass
    R.resolution_x, R.resolution_y = int(W), int(H)
    sc.view_settings.view_transform = "Standard"
    w = sc.world = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = lin(BG[n])
    w.node_tree.nodes["Background"].inputs[1].default_value = .9
    root = memes.build(n)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in root.children_recursive if o.type in ("MESH", "CURVE", "FONT") for c in o.bound_box]
    k = proplib.Kit("piso")
    k.cyl(60, .1, (0, 0, -.05), BG[n], sides=64, rough=.9)
    for az, el, e, ang in ((35, 45, 2.6, 6), (-50, 20, .7, 20), (150, 35, 2.4, 4), (-145, 30, 2.0, 4)):
        L = bpy.data.lights.new("l", "SUN")
        L.energy, L.angle = e, math.radians(ang)
        o = bpy.data.objects.new("l", L)
        sc.collection.objects.link(o)
        a, b = math.radians(90 + az), math.radians(el)
        o.rotation_euler = (-Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)))).to_track_quat("-Z", "Y").to_euler()
    cam = sc.camera = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    sc.collection.objects.link(cam)
    cam.data.lens = 50
    d = Vector((math.sin(math.radians(-14)), 1, .2)).normalized()
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    c = sum(pts, Vector()) / len(pts)
    loc, _ = cam.camera_fit_coords(bpy.context.evaluated_depsgraph_get(), [x for p in pts for x in p])
    cam.location = Vector(loc) + d * (Vector(loc) - c).length * .1
    R.filepath = os.path.join(os.path.abspath(out), n + ".png")
    bpy.ops.render.render(write_still=True)
