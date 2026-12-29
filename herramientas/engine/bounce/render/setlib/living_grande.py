"""living_grande: living amplio y despejado para 100 personas (de día); living_grande_noche usa lo mismo con la noche en las ventanas."""
import math

import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane, cutaway


def build(rng, lk, noche=False):
    Y = -23.0
    plane("lg_piso", -60, -50, 60, 45, 0.0, _noise_mat("lg_tablas", "#b9784a", "#a5673c", scale=5.0, rough=0.45, bump=0.08, detail=2))
    W = Batch("lg_pared"); a, b, trim, zoc = mat("lg_a", "#8fc7bb", 0.85), mat("lg_b", "#a4d6ca", 0.85), mat("trim", "#fff8ec", 0.5), mat("lg_zoc", "#e9dcc3", 0.7)
    for i in range(48): W.box((-47 + i * 2, Y - 0.25, 17.0), (2.0, 0.5, 34.0), (a, b)[i % 2])
    W.box((0, Y + 0.08, 1.4), (96, 0.2, 2.8), zoc); W.box((0, Y + 0.16, 2.85), (96, 0.3, 0.25), trim); W.box((0, Y + 0.16, 0.25), (96, 0.3, 0.5), trim)
    luz = emit_mat("lg_n" if noche else "lg_d", "#1d2c66" if noche else "#dff3ff", 0.9 if noche else 1.7)
    for x in (-11.0, 11.0):
        W.box((x, Y + 0.2, 8.2), (6.4, 0.3, 6.2), trim); W.box((x, Y + 0.34, 8.2), (5.7, 0.1, 5.5), luz); W.box((x, Y + 0.42, 8.2), (0.22, 0.12, 5.5), trim); W.box((x, Y + 0.42, 8.2), (5.7, 0.12, 0.22), trim)
        for s in (-1, 1):
            for q in range(3): W.box((x + s * (3.3 + 0.42 * q), Y + 0.6 + 0.12 * (q % 2), 8.0), (0.46, 0.4, 7.6), mat("lg_cort", "#e2574c", 0.9))
        W.box((x, Y + 0.7, 11.9), (9.4, 0.25, 0.25), mat("lg_barral", "#8a5a32", 0.4))
        if noche:
            for _ in range(9): W.box((x + rng.uniform(-2.5, 2.5), Y + 0.4, rng.uniform(6, 10.6)), (0.12, 0.05, 0.12), emit_mat("lg_est", "#ffffff", 2.0))
    for x, z, w, h, c in ((-4.6, 8.6, 2.2, 2.8, "#f4b942"), (4.8, 8.9, 2.6, 2.0, "#5b8def"), (18.5, 8.6, 2.2, 2.8, "#ef8354")):
        W.box((x, Y + 0.2, z), (w + 0.4, 0.25, h + 0.4), mat("lg_marco", "#6e4423", 0.5)); W.box((x, Y + 0.34, z), (w, 0.1, h), mat("lg_c" + c, c, 0.8)); W.box((x, Y + 0.4, z - h * 0.2), (w * 0.5, 0.08, h * 0.4), trim)
    cutaway(W.build(), (0, Y, 0), (0, 1, 0))
    A = Batch("lg_alfombra"); A.box((0, -6, 0.04), (27, 24, 0.08), mat("lg_alf", "#c8504a", 0.95)); A.box((0, -6, 0.06), (25.6, 22.6, 0.08), mat("lg_alf2", "#e9d3a6", 0.95)); A.build(shadows=False)
    K.area_light((0, -4.0, 17.0), (24.0, 24.0), 1350.0 if not noche else 1150.0, "#fff3e0" if not noche else "#ffdfb0", shadow=True, square=True)
    K.area_light((0, 18.0, 11.0), (22.0, 8.0), 420.0 if not noche else 330.0, "#ffeedd", shadow=False, rot=(math.radians(-60), 0, 0))
