"""Especial de Año Nuevo, apertura (va antes de la cuenta regresiva): "En este pueblo celebramos el Año Nuevo".
Uso (desde town-story-engine): python3 ../herramientas/coreo_especial0.py <carpeta>   -> tramos 01 (la cámara baja al pueblo) y 02 (Pacu, de frente)"""
import sys
SALIDA = sys.argv[1]                                                      # los otros módulos tocan sys.argv
from coreo_especial6 import *  # noqa: F401,F403
from coreo_especial6 import cielo
from coreo_especial import FIESTA, Tramo, gente, festejo, pose, ANIO, os, json, sys

E = {}
LETRERO = lambda T: T.e(0, "letrero", texto="2027", s=6.4, frames=T.n + 1, puntos=[(f, *ANIO, 0.96 + 0.09 * (f // 14 % 2)) for f in range(0, T.n, 14)])
SOL = lambda T: T.e(0, "luz", pos=(0, -9, 14), color="#ffcf5a", energia=9000, frames=900, radio=3)

# ---------------------------------------------------------------- 01: desde el cielo hasta la fiesta (termina donde empieza la cuenta)
T = E["01"] = Tramo(40, FIESTA); T.look = "pueblo_noche"
for i, a in enumerate(gente(T).values()):
    festejo(a, 0, 40, i * 3 % 8); a.caras = [(0, "grin")]
LETRERO(T); SOL(T)
cielo(T, 0, [(-9, 21, 15, 0), (9, 23, 16, 5), (0, 27, 19, 13), (-11, 26, 14, 21), (11, 18, 15, 28)])
T.c(0, (9.0, 50, 25), (0, -8, 5.0), 50, 6).c(39, (3.2, 31, 3.6), (0, -12, 9.4), 46, 2, "io")

# ---------------------------------------------------------------- 02: Pacu presenta el pueblo
T = E["02"] = Tramo(40, FIESTA); T.look = "pueblo_noche"
for i, (n, a) in enumerate(gente(T).items()):
    if n != "pacu": festejo(a, 0, 40, i * 3 % 8); a.caras = [(0, "grin")]
p = T.act["pacu"]; p.caras = [(0, "joy"), (22, "grin")]
p.k(0, pose(tp=0, hn=2, la=(20, 20), ra=(20, 20), ll=(6, 8), rl=(-6, 8))).k(9, pose(tp=-6, hn=-6, la=(74, 66), ra=(74, 66), ll=(8, 9), rl=(-8, 9)), "back").k(20, pose(tp=-3, hn=0, tw=10, la=(66, 72), ra=(70, 60), ll=(8, 9), rl=(-8, 9)), "io").k(29, pose(tp=-4, hn=-10, la=(30, 20), ra=(168, 14), ll=(9, 9), rl=(-9, 9)), "back", z=0.5).k(35, pose(tp=-2, hn=-6, la=(30, 20), ra=(160, 14), ll=(6, 9), rl=(-6, 9)), "io", z=0).k(39, pose(tp=-2, hn=-6, la=(30, 20), ra=(166, 14), ll=(6, 9), rl=(-6, 9)))
SOL(T)
T.c(0, (-1.6, -11.0, 4.6), (0.2, 3, 4.2), 46, -3).c(39, (-0.6, -8.8, 4.5), (0.2, 3, 4.3), 46, 0, "lin")

if __name__ == "__main__":
    for k, T in E.items():
        os.makedirs(os.path.join(SALIDA, k, "f"), exist_ok=True)
        json.dump(T.json("esp0_" + k), open(os.path.join(SALIDA, k, "bake.json"), "w")); print(k, T.n)
