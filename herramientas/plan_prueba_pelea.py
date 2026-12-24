# Escena de prueba: Pacu contra el Devorador, pelea estilo anime (moves/pelea.py). Sin voz: los tiempos se inventan acá.
# Uso (desde town-story-engine): python3 ../herramientas/plan_prueba_pelea.py bounce/clips/prueba_pelea
import json
import math
import sys

clip = sys.argv[1]
DUR = [1.75, 2.0, 2.25, 3.2]
T = ["corre corre corre corre.", "salta salta salta salta.", "pega pega pega pega.", "remata remata remata remata."]
times, t = [], 0.0
for d in DUR:
    times += [[round(t + d * i / 4, 3), round(t + d * (i + 0.9) / 4, 3)] for i in range(4)]
    t += d
json.dump(dict(words=" ".join(T).split(), times=times, duration=t), open(clip + "/timings.json", "w"))
open(clip + "/script.txt", "w").write("\n".join(T) + "\n")
PLAZA = dict(set="plaza_pueblo", look="pueblo_noche", life=[0, 0])
E = 1.6                                                             # tamaño de la bestia: mira a +x, la cara queda cerca de x = -3.3, z = 9.5
BX, BY = -14.0, 3.0
BE = lambda pose, **k: [dict(id="bestia", style="devorador:" + pose, at=[BX, BY, -90], scale=E, **k)]
FR = lambda n, x, y, z, w, h: dict(name=n, pos=[x, y, z], size=[w, 3, h])
W = lambda at, on, az=0, **k: dict(at=at, on="prop:" + on if on != "pacu" else on, size="medium", height="chest", az=az, world_az=True, **k)
D = lambda do, at=0, **k: dict(who="pacu", do=do, at=at, **k)
AZ = float(sys.argv[2]) if len(sys.argv) > 2 else -60                # lado de la cámara: por detrás de Pacu, la bestia al fondo
AIRE = [-0.5, BY, 6.0]
B = [
    # 1 corre hacia la bestia (la cámara lo sigue de costado)
    dict(PLAZA, place={"pacu": [20, BY, 90]}, do=[D("face", face="angry"), D("corre", 0, desde=[20, BY], hasta=[3, BY], dur=1.75)],
         turkeys=BE("rugido"), frames=[FR("x", 0, BY, 0, 9, 8)], shots=[dict(W(0, "pacu", 0, follow=True, side=0.08), size=0.5)]),
    # 2 zarpazo: Pacu salta por arriba, derecho a la cara
    dict(PLAZA, place={"pacu": [11, BY, 90]}, do=[D("face", face="angry"), D("corre", 0, desde=[11, BY], hasta=[5.5, BY], dur=0.625), D("salta", 0.625, desde=[5.5, BY, 0], hasta=AIRE, dur=0.95, alto=2.6), D("rafaga", 1.575, pos=AIRE, yaw=90, dur=0.5)],
         turkeys=BE("golpe"), frames=[FR("todo", -5.0, BY, 0, 16, 15)], shots=[W(0, "todo", AZ, kick=0.55)]),
    # 3 ráfaga de piñas en la cara
    dict(PLAZA, place={"pacu": [0, BY, 90]}, do=[D("face", face="angry"), D("rafaga", 0, pos=AIRE, yaw=90, dur=2.3)],
         turkeys=BE("aturdido"), frames=[FR("cara", -4.4, BY, 5.0, 11, 9)], shots=[W(0, "cara", AZ * 0.55, kick=0.5)]),
    # 4 carga, golpe final y la bestia sale volando
    dict(PLAZA, place={"pacu": [0, BY, 90]}, do=[D("face", face="scream"), D("remate", 0, pos=AIRE, yaw=90, carga=0.625, sigue=0.7), D("cae", 1.325, desde=[0.4, BY, 6.0], dur=0.42, yaw=60), D("face", 1.8, face="grin")],
         turkeys=BE("derribo:0.625"), frames=[FR("cerca", -4.2, BY, 4.8, 11, 9.5), FR("lejos", -9.0, BY, 0, 17, 15)], shots=[W(0, "cerca", AZ * 0.5, kick=0.625), W(0.92, "lejos", AZ)]),
]
for b, x in zip(B, T):
    b["text"] = x
json.dump(dict(cast={"pacu": "pacu"}, belly=False, beats=B), open(clip + "/plan.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
