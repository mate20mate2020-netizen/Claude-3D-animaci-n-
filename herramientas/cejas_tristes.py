# Da vuelta la inclinación de las cejas en las caras tristes (parecían enojadas). Guarda el original en faces_orig/.
# Uso (desde town-story-engine): python3 ../herramientas/cejas_tristes.py
import os
import shutil

import numpy as np
from PIL import Image
from scipy import ndimage

D, O = "assets/generated/faces/", "assets/generated/faces_orig/"
os.makedirs(O, exist_ok=True)
for n in ("teary", "cry", "sad", "sob", "worried"):
    if not os.path.exists(O + n + ".png"):
        shutil.copy(D + n + ".png", O + n + ".png")
    a = np.array(Image.open(O + n + ".png").convert("RGBA"))
    l, k = ndimage.label(a[:, :, 3] > 8)
    bl = sorted(((s[0].start, i, s) for i, s in enumerate(ndimage.find_objects(l), 1) if s[1].stop - s[1].start > a.shape[1] * 0.1))[:2]
    for _, i, s in bl:                                           # las dos piezas anchas de más arriba = las cejas
        m = l[s] == i
        p = np.where(m[:, :, None], a[s], 0)[::-1].copy()
        a[s][m] = 0
        q = p[:, :, 3] > 0
        a[s][q] = p[q]
    Image.fromarray(a).save(D + n + ".png")
    print(n, a.shape, [(s[0].start, s[0].stop, s[1].start, s[1].stop) for _, _, s in bl])
