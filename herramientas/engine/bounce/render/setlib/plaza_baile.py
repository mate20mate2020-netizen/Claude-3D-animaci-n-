"""plaza_baile: the square of the town where nobody may stop dancing (saved set). Flat tiled ground at z 0 (holes open in
it), a neon arch "NO DEJES DE BAILAR" behind the stage, colourful shops, speakers, bunting. Camera side +y stays clear."""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane


def build(rng, lk):
    night = bool(lk.get("night")) or lk["name"] == "night"
    plane("pb_lawn", -600, -600, 600, 600, -0.05, S.grass_mat("pb_grass"))
    plane("pb_floor", -60, -30, 60, 40, 0.0, K.checker_mat("pb_tiles", "#f6d9b8", "#e9a98c", 3.0, rough=0.7))
    white, dark, metal = mat("pb_white", "#fff8ee", 0.6), mat("pb_dark", "#1f2433", 0.5), mat("pb_metal", "#94a3b8", 0.3)
    glass = emit_mat("pb_glass", "#ffd98a" if night else "#bfe6ff", 1.6 if night else 1.0)
    B = Batch("pb_shops")
    cols = ("#38bdf8", "#f472b6", "#facc15", "#4ade80", "#fb923c", "#a78bfa", "#f87171", "#2dd4bf")

    def shop(x, y, w, h, c, face):                        # face +1: looks to +y
        B.box((x, y - face * 6.0, h / 2), (w, 12.0, h), mat("pb_wall" + c, c, 0.75))
        B.box((x, y - face * 6.0, h + 0.4), (w + 1.0, 13.0, 0.8), white)
        B.box((x - w * 0.2, y + face * 0.05, 2.9), (3.2, 0.3, 5.8), white)
        B.box((x - w * 0.2, y + face * 0.2, 2.8), (2.6, 0.2, 5.2), mat("pb_door", "#7c4a24", 0.5))
        B.box((x + w * 0.2, y + face * 0.05, 3.7), (w * 0.42, 0.3, 4.0), white)
        B.box((x + w * 0.2, y + face * 0.2, 3.7), (w * 0.42 - 0.7, 0.2, 3.3), glass)
        for k in range(int(w)):
            B.box((x - w / 2 + 0.5 + k, y + face * 1.1, 7.0), (1.0, 2.6, 0.3), white if k % 2 else mat("pb_aw" + c, "#e11d48", 0.7))
        z = 10.2
        while z < h - 2:
            for k in (-1, 0, 1):
                B.box((x + k * w * 0.3, y + face * 0.05, z), (2.6, 0.3, 3.2), white)
                B.box((x + k * w * 0.3, y + face * 0.2, z), (2.0, 0.2, 2.6), glass)
            z += 5.6

    for i, x in enumerate((-52, -38, -24, 24, 38, 52)):
        shop(x, -24.0, 13.0, (17.0, 14.0, 20.0)[i % 3], cols[i], 1)
    for i, x in enumerate((-8.0, 8.0)):
        shop(x, -27.0, 15.0, (22.0, 19.0)[i], cols[(i + 6) % 8], 1)
    for i, x in enumerate((-48, -33, -18, -3, 12, 27, 42)):
        shop(x, 42.0, 14.0, (16.0, 20.0, 14.0)[i % 3], cols[(i + 3) % 8], -1)
    for s in (-1, 1):                                      # side streets closed by houses
        for i, y in enumerate((-14.0, 2.0, 18.0, 33.0)):
            B.box((s * 66.0, y, 8.0), (12.0, 14.0, 16.0), mat("pb_wall" + cols[(i + (s > 0) * 4) % 8], cols[(i + (s > 0) * 4) % 8], 0.75))
            for k in (-3.5, 3.5):
                for z in (4.0, 11.0):
                    B.box((s * 59.9, y + k, z), (0.3, 3.0, 3.6), white)
                    B.box((s * 59.75, y + k, z), (0.3, 2.4, 3.0), glass)
    B.build()
    A = Batch("pb_arch")                                   # neon arch with the rule
    for x in (-13.0, 13.0):
        A.box((x, -17.0, 6.5), (1.2, 1.2, 13.0), dark)
        for k in range(3):                                 # speaker towers
            A.box((x * 1.24, -16.5, 1.6 + k * 3.2), (3.4, 3.0, 3.1), dark)
            A.cone((x * 1.24, -15.0, 1.6 + k * 3.2), 0.01, 0.01, 0.01, metal)
    A.box((0, -17.0, 13.6), (30.0, 1.0, 5.6), dark)
    pink = emit_mat("pb_pink", "#ff4fa3", 2.2)
    for z in (11.0, 16.2):
        A.box((0, -16.4, z), (29.4, 0.2, 0.25), pink)
    for x in (-14.6, 14.6):
        A.box((x, -16.4, 13.6), (0.25, 0.2, 5.4), pink)
    A.build()
    for x in (-16.1, 16.1):
        for k in range(3):
            c = S.Batch("pb_cone")
            c.box((x, -14.95, 1.6 + k * 3.2), (2.2, 0.12, 2.2), mat("pb_cone", "#475569", 0.6))
            c.box((x, -14.85, 1.6 + k * 3.2), (0.9, 0.12, 0.9), mat("pb_cone2", "#cbd5e1", 0.4))
            c.build()
    K.text("NO DEJES", (0, -16.3, 14.9), 3.0, "#fff275", emit=2.4)
    K.text("DE BAILAR", (0, -16.3, 12.3), 3.0, "#6ef3ff", emit=2.4)
    L = Batch("pb_lamps")
    bulb = emit_mat("pb_bulb", "#fff1b8", 3.0 if night else 1.2)
    flagc = [mat("pb_flag%d" % i, c, 0.7) for i, c in enumerate(("#ef4444", "#facc15", "#22c55e", "#3b82f6", "#ec4899"))]
    posts = [(-20.0, -12.0), (20.0, -12.0), (-20.0, 16.0), (20.0, 16.0)]
    for x, y in posts:
        L.box((x, y, 6.0), (0.4, 0.4, 12.0), metal)
        L.box((x, y, 12.2), (1.3, 1.3, 1.3), bulb)
    for (a, b) in ((0, 1), (0, 2), (1, 3)):                # sagging bunting and light bulbs
        (x0, y0), (x1, y1) = posts[a], posts[b]
        for k in range(1, 24):
            u = k / 24
            z = 11.6 - 2.4 * math.sin(math.pi * u)
            p = (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z)
            L.box(p, (0.9, 0.9, 0.12) if False else ((1.0, 0.1, 0.9) if a == 0 and b == 1 else (0.1, 1.0, 0.9)), flagc[k % 5])
            if k % 2:
                L.box((p[0], p[1], z - 0.8), (0.34, 0.34, 0.34), bulb)
    L.build()
    T = Batch("pb_trees")
    for x in (-44.0, -30.0, 30.0, 44.0):
        K._round_tree(T, x, -15.0, 1.0, mat("tree_leaf", "#3fa548", 0.8), mat("tree_trunk", "#7a4a2c", 0.9), rng)
    T.build()
    if night:
        for x, y, c in ((-12, 6, "#ffd9a0"), (12, 6, "#ffd9a0"), (0, -10, "#ff7ac0"), (0, 12, "#cfe0ff")):
            S.point((x, y, 11.0), c, 700.0, 1.5)
