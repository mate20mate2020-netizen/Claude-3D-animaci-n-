# Fotos de las poses del Devorador, de frente en diagonal y de costado.
# Uso (desde town-story-engine): blender -b -P ../herramientas/fotos_devorador.py -- <salida> pose:segundo [pose:segundo ...]
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path[:0] = [os.path.abspath("bounce/render"), os.path.abspath("blender")]
import proplib
import creatures

out, *ps = sys.argv[sys.argv.index("--") + 1:]
for x in ps:
    p, t = x.split(":")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    proplib._MATS.clear()
    getattr(proplib.S, "_MATS", {}).clear()
    creatures.build("devorador:" + p)
    sc = bpy.context.scene
    R = sc.render
    R.engine, sc.eevee.taa_render_samples = "BLENDER_EEVEE", 8
    R.resolution_x = R.resolution_y = 420
    sc.view_settings.view_transform = "Standard"
    w = sc.world = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.10, .13, .32, 1)
    l = bpy.data.objects.new("l", bpy.data.lights.new("l", "SUN"))
    l.data.energy, l.data.color, l.rotation_euler = 2.6, (.75, .82, 1), (.9, .1, 2.6)
    sc.collection.objects.link(l)
    k = proplib.Kit("piso")
    k.box((60, 60, .1), (0, 0, -.05), "#7b86b8")
    cam = sc.camera = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    sc.collection.objects.link(cam)
    cam.data.type, cam.data.ortho_scale = "ORTHO", 24
    sc.frame_set(int(float(t) * 24) + 1)
    for i, v in enumerate(((.55, 1, .22), (1, 0, .05))):
        v = Vector(v).normalized()
        cam.location = Vector((0, -2.5 if i else 1, 5.5)) + v * 50
        cam.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
        R.filepath = "%s/%s_%s_%d.png" % (os.path.abspath(out), p, t, i)
        bpy.ops.render.render(write_still=True)
