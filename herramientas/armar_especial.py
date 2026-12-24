"""Montaje del especial de Año Nuevo, acto por acto: fogonazos, apagón, temblores y sonidos (sin voces todavía).
Uso: python3 armar_especial.py <carpeta de coreo_especial.py> <assets/sfx> <salida.mp4>"""
import glob, os, subprocess, sys, tempfile
base, sfx, out = sys.argv[1:4]
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "armar_pelea_roja.py"), encoding="utf8").read()
exec(_src.split("def ambiente")[0])                                   # dibujo() y los importes
exec("def efecto" + _src.split("def efecto")[1].split("tmp, i, cuando")[0])
exec("def pon(" + _src.split("def pon(")[1].split('pon(ruido(0.5, 200')[0])   # sonidos hechos por código
TRAMOS = ["1", "2", "3", "4", "5", "6a", "6b", "7", "8"]
CENTRO = {"3": (0.5, 0.42), "6b": (0.35, 0.55), "8": (0.5, 0.5)}
FX = {("3", 5): (["blanco", "tinta", "tinta"], 3), ("3", 6): (None, 3), ("3", 48): (["geo", "tinta", "blanco"], 3), ("3", 49): (None, 2),
      ("6b", 0): (["loco", "tinta", "tinta", "blanco"], 4), ("6b", 2): (None, 3), ("8", 19): (["blanco", "geo", "blanco"], 3), ("8", 20): (None, 3)}


def ambiente(im, t, f):
    a = np.asarray(im).astype(float) / 255
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    v = (((xx / a.shape[1] - 0.5) * 1.5) ** 2 + ((yy / a.shape[0] - 0.5) * 1.2) ** 2)[..., None]
    if t == "2" and f >= 22:                                          # una sombra enorme tapa la luz
        u = min(1, (f - 22) / 9); a = a * (1 - u * np.array([0.60, 0.62, 0.46]))
    if t in ("3", "4"):                                               # se tragó la luz: apagón que se recupera de a poco
        d = f - 48 if t == "3" else f + 30
        if d >= 0: a = a * (0.42 + 0.50 * min(1, d / 60))
    luz = np.asarray(Image.fromarray((np.clip((a - 0.72) / 0.28, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(12))).astype(float) / 255
    a = 1 - (1 - np.clip(a, 0, 1)) * (1 - 0.30 * luz)
    a = np.clip(a * 1.08 + 0.10 * (a - 0.5) * (1 - abs(2 * a - 1)), 0, 1) * (1 - np.clip(v - 0.28, 0, 1) * 0.55)
    if t == "8" and f >= 19:                                          # el aura tiñe todo de azul
        a = a * np.array([0.90, 0.97, 1.06])
    q = max([1 - (f - g) / 5 for g in {"3": (5, 48), "6b": (0,), "8": (19,)}.get(t, ()) if 0 <= f - g < 5] + [0])
    if q:
        n = int(round(q * 8)); a = np.stack([np.roll(a[..., 0], n, 1), a[..., 1], np.roll(a[..., 2], -n, 1)], 2)
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


tmp, i, cuando = tempfile.mkdtemp(), 0, {}
for t in TRAMOS:
    for f, p in enumerate(sorted(glob.glob(f"{base}/{t}/f/*.png"))):
        e, n = FX.get((t, f), (None, 1)); cuando[t, f] = i
        src = ambiente(Image.open(p).convert("RGB"), t, f)
        for k in range(n):
            x = e[k] if isinstance(e, list) else e
            im = (dibujo(src, x, k, CENTRO[t]) if x in ("tinta", "geo") else efecto(src, x, k)).resize((W, H), Image.LANCZOS)
            if n > 1:
                z = 1.05 + 0.02 * k; q = max(0.0, 1 - k / n) * 26; dx, dy = rng.uniform(-q, q, 2); w, h = W / z, H / z
                x, y = np.clip((W - w) / 2 + dx, 0, W - w), np.clip((H - h) / 2 + dy, 0, H - h)
                im = im.resize((W, H), Image.BICUBIC, box=(x, y, x + w, y + h))
            im.save(f"{tmp}/{i:04d}.jpg", quality=95); i += 1
fin = i; N = int(i / FPS * SR); mix = np.zeros(N + SR * 6)


def rugido(d=2.2, f=62):                                              # voz de bestia: diente de sierra grave que tiembla + aire
    t = T(d); fr = f * (1 + 0.25 * np.sin(np.pi * t / d)) * (1 + 0.05 * np.sin(2 * np.pi * 23 * t)); fa = np.cumsum(fr) / SR
    y = sum((2 * ((fa * k) % 1) - 1) / k for k in (1, 1.5, 2.02)); y = sosfilt(butter(2, [70, 900], "band", fs=SR, output="sos"), y)
    y = y / abs(y).max() + 0.5 * ruido(d, 150, 1600, lambda u: np.ones_like(u)); return np.tanh(1.8 * y) * np.minimum(1, t / 0.12) * np.minimum(1, (d - t) / 0.5)
def tic(): t = T(0.12); return np.sin(2 * np.pi * 1500 * t) * np.exp(-t * 60) + 0.5 * np.sin(2 * np.pi * 900 * t) * np.exp(-t * 45)
def gente(d, lo=350, hi=2600):                                         # murmullo de multitud
    t = T(d); g = 0.7 + 0.3 * np.sin(2 * np.pi * 3.1 * t) * np.sin(2 * np.pi * 1.3 * t); return ruido(d, lo, hi, lambda u: np.ones_like(u)) * g
def fuego(d): return ruido(d, 60, 700, lambda u: np.ones_like(u)) * 0.6 + ruido(d, 1500, 7000, lambda u: np.repeat(rng.random(len(u) // 700 + 1), 700)[:len(u)] ** 9)
def piedritas(d=1.2): return ruido(d, 500, 5000, lambda u: (1 - u) * (np.repeat(rng.random(len(u) // 900 + 1), 900)[:len(u)] ** 4))
def carga(d):
    t = T(d); u = t / d; f = 60 * 2 ** (u * 3.6); return (0.6 * np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * ruido(d, 800, 6000, lambda q: q ** 2)) * u ** 1.3


for f in (0, 14, 28, 42, 56): pon(tic(), "1", f, 0.55); pon(bum(0.3, 90, 50, 12), "1", f, 0.25)
pon(gente(2.5 + 22 / 24), "1", 0, 0.22)
pon(bum(1.8, 44, 26, 1.0), "2", 23, 0.8); pon(ruido(0.9, 60, 500, lambda u: u ** 2), "2", 24, 0.5)
pon(fiu(0.35, 200, 1800), "3", 0, 0.7); pon(explota(2.2), "3", 5, 1.1); pon(bum(2.0, 110, 22, 1.8), "3", 5, 1.2); pon(piedritas(2.0), "3", 9, 0.5)
pon(rugido(0.95, 55), "3", 28, 0.55); pon(pina(1), "3", 48, 1.0); pon(bum(1.6, 130, 24, 2.4), "3", 48, 1.1); t = T(1.1); pon(np.sin(2 * np.pi * np.cumsum(900 * np.exp(-t * 3.2) + 40) / SR) * np.exp(-t * 2), "3", 49, 0.45)
for f in (5, 12, 19, 26): pon(pina(f), "4", f, 0.35)
t = T(0.4); pon(np.sin(2 * np.pi * np.cumsum(260 - 380 * t) / SR) * np.sin(np.pi * t / 0.4), "4", 28, 0.6)
pon(rugido(2.3), "5", 0, 0.95); pon(gente(2.2, 700, 3800), "5", 4, 0.22)
for k in range(6): pon(explota(0.9), "5", 6 + 5 * k, 0.34)
for f in range(3, 54, 4): pon(wav(f"step_concrete_{f % 5}"), "5", f, 0.3)
pon(fuego(8.4), "5", 20, 0.26)
pon(fiu(0.4, 200, 1500), "6a", 5, 0.8); pon(explota(2.0), "6b", 0, 1.1); pon(bum(1.8, 120, 24, 2), "6b", 0, 1.0); pon(piedritas(1.6), "6b", 5, 0.6)
pon(rugido(2.4, 50), "7", 2, 0.6)
pon(carga(0.8), "8", 0, 0.6); pon(explota(1.6), "8", 19, 0.9); pon(bum(1.6, 120, 28, 2.2), "8", 19, 0.9); pon(ruido(1.0, 200, 2600, lambda u: 1 - u), "8", 19, 0.4)
def zumba(d):                                                          # el aura encendida: zumbido grave que ondula + aire
    t = T(d); y = sum(np.sin(2 * np.pi * h * t + 2 * np.sin(2 * np.pi * 5.5 * t)) / k for k, h in ((1, 82), (1.6, 123), (2.4, 246))); return (0.5 * y * (0.75 + 0.25 * np.sin(2 * np.pi * 9 * t)) + 0.5 * ruido(d, 300, 3000, lambda u: np.ones_like(u))) * np.minimum(1, t / 0.08)
pon(zumba(38 / 24 + 0.2), "8", 20, 0.42)
for f in (22, 27, 31, 36, 40, 47, 52): pon(ruido(0.11, 2500, 9000, lambda u: (1 - u) * (rng.random(len(u)) > 0.6)), "8", f, 0.35)
mix = np.tanh(mix * 0.85)[:N]; j = int(0.3 * SR); mix[-j:] *= np.linspace(1, 0, j)
wavfile.write(tmp + "/a.wav", SR, (mix / abs(mix).max() * 0.8 * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-framerate", "24", "-i", tmp + "/%04d.jpg", "-i", tmp + "/a.wav", "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], check=True)
print("listo", i, "cuadros", round(i / FPS, 2), "s")
