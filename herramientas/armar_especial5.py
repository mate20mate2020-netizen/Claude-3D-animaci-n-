"""Montaje del acto 5: el ejército y los portales (sin voces). Uso: python3 armar_especial5.py <carpeta de coreo_especial5.py> <assets/sfx> <salida.mp4>
p1, p2 y p3 son los tramos de prueba_portales.py (se usan solo los primeros cuadros, ver CORTE)."""
import os, glob as _g, sys as _s
acto2 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "armar_especial2.py"), encoding="utf8").read()
exec(acto2.split('\nTRAMOS = ["9"')[0])
TRAMOS = ["31", "32", "33", "p1", "p2", "p3", "36", "37", "38", "39", "40", "41", "42"]
CORTE = {"p1": 38, "p2": 32, "p3": 34}
CENTRO = {t: (0.5, 0.5) for t in TRAMOS}
FX = {("31", 11): (["blanco", "tinta"], 2), ("31", 12): (None, 3), ("32", 5): (["blanco"], 1), ("33", 67): (["blanco"], 1), ("p3", 20): (["blanco"], 1), ("p3", 21): (None, 3),
      ("36", 17): (None, 2), ("36", 25): (None, 2), ("36", 33): (["tinta", "blanco"], 2), ("36", 34): (None, 2), ("40", 41): (["blanco"], 1), ("40", 42): (None, 2),
      ("42", 50): (["blanco", "geo", "blanco"], 3), ("42", 51): (None, 3)}
GOLPES = {"31": (11, 25), "32": (5, 14, 26), "33": (67,), "p1": (1,), "p2": (1,), "p3": (1, 20), "36": (17, 25, 33), "37": (4, 13, 22, 31), "40": (1, 41), "42": (50,)}
exec("def ambiente" + acto2.split("\ndef ambiente")[1].split("\nexec(medio)")[0])
exec(medio.replace('sorted(glob.glob(f"{base}/{t}/f/*.png"))', 'sorted(glob.glob(f"{base}/{t}/f/*.png"))[:CORTE.get(t)]'))
exec(zumbido)
dura = lambda a, b: (cuando[b] - cuando[a]) / FPS
def crujido(d): return ruido(d, 200, 3500, lambda u: (1 - u) ** 1.5 * (0.35 + 0.65 * np.repeat(rng.random(len(u) // 500 + 1), 500)[:len(u)] ** 3))
def madera(f0, d=0.35): t = T(d); y = sum(a * np.sin(2 * np.pi * f0 * m * t) * np.exp(-t * k) for a, m, k in ((1, 1, 16), (0.6, 2.71, 30), (0.35, 5.2, 55))) + 0.4 * ruido(d, 800, 5000, lambda u: np.exp(-u * 60)); return y / abs(y).max()
def pop(f0): t = T(0.16); return np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.9 * np.exp(-t * 40))) / SR) * np.exp(-t * 22)
def bicho(d=0.28):                                                       # gruñidito agudo de monstruito
    t = T(d); f = rng.uniform(190, 340) * (1 + rng.uniform(-0.3, 0.5) * t / d) * (1 + 0.08 * np.sin(2 * np.pi * 34 * t)); fa = np.cumsum(f) / SR
    y = 2 * (fa % 1) - 1; y = sosfilt(butter(2, [300, 2600], "band", fs=SR, output="sos"), y); return y / abs(y).max() * np.sin(np.pi * t / d) ** 0.6
def coro(d, f0=146.8):                                                   # acorde de voces que crece (heroico, hecho por código)
    t = T(d); y = sum(np.sin(2 * np.pi * f0 * m * k * t * (1 + dd) + p) / k ** 1.5 for m in (1, 1.5, 2, 2.52) for dd, p in ((0, 0), (0.004, 1), (-0.004, 2)) for k in (1, 2, 3)); return y / abs(y).max() * np.minimum(1, t / (d * 0.5)) ** 1.5 * np.minimum(1, (d - t) / 0.3)
def abre(t, f, g=1.0, d=0.4):                                            # se abre un portal
    pon(explota(1.2), t, f, 0.5 * g); pon(bum(1.4, 90, 32, 2.4), t, f, 0.8 * g); pon(fiu(0.5, 300, 4200), t, max(0, f - 1), 0.6 * g); pon(ruido(d, 3000, 9500, lambda u: np.repeat(rng.random(len(u) // 400 + 1), 400)[:len(u)] ** 3 * (1 - u)), t, f + 1, 0.22 * g)


pon(fuego(dura(("31", 0), ("42", 0)) + 3.3), "31", 0, 0.16)
pon(rugido(1.9, 58), "31", 0, 0.9)
for f in (4, 11, 16, 22, 25): pon(explota(1.0), "31", f, 0.5 if f not in (11, 25) else 0.9)
pon(bum(1.6, 90, 24, 2), "31", 11, 1.0); pon(bum(1.6, 90, 24, 2), "31", 25, 1.0)
pon(rugido(2.4, 52), "32", 0, 0.5); pon(ruido(2.4, 30, 260, lambda u: np.sin(np.pi * u)), "32", 0, 0.6)
for f in (5, 9, 14, 20, 26, 31): pon(explota(1.1), "32", f, 0.6); pon(crujido(0.7), "32", f, 0.7); pon(piedritas(0.9), "32", f + 2, 0.3)
for f in range(8, 60, 2): pon(bicho(rng.uniform(0.15, 0.35)), "32", f, rng.uniform(0.10, 0.28))
for f in range(35, 60, 5): pon(ruido(0.14, 150, 900, lambda u: np.sin(np.pi * u)), "32", f, 0.5)      # aleteo
for f in range(0, 60, 9): pon(bum(0.25, 62, 44, 14), "33", f, 0.45); pon(bum(0.2, 55, 40, 16), "33", f + 3, 0.3)     # corazón
for f in range(4, 56, 6): pon(bicho(0.25), "33", f, 0.07)
abre("33", 67, 1.0, 1.2); pon(zumba(1.3), "33", 68, 0.25)
for p, n in (("p1", 38), ("p2", 32), ("p3", 34), ("36", 40)): abre(p, 1, 0.9, 1.0); pon(zumba(n / 24 - 0.1), p, 2, 0.2)
for f, h in ((13, 196), (19, 196), (25, 196), (32, 294)): pon(madera(h), "p1", f, 1.0)
for n, f in enumerate(range(12, 31, 6)): pon(pop(520 if n % 2 else 390), "p2", f, 0.9)
pon(madera(330, 0.5), "p3", 20, 1.2); pon(bum(0.6, 160, 60, 8), "p3", 20, 1.0); t = T(0.6); pon(np.sin(2 * np.pi * np.cumsum(260 + 90 * np.sin(2 * np.pi * 13 * t)) / SR) * np.exp(-t * 5), "p3", 22, 0.35)
for f, g in ((17, 0.8), (25, 0.95), (33, 1.2)): pon(bum(1.2, 85, 26, 3), "36", f, g); pon(explota(0.9), "36", f, 0.5 * g); pon(piedritas(0.7), "36", f + 2, 0.4)
for i in range(10): abre("37", 4 + 3 * i, 0.55 + 0.05 * i, 0.5)
pon(coro(4.4), "37", 6, 0.5); pon(gente(3.0, 400, 2800), "37", 38, 0.30); pon(bum(2.0, 60, 26, 1.2), "37", 48, 0.9)
for f in range(40, 104, 3): pon(ruido(0.08, 120, 1400, lambda u: (1 - u) ** 2), "37", f, 0.35); pon(pop(rng.uniform(260, 700)), "37", f + 1, 0.12)
pon(gente(92 / 24, 400, 2600), "38", 0, 0.14)
for f, h in ((2, 196), (7, 196), (12, 196), (17, 294)): pon(madera(h), "38", f, 0.9)
for n, f in enumerate((24, 30, 36, 42)): pon(pop(520 if n % 2 else 390), "38", f, 0.9)
for f in (66 - 0,): pon(madera(330, 0.5), "38", f, 1.2); pon(bum(0.6, 160, 60, 8), "38", f, 0.9)
pon(bum(1.2, 85, 26, 3), "38", 78, 1.0); pon(zumba(0.5), "38", 80, 0.3)
for f in (18, 45, 69): pon(fiu(0.3, 500, 2600), "38", f, 0.4)
pon(gente(36 / 24, 400, 2200), "39", 0, 0.10); pon(coro(1.6, 196), "39", 0, 0.28); pon(fiu(0.25), "39", 6, 0.4)
abre("40", 1, 1.1, 1.0); pon(zumba(3.2), "40", 2, 0.2); pon(gente(3.2, 500, 3400), "40", 10, 0.30)
for f in range(9, 34, 6): pon(wav(f"step_concrete_{f % 5}"), "40", f, 0.6)
for f in (37, 59): pon(wav("hit_soft_1"), "40", f, 0.8); pon(bum(0.3, 120, 60, 12), "40", f, 0.5)
pon(explota(1.2), "40", 41, 0.8); pon(bum(1.4, 110, 28, 2.2), "40", 41, 0.9)
for f in range(1, 40, 3): pon(madera(rng.uniform(700, 1100), 0.06), "41", f, 0.16); pon(bicho(0.18), "41", f + 1, 0.10)   # les castañetean los dientes
pon(gente(80 / 24, 350, 2000), "42", 0, 0.08); pon(carga(1.0), "42", 26, 0.7); pon(explota(1.8), "42", 50, 1.1); pon(bum(1.8, 130, 24, 2), "42", 50, 1.2); pon(zumba(1.3), "42", 51, 0.35); pon(gente(1.3, 450, 3600), "42", 51, 0.6); pon(coro(1.4, 220), "42", 48, 0.4)
exec(final)
import json as _js, sys as _s2
_js.dump({a: cuando[a, 0] / FPS for a in TRAMOS}, open(_s2.argv[3] + ".json", "w"))
