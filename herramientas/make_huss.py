"""Arma a Huss (el del "¡HUSS HUSS HUSS!") reusando make_pacu.py: buzo azul con letras y estrellitas, piel clara.
El gorro es el prop "gorro_huss" y la pelota "basketball".  Uso (desde town-story-engine/): python3 ../herramientas/make_huss.py"""
import json
import os
import random
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import make_pacu as M

M.OUT = os.path.join(M.ROOT, "assets", "avatars_classic", "huss")
BLUE, DARK, YEL = np.array([0.13, 0.27, 0.80]), np.array([0.09, 0.19, 0.62]), np.array([0.98, 0.80, 0.20])
SKIN = np.array([0.96, 0.78, 0.60])
Z = 400                                                   # píxeles por stud del dibujo del pecho (2 x 2 studs)
im = Image.new("RGB", (2 * Z, 2 * Z), tuple(int(c * 255) for c in BLUE))
d = ImageDraw.Draw(im)
yel = tuple(int(c * 255) for c in YEL)
font = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", s)
rnd = random.Random(4)
for _ in range(34):                                       # estrellitas de colores
    x, y = rnd.randint(20, 780), rnd.randint(30, 780)
    d.regular_polygon((x, y, rnd.randint(6, 11)), 4, rotation=rnd.randint(0, 90), fill=rnd.choice(["#facc15", "#f9a8d4", "#ffffff"]))
d.rounded_rectangle((190, 545, 610, 760), 40, fill=tuple(int(c * 255) for c in DARK))      # bolsillo
for x in (300, 500):                                      # cordones
    d.line((x, 0, x, 190), fill=yel, width=24); d.ellipse((x - 20, 180, x + 20, 225), fill=yel)
d.text((400, 340), "in this town!", font=font(94), fill=yel, anchor="mm")
d.text((400, 440), "beyond the rules", font=font(42), fill=yel, anchor="mm")
CHEST = np.asarray(im) / 255.0


def colour(part, y, x, z):
    if part == "Torso":
        if z < -0.43:                                     # el frente mira a -z; la derecha de quien mira es -x
            return CHEST[int(np.clip((1 - y) * Z, 0, 2 * Z - 1)), int(np.clip((1 - x) * Z, 0, 2 * Z - 1))]
        return BLUE
    if part.endswith("Arm"):
        return SKIN if y < -0.55 else DARK if y < -0.42 else BLUE
    return np.array([0.95, 0.95, 0.96]) if y < -0.8 else BLUE


if __name__ == "__main__":
    if os.path.exists(M.OUT):
        shutil.rmtree(M.OUT)
    os.makedirs(M.OUT)
    av = json.load(open(os.path.join(M.SRC, "avatar.json")))
    av.update(name="huss", accessories=[])
    av["parts"]["Head"]["color"] = list(SKIN)
    M.colour = colour
    M.paint_body(av)
    shutil.copy(os.path.join(M.SRC, "face.png"), M.OUT)
    json.dump(av, open(os.path.join(M.OUT, "avatar.json"), "w"))
    sp = json.load(open(os.path.join(M.ROOT, "avatars_classic", "pacu.json")))
    sp.update(name="huss", role="meme: Huss, el de la pelota", note="hecho con herramientas/make_huss.py")
    json.dump(sp, open(os.path.join(M.ROOT, "avatars_classic", "huss.json"), "w"), indent=2)
    print("huss listo")
