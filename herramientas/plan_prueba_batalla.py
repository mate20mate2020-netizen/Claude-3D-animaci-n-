# Escenas de prueba del especial "La bestia que se comió el Año Nuevo" (bestia, portales y futbolistas).
# Uso (desde town-story-engine): python3 ../herramientas/plan_prueba_batalla.py bounce/clips/prueba_batalla
import json
import sys

clip = sys.argv[1]
T = [x.strip() for x in open(clip + "/script.txt", encoding="utf8") if x.strip()]
PLAZA = dict(set="plaza_pueblo", look="pueblo_noche", life=[0, 0])
P = lambda p, x, y, z=0, s=1, n=None, **k: dict(prop=p, name=n or p, pos=[x, y, z], scale=s, **k)
TORRE = [P("reloj_torre_antes", 0, -7, n="reloj"), P("campana_torre", 0, -7, 19.6, n="campana")]
FR = lambda n, x, y, z, w, h: dict(name=n, pos=[x, y, z], size=[w, 3, h])
W = lambda at, on, az=0, **k: dict(at=at, on="prop:" + on, size="medium", height="chest", az=az, world_az=True, **k)
BE = lambda pose, x, y, yaw, s: [dict(id="bestia", style="bestia:" + pose, at=[x, y, yaw], scale=s)]
F = lambda w, f, at=0: dict(who=w, do="face", at=at, face=f)
B = [
    dict(PLAZA, place={"pacu": [-2.6, 5.0, 170]}, props=TORRE, turkeys=BE("rugido", -4.6, -17.0, -6, 3.0), do=[F("pacu", "scream")],
         frames=[FR("todo", -1.6, 0, 1.0, 14, 22), FR("cara", -4.4, -9, 17, 14, 14)], shots=[W(0, "todo"), W("w8", "cara", -10)]),
    dict(PLAZA, place={"siete": [2.4, 3.0, 0], "diez": [-1.8, 3.4, 0]}, props=[P("soccer_ball", -0.4, 4.4, n="pelota")], do=[F("siete", "grin"), F("diez", "happy")],
         frames=[FR("dos", 0.3, 3.2, -0.2, 8.4, 7.4)], shots=[W(0, "dos", 8)]),
    dict(PLAZA, place={"pacu": [0, 6.4, 0], "siete": [4.0, 2.4, 0], "diez": [-3.8, 2.4, 0], "huss": [7.0, 3.4, 0]},
         props=[P("portal_dorado", 0, -3.4, 0, 1.45, "p1"), P("portal_azul", -8.0, -2.0, 0, 1.15, "p2", yaw=-12), P("portal_azul", 8.0, -2.0, 0, 1.15, "p3", yaw=12), P("portal_dorado", -6.0, -7.0, 8.4, 1.0, "p4"), P("portal_azul", 5.6, -7.2, 9.0, 1.1, "p5"),
                P("meme_vid_aplauso", -5.9, -6.4, 9.6, 4.6, "gato"), P("meme_vid_patryk", -6.9, 0.8, 0, 6.0, "patryk"), P("meme_folk", 5.6, -6.6, 10.4, 4.2, "folk")],
         do=[F("pacu", "shock"), F("siete", "angry"), F("diez", "angry"), F("huss", "angry")], frames=[FR("ejercito", 0, 0, 0, 21, 17)], shots=[W(0, "ejercito")]),
    dict(PLAZA, place={"abuela": [3.6, 3.5, 40]}, props=[], turkeys=BE("llorar", -2.4, -4.0, -20, 1.6), do=[F("abuela", "joy")],
         frames=[FR("llanto", 0, 0, 0, 16, 15)], shots=[W(0, "llanto")]),
    dict(PLAZA, place={"siete": [3.8, 3.5, 150], "diez": [-3.8, 4.4, 190]}, props=[], turkeys=BE("golpe", -2.6, -5.0, -14, 1.7), do=[],
         frames=[FR("pelea", 0, 0, 0, 15.5, 16)], shots=[W(0, "pelea")]),
    dict(PLAZA, place={"pacu": [0, 2, 0]}, do=[], frames=[FR("resto", 0, 2, 0, 8, 8)], shots=[W(0, "resto")]),      # relleno: el resto del audio
]
for b, t in zip(B, T):
    b["text"] = t
json.dump(dict(cast={"pacu": "pacu", "abuela": "grandma", "huss": "huss", "siete": "siete", "diez": "diez"}, belly=False,
               wear={"huss": [["gorro_huss", "Head"]], "siete": [["pelo_siete", "Head"]], "diez": [["pelo_diez", "Head"]]}, beats=B),
          open(clip + "/plan.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
