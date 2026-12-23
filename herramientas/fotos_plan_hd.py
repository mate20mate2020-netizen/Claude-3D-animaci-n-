# Una foto por plano (rápido) para revisar la puesta en escena antes del render largo.
# Uso (desde town-story-engine): python3 ../herramientas/fotos_plan.py <clip> <salida> [beats 0,3,5]
import glob
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path[:0] = ["bounce", "bounce/core", "bounce/moves", "bounce/camera", "bounce/tools"]
import run  # noqa
import anim  # noqa
import plan_story  # noqa
from PIL import Image, ImageDraw  # noqa

clip, out = os.path.abspath(sys.argv[1]), sys.argv[2]
FPS, SEGS, _, build = plan_story.load(clip)
ids = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else range(len(SEGS))
os.makedirs(out, exist_ok=True)


PICK = {}


def bake(i):
    d = build(i).bake(FPS)
    fr = d["frames"]
    cuts = [k for k, f in enumerate(fr) if k == 0 or f["cut"] != fr[k - 1]["cut"]] + [len(fr)]
    PICK[i] = ",".join(str(int(a + (b - a) * 0.7) + 1) for a, b in zip(cuts, cuts[1:]) if b - a > 2)
    o = "%s/%02d" % (out, i)
    os.makedirs(o, exist_ok=True)
    for f in glob.glob(o + "/f/*.png"):
        os.remove(f)
    anim.save(d, o + "/bake.json")


def shoot(i):
    o = os.path.abspath("%s/%02d" % (out, i))
    r = subprocess.run([run.blender_exe(), "-b", "--python", "bounce/render/blender_render.py", "--", o + "/bake.json", o + "/f",
                        "--res", "540x960", "--samples", "16", "--blur", "0", "--dof", "0", "--quality", "preview"], capture_output=True, text=True,
                       env=dict(os.environ, FRAME_LIST=PICK[i], NO_HOLES="1"))
    if "RENDERED" not in r.stdout:
        print("FAILED", i, r.stdout[-600:], r.stderr[-300:])


for i in ids:
    bake(i)
with ThreadPoolExecutor(4) as ex:
    list(ex.map(shoot, ids))
pics = [(i, p) for i in ids for p in sorted(glob.glob("%s/%02d/f/*.png" % (out, i)))]
N = 24
for s in range(0, len(pics), N):
    W = Image.new("RGB", (8 * 200, 3 * 356))
    dr = ImageDraw.Draw(W)
    for k, (i, p) in enumerate(pics[s:s + N]):
        x, y = k % 8 * 200, k // 8 * 356
        W.paste(Image.open(p).convert("RGB").resize((198, 352)), (x, y))
        dr.rectangle((x, y, x + 30, y + 14), fill="black")
        dr.text((x + 3, y + 1), str(i), fill="yellow")
    W.save("%s/hoja%d.jpg" % (out, s // N))
print(len(pics), "fotos")
