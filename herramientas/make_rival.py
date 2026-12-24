"""El rival rojo liso de las peleas. Uso (desde town-story-engine/): python3 ../herramientas/make_rival.py"""
import json, os, shutil
import numpy as np
import make_pacu as M
M.OUT = os.path.join(M.ROOT, "assets", "avatars_classic", "rival")
shutil.rmtree(M.OUT, ignore_errors=True); os.makedirs(M.OUT)
ROJO = np.array([0.80, 0.07, 0.13])
av = json.load(open(os.path.join(M.SRC, "avatar.json"))); av.update(name="rival", accessories=[])
av["parts"]["Head"]["color"] = list(ROJO)
M.colour = lambda part, y, x, z: ROJO
M.paint_body(av); shutil.copy(os.path.join(M.SRC, "face.png"), M.OUT)
json.dump(av, open(os.path.join(M.OUT, "avatar.json"), "w"))
sp = json.load(open(os.path.join(M.ROOT, "avatars_classic", "pacu.json"))); sp.update(name="rival", role="rival rojo de las peleas", note="hecho con herramientas/make_rival.py")
json.dump(sp, open(os.path.join(M.ROOT, "avatars_classic", "rival.json"), "w"), indent=2)
print("rival listo")
