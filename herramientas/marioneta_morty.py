"""Gucci Morty: limpia la foto (fondo blanco, agujeros del pelo) y la mueve como marioneta al ritmo (un golpe cada 0,7 s).
Uso: python -I marioneta_morty.py <recorte.png> <carpeta_salida>   -> 0001.png.. (24 fps) y zapas.png (solo zapatillas)"""
import math
import os
import sys

import cv2
import numpy as np

src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
im = cv2.resize(cv2.imread(src), None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
H, W = im.shape[:2]
P = lambda u, v: (int(114.6 + .9237 * u), int(45.9 + .9237 * v))            # coordenadas de la cara -> imagen
R = lambda r: int(.9237 * r)
SKIN, HAIR, LINE = (178, 211, 251), (26, 30, 50), (22, 26, 34)
cv2.setNumThreads(1)
AA = cv2.LINE_AA
poly = lambda pts, c: cv2.fillPoly(im, [np.array([P(*p) for p in pts], np.int32)], c, AA)
# fondo: blanco conectado con el borde
bg = (im.min(2) > 222).astype(np.uint8)
bg = cv2.copyMakeBorder(bg, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=1)
cv2.floodFill(bg, None, (0, 0), 2)
a = (bg[1:-1, 1:-1] != 2).astype(np.uint8)
n, l, st, _ = cv2.connectedComponentsWithStats(a)
a = (l == 1 + st[1:, 4].argmax()).astype(np.uint8)
a = cv2.GaussianBlur(cv2.erode(a, np.ones((5, 5), np.uint8)) * 255, (0, 0), 1.6)
# pelo y frente
poly([(236, 143), (596, 142), (640, 207), (740, 210), (748, 228), (655, 238), (600, 212), (515, 200), (430, 212), (330, 225), (213, 202), (192, 200)], SKIN)
poly([(238, 141), (592, 141), (636, 207), (738, 208), (700, 160), (640, 120), (560, 92), (440, 76), (330, 95)], HAIR)
# cabeza y cuerpo por separado
m = np.zeros((H, W), np.uint8)
cv2.ellipse(m, P(454, 413), (R(363), R(355)), 0, 0, 360, 255, -1, AA)
cv2.ellipse(m, P(795, 540), (R(52), R(80)), 0, 0, 360, 255, -1, AA)
ha = np.minimum(a, m)
body, ba = im.copy(), a.copy()
ba[m > 0] = 0
ba[:P(0, 742)[1]] = 0                                                       # restos del borde de la cabeza
neck = np.zeros((H, W), np.uint8)
cv2.fillPoly(neck, [np.array([P(*p) for p in [(235, 800), (290, 715), (345, 660), (560, 660), (640, 715), (725, 800)]], np.int32)], 255, AA)
body[neck > 0] = (6, 6, 6)
ba = np.maximum(ba, neck)
MX, MT = 170, 60                                                            # margen para inclinarse
pad = lambda x: cv2.copyMakeBorder(x, MT, 0, MX, MX, cv2.BORDER_CONSTANT, value=0)
body, ba, head0, ha = pad(body), pad(ba), im, pad(ha)
HH, WW = ba.shape
HIP, ANK = MT + 1610, MT + 2640
yy, xx = np.mgrid[0:HH, 0:WW].astype(np.float32)
EYES = [((213, 332), 106, (185, 300)), ((515, 338), 123, (480, 312))]


def head(gx, gy, lid):
    h = im.copy()
    for (cx, cy), r, (px, py) in EYES:
        e = h.copy()
        cv2.circle(e, P(cx, cy), R(r), (253, 253, 253), -1, AA)
        cv2.circle(e, P(px + gx, py + gy), R(16), (12, 12, 12), -1, AA)
        y = int(265 + lid * 205)
        cv2.rectangle(e, P(cx - 140, cy - 140), P(cx + 140, y), SKIN, -1)
        cv2.line(e, P(cx - 140, y), P(cx + 140, y), LINE, 9, AA)
        k = np.zeros((H, W), np.uint8)
        cv2.circle(k, P(cx, cy), R(r), 255, -1, AA)
        k = cv2.GaussianBlur(k, (0, 0), 1)[:, :, None] / 255.
        h = (h * (1 - k) + e * k).astype(np.uint8)
    return pad(h)


def comp(bc, bam, hc, ham):
    f = ham[:, :, None] / 255.
    b = bam[:, :, None] / 255.
    al = f + b * (1 - f)
    c = (hc * f + bc * b * (1 - f)) / np.maximum(al, 1e-3)
    o = np.dstack([c, al * 255]).clip(0, 255).astype(np.uint8)
    return cv2.resize(o, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)


T0, BEAT = .08, .70                                                         # el audio del clip empieza en 0,90 s de la canción
for i in range(int(os.environ.get("K", 0)), 120, int(os.environ.get("DE", 1))):
    t = i / 24
    ph = (t - T0) / BEAT
    d = 62 * (.5 + .5 * math.cos(2 * math.pi * ph)) ** 1.5                  # baja en cada golpe
    s = math.sin(math.pi * (ph + .5))                                       # se balancea a un lado y al otro
    sy = np.where(yy < HIP + d, yy - d, np.where(yy < ANK, HIP + (yy - HIP - d) * (ANK - HIP) / (ANK - HIP - d), yy)).astype(np.float32)
    up = np.clip((ANK - sy) / (ANK - 700), 0, 1.2)
    kn = np.exp(-((sy - (HIP + ANK) / 2) / 260) ** 2) * d * .55             # rodillas apenas hacia afuera
    cxl = MX + 114 + 395
    sx = (xx - s * 46 * up ** 1.3 - np.where(xx > cxl, kn, -kn) * np.clip(abs(xx - cxl) / 60, 0, 1)).astype(np.float32)
    bc = cv2.remap(body, sx, sy, cv2.INTER_LINEAR)
    bam = cv2.remap(ba, sx, sy, cv2.INTER_LINEAR)
    lid = {62: .5, 63: 1, 64: 1, 65: .5, 26: .5, 27: 1, 28: .5}.get(i, .12 * d / 62)
    g = np.clip((t - 1.35) / .12, 0, 1) - np.clip((t - 2.6) / .12, 0, 1)    # mira a cámara en el primer plano
    hc = head(28 * g, 34 * g, lid)
    px, py = MX + P(465, 740)[0], MT + P(465, 740)[1]
    M = cv2.getRotationMatrix2D((px, py), -7 * s, 1)
    M[0, 2] += s * 46 * ((ANK - py) / (ANK - 700)) ** 1.3
    M[1, 2] += d * 1.12
    cv2.imwrite("%s/%04d.png" % (out, i + 1), comp(bc, bam, cv2.warpAffine(hc, M, (WW, HH)), cv2.warpAffine(ha, M, (WW, HH))))
z = ba.copy()
z[:MT + 2625] = 0
cv2.imwrite(out + "_zapas.png", comp(body, z, body * 0, ha * 0))
print(WW, HH, round(WW / HH, 3))
