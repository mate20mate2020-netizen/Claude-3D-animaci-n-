# Busca ramas del muñeco de nieve atravesando a los personajes (escena por escena, en el plan).
# Uso (desde town-story-engine): python3 ../herramientas/choques_muneco.py <clip>
import json, math, os, sys
import numpy as np
sys.path[:0] = ["bounce", "bounce/core", "bounce/moves", "bounce/camera", "bounce/tools"]
import plan_story  # noqa
D = np.load("assets/creatures/muneco.npz")
K = 7.0 / 2.44
FPS, SEGS, _, build = plan_story.load(os.path.abspath(sys.argv[1]))
for i in range(len(SEGS)):
    S = build(i)
    T = [p for p in S.props if p.get("kind") == "turkey" and str(p.get("style", "")).startswith("muneco")]
    if not T:
        continue
    fr = S.bake(FPS)["frames"]
    hits = {}
    for f in range(0, len(fr), 6):
        t = f / FPS
        for p in T:
            vis = True
            for tv, on in p.get("vis", [[0.0, True]]):
                if t >= tv:
                    vis = on
            if not vis:
                continue
            ks = sorted(p.get("path") or [(0.0, p["pos"][0], p["pos"][1], p.get("yaw", 0.0), 0.0)])
            c = ks[0]
            for a, b in zip(ks, ks[1:]):
                if a[0] <= t <= b[0]:
                    u = (t - a[0]) / max(1e-6, b[0] - a[0])
                    c = [a[j] + (b[j] - a[j]) * u for j in range(5)]
                    break
                if t > b[0]:
                    c = b
            o = p["style"].split(":")[1:]
            q = D[next(x for x in o if x in D.files)][-1 if "derrite" in o else 0]
            q = q[~D["hat"]] * K * p.get("scale", 1.0)
            y = math.radians(c[3])
            X = np.c_[-q[:, 0] * math.cos(y) - q[:, 2] * math.sin(y) + c[1], -q[:, 0] * math.sin(y) + q[:, 2] * math.cos(y) + c[2], q[:, 1] + (c[4] if len(c) > 4 else 0)]
            for n, a in fr[f]["actors"].items():
                if not a.get("vis", True):
                    continue
                w = a["yaw"]
                dx, dy = X[:, 0] - a["loc"][0], X[:, 1] - a["loc"][1]
                lx, ly, lz = dx * math.cos(w) + dy * math.sin(w), -dx * math.sin(w) + dy * math.cos(w), X[:, 2] - a["loc"][2]
                k = int(((abs(lx) < 1.05) & (abs(ly) < 0.6) & (lz > 2 * (a["loc"][2] > 0.8)) & (lz < 4) | (abs(lx) < 0.65) & (abs(ly) < 0.65) & (lz >= 4) & (lz < 5.2)).sum())
                if k:
                    hits[n, p["style"]] = max(hits.get((n, p["style"]), 0), k)
    if hits:
        print(i, hits)
