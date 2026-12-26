"""cocina: a small warm kitchen (saved set): counter at y -6 behind the actors, fridge on screen right, stove, window."""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway


def build(rng, lk):
    plane("co_piso", -40, -40, 40, 40, 0.0, K.checker_mat("co_tiles", "#d8cdb8", "#5fa79f", 2.4, rough=0.35))
    W = Batch("co_pared")
    trim, wood, top = mat("trim", "#fff8ec", 0.5), mat("co_madera", "#d98a4a", 0.6), mat("counter_top", "#efe7da", 0.3)
    W.box((0, -9.75, 5.5), (40, 0.5, 11), mat("co_muro", "#ffe2a8", 0.8))
    W.box((0, -9.45, 4.6), (40, 0.1, 2.4), mat("co_azulejo", "#5fb3ab", 0.35))
    W.box((0, -9.4, 7.4), (5.4, 0.2, 3.8), trim)
    W.box((0, -9.28, 7.4), (4.8, 0.1, 3.2), emit_mat("co_vent", "#27407f", 0.9))
    W.box((0, -9.2, 7.4), (0.2, 0.1, 3.2), trim)
    for q in range(12):
        W.box((rng.uniform(-2.2, 2.2), -9.2, rng.uniform(6.0, 8.8)), (0.13, 0.05, 0.13), emit_mat("co_copo", "#ffffff", 1.4))
    for x in (-7.6, 7.6):
        W.box((x, -8.9, 8.2), (8.0, 1.6, 3.2), wood)
        for d in (-2, 2):
            W.box((x + d, -8.05, 8.2), (3.6, 0.1, 2.8), mat("co_puerta", "#e9a261", 0.6))
            W.box((x + d * 0.35, -7.95, 7.4), (0.2, 0.1, 0.6), trim)
    luces = [emit_mat("co_luz%d" % i, c, 3.0) for i, c in enumerate(("#ff4d4d", "#ffd84d", "#4dff88", "#4da6ff"))]
    for q in range(40):
        W.box((-14 + q * 0.72, -7.9 if abs(-14 + q * 0.72) > 3.4 else -9.1, 10.1 + 0.25 * math.sin(q * 0.9)), (0.24, 0.24, 0.24), luces[q % 4])
    cutaway(W.build(), (0, -9.5, 0), (0, 1, 0))
    C = Batch("co_mesada")
    C.box((0, -8.0, 1.5), (22, 2.8, 3.0), wood)
    C.box((0, -7.9, 3.1), (22.4, 3.2, 0.25), top)
    for q in range(7):
        C.box((-9 + q * 3, -6.55, 1.5), (2.7, 0.1, 2.5), mat("co_puerta", "#e9a261", 0.6))
        C.box((-8 + q * 3, -6.45, 2.3), (0.2, 0.1, 0.5), trim)
    C.box((6.0, -7.9, 3.28), (3.4, 2.6, 0.12), mat("co_horno", "#22262e", 0.3))
    C.cone((5.3, -7.7, 3.35), 0.8, 0.8, 0.9, mat("co_olla", "#d62839", 0.35), sides=16)
    C.box((-6.0, -7.6, 3.7), (1.8, 1.2, 0.9), mat("co_tosta", "#4ea8de", 0.3))
    C.build()
    F = Batch("co_heladera")
    F.box((-10.5, -7.2, 4.2), (4.6, 4.0, 8.4), mat("co_hel", "#eaf6ff", 0.25))
    F.box((-10.5, -5.1, 5.9), (4.4, 0.2, 4.8), mat("co_hel2", "#ffffff", 0.25))
    F.box((-10.5, -5.1, 1.8), (4.4, 0.2, 3.0), mat("co_hel2", "#ffffff", 0.25))
    F.box((-8.8, -4.9, 5.0), (0.25, 0.25, 2.2), mat("co_metal", "#94a3b8", 0.3))
    F.build()
    T = Batch("co_techo")
    T.box((0, 0, 11.2), (90, 90, 0.4), mat("co_cielo", "#e6d6bd", 0.8))
    cutaway(T.build(shadows=False), (0, 0, 11), (0, 0, -1))
    K.area_light((0, -1.0, 10.6), (9.0, 9.0), 480.0, "#fff0d8", shadow=True, square=True)
    K.area_light((0, 10.0, 8.0), (16.0, 6.0), 150.0, "#ffe8d0", shadow=False, rot=(math.radians(-60), 0, 0))
