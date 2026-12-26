"""Simula fuego, humo y polvo de verdad (Mantaflow) y los dibuja en PNG transparentes para usarlos como carteles animados.
Uso: blender -b --python simula_fuego.py -- <fuego|polvo> <carpeta> [res] [cuadros de prueba separados por coma]"""
import bpy, math, os, sys
tipo, out, *r = sys.argv[sys.argv.index("--") + 1:]
res = int(r[0]) if r else 80
prueba = [int(x) for x in r[1].split(",")] if len(r) > 1 else None
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
FIN = 104 if tipo == "fuego" else 46
sc.frame_start, sc.frame_end = 1, FIN
sc.render.fps = 24
DX, DY, DZ = (6.0, 3.0, 9.0) if tipo == "fuego" else (9.0, 5.0, 7.0)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, DZ / 2)); dom = bpy.context.object; dom.scale = (DX, DY, DZ)
bpy.ops.object.transform_apply(scale=True)
m = dom.modifiers.new("f", "FLUID"); m.fluid_type = "DOMAIN"; d = m.domain_settings
d.domain_type, d.resolution_max, d.cache_directory, d.cache_type = "GAS", res, out + "/cache_" + tipo, "ALL"
d.cache_frame_start, d.cache_frame_end = 1, FIN
d.use_adaptive_domain = False
for b in ("front", "back", "left", "right", "top"): setattr(d, "use_collision_border_" + b, False)
d.use_noise, d.noise_scale = True, 2
d.alpha, d.beta, d.vorticity = (0.6, 4.2, 0.25) if tipo == "fuego" else (-0.02, 0.5, 0.25)
d.time_scale = 2.0 if tipo == "fuego" else 2.6
if tipo == "fuego":
    d.burning_rate, d.flame_smoke, d.flame_vorticity, d.flame_max_temp, d.flame_ignition = 0.18, 0.7, 0.8, 3.2, 1.4
    d.use_dissolve_smoke, d.dissolve_speed = True, 40
import random
R = random.Random(4)
P = [(-2.0, .28, 0), (-1.2, .42, .1), (-0.3, .50, 0), (0.6, .46, .1), (1.4, .38, 0), (2.1, .24, .1)] if tipo == "fuego" else [(0, 0.9, 0)]
for i, (x, q, y) in enumerate(P):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=q, location=(x, y, 0.35 if tipo == "fuego" else 0.7), segments=16, ring_count=8)
    o = bpy.context.object; o.scale.z = 0.5; o.hide_render = True
    k = o.modifiers.new("f", "FLUID"); k.fluid_type = "FLOW"; w = k.flow_settings
    w.flow_type, w.flow_behavior = ("FIRE" if tipo == "fuego" else "SMOKE"), "INFLOW"
    w.fuel_amount, w.surface_distance = 1.0, 0.6
    if tipo == "polvo":
        w.density, w.temperature = 1.6, 0.4
        w.use_initial_velocity = True; w.velocity_normal, w.velocity_coord = 9.0, (0, 0, 3.0)
        w.use_inflow = True; w.keyframe_insert("use_inflow", frame=1); w.keyframe_insert("use_inflow", frame=4); w.use_inflow = False; w.keyframe_insert("use_inflow", frame=5)
    else:
        for f in range(1, FIN, 5):
            w.fuel_amount = R.uniform(0.55, 1.25); w.keyframe_insert("fuel_amount", frame=f)
        tx = bpy.data.textures.new("n", "CLOUDS"); tx.noise_scale = 0.35
        w.use_texture, w.noise_texture, w.texture_size, w.texture_offset = True, tx, 1.0, 0.0
        for f in (1, FIN): w.texture_offset = f * 0.09; w.keyframe_insert("texture_offset", frame=f)
bpy.context.view_layer.objects.active = dom
bpy.ops.fluid.bake_all()
mt = bpy.data.materials.new("v"); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear()
pv, o = nt.nodes.new("ShaderNodeVolumePrincipled"), nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(pv.outputs[0], o.inputs["Volume"]); dom.data.materials.append(mt)
if tipo == "fuego":
    pv.inputs["Color"].default_value = (0.05, 0.045, 0.045, 1); pv.inputs["Density"].default_value = 2.6
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "flame"
    rp = nt.nodes.new("ShaderNodeValToRGB"); e = rp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0, 0, 0, 1); e[1].position, e[1].color = 1.0, (1, 0.62, 0.20, 1)
    for x, c in ((0.10, (0.30, 0.012, 0.0, 1)), (0.35, (1.0, 0.085, 0.004, 1)), (0.70, (1.0, 0.27, 0.03, 1))): q = e.new(x); q.color = c
    nt.links.new(at.outputs["Fac"], rp.inputs[0]); nt.links.new(rp.outputs[0], pv.inputs["Emission Color"])
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 5.5
    nt.links.new(at.outputs["Fac"], mu.inputs[0]); nt.links.new(mu.outputs[0], pv.inputs["Emission Strength"])
else:
    pv.inputs["Color"].default_value = (0.62, 0.50, 0.42, 1); pv.inputs["Density"].default_value = 4.0
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1) if tipo == "fuego" else (0.6, 0.5, 0.5, 1)
l = bpy.data.lights.new("s", "SUN"); l.energy = 0.0 if tipo == "fuego" else 3.0; lo = bpy.data.objects.new("s", l); lo.rotation_euler = (0.6, 0.5, 0); sc.collection.objects.link(lo)
c = bpy.data.cameras.new("c"); c.type, c.ortho_scale = "ORTHO", max(DX, DZ); co = bpy.data.objects.new("c", c); co.location = (0, -20, DZ / 2); co.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = "CYCLES"; sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.volume_step_rate, sc.cycles.volume_bounces, sc.cycles.max_bounces = 20, True, 2.0, 0, 2
sc.render.film_transparent = tipo != "fuego"; sc.render.resolution_y = 512 if DZ >= DX else int(512 * DZ / DX); sc.render.resolution_x = 512 if DX > DZ else int(512 * DX / DZ)
sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format, sc.render.image_settings.color_mode = "PNG", "RGBA"
os.makedirs(f"{out}/{tipo}", exist_ok=True)
for f in prueba or range(33 if tipo == "fuego" else 1, FIN + 1):
    sc.frame_set(f); sc.render.filepath = f"{out}/{tipo}/{f:04d}.png"; bpy.ops.render.render(write_still=True)
print("LISTO", tipo)
