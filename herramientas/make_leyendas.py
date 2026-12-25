"""Cuerpos de los memes "leyenda" del especial, hechos de cero en estilo del pueblo (sin caras ni nombres reales):
palo (Tung Tung), giga (Gigachad), n6 y n7 (el 67), dictador (futbolista dictador inventado) y cheems.
Cabezas y ropa: props de proplib.py, ver VESTIR.  Uso (desde town-story-engine/): python3 ../herramientas/make_leyendas.py"""
import json, os, shutil
import numpy as np
import make_pacu as M

hexa = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
VESTIR = {"palo": [["cabeza_palo", "Head"], ["bate_palo", "Right Arm"]], "giga": [["cabeza_giga", "Head"], ["musculos", "Torso"], ["biceps", "Left Arm"], ["biceps", "Right Arm"]],
          "n6": [["cabeza_6", "Head"]], "n7": [["cabeza_7", "Head"]], "dictador": [["gorra_dictador", "Head"], ["medallas", "Torso"]], "cheems": [["cabeza_cheems", "Head"], ["cola_cheems", "Torso"], ["bate", "Right Arm"]]}
MAD, MAD2, OSC = hexa("#b9814a"), hexa("#a26c38"), hexa("#6f4522")
G1, G2 = hexa("#b9b9bb"), hexa("#8f8f93")
CAN, CRE = hexa("#dfa45c"), hexa("#f7e6c8")
VER, VER2, ORO, PIEL, NEG = hexa("#5b6b3a"), hexa("#46542c"), hexa("#ffcf3f"), hexa("#8a5a3a"), hexa("#1b1b1f")


def palo(p, y, x, z):                                                  # vetas de madera
    v = np.sin((x + z) * 19 + 1.3 * np.sin(y * 3.1 + x * 4)) + 0.4 * np.sin((x - z) * 41 + y * 2)
    return OSC if v > 1.22 else MAD2 if v > 0.55 else MAD


def giga(p, y, x, z):
    if p == "Torso":
        if y < -0.80: return NEG
        if z < -0.43:                                                  # abdominales
            if abs(x) < 0.52 and y < 0.10 and (abs(x) < 0.025 or min(abs(y - k) for k in (0.08, -0.22, -0.52)) < 0.022 or abs(abs(x) - 0.50) < 0.02): return G2
        return G1
    return NEG if p.endswith("Leg") and y > 0.1 else G1


def dictador(p, y, x, z):
    if p == "Torso":
        if -0.72 < y < -0.50: return ORO if abs(x) < 0.2 and z < -0.43 and not (abs(x) < 0.11 and abs(y + 0.61) < 0.05) else NEG
        if z < -0.43 and abs(x) < 0.03: return VER2
        if z < -0.43 and abs((x + 0.55) - (y - 0.2) * 0.9) < 0.13: return hexa("#c1121f")      # banda cruzada
        return VER
    if p.endswith("Arm"): return PIEL if y < -0.62 else ORO if -0.62 <= y < -0.52 or -0.44 < y < -0.38 else VER
    return NEG if y < -0.30 else ORO if x > 0.44 or x < -0.44 else VER2


def cheems(p, y, x, z):
    if p == "Torso": return CRE if z < -0.3 and x * x / 0.50 + (y + 0.05) ** 2 / 1.0 < 1 else CAN
    return CRE if y < -0.55 else CAN


liso = lambda a, b: (lambda p, y, x, z: hexa(b) if p.endswith("Leg") and y < -0.75 else hexa(a))
EQ = dict(palo=(palo, MAD), giga=(giga, G1), n6=(liso("#2f80ff", "#ffffff"), hexa("#2f80ff")), n7=(liso("#ff8a1f", "#ffffff"), hexa("#ff8a1f")), dictador=(dictador, PIEL), cheems=(cheems, CAN))

if __name__ == "__main__":
    for n, (col, cab) in EQ.items():
        M.OUT = os.path.join(M.ROOT, "assets", "avatars_classic", n)
        if os.path.exists(M.OUT): shutil.rmtree(M.OUT)
        os.makedirs(M.OUT)
        av = json.load(open(os.path.join(M.SRC, "avatar.json"))); av.update(name=n, accessories=[]); av["parts"]["Head"]["color"] = list(cab)
        if n in ("n6", "n7"):                                          # cabeza diminuta: el número va en su lugar
            V = np.array(av["parts"]["Head"]["verts"], float); c = (V.max(0) + V.min(0)) / 2; c[1] = V[:, 1].min(); av["parts"]["Head"]["verts"] = (c + (V - c) * 0.2).tolist()
        M.colour = col; M.paint_body(av); shutil.copy(os.path.join(M.SRC, "face.png"), M.OUT)
        json.dump(av, open(os.path.join(M.OUT, "avatar.json"), "w"))
        sp = json.load(open(os.path.join(M.ROOT, "avatars_classic", "pacu.json"))); sp.update(name=n, role="meme leyenda: " + n, note="hecho con herramientas/make_leyendas.py")
        json.dump(sp, open(os.path.join(M.ROOT, "avatars_classic", n + ".json"), "w"), indent=2); print(n, "listo")
