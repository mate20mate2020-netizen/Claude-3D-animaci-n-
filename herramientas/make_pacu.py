"""Arma a Pacu (avatar del usuario) sin Roblox instalado.

Copia la geometría R6 de un personaje existente, pinta su textura del cuerpo (todo blanco, con bóxer
blanco de corazones rojos), sin pelo ni sombrero.  Uso (desde town-story-engine/):  python3 ../herramientas/make_pacu.py
"""
import json
import math
import os
import shutil

import numpy as np
from PIL import Image

ROOT = os.getcwd()
SRC = os.path.join(ROOT, "assets", "avatars_classic", "red")
OUT = os.path.join(ROOT, "assets", "avatars_classic", "pacu")

WHITE = np.array([0.95, 0.95, 0.96])
BAND = np.array([0.88, 0.88, 0.90])
BAND_LINE = np.array([0.78, 0.78, 0.81])
RED = np.array([0.78, 0.10, 0.14])


def heart(h, y, size=0.36):
    """True si (h, y) cae dentro de un corazón de una grilla escalonada."""
    row = math.floor(y / size)
    h = h + (size / 2 if row % 2 else 0)
    u = (h / size - math.floor(h / size) - 0.5) * 3.4
    v = (y / size - row - 0.5) * 3.4 + 0.15
    return (u * u + v * v - 1) ** 3 - u * u * v ** 3 < 0


def colour(part, y, x, z):
    h = x + z                                  # coordenada horizontal que sigue alrededor del bloque
    if part == "Torso":
        if -0.80 < y < -0.62:                  # elástico del bóxer
            return BAND_LINE if int((h + 3) * 30) % 3 == 0 or abs(y + 0.71) > 0.075 else BAND
        if y <= -0.80:
            return RED if heart(h, y + 0.2) else WHITE
        return WHITE
    if part in ("Left Arm", "Right Arm"):
        return WHITE
    if y > 0.15:                               # bóxer en la parte de arriba de las piernas
        return RED if heart(h + (0.4 if part == "Left Leg" else 0), y) else WHITE
    return WHITE


def paint_body(av):
    W, H = 2048, 1024
    img = np.zeros((H, W, 3))
    filled = np.zeros((H, W), bool)
    for pname, p in av["parts"].items():
        if p["texture"] != "body.png":
            continue
        V, UV = np.array(p["verts"]), np.array(p["uvs"])
        for f in p["faces"]:
            pts = UV[f] * [W, H]
            x0, y0 = np.floor(pts.min(0)).astype(int) - 1
            x1, y1 = np.ceil(pts.max(0)).astype(int) + 1
            xs, ys = np.meshgrid(np.arange(max(x0, 0), min(x1, W)), np.arange(max(y0, 0), min(y1, H)))
            P = np.stack([xs.ravel() + 0.5, ys.ravel() + 0.5], 1)
            a, b, c = pts
            m = np.array([b - a, c - a]).T
            if abs(np.linalg.det(m)) < 1e-9:
                continue
            l = np.linalg.solve(m, (P - a).T).T
            w = np.stack([1 - l[:, 0] - l[:, 1], l[:, 0], l[:, 1]], 1)
            ok = (w > -0.02).all(1)
            pos = w[ok] @ V[f]
            for (px, py), (vx, vy, vz) in zip(P[ok].astype(int), pos):
                img[py, px] = colour(pname, vy, vx, vz)
                filled[py, px] = True
    # rellenar bordes para que no aparezcan costuras negras
    for _ in range(8):
        acc = np.zeros_like(img); cnt = np.zeros(filled.shape)
        for d in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            sh = np.roll(filled, d, (0, 1))
            acc += np.roll(img, d, (0, 1)) * sh[:, :, None]; cnt += sh
        new = (~filled) & (cnt > 0)
        img[new] = acc[new] / cnt[new][:, None]
        filled |= new
    Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).convert("RGBA").save(
        os.path.join(OUT, "body.png"))


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    av = json.load(open(os.path.join(SRC, "avatar.json")))
    av["name"] = "pacu"
    av["parts"]["Head"]["color"] = list(WHITE)
    paint_body(av)
    shutil.copy(os.path.join(SRC, "face.png"), os.path.join(OUT, "face.png"))
    av["accessories"] = []
    json.dump(av, open(os.path.join(OUT, "avatar.json"), "w"))
    spec = dict(name="pacu", role="protagonista (avatar del usuario)", height=1.0,
                body_colors={p: "#F2F3F3" for p in ("head", "torso", "left_arm", "right_arm", "left_leg", "right_leg")},
                face="assets/generated/faces_classic/neutral.png", accessories=[], shirt=None, pants=None,
                note="hecho a mano con herramientas/make_pacu.py (no hace falta Roblox)")
    json.dump(spec, open(os.path.join(ROOT, "avatars_classic", "pacu.json"), "w"), indent=2)
    print("pacu listo ->", OUT, )


if __name__ == "__main__":
    main()
