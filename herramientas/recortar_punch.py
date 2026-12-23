"""Punch caminando con su peluche: recorta cuadro por cuadro (dos pasadas de IA: todo y solo el mono) y arma el ciclo.
Uso: python -I recortar_punch.py <cuadros/> <modelo.onnx> <salida/> <parte> <partes>   |   ... <salida/> armar <destino/>"""
import glob
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as N

I, MODEL, O = sys.argv[1:4]
fs = sorted(glob.glob(I + "/*.png"))[26:65]
W = 165


def caja(f):
    a = np.asarray(Image.open(f).convert("RGB")).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = (r - g > 62) & (r - b > 75) & (r > 110)
    m[640:] = 0
    m = N.binary_opening(m, iterations=2)
    l, c = N.label(N.binary_dilation(m, iterations=4))
    i = int(np.argmax(N.sum(m, l, range(1, c + 1)))) + 1
    y, x = np.where((l == i) & m)
    return np.median(x), np.percentile(y, 96)


if sys.argv[4] == "armar":
    D = sys.argv[5]
    os.makedirs(D, exist_ok=True)
    ms = [Image.open(p) for p in sorted(glob.glob(O + "/*.png"))]
    al = np.stack([np.asarray(m.getchannel("A")) / 255.0 for m in ms])
    for i, m in enumerate(ms):                               # el peluche siempre entero, sin niebla del piso
        c = np.asarray(m).astype(int)
        r, g, b = c[..., 0], c[..., 1], c[..., 2]
        near = N.binary_dilation(al[max(0, i - 1):i + 2].max(0) > .6, iterations=6)
        o = N.binary_opening((r - g > 55) & (r - b > 65), iterations=3) & near
        tierra = (r > 105) & (r - g > 12) & (r - g < 50) & (al[i] < .9)
        a = np.where(tierra, 0, np.clip((np.maximum(al[i], N.gaussian_filter(o * 1.0, 1.5)) - .5) / .3, 0, 1))
        a = N.binary_fill_holes(N.binary_opening(a > .5, iterations=4))
        m.putalpha(Image.fromarray((N.gaussian_filter(a * 1.0, 1.6) * 255).astype("uint8")))
    bb = [m.getchannel("A").point(lambda v: 255 * (v > 90)).getbbox() for m in ms]
    x0, y0, x1, y1 = min(b[0] for b in bb), min(b[1] for b in bb), max(b[2] for b in bb), max(b[3] for b in bb)
    for i, m in enumerate(ms):
        m.crop((x0, y0, x1, y1)).save("%s/%04d.png" % (D, i + 1))
    print(len(ms), (x1 - x0, y1 - y0))
    raise SystemExit
import onnxruntime as ort

so = ort.SessionOptions()
so.intra_op_num_threads = 1
net = ort.InferenceSession(MODEL, so, providers=["CPUExecutionProvider"])


def ia(c):
    a = np.asarray(c.resize((1024, 1024), Image.LANCZOS), np.float32) / 255 - .5
    m = net.run(None, {net.get_inputs()[0].name: a.transpose(2, 0, 1)[None]})[0][0, 0]
    m = (m - m.min()) / (m.max() - m.min() + 1e-6)
    return np.asarray(Image.fromarray((m * 255).astype("uint8")).resize(c.size, Image.LANCZOS)) / 255.0


q = np.array([caja(f) for f in fs])
t = np.arange(len(fs))
cx, cy = [np.polyval(np.polyfit(t, N.median_filter(q[:, j], 5), 3), t) for j in (0, 1)]
k, n = int(sys.argv[4]), int(sys.argv[5])
os.makedirs(O, exist_ok=True)
for i in range(k, len(fs), n):
    x, y = cx[i] + 42, cy[i] - 72
    c = Image.open(fs[i]).convert("RGB").crop((int(x - W), int(y - W), int(x + W), int(y + W))).resize((990, 990), Image.LANCZOS)
    m = ia(c)
    b = (450, 160, 890, 740)                                   # segunda y tercera pasada: el mono de cerca
    for b in ((450, 160, 890, 740), (400, 100, 960, 800)):
        s = np.zeros_like(m)
        s[b[1]:b[3], b[0]:b[2]] = ia(c.crop(b))
        m = np.maximum(m, s)
    m = np.clip((m - .35) / .4, 0, 1)
    l, z = N.label(m > .4)                                       # solo la pieza grande
    if z > 1:
        sz = N.sum(m > .4, l, range(1, z + 1))
        big = np.isin(l, [j + 1 for j in range(z) if sz[j] > .12 * sz.max()])
        m = m * N.binary_dilation(big, iterations=3)
    m = N.gaussian_filter(N.grey_erosion(m, size=3), 1.0)
    c.putalpha(Image.fromarray((m * 255).astype("uint8")))
    c.save("%s/%04d.png" % (O, i + 1))
