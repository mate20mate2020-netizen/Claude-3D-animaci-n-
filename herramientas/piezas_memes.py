"""Piezas del Short de Año Nuevo hechas a partir de los recortes: escudo, peluca, estrella de Punch, medidor que sube,
Jimothy rodando, fuegos artificiales y el auto con vidrios oscuros.  Uso (desde town-story-engine): python ../herramientas/piezas_memes.py"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = "assets/memes/"
op = lambda n: Image.open(D + n + ".png").convert("RGBA")


def sticker(im, r=5):                                      # borde blanco tipo sticker
    im2 = Image.new("RGBA", (im.width + 4 * r, im.height + 4 * r))
    im2.paste(im, (2 * r, 2 * r))
    a = im2.split()[3].filter(ImageFilter.MaxFilter(2 * r + 1)).filter(ImageFilter.GaussianBlur(1))
    bg = Image.new("RGBA", im2.size, (255, 255, 255, 0))
    bg.putalpha(a)
    bg.alpha_composite(im2)
    return bg.crop(bg.getbbox())


def star(R, r, c, k=5):
    return [(c + (R if i % 2 == 0 else r) * math.sin(math.pi * i / k), c - (R if i % 2 == 0 else r) * math.cos(math.pi * i / k)) for i in range(2 * k)]


# escudo solo (círculo del medio del esqueleto)
e = op("esqueleto")
m = Image.new("L", e.size)
cx, cy, r = 636, 498, 234
ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
x = Image.new("RGBA", e.size)
x.paste(e, (0, 0), m)
sticker(x.crop(x.getbbox())).save(D + "escudo.png")
# peluca
f = op("folk")
p = f.crop((0, 0, f.width, 250))
a = np.array(p)
h = 246 + 26 * np.sin(np.arange(p.width) / 17.0) - 26                # puntas del flequillo
a[np.arange(p.height)[:, None] > h[None, :], 3] = 0
sticker(Image.fromarray(a).crop(Image.fromarray(a).getbbox())).save(D + "peluca.png")
# estrella con la cara de Punch
S = 900
g = Image.new("RGBA", (S, S))
ImageDraw.Draw(g).polygon(star(440, 215, S / 2), fill=(255, 205, 40, 255), outline=(255, 240, 150, 255), width=14)
q = op("punch")
c = q.crop((620, 0, 936, 300))
c = c.resize((c.width * 13 // 10, c.height * 13 // 10))
g.alpha_composite(c, (S // 2 - c.width // 2 + 10, S // 2 - c.height // 2 + 30))
g.save(D + "punch_estrella.png")
# auto: vidrios oscuros (que no se vea nadie) y sin la mancha roja
c = op("chile")
a = np.array(c)
yy, xx = np.mgrid[0:c.height, 0:c.width]
red = (a[..., 0] > 150) & (a[..., 1] < 70) & (xx > 440) & (yy > 640)
red = np.array(Image.fromarray((red * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))) > 0
a[red & (a[..., 3] > 0), :3] = (28, 28, 30)
c = Image.fromarray(a)
dr = ImageDraw.Draw(c)
dr.polygon([(452, 60), (478, 72), (474, 180), (462, 300), (410, 318), (335, 300), (385, 170)], fill=(24, 32, 40, 255))
dr.polygon([(545, 80), (640, 55), (672, 110), (690, 235), (640, 260), (545, 300)], fill=(24, 32, 40, 255))
dr.line([(360, 290), (430, 120)], fill=(90, 110, 125, 255), width=10)
c.save(D + "auto.png")
# medidor: la aguja sube hasta el rojo y tiembla
os.makedirs(D + "vid/medidor", exist_ok=True)
b = op("cortisol")
ox, oy = 459, 486                                                     # centro de la aguja
d2 = ImageDraw.Draw(b)
base = b.copy()
w = Image.new("RGBA", b.size)
A = np.array(b)
yy, xx = np.mgrid[0:b.height, 0:b.width]
rr, th = np.hypot(xx - ox, yy - oy), np.degrees(np.arctan2(oy - yy, xx - ox))
blue = (A[..., 2].astype(int) > A[..., 0].astype(int) + 25) & (A[..., 0] < 120) & (rr < 275) & (yy < oy + 45)
blue = np.array(Image.fromarray((blue * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))) > 0
A[blue & (rr < 215)] = (255, 255, 255, 255)
A[blue & (rr >= 215)] = (240, 38, 60, 255)
base = Image.fromarray(A)
rnd = random.Random(2)
for i in range(84):
    t = i / 24
    u = min(1, t / 1.9)
    an = 170 - 165 * u ** 1.6 + (rnd.uniform(-7, 7) if u >= 1 else 0)
    z = base.copy()
    if u >= 1:
        R_ = np.array(z).astype(float)
        k_ = 0.28 + 0.2 * math.sin(t * 30)
        R_[..., 1:3] *= 1 - k_
        z = Image.fromarray(R_.clip(0, 255).astype(np.uint8))
    dd = ImageDraw.Draw(z)
    ca, sa = math.cos(math.radians(an)), math.sin(math.radians(an))
    dd.polygon([(ox + 265 * ca, oy - 265 * sa), (ox + 15 * sa, oy + 15 * ca), (ox - 15 * sa, oy - 15 * ca)], fill=(24, 44, 92, 255))
    dd.ellipse((ox - 34, oy - 34, ox + 34, oy + 34), fill=(48, 84, 150, 255))
    n = Image.new("RGBA", (z.width + 60, z.height + 60))
    j = (rnd.randint(-14, 14), rnd.randint(-14, 14)) if u >= 1 else (0, 0)
    n.paste(z, (30 + j[0], 30 + j[1]))
    n.resize((n.width * 2 // 3, n.height * 2 // 3), 1).save(D + "vid/medidor/%04d.png" % (i + 1))
# Jimothy rodando (una vuelta por segundo)
os.makedirs(D + "vid/jimothy_rueda", exist_ok=True)
q = op("jimothy")
s = int(math.hypot(*q.size)) + 4
sq = Image.new("RGBA", (s, s))
sq.paste(q, ((s - q.width) // 2, (s - q.height) // 2))
for i in range(24):
    sq.rotate(-15 * i, Image.BICUBIC).resize((720, 720), 1).save(D + "vid/jimothy_rueda/%04d.png" % (i + 1))
# fuegos artificiales
os.makedirs(D + "vid/fuegos", exist_ok=True)
W, H = 900, 600
rnd = random.Random(8)
B = [(rnd.uniform(130, 770), rnd.uniform(110, 330), k * 7, rnd.uniform(120, 190), c) for k, c in enumerate(["#ff4d6d", "#ffd23f", "#4cc9f0", "#80ed99", "#c77dff", "#ff9f1c", "#ff4d6d", "#4cc9f0"])]
for i in range(56):
    im = Image.new("RGBA", (W, H))
    for x0, y0, st, R, c in B:
        for age in ((i - st) % 56,):
            if age < 5:                                                # sube
                y = H - (H - y0) * (age + 1) / 6
                ImageDraw.Draw(im).line((x0, y + 40, x0, y), fill="#fff3c4", width=5)
            elif age < 30:
                u = (age - 5) / 24
                rr = R * (1 - (1 - u) ** 3)
                dr = ImageDraw.Draw(im)
                rgb = tuple(int(c[j:j + 2], 16) for j in (1, 3, 5))
                for k in range(22):
                    an = 2 * math.pi * k / 22
                    for fr in (1.0, 0.6):
                        x, y = x0 + rr * fr * math.cos(an), y0 + rr * fr * math.sin(an) + 60 * u * u
                        l = 0.55
                        col = rgb + (int(255 * min(1, 2.2 * (1 - u))),)
                        dr.line((x0 + (x - x0) * l, y0 + (y - y0) * l, x, y), fill=col, width=9)
                        dr.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(255, 255, 255, col[3]))
    im.save(D + "vid/fuegos/%04d.png" % (i + 1))
