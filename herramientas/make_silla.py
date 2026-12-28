"""Personajes del Short de las sillas, mezclando partes de los que ya están: novio, mozo, señor del bigote y abuela sin anteojos.
Uso (desde town-story-engine): python3 ../herramientas/make_silla.py"""
import json, os, shutil
R = "assets/avatars_classic"
# nombre: (cuerpo de, [(accesorio de, número)], altura)
for n, (cuerpo, acc, alto) in dict(novio=("principal", [("kai", 0)], 1.15), mozo=("teacher", [("dad", 0)], 1.15), senior=("fogg", [("fogg", 1)], 1.15), abuela=("grandma", [("grandma", 0)], 1.1)).items():
    d = json.load(open(f"{R}/{cuerpo}/avatar.json")); o = f"{R}/{n}"; os.makedirs(o, exist_ok=True); d.update(name=n, height=alto, accessories=[])
    for t in ("body.png", "face.png"): shutil.copy(f"{R}/{cuerpo}/{t}", o)
    for q, i in acc: a = json.load(open(f"{R}/{q}/avatar.json"))["accessories"][i]; d["accessories"].append(a); shutil.copy(f"{R}/{q}/{a['texture']}", o)
    json.dump(d, open(o + "/avatar.json", "w")); print(n, cuerpo, [a["name"] for a in d["accessories"]])
