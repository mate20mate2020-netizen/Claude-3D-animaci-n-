"""Saca el borde blanco de sticker a los memes en foto y recorta el gato Folk Valley nuevo con su peluca.
Uso: python -I sin_borde.py <memes_con_borde/> <memes/> <foto_folk.png> <modelo.onnx>"""
import sys

import numpy as np
import onnxruntime as ort
from PIL import Image
from scipy import ndimage as N

A, D, F, M = sys.argv[1:5]
for n in ("auto", "jimothy", "pollito", "escudo", "punch", "pacu"):
    im = Image.open("%s/%s.png" % (A, n)).convert("RGBA")
    p = Image.new("RGBA", (im.width + 8, im.height + 8))
    p.paste(im, (4, 4))
    c = np.array(p)
    a = c[..., 3] > 128
    ink = a & (c[..., :3].min(-1) < 205)                        # lo que no es blanco
    dentro = N.distance_transform_edt(a)
    fuera = N.binary_propagation(~a, mask=~ink & (dentro < 22))    # blanco pegado al borde
    k = N.binary_fill_holes(N.binary_opening(a & ~fuera, iterations=2))
    k = N.binary_erosion(k, iterations=2)
    c[..., 3] = (N.gaussian_filter(k * 1.0, 1.0) * 255).astype("uint8")
    q = Image.fromarray(c)
    q.crop(q.getchannel("A").point(lambda v: 255 * (v > 30)).getbbox()).save("%s/%s.png" % (D, n))
im = Image.open(F).convert("RGB")
e = im.width / 921.0
im = im.crop(tuple(int(v * e) for v in (2, 468, 910, 1388))).resize((912, 924), Image.LANCZOS)
net = ort.InferenceSession(M, providers=["CPUExecutionProvider"])
x = np.asarray(im.resize((1024, 1024), Image.LANCZOS), np.float32) / 255 - .5
m = net.run(None, {net.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0][0, 0]
m = np.asarray(Image.fromarray(((m - m.min()) / (m.max() - m.min()) * 255).astype("uint8")).resize(im.size, Image.LANCZOS)) / 255.0
m = np.clip((m - .4) / .3, 0, 1)
l, z = N.label(m > .5)
m = m * (l == 1 + int(np.argmax(N.sum(m > .5, l, range(1, z + 1)))))
m = np.maximum(m, N.binary_fill_holes(m > .5) * 1.0)
m = N.gaussian_filter(N.grey_erosion(m, size=4), 1.0)
im.putalpha(Image.fromarray((m * 255).astype("uint8")))
g = im.crop(im.getbbox())
g.save(D + "/folk.png")
# peluca: el casquito de pelo oscuro de arriba de las cejas, con las puntas en zigzag
c = np.array(g)
h = 262 - 26 * np.abs(np.sin(np.arange(g.width) / 21.0))
c[np.arange(g.height)[:, None] > h[None, :], 3] = 0
c[..., :3] = (c[..., :3] * 0.62).astype("uint8")
q = Image.fromarray(c)
q.crop(q.getbbox()).save(D + "/peluca.png")
