"""office: a small boss's office (saved set). Big desk at y -3 (x +-4, top z 3.1), a window and charts behind it."""
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway, _noise_mat

X0, X1, Y0, Y1, H = -14.0, 14.0, -12.0, 10.0, 12.0


def build(rng, lk):
    plane("of_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, _noise_mat("of_carpet", "#4b6a88", "#43607c", scale=30.0, rough=0.95))
    wallc, wood, trim = mat("of_wall", "#e9dcc3", 0.85), mat("of_wood", "#7c4a24", 0.5), mat("of_trim", "#ffffff", 0.6)

    def wall(name, c, size, p, n, extra=None):
        B = Batch(name)
        B.box((c[0], c[1], H / 2), (size[0], size[1], H), wallc)
        B.box((c[0], c[1], 1.6), (size[0] + 0.1, size[1] + 0.1, 3.2), wood)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def back(B):
        B.box((-7.0, Y0 + 0.15, 7.2), (7.4, 0.3, 5.4), trim)
        B.box((-7.0, Y0 + 0.35, 7.2), (6.6, 0.1, 4.6), emit_mat("of_sky", "#bfe6ff", 1.5))
        B.box((-7.0, Y0 + 0.45, 7.2), (0.25, 0.1, 4.6), trim)
        B.box((6.5, Y0 + 0.15, 7.4), (7.0, 0.25, 4.8), trim)                       # sales chart
        for i, h in enumerate((1.0, 1.8, 1.4, 2.6, 3.4)):
            B.box((4.1 + i * 1.2, Y0 + 0.35, 5.4 + h / 2), (0.8, 0.1, h), mat("of_bar%d" % i, ("#ef4444", "#f59e0b", "#22c55e", "#3b82f6", "#a855f7")[i], 0.6))

    def right(B):
        B.box((X1 - 1.2, -5.0, 3.6), (2.2, 6.0, 7.2), wood)
        for z in (1.8, 3.8, 5.8):
            for k in range(7):
                B.box((X1 - 2.1, -7.4 + k * 0.8, z), (0.6, 0.5, 1.4), mat("of_b%d" % (k % 4), ("#dc2626", "#2563eb", "#16a34a", "#eab308")[k % 4], 0.7))

    wall("of_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back)
    wall("of_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0))
    wall("of_left", (X0 - 0.25, -1), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0))
    wall("of_right", (X1 + 0.25, -1), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0), right)
    D = Batch("of_desk")
    D.box((0, -3.0, 2.95), (8.6, 3.6, 0.3), wood)
    D.box((0, -1.4, 1.4), (8.2, 0.25, 2.8), wood)
    for x in (-4.0, 4.0):
        D.box((x, -3.0, 1.4), (0.3, 3.4, 2.8), wood)
    D.box((3.2, -3.4, 3.3), (1.4, 1.7, 0.4), trim)                                  # papers
    D.box((-3.3, -3.4, 3.35), (0.5, 0.5, 0.6), mat("of_mug", "#ef4444", 0.4))
    D.build()
    C = Batch("of_ceiling")
    C.box((0, 0, H + 0.2), (90, 90, 0.4), mat("of_ceil", "#f8fafc", 0.8))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((0, 0.0, H - 0.4), (14.0, 12.0), 900.0, "#fff6e4", shadow=True, square=True)
    S.point((0, 6.0, 7.0), "#ffffff", 200.0, 1.0)
