"""gym: the school gymnasium set up for the festival (saved set; metadata in gym.json).

A 1.6-stud stage at the back (y -17..-7, x +-11) with red curtains and a FESTIVAL sign, two high windows on the
back wall at x +-15.5 (glass z 5.5..10.5; cover with the window_broken prop at y -16.4), bleachers and a hoop at
the far end (+y 22), a basketball court floor. Actors on stage: place [x, y, yaw, -1.6]. Audience on the floor
y -2..8 facing the stage (yaw 180). All walls and the ceiling are cutaways. Built for "tu_sombra" (2026-12-22).
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway, _noise_mat

X0, X1, Y0, Y1, H = -21.0, 21.0, -17.0, 22.0, 15.0


def build(rng, lk):
    floor = _noise_mat("gy_floor", "#d59a57", "#c98b49", scale=5.0, rough=0.35, bump=0.05)
    plane("gy_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, floor)
    wallc, low, trim = mat("gy_wall", "#dfe7f3", 0.85), mat("gy_low", "#1d4ed8", 0.7), mat("gy_trim", "#ffffff", 0.6)
    sky = emit_mat("gy_sky", "#bfe6ff" if not lk.get("night") else "#3a56b8", 1.4)
    yel = mat("gy_yellow", "#facc15", 0.6)

    def wall(name, c, size, p, n, extra=None):
        B = Batch(name)
        B.box((c[0], c[1], 2.0), (size[0], size[1], 4.0), low)
        B.box((c[0], c[1], 4.0 + (H - 4.0) / 2), (size[0], size[1], H - 4.0), wallc)
        B.box((c[0], c[1], 4.1), (size[0] + 0.1, size[1] + 0.1, 0.3), yel)
        objs = []
        if extra:
            objs = extra(B) or []
        cutaway(B.build() + objs, p, n)

    def back(B):
        for x in (-15.5, 15.5):
            B.box((x, Y0 + 0.15, 8.0), (5.8, 0.3, 5.8), trim)
            B.box((x, Y0 + 0.35, 8.0), (5.0, 0.12, 5.0), sky)
        red, red2 = mat("gy_curtain", "#c81e3a", 0.8), mat("gy_curtain2", "#a3152d", 0.8)
        for i in range(22):
            x = -10.5 + i
            B.box((x, Y0 + 0.5 + 0.2 * (i % 2), 6.6), (1.0, 0.5, 10.0), red if i % 2 else red2)
        B.box((0, Y0 + 1.3, 11.6), (22.6, 0.6, 1.4), mat("gy_valance", "#facc15", 0.7))
        B.box((0, Y0 + 1.75, 9.6), (12.4, 0.2, 2.6), mat("gy_sign", "#4c1d95", 0.7))
        return [K.text("FESTIVAL", (0, Y0 + 1.95, 9.6), 2.0, "#ffe45e", emit=1.0)]

    def front(B):
        steel, seat = mat("gy_steel", "#94a3b8", 0.5), mat("gy_seat", "#2563eb", 0.6)
        for x in (-13.5, 13.5):
            for k in range(4):
                B.box((x, Y1 - 0.9 - (3 - k) * 1.5, 0.6 + k * 1.1), (12.0, 1.5, 1.2 + 0.0 * k), steel)
                B.box((x, Y1 - 0.9 - (3 - k) * 1.5, 1.25 + k * 1.1), (12.0, 1.2, 0.14), seat)
        B.box((0, Y1 - 0.8, 10.2), (6.0, 0.3, 4.0), trim)
        B.box((0, Y1 - 1.0, 9.7), (2.2, 0.1, 1.6), mat("gy_red", "#ef4444", 0.6))
        for a in range(10):
            t = a * math.pi / 5
            B.box((1.0 * math.cos(t), Y1 - 2.0 + 1.0 * math.sin(t), 8.6), (0.5, 0.5, 0.15), mat("gy_rim", "#f97316", 0.5))

    def side(face, X):
        def f(B):
            cols = ("#ef4444", "#22c55e", "#f59e0b", "#a855f7")
            for k in range(5):
                B.box((X + face * 0.2, -11.0 + k * 7.0, 9.5), (0.12, 2.6, 4.0), mat("gy_p%d" % (k % 4), cols[k % 4], 0.7))
        return f

    wall("gy_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back)
    wall("gy_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0), front)
    wall("gy_left", (X0 - 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0), side(1, X0))
    wall("gy_right", (X1 + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0), side(-1, X1))
    G = Batch("gy_stage")
    G.box((0, -12.0, 0.78), (23.0, 10.0, 1.56), mat("gy_stage", "#7c4a24", 0.6))
    G.box((0, -12.0, 1.58), (23.0, 10.0, 0.04), mat("gy_boards", "#b4713a", 0.45))
    G.box((0, -6.95, 1.3), (23.0, 0.12, 0.35), yel)
    G.build()
    L = Batch("gy_lines")
    L.box((0, 8.0, 0.015), (38.0, 0.25, 0.02), trim)
    for x in (-19.0, 19.0):
        L.box((x, 7.0, 0.015), (0.25, 26.0, 0.02), trim)
    L.build(shadows=False)
    C = Batch("gy_ceiling")
    C.box((0, 2, H + 0.2), (X1 - X0 + 60, Y1 - Y0 + 60, 0.4), mat("gy_ceil", "#eef2f7", 0.8))
    for x in (-11, 0, 11):
        for y in (-8, 4, 15):
            C.box((x, y, H - 0.15), (4.0, 1.4, 0.3), emit_mat("gy_lamp", "#ffffff", 3.0 * lk.get("lights", 1.0)))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    k = lk.get("lights", 1.0)
    K.area_light((0, -5.0, H - 0.5), (24.0, 16.0), 1500.0 * k, "#fff8ec", shadow=True, square=True)
    K.area_light((0, 13.0, H - 0.5), (24.0, 14.0), 1200.0 * k, "#fff8ec", shadow=False, square=True)
    S.point((0, 2.0, 9.0), "#ffffff", 300.0 * k, 1.0)
    S.point((0, -4.0, 9.0), "#fff1dc", 350.0 * k, 1.0)
