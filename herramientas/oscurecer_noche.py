# Oscurece las escenas con la luz apagada (look "room_night") antes de unir el video: más oscuro, más azul,
# y las luces brillantes (la lucecita, las ventanas) siguen brillando.
# Uso: python3 oscurecer_noche.py <carpeta del clip>     (guarda los cuadros originales en segs/N/frames_orig)
import glob
import json
import os
import shutil
import sys

import numpy as np
from PIL import Image

clip = sys.argv[1]
beats = json.load(open(os.path.join(clip, "plan.json"), encoding="utf8"))["beats"]
for i, b in enumerate(beats):
    if b.get("look") != "room_night":
        continue
    d = os.path.join(clip, "segs", str(i))
    src, orig = os.path.join(d, "frames"), os.path.join(d, "frames_orig")
    if not os.path.isdir(orig):
        shutil.copytree(src, orig)
    for f in sorted(glob.glob(os.path.join(orig, "*.png"))):
        a = np.asarray(Image.open(f).convert("RGB")).astype(np.float32) / 255.0
        a = np.power(a, 1.55) * 0.74                       # darker mids, highlights keep their glow
        a *= np.array([0.80, 0.88, 1.08], np.float32)      # moonlight blue
        Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(src, os.path.basename(f)))
    print("seg", i, "oscurecido")
