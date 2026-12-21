"""classroom: a school classroom on exam day (saved set; metadata in classroom.json).

Student desks face the camera (+y). Front row: desk1 (x -3.5) and desk2 (x 3.5), tops x +-1.8 around them,
y -4.2..-1.8, z 2.7, chairs behind them at y -6.0 (propinfo seats "desk1".."desk2"). Back row: desk3..desk6 at
y -10.5 (tops) with chairs at y -12.6. A green chalkboard on the back wall reads "EXAMEN FINAL"; the teacher's desk
stands front right (x 10, y -2). Indoor: walls and ceiling are cutaways. Built for "palomas" (2026-12-21).
"""
import math
import random

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway, _noise_mat

X0, X1, Y0, Y1, H = -17.0, 17.0, -17.0, 10.0, 13.5
FRONT = ((-3.5, -3.0), (3.5, -3.0))
BACK = ((-10.5, -10.5), (-3.5, -10.5), (3.5, -10.5), (10.5, -10.5))


def _desk(D, x, y, wood, metal, seat, paper=None):
    D.box((x, y, 2.6), (3.6, 2.4, 0.22), wood)                        # top (z 2.71)
    for dx in (-1.6, 1.6):
        for dy in (-1.0, 1.0):
            D.box((x + dx, y + dy, 1.25), (0.22, 0.22, 2.5), metal)
    D.box((x, y + 1.15, 1.75), (3.4, 0.12, 1.2), metal)               # front panel toward the camera
    cy = y - 3.0                                                       # chair
    D.box((x, cy, 1.32), (1.9, 1.8, 0.22), seat)
    for dx in (-0.8, 0.8):
        for dy in (-0.75, 0.75):
            D.box((x + dx, cy + dy, 0.62), (0.18, 0.18, 1.24), metal)
    D.box((x, cy - 0.95, 2.45), (1.9, 0.18, 2.1), seat)
    if paper is not None:                                              # the exam sheet + a pencil
        D.box((x - 0.2, y + 0.1, 2.73), (1.3, 1.6, 0.03), paper)
        for i in range(5):
            D.box((x - 0.25, y + 0.7 - i * 0.3, 2.755), (0.9, 0.06, 0.01), mat("cr_ink", "#1e3a8a", 0.6))
        D.box((x + 0.9, y + 0.2, 2.78), (0.1, 1.0, 0.1), mat("cr_pencil", "#facc15", 0.5))


def build(rng, lk):
    rng = random.Random(41)
    try:
        floor = _noise_mat("cr_floor", "#c9b48f", "#bca57f", scale=5.0, rough=0.55, bump=0.08)
    except Exception:
        floor = mat("cr_floor", "#c9b48f", 0.55)
    plane("cr_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, floor)
    wallc, low = mat("cr_wall", "#f4e7c8", 0.85), mat("cr_low", "#5b8fb9", 0.7)
    trim = mat("cr_trim", "#ffffff", 0.6)

    def wall_group(name, center, size, p, n, extra=None):
        B = Batch(name)
        cx, cy = center
        B.box((cx, cy, 1.5), (size[0], size[1], 3.0), low)
        B.box((cx, cy, 3.0 + (H - 3.0) / 2), (size[0], size[1], H - 3.0), wallc)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    posters = [mat("cr_poster%d" % i, c, 0.7) for i, c in
               enumerate(("#ef4444", "#22c55e", "#3b82f6", "#f59e0b", "#a855f7"))]

    def back_extra(B):
        B.box((0, Y0 + 0.12, 7.4), (18.0, 0.2, 6.2), mat("cr_frame", "#8b5a2b", 0.6))
        B.box((0, Y0 + 0.24, 7.4), (17.2, 0.2, 5.5), mat("cr_board", "#1f5f3f", 0.9))
        B.box((0, Y0 + 0.5, 4.2), (17.2, 0.5, 0.2), mat("cr_ledge", "#8b5a2b", 0.6))
        for i in range(6):                                              # chalk sums
            B.box((-6.5 + i * 2.6, Y0 + 0.36, 5.6), (1.6, 0.03, 0.12), trim)
        for x in (-13.5, 13.5):
            B.box((x, Y0 + 0.15, 8.0), (2.6, 0.1, 3.4), rng.choice(posters))

    def side_extra(c, face):
        def f(B):
            for k in range(3):
                B.box((c + face * 0.15, -12.0 + k * 7.0, 8.2), (0.1, 3.0, 3.6), posters[(k + (face > 0)) % 5])
        return f

    wall_group("cr_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back_extra)
    wall_group("cr_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0))
    wall_group("cr_left", (X0 - 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0), side_extra(X0, 1))
    wall_group("cr_right", (X1 + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0), side_extra(X1, -1))
    K.text("EXAMEN FINAL", (0, Y0 + 0.38, 8.4), 1.7, "#ffffff")

    D = Batch("cr_desks")
    wood, metal = mat("cr_desk", "#d8a25e", 0.6), mat("cr_metal", "#6b7280", 0.4)
    seat = mat("cr_seat", "#2563eb", 0.6)
    paper = mat("cr_paper", "#fafafa", 0.85)
    for (x, y) in FRONT + BACK:
        _desk(D, x, y, wood, metal, seat, paper)
    T = mat("cr_tdesk", "#7c4a24", 0.6)                                 # teacher's desk, front right
    D.box((11.5, -2.0, 2.95), (5.0, 2.6, 0.3), T)
    D.box((11.5, -0.8, 1.45), (4.8, 0.2, 2.9), T)
    D.box((9.3, -2.0, 1.45), (0.3, 2.4, 2.9), T)
    D.box((13.7, -2.0, 1.45), (0.3, 2.4, 2.9), T)
    D.box((10.6, -2.0, 3.4), (0.8, 0.8, 0.6), mat("cr_apple", "#dc2626", 0.4))
    for i in range(4):
        D.box((12.4, -2.2, 3.15 + i * 0.07), (1.6, 2.0, 0.06), paper)
    D.build()

    C = Batch("cr_ceiling")
    C.box((0, 0, H + 0.2), (X1 - X0 + 60, Y1 - Y0 + 60, 0.4), mat("cr_ceiling", "#f8fafc", 0.8))
    for x in (-8, 0, 8):
        for y in (-12, -4):
            C.box((x, y, H - 0.1), (5.0, 1.2, 0.2), emit_mat("cr_lamp", "#ffffff", 3.0))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((0, -4.0, H - 0.4), (22.0, 14.0), 900.0, "#fff8ec", shadow=False, square=True)
    S.point((0, 6.0, 8.0), "#ffffff", 220.0, 1.0)
    S.point((-10, -8.0, 9.0), "#fff1dc", 160.0, 1.0)
    S.point((10, -8.0, 9.0), "#fff1dc", 160.0, 1.0)
