"""Arma a los dos futbolistas inventados del especial de Año Nuevo: "el Siete" y "el Diez" (sin caras, nombres ni escudos reales).
El pelo son los props "pelo_siete" / "pelo_diez" en "Head".  Uso (desde town-story-engine/): python3 ../herramientas/make_futbolistas.py"""
import json
import os
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import make_pacu as M

Z = 400
hexa = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
EQ = dict(siete=dict(n="7", a="#c1121f", b="#c1121f", num="#ffd23f", borde="#7a0b14", short="#0b7a3b", media="#c1121f", piel="#e8b88f", bot="#111111", rol="futbolista inventado: el Siete, el que salta"),
          diez=dict(n="10", a="#74c0fc", b="#ffffff", num="#1b1b3a", borde="#ffffff", short="#1b1b3a", media="#ffffff", piel="#f3cfae", bot="#ffb703", rol="futbolista inventado: el Diez, el de la pelota pegada al pie"))


def hacer(name, e):
    M.OUT = os.path.join(M.ROOT, "assets", "avatars_classic", name)
    im = Image.new("RGB", (2 * Z, 2 * Z), e["a"])
    d = ImageDraw.Draw(im)
    if e["a"] != e["b"]:
        for i in range(1, 7, 2):                                   # rayas verticales
            d.rectangle((i * 2 * Z / 7, 0, (i + 1) * 2 * Z / 7, 2 * Z), fill=e["b"])
    d.polygon(((270, 0), (530, 0), (400, 130)), fill=e["piel"])     # cuello en V
    d.line(((262, 0), (400, 140), (538, 0)), fill=e["num"], width=22)
    d.text((400, 440), e["n"], font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 430), fill=e["num"], anchor="mm", stroke_width=22, stroke_fill=e["borde"])
    P = np.asarray(im) / 255.0
    piel, short, media, bot, A, B = (hexa(e[c]) for c in ("piel", "short", "media", "bot", "a", "b"))

    def colour(part, y, x, z):
        if part == "Torso":
            if y < -0.86:
                return short
            if abs(z) > 0.43:                                      # frente y espalda con número
                u = (1 - x) if z < 0 else (1 + x)
                return P[int(np.clip((1 - y) * Z, 0, 2 * Z - 1)), int(np.clip(u * Z, 0, 2 * Z - 1))]
            return A
        if part.endswith("Arm"):
            return A if y > 0.12 else hexa(e["num"]) if y > 0.0 else piel
        return short if y > 0.05 else piel if y > -0.25 else bot if y < -0.78 else hexa(e["num"]) if y > -0.34 else media

    if os.path.exists(M.OUT):
        shutil.rmtree(M.OUT)
    os.makedirs(M.OUT)
    av = json.load(open(os.path.join(M.SRC, "avatar.json")))
    av.update(name=name, accessories=[])
    av["parts"]["Head"]["color"] = list(piel)
    M.colour = colour
    M.paint_body(av)
    shutil.copy(os.path.join(M.SRC, "face.png"), M.OUT)
    json.dump(av, open(os.path.join(M.OUT, "avatar.json"), "w"))
    sp = json.load(open(os.path.join(M.ROOT, "avatars_classic", "pacu.json")))
    sp.update(name=name, role=e["rol"], note="hecho con herramientas/make_futbolistas.py")
    json.dump(sp, open(os.path.join(M.ROOT, "avatars_classic", name + ".json"), "w"), indent=2)
    print(name, "listo")


if __name__ == "__main__":
    for n, e in EQ.items():
        hacer(n, e)
