"""cena_navidad: Christmas Eve dinner room (saved set, built from dining_room): red/green table, tree, fireplace,
snowy night outside the windows. Camera side +y; every wall is a cutaway. Same chairs and table as dining_room."""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane, cutaway


def build(rng, lk):
    X0, X1, Y0, Y1, H = -18.0, 18.0, -13.0, 11.0, 11.0
    planks = _noise_mat("cn_planks", "#a8683a", "#96592f", scale=6.0, rough=0.5, bump=0.1, detail=2)
    plane("cn_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, planks)
    wall, wain = mat("cn_wall", "#f2e3c0", 0.8), mat("cn_wain", "#1f5b46", 0.6)
    trim = mat("trim", "#fff8ec", 0.5)
    sky = emit_mat("cn_window", "#27407f", 0.9)
    leaves = [mat("leaf%d" % i, c, 0.7) for i, c in enumerate(("#1f7a3d", "#2e9e50", "#d62839", "#1f7a3d"))]

    luces = [emit_mat("cn_luz%d" % i, c, 3.0) for i, c in enumerate(("#ff4d4d", "#ffd84d", "#4dff88", "#4da6ff"))]

    def wall_group(name, center, size, p, n, extra=None):
        B = Batch(name)
        cx, cy = center
        B.box((cx, cy, 2.0), (size[0], size[1], 4.0), wain)
        B.box((cx, cy, 4.0 + (H - 4.0) / 2), (size[0], size[1], H - 4.0), wall)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def back(B):                                    # windows with autumn light, garland, pictures
        for x in (-11.0, 0.0, 11.0):
            B.box((x, Y0 + 0.3, 6.0), (5.4, 0.2, 4.8), trim)
            B.box((x, Y0 + 0.42, 6.0), (4.8, 0.1, 4.2), sky)
            B.box((x, Y0 + 0.5, 6.0), (0.2, 0.1, 4.2), trim)
            B.box((x, Y0 + 0.5, 6.0), (4.8, 0.1, 0.2), trim)
            B.box((x, Y0 + 0.55, 4.1), (4.8, 0.2, 0.5), mat("cn_nieve", "#f4f9ff", 0.6))
            for q in range(9):
                B.box((x - 2.1 + rng.uniform(0, 4.2), Y0 + 0.5, 4.6 + rng.uniform(0, 3.2)), (0.13, 0.05, 0.13), emit_mat("cn_copo", "#ffffff", 1.4))
        for k in range(40):                         # leaf garland along the top
            x = X0 + 1 + k * (X1 - X0 - 2) / 39
            B.box((x, Y0 + 0.4, 9.6 + 0.3 * math.sin(k * 0.8)), (0.9, 0.3, 0.6), leaves[k % 4])
            B.box((x, Y0 + 0.65, 9.35 + 0.3 * math.sin(k * 0.8)), (0.22, 0.22, 0.22), luces[k % 4])

    def right(B):                                   # kitchen counter + cabinets on x = +X1
        B.box((X1 - 1.5, 3.0, 1.7), (3.0, 12.0, 3.4), mat("cabinet", "#6b8f71", 0.6))
        B.box((X1 - 1.5, 3.0, 3.5), (3.2, 12.2, 0.3), mat("counter_top", "#efe7da", 0.3))
        B.box((X1 - 0.6, 3.0, 7.6), (1.2, 12.0, 3.0), mat("cabinet", "#6b8f71", 0.6))
        B.box((X1 - 1.2, -1.0, 3.9), (1.0, 1.6, 0.5), mat("cutboard", "#c58a50", 0.6))

    wall_group("cn_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back)
    wall_group("cn_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0))
    wall_group("cn_left", (X0 - 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0))
    wall_group("cn_right", (X1 + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X1 - 3.2, 0, 0), (-1, 0, 0), right)
    # dinner table along x behind the actors
    T = Batch("table")
    wood = mat("table_wood", "#6e3b1f", 0.5)
    T.box((0, -6.0, 2.8), (20.0, 5.0, 0.4), wood)
    for x in (-9.3, 9.3):
        for y in (-8.0, -4.0):
            T.box((x, y, 1.3), (0.5, 0.5, 2.6), wood)
    T.box((0, -6.0, 3.02), (20.4, 5.4, 0.06), mat("tablecloth", "#c8202f", 0.8))
    T.box((0, -6.0, 3.06), (20.6, 1.4, 0.04), mat("runner", "#f7f3e8", 0.8))
    plate, gold = mat("plate", "#fbfbf8", 0.3), mat("gold", "#d4a017", 0.3)
    for x in range(-8, 9, 4):
        for y in (-7.8, -4.2):
            T.cone((x, y, 3.06), 0.75, 0.75, 0.06, plate, sides=16)
    ham, glaze = mat("ham", "#c9625a", 0.5), mat("ham_glaze", "#a8452e", 0.5)
    T.cone((0, -6.0, 3.06), 1.4, 1.4, 0.08, gold, sides=20)                  # the ham (the last line)
    T.cone((0, -6.0, 3.12), 1.1, 0.9, 0.35, ham, sides=12)
    T.cone((0, -6.0, 3.47), 0.8, 0.5, 0.15, glaze, sides=12)
    for x, c in ((-5.0, "#d97b29"), (5.0, "#7b3f1c"), (-2.5, "#f1c27d"), (2.6, "#7cb342")):   # pies, dishes
        T.cone((x, -6.0, 3.06), 0.9, 0.9, 0.35, mat("dish%d" % int(x * 10), c, 0.5), sides=16)
    for x in (-7.5, 7.5):                                                    # candles
        T.box((x, -6.0, 3.6), (0.25, 0.25, 1.1), mat("candle", "#fff3e0", 0.5))
        T.box((x, -6.0, 4.25), (0.15, 0.15, 0.25), emit_mat("flame", "#ffb347", 6.0))
    for x in range(-8, 9, 4):                                                # chairs on the far side
        T.box((x, -10.0, 1.4), (1.8, 1.8, 0.3), wood)
        T.box((x, -10.85, 2.8), (1.8, 0.3, 2.8), wood)
    T.build()
    A = Batch("cn_arbol")                                                    # the tree, back left on screen
    for i in range(5):
        A.cone((12.8, -9.6, 1.2 + i * 1.55), 2.9 - i * 0.5, 1.0 - i * 0.18, 2.1, mat("cn_pino", "#17643a", 0.8), sides=12)
    A.cone((12.8, -9.6, 0.0), 0.5, 0.5, 1.3, mat("cn_tronco", "#6b4423", 0.8), sides=8)
    for i in range(34):
        z = 1.7 + i * 0.215
        rad, t = 2.75 - (z - 1.7) * 0.34, i * 2.4
        A.box((12.8 + math.cos(t) * rad, -9.6 + math.sin(t) * rad, z), (0.34, 0.34, 0.34), luces[i % 4])
    A.box((12.8, -9.6, 9.9), (0.8, 0.3, 0.8), emit_mat("cn_estrella", "#ffe45c", 4.0))
    A.build()
    H_ = Batch("cn_chimenea")                                                # fireplace, back right on screen
    ladr = mat("cn_ladrillo", "#a94a38", 0.85)
    for sx in (-1, 1):
        H_.box((-13.6 + sx * 2.1, -11.8, 2.4), (1.2, 2.2, 4.8), ladr)
    H_.box((-13.6, -11.8, 5.3), (5.8, 2.6, 0.7), mat("trim", "#fff8ec", 0.5))
    H_.box((-13.6, -12.2, 8.3), (4.0, 1.4, 5.4), ladr)
    H_.box((-13.6, -12.7, 2.4), (3.2, 0.3, 4.6), mat("cn_hollin", "#1d1512", 0.9))
    for q, (dx, hh) in enumerate(((-0.8, 1.6), (0, 2.4), (0.8, 1.8), (0.35, 1.3))):
        H_.cone((-13.6 + dx, -11.7, 0.5), 0.5, 0.05, hh, emit_mat("cn_fuego%d" % (q % 2), ("#ff8a2b", "#ffd04a")[q % 2], 3.5), sides=7)
    for q in range(3):
        H_.box((-15.1 + q * 1.5, -10.4, 4.3), (0.7, 0.2, 1.3), leaves[2 if q % 2 == 0 else 0])
    H_.build()
    S.point((-13.6, -10.0, 2.5), "#ff9a4a", 160.0, 0.8)
    osc = bool(lk.get("night"))                                       # lights out
    if not osc:
        S.point((0, -4.0, 7.0), "#ffcf8a", 160.0, 1.0)
    C = Batch("cn_ceiling")
    C.box((0, 0, H + 0.2), (X1 - X0 + 60, Y1 - Y0 + 60, 0.4), mat("ceiling", "#e6d6bd", 0.8))
    C.cone((0, -6.0, H - 0.3), 1.6, 0.6, 0.3, mat("chandelier", "#8a8f9e", 0.5) if osc else emit_mat("chandelier", "#ffe0a8", 2.0), sides=12)
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((0, -2.0, H - 1.2), (9.0, 9.0), 130.0 if osc else 620.0, "#a9b8ff" if osc else "#ffe8cc", shadow=True, square=True)
    K.area_light((0, Y0 + 1.0, 6.0), (30.0, 5.0), 40.0 if osc else 190.0, "#ffe0c0", shadow=False, rot=(math.radians(90), 0, 0))
