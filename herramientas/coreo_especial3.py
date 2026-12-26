"""Especial de Año Nuevo, acto 3: Pacu no puede más, se cae... y los espíritus de la gente del pueblo lo sostienen (como una viñeta de historieta).
Uso (desde town-story-engine): python3 ../herramientas/coreo_especial3.py <carpeta>
18p y 18g son la misma toma en dos capas (Pacu / espíritus) sobre arena_croma; las junta armar_especial3.py."""
from coreo_pelea import *  # noqa: F401,F403
from coreo_pelea import GUARDIA, PARADO, Tr, Tramo, pose, math, os, json, sys
from coreo_especial2 import HUECO, Y, PUNOS

E = {}
CANSADO = pose(tp=26, hn=30, la=(34, 6), ra=(30, 8), ll=(18, 8), rl=(-8, 9))
RODILLA = pose(tp=40, hn=34, la=(60, 8), ra=(36, 12), ll=(88, 8), rl=(4, 10))
TIRADO = pose(tp=-84, hn=30, la=(10, 78), ra=(-6, 84), ll=(8, 20), rl=(2, 18))
CAE = pose(tp=-20, hn=-10, la=(56, 26), ra=(-14, 18), ll=(16, 8), rl=(-4, 10))
CAIDA = pose(tp=-52, hn=6, la=(74, 24), ra=(-36, 16), ll=(34, 6), rl=(4, 10))

# ---------------------------------------------------------------- 17: se levanta como puede, tambalea y se le van las piernas
T = E["17"] = Tramo(74, HUECO)
p = T.act["pacu"] = Tr("pacu", x=72.6, y=Y, yaw=60)
p.k(0, TIRADO, yaw=90).k(8, TIRADO).k(20, RODILLA, "io", x=72.0, yaw=60).k(30, RODILLA).k(42, CANSADO, "io", x=71.4)
for i, f in enumerate((48, 54, 60)):                             # tambalea
    p.k(f, dict(CANSADO, **{"torso.roll": 9.0 * (-1) ** i, "head.tilt": 10.0 * (-1) ** i}), "io", x=71.4 + 0.25 * (-1) ** i)
p.k(66, CAE, "io", x=71.6).k(73, dict(CAE, **{"torso.pitch": -34.0}), "in", x=72.0)
p.caras = [(0, "dizzy"), (14, "pain"), (44, "sad"), (62, "dizzy")]
for f in (33, 40, 46, 52):                                    # el aura quiere prender y se apaga
    T.e(f, "chispas", pos=(71.5, Y + 0.6, 2.6), s=1.5, frames=4, n=5, seed=f)
    T.e(f, "luz", pos=(71.5, Y + 3, 2.0), color="#3fa8ff", energia=700, frames=5, radio=0.6)
T.e(0, "luz", pos=(74, 22, 9), color="#fff0e0", energia=2600, frames=900, radio=2)
T.e(0, "brasas", pos=(70, 4, 0), s=12, frames=76, n=26, seed=4)
T.mira = 35
T.c(0, (73.0, 24.0, 2.6), (71.6, Y, 2.4), 46, 5).c(42, (72.4, 22.5, 2.4), (71.2, Y, 3.2), 44, 0, "lin").c(73, (72.0, 20.0, 2.6), (71.4, Y, 3.4), 44, -6, "lin")

# ---------------------------------------------------------------- 18: todo blanco; se cae en cámara lenta y lo agarran
N18 = 104
CAM18 = lambda T: T.c(0, (1.0, 17.0, 3.4), (0.8, 0, 3.6), 40, -4).c(34, (2.2, 21.0, 3.2), (2.3, 0, 2.7), 44, 0).c(70, (2.6, 20.5, 3.2), (2.5, 0, 2.8), 44, 2, "lin").c(103, (1.4, 17.5, 3.2), (1.3, 0, 3.4), 44, 0)
SOL = lambda T, e=1.6: T.e(0, "sol", desde=(-0.4, 1, 0.8), energia=e)
T = E["18p"] = Tramo(N18, "arena_croma")
p = T.act["pacu"] = Tr("pacu", x=0, y=0, yaw=56, g=0.0)
p.k(0, dict(CAE, **{"torso.pitch": -26.0}), z=0.3).k(32, CAIDA, "io", x=0.9, z=-0.3).k(38, dict(CAIDA, **{"torso.pitch": -56.0, "head.nod": 22.0}), "out", x=1.1, z=-0.5).k(46, dict(CAIDA, **{"torso.pitch": -50.0}), "io", x=0.95, z=-0.3).k(66, dict(CAIDA, **{"torso.pitch": -46.0, "head.nod": -4.0}), "lin", x=0.8, z=-0.2)
ARRIBA = pose(tp=8, hn=-4, la=(-6, 22), ra=(-6, 22), ll=(16, 10), rl=(-12, 10))
p.k(88, ARRIBA, "io", x=0.0, z=0.0).k(103, dict(ARRIBA, **{"torso.pitch": 12.0}), "lin")
p.caras = [(0, "dizzy"), (39, "shock"), (52, "teary"), (74, "neutral"), (82, "decidido")]
SOL(T, 0.05); CAM18(T); T.mira = 55

T = E["18g"] = Tramo(N18, "arena_croma")
#        nombre     x    y     z    inclina brazoI brazoD  entra
ESP = [("grandma", 4.6, -1.0, -0.4, 22, 96, 112, 22), ("mayor", 5.4, -2.6, 1.3, 26, 86, 100, 26), ("mia", 3.3, -0.6, -3.2, 2, 150, 138, 30),
       ("gary", 6.8, -0.4, 0.0, 28, 92, 84, 34), ("kai", 5.7, 0.6, -2.9, 18, 118, 104, 40), ("holly", 7.4, -3.4, 2.4, 30, 78, 92, 44), ("mom", 7.8, 1.4, -2.2, 26, 100, 94, 48)]
for i, (n, x, y, z, inc, bi, bd, f0) in enumerate(ESP):
    a = T.act[n] = Tr(n, x=x + 3.0, y=y, yaw=66, g=0.0)
    AG = pose(tp=inc, hn=-inc * 0.8, la=(bi, 4), ra=(bd, 4), ll=(20, 6), rl=(-24, 6))
    a.k(0, dict(AG, **{"larm.swing": bi - 60.0, "rarm.swing": bd - 60.0}), z=z - 1.2).k(f0, dict(AG, **{"larm.swing": bi - 60.0, "rarm.swing": bd - 60.0})).k(f0 + 14, AG, "out", x=x, z=z)
    if f0 + 14 < 44:
        a.k(44, dict(AG, **{"torso.pitch": inc - 4.0}), "io", x=x + 0.15)
    a.k(66, AG, "io", x=x - 0.1, z=z + 0.1).k(88, dict(AG, **{"torso.pitch": inc + 8.0}), "io", x=x - 1.3, z=z + 0.5).k(103, dict(AG, **{"torso.pitch": inc + 10.0}), "lin", x=x - 1.4, z=z + 0.6)
    a.caras = [(0, "happy")] if i % 2 else [(0, "neutral")]
    a.caras += [(76, "joy" if i % 2 else "happy")]
SOL(T); CAM18(T); T.mira = 25

# ---------------------------------------------------------------- 19: vuelve, de pie, con el aura encendida
T = E["19"] = Tramo(48, HUECO)
p = T.act["pacu"] = Tr("pacu", x=72.0, y=Y, yaw=30)
p.k(0, ARRIBA).k(16, dict(PUNOS, **{"head.nod": -4.0}), "io").k(47, dict(PUNOS, **{"head.nod": -5.0}))
p.caras = [(0, "decidido")]
T.e(0, "aura_viva", pos=(72.0, Y, 0), s=0.95, frames=50, seed=5)
T.e(0, "luz", pos=(74, 22, 9), color="#fff0e0", energia=1500, frames=900, radio=2)
T.mira = 40
T.c(0, (72.6, 20.0, 1.8), (72.0, Y, 4.4), 48, -6).c(10, (72.8, 26.0, 1.8), (72.0, Y, 5.0), 48, 3, "out").c(47, (71.8, 22.0, 2.2), (72.0, Y, 4.8), 48, 0, "lin")
T.tiembla = [(0, 14, 0.3), (14, 40, 0.03)]

if __name__ == "__main__":
    for k, T in E.items():
        os.makedirs(os.path.join(sys.argv[1], k), exist_ok=True)
        json.dump(T.json("esp_" + k), open(os.path.join(sys.argv[1], k, "bake.json"), "w"))
        print(k, T.n, end="  ")
    print()
