# Puesta en escena (plan.json) del Short "LOS MEMES DESAPARECEN EN AÑO NUEVO". Una línea de script.txt = una escena.
# "i", "i + 0.5"... = instante en que se frena la voz para que suene el meme de esa escena (inserts.json, ver voz_memes.py)
# Uso (desde town-story-engine): python3 ../herramientas/plan_memes_ano_nuevo.py bounce/clips/memes_ano_nuevo
import json
import math
import re
import sys

clip = sys.argv[1]
lines = [x.strip() for x in open(clip + "/script.txt", encoding="utf8") if x.strip()]
tm, ins = json.load(open(clip + "/timings.json")), json.load(open(clip + "/inserts.json"))


def W(at, on, size="medium", height="chest", az=0, **k):
    return dict(at=at, on=on if isinstance(on, list) or on in cast else "prop:" + on, size=size, height=height, az=az, world_az=True, **k)


def FR(name, x, y, z, w, h, d=3.0):
    k = 1.2 if 7 <= w < 13 else 1.0                                # aire a los costados
    return dict(name=name, pos=[x, y, z], size=[w * k, d, h * (k + 1) / 2])


def D(who, do, at=0, **k):
    return dict(who=who, do=do, at=at, **k)


def F(who, face, at=0):
    return D(who, "face", at, face=face)


def P(prop, x, y, z=0, s=None, n=None, **k):
    d = dict(prop=prop, name=n or prop, pos=[x, y, z], **k)
    if s:
        d["scale"] = s
    return d


def MV(m, x, y, z=0, s=5.0, n=None, **k):                         # meme en video
    return P("meme_vid_" + m, x, y, z, s, n or m + str(k.get("show", "")), **k)


def MF(m, x, y, z=0, s=5.0, n=None, **k):                         # meme en foto
    return P("meme_" + m, x, y, z, s, n or m, **k)


def PUF(at, x, y, z=3):
    return D("pacu", "puf", at, pos=[x, y, z])


def MES(t, x=0.3, y=-2.2, z=9.0, c="#facc15", **k):
    return dict(text=t, pos=[x, y, z], color=c, size=0.95, **dict(dict(sfx="campana", gain=0.8), **k))


def POSE(who, at, face, **ch):
    return D(who, "pose", at, pose={k.replace("_", "."): v for k, v in ch.items()}, keep=True, face=face)


cast = {"pacu": "pacu", "abuela": "grandma", "huss": "huss"}
N = "pueblo_noche"
PLAZA = dict(set="plaza_pueblo", look=N, life=[0, 0])
JUEGOS = dict(set="parque_pueblo", look=N, life=[0, 0])
CALLES = {2: "calle_amarilla", 5: "calle_lila", 6: "calle_lila", 10: "calle_verde", 11: "calle_verde", 14: "calle_amarilla", 17: "calle_rosa", 18: "calle_rosa",
          19: "calle_verde", 20: "calle_verde", 23: "calle_lila", 24: "calle_lila", 41: "calle_rosa", 42: "calle_rosa"}
CALLE = dict(set="calle_amarilla", look=N, life=[0, 0])
FUERA = {"huss": [40, 40, 0]}
TORRE = P("reloj_torre", 0, -7.0, n="reloj")


def CAMPANA(tramos=((0, 14, 9),), extra=None):
    """La campana de la torre balanceandose: tramos (instante, segundos, grados); extra = saltos de la torre [(t, dz)]."""
    if extra:
        return P("campana_torre", 0, -7.0, 19.6, n="campana", path=[[t, 0, -7, 90, 19.6 + z, g] for t, z, g in extra])
    k = [[0, 0, -7, 90, 19.6, 0]] if tramos[0][0] != 0 else []
    for t0, dur, g in tramos:
        for j in range(int(dur / 0.1) + 1):
            k.append([(t0 + " + %.2f" % (0.1 * j)) if isinstance(t0, str) else round(t0 + 0.1 * j, 2), 0, -7, 90, 19.6, round(g * math.sin(2 * math.pi * j / 13) * min(1, j / 4), 2)])
    return P("campana_torre", 0, -7.0, 19.6, n="campana", path=k)


ARR = dict(arms_swing=[168, 168], arms_raise=[16, 16])
REIR = dict(torso_pitch=-10, head_nod=-14, arms_swing=[40, 40], arms_raise=[-18, -18])


def picar(G, hx, hy, V, x1=2.0):
    """Recorrido de la pelota de Huss: pega en el piso en cada tiempo de G; en V Huss desaparece y ella sigue sola."""
    B, s = [[0, hx + 1.35, hy + 1.35, 0, 1.15]], 1
    for i, t in enumerate(G):
        if i == 0 or t - G[i - 1] > 0.3:
            B.append([t - 0.11, hx + 1.35 * s, hy + 1.35, B[-1][3], 1.15])
        r = B[-1][3]
        B.append([t, hx, hy + 1.5, r + 60 * s, 0])
        s = -s
        n = (G[i + 1] - t) / 2 if i + 1 < len(G) and G[i + 1] - t < 0.3 else 0.1
        B.append([t + n, hx + 1.35 * s, hy + 1.35, r + 100 * s, 1.15])
    return B


def I(name):                                                      # inicio de la pausa, en segundos desde el comienzo de su escena
    return ins[name][0] - t0s[NOM[name]]


# comienzos de escena
t0s, k = [], 0
for ln in lines:
    t0s.append(tm["times"][k][0] if k else 0.0)
    k += len(ln.split())
NOM = {n: max(i for i, t in enumerate(t0s) if t <= v[0]) for n, v in ins.items()}
ih = I("huss")
GH = [ih - 1.5, ih - 1.0, ih - 0.5] + [ih + x for x in (0.07, 0.295, 0.49, 1.045, 1.27, 1.445, 1.9, 2.1, 2.3)]
VH = ih + 2.4
PH = picar(GH, -1.3, 1.0, VH) + [[VH + 0.12, -2.6, 2.4, 0, 1.2], [VH + 0.32, -2.5, 2.4, 0, 0]]
MESA = lambda at: P("mesa_alcalde", -1.1, 0.6, n="mesa", path=[[0, -1.1, 0.6, 0, 0], [at + " - 0.02", -1.1, 0.6, 0, 0], [at + " + 0.07", -1.1, 0.6, 3, 0.4], [at + " + 0.2", -1.1, 0.6, 0, 0], [at + " + 0.28", -1.1, 0.6, -1, 0.12], [at + " + 0.36", -1.1, 0.6, 0, 0]])
TAZA = P("mug", 1.0, 1.0, 2.7, n="taza", path=[[0, 1.0, 1.0, 0, 2.7], ["i + 4.35", 1.0, 1.0, 0, 2.7], ["i + 4.57", 1.1, 1.1, 120, 5.0], ["i + 4.82", 1.2, 1.2, 260, 2.7], ["i + 4.9", 1.2, 1.2, 270, 2.95], ["i + 4.97", 1.2, 1.2, 280, 2.7]])
RESTOS = [MF("escudo", 3.3, 2.0, 0, 1.6), MF("peluca", -3.2, 2.2, 0, 1.4), MF("gucci_zapas", -1.7, 3.0, -0.2, 6.6, "zapatillas"), P("basketball", 2.0, 3.4, n="pelota")]
FUEGOS = [MV("fuegos", 6.5, -15, 16.5, 12, "fuegos1", seek=0.6), MV("fuegos", -6.5, -15.2, 18.0, 13, "fuegos2", seek=1.5)]


FUEGOS2 = [dict(f, pos=[f["pos"][0] * 0.7, f["pos"][1], z]) for f, z in zip(FUEGOS, (11.0, 12.5))]
TARIMA = [dict(pos=[0, -3.4, 0], size=[15.4, 3.0, 4.4], color="#7f1d1d", name="tarima"), dict(pos=[0, -1.86, 4.0], size=[15.6, 0.1, 0.4], color="#facc15", name="borde")]


def TODOS(show=None):
    q = [("esqueleto", MV, 5.3, -3.0, 4.4, 4.0), ("gucci_morty", MV, 2.6, -3.0, 4.2, 5.4), ("medidor", MV, -0.1, -3.0, 5.0, 2.9), ("folk", MF, -2.9, -3.0, 4.4, 4.2),
         ("jimothy", MF, -5.9, -3.0, 4.4, 2.8), ("patryk", MV, -6.7, 0.6, 0, 5.2), ("auto", MV, 7.4, 0.4, 0, 3.6)]
    return TARIMA + [fn(m, x, y, z, s, m, **(dict(show=show[j]) if show else {})) for j, (m, fn, x, y, z, s) in enumerate(q)]


B = [
    # 0 gancho: desaparecen uno por uno alrededor de Pacu
    dict(PLAZA, place={"pacu": [0, 2.6, 0]}, props=[TORRE, CAMPANA(((0, 5, 26),)), MV("esqueleto", 5.0, 1.6, 0, 4.4, hide=0.35), MV("gucci_morty", 3.3, 0.6, -0.2, 6.6, hide="w4"), MV("aplauso", -3.2, 0.8, 0, 6.2, hide="w5 + 0.25"), MV("patryk", -6.0, -1.0, 0, 6.4, hide="w7")],
         do=[F("pacu", "shock"), D("pacu", "hop", 0.35), PUF(0.35, 5.0, 2.2), PUF("w4", 3.3, 1.2), PUF("w5 + 0.25", -3.2, 1.2), PUF("w7", -5.6, 0), D("pacu", "look", "w4", turn=-35), D("pacu", "look", "w5 + 0.25", turn=35), F("pacu", "scream", "w7"), D("pacu", "pose", "w7", pose="hands_on_head", keep=True, face="scream")],
         frames=[FR("plaza", 0, 1.6, 1.3, 12.4, 8.4)], shots=[W(0, "plaza", amount=0.7, kick=0.35), W("w7", "pacu", "close", punch="w8")], sfx=[["campana", 0.0, 0.9], ["thud", 0.35, 0.8]]),
    # 1 todos mis vecinos son memes
    dict(PLAZA, place={}, props=[TORRE, CAMPANA(((0, 4, 18),)), MV("esqueleto", 3.6, 0.4, 0, 4.6), MV("gucci_morty", 1.3, -0.4, -0.2, 6.6), MV("patryk", -0.9, -0.2, 0, 6.2), MF("folk", -3.5, 0.4, 0, 4.8)],
         frames=[FR("vecinos", -0.3, 0.4, 1.5, 13.8, 8.4)], shots=[W(0, "vecinos", az=-8, amount=0.6)]),
    # 2 soy Pacu, me mudé con mi abuela
    dict(CALLE, not_shown={"mud": "falso aviso: mudé = mudanza"}, place={"pacu": [-2.0, 2.4, 0], "abuela": [2.2, 1.8, 0]}, props=[P("moving_box", 5.4, 0.8, n="caja"), P("moving_box", 5.4, 0.8, 1.8, n="caja2", yaw=12), P("moving_box", -5.2, 0.8, n="caja3", yaw=-15)],
         do=[D("pacu", "wave", 0.05), F("pacu", "happy"), F("abuela", "joy"), D("abuela", "wave", "w5")], shots=[W(0, "pacu", az=8), W("w4", ["pacu", "abuela"], az=-10)]),
    # 3 los únicos normales
    dict(PLAZA, place={"pacu": [1.6, 2.6, 0], "abuela": [-1.6, 2.6, 0]}, props=[MV("aplauso", 4.2, 0.0, 0, 6.2), MV("gucci_morty", 0, -1.6, -0.2, 7.0), MV("esqueleto", -4.8, -0.4, 0, 4.6)],
         do=[F("pacu", "blank"), F("abuela", "blank"), D("pacu", "look", "w2", turn=-30), D("abuela", "look", "w2", turn=30)], frames=[FR("normales", 0, 1.6, 0, 11.0, 8.0)], shots=[W(0, "normales")]),
    # 4 la regla: el reloj
    dict(PLAZA, place={"pacu": [2.6, 1.0, 180], "abuela": [-2.6, 1.0, 180]}, props=[P("reloj_torre_antes", 0, -7.0, n="reloj", hide="w4"), P("reloj_torre", 0, -7.0, n="reloj2", show="w4"), CAMPANA((("w7", 2.6, 34),)), MF("pollito", -4.3, 1.2, 0, 2.8, hide="w9")],
         signs=[dict(text="12:00", pos=[0, -2.9, 13.7], show="w5", hide="w7", color="#facc15", size=0.75)], do=[PUF("w9", -4.3, 2.0, 1.6), F("pacu", "worried"), D("pacu", "look", 0.1, nod=-18), D("abuela", "look", 0.1, nod=-18), D("pacu", "look", "w9", turn=-40)],
         frames=[FR("reloj cerca", 0, -3.6, 7.6, 6.6, 6.4), FR("campana", 0, -3.4, 14.4, 7.4, 7.4), FR("torre", 0, -4, 1.0, 10.4, 19)], shots=[W(0, "torre", amount=0.6), W("w4", "reloj cerca", punch="w5"), W("w7", "campana", az=6, kick="w8"), W("w9", "torre", az=8)], sfx=[["metal", "w4", 0.6], ["campana", "w8", 0.55]]),
    # 5 enero: esqueleto
    dict(CALLE, place={"pacu": [3.1, 1.6, 20]}, signs=[MES("ENERO", show="w1", hide="i - 0.05")], props=[MV("esqueleto", -1.3, 0.8, 0, 5.2, "esqueleto", hide="i"), MV("esqueleto", -1.3, 0.8, 0, 5.2, "esqueleto2", show="i")],
         do=[F("pacu", "blank"), D("pacu", "look", 0.2, turn=35), F("pacu", "shock", "i + 0.3"), D("pacu", "hop", "i + 0.33"), D("pacu", "hop", "i + 0.93")], frames=[FR("todo", -0.2, 1.0, 0, 9.6, 7.6), FR("golpe", -1.3, 0.8, 0.4, 6.4, 5.4)],
         shots=[W(0, "todo", kick=0.05), W("i - 0.05", "golpe", kick="i + 0.33")], sfx=[["metal_heavy", 0.0, 0.9], ["metal", "i + 0.33", 0.3], ["metal", "i + 0.93", 0.3]]),
    # 6 quedó el escudo
    dict(CALLE, place={"pacu": [2.6, 1.4, -25]}, signs=[MES("ENERO", sfx=None)], props=[MV("esqueleto", -1.3, 0.8, 0, 5.2, "esqueleto", hide=0.12), MF("escudo", -1.5, 1.0, 1.4, 2.1, show=0.12, path=[[0.12, -1.5, 1.0, 0, 1.4], [0.35, -1.5, 1.2, 0, 0], [0.45, -1.5, 1.2, 0, 0.35], [0.55, -1.5, 1.2, 0, 0]])],
         do=[PUF(0.12, -1.3, 1.4), F("pacu", "shock"), D("pacu", "look", 0.1, nod=14, turn=15)], frames=[FR("todo", 0.3, 1.0, 0, 8.0, 7.2)], shots=[W(0, "todo", kick=0.35)], sfx=[["metal", 0.35, 0.8]]),
    # 7 febrero: Punch
    dict(JUEGOS, place={"pacu": [3.6, 1.0, 20]}, signs=[MES("FEBRERO", c="#f472b6", hide="w4")], props=[MV("punch", 0.6, 1.4, 0, 3.9, "punch", path=[[0, 0.9, 1.4, 0, 0], ["w6 + 0.5", -2.0, 1.4, 0, 0]])],
         do=[F("pacu", "love"), D("pacu", "look", 0.2, turn=35)], frames=[FR("todo", 0.0, 1.0, 0, 10.4, 7.6), FR("cara", -0.9, 1.4, 0, 6.8, 4.8)], shots=[W(0, "todo"), W("w4", "cara")]),
    # 8 estrella
    dict(JUEGOS, place={"pacu": [2.6, 1.6, 150]}, props=[MV("punch_estrella", -0.6, 0.4, 1.0, 3.4, "estrella", path=[[0, -0.6, 0.4, 0, 0.8, 0, 2.4], [0.35, -0.8, 0.4, 0, 1.8, 0, 6.4], [1.0, -0.8, 0.0, 0, 2.6, 0, 6.8], [1.7, -0.8, -5.0, 0, 9.0, 0, 6.0]])],
         do=[PUF(0.0, -0.6, 1.2, 2.6), F("pacu", "teary"), D("pacu", "look", 0.2, nod=-20)], frames=[FR("cielo", -0.2, 0, 0.6, 8.4, 11.5)], shots=[W(0, "cielo", amount=0.4)], sfx=[["rise", 0.3, 0.5], ["sparkle", 0.05, 0.5]]),
    # 9 marzo: medidor
    dict(PLAZA, place={"pacu": [3.0, 1.6, 15]}, signs=[MES("MARZO", c="#ef4444", hide="w3")], props=[MV("medidor", -1.2, 0.6, 1.0, 4.4, "medidor", hide="i"), MV("medidor", -1.2, 0.6, 1.0, 4.4, "medidor2", show="i", hide="w5 + 0.35", path=[["i + %.2f" % (0.25 * j), -1.2, 0.6, (-1) ** j * 4, 0.25 * (j % 2)] for j in range(11)])],
         do=[F("pacu", "worried"), D("pacu", "look", 0.2, turn=35), PUF("w5 + 0.35", -1.2, 1.2, 3.2), PUF("w5 + 0.45", 0.0, 1.2, 2.2), F("pacu", "sus", "i"), D("pacu", "loop", "i", kind="dance_pump", until="w5"), F("pacu", "terror", "w5"), D("pacu", "shock", "w5 + 0.35")], frames=[FR("todo", 0.3, 1.0, 0, 8.6, 7.4), FR("aguja", -1.2, 0.6, 1.2, 6.0, 4.8)],
         shots=[W(0, "todo"), W("w3", "aguja"), W("i + 0.5", "todo", az=6), W("w5 + 0.25", "todo", kick="w5 + 0.35")], sfx=[["thud", "w5 + 0.35", 1.2], ["metal_heavy", "w5 + 0.35", 0.5]]),
    # 10 abril: saxofones que nadie ve
    dict(CALLE, place={"pacu": [1.9, 2.0, 0], "abuela": [-1.9, 2.0, 0]}, signs=[MES("ABRIL", c="#fbbf24", hide="i")], do=[F("pacu", "blank"), F("abuela", "blank"), F("pacu", "shock", "w3"), F("abuela", "joy", "i"), D("abuela", "loop", "i", kind="dance_disco"), D("pacu", "look", "w3", turn=35), D("pacu", "look", "i + 0.2", turn=-40), F("pacu", "joy", "i + 0.8"), D("pacu", "loop", "i + 0.8", kind="dance_pump")],
         frames=[FR("todo", 0, 1.6, 0, 8.2, 7.4)], shots=[W(0, "todo"), W("i", "abuela", az=-8), W("i + 0.8", "todo", az=8)]),
    # 11 y de golpe, silencio
    dict(CALLE, place={"pacu": [1.9, 2.0, 0], "abuela": [-1.9, 2.0, 0]}, do=[F("pacu", "worried"), F("abuela", "joy"), D("abuela", "loop", 0, kind="dance_disco", until="w7 - 0.1"), D("pacu", "look", 0.05, turn=45), D("pacu", "look", "w2", turn=-45), F("abuela", "blank", "w7 - 0.1"), F("pacu", "blank", "w7 - 0.1"), D("pacu", "look", "w7", turn=0)],
         frames=[FR("todo", 0, 1.6, 0, 8.2, 7.4)], shots=[W(0, "todo", az=-6), W("w7 - 0.1", ["pacu", "abuela"], amount=0.2)]),
    # 12 mayo: Folk Valley
    dict(PLAZA, place={"pacu": [3.2, 1.6, 15]}, signs=[MES("MAYO", c="#4ade80", hide="w5")], props=[MF("folk", -1.2, 1.0, 0, 6.3, "folk", path=[[0, -1.2, 1.0, 0, 0], ["w2", -1.2, 1.0, 0, 0], ["w2 + 0.12", -1.2, 1.0, 0, 0.5], ["w2 + 0.25", -1.2, 1.0, 0, 0], ["w5", -1.2, 1.0, 14, 0], ["w5 + 0.3", -1.2, 1.0, -14, 0]] + [["i + %.2f" % (0.05 + 0.25 * j), -1.2 + 0.35 * (0, 1, 0, -1)[j % 4], 1.0, (0, 16, 0, -16)[j % 4], (0, 0.45)[j % 2]] for j in range(10)] + [["i + 2.6", -1.2, 1.0, 0, 0]])],
         do=[F("pacu", "blank"), D("pacu", "look", 0.2, turn=35), F("pacu", "love", "w5"), F("pacu", "joy", "i"), D("pacu", "loop", "i", kind="dance_pump")], frames=[FR("todo", 0.4, 1.0, 0, 9.0, 7.6), FR("pelo", -1.2, 1.0, 1.6, 5.6, 5.0)], shots=[W(0, "todo"), W("w5", "pelo", punch="w6"), W("i + 0.8", "todo", az=-6)], sfx=[["sparkle", "w6", 0.4], ["cloth", "w2", 0.4]]),
    # 13 quedó la peluca
    dict(PLAZA, place={"pacu": [2.8, 1.6, -25]}, props=[MF("folk", -1.2, 1.0, 0, 6.3, hide=0.12), MF("peluca", -1.2, 1.1, 4.4, 1.9, show=0.12, path=[[0.12, -1.2, 1.1, 0, 4.4], [0.75, -1.0, 1.1, 10, 1.9], [1.2, -1.3, 1.1, -10, 0.0]])],
         do=[PUF(0.12, -1.2, 1.6), F("pacu", "shock"), D("pacu", "look", 0.6, nod=16, turn=15)], frames=[FR("todo", 0.3, 1.0, 0, 8.0, 7.2)], shots=[W(0, "todo", kick=0.12)], sfx=[["cloth", 1.2, 0.5]]),
    # 14 junio: Glorp
    dict(CALLE, place={"pacu": [3.7, 1.2, 20]}, signs=[MES("JUNIO", c="#a3e635", hide="w5")], props=[MV("glorp_repitan", -1.1, -0.6, 2.35, 4.3, "glorp0", hide="i"), MV("glorp_repitan", -1.1, -0.6, 2.35, 4.3, "glorp", show="i", hide="i + 3.17"), MV("glorp_golpe", -1.7, -0.6, 2.45, 4.8, "glorp2", show="i + 3.17"), MESA("i + 4.37"), TAZA],
         do=[F("pacu", "blank"), D("pacu", "look", 0.2, turn=38), F("pacu", "worried", "i + 3.17"), F("pacu", "terror", "i + 4.37"), D("pacu", "pose", "i + 4.37", pose="both_arms_up", keep=True)],
         frames=[FR("todo", 0.35, 1, 0, 10.6, 7.4), FR("cara", -1.0, -0.6, 3.5, 5.4, 4), FR("golpe", 0.35, 1, 0, 9.8, 7.4)],
         shots=[W(0, "todo"), W("w5", "cara"), W("i", "todo"), W("i + 1.5", "cara"), W("i + 3.17", "golpe", kick="i + 4.37")], sfx=[["bodyfall", "i + 4.35", 1.6], ["hit_soft", "i + 4.35", 1.6], ["wood_knock", "i + 4.35", 1.4], ["metal", "i + 4.82", 0.5]]),
    # 15 el reloj se lo saltó
    dict(PLAZA, place={"pacu": [3.4, 1.4, 170]}, props=[P("reloj_torre", 0, -7.0, n="reloj", path=[[0, 0, -7, 0, 0], ["w3", 0, -7, 0, 0], ["w3 + 0.12", 0, -7, 3, 1.0], ["w3 + 0.26", 0, -7, -3, 0], ["w3 + 0.36", 0, -7, 2, 0.4], ["w3 + 0.46", 0, -7, 0, 0], ["w5", 0, -7, 0, 0], ["w6 + 0.2", 0, -7, 0, 3.0], ["w6 + 0.45", 0, -7, 0, 0]]), CAMPANA(extra=[(0, 0, 0), ("w3", 0, 0), ("w3 + 0.12", 1.0, 20), ("w3 + 0.26", 0, -20), ("w3 + 0.36", 0.4, 14), ("w3 + 0.46", 0, -8), ("w3 + 0.7", 0, 0), ("w5", 0, 0), ("w6 + 0.2", 3.0, 30), ("w6 + 0.45", 0, -34), ("w6 + 0.75", 0, 28), ("w6 + 1.05", 0, -18), ("w6 + 1.35", 0, 8)])],
         do=[F("pacu", "shock"), D("pacu", "look", 0.1, nod=-18)], frames=[FR("torre", 0.4, -4, 1.0, 10.4, 19)], shots=[W(0, "torre", kick="w6 + 0.45")], sfx=[["boing", "w3", 0.6], ["boing", "w6", 0.6], ["thud", "w6 + 0.45", 1.0]]),
    # 16 julio: Jimothy rodando
    dict(JUEGOS, place={"pacu": [2.9, 0.2, 10]}, signs=[MES("JULIO", c="#38bdf8", hide="w3")], props=[MF("jimothy", -1.0, 1.6, 0, 3.8, hide="w6", path=[[0, -1.0, 1.6, 0, 4.5], [0.3, -1.0, 1.6, 0, 0], [0.45, -1.0, 1.6, 8, 1.1], [0.62, -1.0, 1.6, 0, 0], [0.72, -1.0, 1.6, -4, 0.3], [0.82, -1.0, 1.6, 0, 0], ["w5", -1.0, 1.6, 0, 0], ["w5 + 0.14", -1.0, 1.6, 7, 0.5], ["w5 + 0.3", -1.0, 1.6, 0, 0]]), MV("jimothy_rueda", -1.0, 1.6, -0.6, 5.0, "rueda", show="w6", path=[["w6", -1.0, 1.6, 0, -0.6], ["w7 + 0.55", -8.0, 1.6, 0, -0.6]])],
         do=[F("pacu", "love"), D("pacu", "look", 0.2, turn=35), F("pacu", "shock", "w6")], frames=[FR("todo", 0.4, 1.0, 0, 8.8, 7.4), FR("cara", -1.0, 1.6, 0.2, 5.0, 4.0)], shots=[W(0, "todo"), W("w3", "cara"), W("w5 + 0.1", "todo")], sfx=[["boing", "w6", 0.5], ["whoosh", "w7", 0.6]]),
    # 17 agosto: Gucci Morty
    dict(CALLE, place={"pacu": [2.3, 1.0, 20]}, signs=[MES("AGOSTO", c="#fb923c", hide="w4")], props=[MV("gucci_morty", -1.3, 1.2, -0.22, 6.6, "morty", hide="i - 0.42"), MV("gucci_morty", -1.3, 1.2, -0.22, 6.6, "morty2", show="i - 0.42")],
         do=[F("pacu", "blank"), D("pacu", "look", 0.2, turn=35), F("pacu", "sus", "i")], frames=[FR("todo", 0.45, 1, 0, 7.4, 7.0), FR("cara", -1.4, 1.2, 3.5, 3.0, 2.8), FR("pies", -1.35, 1.2, -1.3, 1.9, 1.7, 1.0)],
         shots=[W(0, "todo"), W("w4", "cara"), W("i - 0.42", "pies"), W("i + 1.5", "todo", az=-6)]),
    # 18 zapatillas
    dict(CALLE, place={"pacu": [2.3, 1.0, 20]}, props=[MV("gucci_morty", -1.3, 1.2, -0.22, 6.6, "morty", hide=0.12), MF("gucci_zapas", -1.3, 1.2, -0.22, 6.6, "zapatillas", show=0.12)],
         do=[PUF(0.12, -1.3, 1.6), F("pacu", "shock"), D("pacu", "look", 0.05, turn=35), D("pacu", "look", 0.5, turn=35, nod=16)], frames=[FR("todo", 0.45, 1, 0, 7.4, 7.0), FR("pies", -1.35, 1.2, -1.3, 1.9, 1.7, 1.0)], shots=[W(0, "todo", kick=0.12), W("w3", "pies")]),
    # 19 septiembre: el auto detrás del poste
    dict(CALLE, place={"pacu": [2.6, 1.4, 20]}, signs=[MES("SEPTIEMBRE", x=-1.0, y=2.2, z=9.6, c="#2dd4bf", hide="w13")], props=[MV("auto", -3.8, 0.4, 0, 4.8, "auto", path=[[0, -4.6, 0.4, 0, 0], ["w8", -4.2, 0.4, 0, 0], ["w8 + 0.12", -4.2, 0.4, 0, 0.3], ["w8 + 0.24", -4.2, 0.4, 0, 0], ["w10", -4.0, 0.4, 0, 0], ["w13", -0.5, 0.4, 0, 0]]), P("poste", -0.5, 1.6)],
         do=[F("pacu", "blank"), D("pacu", "look", 0.2, turn=40), F("pacu", "sus", "w14")], frames=[FR("todo", -1.0, 1.0, 0, 11.4, 8.2), FR("poste cerca", -0.5, 1.0, 0, 5.4, 5.0)], shots=[W(0, "todo"), W("w13", "poste cerca")], sfx=[["whoosh", "w10", 0.5]]),
    # 20 casi funciona
    dict(CALLE, place={"pacu": [3.0, 1.4, 20]}, props=[MV("auto", -0.5, 0.4, 0, 4.8, "auto", hide="w1 + 0.15"), P("poste", -0.5, 1.6)], do=[F("pacu", "sus"), D("pacu", "look", 0, turn=35), PUF("w1 + 0.15", -0.5, 1.9, 2.4), F("pacu", "shock", "w1 + 0.15")],
         frames=[FR("todo", 0.6, 1.0, 0, 8.0, 7.4)], shots=[W(0, "todo", kick="w1 + 0.15")]),
    # 21 octubre: el gato que aplaude
    dict(PLAZA, place={"pacu": [3.4, 1.0, 20]}, signs=[MES("OCTUBRE", c="#fb923c", hide="i")], props=[MF("pollito", 0.9, 2.6, 0, 2.2, hide="w8"), MV("aplauso", -1.5, 1.4, -0.05, 6.5, "gato", hide="i"), MV("aplauso", -1.5, 1.4, -0.05, 6.5, "gato2", show="i")],
         do=[F("pacu", "blank"), D("pacu", "look", 0.2, turn=35), PUF("w8", 0.9, 3.0, 1.4), F("pacu", "shock", "w8"), F("pacu", "sus", "i")], frames=[FR("todo", 0.4, 1, 0, 9.0, 7.4), FR("cara", -1.5, 1.4, 1.7, 5.0, 4.6)], shots=[W(0, "todo"), W("i", "cara"), W("i + 1.5", "todo")]),
    # 22 hasta que le tocó a él
    dict(PLAZA, place={"pacu": [3.0, 1.0, 20]}, props=[MV("aplauso", -1.5, 1.4, -0.05, 6.5, "gato", seek=2.8, hide="w5")], do=[F("pacu", "worried"), D("pacu", "look", 0.05, turn=35), PUF("w5", -1.5, 1.9), F("pacu", "shock", "w5")],
         frames=[FR("todo", 0.4, 1, 0, 8.4, 7.4)], shots=[W(0, "todo", kick="w5")]),
    # 23 noviembre: Huss
    dict(CALLE, place={"pacu": [2.9, 0.4, 20], "huss": [-1.3, 1.0, 0]}, signs=[MES("NOVIEMBRE", c="#60a5fa", hide="i")], props=[P("basketball", 0, 2.3, 1.15, n="pelota", path=PH)],
         do=[F("pacu", "blank"), D("pacu", "look", 0.2, turn=35), F("huss", "smug"), D("huss", "dribble", 0, times=GH, until=VH), D("huss", "vanish", VH), F("pacu", "shock", VH + 0.1)] + [q for t in GH[3:] for q in (F("huss", "joy", t - 0.03), F("huss", "smug", t + 0.09))],
         frames=[FR("todo", 0.55, 1, 0, 8.6, 6.8), FR("huss cerca", -1.3, 1.5, 0.1, 5.4, 5.9)], shots=[W(0, "todo"), W("i", "huss cerca"), W("i + 1.7", "todo")], sfx=[["hit_soft", t, 0.6] for t in GH] + [["hit_soft", VH + 0.32, 0.9]]),
    # 24 la pelota pica sola
    dict(CALLE, place={"pacu": [2.9, 0.4, 20]}, props=[P("basketball", -2.5, 2.4, 0, n="pelota", path=[[0, -2.5, 2.4, 0, 0], [0.24, -1.8, 2.4, 0, 1.6], [0.48, -1.1, 2.4, 0, 0], [0.68, -0.6, 2.4, 0, 1.0], [0.88, 0.0, 2.4, 0, 0], [1.02, 0.4, 2.4, 0, 0.4], [1.16, 0.7, 2.4, 0, 0], [2.0, 2.0, 2.4, 90, 0]])],
         do=[F("pacu", "shock"), D("pacu", "look", 0, turn=35), D("pacu", "look", 0.9, turn=8, nod=22), F("pacu", "teary", 1.0)], frames=[FR("todo", 0.6, 1, 0, 8.0, 6.8)], shots=[W(0, "todo", az=4)], sfx=[["hit_soft", 0.48, 0.8], ["hit_soft", 0.88, 0.6], ["hit_soft", 1.16, 0.4]]),
    # 25 diciembre: Patryk
    dict(PLAZA, place={"pacu": [2.7, 1.8, 15]}, signs=[MES("DICIEMBRE", c="#f87171", hide="i")], props=[TORRE, CAMPANA(((0, 5, 7),)), MV("patryk", -1.6, 1.4, 0, 6.2, "conejo")], do=[F("pacu", "worried"), D("pacu", "look", 0.2, turn=35), F("pacu", "shock", "i + 0.1")],
         frames=[FR("todo", 0.4, 1, 0, 8.4, 8.0), FR("cara", -1.6, 1.4, 2.0, 4.6, 4.2)], shots=[W(0, "todo"), W("i", "cara", punch="i + 0.2")]),
    # 26 no me olvides
    dict(PLAZA, place={"pacu": [2.0, 2.2, -35]}, props=[MV("patryk", -1.4, 1.4, 0, 6.2, "conejo")], do=[F("pacu", "teary"), D("pacu", "look", 0, turn=0)], frames=[FR("todo", 0.2, 1.4, 0, 7.0, 7.2)], shots=[W(0, "todo", amount=0.5), W("w6", "pacu", "close", az=-14)]),
    # 27 faltaba una campanada
    dict(PLAZA, place={}, props=[P("reloj_torre", 0, -7.0, n="reloj", path=[[0, 0, -7, 0, 0]] + [["w2 + %.2f" % (0.06 * j), 0, -7, (-1) ** j * 0.9, 0] for j in range(1, 14)]), CAMPANA((("w2", 2, 14),))], frames=[FR("campana", 0, -3.4, 8.6, 9.0, 13.0), FR("torre", 0, -4, 0, 13.5, 22)], shots=[W(0, "torre"), W("w2", "campana", amount=0.6)], sfx=[["ui_toggle", 0.1, 0.5], ["ui_toggle", 0.6, 0.5], ["ui_toggle", 1.1, 0.5]]),
    # 28 Glorp rompe la mesa
    dict(CALLE, place={"pacu": [3.9, 1.0, 20]}, props=[MV("glorp_golpe", -1.7, -0.6, 2.45, 4.8, "glorp", seek=1.08, hide=1.15), MV("glorp_tranqui", -1.4, -0.6, 2.4, 4.4, "glorp2", show=1.15, hide="w9"), MV("glorp_tranqui", -1.4, -0.8, 0.0, 4.4, "glorp3", show="w9", hide="i"), MV("glorp_tranqui", -1.4, -0.8, 0.0, 4.4, "glorp4", show="i", hide="i + 1.3"), MV("glorp_tranqui", -1.4, -0.8, 0.0, 4.4, "glorp5", show="i + 1.3", seek=2.18),
                dict(MESA("w0 + 0.12"), hide="w9"), P("mesa_rota", -1.1, 0.8, n="mesa rota", show="w9")],
         do=[F("pacu", "terror"), D("pacu", "look", 0, turn=38), D("pacu", "hop", 0.12), F("pacu", "shock", "w9"), F("pacu", "blank", "i + 1.3")], frames=[FR("todo", 0.35, 1, 0, 10.4, 7.6), FR("cara", -1.4, -0.6, 0.6, 6.0, 5.0)],
         shots=[W(0, "todo", kick=0.12), W("w5", "todo", az=6, kick="w9"), W("i", "cara"), W("i + 1.3", "todo")], sfx=[["bodyfall", 0.1, 1.4], ["wood_knock", 0.1, 1.2], ["metal_heavy", "w9", 0.7], ["wood_knock", "w9", 1.4], ["thud", "w9", 1.2]]),
    # 29 Glorp cayó de cara
    dict(CALLE, place={"pacu": [3.7, 1.0, 20]}, props=[MV("glorp_tranqui", -1.2, -0.4, 0, 4.4, "glorp", path=[[0, -1.2, -0.4, 0, 0, 0], ["w2", -1.2, -0.4, 0, 0, 0], ["w4 + 0.1", -1.2, 0.2, 0, 0.15, -84], ["w4 + 0.18", -1.2, 0.2, 0, 0.35, -78], ["w4 + 0.26", -1.2, 0.2, 0, 0.12, -86]]), P("mesa_rota", -1.2, -2.6, n="mesa rota")],
         do=[F("pacu", "shock"), D("pacu", "look", 0, turn=35), D("pacu", "hop", "w4 + 0.1")], frames=[FR("todo", 0.4, 1, 0, 9.4, 7.4)], shots=[W(0, "todo", height="high", kick="w4 + 0.1")], sfx=[["bodyfall", "w4 + 0.08", 1.6], ["thud", "w4 + 0.08", 1.2]]),
    # 30 silencio... y la abuela se rió
    dict(CALLE, place={"pacu": [2.0, 2.0, 0], "abuela": [-2.0, 2.0, 0]}, do=[F("pacu", "blank"), F("abuela", "blank"), F("abuela", "joy", "w6"), D("abuela", "pose", "w6", pose={"torso.pitch": -10, "head.nod": -14, "arms.swing": [40, 40], "arms.raise": [-18, -18]}, keep=True, face="joy"), D("abuela", "loop", "w6", kind="shake"), D("pacu", "look", "w5", turn=35), F("pacu", "shock", "w6")],
         shots=[W(0, ["pacu", "abuela"], amount=0.2), W("w6", "abuela", "close", az=6, punch="w8")]),
    # 31 alguien aplaudió
    dict(CALLE, place={"pacu": [2.6, 2.0, 0], "abuela": [6.0, 0.6, 0]}, props=[MV("aplauso", -1.6, 0.8, -0.05, 6.5, "gato", show="i"), ], do=[F("pacu", "worried"), F("abuela", "joy"), D("pacu", "look", "w3", turn=45), F("pacu", "shock", "i"), D("abuela", "look", "i", turn=35)],
         frames=[FR("todo", 0.6, 1, 0, 9.4, 7.4)], shots=[W(0, "pacu", "close", az=6), W("i", "todo", kick="i + 0.05")]),
    # 32 el gato había vuelto
    dict(CALLE, place={"pacu": [2.8, 1.6, 20]}, props=[MV("aplauso", -1.5, 1.4, -0.05, 6.5, "gato")], do=[F("pacu", "joy"), D("pacu", "look", 0, turn=35), POSE("pacu", 0.2, "joy", **ARR), D("pacu", "hop", 0.3), PUF(0.05, -1.5, 0.6, 4.2)],
         frames=[FR("cara", -1.2, 1.4, 1.2, 5.6, 5.2), FR("todo", 0.4, 1, 0, 8.6, 7.6)], shots=[W(0, "todo"), W("w3", "cara", punch="w3")], sfx=[["sparkle", 0.05, 0.6]]),
    # 33 entonces lo entendí
    dict(CALLE, place={"pacu": [0, 2.4, 0]}, signs=[dict(text="!", pos=[0, 2.4, 7.2], show="w2", color="#facc15", size=1.6)], do=[F("pacu", "blank"), F("pacu", "shock", "w2")], shots=[W(0, "pacu", "medium", az=8, punch="w2")]),
    # 34 los memes mueren cuando nadie se ríe: lo que quedó de cada uno
    dict(PLAZA, place={"pacu": [0, 1.2, 0]}, props=[TORRE, CAMPANA(((0, 6, 5),))] + RESTOS, do=[F("pacu", "teary"), D("pacu", "look", 0.2, turn=25, nod=18), D("pacu", "look", "w4", turn=-25, nod=18), D("pacu", "look", "w8", nod=0, turn=0), F("pacu", "sad", "w8")],
         frames=[FR("restos", 0, 2.0, 2.0, 9.8, 8.0), FR("piso", -2.4, 2.6, -0.5, 4.8, 2.4)], shots=[W(0, "restos", amount=0.5), W("w4", "piso", amount=0.6), W("w8", "pacu", "close")]),
    # 35 ríanse todos
    dict(PLAZA, place={"pacu": [2.1, 2.6, 0], "abuela": [-2.1, 2.6, 0]}, props=[TORRE, CAMPANA(((0, 4, 24),)), MV("aplauso", -4.9, -0.6, 0, 6.2, "gato"), MV("glorp_tranqui", 4.9, -1.0, 0, 4.4, "glorp", show="w1")], do=[F("pacu", "scream"), POSE("pacu", 0.05, "scream", **ARR), F("abuela", "joy"), F("pacu", "joy", "w3"), D("pacu", "loop", "w3", kind="shake"), D("abuela", "loop", "w1", kind="shake"), POSE("abuela", "w1", "joy", **REIR)],
         frames=[FR("todos", 0, 1.6, 2.4, 12.6, 8.8)], shots=[W(0, "pacu", "close", punch=0.1), W("w1", "todos", kick="w3")]),
    # 36 volvieron uno por uno
    dict(PLAZA, place={"pacu": [1.4, 1.8, 0], "abuela": [-2.0, 1.6, 0], "huss": [4.8, 0.8, 0]}, props=[TORRE, CAMPANA(((0, 7, 26),)), MV("aplauso", -4.6, 0.4, 0, 5.2, "gato")] + TODOS(["w1", "w2", "w4 + 0.1", "i + 0.4", "i + 1.0", "i + 1.6", "i + 2.2"]),
         do=[F("pacu", "shock"), F("abuela", "joy"), F("huss", "joy"), D("huss", "show", "i + 0.1")] + [PUF(t, x, y, 6.5 if y < 0 else 3) for t, x, y in (("w1", 5.3, -2.4), ("w2", 2.6, -2.4), ("w4 + 0.1", -0.1, -2.4), ("i + 0.4", -2.9, -2.4), ("i + 1.0", -5.9, -2.4), ("i + 1.6", -6.7, 1.2), ("i + 2.2", 7.4, 1.0))] + [F("pacu", "joy", "w4"), D("pacu", "loop", "i", kind="dance_pump"), D("abuela", "loop", "i", kind="dance_disco"), D("huss", "loop", "i + 0.2", kind="dance_up")],
         frames=[FR("izq", 2.9, 0, 1.5, 8.6, 9.0), FR("der", -3.4, 0, 1.5, 8.6, 9.0), FR("todos", 0, 0.6, 2.4, 18.0, 11.0)], shots=[W(0, "izq"), W("i + 0.35", "der"), W("i + 1.5", "todos", amount=0.6)]),
    # 37 la estrella de Punch
    dict(PLAZA, place={"pacu": [1.6, 2.0, 180], "abuela": [-1.6, 2.0, 180]}, props=[MV("punch_estrella", 0, -6.0, 13.0, 4.0, "estrella", path=[[0, 0, -6, 0, 12.0, 0, 2.6], ["w6", 0, -6, 0, 11.8, 0, 3.0], ["w6 + 0.3", 0, -6, 0, 8.6, 0, 10.4], ["w8", 0, -6, 0, 9.0, 0, 9.4], ["w9 + 0.2", 0, -6, 0, 8.4, 0, 10.8]])],
         do=[D("pacu", "look", 0, nod=-22), D("abuela", "look", 0, nod=-22), D("pacu", "puf", "w6 + 0.2", pos=[0, -5, 13.5])], frames=[FR("cielo", 0, 0, 0, 10.5, 15)], shots=[W(0, "cielo", amount=0.5)], sfx=[["sparkle", "w6 + 0.1", 0.7], ["rise", "w6", 0.4]]),
    # 38 feliz año nuevo
    dict(PLAZA, place={"pacu": [1.4, 1.8, 0], "abuela": [-2.0, 1.6, 0], "huss": [4.8, 0.8, 0]}, props=FUEGOS + [MV("aplauso", -4.6, 0.4, 0, 5.2, "gato")] + TODOS(), signs=[dict(text="¡FELIZ AÑO NUEVO!", pos=[0, -4.0, 13.0], show=0.0, color="#facc15", size=0.95)],
         do=[POSE("pacu", 0, "joy", **ARR), POSE("abuela", 0.1, "joy", **ARR), POSE("huss", 0.15, "joy", **ARR), D("pacu", "hop", 0.1), D("huss", "hop", 0.5), D("abuela", "hop", 0.8)], frames=[FR("todos", 0, 0.6, 0, 17.0, 15)], shots=[W(0, "todos", amount=0.5)], sfx=[["thud", 0.1, 0.9], ["sparkle", 0.15, 0.7], ["thud", 0.6, 0.7], ["sparkle", 0.65, 0.5]]),
    # 39 ¿qué meme salvarías?
    dict(PLAZA, place={"pacu": [1.4, 2.4, 0]}, props=FUEGOS2 + [MV("patryk", -1.8, 1.4, 0, 6.2, "conejo")], do=[F("pacu", "talk"), D("pacu", "point", 0.05, xy=[1.6, 12.0], face="happy")], frames=[FR("todo", 0, 1.6, 0, 7.2, 7.6)], shots=[W(0, "todo", amount=0.5)]),
    # 40 comentarios y suscríbete
    dict(PLAZA, place={"pacu": [2.2, 2.0, 0]}, props=FUEGOS2 + [MV("gucci_morty", -1.7, 1.2, -0.2, 6.6, "morty")], signs=[dict(text="COMENTA", pos=[0.2, 1.0, 8.9], show="w3", color="#3b82f6", size=0.6), dict(text="SUSCRÍBETE", pos=[0.2, 1.0, 7.7], show="w5", color="#ef4444", size=0.6)],
         do=[F("pacu", "joy"), D("pacu", "wave", "w3")], frames=[FR("los dos", 0, 1.6, 0, 8.2, 9.6)], shots=[W(0, "los dos")]),
    # 41 ese meme nuevo
    dict(CALLE, place={"pacu": [2.3, 2.6, 0]}, props=[MF("pacu", -1.6, 0.4, 0, 5.4, "meme nuevo", show="w1")], do=[F("pacu", "happy"), F("pacu", "worried", "w1"), D("pacu", "look", "w1", turn=40), F("pacu", "shock", "w4")], frames=[FR("todo", 0.3, 1.4, 0, 7.8, 7.4)],
         shots=[W(0, "pacu", "close", az=6), W("w1", "todo", punch="w3")], sfx=[["ui_pop", "w1", 0.7]]),
    # 42 ¿por qué tiene mi cara?
    dict(CALLE, place={"pacu": [2.3, 2.6, 0]}, props=[MF("pacu", -1.6, 0.4, 0, 5.4, "meme nuevo", path=[[0, -1.6, 0.4, 0, 0], ["w3", -1.4, 0.8, 0, 0], ["w3 + 0.1", -1.2, 1.4, 0, 0.5], ["w3 + 0.2", -1.0, 1.8, 0, 0], ["w4 + 0.1", -0.8, 2.2, 0, 0.5], ["w4 + 0.2", -0.6, 2.6, 0, 0]])], do=[F("pacu", "terror"), D("pacu", "look", 0, turn=40), F("pacu", "scream", "w4"), D("pacu", "pose", "w4", pose="hands_on_head", keep=True, face="scream")],
         frames=[FR("cara", -1.6, 0.6, 2.4, 4.6, 3.8), FR("todo", 0.6, 1.8, 0, 7.4, 7.2)], shots=[W(0, "cara", amount=0.5), W("w3", "todo", kick="w4 + 0.1")], sfx=[["boing", "w3", 0.7]]),
]


def fix(v, b0, i0):
    if isinstance(v, dict):
        return {k: (v[k] if k in ("text", "name") else fix(v[k], b0, i0)) for k in v}
    if isinstance(v, (list, tuple)):
        return [fix(x, b0, i0) for x in v]
    if isinstance(v, float):
        return round(v, 3)
    if isinstance(v, str):
        m = re.fullmatch(r"i(?:\s*([+-])\s*([\d.]+))?((?:\s*[+-]\s*[\d.]+)?)", v)
        m2 = re.fullmatch(r"(i|w\d+)((?:\s*[+-]\s*[\d.]+){1,3})", v)
        if v == "i" or m2:
            off = sum(float(x.replace(" ", "")) for x in re.findall(r"[+-]\s*[\d.]+", v))
            base = v.split()[0]
            return round(i0 - b0 + off, 3) if base == "i" else ("%s %s %.3f" % (base, "-" if off < 0 else "+", abs(off)) if off else base)
    return v


assert len(B) == len(lines), (len(B), len(lines))
inv = {v: k for k, v in NOM.items()}
for j, b in enumerate(B):                                         # cada mes, una casa de otro color; antes de las 12 es de dia
    b["set"] = CALLES.get(j, b["set"])
    if j < 4:
        b["look"] = "pueblo_dia"
beats = []
for j, (b, ln) in enumerate(zip(B, lines)):
    pl = b["place"]
    for w in ("pacu", "abuela", "huss"):                          # los que no actúan quedan fuera de la vista solo si hacen falta
        if any(d["who"] == w for d in b.get("do", [])) and w not in pl:
            raise SystemExit("falta %s en la escena %d" % (w, j))
    beats.append(dict(fix(b, t0s[j], ins[inv[j]][0] if j in inv else 0.0), text=ln))
json.dump(dict(cast=cast, belly=False, wear={"huss": [["gorro_huss", "Head"]]}, beats=beats), open(clip + "/plan.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
print(len(beats), "escenas", {k: (v, round(I(k), 2)) for k, v in NOM.items()})
