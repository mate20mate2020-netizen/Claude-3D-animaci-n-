"""Estampado del boxer del alcalde (dibujo propio): celeste con patitos de goma, elástico blanco y dobladillo.
Uso: python3 estampa_boxer.py <salida.png>. El ancho da la vuelta a la pierna; el alto va del dobladillo a la cintura."""
import sys
from PIL import Image, ImageDraw
W, H, Z = 2048, 512, 3
im = Image.new("RGB", (W * Z, H * Z), "#7fd3f5"); d = ImageDraw.Draw(im)
def el(cx, cy, rx, ry, c): d.ellipse([(cx - rx) * Z, (cy - ry) * Z, (cx + rx) * Z, (cy + ry) * Z], fill=c)
def pol(p, c): d.polygon([(x * Z, y * Z) for x, y in p], fill=c)
def pato(x, y, s, m):                                                    # m = 1 mira a la derecha, -1 a la izquierda
    for g, a, b, n in ((7, "#1b4f86", "#1b4f86", "#1b4f86"), (0, "#ffd21f", "#f5b400", "#ff7a1a")):
        q = g / s
        pol([(x + m * s * (-34 - q), y + s * (-20 - q)), (x + m * s * (-52 - q), y + s * (-26 - q)), (x + m * s * (-40), y + s * (18 + q)), (x, y + s * (20 + q))], a)
        el(x, y + 12 * s, 44 * s + g, 27 * s + g, a); el(x + m * 24 * s, y - 24 * s, 25 * s + g, 24 * s + g, a)
        pol([(x + m * s * 44, y - s * (32 + q)), (x + m * s * (68 + q), y - s * 20), (x + m * s * 44, y - s * (10 - q))], n)
    el(x - m * 8 * s, y + 10 * s, 22 * s, 13 * s, "#f5b400"); el(x + m * 30 * s, y - 29 * s, 5.5 * s, 6.5 * s, "#15161c"); el(x + m * 32 * s, y - 31 * s, 2 * s, 2 * s, "#ffffff")
P = W / 8
for i in range(8):
    pato((i + .0) * P, 165, .95, 1); pato((i + .5) * P, 335, .95, -1)
    if i == 0: pato(8 * P, 165, .95, 1)
    for x, y, r in (((i + .5) * P, 165, 11), ((i + .5) * P + 24, 140, 6), (i * P, 335, 11), (i * P + 24, 310, 6), (i * P + W, 335, 11)): el(x, y, r + 3, r + 3, "#d9f4ff"); el(x, y, r - 1, r - 1, "#a9e4fb")
d.rectangle([0, 0, W * Z, 84 * Z], fill="#fbfbff")                       # elástico
for x in range(0, W, 16): d.rectangle([x * Z, 0, (x + 5) * Z, 84 * Z], fill="#dcdfee")
d.rectangle([0, 20 * Z, W * Z, 32 * Z], fill="#ff4f7b"); d.rectangle([0, 50 * Z, W * Z, 62 * Z], fill="#ff4f7b"); d.rectangle([0, 82 * Z, W * Z, 88 * Z], fill="#3c8fc4")
d.rectangle([0, 462 * Z, W * Z, H * Z], fill="#4aa9dd"); d.rectangle([0, 458 * Z, W * Z, 463 * Z], fill="#2f7fb5")
for x in range(0, W, 32): d.rectangle([x * Z, 476 * Z, (x + 19) * Z, 482 * Z], fill="#ffffff")
im.resize((W, H), Image.LANCZOS).save(sys.argv[1])
