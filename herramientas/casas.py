"""Pedidos de casas simuladas: cada casa distinta se simula una sola vez (simula_casa.py) y queda en town-story-engine/assets/casas.
Uso: python3 ../herramientas/casas.py   -> simula todas las que falten (de a 3)."""
import hashlib, json, os, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(AQUI, "..", "town-story-engine", "assets", "casas")
COLORES = (("#f4c08a", "#a03c32"), ("#86bdea", "#3f5f94"), ("#a5d69a", "#5a6b80"), ("#f2dd8c", "#b8433a"), ("#c3aeec", "#4a6fae"))


def pide(cfg, nombre=None):
    os.makedirs(D, exist_ok=True)
    t = json.dumps(cfg, sort_keys=True)
    n = nombre or "s_" + hashlib.md5(t.encode()).hexdigest()[:10]
    p = os.path.join(D, n + ".json")
    if not os.path.exists(p) or open(p).read() != t:
        open(p, "w").write(t)
        if os.path.exists(p[:-4] + "blend"): os.remove(p[:-4] + "blend")
    return n


def casa(T, x, y, col, golpe=None, seed=1, w=9.0, d=9.0, h=9.0, cae=0.6, yaw=0.0, grano=0.95, hollin=0.3, f0=0):
    """golpe = dict(f, de, a, tarda, r, fuerza) en coordenadas de la casa; sin golpe queda entera."""
    cfg = dict(w=w, d=d, h=h, n=T.n - f0 + 1 if golpe else 2, semilla=seed, grano=grano, cae=cae)
    cfg.update(golpe=golpe) if golpe else cfg.update(entera=1)
    T.e(0, "derrumbe", archivo=pide(cfg), pos=(x, y, 0), yaw=yaw, cols=COLORES[col] if isinstance(col, int) else col, frames=T.n, hollin=hollin, corre=f0)


VEC = dict(w=18, d=14, h=13.5, semilla=21, grano=1.15, cae=0.42, n=90, golpe=dict(f=2, de=[0, 8.0, 3.9], a=[0, -8.0, 3.8], tarda=8, r=3.9, fuerza=260))      # la del vecino: Pacu la cruza de lado a lado
ZAR = dict(w=17, d=14, h=14, semilla=22, grano=1.2, cae=0.9, n=50, golpe=dict(f=1, de=[9, 7.5, 13], a=[-7, 3, 3], tarda=5, r=7.5, fuerza=420))                     # la del zarpazo
FIJAS = {"vecino": VEC, "vecino_antes": dict(VEC, golpe=None, entera=1), "vecino_rota": dict(VEC, final=1), "zarpazo": ZAR, "zarpazo_antes": dict(ZAR, golpe=None, entera=1), "zarpazo_rota": dict(ZAR, final=1)}

if __name__ == "__main__":
    for n, c in FIJAS.items(): pide(c, n)
    F = sorted(f[:-5] for f in os.listdir(D) if f.endswith(".json") and not os.path.exists(os.path.join(D, f[:-4] + "blend")))
    L = []
    for i in range(0, len(F), 3):
        L = [(n, subprocess.Popen(["blender", "-b", "-t", "1", "--python", os.path.join(AQUI, "simula_casa.py"), "--", os.path.join(D, n + ".json"), os.path.join(D, n + ".blend")], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)) for n in F[i:i + 3]]
        for n, q in L:
            o = q.communicate()[0]; print(n, *[l for l in o.splitlines() if "LISTO" in l or "junta" in l or "Error" in l][:3])
