"""Junta los modelos de Poly Haven (CC0) de assets/real/mod en un solo archivo liviano: assets/real/props.blend.
Uso (desde town-story-engine): blender -b --python ../herramientas/hacer_props_reales.py"""
import bpy, glob, os
import numpy as np
D = os.path.abspath("assets/real"); bpy.ops.wm.read_factory_settings(use_empty=True)
METROS = 3.0                                                              # 1 metro = 3 studs
def islas(me):
    n = len(me.vertices); e = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); l = np.arange(n)
    while True:
        a = l.copy(); np.minimum.at(a, e[:, 0], l[e[:, 1]]); np.minimum.at(a, e[:, 1], a[e[:, 0]]); a = a[a]
        if (a == l).all(): return l
        l = a
for g in sorted(glob.glob(D + "/mod/*/m.gltf")):
    n = g.split("/")[-2]; bpy.ops.object.select_all(action="DESELECT"); antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=g)
    nuevos = [o for o in bpy.data.objects if o not in antes]; ms = [o for o in nuevos if o.type == "MESH"]
    if n.startswith(("tree", "shrub", "flower", "potted")):
        for o in ms: print(n, o.name, len(o.data.polygons), [round(v, 2) for v in o.location], [m.name for m in o.data.materials])
        if n.startswith(("shrub", "flower")): ms = ms[:3]                # vienen varias plantas: se guardan hasta 3 por separado
    for k, grupo in enumerate([[o] for o in ms] if n.startswith(("shrub", "flower")) else [ms]):
        mall = []
        for o in grupo:
            m = o.matrix_world.copy()
            me = o.data.copy(); me.transform(m)
            if n.startswith("tree") and len(me.polygons) > 60000:         # árbol: se guarda una parte de las hojas, más grandes
                l = islas(me); u, inv = np.unique(l, return_inverse=True); print("  islas", len(u)); co = np.empty(len(l) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
                q = np.bincount(inv); hoja = q < 400; r = np.random.default_rng(2); deja = (~hoja) | (r.random(len(u)) < min(1, 5000 / max(1, hoja.sum()))); cen = np.stack([np.bincount(inv, co[:, i]) / q for i in range(3)], 1); es = np.where(hoja, float(os.environ.get("HOJA", 3.0)), 1)[inv][:, None]
                co = cen[inv] + (co - cen[inv]) * es; me.vertices.foreach_set("co", co.astype(np.float32).ravel()); import bmesh; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); f = ~deja[inv]; bmesh.ops.delete(bm, geom=[v for v, x in zip(bm.verts, f) if x], context="VERTS"); bm.to_mesh(me); bm.free()
            x = bpy.data.objects.new("t", me); bpy.context.scene.collection.objects.link(x); mall.append(x)
        if "picture" in n:                                               # sin vidrio: tapaba el cuadro
            import bmesh
            for x in mall:
                v = [i for i, m in enumerate(x.data.materials) if m and "glass" in m.name.lower()]; bm = bmesh.new(); bm.from_mesh(x.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in v], context="FACES"); bm.to_mesh(x.data); bm.free()
        bpy.ops.object.select_all(action="DESELECT")
        for x in mall: x.select_set(True)
        bpy.context.view_layer.objects.active = mall[0]
        if len(mall) > 1: bpy.ops.object.join()
        if n.startswith("tree"):
            d = bpy.context.view_layer.objects.active.modifiers.new("d", "DECIMATE"); d.ratio = 0.4; bpy.ops.object.modifier_apply(modifier="d")
        x = bpy.context.view_layer.objects.active; me = x.data; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        c = (co.min(0) + co.max(0)) / 2; c[2] = co[:, 2].min(); co = (co - c) * METROS; me.vertices.foreach_set("co", co.ravel()); me.update()
        x.name = me.name = f"{n}_{k}" if n.startswith(("shrub", "flower")) else n; x["guardar"] = 1; print(x.name, len(me.polygons), "tamaño", (co.max(0) - co.min(0)).round(2))
    for o in nuevos: bpy.data.objects.remove(o)
for i in bpy.data.images:
    if i.users and max(i.size) > 1024: i.scale(1024, 1024)
bpy.ops.file.pack_all()
bpy.data.libraries.write(D + "/props.blend", {o for o in bpy.data.objects if o.get("guardar")}, compress=True); print("listo", os.path.getsize(D + "/props.blend") // 1000000, "MB")
