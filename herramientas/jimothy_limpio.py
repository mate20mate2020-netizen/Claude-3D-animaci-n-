"""Jimothy sentado sin borde blanco y sin pasto, y su version rodando. Uso: jimothy_limpio.py <foto.png> <assets/memes>"""
import sys, os, math, numpy as np
from PIL import Image
from scipy import ndimage as N
ent, D = sys.argv[1:3]
q = np.asarray(Image.open(ent).convert("RGBA"), np.float32); q = np.pad(q, ((12, 12), (12, 12), (0, 0)))
s = q[..., 3] > 128; col = q[..., :3].copy(); r, g, b = col[..., 0], col[..., 1], col[..., 2]
d = N.distance_transform_edt(s); H = s.shape[0]; yy = np.arange(H)[:, None] / H
lum = N.gaussian_filter(col.mean(2), 2); verde = N.gaussian_filter(g - .5 * (r + b), 3)
mala = s & (d < 60) & (yy > .45) & ((verde > 7) & (lum > 95) | (verde > 12))                            # pasto pegado al borde de abajo
s2 = s & ~N.binary_dilation(mala, iterations=2); s2 = N.distance_transform_edt(~(N.distance_transform_edt(s2) > 24)) < 24; l, c = N.label(s2)
s2 = N.binary_fill_holes(l == 1 + int(np.argmax(N.sum(s2, l, range(1, c + 1))))); s2 = N.gaussian_filter(s2.astype(np.float32), 5) > .5
s2 = N.binary_erosion(s2, iterations=4); dentro = N.binary_erosion(s2, iterations=9)
i = N.distance_transform_edt(~dentro, return_distances=False, return_indices=True); k = N.gaussian_filter(dentro.astype(np.float32), 3)[..., None]
L = col.mean(2, keepdims=True); rel = N.gaussian_filter(col[i[0], i[1]], (3, 3, 0)); det = L - N.gaussian_filter(L, (6, 6, 0))
col = col * k + (rel + .7 * det) * (1 - k); v = (col[..., 1] - .5 * (col[..., 0] + col[..., 2])).clip(0); col[..., 1] -= v
# pelitos: el borde ondula apenas, como pelo
rng = np.random.default_rng(1); borde = N.distance_transform_edt(s2) - N.distance_transform_edt(~s2); pelo = N.gaussian_filter(rng.normal(0, 1, s2.shape), 1.6) * 7
al = ((borde + pelo) / 3 + .5).clip(0, 1) * 255
o = Image.fromarray(np.dstack([col.clip(0, 255), al]).astype("uint8")); o = o.crop(o.getchannel("A").getbbox()); o.save(D + "/jimothy.png")
z = int(math.hypot(*o.size)) + 4; sq = Image.new("RGBA", (z, z)); sq.paste(o, ((z - o.width) // 2, (z - o.height) // 2))
os.makedirs(D + "/vid/jimothy_rueda", exist_ok=True)
pre = np.asarray(sq, np.float32); pre[..., :3] *= pre[..., 3:] / 255; pre = Image.fromarray(pre.astype("uint8"))
for i in range(24):
    t = np.asarray(pre.rotate(-15 * i, Image.BICUBIC).resize((720, 720), 1), np.float32).copy(); a = np.maximum(t[..., 3:], 1) / 255; t[..., :3] = (t[..., :3] / a).clip(0, 255)
    Image.fromarray(t.astype("uint8")).save(D + "/vid/jimothy_rueda/%04d.png" % (i + 1))
