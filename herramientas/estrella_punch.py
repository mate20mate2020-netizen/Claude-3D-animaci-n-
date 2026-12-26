"""Estrella dorada con Punch abrazado a su peluche adentro, en video (ida y vuelta, en ciclo).
Uso: python -I estrella_punch.py <cuadros/> <salida/>"""
import glob
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

I, O = sys.argv[1:3]
os.makedirs(O, exist_ok=True)
fs = sorted(glob.glob(I + "/*.png"))
fs = fs + fs[-2:0:-1]
Z, K = 900, 2                                                # tamano final y supermuestreo


def estrella(r, blur):                                      # estrella gordita de puntas redondas
    m = Image.new("L", (Z * K, Z * K))
    c = Z * K / 2
    p = [(c + (r if i % 2 == 0 else r * .66) * K * math.sin(math.pi * i / 5), c * 1.05 - (r if i % 2 == 0 else r * .66) * K * math.cos(math.pi * i / 5)) for i in range(10)]
    ImageDraw.Draw(m).polygon(p, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(blur * K)).point(lambda v: max(0, min(255, (v - 118) * 12)))
    return m.resize((Z, Z), Image.LANCZOS)


fuera, medio, dentro = estrella(425, 13), estrella(405, 13), estrella(362, 11)
y = np.linspace(0, 1, Z)[:, None, None]
oro = (np.array((255, 226, 92)) * (1 - y) + np.array((250, 160, 20)) * y) * np.ones((Z, Z, 1))
base = Image.new("RGBA", (Z, Z), (255, 244, 176, 0))
base.putalpha(fuera)
base.paste(Image.fromarray(oro.astype("uint8")), (0, 0), medio)
som = np.asarray(dentro.filter(ImageFilter.GaussianBlur(16))) / 255.0
for i, f in enumerate(fs):
    c = Image.open(f).convert("RGB").crop((20, 84, 370, 434)).resize((Z, Z), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 60, 2))
    a = 255 * (np.asarray(c) / 255.0) ** .8 * (.55 + .45 * np.clip((som[..., None] - .5) * 2.4, 0, 1)) * np.array((1.1, 1.06, 1.0))
    g = base.copy()
    g.paste(Image.fromarray(np.clip(a, 0, 255).astype("uint8")), (0, 0), dentro)
    g.save("%s/%04d.png" % (O, i + 1))
print(len(fs), "cuadros")
