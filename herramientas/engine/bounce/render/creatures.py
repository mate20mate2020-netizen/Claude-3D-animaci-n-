"""Bug creatures for the cooties story (2026-11-19): chunky Roblox-style bugs built from bevelled parts.

Styles (all face +y at yaw 0, base at z = 0, kid-sized so `scale` sets the size the same way turkeys do):
  beetle      a kid turned into a beetle: green shell, big cartoon eyes      ("beetle:#ef4444" adds a cap in that colour)
  ladybug     red shell with black dots                                       ("ladybug:sash" adds the mayor's sash)
  firefly     dark body, glowing yellow tail, flapping wings (fly it with "z")
  cootie      the small cootie bug that spreads it (green, big eyes); scale 0.3-0.5 for swarms
  queen       the Cootie Queen: crowned, angry face, purple-spotted, big wings; use scale 3.5-4.5
  dog         a friendly brown dog with floppy ears and a red collar (scale 0.8)
  gatekeeper  the maze's stone giant ("gatekeeper[:reach|:wide][:red]"); use scale 3.5-4.5

Wing pivots are empties named "bugwing_L/R"; sets.prop() keyframes their flap along the prop's path.
Used through the turkey/creature system: plan beat "turkeys": [{"id": "q", "style": "queen", "scale": 4, ...}].
"""
import math
import os

import proplib

STYLES = ("beetle", "ladybug", "firefly", "cootie", "queen", "dog", "gatekeeper", "largo", "muneco", "bestia", "devorador")


def _eyes(k, x0, y, z, r=0.32, angry=False):
    for sx in (-1, 1):
        k.sphere(r, (sx * x0, y, z), "#ffffff", scale=(1, 0.55, 1.15), rough=0.3)
        k.sphere(r * 0.48, (sx * x0 * 0.92, y + r * 0.42, z - r * 0.15), "#111111", scale=(1, 0.5, 1), rough=0.2)
        k.sphere(r * 0.14, (sx * x0 * 0.86, y + r * 0.62, z), "#ffffff", rough=0.2)           # catch-light
        if angry:
            k.box((r * 2.2, 0.18, 0.2), (sx * x0, y + 0.05, z + r * 1.25), "#111111", rot=(0, sx * 22, 0), bevel=0.05)


def _legs(k, color, n=3, half_w=1.1, ys=(0.9, 0.0, -0.9), z=0.75, thick=0.22, reach=0.9):
    for sx in (-1, 1):
        for y in ys[:n]:
            k.box((reach, thick, thick), (sx * (half_w + reach / 2 - 0.1), y, z), color, rot=(0, sx * -20, 0), bevel=0.06)
            k.box((thick, thick, z + 0.1), (sx * (half_w + reach - 0.15), y, (z + 0.1) / 2), color, bevel=0.06)


def _antennae(k, x0, y, z, color, tip, length=1.1):
    for sx in (-1, 1):
        k.box((0.1, 0.1, length), (sx * x0, y + 0.25, z + length / 2), color, rot=(-25, sx * 20, 0), bevel=0.03)
        k.sphere(0.16, (sx * (x0 + 0.2), y + 0.55, z + length * 0.95), tip)


def _wings(k, x0, y, z, L, W, color="#dff6ff", emit=0.35, tilt=20):
    """Two wing pivots (bugwing_L / bugwing_R) at the back; each holds a translucent-looking pane + a vein."""
    import bpy
    for sx, nm in ((-1, "L"), (1, "R")):
        piv = bpy.data.objects.new("bugwing_" + nm, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = k.root
        piv.location = (sx * x0, y, z)
        piv["side"] = sx
        w = k.sphere(1.0, (0, 0, 0), color, scale=(L / 2, W / 2, 0.05), emit=emit, rough=0.2)   # oval wing
        v = k.box((L * 0.85, 0.08, 0.07), (0, 0, 0), "#7dd3fc", bevel=0.02)                     # vein
        for o in (w, v):
            o.parent = piv
            o.location = (sx * L / 2, -W * 0.3, 0.0 if o is w else 0.05)
            o.rotation_euler = (0, 0, math.radians(sx * -tilt))


def beetle(k, cap=None, shell="#2fa84f", dots=None):
    dark = "#14532d" if not dots else "#111111"
    k.box((2.3, 3.0, 0.6), (0, -0.1, 0.75), "#1f2937", bevel=0.2)                          # belly
    k.sphere(1.45, (0, -0.25, 1.35), shell, scale=(0.95, 1.2, 0.62), rough=0.25)           # shell
    k.box((0.09, 3.2, 0.12), (0, -0.25, 2.25), dark, rot=(0, 0, 0), bevel=0.02)             # wing-case split
    if dots:
        for (x, y) in ((-0.7, 0.4), (0.7, 0.4), (-0.85, -0.7), (0.85, -0.7), (-0.4, -1.5), (0.4, -1.5), (0, 0.9)):
            k.sphere(0.28, (x, y - 0.25, 2.0 - 0.15 * abs(x)), "#111111", scale=(1, 1, 0.45), rough=0.3)
    k.box((1.5, 1.2, 1.15), (0, 1.7, 1.3), "#1f2937", bevel=0.3)                            # head
    _eyes(k, 0.42, 2.25, 1.55, r=0.3)
    k.box((0.5, 0.1, 0.12), (0, 2.32, 0.95), "#111111", bevel=0.03)                         # mouth
    _antennae(k, 0.35, 1.9, 1.85, "#111111", "#111111")
    _legs(k, "#111111", half_w=1.0, ys=(0.8, -0.1, -1.0), z=0.7)
    if cap:                                                                                 # the kid's cap
        k.box((1.3, 1.2, 0.45), (0, 1.65, 2.05), cap, bevel=0.15)
        k.box((1.2, 0.8, 0.12), (0, 2.4, 1.86), cap, bevel=0.04)


def ladybug(k, sash=False):
    beetle(k, shell="#e11d2e", dots=True)
    if sash:
        k.box((0.35, 0.12, 2.6), (0, 0.5, 1.75), "#facc15", rot=(55, 0, 90), bevel=0.04)


def firefly(k):
    k.box((1.3, 1.4, 1.1), (0, 0.4, 1.5), "#3f2a1d", bevel=0.3)                             # thorax
    k.box((1.15, 1.8, 1.0), (0, -1.1, 1.35), "#fde047", emit=3.0, bevel=0.35)               # glowing tail
    k.box((1.1, 1.0, 1.0), (0, 1.5, 1.6), "#1f2937", bevel=0.3)                             # head
    k.box((1.25, 0.5, 0.25), (0, 1.3, 2.15), "#ef4444", bevel=0.08)                         # red head shield
    _eyes(k, 0.32, 2.0, 1.65, r=0.26)
    _antennae(k, 0.25, 1.6, 2.0, "#111111", "#111111", length=1.0)
    _legs(k, "#111111", half_w=0.6, ys=(0.7, 0.2, -0.3), z=0.85, thick=0.16, reach=0.6)
    _wings(k, 0.35, 0.2, 2.1, 2.3, 1.3)


def cootie(k):
    k.sphere(1.0, (0, -0.1, 1.15), "#5fd13f", scale=(1.0, 1.2, 0.85), rough=0.4)            # round body
    for (x, y, z) in ((-0.55, -0.6, 1.7), (0.6, -0.2, 1.8), (0.0, -1.1, 1.3), (0.7, -0.9, 1.1)):
        k.sphere(0.22, (x, y, z), "#3c9a2a", scale=(1, 1, 0.5), rough=0.4)
    k.sphere(0.75, (0, 1.05, 1.4), "#7ee05a", rough=0.4)                                     # head
    _eyes(k, 0.3, 1.62, 1.55, r=0.3)
    k.box((0.45, 0.1, 0.1), (0, 1.78, 1.05), "#14532d", bevel=0.03)
    _antennae(k, 0.3, 1.05, 2.0, "#14532d", "#a3e635", length=0.9)
    _legs(k, "#14532d", half_w=0.85, ys=(0.6, -0.1, -0.8), z=0.6, thick=0.17, reach=0.7)


def queen(k):
    body, spot, dark = "#4fbf35", "#7c3aed", "#14532d"
    k.sphere(1.3, (0, -1.4, 1.5), body, scale=(1.0, 1.35, 0.8), rough=0.35)                 # abdomen
    k.box((2.1, 1.6, 1.6), (0, 0.4, 1.7), body, bevel=0.4)                                   # thorax
    for (x, y, z) in ((-0.7, -1.2, 2.3), (0.75, -1.8, 2.1), (0.1, -2.5, 1.8), (-0.9, -2.2, 1.3), (0.9, -0.7, 2.2)):
        k.sphere(0.3, (x, y, z), spot, scale=(1, 1, 0.5), rough=0.3)
    k.box((2.0, 1.7, 1.7), (0, 1.75, 2.35), "#5fd13f", bevel=0.45)                           # big head
    _eyes(k, 0.48, 2.6, 2.55, r=0.38, angry=True)
    k.box((1.0, 0.12, 0.2), (0, 2.66, 1.85), "#111111", bevel=0.04)                          # frown
    for sx in (-1, 1):                                                                       # mandibles
        k.box((0.25, 0.8, 0.25), (sx * 0.45, 2.75, 1.55), dark, rot=(0, 0, sx * 25), bevel=0.08)
    gold = "#facc15"
    k.box((1.5, 1.2, 0.3), (0, 1.75, 3.35), gold, bevel=0.08)                                # crown band
    for i, x in enumerate((-0.55, 0.0, 0.55)):
        k.cyl(0.22, 0.6, (x, 1.75 + (0.35 if i == 1 else 0.0), 3.75), gold, r2=0.02, sides=4, bevel=0.0)
        k.sphere(0.1, (x, 2.3, 3.4), ("#ef4444", "#3b82f6", "#ef4444")[i])
    _antennae(k, 0.55, 1.75, 3.3, dark, "#a3e635", length=1.3)
    _legs(k, dark, half_w=1.0, ys=(0.9, 0.0, -0.9), z=1.0, thick=0.3, reach=1.2)
    _wings(k, 0.6, -0.2, 2.6, 3.2, 1.8, color="#e9d5ff", emit=0.4, tilt=25)


def dog(k, coat="#c58a50"):
    k.box((1.3, 2.6, 1.2), (0, 0, 1.55), coat, bevel=0.3)                                  # body
    k.box((1.15, 1.1, 1.05), (0, 1.55, 2.35), coat, bevel=0.3)                             # head
    k.box((0.7, 0.7, 0.5), (0, 2.25, 2.15), "#e8c79c", bevel=0.18)                         # snout
    k.sphere(0.16, (0, 2.62, 2.3), "#111111", rough=0.3)                                   # nose
    k.box((0.4, 0.04, 0.12), (0, 2.6, 1.98), "#7f1d1d", bevel=0.03)                        # mouth
    k.box((0.3, 0.15, 0.32), (0, 2.5, 1.8), "#f472b6", bevel=0.08)                         # tongue
    for sx in (-1, 1):
        k.sphere(0.13, (sx * 0.3, 2.1, 2.6), "#111111", rough=0.2)                         # eyes
        k.sphere(0.04, (sx * 0.27, 2.21, 2.65), "#ffffff", rough=0.2)
        k.box((0.3, 0.45, 0.7), (sx * 0.62, 1.4, 2.5), "#7c4a24", rot=(0, sx * -15, 0), bevel=0.1)   # floppy ears
        for y in (0.9, -0.9):
            k.box((0.38, 0.38, 1.0), (sx * 0.4, y, 0.5), coat, bevel=0.1)                  # legs
            k.box((0.42, 0.5, 0.18), (sx * 0.4, y + 0.08, 0.09), "#e8c79c", bevel=0.06)    # paws
    k.box((0.22, 0.9, 0.22), (0, -1.6, 2.2), coat, rot=(-40, 0, 0), bevel=0.08)            # tail
    k.box((1.2, 0.2, 0.25), (0, 1.0, 2.0), "#ef4444", bevel=0.06)                          # collar


def gatekeeper(k, pose="down", red=False):
    """The maze's Gatekeeper (2026-11-20): a hunched stone giant, mossy, heavy brow, glowing eyes (cyan, or red when
    it hunts), a big nose (it sniffs) and arms so long the fists hang by its ankles. Kid-sized like the other
    creatures: about 7.3 tall at scale 1, so scale 3.5-4.5 makes it 26-33 studs (the maze walls are 36).
    pose: "down" (arms hanging), "reach" (both arms straight forward, hands open), "wide" (arms out to the sides,
    wall to wall). Build variants and swap them with show/hide to change pose or eye colour."""
    import bpy
    st, st2, moss = "#a2a6aa", "#b3b6b8", "#4f9a3f"
    eye = "#ff2a2a" if red else "#5ef2ff"
    dark = eye                                                         # cracks glow with the eyes (reads at night)
    for sx in (-1, 1):                                                                    # legs + feet
        k.box((1.2, 1.3, 2.4), (sx * 0.8, -0.1, 1.3), st, rough=0.9, bevel=0.12)
        k.box((1.5, 1.9, 0.6), (sx * 0.8, 0.15, 0.3), st2, rough=0.9, bevel=0.12)
        k.box((0.7, 0.12, 0.07), (sx * 0.8, 0.56, 1.6), dark, emit=2.5, rough=0.9, bevel=0.0)       # knee crack
    k.box((2.9, 1.5, 0.9), (0, -0.1, 2.9), st2, rough=0.9, bevel=0.15)                   # hips
    k.box((3.8, 2.1, 2.9), (0, 0.1, 4.7), st, rot=(10, 0, 0), rough=0.9, bevel=0.2)       # hunched torso
    k.box((1.6, 0.12, 0.08), (0.6, 1.2, 4.2), dark, rot=(10, 0, 20), emit=2.5, rough=0.9, bevel=0.0)    # cracks
    k.box((0.08, 0.12, 1.0), (-0.9, 1.2, 5.2), dark, rot=(10, 12, 0), emit=2.5, rough=0.9, bevel=0.0)
    for sx in (-1, 1):                                                                    # mossy shoulders
        k.box((1.5, 1.9, 0.5), (sx * 1.6, 0.0, 6.25), moss, rough=0.95, bevel=0.15)
    k.box((2.2, 2.0, 1.8), (0, 0.75, 6.8), st2, rough=0.9, bevel=0.2)                     # head
    k.box((2.4, 0.7, 0.55), (0, 1.75, 7.35), st, rough=0.9, bevel=0.12)                   # heavy brow
    for sx in (-1, 1):
        k.box((0.6, 0.12, 0.3), (sx * 0.5, 1.78, 6.95), eye, emit=9.0, rough=0.4, bevel=0.03)   # glowing eyes
    k.box((0.55, 0.7, 0.75), (0, 1.95, 6.55), st, rough=0.9, bevel=0.12)                  # big nose
    k.box((1.3, 0.12, 0.14), (0, 1.77, 6.0), "#2b2f36", rough=0.9, bevel=0.0)                  # stone mouth slit
    k.box((1.2, 1.4, 0.4), (0.2, 0.6, 7.85), moss, rough=0.95, bevel=0.12)                # moss on its head
    for sx, nm in ((-1, "L"), (1, "R")):                                                  # long arms on pivots
        piv = bpy.data.objects.new("gk_arm_" + nm, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = k.root
        piv.location = (sx * 2.35, 0.2, 6.0)
        parts = [k.box((1.1, 1.1, 2.8), (0, 0, -1.4), st, rough=0.9, bevel=0.12),        # upper arm
                 k.box((1.2, 1.2, 2.6), (0, 0.05, -4.0), st2, rough=0.9, bevel=0.12),     # forearm
                 k.box((1.6, 1.4, 1.3), (0, 0.1, -5.9), st, rough=0.9, bevel=0.15),       # big hand
                 k.box((0.35, 0.4, 0.8), (-0.5, 0.55, -6.7), st2, rough=0.9, bevel=0.06),  # fingers
                 k.box((0.35, 0.4, 0.8), (0.0, 0.6, -6.75), st2, rough=0.9, bevel=0.06),
                 k.box((0.35, 0.4, 0.8), (0.5, 0.55, -6.7), st2, rough=0.9, bevel=0.06),
                 k.box((0.6, 0.12, 0.07), (0.1, 0.6, -2.6), dark, emit=2.5, rough=0.9, bevel=0.0)]    # elbow crack
        for o in parts:
            loc = o.location.copy()
            o.parent = piv
            o.location = loc
        if pose == "reach":
            piv.rotation_euler = (math.radians(95), 0, math.radians(sx * 6))
        elif pose == "wide":
            piv.rotation_euler = (math.radians(-15), math.radians(sx * 95), 0)
        else:
            piv.rotation_euler = (math.radians(6), math.radians(sx * 6), 0)


LARGO_GLB = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                         "assets", "creatures", "largo.glb")
LARGO_H = 10.0          # studs tall standing at scale 1 (twice a Roblox kid)

# Pose directions in the creature's armature space: +x forward, +y its left, +z up. (bone, (x, y, z)); "L"/"R"
# entries are mirrored. Arms: 002 upper, 003 forearm (right; 005/006 left). Legs: 010/011 right, 013/014 left.
# Spine/head: 007/008.
_LARGO_POSES = {
    "reach": [("Bone.002_02", (1.0, -0.22, 0.12)), ("Bone.003_03", (1.0, -0.06, 0.06)),
              ("Bone.005_05", (1.0, 0.22, 0.12)), ("Bone.006_06", (1.0, 0.06, 0.06)),
              ("Bone.008_08", (0.25, 0.0, 1.0))],
    "scream": [("Bone.002_02", (0.25, -1.0, 0.55)), ("Bone.003_03", (0.35, -0.6, 1.0)),
               ("Bone.005_05", (0.25, 1.0, 0.55)), ("Bone.006_06", (0.35, 0.6, 1.0)),
               ("Bone.008_08", (-0.3, 0.0, 1.0))],
    "happy": [("Bone.002_02", (0.1, -0.7, 1.0)), ("Bone.003_03", (0.15, -0.35, 1.0)),
              ("Bone.005_05", (0.1, 0.7, 1.0)), ("Bone.006_06", (0.15, 0.35, 1.0))],
    "hug": [("Bone.010_09", (0.75, -0.35, 0.7)), ("Bone.011_010", (0.2, -0.05, -1.0)),       # crouched behind
            ("Bone.013_011", (0.75, 0.35, 0.7)), ("Bone.014_012", (0.2, 0.05, -1.0)),       # someone, arms
            ("Bone.008_08", (0.35, 0.0, 1.0)),                                                # wrapped round
            ("Bone.002_02", (0.7, -0.6, -0.25)), ("Bone.003_03", (0.55, 1.0, -0.3)),           # their chest
            ("Bone.005_05", (0.7, 0.6, -0.3)), ("Bone.006_06", (0.55, -1.0, -0.38))],
    "sit": [("Bone.010_09", (0.75, -0.35, 0.7)), ("Bone.011_010", (0.2, -0.05, -1.0)),
            ("Bone.013_011", (0.75, 0.35, 0.7)), ("Bone.014_012", (0.2, 0.05, -1.0)),
            ("Bone.008_08", (0.75, 0.0, 1.0)),
            ("Bone.002_02", (0.9, -0.25, -0.35)), ("Bone.003_03", (0.25, 1.0, 0.15)),
            ("Bone.005_05", (0.9, 0.25, -0.45)), ("Bone.006_06", (0.25, -1.0, 0.1))],
}


def largo(k, opts):
    """El Largo (the user's monster, "PSX Horror Creature" by RunBun Studios, CC BY 4.0): a rigged glTF, about
    10 studs tall at scale 1, faces +y. Poses: walk (its own stalking cycle, looped; "walk:1.6" plays it faster),
    stand (rest), reach (arms straight out front), scream, happy (arms up), hug (arms wrapped round someone in front),
    sit (crouched hugging its knees), lie (on its back along x). "shake" adds a fast tremble."""
    import bpy
    from mathutils import Matrix, Vector
    pose = next((o for o in opts if o in ("walk", "stand", "reach", "sit", "hug", "happy", "scream", "lie")), "stand")
    rate = next((float(o) for o in opts if o.replace(".", "", 1).isdigit()), 1.0)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=LARGO_GLB)
    new = [o for o in bpy.data.objects if o not in before]
    for o in list(new):
        if o.name.startswith("Icosphere"):
            new.remove(o)
            bpy.data.objects.remove(o, do_unlink=True)
    top = next(o for o in new if o.parent is None)
    arm = next(o for o in new if o.type == "ARMATURE")
    mesh = next(o for o in new if o.type == "MESH")
    for o in new:                                   # everything into the scene collection, like the other parts
        for c in list(o.users_collection):
            c.objects.unlink(o)
        bpy.context.scene.collection.objects.link(o)
        o.name = k.name + "_" + o.name
    ad = arm.animation_data
    act = ad.action if ad else None
    if ad:
        ad.action = None
    for pb in arm.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    hold = bpy.data.objects.new(k.name + "_largo", None)      # our own holder: the glTF root keeps its Y-up fix
    bpy.context.scene.collection.objects.link(hold)
    top.parent = hold
    top = hold
    top.rotation_euler = (math.radians(90), 0, math.radians(float(os.environ.get("LARGO_Z", 90))))     # measured: this stands it up, facing +y
    bpy.context.view_layer.update()

    def _bbox():
        dg = bpy.context.evaluated_depsgraph_get()
        ev = mesh.evaluated_get(dg)
        me = ev.to_mesh()
        pts = [ev.matrix_world @ v.co for v in me.vertices]
        ev.to_mesh_clear()
        return (Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)]))
    lo, hi = _bbox()                                # rest pose (standing): sets the size
    s = LARGO_H / max(1e-6, hi.z - lo.z)
    top.scale = [v * s for v in top.scale]
    if pose == "walk" and act:                      # loop the stalking cycle (72 frames = 3 s) for the whole segment
        tr = ad.nla_tracks.new()
        st = tr.strips.new("walk", 1, act)
        st.scale = 1.0 / rate
        st.repeat = 200
    bpy.context.view_layer.update()
    for bn, d in _LARGO_POSES.get(pose, []):        # aim each bone (parents first) along its direction
        pb = arm.pose.bones.get(bn)
        if pb is None:
            continue
        m = pb.matrix.copy()
        y = Vector(d).normalized()
        x0 = m.to_3x3().col[0].normalized()
        x = (x0 - y * x0.dot(y))
        if x.length < 1e-4:
            x = Vector((0, 0, 1)).cross(y)
        x.normalize()
        z = x.cross(y)
        r = Matrix((x, y, z)).transposed().to_4x4()
        r.translation = m.translation
        pb.matrix = r
        bpy.context.view_layer.update()
    for ms in mesh.data.materials:                  # its own texture (black body, white mask), lit a little by
        if ms and ms.use_nodes:                     # itself so it still reads at night
            nt = ms.node_tree
            bs = nt.nodes.get("Principled BSDF")
            tex = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None)
            if bs and tex and "Emission Strength" in bs.inputs:
                nt.links.new(tex.outputs["Color"], bs.inputs["Emission Color"])
                bs.inputs["Emission Strength"].default_value = 0.25
    if pose == "lie":
        top.rotation_euler = (0, 0, math.radians(90))                   # on its side, face to the camera
    bpy.context.view_layer.update()
    lo, hi = _bbox()
    if pose in ("sit", "lie"):
        top.location -= Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    else:                                           # centre on the hips, not the reaching hands
        hip = arm.matrix_world @ arm.pose.bones["Bone_00"].head
        top.location -= Vector((hip.x, hip.y, lo.z))
    top.parent = k.root
    if "shake" in opts:                             # fast tremble on the body, whatever the root does
        import random
        rr = random.Random(7)
        base = arm.location.copy()
        amp = 0.09 / s
        for f in range(0, 361, 2):
            arm.location = base + Vector((rr.uniform(-amp, amp), rr.uniform(-amp, amp), rr.uniform(-amp, amp) * 0.5))
            arm.keyframe_insert("location", frame=f)


MUNECO_S = 7.0 / 2.44          # the snowman monster: 7 studs tall with its hat at scale 1


def muneco(k, opts):
    """The snowman monster ("Snowman Monster" by Batuhan13, CC BY 4.0), faces +y, 7 studs tall. Poses baked by
    herramientas/make_muneco.py: quieto, garra (claws forward), papel, abrazo, fiesta, mesa, idle, walk, derrite
    ("derrite:0.5" starts melting at 0.5 s). Worn: gorro, bufanda, cara (Pacu's face on a sheet), pantalones, carta."""
    import bpy
    import numpy as np
    from mathutils import Matrix, Vector
    S, fps = MUNECO_S, 24
    D = np.load(LARGO_GLB.replace("largo.glb", "muneco.npz"))
    pose = next((o for o in opts if o in D.files and o not in ("hat", "head")), "quieto")
    num = next((float(o) for o in opts if o.replace(".", "", 1).isdigit()), 1.0 if pose != "derrite" else 0.0)
    Q = D[pose][:, :, [0, 2, 1]] * np.array([-S, S, S], np.float32)              # glTF y-up facing +z -> z-up facing +y
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=LARGO_GLB.replace("largo.glb", "muneco.glb"))
    new = [o for o in bpy.data.objects if o not in before]
    src = next(o for o in new if o.type == "MESH" and len(o.data.vertices) == Q.shape[1])
    me = src.data.copy()
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)
    me.vertices.foreach_set("co", Q[0].ravel())
    for p in me.polygons:
        p.use_smooth = True
    if "gorro" in opts:                                                           # Pacu's hat replaces the witch hat
        pass
    ob = bpy.data.objects.new(k.name + "_muneco", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.vertex_groups.clear()
    ob.parent = k.root
    NF, END = len(Q), 260

    def phase(f):
        """-> [(key, weight)] at frame f"""
        t = (f - 1) / fps
        if pose == "derrite":
            u = min(1.0, max(0.0, (t - num) / 2.2)) * (NF - 1)
        else:
            per = {"walk": 0.76, "idle": 1.56}.get(pose, 1.5) / num
            u = (t / per * NF) % NF if NF > 2 else (0.5 - 0.5 * math.cos(2 * math.pi * t / per))
        a = int(u) % NF
        return a, (a + 1) % NF if pose != "derrite" else min(a + 1, NF - 1), u - int(u)
    ob.shape_key_add(name="Basis", from_mix=False)
    keys = []
    for i in range(NF):
        kb = ob.shape_key_add(name="p%d" % i, from_mix=False)
        kb.data.foreach_set("co", Q[i].ravel())
        keys.append(kb)
    last = None
    for f in range(0, END):
        a, c, u = phase(f)
        ws = [0.0] * NF
        ws[a] += 1 - u
        ws[c] += u
        for i, kb in enumerate(keys):
            if last is None or ws[i] or last[i]:
                kb.value = ws[i]
                kb.keyframe_insert("value", frame=f)
        last = ws
    if "gorro" in opts:
        vg = ob.vertex_groups.new(name="hat")
        vg.add([int(i) for i in np.nonzero(D["hat"])[0]], 1.0, "REPLACE")
        md = ob.modifiers.new("sin_sombrero", "MASK")
        md.vertex_group = "hat"
        md.invert_vertex_group = True
    for ms in me.materials:
        if ms and ms.use_nodes:
            nt = ms.node_tree
            bs = nt.nodes.get("Principled BSDF")
            if not bs or not bs.inputs["Base Color"].links:
                continue
            nt.links.new(bs.inputs["Base Color"].links[0].from_socket, bs.inputs["Emission Color"])
            bs.inputs["Emission Strength"].default_value = 0.22
            bs.inputs["Metallic"].default_value = 0.0
            for l in list(bs.inputs["Metallic"].links):
                nt.links.remove(l)
    # clothes hang from a holder that follows the head (rigid fit of the head's vertices, frame by frame)
    ref = D["quieto"].mean(0)[:, [0, 2, 1]] * np.array([-S, S, S])
    hd = np.nonzero(D["head"])[0][::9]
    R0, c0 = ref[hd], ref[hd].mean(0)
    fits = []
    for q in Q:
        A = q[hd]
        ca = A.mean(0)
        U, _, Vt = np.linalg.svd((R0 - c0).T @ (A - ca))
        d = np.sign(np.linalg.det(Vt.T @ U.T))
        R = Vt.T @ np.diag([1, 1, d]) @ U.T
        fits.append((R, ca - R @ c0))
    h = proplib.Kit(k.name + "_ropa")
    h.root.parent = k.root
    h.root.rotation_mode = "QUATERNION"
    if "gorro" in opts:
        proplib._gorro(h, 0.40 * S, (0, 0.42 * S, 1.74 * S))
    if "cara" in opts:
        proplib._cara_pacu(h, 0.70 * S, (0, 0.99 * S, 1.56 * S))
    if any(o in opts for o in ("gorro", "cara")):
        for f in range(0, END):
            a, c, u = phase(f)
            m = [Matrix.Translation(Vector(x[1])) @ Matrix(x[0].tolist()).to_4x4() for x in (fits[a], fits[c])]
            h.root.location = m[0].to_translation().lerp(m[1].to_translation(), u)
            h.root.rotation_quaternion = m[0].to_quaternion().slerp(m[1].to_quaternion(), u)
            h.root.keyframe_insert("location", frame=f)
            h.root.keyframe_insert("rotation_quaternion", frame=f)
    if "bufanda" in opts:
        proplib._bufanda(k, 0.375 * S, (0, 0.08 * S, 1.17 * S), 0.62 * S)
    if "pantalones" in opts:
        proplib._pantalones(k, 0.40 * S, (0, 0.05 * S, 0.0), 0.60 * S)
    if "carta" in opts:
        proplib._carta(k, 1.2, (0, 0.98 * S, 1.08 * S))


def build(style_spec, loc=(0, 0, 0), yaw=0.0, scale=1.0):
    style, _, arg = str(style_spec).partition(":")
    k = proplib.Kit("bug_" + style)
    if style == "beetle":
        beetle(k, cap=arg or None)
    elif style == "ladybug":
        ladybug(k, sash=(arg == "sash"))
    elif style == "firefly":
        firefly(k)
    elif style == "cootie":
        cootie(k)
    elif style == "queen":
        queen(k)
    elif style == "dog":
        dog(k)
    elif style == "gatekeeper":                      # "gatekeeper", "gatekeeper:reach", "gatekeeper:wide:red"
        opts = arg.split(":") if arg else []
        gatekeeper(k, pose=next((o for o in opts if o in ("down", "reach", "wide")), "down"), red="red" in opts)
    elif style == "largo":                           # "largo[:walk|stand|reach|sit|hug|happy|scream|lie][:shake]"
        largo(k, arg.split(":") if arg else [])
    elif style == "muneco":                          # "muneco:walk:gorro:bufanda" (see muneco)
        muneco(k, arg.split(":") if arg else [])
    elif style == "devorador":                       # "devorador:rugido" (see devorador.py)
        import devorador
        devorador.build(k, arg.split(":") if arg else [])
        import bpy
        for o in bpy.data.objects:                   # la luz del fuego crece con la bestia
            if o.name.startswith("devorador_luz") and not o.data.get("lista"):
                o.data["lista"], o.data.energy, o.data.shadow_soft_size = True, o.data.energy * scale * scale, scale
    elif style == "bestia":                          # "bestia:rugido" (see bestia.py)
        import bestia
        bestia.build(k, arg.split(":") if arg else [])
    else:
        raise ValueError("unknown creature style %r" % style_spec)
    k.root.location = loc
    k.root.rotation_euler = (0, 0, math.radians(yaw))
    k.root.scale = (scale, scale, scale)
    return k.root


def is_bug(style_spec):
    return str(style_spec).partition(":")[0] in STYLES
