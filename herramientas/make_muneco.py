# Prepara el muñeco de nieve ("Snowman Monster" de Batuhan13, CC BY 4.0) para el motor: calcula a mano la piel del
# glTF (Blender deforma mal sus brazos) y guarda poses y ciclos en assets/creatures/muneco.npz.
# Uso (desde town-story-engine): python3 ../herramientas/make_muneco.py
import json
import struct

import numpy as np

F = "assets/creatures/muneco.glb"
b = open(F, "rb").read()
n = struct.unpack("<I", b[12:16])[0]
J = json.loads(b[20:20 + n])
BIN = b[20 + n + 8:]
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def acc(i):
    a = J["accessors"][i]
    v = J["bufferViews"][a["bufferView"]]
    t, c = np.dtype(CT[a["componentType"]]), NC[a["type"]]
    o, st = v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride", 0) or t.itemsize * c
    raw = np.frombuffer(BIN, np.uint8, count=st * (a["count"] - 1) + t.itemsize * c, offset=o)
    ix = np.arange(a["count"])[:, None] * st + np.arange(t.itemsize * c)
    return raw[ix].copy().view(t).reshape(a["count"], c)


def trs(t, q, s):
    x, y, z, w = np.array(q) / np.linalg.norm(q)
    M = np.eye(4)
    M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                          [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                          [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(s)
    M[:3, 3] = t
    return M


N = J["nodes"]
par = {c: i for i, x in enumerate(N) for c in x.get("children", [])}


def world(anim, t):
    L = [dict(t=x.get("translation", [0, 0, 0]), r=x.get("rotation", [0, 0, 0, 1]), s=x.get("scale", [1, 1, 1]), m=x.get("matrix")) for x in N]
    A = next(a for a in J["animations"] if a["name"] == anim)
    for ch in A["channels"]:
        sa = A["samplers"][ch["sampler"]]
        ti, v = acc(sa["input"])[:, 0], acc(sa["output"]).astype(float)
        k = int(np.clip(np.searchsorted(ti, t) - 1, 0, max(0, len(ti) - 2)))
        k2 = min(k + 1, len(ti) - 1)
        u = 0 if k2 == k else np.clip((t - ti[k]) / (ti[k2] - ti[k]), 0, 1)
        p, q = v[k], v[k2]
        if ch["target"]["path"] == "rotation" and p @ q < 0:
            q = -q
        d = L[ch["target"]["node"]]
        d[{"translation": "t", "rotation": "r", "scale": "s"}[ch["target"]["path"]]] = p * (1 - u) + q * u
        d["m"] = None
    G = {}

    def g(i):
        if i not in G:
            m = np.array(L[i]["m"]).reshape(4, 4).T if L[i]["m"] else trs(L[i]["t"], L[i]["r"], L[i]["s"])
            G[i] = g(par[i]) @ m if i in par else m
        return G[i]
    return [g(i) for i in range(len(N))]


node = next(x for x in N if "mesh" in x and "skin" in x and "Snowman" in J["meshes"][x["mesh"]]["name"])
sk = J["skins"][node["skin"]]
ib = acc(sk["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
at = J["meshes"][node["mesh"]]["primitives"][0]["attributes"]
V, jo, w = acc(at["POSITION"]).astype(float), acc(at["JOINTS_0"]), acc(at["WEIGHTS_0"]).astype(float)
w /= w.sum(1, keepdims=True)


def skin(anim, t):
    G = world(anim, t)
    JM = np.array([G[j] @ ib[k] for k, j in enumerate(sk["joints"])])
    M = np.einsum("vk,vkij->vij", w, JM[jo])
    return np.einsum("vij,vj->vi", M, np.c_[V, np.ones(len(V))])[:, :3]


names = [N[j].get("name", "") for j in sk["joints"]]
T = skin("TPose", 0)
arm = np.full(len(names), -1)
fore = np.zeros(len(names), bool)
for i, nm in enumerate(names):
    if any(s in nm for s in ("spine", "root", "hat", "neck", "head", "shoulder")) or "traj" in nm:
        continue
    row = 1 if "dupli_001" in nm else 2 if "dupli_002" in nm else 0
    side = 0 if ".l" in nm else 1 if ".r" in nm else None
    if side is None:
        continue
    arm[i] = row * 2 + side
    fore[i] = not nm.startswith(("arm", "c_arm"))
WA = np.zeros((6, len(V)))
WF = np.zeros((6, len(V)))
for a in range(6):
    WA[a] = (w * ((arm[jo] == a) & ~fore[jo])).sum(1)
    WF[a] = (w * ((arm[jo] == a) & fore[jo])).sum(1)
hatj = np.array(["hat" in nm for nm in names])
headj = np.array(["spine_03" in nm for nm in names])
HAT = (w * hatj[jo]).sum(1) > 0.5
HEAD = (w * headj[jo]).sum(1) > 0.6
L = 0.76                                                  # ramas más cortas: no atraviesan a los personajes
SHY = (1.0, 0.665, 0.32)


def rot(a, c):
    a, c = np.array(a, float) / np.linalg.norm(a), np.array(c, float) / np.linalg.norm(c)
    v, d = np.cross(a, c), a @ c
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + d + 1e-9)


def pose(rows):
    """rows: per arm row (top, mid, low) ((upper dir), (fore dir)) or a pair (left, right); dirs = (out, up, forward)."""
    P = T.copy()
    for r, rr in enumerate(rows):
        pair = rr if isinstance(rr[0][0], tuple) else (rr, rr)
        for s in (0, 1):
            up, fo = pair[s]
            sg = 1 if s == 0 else -1
            a = r * 2 + s
            sh, el = np.array([sg * 0.33, SHY[r], 0.06]), np.array([sg * 0.88, SHY[r], 0.0])
            R1 = rot((sg, 0, 0), (sg * up[0], up[1], up[2]))
            R2 = rot((sg, 0, 0), (sg * fo[0], fo[1], fo[2]))
            e2 = R1 @ ((el - sh) * L) + sh
            P += WA[a][:, None] * ((T - sh) * L @ R1.T + sh - T) + WF[a][:, None] * ((T - el) * L @ R2.T + e2 - T)
    return P


def sway(P, k):                                          # a small lean and squash so nothing is ever frozen
    y = P[:, 1:2] / 2.4
    return P * [1, 1 + 0.012 * k, 1] + y ** 2 * np.array([[0.05 * k, 0, 0.03 * k]])


low = ((0.8, -0.35, 0.3), (0.35, -0.75, 0.5))
P = {
    "quieto": [((0.9, 0.1, 0.1), (0.75, 0.65, 0.2)), ((0.85, -0.3, 0.2), (0.6, 0.2, 0.7)), low],
    "garra": [((0.6, 0.55, 0.6), (0.15, 0.25, 0.95)), ((0.75, 0.0, 0.6), (0.1, 0.0, 1.0)), low],
    "papel": [(((0.8, -0.5, 0.3), (0.2, -0.6, 0.8)), ((0.75, 0.25, 0.55), (-0.15, 0.55, 0.8))), ((0.8, -0.5, 0.3), (-0.3, -0.2, 0.9)), low],
    "abrazo": [((0.65, -0.1, 0.75), (-0.75, 0.0, 0.65)), ((0.7, -0.1, 0.7), (-0.75, 0.0, 0.65)), low],
    "fiesta": [((0.6, 0.75, 0.2), (0.25, 0.95, 0.2)), ((0.85, 0.2, 0.4), (0.3, 0.75, 0.6)), low],
    "mesa": [((0.75, -0.35, 0.5), (0.05, 0.1, 1.0)), ((0.8, -0.5, 0.3), (-0.2, 0.1, 0.95)), low],
}
out = {"walk": np.array([skin("Walk", 0.76 * k / 8) for k in range(8)]), "idle": np.array([skin("Idle", 1.56 * k / 10) for k in range(10)])}
for k, rows in P.items():
    base = pose(rows)
    out[k] = np.array([sway(base, -1), sway(base, 1)])


def melt(Q, u):
    q = Q.copy()
    y = np.clip(q[:, 1], 0, None)
    q[:, 1] = q[:, 1] * (1 - 0.52 * u)
    f = 1 + u * 0.75 * np.exp(-y / 0.55)
    q[:, 0] *= f
    q[:, 2] *= f
    q[:, 2] += 0.22 * u * (y / 2.0) ** 2
    q[:, 0] += 0.16 * u * np.sin(y * 3.1) * y
    q[:, 1] = np.maximum(q[:, 1], 0.0)
    return q


out["derrite"] = np.array([melt(sway(pose(P["quieto"]), 0), u) for u in (0, 0.33, 0.66, 1.0)])
np.savez_compressed("assets/creatures/muneco.npz", hat=HAT, head=HEAD, **{k: v.astype(np.float32) for k, v in out.items()})
h = T[HEAD]
print(len(V), "vertices; cabeza", h.min(0).round(2), h.max(0).round(2), "sombrero", T[HAT].min(0).round(2), T[HAT].max(0).round(2), {k: v.shape for k, v in out.items()})
for y in np.arange(0, 2.0, 0.2):
    q = T[(np.abs(T[:, 1] - y) < 0.05) & (WA.sum(0) + WF.sum(0) < 0.05)]
    if len(q):
        print("y %.1f x %.2f..%.2f z %.2f..%.2f" % (y, q[:, 0].min(), q[:, 0].max(), q[:, 2].min(), q[:, 2].max()))
