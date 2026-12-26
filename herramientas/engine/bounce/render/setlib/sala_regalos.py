"""sala_regalos: la sala de cena_navidad sin mesa: arbolito a la izquierda de la pantalla, regalos abajo, alfombra y chimenea."""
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
        for x in (-15.5, 0.0, 14.5):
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
    R = Batch("sr_alfombra")
    R.cone((0, -3.0, 0.0), 7.5, 7.5, 0.06, mat("sr_alf", "#b3273a", 0.95), sides=40)
    R.cone((0, -3.0, 0.03), 6.4, 6.4, 0.06, mat("sr_alf2", "#f3e6c8", 0.95), sides=40)
    R.cone((0, -3.0, 0.06), 5.7, 5.7, 0.06, mat("sr_alf", "#b3273a", 0.95), sides=40)
    R.build()
    A = Batch("cn_arbol")                                                    # the tree, back left on screen
    for i in range(5):
        A.cone((7.6, -9.6, 1.2 + i * 1.55), 2.9 - i * 0.5, 1.0 - i * 0.18, 2.1, mat("cn_pino", "#17643a", 0.8), sides=12)
    A.cone((7.6, -9.6, 0.0), 0.5, 0.5, 1.3, mat("cn_tronco", "#6b4423", 0.8), sides=8)
    for i in range(34):
        z = 1.7 + i * 0.215
        rad, t = 2.75 - (z - 1.7) * 0.34, i * 2.4
        A.box((7.6 + math.cos(t) * rad, -9.6 + math.sin(t) * rad, z), (0.34, 0.34, 0.34), luces[i % 4])
    A.box((7.6, -9.6, 9.9), (0.8, 0.3, 0.8), emit_mat("cn_estrella", "#ffe45c", 4.0))
    for x, y, t, c, m in ((5.0, -7.2, 1.5, "#2563eb", "#ffd84d"), (10.2, -7.0, 1.8, "#16a34a", "#ffffff"), (7.4, -6.2, 1.2, "#a855f7", "#ffd84d"), (5.9, -8.6, 2.2, "#f59e0b", "#d62839")):
        cc, mm = mat("sr_r" + c, c, 0.5), mat("sr_m" + m, m, 0.5)
        A.box((x, y, t / 2), (t, t, t), cc); A.box((x, y, t / 2), (t * 0.2, t * 1.03, t * 1.02), mm); A.box((x, y, t / 2), (t * 1.03, t * 0.2, t * 1.02), mm); A.box((x, y, t + 0.1), (t * 0.35, t * 0.35, 0.25), mm)
    A.build()
    H_ = Batch("cn_chimenea")                                                # fireplace, back right on screen
    ladr = mat("cn_ladrillo", "#a94a38", 0.85)
    for sx in (-1, 1):
        H_.box((-8.6 + sx * 2.1, -11.8, 2.4), (1.2, 2.2, 4.8), ladr)
    H_.box((-8.6, -11.8, 5.3), (5.8, 2.6, 0.7), mat("trim", "#fff8ec", 0.5))
    H_.box((-8.6, -12.2, 8.3), (4.0, 1.4, 5.4), ladr)
    H_.box((-8.6, -12.7, 2.4), (3.2, 0.3, 4.6), mat("cn_hollin", "#1d1512", 0.9))
    for q, (dx, hh) in enumerate(((-0.8, 1.6), (0, 2.4), (0.8, 1.8), (0.35, 1.3))):
        H_.cone((-8.6 + dx, -11.7, 0.5), 0.5, 0.05, hh, emit_mat("cn_fuego%d" % (q % 2), ("#ff8a2b", "#ffd04a")[q % 2], 3.5), sides=7)
    for q in range(3):
        H_.box((-10.1 + q * 1.5, -10.4, 4.3), (0.7, 0.2, 1.3), leaves[2 if q % 2 == 0 else 0])
    H_.build()
    S.point((-8.6, -10.0, 2.5), "#ff9a4a", 160.0, 0.8)
    osc = bool(lk.get("night"))                                       # lights out
    if not osc:
        S.point((0, -4.0, 7.0), "#ffcf8a", 160.0, 1.0)
    C = Batch("cn_ceiling")
    C.box((0, 0, H + 0.2), (X1 - X0 + 60, Y1 - Y0 + 60, 0.4), mat("ceiling", "#e6d6bd", 0.8))
    C.cone((0, -6.0, H - 0.3), 1.6, 0.6, 0.3, mat("chandelier", "#8a8f9e", 0.5) if osc else emit_mat("chandelier", "#ffe0a8", 2.0), sides=12)
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((0, -2.0, H - 1.2), (9.0, 9.0), 130.0 if osc else 620.0, "#a9b8ff" if osc else "#ffe8cc", shadow=True, square=True)
    K.area_light((0, Y0 + 1.0, 6.0), (30.0, 5.0), 40.0 if osc else 190.0, "#ffe0c0", shadow=False, rot=(math.radians(90), 0, 0))
