# Sube el contraste de escenas ya dibujadas que quedaron lavadas. Uso: python3 contraste_escena.py <origen segs> <destino segs> <escena>...
import glob
import os
import sys

import numpy as np
from PIL import Image

org, dst = sys.argv[1:3]
for i in sys.argv[3:]:
    for f in glob.glob("%s/%s/frames/*.png" % (org, i)):
        im = Image.open(f).convert("RGB")
        a = np.asarray(im).astype(np.float32) / 255
        a = a * np.array([1.0, 1.0, 0.93], np.float32)            # quita un poco del violeta
        g = a.mean(axis=2, keepdims=True)
        n = np.clip((g - 0.05) / 0.62, 0, 1)
        n = n * 0.6 + (n * n * (3 - 2 * n)) * 0.4                 # curva solo en la luz: el color no cambia
        a = np.clip(n + (a - g) * np.minimum(n / np.maximum(g, 0.02), 1.25), 0, 1)
        Image.fromarray((a * 255).astype(np.uint8)).save("%s/%s/frames/%s" % (dst, i, os.path.basename(f)))
