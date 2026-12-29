"""El hermanito de Pacu: el mismo cuerpo, con los corazones azules y remera amarilla (se usa como "hermanito_mini").
Uso (desde town-story-engine): python3 ../herramientas/make_hermanito.py"""
import json, os, shutil
import numpy as np
from PIL import Image
R = "assets/avatars_classic"; o = f"{R}/hermanito"; os.makedirs(o, exist_ok=True); shutil.copy(f"{R}/pacu/face.png", o)
a = np.array(Image.open(f"{R}/pacu/body.png").convert("RGBA")); r = a[..., 0].astype(int); s = r - a[..., 2]
m = s > 12; b = a.copy(); b[m, 0] = a[m, 1]; b[m, 2] = a[m, 0]; b[m, 1] = (a[m, 1] * .55 + r[m] * .45).astype(np.uint8); d = json.load(open(f"{R}/pacu/avatar.json")); d["name"] = "hermanito"; H, W = b.shape[:2]
for n, corte in (("Torso", -9), ("Left Arm", .05), ("Right Arm", .05)):          # pinta la remera sobre la textura: torso entero y mangas hasta medio brazo
    q = d["parts"][n]; vs, uv = np.array(q["verts"], float), np.array(q["uvs"], float)
    for f in q["faces"]:
        for i in range(1, len(f) - 1):
            T = [f[0], f[i], f[i + 1]]; P = uv[T] * (W, H); Y = vs[T, 1]; x0, y0 = np.floor(P.min(0)).astype(int) - 1; x1, y1 = np.ceil(P.max(0)).astype(int) + 2; x0, y0 = max(0, x0), max(0, y0); gx, gy = np.meshgrid(np.arange(x0, min(W, x1)) + .5, np.arange(y0, min(H, y1)) + .5)
            (ax, ay), (bx, by), (cx, cy) = P; D = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(D) < 1e-9: continue
            u = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / D; v = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / D; w = 1 - u - v; al = u * Y[0] + v * Y[1] + w * Y[2]; e = 2.5 / max(8, abs(D) ** .5)
            z = b[y0:y0 + gx.shape[0], x0:x0 + gx.shape[1]]; en = (u > -e) & (v > -e) & (w > -e) & (z[..., 0] > 150)
            z[en & (al > corte)] = (255, 201, 40, 255); z[en & (al > corte) & (al < corte + .12)] = (232, 150, 20, 255)
            if n == "Torso": z[en & (al < -.86)] = (232, 150, 20, 255)
Image.fromarray(b).save(f"{o}/body.png"); json.dump(d, open(f"{o}/avatar.json", "w")); print("hermanito listo", int(m.sum()), "puntos cambiados")
