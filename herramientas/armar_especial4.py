"""Montaje del acto 4: la pelea (sin voces todavía). Uso: python3 armar_especial4.py <carpeta de coreo_especial4.py> <assets/sfx> <salida.mp4>
Del tramo 26 solo existen los cuadros 34 a 131: acá su cuadro 0 es el 34."""
import os
acto2 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "armar_especial2.py"), encoding="utf8").read()
exec(acto2.split('\nTRAMOS = ["9"')[0])
TRAMOS = ["20", "21", "22", "27", "28", "29", "23", "24", "25a", "25b", "26"]
Z = 34                                                                  # arranque del 26
CENTRO = {"20": (0.3, 0.6), "21": (0.5, 0.55), "22": (0.55, 0.45), "27": (0.4, 0.55), "28": (0.45, 0.55), "29": (0.5, 0.45), "23": (0.5, 0.42), "24": (0.6, 0.45), "25b": (0.3, 0.55), "26": (0.35, 0.5)}
FX = {("20", 24): (["blanco", "tinta", "blanco"], 3), ("20", 25): (None, 2),
      ("21", 13): (["blanco", "tinta", "tinta", "geo", "geo", "blanco"], 6), ("21", 14): (None, 4), ("21", 34): (["blanco", "geo", "blanco"], 3), ("21", 35): (None, 3),
      ("22", 9): (["tinta"], 1), ("22", 25): (["blanco", "tinta"], 2), ("22", 26): (None, 3), ("22", 39): (["blanco"], 1), ("22", 40): (None, 2), ("22", 57): (["tinta", "blanco"], 2), ("22", 58): (None, 3), ("22", 67): (["blanco"], 1), ("22", 71): (["geo", "tinta"], 2), ("22", 72): (None, 3),
      ("27", 7): (None, 2), ("27", 15): (["tinta"], 1), ("27", 16): (None, 2), ("27", 24): (["blanco"], 1), ("27", 25): (None, 2), ("27", 34): (["blanco", "tinta"], 2),
      ("28", 15): (["blanco", "tinta", "tinta", "geo", "blanco"], 5), ("28", 16): (None, 4), ("29", 11): (["blanco", "tinta", "tinta", "blanco"], 4), ("29", 12): (None, 3),
      ("29", 47): (["geo", "geo", "tinta", "tinta", "geo", "blanco"], 6), ("29", 48): (["claro2"] * 2, 2), ("29", 67): (["blanco"], 1),
      ("23", 3): (["blanco"], 1), ("23", 10): (["tinta"], 1), ("23", 17): (["blanco"], 1), ("23", 24): (["geo"], 1), ("23", 31): (["blanco"], 1), ("23", 39): (["geo", "geo", "tinta", "tinta", "blanco"], 5), ("23", 49): (["blanco"] * 2, 2),
      ("24", 37): (["blanco"], 1), ("24", 38): (["silueta"] * 15, 15), ("25b", 0): (["blanco"], 1), ("25b", 2): (None, 3),
      ("26", 42 - Z): (["claro2", "blanco", "geo", "geo", "tinta", "tinta", "geo", "geo", "blanco"], 9), ("26", 98 - Z): (None, 3)}
GOLPES = {"20": (24,), "21": (13, 34), "22": (9, 25, 39, 57, 67, 71), "27": (7, 15, 24, 34), "28": (15,), "29": (11, 48), "23": (3, 10, 17, 24, 31, 39), "25b": (1,), "26": (42 - Z, 98 - Z)}
exec("def ambiente2" + acto2.split("\ndef ambiente")[1].split("\nexec(medio)")[0])


def ambiente(im, t, f):
    if t == "24":
        if f < 38: return im
        a = np.asarray(im).copy(); a[a.max(2) < 82] = 0; return Image.fromarray(a)                         # silueta: sin el resplandor de alrededor
    im = ambiente2(im, t, f)
    if t == "26":
        a = np.asarray(im).astype(float) / 255; g = f + Z
        if g < 42: a = a * (1 - min(1, (g - 33) / 6) * np.array([0.75, 0.75, 0.55]))                      # se apaga todo un segundo...
        elif g < 66: a = 1 - (1 - a) * (1 - (1 - (g - 42) / 24) ** 1.6 * np.array([0.80, 0.72, 0.50]))   # ...y destello
        im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    return im


exec(medio); exec(zumbido)
def nuclear(d=5.0):
    t = T(d); y = np.pad(bum(3.0, 150, 22, 1.3), (0, len(t) - len(T(3.0)))) + 0.9 * ruido(d, 28, 900, lambda u: np.exp(-u * 3.2)) + 0.5 * ruido(d, 900, 7000, lambda u: np.exp(-u * 16)); return y / abs(y).max()
def crujido(d): return ruido(d, 200, 3500, lambda u: (1 - u) ** 1.5 * (0.35 + 0.65 * np.repeat(rng.random(len(u) // 500 + 1), 500)[:len(u)] ** 3))
def grito(d, f0=620, f1=900):
    t = T(d); fr = np.linspace(f0, f1, len(t)) * (1 + 0.03 * np.sin(2 * np.pi * 11 * t)); fa = np.cumsum(fr) / SR
    y = sum(np.sin(2 * np.pi * k * fa) / k ** 1.2 for k in range(1, 6)); return y / abs(y).max() * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.05)
def chisporroteo(d): return ruido(d, 1800, 9000, lambda u: np.repeat(rng.random(len(u) // 300 + 1), 300)[:len(u)] ** 5)
dura = lambda a, b: (cuando[b] - cuando[a]) / FPS

pon(fuego(dura(("20", 0), ("24", 0))), "20", 0, 0.20)
for f in (2, 6, 10, 14): pon(ruido(0.09, 900, 5000, lambda u: (1 - u) ** 2), "20", f, 0.35)                 # se sacude las manos
t = T(0.45); pon(np.sin(2 * np.pi * np.cumsum(2600 - 3600 * t) / SR) * (t / 0.45), "20", 13, 0.4); pon(ruido(0.45, 300, 3500, lambda u: u ** 2), "20", 13, 0.7)
pon(explota(2.0), "20", 24, 1.1); pon(bum(1.8, 120, 24, 2), "20", 24, 1.1); pon(piedritas(1.4), "20", 28, 0.5); pon(zumba(dura(("20", 25), ("21", 13))), "20", 25, 0.32); pon(carga(0.5), "20", 34, 0.35)
for f in (5, 7, 9): pon(wav(f"step_concrete_{f % 5}"), "21", f, 0.6)
pon(fiu(0.3, 500, 5200), "21", 7, 0.9); pon(pina(0), "21", 13, 1.1); pon(bum(1.8, 140, 24, 2), "21", 13, 1.2); pon(explota(1.4), "21", 13, 0.8)
pon(chisporroteo(0.85), "21", 14, 0.6); pon(carga(0.9), "21", 14, 0.8); pon(explota(1.8), "21", 34, 1.2); pon(bum(1.6, 130, 24, 2), "21", 34, 1.0); pon(piedritas(1.2), "21", 38, 0.5); pon(ruido(0.4, 200, 2200, lambda u: 1 - u), "21", 41, 0.5)
pon(zumba(dura(("22", 0), ("27", 0))), "22", 0, 0.24); pon(zumba(dura(("23", 0), ("23", 49))), "23", 0, 0.24)
pon(crujido(1.5), "21", 36, 0.9)
# 27: atraviesa tres casas
pon(fiu(0.5, 300, 3200), "27", 0, 0.8); pon(ruido(1.6, 300, 2600, lambda u: 0.6 + 0.4 * u), "27", 0, 0.35); pon(grito(1.2, 700, 420), "27", 1, 0.28)
for n, f in enumerate((6, 15, 24)):
    pon(crujido(1.1), "27", f, 1.1); pon(explota(1.2), "27", f, 0.9 + 0.1 * n); pon(bum(1.2, 130, 26, 2.6), "27", f, 1.0); pon(wav(f"plate_{n}"), "27", f, 0.5)
pon(bum(1.6, 120, 24, 2), "27", 34, 1.1); pon(wav("bodyfall_0"), "27", 34, 0.9); pon(piedritas(1.4), "27", 36, 0.6); pon(carga(0.35), "27", 38, 0.5); pon(explota(1.0), "27", 45, 0.6)
# 28: vuelve y se la devuelve
pon(ruido(0.5, 200, 5000, lambda u: u ** 2), "28", 3, 1.0); pon(np.sin(2 * np.pi * np.cumsum(300 + 2600 * (T(0.45) / 0.45) ** 2) / SR) * (T(0.45) / 0.45), "28", 4, 0.3)
pon(pina(2), "28", 15, 1.2); pon(bum(1.8, 150, 24, 2), "28", 15, 1.3); pon(explota(1.5), "28", 15, 1.0); pon(fiu(0.7, 300, 3000), "28", 18, 0.8); pon(zumba(16 / 24), "28", 18, 0.3)
# 29: la montaña
pon(grito(0.4, 900, 700), "29", 0, 0.3); pon(ruido(0.45, 300, 4000, lambda u: u), "29", 0, 0.6); pon(explota(2.0), "29", 11, 1.2); pon(bum(2.0, 130, 22, 1.6), "29", 11, 1.3); pon(crujido(1.6), "29", 11, 0.8); pon(piedritas(1.6), "29", 16, 0.6)
for f in (24, 31): pon(bum(0.35, 70, 40, 12), "29", f, 0.7)
pon(crujido(0.4), "29", 38, 0.7); pon(carga(9 / 24), "29", 38, 1.0); pon(nuclear(3.2), "29", 47, 1.5, 1); pon(piedritas(1.6), "29", 54, 0.6); pon(explota(0.9), "29", 67, 0.7); pon(fiu(0.45, 500, 5200), "29", 67, 1.0)
for n, (f, g) in enumerate(((9, 0.8), (25, 1.0), (39, 0.9), (57, 1.05), (67, 0.9), (71, 1.0))):
    pon(fiu(0.14), "22", f - 3, 0.45); pon(pina(n), "22", f, g); pon(bum(0.8), "22", f, 0.8 * g); pon(explota(0.7), "22", f, 0.35 * g)
pon(fiu(0.2), "22", 18, 0.4); pon(fiu(0.35, 400, 3000), "22", 47, 0.6)
for n, f in enumerate((0, 7, 14, 21, 28, 36)):
    pon(pina(n), "23", f + 3, 0.8); pon(explota(0.9 + 0.15 * n), "23", f + 3, 0.6 + 0.08 * n); pon(bum(0.8), "23", f + 3, 0.5)
    if n: pon(zap(0.2), "23", f - 1, 0.4)
for f in (12, 26, 40): pon(crujido(1.0), "23", f, 0.8)
pon(ruido(1.5, 60, 700, lambda u: u ** 1.5), "24", 0, 0.5)
for k in (0, 7, 14): pon(bum(0.35, 70, 40, 12), "24", k, 0.6)
pon(pina(1), "24", 25, 0.6); pon(bum(1.6, 60, 28, 2.5), "24", 25, 0.5); pon(pina(0), "24", 38, 1.0); pon(bum(2.0, 140, 24, 2.2), "24", 38, 1.3); pon(explota(1.6), "24", 38, 0.8)
for f in (3, 8, 13): pon(wav(f"wood_knock_{f % 5}"), "25a", f, 0.8)
t = T(1.3); pon(np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 31 * t) > 0) * (np.sin(2 * np.pi * 1.6 * t) > 0.2), "25a", 20, 0.10); pon(grito(0.4, 640, 760), "25a", 40, 0.16)
pon(crujido(1.2), "25b", 0, 1.1); pon(explota(1.4), "25b", 0, 1.0); pon(bum(1.4, 120, 26, 2.2), "25b", 0, 1.0); pon(grito(0.5, 800, 500), "25b", 1, 0.4)
for n, f in enumerate((12, 15, 19, 24, 31)): pon(wav(f"wood_knock_{n}"), "25b", f, 0.5 - 0.07 * n)
pon(carga(8 / 24), "26", 0, 0.7); pon(ruido(0.4, 2000, 9000, lambda u: np.exp(-u * 9)), "26", 42 - Z, 0.6); pon(nuclear(), "26", 42 - Z, 1.6, 2); pon(piedritas(2.0), "26", 66 - Z, 0.45)
for f in range(59, 131, 7): pon(wav(f"step_concrete_{f % 5}"), "26", f - Z, 0.5)
t = T(7 / 24); pon(np.sin(2 * np.pi * np.cumsum(1900 - 1100 * t / t[-1]) / SR) * (t / t[-1]) * 0.8, "26", 91 - Z, 0.35)
pon(wav("bodyfall_0"), "26", 98 - Z, 1.0); pon(bum(1.0, 120, 30, 5), "26", 98 - Z, 0.9); pon(piedritas(1.0), "26", 99 - Z, 0.45); pon(chisporroteo(1.2), "26", 101 - Z, 0.15)
exec(final)
