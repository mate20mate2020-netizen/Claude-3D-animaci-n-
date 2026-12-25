"""Montaje del despertar arcoíris (sin voces). Uso: python3 armar_despertar.py <carpeta de coreo_despertar.py> <assets/sfx> <salida.mp4>
Cuadros de impacto propios: blanco y negro duro con rayos, negativo de colores y mundo teñido de arcoíris."""
import os, colorsys as _cs
_a5 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "armar_especial5.py"), encoding="utf8").read()
acto2 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "armar_especial2.py"), encoding="utf8").read()
exec(acto2.split('\nTRAMOS = ["9"')[0])
TRAMOS = ["51", "52", "53", "54", "55"]
CORTE = {}
CENTRO = {t: (0.5, 0.5) for t in TRAMOS}
CENTRO["55"] = (0.56, 0.62)
FX = {("52", 15): (["blanco"], 1), ("53", 25): (["bn", "nb", "iris", "bn", "blanco"], 6), ("54", 0): (["blanco", "nb", "iris"], 3), ("54", 1): (None, 2),
      ("55", 15): (["bn", "nb"], 3), ("55", 25): (["nb", "bn"], 3), ("55", 35): (["bn", "nb"], 3), ("55", 47): (["blanco", "bn", "nb", "iris", "bn", "iris"], 6), ("55", 48): (None, 3), ("55", 49): (None, 2)}
GOLPES = {"51": (), "52": (15,), "53": (25,), "54": (0, 13), "55": (15, 25, 35, 47)}
exec("def ambiente" + acto2.split("\ndef ambiente")[1].split("\nexec(medio)")[0])
_amb = ambiente


def ambiente(im, t, f):
    a = np.asarray(_amb(im, t, f)).astype(float) / 255
    k = min(1, f / 60) * 0.22 if t == "51" else 0.55 * max(0, 1 - f / 34) + 0.10 if t == "54" else max([0.10] + [0.65 * (1 - (f - g) / 9) for g in GOLPES["55"] if 0 <= f - g < 9]) if t == "55" else 0
    if k > 0:                                                            # el mundo se tiñe del color del aura
        c = np.array(_cs.hsv_to_rgb((f / 24 * 0.9 + 0.75) % 1, 0.55, 1)); g = a.mean(2, keepdims=True)
        a = a * (1 - k) + (g * 1.1 * c + 0.05 * c) * k
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def impacto(im, x, k, centro):
    """bn = trazos negros sobre blanco; nb = al revés; iris = negro con la figura en arcoíris. Con rayos desde el centro."""
    im = im.resize((W, H), Image.BICUBIC)
    g = np.asarray(im.convert("L")).astype(float) / 255
    s = np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(38))).astype(float) / 255
    m = np.clip((g - s * 0.92 - 0.02) * 9 + 0.5, 0, 1)
    yy, xx = np.mgrid[0:H, 0:W]; dx, dy = xx - W * centro[0], yy - H * centro[1]; an, R = np.arctan2(dy, dx), np.hypot(dx, dy)
    n = 150; b = rng.random(n + 1); ray = b[((an + np.pi) / (2 * np.pi) * n).astype(int) % n]; q = (((an + np.pi) / (2 * np.pi) * n) % 1 - 0.5)
    r0 = W * (0.42 + 0.5 * ray); L = (ray > 0.45) & (abs(q) < 0.46 * np.clip((R - r0) / (W * 0.7), 0, 1))
    m = np.where(L, 0.0 if x == "bn" else 1.0, m)
    if x == "nb": m = np.where(L, 1.0, 1 - m)
    if x == "iris":
        h = (an / (2 * np.pi) + R / W * 0.5 + 0.17 * k) % 1; col = np.stack([np.clip(abs((h * 6 + o) % 6 - 3) - 1, 0, 1) for o in (0, 4, 2)], 2) * 0.85 + 0.15
        return Image.fromarray((np.clip(m[..., None] * col, 0, 1) * 255).astype(np.uint8))
    return Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).convert("RGB")


exec(medio.replace('sorted(glob.glob(f"{base}/{t}/f/*.png"))', 'sorted(glob.glob(f"{base}/{t}/f/*.png"))[:CORTE.get(t)]').replace('dibujo(src, x, k, CENTRO[t]) if x in ("tinta", "geo")', 'impacto(src, x, k, CENTRO[t]) if x in ("bn", "nb", "iris") else dibujo(src, x, k, CENTRO[t]) if x in ("tinta", "geo")'))
exec(zumbido)
exec("def madera" + _a5.split("def madera")[1].split("def abre")[0])
dura = lambda a, b: (cuando[b] - cuando[a]) / FPS
def campanita(f0, d=0.9): t = T(d); return (np.sin(2 * np.pi * f0 * t) + 0.5 * np.sin(2 * np.pi * f0 * 2.01 * t) + 0.25 * np.sin(2 * np.pi * f0 * 3.02 * t)) * np.exp(-t * 5)
def latido(): return bum(0.35, 70, 40, 11)


pon(fuego(dura(("51", 0), ("52", 0))), "51", 0, 0.13)
for i, f in enumerate((4, 9, 12, 14, 16, 18, 22)):                       # cada meme que se deshace: polvo brillante y su nota
    pon(ruido(0.9, 2500, 9000, lambda u: np.sin(np.pi * u) * np.repeat(rng.random(len(u) // 300 + 1), 300)[:len(u)] ** 2), "51", f, 0.30)
    pon(campanita((392, 440, 494, 587, 659, 740, 880)[i]), "51", f + 34, 0.40); pon(fiu(0.45, 300, 3200), "51", f + 24, 0.35); pon(bum(0.4, 90, 50, 9), "51", f + 36, 0.45)
pon(coro(2.6, 146.8), "51", 12, 0.38); pon(carga(1.1), "51", 47, 0.45)
pon(latido(), "52", 3, 0.9); pon(latido(), "52", 7, 0.6)
pon(fiu(0.5, 900, 7000), "52", 14, 0.6); pon(campanita(1318, 1.4), "52", 15, 0.55); pon(bum(1.2, 70, 30, 2.4), "52", 15, 0.9); pon(zumba(0.9), "52", 16, 0.3)
pon(carga(26 / 24), "53", 0, 1.0); pon(coro(1.1, 220), "53", 0, 0.4)
for f in range(2, 24, 4): pon(ruido(0.11, 2500, 9000, lambda u: (1 - u) * (rng.random(len(u)) > 0.6)), "53", f, 0.4)
pon(explota(2.6), "53", 25, 1.2); pon(bum(2.4, 140, 22, 1.5), "53", 25, 1.3); pon(explota(2.2), "54", 0, 1.0); pon(piedritas(2.2), "54", 4, 0.5)
pon(zumba(dura(("54", 0), ("55", 65))), "54", 1, 0.34); pon(coro(2.9, 146.8), "54", 0, 0.6); pon(bum(1.6, 60, 28, 1.2), "54", 13, 0.8)
for f in range(6, 70, 9): pon(ruido(0.11, 2500, 9000, lambda u: (1 - u) * (rng.random(len(u)) > 0.6)), "54", f, 0.3)
pon(fiu(0.35, 300, 4200), "55", 9, 0.8)
for i, f in enumerate((15, 25, 35)): pon(pina(i), "55", f, 1.1); pon(bum(1.0, 130, 34, 3.4), "55", f, 1.0); pon(explota(0.9), "55", f, 0.55); pon(fiu(0.25, 400, 3600), "55", f + 5, 0.6)
pon(carga(0.3), "55", 40, 0.6); pon(pina(3), "55", 47, 1.3); pon(explota(2.0), "55", 47, 1.2); pon(bum(2.2, 150, 22, 1.7), "55", 47, 1.3); pon(piedritas(1.4), "55", 51, 0.5); pon(rugido(0.9, 90), "55", 50, 0.35)
exec(final)
