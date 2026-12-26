"""Montaje del acto 3 (los espíritus sostienen a Pacu; sin voces todavía). Uso: python3 armar_especial3.py <carpeta de coreo_especial3.py> <assets/sfx> <salida.mp4>
La viñeta (18) va dibujada de a dos cuadros, como las películas de historieta."""
import os
from concurrent.futures import ProcessPoolExecutor
from vineta import vineta
aca = os.path.dirname(os.path.abspath(__file__))
acto2 = open(os.path.join(aca, "armar_especial2.py"), encoding="utf8").read()
exec(acto2.split('\nTRAMOS = ["9"')[0])
if __name__ == "__main__":
    base, sfx, out = sys.argv[1:4]
    os.makedirs(base + "/18/f", exist_ok=True)
    with ProcessPoolExecutor(3) as ex:
        tr = {f: ex.submit(vineta, f"{base}/18p/f/{f:04d}.png", f"{base}/18g/f/{f:04d}.png", f) for f in range(0, 104, 2)}
        for f, r in tr.items():
            im = Image.fromarray(r.result())
            for k in (0, 1): im.save(f"{base}/18/f/{f + k:04d}.png", compress_level=1)
    TRAMOS = ["17", "18", "19"]
    CENTRO = {"17": (0.5, 0.5), "19": (0.5, 0.5)}
    FX = {("17", 73): (["blanco"], 1), ("18", 103): (["blanco", "blanco"], 2), ("19", 0): (["blanco", "geo", "blanco"], 3), ("19", 1): (None, 3)}
    GOLPES = {"19": (0,)}
    amb = acto2.split('\ndef ambiente')[1].split('\nexec(medio)')[0]
    exec("def ambiente2" + amb)
    def ambiente(im, t, f):
        if t == "18": return im
        im = ambiente2(im, t, f)
        if t == "17" and f > 50:                                          # el mundo se va poniendo gris y blanco
            a = np.asarray(im).astype(float); u = (f - 50) / 24
            g = a.mean(2, keepdims=True); a = a * (1 - u) + (g * 0.6 + 255 * 0.4) * u; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        return im
    exec(medio); exec(zumbido)
    def latido(): a = bum(0.45, 74, 38, 9); b = np.zeros(int(0.62 * SR)); b[:len(a)] += a; n = int(0.20 * SR); m = min(len(a), len(b) - n); b[n:n + m] += 0.7 * a[:m]; return b
    def coro(d, notas, sube=1.0):                                          # aire con brillo: aparición de los espíritus
        t = T(d); y = sum(np.sin(2 * np.pi * h * (1 + 0.003 * np.sin(2 * np.pi * (4.5 + k * 0.3) * t)) * t + k) / (1 + 0.5 * k) for k, h in enumerate(notas))
        return (y / abs(y).max() + 0.25 * ruido(d, 2500, 9000, lambda u: np.ones_like(u))) * (t / d) ** sube * np.minimum(1, (d - t) / 0.15)
    pon(fuego(2.4), "17", 0, 0.16); pon(wav("step_grass_1"), "17", 20, 0.7); pon(wav("step_grass_3"), "17", 42, 0.7)
    for k, f in enumerate((48, 54, 60)): pon(wav(f"step_grass_{k}"), "17", f, 0.6)
    for f in (34, 41, 47, 53): pon(ruido(0.12, 2500, 9000, lambda u: (1 - u) * (rng.random(len(u)) > 0.6)), "17", f, 0.5)
    t = T(1.0); pon(np.sin(2 * np.pi * 3900 * t) * np.sin(np.pi * t) * 0.5, "17", 58, 0.10)
    for f in (62,): pon(latido(), "17", f, 0.9)
    for f in (6, 24): pon(latido(), "18", f, 1.0)
    pon(coro(2.0, (330, 415, 494, 659)), "18", 20, 0.26); pon(bum(1.2, 90, 40, 3), "18", 38, 0.7); pon(ruido(0.8, 300, 2400, lambda u: (1 - u)), "18", 38, 0.35)
    pon(coro(1.5, (440, 554, 659, 880), 1.6), "18", 68, 0.34); pon(carga(1.2), "18", 76, 0.55)
    for f in (52, 66, 76, 83, 89, 94, 98): pon(latido(), "18", f, 0.7)
    pon(explota(2.0), "19", 0, 1.1); pon(bum(1.8, 130, 24, 2), "19", 0, 1.1); pon(zumba(46 / 24), "19", 1, 0.42)
    for f in (6, 13, 19, 27, 33, 41): pon(ruido(0.11, 2500, 9000, lambda u: (1 - u) * (rng.random(len(u)) > 0.6)), "19", f, 0.35)
    exec(final)
