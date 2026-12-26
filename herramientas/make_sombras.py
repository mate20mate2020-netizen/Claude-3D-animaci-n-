# Crea las "sombras": copias negras de personajes (avatar <nombre>_sombra) y caras con trazos blancos.
# Uso (desde town-story-engine): python3 ../herramientas/make_sombras.py pacu remy kai mia gary
import glob
import json
import os
import shutil
import sys

import numpy as np
from PIL import Image

BASE, FACES = "assets/avatars_classic", "assets/generated/faces"
DARK = (0.10, 0.075, 0.17)                                     # violet-black, still reads as 3D


def flip_face(src, dst):                                       # grey lines -> white; colours (tears, mouth) stay
    a = np.asarray(Image.open(src).convert("RGBA")).astype(np.float32) / 255
    rgb, al = a[..., :3], a[..., 3:]
    sat = rgb.max(-1, keepdims=True) - rgb.min(-1, keepdims=True)
    k = np.clip((sat - 0.12) / 0.2, 0, 1)
    out = np.concatenate([(1 - rgb.mean(-1, keepdims=True)).repeat(3, -1) * (1 - k) + rgb * k, al], -1)
    Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)).save(dst)


os.makedirs(FACES + "_sombra", exist_ok=True)
for f in glob.glob(FACES + "/*.png"):
    flip_face(f, FACES + "_sombra/" + os.path.basename(f))
for n in sys.argv[1:]:
    src, dst = "%s/%s" % (BASE, n), "%s/%s_sombra" % (BASE, n)
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    d = json.load(open(dst + "/avatar.json"))
    d["name"] = n + "_sombra"
    for p in d["parts"].values():
        if p.get("color"):
            p["color"] = list(DARK)
    json.dump(d, open(dst + "/avatar.json", "w"))
    c = tuple(int(v * 255) for v in DARK)
    for f in glob.glob(dst + "/*.png"):
        b = os.path.basename(f)
        if b == "face.png":
            flip_face(f, f)
        else:                                                   # clothes / hair: flat dark, keep the cut-out alpha
            im = Image.open(f).convert("RGBA")
            flat = Image.new("RGBA", im.size, c + (255,))
            if not b.startswith(("body", "limb")):
                flat.putalpha(im.getchannel("A"))
            flat.save(f)
    print(dst)
