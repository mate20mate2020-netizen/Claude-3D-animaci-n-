"""Segunda tanda de memes de video sin fondo: doge mamado (flexiona los pectorales), gato OIIA, gato feliz, gato banana y capibara.
Uso (desde town-story-engine): python -I ../herramientas/stickers_leyendas2.py <carpeta con los stickers> [muestra.mp4 fondo.png]"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import map_coordinates
sys.argv, args = [sys.argv[0], sys.argv[1]], sys.argv
codigo = open("../herramientas/stickers_leyendas.py", encoding="utf8").read()
src = args[1]; exec(codigo.split('\nt = [limpia')[0])
VEL = lambda fr, n: [fr[int(i * len(fr) / n)] for i in range(n)]

# doge: respira y mueve un pectoral y después el otro
d = np.pad(np.asarray(limpia(Image.open(src + "/p_doge.AAAAi.gif").convert("RGBA"))).astype(float), ((24, 0), (24, 24), (0, 0)))
H, W = d.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(float); pre = np.dstack([d[..., :3] * d[..., 3:] / 255, d[..., 3]]); fr = []
def bulto(cx, cy, r, k):                                                 # agranda una zona con borde suave
    q = np.clip(1 - ((xx - cx) ** 2 + (yy - cy) ** 2) / r ** 2, 0, 1) ** 2 * k; return -(xx - cx) * q, -(yy - cy) * q
for i in range(36):
    t = i / 36; a, b = (max(0, math.sin(2 * math.pi * (2 * t))) * (t < .5), max(0, math.sin(2 * math.pi * (2 * t - 1))) * (t >= .5)); r = math.sin(2 * math.pi * t * 2)
    dx = (xx - W / 2) * -0.012 * r; dy = (yy - H) * -0.010 * r
    for cx, cy, R, k in ((W * .37, H * .39, 95, .30 * a), (W * .63, H * .39, 95, .30 * b), (W * .13, H * .42, 85, .20 * a), (W * .87, H * .42, 85, .20 * b)):
        u, v = bulto(cx, cy, R, k); dx, dy = dx + u, dy + v
    o = np.dstack([map_coordinates(pre[..., c], [yy + dy, xx + dx], order=1) for c in range(4)]); o[..., :3] = o[..., :3] * 255 / np.maximum(o[..., 3:], 1)
    fr.append(Image.fromarray(o.clip(0, 255).astype(np.uint8), "RGBA"))
guardar("doge", fr)
c = [limpia(f, 0.62) for f in cuadros(src + "/c_oiia.AAAAl.webp")]
guardar("oiia", [c[0]] * 10 + VEL(c, 16) * 2)
c = [limpia(f, 0.85) for f in cuadros(src + "/e_happy.AAAAi.gif")]; guardar("feliz", VEL(c, 115))
c = [limpia(f, 0.9) for f in cuadros(src + "/g_banana.AAAAl.webp")]; guardar("banana", VEL(c, 132)[:66])
c = [limpia(f, 0.8) for f in cuadros(src + "/n_capi.AAAAl.webp")]; guardar("capibara", VEL(c, 32))
if len(args) > 3:
    F = ImageFont.truetype("assets/fonts/Montserrat-900.ttf", 40)
    bg = Image.open(args[3]).convert("RGB").resize((1080, 1920)); p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "24", "-i", "pipe:0", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", args[2]], stdin=subprocess.PIPE)
    L = [("doge", "1. DOGE MAMADO", 290, 760, 560), ("oiia", "2. GATO OIIA", 800, 760, 400), ("feliz", "3. GATO FELIZ", 200, 1300, 400), ("banana", "4. GATO BANANA", 780, 1300, 400), ("capibara", "5. CAPIBARA", 540, 1790, 380)]
    G = {n: [Image.open(f"{OUT}/{n}/{k}") for k in sorted(os.listdir(f"{OUT}/{n}"))] for n, *_ in L}
    G = {n: [f.resize((round(f.width * h / f.height), h), Image.LANCZOS) for f in G[n]] for n, _, _, _, h in L}
    for i in range(144):
        im = bg.copy(); D = ImageDraw.Draw(im)
        for n, tx, x, y, h in L:
            f = G[n][i % len(G[n])]; im.paste(f, (x - f.width // 2, y - h), f); D.text((x, y + 34), tx, font=F, fill="white", anchor="mm", stroke_width=6, stroke_fill="#111")
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
