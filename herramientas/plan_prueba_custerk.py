# plan.json del video de prueba estilo Custerk Blox (6 s).  Uso: python3 plan_prueba_custerk.py <clip>
import json, sys
clip = sys.argv[1]
B = [
 dict(text="En este pueblo, si te ríes, te quedas sin ropa.", set="school_front", life=[3, 1],
      place={"pacu": [-9, 1, -90], "mia": [-5, -1.5, 20], "jax": [5, -1.5, -20]},
      do=[dict(who="pacu", do="run", to=[0, 1], at=0), dict(who="pacu", do="face", face="worried", at=0),
          dict(who="pacu", do="turn", yaw=0, at="w5"),
          dict(who="mia", do="shock", at="w8"), dict(who="jax", do="point", xy=[0, 1], face="shock", at="w8")],
      shots=[dict(at=0, on="pacu", size="medium", height="chest", az=-40, follow=True, world_az=True),
             dict(at="w6", on=["pacu", "mia", "jax"], size="wide", height="chest", az=0, world_az=True)],
      sfx=[["boing", "w8", 0.5]]),
 dict(text="Aquí nadie se ríe nunca.", set="school_front", life=[2, 1],
      place={"mia": [-5, 0.5, 15], "jax": [0, 0.5, 0], "ben": [5, 0.5, -15]},
      do=[dict(who="mia", do="pose", pose="arms_crossed", face="angry", at=0),
          dict(who="ben", do="pose", pose="arms_crossed", face="sus", at=0),
          dict(who="jax", do="face", face="angry", at=0)],
      shots=[dict(at=0, on=["mia", "jax", "ben"], size="wide", height="chest", az=0, world_az=True),
             dict(at="w3", on="jax", size="close", height="chest", az=10)]),
 dict(text="Pero yo me reí.", set="school_front", life=[3, 1],
      place={"pacu": [0, 1, 0]},
      do=[dict(who="pacu", do="face", face="grin", at=0), dict(who="pacu", do="hop", at="w2")],
      shots=[dict(at=0, on="pacu", size="close", height="chest", az=10),
             dict(at="w2", on="pacu", size="medium", height="chest", az=-10)],
      sfx=[["sparkle", "w3", 0.5]]),
]
json.dump(dict(cast={"pacu": "pacu", "mia": "mia", "jax": "jax", "ben": "ben"}, beats=B),
          open(clip + "/plan.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
print("ok", len(B))
