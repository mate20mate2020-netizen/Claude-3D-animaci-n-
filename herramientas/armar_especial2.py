"""Montaje del acto 2 del especial (sin voces todavía). Uso: python3 armar_especial2.py <carpeta de coreo_especial2.py> <assets/sfx> <salida.mp4>"""
import os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "armar_especial.py"), encoding="utf8").read()
cabeza, resto = src.split("TRAMOS = [")
medio = "tmp, i, cuando" + resto.split("tmp, i, cuando")[1].split('for f in (0, 14, 28, 42, 56)')[0]
zumbido = "def zumba" + resto.split("def zumba")[1].split('pon(zumba')[0]
final = "mix = np.tanh(mix * 0.85)" + resto.split("mix = np.tanh(mix * 0.85)")[1]
exec(cabeza)
TRAMOS = ["9", "10", "11", "12", "13", "14", "15", "16"]
CENTRO = {"10": (0.72, 0.62), "12": (0.5, 0.5), "13": (0.35, 0.5), "15": (0.9, 0.5), "16": (0.45, 0.55)}
FX = {("10", 12): (["blanco", "tinta"], 2), ("10", 13): (None, 2), ("10", 48): (["blanco"], 1), ("10", 49): (None, 2),
      ("12", 11): (["blanco", "tinta", "tinta", "geo", "geo", "blanco"], 6), ("12", 12): (None, 4), ("12", 13): (None, 2),
      ("13", 23): (["tinta", "blanco"], 2), ("15", 9): (None, 2), ("16", 1): (["blanco"], 1), ("16", 3): (None, 3)}
GOLPES = {"10": (12, 48), "12": (11,), "15": (9,), "16": (1,)}


def ambiente(im, t, f):
    a = np.asarray(im).astype(float) / 255
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    v = (((xx / a.shape[1] - 0.5) * 1.5) ** 2 + ((yy / a.shape[0] - 0.5) * 1.2) ** 2)[..., None]
    luz = np.asarray(Image.fromarray((np.clip((a - 0.72) / 0.28, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(12))).astype(float) / 255
    a = 1 - (1 - np.clip(a, 0, 1)) * (1 - (0.10 if t == "15" else 0.28) * luz)
    a = np.clip(a * (1.0 if t == "15" else 1.08) + 0.10 * (a - 0.5) * (1 - abs(2 * a - 1)), 0, 1) * (1 - np.clip(v - 0.28, 0, 1) * 0.5)
    q = max([1 - (f - g) / 5 for g in GOLPES.get(t, ()) if 0 <= f - g < 5] + [0])
    if q:
        n = int(round(q * 8)); a = np.stack([np.roll(a[..., 0], n, 1), a[..., 1], np.roll(a[..., 2], -n, 1)], 2)
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


exec(medio)
exec(zumbido)


def jaja(d):                                                             # carcajada grave de bestia: rugido cortado en golpes
    y = rugido(d, 48); t = T(d); return y * np.clip(np.sin(2 * np.pi * 4.14 * t), 0, 1) ** 0.6
def grillos(d): t = T(d); return np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 31 * t) > 0) * (np.sin(2 * np.pi * 1.6 * t) > 0.2)
def grito(d, f0=620, f1=900):                                            # "¡aaaah!" de dibujito, hecho con un tono que tiembla
    t = T(d); f = np.linspace(f0, f1, len(t)) * (1 + 0.03 * np.sin(2 * np.pi * 11 * t)); fa = np.cumsum(f) / SR
    y = sum(np.sin(2 * np.pi * k * fa) / k ** 1.2 for k in range(1, 6)); return y / abs(y).max() * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.05)
def crujido(d): return ruido(d, 200, 3500, lambda u: (1 - u) ** 1.5 * (0.35 + 0.65 * np.repeat(rng.random(len(u) // 500 + 1), 500)[:len(u)] ** 3))


pon(fuego((56 + 66 + 38 + 28) / 24), "9", 0, 0.24)
pon(jaja(1.35), "9", 0, 0.95); pon(bum(1.4, 60, 26, 1.6), "9", 33, 0.8); pon(rugido(0.9, 58), "9", 34, 0.8)
t = T(0.5); pon(np.sin(2 * np.pi * np.cumsum(2400 - 3400 * t) / SR) * (t / 0.5), "10", 0, 0.45); pon(ruido(0.5, 300, 3000, lambda u: u ** 2), "10", 0, 0.7)
pon(explota(2.0), "10", 12, 1.1); pon(bum(1.8, 120, 24, 2), "10", 12, 1.1); pon(piedritas(1.6), "10", 16, 0.5)
pon(carga(0.55), "10", 35, 0.5); pon(explota(1.4), "10", 48, 0.75); pon(bum(1.4, 110, 26, 2.4), "10", 48, 0.8); pon(zumba((66 - 49 + 38 + 5) / 24), "10", 49, 0.40)
pon(bum(1.6, 46, 34, 1.0), "11", 0, 0.7); pon(bum(1.6, 46, 34, 1.0), "11", 19, 0.7); pon(rugido(1.5, 44), "11", 2, 0.30)
pon(fiu(0.25, 900, 5200), "12", 5, 0.8); pon(pina(2), "12", 11, 1.2); pon(explota(1.4), "12", 11, 1.0); pon(bum(1.8, 150, 24, 2.0), "12", 11, 1.2); pon(fiu(0.5, 300, 3000), "12", 14, 0.7)
pon(grito(1.0), "13", 0, 0.34); pon(ruido(1.0, 400, 3200, lambda u: 0.5 + 0.5 * u), "13", 0, 0.45); pon(crujido(0.4), "13", 23, 0.9)
pon(grillos(1.3), "14", 0, 0.10); pon(grito(0.42, 500, 640), "14", 23, 0.10); pon(crujido(0.4), "14", 29, 0.35)
for f in (2, 6): pon(wav(f"plate_{f % 5}"), "15", f, 0.35)
pon(crujido(0.8), "15", 9, 1.0); pon(explota(0.8), "15", 9, 0.7); pon(grito(0.3, 800, 900), "15", 9, 0.4); pon(fiu(0.35, 400, 3600), "15", 10, 0.8); pon(crujido(0.6), "15", 15, 0.8)
for f, k in ((13, 0), (16, 3), (20, 1)): pon(wav(f"plate_{k}"), "15", f, 0.5)
pon(crujido(1.0), "16", 0, 1.0); pon(explota(1.6), "16", 1, 1.0); pon(bum(1.4, 120, 26, 2.2), "16", 1, 1.0); pon(piedritas(1.5), "16", 5, 0.6)
pon(wav("bodyfall_1"), "16", 8, 1.0); pon(bum(0.6, 100, 40, 6), "16", 8, 0.7); pon(wav("bodyfall_3"), "16", 16, 0.8); pon(ruido(0.5, 200, 1800, lambda u: 1 - u), "16", 17, 0.3)
pon(wav("wood_knock_2"), "16", 40, 0.5); pon(wav("wood_knock_4"), "16", 44, 0.35); pon(grillos(1.0), "16", 34, 0.08)
exec(final)
