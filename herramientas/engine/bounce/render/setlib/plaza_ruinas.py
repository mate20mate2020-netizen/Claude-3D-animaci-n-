"""La plaza del pueblo después de que cae la bestia: municipalidad aplastada, casas quemadas, sin guirnaldas (especial de Año Nuevo)."""
import math
import random

import pueblo_kit as PK
import realista
from sets import emit_mat


def _negro(c, u=0.62):
    v = [int(int(c[i:i + 2], 16) * (1 - u) + (26, 18, 20)[i // 2] * u) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(v)


class Ruina(PK.Kit):
    hollin = 0.55
    _i = 0

    def __init__(self, night):
        super().__init__(night)
        self.glass = emit_mat("p_vidrio_f", "#ff6a1c", 2.2)
        self.r = random.Random(4)

    def escombros(self, x, y, w, d, h, cols, n=46):
        return realista.derrumbe("monton", (x, y, 0), self.r.choice((0, 90, 180)), "#d8d2c4", "#c9764a", 0.4, fijo=0, escala=max(0.7, w / 9))
        for i in range(n):
            u = self.r.random() ** 0.7
            a, b = x + self.r.uniform(-w, w) * 0.5 * (1.15 - u * 0.5), y + self.r.uniform(-d, d) * 0.5
            s = (self.r.uniform(0.8, 4.6), self.r.uniform(0.4, 1.4), self.r.uniform(0.4, 2.2))
            self.B.box((a, b, u * h), s, realista.pbr("red_brick_03", None, 3.0, 0.4, brillo=1.4) if i % 3 else realista.pbr("concrete_debris", None, 5.0, 0.4), yaw=self.r.uniform(0, 180))

    def casa(self, x, y, w, d, h, c, techo, yaw=0.0, frente="alero", puerta=0.0):
        if (x, y) == (25, -31) and getattr(PK, "CASA_SANA", False):
            return None if PK.CASA_SANA == "sin" else realista.derrumbe("zarpazo_antes", (x, y, 0), yaw, c, techo, 0.45, fijo=0, ventana="#ff9a38", fuerza=1.1)
        if (x, y) == (25, -31):                                  # a esta le pega el zarpazo
            return realista.derrumbe("zarpazo_rota", (x, y, 0), yaw, c, techo, 0.45, fijo=0, ventana="#ff6a1c", fuerza=1.2)
        if y < 40 and abs(x) < 53 and math.hypot(x, y) < 70 and (x, y) != (25, -31):          # las que se ven de cerca: rotas de verdad
            Ruina._i += 1
            return realista.derrumbe("ruina_%d" % (1 + Ruina._i % 2), (x, y, 0), yaw, c, techo, 0.6, fijo=0, ventana="#ff6a1c", fuerza=1.2)
        super().casa(x, y, w, d, h, c, techo, yaw=yaw, frente=frente, puerta=puerta)

    def municipalidad(self, x, y):
        realista.derrumbe("ruina_muni", (x, y - 5, 0), 0, "#efe6d2", "#c9764a", 0.5, fijo=0, ventana="#ff6a1c", fuerza=1.2)

    def fuente(self, x, y, s=1.0):
        self.escombros(x, y, 7, 5, 1.2, ("#cdced2", "#a9aab0"), 16)

    def arbol(self, x, y, s=1.0, i=0):                          # solo queda el tronco quemado
        n = self.color("#1c1414")
        self.B.box((x, y, 2.2 * s), (0.9 * s, 0.9 * s, 4.4 * s), n)
        self.B.box((x + 0.7 * s, y, 4.2 * s), (2.0 * s, 0.4 * s, 0.4 * s), n, yaw=20 * (i + 1))

    def guirnalda(self, a, b, n=16, baja=2.2):
        pass

    def farol(self, x, y, luz=True):
        super().farol(x, y, luz=False)


def build(rng, lk):
    viejo, PK.Kit = PK.Kit, Ruina
    try:
        PK.plaza(rng, lk)
    finally:
        PK.Kit = viejo
