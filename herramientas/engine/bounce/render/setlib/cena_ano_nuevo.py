"""La cena de Año Nuevo: la mesa de cena_navidad llena de panes dulces."""
import importlib.util
import math
import os

import sets as S
from sets import mat


def build(rng, lk):
    sp = importlib.util.spec_from_file_location("setlib_cena", os.path.join(os.path.dirname(os.path.abspath(__file__)), "cena_navidad.py"))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    m.build(rng, lk)
    B = S.Batch("pan_dulce")
    papel, raya, miga, glas = mat("pd_papel", "#c9962e", 0.5), mat("pd_raya", "#8e1f2b", 0.6), mat("pd_miga", "#a8642c", 0.8), mat("pd_glas", "#fff6e6", 0.4)
    fr = [mat("pd_f%d" % i, c, 0.4) for i, c in enumerate(("#d62839", "#2e9e50", "#f2b632"))]
    for j, (x, s) in enumerate(((-6.2, 0.8), (-1.75, 0.6), (1.75, 0.6), (6.2, 0.8))):
        y, z = -4.9, 3.06
        B.cone((x, y, z), 0.80 * s, 0.86 * s, 0.95 * s, papel, sides=20)
        B.cone((x, y, z + 0.30 * s), 0.84 * s, 0.865 * s, 0.22 * s, raya, sides=20)
        B.cone((x, y, z + 0.95 * s), 0.98 * s, 0.90 * s, 0.35 * s, miga, sides=20)
        B.cone((x, y, z + 1.30 * s), 0.90 * s, 0.40 * s, 0.34 * s, glas, sides=20)
        for i in range(9):
            a = i * 2.4; R = 0.25 * s + 0.055 * s * i
            B.box((x + math.cos(a) * R, y + math.sin(a) * R, z + (1.66 - 0.035 * i) * s), (0.17, 0.17, 0.15), fr[i % 3])
    B.build()
