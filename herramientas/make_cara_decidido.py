"""Cara "decidido": la "furious" con las cejas hacia abajo en el centro (enojo de verdad) y sin la venita. Uso: python3 make_cara_decidido.py <assets/generated/faces>"""
import sys
from PIL import Image, ImageDraw
d = sys.argv[1]
im = Image.open(d + "/furious.png").convert("RGBA"); W, H = im.size
im.paste((0, 0, 0, 0), (0, 0, W, int(H * 0.325)))
g = ImageDraw.Draw(im); w = int(W * 0.034)
for a, b in (((0.21, 0.225), (0.455, 0.335)), ((0.79, 0.225), (0.545, 0.335))):
    p = [(a[0] * W, a[1] * H), (b[0] * W, b[1] * H)]; g.line(p, fill=(20, 20, 22, 255), width=w)
    for x, y in p: g.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=(20, 20, 22, 255))
im.save(d + "/decidido.png")
