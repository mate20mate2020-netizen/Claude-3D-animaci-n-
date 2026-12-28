"""cocina_vacia: la misma cocina después de que desapareció todo: quedan las paredes, el piso y las marcas de los muebles."""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, plane, cutaway


def build(rng, lk):
    plane("co_piso", -40, -40, 40, 40, 0.0, K.checker_mat("co_tiles", "#d8cdb8", "#5fa79f", 2.4, rough=0.35))
    W = Batch("cv_pared")
    marca, clavo = mat("cv_marca", "#fff3d2", 0.9), mat("cv_clavo", "#6b7280", 0.4)
    W.box((0, -9.75, 5.5), (40, 0.5, 11), mat("co_muro", "#ffe2a8", 0.8))
    for x, z, w, h in ((-10.5, 4.2, 4.6, 8.4), (2.8, 1.6, 18.5, 3.1), (-7.6, 8.4, 7.0, 2.6), (7.6, 8.4, 7.0, 2.6), (0, 7.4, 4.8, 3.2)):
        W.box((x, -9.48, z), (w, 0.04, h), marca)
    for x, z in ((-9.5, 9.9), (-5.5, 9.9), (5.5, 9.9), (9.5, 9.9), (0, 9.2)):
        W.box((x, -9.4, z), (0.12, 0.3, 0.12), clavo)
    W.box((3.2, -9.4, 1.0), (0.7, 0.1, 0.9), mat("cv_ench", "#ffffff", 0.5))
    cutaway(W.build(), (0, -9.5, 0), (0, 1, 0))
    T = Batch("co_techo")
    T.box((0, 0, 11.2), (90, 90, 0.4), mat("co_cielo", "#e6d6bd", 0.8))
    cutaway(T.build(shadows=False), (0, 0, 11), (0, 0, -1))
    K.area_light((0, -1.0, 10.6), (9.0, 9.0), 480.0, "#fff0d8", shadow=True, square=True)
    K.area_light((0, 10.0, 8.0), (16.0, 6.0), 150.0, "#ffe8d0", shadow=False, rot=(math.radians(-60), 0, 0))
