"""Prop library metadata (no Blender). The geometry lives in render/proplib.py; this file says how big each prop is,
whether it can be held, how a hand holds it, and where the furniture surfaces are in each set.

Use in plan.json:
    "props": [{"prop": "cookie_jar", "on": "dining_table", "x": -3},            # sits on the table top
              {"prop": "lamp_broken", "pos": [1.6, -1.0, 0], "yaw": 30}]        # on the floor
    {"who": "leo", "do": "hold", "item": "controller", "at": "w2", "until": "w9"}   # in the right hand
"""

# name: size (x, y, z studs, base at z=0, front = +y), hand: can be held. Held items use the classic Roblox tool
# hold: the right arm points forward and the item sits upright in the fist, its front (+y) pointing away from the
# body (grip computed by grip()). Optional per-item "grip" (x, y, z in arm space) / "hold_rot" overrides.
PROPS = {
    # memes recortados (assets/memes), 1 stud de alto: el tamaño va en "scale"
    "meme_vid_esqueleto": dict(size=(1.30, 0.1, 1.0)),          # con movimiento
    "meme_vid_glorp_repitan": dict(size=(1.40, 0.1, 1.0)),
    "meme_vid_glorp_golpe": dict(size=(1.75, 0.1, 1.0)),
    "meme_vid_glorp_tranqui": dict(size=(1.49, 0.1, 1.0)),
    "basketball": dict(size=(1.3, 1.3, 1.3)),
    "portal_azul": dict(size=(7.2, 0.6, 7.2)),
    "portal_dorado": dict(size=(7.2, 0.6, 7.2)),
    "pelo_siete": dict(size=(1.6, 1.6, 1.6), hand=True),
    "pelo_diez": dict(size=(1.6, 1.6, 1.6), hand=True),
    "gorro_huss": dict(size=(1.6, 1.6, 1.6), hand=True),
    "meme_vid_gucci_morty": dict(size=(0.449, 0.1, 1.0)),
    "meme_gucci_zapas": dict(size=(0.449, 0.1, 1.0)),
    "meme_escudo": dict(size=(0.99, 0.1, 1.0)),
    "meme_peluca": dict(size=(1.65, 0.1, 1.0)),
    "meme_punch_estrella": dict(size=(1.0, 0.1, 1.0)),
    "meme_auto": dict(size=(0.81, 0.1, 1.0)),
    "meme_vid_punch": dict(size=(1.38, 0.1, 1.0)),
    "meme_vid_auto": dict(size=(0.736, 0.1, 1.0)),
    "meme_vid_punch_estrella": dict(size=(1.0, 0.1, 1.0)),
    "meme_vid_medidor": dict(size=(1.3, 0.1, 1.0)),
    "meme_vid_jimothy_rueda": dict(size=(1.0, 0.1, 1.0)),
    "meme_vid_fuegos": dict(size=(1.5, 0.1, 1.0)),
    "meme_pacu": dict(size=(0.96, 0.1, 1.0)),
    "reloj_torre": dict(size=(8.8, 8.1, 30.2)),
    "campana_torre": dict(size=(3.7, 3.7, 0.4)),
    "reloj_torre_antes": dict(size=(8.8, 8.1, 30.2)),
    "poste": dict(size=(1.0, 2.0, 8.5)),
    "mesa_rota": dict(size=(5.8, 2.4, 2.4)),
    "mesa_alcalde": dict(size=(5.8, 2.4, 2.7)),
    "meme_vid_aplauso": dict(size=(0.70, 0.1, 1.0)),
    "meme_vid_patryk": dict(size=(0.54, 0.1, 1.0)),
    "meme_aplauso": dict(size=(0.83, 0.1, 1.0)),
    "meme_chile": dict(size=(0.81, 0.1, 1.0)),
    "meme_cortisol": dict(size=(1.33, 0.1, 1.0)),
    "meme_esqueleto": dict(size=(1.25, 0.1, 1.0)),
    "meme_folk": dict(size=(0.67, 0.1, 1.0)),
    "meme_glorp": dict(size=(0.96, 0.1, 1.0)),
    "meme_jimothy": dict(size=(1.09, 0.1, 1.0)),
    "meme_patryk": dict(size=(0.44, 0.1, 1.0)),
    "meme_pollito": dict(size=(1.30, 0.1, 1.0)),
    "meme_punch": dict(size=(1.49, 0.1, 1.0)),
    "meme_saxofon": dict(size=(0.90, 0.1, 1.0)),
    # Short de las sillas
    "billetes": dict(size=(1.6, 0.3, 1.5), hand=True),
    "pluma": dict(size=(0.7, 0.5, 2.4), hand=True, grip=(0.0, 0.0, -1.5), hold_rot=(180.0, 0.0, 0.0)),
    "billetera": dict(size=(1.5, 0.5, 1.2)),
    "bandeja": dict(size=(2.0, 2.0, 0.8), hand=True),
    # hand props
    "controller":   dict(size=(1.4, 0.8, 0.45), hand=True),
    "mug":          dict(size=(0.9, 0.7, 0.9), hand=True),
    "knife":        dict(size=(0.25, 2.0, 0.12), hand=True),
    "soda":         dict(size=(0.55, 0.55, 1.0), hand=True),
    "toothbrush":   dict(size=(0.18, 1.5, 0.2), hand=True),
    "ticket":       dict(size=(1.0, 0.04, 0.55), hand=True),
    "remote":       dict(size=(0.4, 1.3, 0.18), hand=True),
    "cookie":       dict(size=(0.6, 0.6, 0.15), hand=True),
    "pizza_slice":  dict(size=(1.0, 1.4, 0.15), hand=True),
    "homework":     dict(size=(1.3, 1.7, 0.12), hand=True),
    "phone":        dict(size=(0.55, 0.12, 0.95), hand=True),          # built in blender_render._hand_item
    "camera":       dict(size=(1.0, 0.6, 0.65), hand=True),
    # table / floor props
    "lamp":         dict(size=(1.4, 1.4, 3.2)),
    "lamp_broken":  dict(hand=True, size=(3.0, 2.4, 0.6)),
    "mud":          dict(size=(4.5, 3.5, 0.06)),
    "cookie_jar":   dict(size=(1.3, 1.3, 1.7)),
    "plates_broken": dict(size=(3.2, 2.6, 0.2)),
    "plate_stack":  dict(size=(1.6, 1.6, 0.7)),
    "pizza_box":    dict(size=(2.4, 2.4, 0.5), hand=True),          # held flat, like a tray
    "nest":         dict(size=(1.8, 1.8, 0.7)),
    "night_light":  dict(size=(0.5, 0.25, 0.7)),
    "homework_desk": dict(size=(2.2, 1.6, 0.2)),
    "console":      dict(size=(3.0, 1.6, 2.6)),
    "skateboard":   dict(size=(0.9, 2.8, 0.45)),
    "bike":         dict(size=(0.7, 4.6, 3.0)),
    "swing_set":    dict(size=(10.0, 4.0, 7.0)),
    "bleachers":    dict(size=(12.0, 6.0, 4.5)),
    "stairs":       dict(size=(5.0, 6.0, 3.0)),
    "remote_floor": dict(size=(0.4, 1.3, 0.18)),
    "tray":         dict(size=(1.8, 1.3, 0.55), hand=True),
    # cooties (2026-11-19)
    "marker":       dict(size=(0.5, 0.5, 2.7), hand=True),
    "pool_noodle":  dict(size=(0.64, 5.0, 0.64), hand=True, grip=(0.0, 0.0, -1.7)),
    "oven_mitt":    dict(size=(0.9, 0.7, 1.0), hand=True),
    "mailbag":      dict(size=(1.5, 0.6, 1.4), hand=True),
    "microphone":   dict(size=(1.2, 1.2, 4.9)),
    "soccer_ball":  dict(size=(1.3, 1.3, 1.3)),
    "cereal_bowl":  dict(size=(1.6, 1.6, 0.7)),
    "wedding_arch": dict(size=(8.0, 1.0, 7.8)),
    "rocking_chair": dict(size=(2.2, 2.8, 4.0)),
    "shelf_photo":  dict(size=(3.0, 0.9, 1.4)),
    "sandbox":      dict(size=(9.0, 8.4, 0.9)),
    "slide":        dict(size=(3.0, 11.0, 6.4)),
    "jungle_gym":   dict(size=(6.4, 3.4, 5.0)),
    "exam_bed":     dict(size=(2.7, 6.1, 3.2)),
    "medical_cabinet": dict(size=(4.1, 1.7, 5.2)),
    # the maze (2026-11-20)
    "maze_door":    dict(size=(7.4, 2.0, 36.0)),
    "maze_slab":    dict(size=(16.0, 3.0, 36.0)),
    "door_leaf":    dict(size=(3.6, 0.4, 5.6)),
    "statue_broken": dict(size=(4.4, 4.4, 8.4)),
    "puddle":       dict(size=(4.4, 4.4, 0.1)),
    "fallen_slab":  dict(size=(9.0, 7.0, 7.5)),
    "map_paper":    dict(size=(1.5, 0.05, 1.15), hand=True),
    "map_stack":    dict(size=(2.6, 2.0, 9.8)),
    "map_pile":     dict(size=(3.0, 2.0, 0.4)),
    "pizza_box_open": dict(size=(2.4, 2.4, 2.6), hand=True),
    "finish_ribbon": dict(size=(8.4, 0.6, 4.8)),
    # the shadows (2026-12-22)
    "spinner_rojo": dict(size=(2.3, 0.3, 2.3), hand=True, grip=(0.0, 0.70, -1.75)),
    "spinner_azul": dict(size=(2.3, 0.3, 2.3), hand=True, grip=(0.0, 0.70, -1.75)),
    "spinner_verde": dict(size=(2.3, 0.3, 2.3), hand=True, grip=(0.0, 0.70, -1.75)),
    "spinner_amarillo": dict(size=(2.3, 0.3, 2.3), hand=True, grip=(0.0, 0.70, -1.75)),
    "spinner_violeta": dict(size=(2.3, 0.3, 2.3), hand=True, grip=(0.0, 0.70, -1.75)),
    "botella": dict(size=(0.8, 0.8, 1.9), hand=True),
    "mic":          dict(size=(0.7, 0.7, 1.5), hand=True),
    "soup":         dict(size=(2.0, 2.0, 0.9)),
    "car":          dict(size=(14.5, 6.2, 4.4)),
    "window_broken": dict(size=(5.0, 0.4, 5.0)),
    "glass_shard":  dict(size=(1.0, 1.0, 0.6)),
    "moving_box":   dict(size=(2.2, 2.0, 1.8)),
    # the dancing town (2026-12-22)
    "void_hole":    dict(size=(4.4, 4.4, 0.3)),
    "grieta":       dict(size=(4.0, 4.0, 0.1)),
    "zapatilla":    dict(size=(1.1, 1.66, 0.8), hand=True),
    "zapatilla_suelta": dict(size=(1.6, 2.2, 0.8), hand=True),
    "zapato_azul":  dict(size=(1.1, 1.66, 0.8), hand=True),
    "puesto_zapatos": dict(size=(9.6, 3.6, 8.6)),
    "sillon":       dict(size=(4.5, 5.4, 5.0)),
    "sillon_doble": dict(size=(6.6, 5.4, 5.0)),
    "banquito":     dict(size=(1.8, 1.8, 1.7)),
    "bisturi":      dict(size=(0.25, 1.9, 0.25), hand=True),
    "pozo_pared":   dict(size=(0.1, 0.1, 1.0)),
    "luz_rayo":     dict(size=(0.1, 0.1, 7.0)),
    # the stealing snowmen (2026-12-23)
    "gorro":        dict(size=(1.6, 1.6, 1.6), hand=True),
    "bufanda":      dict(size=(1.8, 1.8, 0.6), hand=True),
    "bota":         dict(size=(1.2, 1.6, 1.3), hand=True),
    "abrigo":       dict(size=(2.2, 1.3, 2.1), hand=True),
    "manga":        dict(size=(1.2, 1.2, 1.6), hand=True),
    "papel_carta":  dict(size=(2.9, 0.1, 2.0), hand=True),
    "helado":       dict(size=(1.3, 1.3, 1.5), hand=True),
    "marco_ventana": dict(size=(0.1, 0.1, 1.0)),
    "ventana_abierta": dict(size=(0.1, 0.1, 1.0)),
    "regalos":      dict(size=(4.2, 1.8, 1.7)),
}
HAND = {k for k, v in PROPS.items() if v.get("hand")}

# Furniture tops per set: name -> (x0, y0, x1, y1, z). A prop "on" one gets z = top and x/y clamped inside.
SURFACES = {
    "dining_room": {"dining_table": (-10.0, -8.4, 10.0, -3.6, 3.05)},
    "bedroom": {"desk": (8.7, -0.5, 11.6, 5.3, 3.15), "bed": (-11.4, -8.0, -5.4, 2.0, 2.5)},
    "cafeteria": {"caf_table_l": (-26.0, 3.8, -17.0, 6.2, 3.1), "caf_table_r": (17.0, 3.8, 26.0, 6.2, 3.1)},
    "map_room": {"desk": (-4.0, -4.4, 4.0, -1.6, 3.1)},
    "classroom": {"desk%d" % (i + 1): (x - 1.8, y - 1.2, x + 1.8, y + 1.2, 2.71) for i, (x, y) in
                  enumerate(((-3.5, -3.0), (3.5, -3.0), (-10.5, -10.5), (-3.5, -10.5), (3.5, -10.5), (10.5, -10.5)))},
}


# Seats per set: name -> (x, y, yaw, h). yaw = the way the sitter faces (0 = toward the camera side +y).
SEATS = {
    "dining_room": {"chair%d" % (i + 1): (x, -10.0, 0.0, 1.55) for i, x in enumerate((-8, -4, 0, 4, 8))},
    "park": {"bench%d" % (i + 1): (x, -4.6, 0.0, 1.45) for i, x in enumerate((-22.0, -6.0, 10.0, 34.0))},
    "school_front": {"bench": (30.0, 3.9, 0.0, 1.6)},
    "bedroom": {"bed": (-5.9, -3.0, -90.0, 2.5)},
    "map_room": {"chair": (0.0, -6.4, 0.0, 1.6)},
    "classroom": {"desk%d" % (i + 1): (x, y - 3.0, 0.0, 1.43) for i, (x, y) in
                  enumerate(((-3.5, -3.0), (3.5, -3.0), (-10.5, -10.5), (-3.5, -10.5), (3.5, -10.5), (10.5, -10.5)))},
}
SEATS["classroom_festival"] = SEATS["classroom"]
SEATS["sillones"] = dict({"pacu": (-1.25, 0.0, 0.0, 1.7), "abuela": (1.25, 0.0, 0.0, 1.7), "banquito": (8.6, 2.6, 0.0, 1.7)},
                         **{"s%d" % i: (x, y, 0.0, 1.7) for i, (x, y) in enumerate(
                             ((-8.0, -1.0), (8.0, -4.5), (-14.5, -4.5), (14.5, -1.0), (-5.0, -9.0), (2.5, -9.5), (-11.5, -11.5), (10.0, -12.5), (17.0, -9.5)))})
SEATS["cena_navidad"] = dict(SEATS["dining_room"], sillon=(4.6, 0.6, -12.0, 1.7))
SURFACES["cena_navidad"] = SURFACES["dining_room"]
SURFACES["cocina"] = {"mesada": (-3.0, -7.4, 3.0, -4.6, 3.2)}
SURFACES["classroom_festival"] = SURFACES["classroom"]
SWING_SEATS = ((-2.2, 0.0), (2.2, 0.0))       # seat offsets inside a swing_set prop; seat top 1.66


def seat(set_name, name, props=()):
    """-> dict(x, y, yaw, h) for a named seat in the set, or "swing1"/"swing2" on a swing_set prop in the beat."""
    import math
    if name.startswith("swing"):
        k = int(name[5:] or 1) - 1
        for p in props:
            if p.get("prop") == "swing_set":
                ox, oy = SWING_SEATS[k]
                c, s = math.cos(math.radians(p.get("yaw", 0))), math.sin(math.radians(p.get("yaw", 0)))
                x, y = p["pos"][0] + ox * c - oy * s, p["pos"][1] + ox * s + oy * c
                return dict(x=x, y=y, yaw=p.get("yaw", 0), h=1.66)
        raise ValueError("sit on %r: the beat has no swing_set prop" % name)
    x, y, yaw, h = SEATS[set_name][name]
    return dict(x=x, y=y, yaw=yaw, h=h)


def grip(name):
    """-> (loc, rot_deg) of a held item in the right arm's space (arm local -z runs shoulder -> fist, arm local +y
    = world up when the arm points forward)."""
    info = PROPS.get(name, {})
    sx, sy, sz = info.get("size", (0.5, 0.5, 0.5))
    loc = info.get("grip", (0.0, -sz * 0.5 + 0.25, -1.6 - max(0.0, sy / 2 - 0.35)))
    return loc, info.get("hold_rot", (-90.0, 0.0, 0.0))


def size(name):
    return PROPS[name]["size"]


def place_on(set_name, on, x=None, y=None):
    """-> (x, y, z) on top of furniture `on` in `set_name` (x/y default to its middle, clamped inside)."""
    x0, y0, x1, y1, z = SURFACES[set_name][on]
    x = (x0 + x1) / 2 if x is None else min(max(x, x0 + 0.5), x1 - 0.5)
    y = (y0 + y1) / 2 if y is None else min(max(y, y0 + 0.5), y1 - 0.5)
    return x, y, z
