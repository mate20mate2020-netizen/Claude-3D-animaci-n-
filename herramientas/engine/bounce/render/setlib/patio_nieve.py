"""patio_nieve: the snowy front garden of a house on Christmas Eve (saved set). The door (x 0, y -9) and two lit windows
behind the stage, fence, pines with lights, neighbour houses all around, falling snow. Camera side +y."""
import math

import bpy
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane


def build(rng, lk):
    night = bool(lk.get("night")) or lk["name"] == "night"
    plane("snow", -700, -700, 700, 700, 0.0, _noise_mat("snow", "#e6efff", "#ffffff", scale=10.0, rough=0.6, bump=0.2, detail=5))
    trim, cap = mat("pn_trim", "#fff8ec", 0.5), mat("pn_cap", "#f7fbff", 0.6)
    glass = emit_mat("pn_glass", "#ffd27a" if night else "#ffe3ad", 2.4 if night else 1.2)
    luces = [emit_mat("pn_luz%d" % i, c, 4.0 if night else 2.2) for i, c in enumerate(("#ff4d4d", "#ffd84d", "#4dff88", "#4da6ff"))]
    pino, tronco, puerta = mat("pn_pino", "#1d6b45", 0.8), mat("pn_tronco", "#6b4423", 0.8), mat("pn_puerta", "#b3202c", 0.45)

    def casa(B, x, y, w, h, c, face=1, big=False):                      # face +1: front looks to +y
        f = lambda d: y + face * d
        B.box((x, f(-6.0), h / 2), (w, 12.0, h), mat("pn_m" + c, c, 0.8))
        for k in range(7):                                               # stepped gable roof with thick snow
            ww = (w + 2.4) * (1 - k / 7.6)
            B.box((x, f(-6.0), h + 0.45 + k * 0.95), (ww, 13.6, 1.0), mat("pn_techo", "#8d4a55", 0.8))
            B.box((x, f(0.86), h + 0.45 + k * 0.95), (ww - 2.2, 0.2, 1.0), mat("pn_m" + c, c, 0.8))
            for s in (-1, 1):
                B.box((x + s * (ww / 2 - 0.55), f(-6.0), h + 1.05 + k * 0.95), (1.5, 13.9, 0.42), cap)
        B.box((x, f(0.75), h + 0.2), (w + 2.6, 0.7, 0.6), cap)
        B.box((x, f(0.1), 3.5), (4.6, 0.3, 7.0), trim)
        B.box((x, f(0.25), 3.3), (3.8, 0.3, 6.6), puerta)
        B.box((x - 1.4, f(0.5), 3.2), (0.3, 0.3, 0.3), mat("pn_oro", "#facc15", 0.3))
        for q in range(12):                                              # wreath
            a = q * math.pi / 6
            B.box((x + math.cos(a) * 0.75, f(0.5), 4.9 + math.sin(a) * 0.75), (0.48, 0.2, 0.48), pino)
            if q % 3 == 0:
                B.box((x + math.cos(a) * 0.75, f(0.65), 4.9 + math.sin(a) * 0.75), (0.2, 0.15, 0.2), luces[0])
        B.box((x, f(1.6), 0.2), (6.0, 3.0, 0.4), cap)
        for s in (-1, 1):
            X = x + s * w * 0.32
            B.box((X, f(0.1), 4.7), (5.6, 0.3, 4.6), trim)
            B.box((X, f(0.25), 4.7), (4.8, 0.2, 3.8), glass)
            B.box((X, f(0.4), 4.7), (0.2, 0.1, 3.8), trim)
            B.box((X, f(0.4), 4.7), (4.8, 0.1, 0.2), trim)
            B.box((X, f(0.6), 2.4), (6.0, 1.0, 0.5), cap)
        n = int(w / 0.9)
        for q in range(n):
            B.box((x - w / 2 + 0.5 + q * (w - 1) / (n - 1), f(1.0), h - 0.35 - 0.35 * abs(math.sin(q * 0.6))), (0.32, 0.32, 0.32), luces[q % 4])

    B = Batch("pn_casa")
    casa(B, 0, -9.0, 24.0, 10.0, "#c8553d")
    for q in range(20):                                                  # round attic window with a star
        a = q * math.pi / 10
        B.box((math.cos(a) * 1.5, -7.9, 13.2 + math.sin(a) * 1.5), (0.5, 0.2, 0.5), trim)
    for q in range(5):
        B.box((0, -7.95, 13.2), (2.4 - q * 0.45, 0.14, 0.5 + q * 0.45), glass)
    B.build()
    B = Batch("pn_vecinos")
    for x, y, c in ((-33, -12, "#4a7ba6"), (33, -12, "#d9a441"), (-62, -14, "#7a9e7e"), (62, -14, "#a66a8c")):
        casa(B, x, y, 20.0, 9.0, c)
    for x, c in ((-46, "#d9a441"), (-18, "#5b8e7d"), (10, "#b56576"), (38, "#4a7ba6")):
        casa(B, x, 48, 19.0, 9.0, c, -1)
    B.build()
    B = Batch("pn_jardin")
    def arbol(x, y, s, lit=True):
        B.cone((x, y, 0), 0.5 * s, 0.4 * s, 1.6 * s, tronco, 7)
        for i in range(4):
            r = (2.9 - i * 0.62) * s
            B.cone((x, y, (1.2 + i * 1.7) * s), r, r * 0.35, 2.0 * s, pino, 10)
            B.cone((x, y, (2.35 + i * 1.7) * s), r * 0.62, r * 0.3, 0.95 * s, cap, 10)
            if lit:
                for q in range(7):
                    a = q * 0.9 + i
                    B.box((x + math.cos(a) * r * 0.97, y + math.sin(a) * r * 0.97, (1.3 + i * 1.7) * s), (0.34, 0.34, 0.34), luces[(q + i) % 4])
    for x, y, s in ((-15.5, -6, 1.15), (15.5, -6, 1.0), (-19, 2, 0.9), (20, 3, 1.1), (-48, -6, 1.3), (48, -4, 1.3), (-24, 40, 1.3), (24, 39, 1.2), (-5, 40, 1.0)):
        arbol(x, y, s)
    for s in (-1, 1):                                                    # picket fence, open towards the camera
        for q in range(12):
            B.box((s * 23.5, -9 + q * 2.0, 1.2), (0.3, 0.9, 2.4), trim)
            B.box((s * 23.5, -9 + q * 2.0, 2.5), (0.45, 1.0, 0.25), cap)
        B.box((s * 23.5, 2, 1.5), (0.2, 23, 0.3), trim)
    for q in range(11):                                                  # candy canes along the path
        if q in (0, 3, 6):
            for s in (-1, 1):
                for k in range(6):
                    B.box((s * 4.2, -5.5 + q * 0.4, 0.3 + k * 0.45), (0.3, 0.3, 0.45), mat("pn_rojo", "#e0242c", 0.4) if k % 2 else trim)
    for i in range(26):
        x, y = rng.uniform(-60, 60), rng.uniform(-7, 34)
        if abs(x) > 12:
            B.cone((x, y, -0.3), rng.uniform(1.2, 2.6), 0.5, rng.uniform(0.5, 0.9), cap, 10)
    B.build()
    copo = emit_mat("pn_copo", "#ffffff", 1.1 if not night else 0.9)
    for g in range(3):                                                   # falling snow: three sheets, looping downwards
        C = Batch("pn_nieve%d" % g)
        for i in range(190):
            s = rng.uniform(0.06, 0.12)
            C.box((rng.uniform(-26, 26), rng.uniform(-8, 1.2), rng.uniform(0, 44)), (s, s, s), copo)
        for o in [q for q in C.build(shadows=False) if q is not None]:
            v = 3.2 + g * 0.9
            for f, dz in ((0, 0.0), (240, -10.0 * v)):
                o.location = (0.5 * g * f / 240, 0, dz + 12)
                o.keyframe_insert("location", frame=f)
            try:
                for fc in o.animation_data.action.fcurves:
                    for kp in fc.keyframe_points:
                        kp.interpolation = "LINEAR"
            except Exception:
                pass
    if night:
        for x, y, z, c, e in ((-8, -5, 6, "#ffc978", 420.0), (8, -5, 6, "#ffc978", 420.0), (0, 9, 11, "#bcd0ff", 700.0)):
            S.point((x, y, z), c, e, 1.2)
