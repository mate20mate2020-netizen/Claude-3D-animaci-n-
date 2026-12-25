"""plaza_ruinas_hueco con el agujero tapado con tablas: el vecino recién terminó de arreglar su casa."""
import importlib.util
import os
import random

import sets as S
from sets import mat


def build(rng, lk):
    sp = importlib.util.spec_from_file_location("setlib_vecino", os.path.join(os.path.dirname(os.path.abspath(__file__)), "plaza_ruinas_vecino.py"))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    m.ROTA = True
    m.build(rng, lk)
    r, B = random.Random(9), S.Batch("tablas")
    maderas = [mat("tabla%d" % i, c, 0.8) for i, c in enumerate(("#c98f55", "#b67a42", "#dba768"))]
    clavo = mat("tabla_clavo", "#d8dce4", 0.3)
    for i, z in enumerate((1.75, 2.95, 4.1, 5.2, 6.35)):
        a, L = r.uniform(-0.13, 0.13), r.uniform(7.0, 8.0)
        n = 14                                                    # torcida: en escaloncitos finos
        for k in range(n):
            u = (k + 0.5) / n - 0.5
            B.box((59.25 + 0.07 * (i % 2), 8 + u * L, z + u * L * a), (0.22, L / n + 0.01, 1.0), maderas[i % 3])
        for u in (-0.46, 0.46):
            for dz in (-0.25, 0.25):
                B.box((59.42 + 0.07 * (i % 2), 8 + u * L, z + u * L * a + dz), (0.12, 0.16, 0.16), clavo)
    B.build()
