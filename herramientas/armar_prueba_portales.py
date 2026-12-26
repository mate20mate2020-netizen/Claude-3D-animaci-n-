"""Montaje de prueba_portales.py. Uso: python3 armar_prueba_portales.py <carpeta> <assets/sfx> <salida.mp4>"""
import os
acto2 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "armar_especial2.py"), encoding="utf8").read()
exec(acto2.split('\nTRAMOS = ["9"')[0])
TRAMOS, CENTRO = ["p1", "p2", "p3"], {k: (0.5, 0.5) for k in ("p1", "p2", "p3")}
FX = {("p3", 20): (["blanco"], 1), ("p3", 21): (None, 3)}
GOLPES = {"p1": (1,), "p2": (1,), "p3": (1, 20)}
exec("def ambiente" + acto2.split("\ndef ambiente")[1].split("\nexec(medio)")[0])
exec(medio); exec(zumbido)
def madera(f0, d=0.35): t = T(d); y = sum(a * np.sin(2 * np.pi * f0 * m * t) * np.exp(-t * k) for a, m, k in ((1, 1, 16), (0.6, 2.71, 30), (0.35, 5.2, 55))) + 0.4 * ruido(d, 800, 5000, lambda u: np.exp(-u * 60)); return y / abs(y).max()
def pop(f0): t = T(0.16); return np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.9 * np.exp(-t * 40))) / SR) * np.exp(-t * 22)
pon(fuego(150 / 24), "p1", 0, 0.16)
for p in TRAMOS:
    pon(explota(1.2), p, 1, 0.5); pon(bum(1.4, 90, 32, 2.4), p, 1, 0.8); pon(fiu(0.5, 300, 4200), p, 0, 0.6); pon(zumba(2.0), p, 2, 0.22); pon(ruido(1.9, 3000, 9500, lambda u: np.repeat(rng.random(len(u) // 400 + 1), 400)[:len(u)] ** 3 * (1 - u)), p, 2, 0.20)
for f, h in ((14, 196), (20, 196), (26, 196), (34, 294), (39, 247)): pon(madera(h), "p1", f, 1.0)      # tung, tung, tung, sahur
for n, f in enumerate(range(12, 48, 7)): pon(pop(520 if n % 2 else 390), "p2", f, 0.8)                # seis... siete...
for f, g in ((20, 1.2), (46, 0.8)): pon(madera(330, 0.5), "p3", f, g); pon(bum(0.6, 160, 60, 8), "p3", f, g * 0.8)
t = T(0.7); pon(np.sin(2 * np.pi * np.cumsum(260 + 90 * np.sin(2 * np.pi * 13 * t)) / SR) * np.exp(-t * 5), "p3", 22, 0.35)
exec(final)
