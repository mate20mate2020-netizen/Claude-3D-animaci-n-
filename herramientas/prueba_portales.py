"""Prueba: Tung Tung, el 67 y Cheems (memes de video) salen de su portal. Uso (desde town-story-engine): python3 ../herramientas/prueba_portales.py <carpeta>"""
from coreo_especial2 import *  # noqa: F401,F403
from coreo_especial2 import RELLENO, Tramo, incendio, json, os, sys, FPS
E = {}
N = 50
for k, (m, s, lado, portal, pide) in enumerate((("tung", 7.2, 1, "dorado", 0), ("seis_siete", 7.2, -1, "azul", 0), ("cheems", 6.3, 1, "dorado", 0))):
    T = E["p%d" % (k + 1)] = Tramo(N, "plaza_ruinas"); X = (0, -9, 9)[k]
    incendio(T, 0); RELLENO(T, X + 2 * lado, 25, 1700)
    T.props.append(dict(kind="lib", prop="portal_" + portal, pos=[X, 1.5, 0.4], scale=1.25, vis=[(0, True)],
                        path=[(0, X, 1.5, 0, 0.4, 0, 0.02), (3 / 24, X, 1.5, 0, 0.4, 0, 1.45), (6 / 24, X, 1.5, 0, 0.4, 0, 1.25), (N / 24, X, 1.5, 0, 0.4, 0, 1.28)]))
    T.e(1, "corona", pos=(X, 2, 0), s=6, frames=12, color="#ffd27a" if portal == "dorado" else "#9be8ff"); T.e(0, "luz", pos=(X, 4.5, 5), color="#ffb040" if portal == "dorado" else "#50b8ff", energia=2600, frames=900, radio=2)
    y1 = 9.5; z = -0.1 if m != "cheems" else -0.05
    pasos = [(8, 1.75, 0.3), (12, 3.2, 0.9)] + ([(16, 5, 1.0), (44, y1, 1.0), (N, y1, 1.0)] if m == "tung" else [(18, 7.6, 1.0), (N, 8.0, 1.0)])
    T.props.append(dict(kind="lib", prop="meme_vid_" + m, pos=[X, 2, z], scale=s, vis=[(0, False), (8 / 24, True)], seek=0, path=[(f / 24, X + (1.7 * g if m == "cheems" else 0) + (0.5 * lado * (f - 8) / 40), y, 0, z, 0, s * g) for f, y, g in pasos]))
    T.polvo(17, (X, 8, 0.2), n=10, spread=3.0, size=0.6)
    T.c(0, (X + 5 * lado, 23, 3.0), (X, 2, 5.0), 50, 3 * lado).c(12, (X + 3 * lado, 22, 3.0), (X, 4, 4.6), 48, 1 * lado, "out").c(N - 1, (X - 1.5 * lado, 21, 3.0), (X, 7, 4.0), 46, -1 * lado, "lin")
    T.tiembla = [(1, 6, 0.3)] + ([(20, 6, 0.5)] if m == "cheems" else [])
if __name__ == "__main__":
    for k, T in E.items():
        os.makedirs(os.path.join(sys.argv[1], k), exist_ok=True); json.dump(T.json("prueba_" + k), open(os.path.join(sys.argv[1], k, "bake.json"), "w"))
