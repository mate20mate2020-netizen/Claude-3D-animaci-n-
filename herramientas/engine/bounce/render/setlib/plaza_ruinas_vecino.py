"""plaza_ruinas con la casa rosa del vecino: la única que quedó sana. ROTA = True le hace un agujero con la forma de Pacu de lado a lado."""
import importlib.util
import os
import random

import pueblo_kit as PK
import sets as S
from sets import emit_mat, mat

ROTA = False
KIT = PK.Kit                                             # el original, antes de que plaza_ruinas lo cambie


def _hay_pacu(x, z):
    """¿El punto (x, z) cae dentro de la silueta de Pacu volando con brazos y piernas abiertos? (pies en z = 1.3)"""
    z -= 1.3
    if abs(x) < 0.72 and 4.0 < z < 5.45 or abs(x) < 1.15 and 1.9 < z < 4.15 or abs(x) < 3.15 and 2.95 + 0.12 * abs(x) < z < 4.05 + 0.12 * abs(x):
        return True
    return 0 <= z <= 2.0 and abs(abs(x) - 0.62 - 0.42 * (2.0 - z)) < 0.62


class _B:
    """Batch que cambia la caja maciza de la casa por cuatro paredes con el agujero."""
    def __init__(self, B, caja, muro, adentro):
        self.B, self.caja, self.muro, self.adentro = B, caja, muro, adentro

    def __getattr__(self, n):
        return getattr(self.B, n)

    def box(self, c, s, m, yaw=0.0):
        X, Y, W, D, H = self.caja
        dy, dx, z = c[1] - Y, abs(c[0] - X), c[2]
        if abs(s[0] - W) < 0.01 and abs(s[1] - D) < 0.01:
            return self.muro(self.B, m)
        if dx > D / 2 - 0.2 and abs(dy) < 3.4 and 0.9 < z < 8.6 and s[2] < 8:      # puerta y foco: volaron
            return
        self.B.box(c, s, m, yaw)


def build(rng, lk):
    sp = importlib.util.spec_from_file_location("setlib_ruinas_v", os.path.join(os.path.dirname(os.path.abspath(__file__)), "plaza_ruinas.py"))
    R = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(R)
    X, Y, W, D, H = 52, 8, 18, 14, 13.5
    r = random.Random(3)

    def muro(B, m):
        for sy in (-1, 1):
            B.box((X, Y + sy * (W / 2 - 0.2), H / 2 + 0.3), (D, 0.4, H), m)
        for sx in (-1, 1):                                       # frente y fondo, con la silueta recortada
            cx = X + sx * (D / 2 - 0.2)
            for sy in (-1, 1):
                B.box((cx, Y + sy * (3.6 + (W / 2 - 3.6) / 2), H / 2 + 0.3), (0.4, W / 2 - 3.6, H), m)
            n, a = 72, 0.1
            for i in range(n):
                px = -3.6 + (i + 0.5) * 7.2 / n
                z0, z, top = 0.3, 0.3, H + 0.3
                j = r.uniform(-0.05, 0.05)
                while z < 8.0:
                    h = _hay_pacu(px, z + j)
                    if h and z0 is not None:
                        B.box((cx, Y + px, (z0 + z) / 2), (0.4, 7.2 / n + 0.005, max(0.02, z - z0)), m)
                        z0 = None
                    elif not h and z0 is None:
                        z0 = z
                    z += 0.08
                B.box((cx, Y + px, (z0 + top) / 2), (0.4, 7.2 / n + 0.005, top - z0), m)
        crema, piso = mat("v_crema", "#f3dfb4", 0.8), mat("v_piso", "#a8683a", 0.6)
        B.box((X, Y, 0.85), (D - 0.9, W - 0.9, 0.1), piso)
        for sy in (-1, 1):
            B.box((X, Y + sy * (W / 2 - 0.5), H / 2 + 0.3), (D - 0.9, 0.1, H), crema)
        S.point((X, Y - 4, 9), "#ffd9a0", 900.0, 0.5)
        S.point((X, Y + 4, 9), "#ffd9a0", 900.0, 0.5)

    class V(R.Ruina):
        def fondo(self, rng, a, b, *q):                             # más lejos: detrás de la casa del vecino va la cámara
            super().fondo(rng, 128, b, *q)

        def casa(self, x, y, w, d, h, c, techo, yaw=0.0, frente="alero", puerta=0.0):
            if x > 74 and abs(y) < 45:                                 # acá va la cámara
                return
            if (x, y) != (X, Y):
                return super().casa(x, y, w, d, h, c, techo, yaw=yaw, frente=frente, puerta=puerta)
            g, b = self.glass, self.B
            self.glass = emit_mat("v_vidrio", "#ffe08a", 1.5)
            if ROTA:
                self.B = _B(b, (X, Y, W, D, H), muro, None)
            KIT.casa(self, x, y, w, d, h, c, techo, yaw=yaw, frente=frente, puerta=puerta)
            self.glass, self.B = g, b
            for px in (-5.6, 5.6):                                   # la parte de atrás también tiene ventanas
                for z in (4.2, 10.4):
                    self.B.box((X + D / 2 + 0.1, Y + px, z), (0.3, 3.3, 3.9), self.white)
                    self.B.box((X + D / 2 + 0.2, Y + px, z), (0.25, 2.6, 3.2), emit_mat("v_vidrio", "#ffe08a", 1.5))
                    self.B.box((X + D / 2 + 0.35, Y + px, z), (0.12, 0.18, 3.2), self.white)
                    self.B.box((X + D / 2 + 0.35, Y + px, z), (0.12, 2.6, 0.18), self.white)

    viejo, R.Ruina = R.Ruina, V
    try:
        R.build(rng, lk)
    finally:
        R.Ruina = viejo
