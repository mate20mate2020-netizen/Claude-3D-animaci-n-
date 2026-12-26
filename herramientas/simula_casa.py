"""Casa de ladrillo de verdad que se rompe con física (Bullet): paredes con espesor, ventanas, techo de tejas, vigas y muebles.
Uso: blender -b --python simula_casa.py -- <config.json> <salida.blend>
config: w, d, h (medidas; frente hacia +y), pared, techo (colores), n (cuadros), semilla, golpe = dict(f=cuadro en que llega, de=[x,y,z], a=[x,y,z], tarda=cuadros, r=radio del agujero, fuerza=...),
        cae = parte del techo que se viene abajo (0 a 1). Todo en coordenadas de la casa. Queda guardado con cada pedazo animado cuadro por cuadro."""
import bpy, json, math, random, sys
from mathutils import Vector, Matrix
cfgp, sal = sys.argv[sys.argv.index("--") + 1:][:2]
C = json.load(open(cfgp))
w, d, h, N = C.get("w", 9), C.get("d", 9), C.get("h", 9), C["n"]
R = random.Random(C.get("semilla", 1)); G = C.get("golpe")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 24; sc.frame_start, sc.frame_end = 0, N
DE, A = (Vector(G["de"]), Vector(G["a"])) if G else (Vector((0, 0, -99)), Vector((0, 0, -99)))
RAD = G["r"] if G else 0


def dist(p):                                                    # distancia al recorrido del golpe y en qué parte del recorrido
    v = A - DE; u = max(0, min(1, (p - DE).dot(v) / max(1e-6, v.length_squared)))
    return (p - (DE + v * u)).length, u


def corta(pol, a, b):                                           # deja del polígono lo que está más cerca de a que de b
    m, nrm, out = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), (b[0] - a[0], b[1] - a[1]), []
    s = lambda q: (q[0] - m[0]) * nrm[0] + (q[1] - m[1]) * nrm[1]
    for i in range(len(pol)):
        p, q = pol[i], pol[(i + 1) % len(pol)]; x, y = s(p), s(q)
        if x <= 0: out.append(p)
        if (x < 0 < y) or (y < 0 < x): t = x / (x - y); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def _hay(q):
    try: return bool(q[0].name)
    except ReferenceError: return False


PIEZAS = []                                                     # (objeto, tipo)


def pieza(verts, caras, mats, idx, tipo, masa=1.0, ejes=None, largo=False):
    c = sum((Vector(v) for v in verts), Vector()) / len(verts)
    me = bpy.data.meshes.new("pz"); me.from_pydata([Vector(v) - c for v in verts], [], caras)
    for m in mats: me.materials.append(MAT[m])
    me.polygons.foreach_set("material_index", idx)
    at = me.attributes.new("orig", "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", [q for v in verts for q in v])
    U_, V_, N_ = ejes or (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))          # la foto se pega acá, así gira junto con el pedazo
    lo = [(Vector(v).dot(U_), Vector(v).dot(V_), Vector(v).dot(N_)) for v in verts]; uv = []
    for q in me.polygons:
        n = q.normal; k = max(range(3), key=lambda i: abs(n.dot((U_, V_, N_)[i]))); a, b = ((1, 2), (0, 2), (0, 1))[k]
        if largo and max(p[a] for p in lo) - min(p[a] for p in lo) < max(p[b] for p in lo) - min(p[b] for p in lo): a, b = b, a
        for i in q.vertices: uv += [lo[i][a], lo[i][b]]
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv)
    ob = bpy.data.objects.new("pz_" + tipo, me); sc.collection.objects.link(ob); ob.location = c
    ob["masa"] = masa; PIEZAS.append((ob, tipo)); return ob


def placa(O, U, V, Nn, rect, esp, tipo, mats, grano):
    """Rompe el rectángulo (en ejes U, V desde O) en pedazos irregulares con espesor esp; más chiquitos cerca del golpe."""
    x0, y0, x1, y1 = rect
    if x1 - x0 < 0.05 or y1 - y0 < 0.05: return
    P = lambda x, y, z: O + U * x + V * y + Nn * z
    S = []; nx, ny = max(1, round((x1 - x0) / grano / 1.35)), max(1, round((y1 - y0) / grano))
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + (i + 0.5 + R.uniform(-.42, .42)) * (x1 - x0) / nx, y0 + (j + 0.5 + R.uniform(-.42, .42)) * (y1 - y0) / ny
            S.append((x, y))
            if dist(P(x, y, 0))[0] < RAD * 1.05:
                for _ in range(3): S.append((x + R.uniform(-.6, .6) * grano, y + R.uniform(-.45, .45) * grano))
    S = [s for s in S if x0 < s[0] < x1 and y0 < s[1] < y1]
    for a in S:
        pol = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        for b in S:
            if b is not a and (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 < (5 * grano) ** 2: pol = corta(pol, a, b)
            if len(pol) < 3: break
        if len(pol) < 3: continue
        k = len(pol); g = 0.996                                  # apenas más chico, para que no se toquen al empezar
        cx, cy = sum(p[0] for p in pol) / k, sum(p[1] for p in pol) / k; pol = [(cx + (p[0] - cx) * g, cy + (p[1] - cy) * g) for p in pol]
        area = abs(sum(pol[i][0] * pol[(i + 1) % k][1] - pol[(i + 1) % k][0] * pol[i][1] for i in range(k))) / 2
        if area < 0.01: continue
        vs = [P(x, y, esp / 2) for x, y in pol] + [P(x, y, -esp / 2) for x, y in pol]
        pieza(vs, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [((i + 1) % k, i, k + i, k + (i + 1) % k) for i in range(k)], mats, [0, 1] + [2] * k, tipo, area * esp * 2, (U, V, Nn))


def caja(c, t, m, tipo, masa=1.0, rot=None):
    M = rot or Matrix.Identity(3)
    vs = [Vector(c) + M @ Vector((sx * t[0] / 2, sy * t[1] / 2, sz * t[2] / 2)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    return pieza(vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], [m], [0] * 6, tipo, masa, tuple(M.col), True)


MAT = {k: bpy.data.materials.new("cr_" + k) for k in ("pared", "adentro", "corte", "teja", "tejab", "madera", "marco", "vidrio", "mueble")}   # el motor les pone la textura
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
E = 0.5; paso = C.get("grano", 0.95)
for eje, largo, otro in (("y", w, d), ("x", d, w)):
    for s in (1, -1):
        if eje == "y": O, U, Nn = Vector((-w / 2, s * (d / 2 - E / 2), 0)), X, Y * s
        else: O, U, Nn = Vector((s * (w / 2 - E / 2), -d / 2 + E, 0)), Y, X * s; 
        L = largo if eje == "y" else largo - 2 * E
        hue = []
        for piso in range(max(1, int(h // 6.2))):
            zc = 3.7 + piso * 5.2
            for q in (0.24, 0.76): hue.append((L * q - 1.0, zc - 1.25, L * q + 1.0, zc + 1.25, "v"))
        if eje == "y" and s == 1: hue.append((L / 2 - 1.05, 0, L / 2 + 1.05, 4.6, "p"))
        xs, ys = sorted({0, L, *[q for u in hue for q in (u[0], u[2])]}), sorted({0, h, *[q for u in hue for q in (u[1], u[3])]})
        for y0, y1 in zip(ys, ys[1:]):                              # franjas; junta los tramos sin huecos
            x = 0; tr = []
            for u in sorted(u for u in hue if u[1] < y1 - 1e-6 and u[3] > y0 + 1e-6): tr.append((x, u[0])); x = u[2]
            tr.append((x, L))
            for a, b in tr: placa(O, U, Z, Nn, (a, y0, b, y1), E, "pared", ["pared", "adentro", "corte"], paso)
        for u in hue:
            cx, cz, an, al = (u[0] + u[2]) / 2, (u[1] + u[3]) / 2, u[2] - u[0], u[3] - u[1]
            Q = Matrix((U, Nn, Z)).transposed(); cen = lambda x, z, n=0: O + U * x + Z * z + Nn * n
            for dx, dz, t in ((-an / 2 + .1, 0, (.2, .62, al)), (an / 2 - .1, 0, (.2, .62, al)), (0, al / 2 - .1, (an, .62, .2)), (0, -al / 2 + .1, (an, .62, .2))) + (((0, 0, (.1, .2, al)), (0, 0, (an, .2, .1))) if u[4] == "v" else ()): caja(cen(cx + dx, cz + dz), t, "marco", "marco", 0.25, Q)
            if u[4] == "v": placa(O + Nn * 0.0, U, Z, Nn, (u[0] + .2, u[1] + .2, u[2] - .2, u[3] - .2), 0.05, "vidrio", ["vidrio"] * 3, 0.55)
            else: caja(cen(cx, cz), (an - .4, .22, al - .3), "madera", "puerta", 1.2, Q)
al = h * 0.44; vu = 0.75                                               # techo a dos aguas: cumbrera a lo largo de x
for s in (1, -1):
    O = Vector((-w / 2 - vu, 0, h + al)); ba = Vector((0, s * (d / 2 + vu), -al * (d / 2 + vu) / (d / 2))); Lb = ba.length; V = ba.normalized(); Nn = X.cross(V) * (1 if X.cross(V).z > 0 else -1)
    placa(O + Nn * 0.36, X, V, Nn, (0, 0.05, w + 2 * vu, Lb), 0.24, "teja", ["teja", "tejab", "tejab"], paso * 1.05)
    M = Matrix((X, V, Nn)).transposed()
    for i in range(6): caja(O + X * (vu + .3 + i * (w - .6) / 5) + V * (Lb / 2) + Nn * 0.10, (.22, Lb - .3, .24), "madera", "viga", 0.8, M)
for s in (1, -1):                                                      # triángulos de los costados, por franjas
    O = Vector((s * (w / 2 - E / 2), -d / 2, h))
    for k in range(4):
        z0, z1 = al * k / 4, al * (k + 1) / 4; a = d / 2 * (z0 + z1) / 2 / al + 0.15
        placa(O, Y, Z, X * s, (a, z0 + .02, d - a, z1 - 0.12), E, "pared", ["pared", "adentro", "corte"], paso)
for i in range(4): caja((0, -d / 2 + 1 + i * (d - 2) / 3, h - .15), (w - 1.1, .28, .3), "madera", "viga", 1.0)
for i in range(14): caja((R.uniform(-.36, .36) * w, R.uniform(-.36, .30) * d, R.uniform(.4, .9)), (R.uniform(.5, 1.8), R.uniform(.4, 1.0), R.uniform(.6, 1.2)), "mueble", "mueble", 0.6, Matrix.Rotation(R.uniform(0, 3), 3, "Z"))

# ------------------------------------------------------------------ física
bpy.ops.rigidbody.world_add(); rw = sc.rigidbody_world; rw.collection = bpy.data.collections.new("rb"); rw.substeps_per_frame, rw.solver_iterations = 12, 12
rw.point_cache.frame_start, rw.point_cache.frame_end = 0, N; sc.gravity = (0, 0, -C.get("g", 26))
bpy.ops.mesh.primitive_plane_add(size=200); su = bpy.context.object; rw.collection.objects.link(su); su.rigid_body.type = "PASSIVE"; su.rigid_body.friction = 0.8; su.rigid_body.restitution = 0.1
fg, tarda, cae = (G["f"], G.get("tarda", 4), C.get("cae", 0.6)) if G else (999, 1, 0)
zi = (DE + A).z / 2; sueltas = 0; TT = {}
for ob, tipo in PIEZAS:
    rw.collection.objects.link(ob); b = ob.rigid_body; b.type = "ACTIVE"; b.collision_shape = "CONVEX_HULL"; b.use_margin, b.collision_margin = True, 0.012
    b.mass, b.friction, b.restitution, b.linear_damping, b.angular_damping = max(.05, ob["masa"]), 0.75, 0.12, 0.05, 0.15
    c = ob.location; D, u = dist(c); t = None
    borde = RAD * R.uniform(0.78, 1.18)
    if D < borde: t = fg + int(u * tarda) + int(2.5 * D / RAD)
    elif (Vector((c.x - (DE + (A - DE) * u).x, c.y - (DE + (A - DE) * u).y, 0))).length < RAD * 0.95 and c.z > zi and R.random() < cae: t = fg + int(u * tarda) + 5 + int((c.z - zi) * 0.9) + R.randrange(0, 5)     # lo de arriba se queda sin apoyo
    elif tipo in ("teja", "viga") and D < RAD * 2.0 and R.random() < cae * 0.75: t = fg + 9 + int(D) + R.randrange(0, 7)
    elif tipo == "vidrio" and D < RAD * 3: t = fg + int(u * tarda) + R.randrange(1, 4)
    elif tipo == "mueble": t = fg if D < RAD * 1.6 else None
    TT[ob] = t
cel, quie = {}, [ob for ob, tipo in PIEZAS if TT[ob] is None]         # lo que quedó en el aire, sin nada que lo sostenga hasta el piso, también cae
al_ = paso * 1.7
for ob in quie: cel.setdefault(tuple(int(q // al_) for q in ob.location), []).append(ob)
vivo = {ob for ob in quie if ob.location.z < paso * 1.1}; cola = list(vivo)
while cola:
    a = cola.pop(); k0 = [int(q // al_) for q in a.location]
    for i in range(27):
        for b_ in cel.get((k0[0] + i % 3 - 1, k0[1] + i // 3 % 3 - 1, k0[2] + i // 9 - 1), ()):
            if b_ not in vivo and (b_.location - a.location).length < al_ * (1.6 if "viga" in b_.name or "viga" in a.name else 1.0) and b_.location.z > a.location.z - 1.2 * paso: vivo.add(b_); cola.append(b_)
if G:
    for ob in quie:
        if ob not in vivo: TT[ob] = fg + tarda + 6 + R.randrange(0, 8)
for ob, tipo in PIEZAS:
    b, t = ob.rigid_body, TT[ob]
    b.kinematic = True
    if t is not None:
        b.keyframe_insert("kinematic", frame=max(0, t - 1)); b.kinematic = False; b.keyframe_insert("kinematic", frame=t); sueltas += 1; ob["t"] = t
if G:                                                                  # el cuerpo que atraviesa empuja de verdad, más un golpe de aire
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.5, segments=14, ring_count=8); q = bpy.context.object; q.name = "proyectil"; rw.collection.objects.link(q); q.rigid_body.type = "PASSIVE"; q.rigid_body.kinematic = True; q.rigid_body.collision_shape = "SPHERE"
    dirn = (A - DE).normalized(); paso_f = (A - DE).length / tarda
    for f in range(0, N + 1): q.location = DE + dirn * paso_f * (f - fg) if f <= fg + tarda + 6 else (0, 0, -80); q.keyframe_insert("location", frame=f)
    for k, (uu, sg) in enumerate(((0.0, 1), (0.55, 1), (1.0, 1))):
        bpy.ops.object.effector_add(type="FORCE", location=DE + (A - DE) * uu - dirn * 1.2 + Vector((0, 0, -0.8))); e = bpy.context.object.field
        t = fg + int(uu * tarda); e.use_max_distance, e.distance_max, e.falloff_power = True, RAD * 1.7, 0.6
        for f, v in ((t - 1, 0), (t, G.get("fuerza", 260)), (t + 3, G.get("fuerza", 260) * .5), (t + 4, 0)): e.strength = v; e.keyframe_insert("strength", frame=f)
        for fc in e.id_data.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
reg = {ob.name: [] for ob, _ in PIEZAS if "t" in ob}
for f in range(0, N + 1 if not C.get("entera") else 0):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for n in reg: m = bpy.data.objects[n].evaluated_get(dg).matrix_world; reg[n].append((*m.to_translation(), *m.to_quaternion()))
bpy.ops.rigidbody.world_remove()
for o in list(bpy.data.objects):
    if not o.name.startswith("pz_"): bpy.data.objects.remove(o)
import numpy as np
if not C.get("final"):                                                # todo en una malla; el movimiento de cada pedazo va aparte (.npz) y el motor mueve los vértices
    mov = [o for o, _ in PIEZAS if "t" in o]; ce = np.zeros((len(mov) + 1, 3), np.float32); tr = np.zeros((N + 1, len(mov) + 1, 7), np.float32); tr[:, 0, 3] = 1
    for o, _ in PIEZAS:
        k = mov.index(o) + 1 if "t" in o else 0
        o.data.attributes.new("pz", "INT", "POINT").data.foreach_set("value", [k] * len(o.data.vertices)); o.animation_data_clear()
    for k, o in enumerate(mov): ce[k + 1] = o.location; tr[:, k + 1] = np.array(reg[o.name]); del o["t"]
    np.savez_compressed(sal[:-6] + ".npz", ce=ce, tr=tr); reg = {}
if C.get("final"):                                                    # solo interesa cómo queda: todo quieto en una malla
    for o, _ in PIEZAS:
        if o.name in reg: k = reg[o.name][-1]; o.animation_data_clear(); o.location = k[:3]; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = k[3:]; del o["t"]
    for o, _ in PIEZAS:                                               # los que volaron lejos no van
        if abs(o.location.x) > w / 2 + 3.5 or abs(o.location.y) > d / 2 + 3.5: bpy.data.objects.remove(o)
    vivos = set(bpy.data.objects); PIEZAS = [q for q in PIEZAS if _hay(q)]; reg = {}
quietas = [o for o, _ in PIEZAS if "t" not in o]                          # lo que no se mueve va todo junto en una sola malla (más rápido)
if quietas:
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.update()
    for o in quietas: o.select_set(True)
    bpy.context.view_layer.objects.active = quietas[0]
    bpy.ops.object.join(); q0 = quietas[0]
    for o in list(bpy.data.objects):
        if o != q0: bpy.data.objects.remove(o)
    print("junta", len(bpy.data.objects), len(q0.data.vertices))
    q0.name = "pz_quieta"
print("LISTO", len(PIEZAS), "piezas,", sueltas, "sueltas")
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=sal, compress=True)
