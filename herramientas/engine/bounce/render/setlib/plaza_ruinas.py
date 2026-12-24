"""La plaza del pueblo después de que cae la bestia: municipalidad aplastada, casas quemadas, sin guirnaldas (especial de Año Nuevo)."""
import random

import pueblo_kit as PK
from sets import emit_mat


def _negro(c, u=0.62):
    v = [int(int(c[i:i + 2], 16) * (1 - u) + (26, 18, 20)[i // 2] * u) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(v)


class Ruina(PK.Kit):
    def __init__(self, night):
        super().__init__(night)
        self.glass = emit_mat("p_vidrio_f", "#ff6a1c", 2.2)
        self.r = random.Random(4)

    def escombros(self, x, y, w, d, h, cols, n=46):
        for i in range(n):
            u = self.r.random() ** 0.7
            a, b = x + self.r.uniform(-w, w) * 0.5 * (1.15 - u * 0.5), y + self.r.uniform(-d, d) * 0.5
            s = (self.r.uniform(0.8, 4.6), self.r.uniform(0.4, 1.4), self.r.uniform(0.4, 2.2))
            self.B.box((a, b, u * h), s, self.color(_negro(self.r.choice(cols), self.r.uniform(0.25, 0.7))), yaw=self.r.uniform(0, 180))

    def casa(self, x, y, w, d, h, c, techo, yaw=0.0, frente="alero", puerta=0.0):
        if (x, y) == (25, -31) and not getattr(PK, "CASA_SANA", False):                                  # a esta le pega el zarpazo
            return self.escombros(x, y, w + 4, d + 4, 5.5, (c, techo, "#6b4227"), 70)
        super().casa(x, y, w, d, h, _negro(c), _negro(techo, 0.75), yaw=yaw, frente=frente, puerta=puerta)

    def municipalidad(self, x, y):
        self.escombros(x, y - 4, 34, 18, 5.0, ("#f4efe2", "#e8a06c", "#e6dcc6"), 90)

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
