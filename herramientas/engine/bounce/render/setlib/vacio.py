"""vacio: the shaft under the dancing town (saved set). Dark tube; the moving walls are the prop pozo_pared."""
import sets as S
from sets import emit_mat, plane


def build(rng, lk):
    plane("va_glow", -60, -60, 60, 60, -90.0, emit_mat("va_glow", "#ffb86b", 1.4))
    S.point((0, 9, -7), "#ffb27a", 1500.0, 2.0)
    S.point((0, 12, 9), "#d9ccff", 1800.0, 2.0)
