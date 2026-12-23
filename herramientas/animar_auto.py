"""Auto de Chile: de la foto limpia y su mascara a 24 cuadros en ciclo (rueda que gira, carroceria que tiembla, foco que parpadea).
Uso: python -I animar_auto.py <limpia.png> <mascara.npy> <salida/>"""
import os
import sys

import cv2
import numpy as np

im = cv2.imread(sys.argv[1]).astype(np.float32)
m = np.clip((np.load(sys.argv[2]) - .45) / .3, 0, 1).astype(np.float32)
O = sys.argv[3]
os.makedirs(O, exist_ok=True)
H, W = m.shape


def poli(p, blur=1.2):
    z = np.zeros((H, W), np.float32)
    cv2.fillPoly(z, [np.array(p, np.int32)], 1.0, cv2.LINE_AA)
    return cv2.GaussianBlur(z, (0, 0), blur)


m = np.maximum(m, poli([(213, 252), (222, 248), (276, 250), (281, 256), (279, 292), (272, 295), (220, 291), (213, 284)]))       # espejo
m *= 1 - poli([(446, 690), (446, 800), (436, 838), (418, 872), (404, 890), (380, 905), (380, 940), (700, 940), (700, 566), (585, 566), (540, 552), (532, 530), (470, 622), (447, 640)])
m *= 1 - poli([(0, 0), (209, 0), (209, 330), (120, 380), (0, 480)])
# vidrios oscuros con un reflejo
v = np.maximum(poli([(398, 94), (425, 92), (438, 110), (441, 200), (436, 288), (318, 286), (340, 220), (368, 140)]),
               poli([(478, 102), (560, 94), (586, 130), (602, 205), (600, 248), (580, 268), (478, 262)]))
v2 = np.maximum(poli([(385, 125), (396, 108), (352, 262), (340, 268)], 2), poli([(520, 104), (534, 102), (512, 256), (494, 256)], 2)) * .35
im = im * (1 - v[..., None]) + np.array((44, 36, 30), np.float32) * v[..., None]
im = im * (1 - v2[..., None]) + np.array((150, 140, 120), np.float32) * v2[..., None]
# llanta delantera: disco visto de costado (elipse); se completa con su mitad izquierda y se gira
cx, cy, rx, ry = 424.0, 735.0, 26.0, 88.0
n = 201
u = np.linspace(-1, 1, n, dtype=np.float32)
X, Y = np.meshgrid(u, u)
disco = cv2.remap(im, cx - np.abs(X) * rx, cy + Y * ry, cv2.INTER_LINEAR)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
ru, rv = (xx - cx) / rx, (yy - cy) / ry
rr = np.sqrt(ru ** 2 + rv ** 2)
aro = np.clip((1 - rr) / .08, 0, 1)[..., None]
luz = np.exp(-(((xx - 185) / 95) ** 2 + ((yy - 572) / 75) ** 2))[..., None]
T = 24
for i in range(T):
    a = 2 * np.pi * i / T
    g = cv2.remap(disco, (((np.cos(a) * ru - np.sin(a) * rv) + 1) * (n - 1) / 2).astype(np.float32), (((np.sin(a) * ru + np.cos(a) * rv) + 1) * (n - 1) / 2).astype(np.float32),
                  cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    f = im * (1 - aro) + g * aro
    f = np.clip(f + luz * (.5 + .5 * np.sin(3 * a)) * np.array((25, 60, 75)), 0, 255)
    k = np.clip((840 - yy) / 420, 0, 1)                         # abajo (ruedas) quieto, arriba se mueve
    dy = (7 * np.sin(4 * a) + 3 * np.sin(6 * a + 1)) * k
    dx = 6 * np.sin(2 * a) * np.clip((840 - yy) / 800, 0, 1)
    q = np.dstack([f, m * 255])
    q = cv2.copyMakeBorder(q, 14, 0, 14, 14, cv2.BORDER_REPLICATE)
    q[:14, :, 3] = 0
    y2, x2 = np.mgrid[0:H + 14, 0:W + 28].astype(np.float32)
    q = cv2.remap(q, x2 + np.pad(dx, ((14, 0), (14, 14)), "edge").astype(np.float32), y2 + np.pad(dy, ((14, 0), (14, 14)), "edge").astype(np.float32), cv2.INTER_LINEAR)
    cv2.imwrite("%s/%04d.png" % (O, i + 1), q[34:912, 24:670].astype("uint8"))
print("tamano", 670 - 24, 912 - 34)
