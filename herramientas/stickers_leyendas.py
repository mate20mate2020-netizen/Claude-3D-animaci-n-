"""Convierte los stickers sin fondo de Tung Tung, "67" y Cheems en memes de video (assets/memes/vid/<nombre>/0001.png, 24 fps, en ciclo).
A Cheems le pone un bate dibujado y lo hace pegar el BONK.  Uso (desde town-story-engine): python -I ../herramientas/stickers_leyendas.py <carpeta con t1, t3, c4>"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
src = sys.argv[1]
OUT = "assets/memes/vid"


def cuadros(p):
    im = Image.open(p); r = []
    for j in range(im.n_frames): im.seek(j); r.append(im.convert("RGBA"))
    return r


def limpia(im, gama=1.0):                                                 # come 1 píxel de borde y lo suaviza
    a = np.asarray(im).astype(float); A = Image.fromarray(a[..., 3].astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
    c = 255 * (a[..., :3] / 255) ** gama; return Image.fromarray(np.dstack([c, np.asarray(A)]).clip(0, 255).astype(np.uint8), "RGBA")


def guardar(n, fr):
    x0, y0, x1, y1 = np.array([f.getchannel("A").point(lambda v: 255 * (v > 20)).getbbox() for f in fr]).T
    b = (int(x0.min()), int(y0.min()), int(x1.max()), int(y1.max())); d = f"{OUT}/{n}"; os.makedirs(d, exist_ok=True)
    for i, f in enumerate(fr, 1): f.crop(b).save(f"{d}/{i:04d}.png")
    print(n, len(fr), (b[2] - b[0], b[3] - b[1]))


t = [limpia(f, 0.68) for f in cuadros(src + "/t1.AAAAl.webp")]
guardar("tung", [t[int(i * len(t) / 34)] for i in range(34)])
t = [limpia(f) for f in cuadros(src + "/t3.AAAAi.gif")]
guardar("seis_siete", [t[int(i * len(t) / 39)] for i in range(39)])

# Cheems: cuerpo quieto + mano recortada encima del bate
c = cuadros(src + "/c4.AAAAl.webp")[0]; a = np.asarray(c).astype(int); M = np.zeros(a.shape[:2], np.uint8)
z = (slice(238, 376), slice(166, 262)); q = a[z]
M[z] = 255 * ((abs(q[..., :3] - [253, 216, 194]).max(2) < 30) & (q[..., 3] > 100))
M = np.asarray(Image.fromarray(M).filter(ImageFilter.MedianFilter(7)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.8)))
mano = c.copy(); mano.putalpha(Image.fromarray(np.minimum(M, a[..., 3].astype(np.uint8)))); cuerpo = limpia(c)
K = 3; bate = Image.new("RGBA", (90 * K, 330 * K)); L = 330 * K                 # vertical, mango abajo
for y in range(L):
    u = y / L; r = (30 if u < 0.42 else 30 - 19 * min(1, (u - 0.42) / 0.36)) * K
    if u < 0.09: r *= math.sqrt(max(0, 1 - ((0.09 - u) / 0.09) ** 2))
    if u > 0.95: r = 16 * K
    for x in range(int(45 * K - r), int(45 * K + r)):
        s = (x - 45 * K) / max(1, r); v = 1.06 - 0.42 * max(0, s) ** 1.5 - 0.20 * max(0, -s - 0.5) + 0.03 * math.sin(x * 0.5 + 2 * math.sin(y * 0.012))
        bate.putpixel((x, y), tuple(int(min(255, k * v)) for k in (226, 172, 104)) + (255,))
bate = bate.resize((90, 330), Image.LANCZOS)
B0 = (330, 330); P = (B0[0] + 212, B0[1] + 318)                             # dónde está la mano en el lienzo grande
F = ImageFont.truetype("assets/fonts/Fredoka-var.ttf", 120); F.set_variation_by_axes([700, 100])
def giro(im, ang, piv, dx=0, dy=0): return im.rotate(ang, Image.BICUBIC, center=piv, translate=(dx, dy))
fr = []
for i in range(26):
    if i < 9: ang, cu, bonk = 0 - 38 * math.sin(i / 9 * math.pi / 2), -5 * i / 9, 0          # toma impulso
    elif i < 12: u = (i - 8) / 3; ang, cu, bonk = -38 + 134 * u, -5 + 19 * u, 0               # golpe hacia la izquierda
    elif i < 20: k = i - 12; ang, cu, bonk = 96 - 9 * math.exp(-k * .8) * math.cos(k * 2.4), 14 - 0.5 * k, 1 - max(0, k - 6) / 2
    else: u = (i - 19) / 6; u = u * u * (3 - 2 * u); ang, cu, bonk = 96 * (1 - u), 10 * (1 - u), 0
    li = Image.new("RGBA", (900, 860)); pie = (B0[0] + 300, B0[1] + 440)
    cuer, man, bt = (Image.new("RGBA", li.size) for _ in range(3))
    cuer.paste(cuerpo, B0); man.paste(mano, B0); bt.paste(bate, (P[0] - 45, P[1] - 295)); bt = giro(bt, ang, P)
    for w in (cuer, bt, man): li.alpha_composite(giro(w, cu, pie))
    if bonk > 0:
        o = Image.new("RGBA", li.size); d = ImageDraw.Draw(o); e = 1.25 if i == 12 else 1.0; C = (345, 250)
        pt = [(C[0] + e * R * 1.25 * math.cos(g), C[1] + e * R * 0.8 * math.sin(g)) for g, R in ((math.pi * n / 11, 175 if n % 2 else 118) for n in range(22))]
        d.polygon(pt, fill="#ffd21f", outline="#1b1208", width=9); d.text(C, "¡BONK!", font=F.font_variant(size=int(88 * e)) if False else F, fill="#d3121f", stroke_width=9, stroke_fill="white", anchor="mm") if e else None
        o = o.rotate(9, Image.BICUBIC, center=C); o.putalpha(o.getchannel("A").point(lambda v: int(v * bonk))); li.alpha_composite(o)
    fr.append(li)
guardar("cheems", fr)
