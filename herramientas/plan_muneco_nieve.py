# Puesta en escena (plan.json) del Short "TU MUÑECO DE NIEVE TE ROBA EL LUGAR".
# Uso (desde town-story-engine): python3 ../herramientas/plan_muneco_nieve.py bounce/clips/muneco_nieve
import json
import re
import sys

clip = sys.argv[1]
text = open(clip + "/script.txt", encoding="utf8").read()
sents = [s.strip() for s in re.findall(r'[^.!?:]+[.!?:"]*', text) if s.strip()]


def SH(at, on, size="medium", height="chest", az=0, **k):
    return dict(at=at, on=on, size=size, height=height, az=az, **k)


def WS(at, on, size="medium", height="chest", az=0, **k):       # ángulo fijo del mundo (la cámara queda del lado +y)
    return SH(at, on, size, height, az, world_az=True, **k)


def FR(name, x, y, z=0.0, w=3.0, h=5.0, d=3.0):
    return dict(name=name, pos=[x, y, z], size=[w, d, h])


def D(who, do, at=0, **k):
    return dict(who=who, do=do, at=at, **k)


def F(who, face, at=0):
    return D(who, "face", at, face=face)


def SIT(who, seat, face="joy", **k):
    return D(who, "sit", 0, on=seat, ready=True, face=face, **k)


def OV(name, at, gain=0.6):
    return ["openverse/ov_" + name, at, gain]

def M(id, at, opts, scale=1.1, **k):                             # el muñeco de nieve
    return dict(id=id, at=at, style="muneco:" + opts, scale=scale, **k)


def ABR(*who):                                                  # todos con abrigo
    it = [["abrigo", "Torso", 0, "end"], ["manga", "Left Arm", 0, "end"], ["manga", "Right Arm", 0, "end"]]
    return {w: list(it) for w in who}


def P(name, x, y, z=0, **k):
    return dict(prop=name, name=k.pop("n", name), pos=[x, y, z], **k)


DIA = dict(set="patio_nieve", life=[0, 0])
NOCHE = dict(set="patio_nieve", life=[0, 0], look="noche_nieve")
CENA = dict(set="cena_navidad", life=[0, 0])
OSC = dict(set="cena_navidad", life=[0, 0], look="cena_oscura")
SILLA = [0, -9.3, 0]                                             # la silla del medio, detrás de la mesa
MZ = 0.9
VENT = P("ventana_abierta", 0, -12.35, 4.0, n="ventana")
FRIO = {"arms.swing": [62, 62], "arms.raise": [-16, -16], "torso.pitch": 8, "head.nod": 6}
PLATOS = [P("helado", 1.4, -4.4, 3.08, n="copa1"), P("helado", -2.6, -4.4, 3.08, n="copa2")]


def TODOS(face="joy"):
    return [SIT("vec", "chair1", face, recline=0), SIT("pacu", "chair2", face, recline=0), SIT("abuela", "chair4", face, recline=0), SIT("nora", "chair5", face, recline=0)]


B = [
    # 0 gancho: el muñeco se le tira encima al vecino y le arranca la bufanda
    dict(DIA, place={"vec": [2.3, 2.2, 0]}, prendas={"vec": [["bufanda", "Torso", 0, "w7"]]},
         turkeys=[M("a", [-5.2, -1.2, -45], "garra", hide="w7", walk=[[0, -1.2, 1.3]], speed=5.5), M("b", [-1.2, 1.3, -22], "garra:bufanda", show="w7")],
         do=[F("vec", "terror"), D("vec", "hop", 0.0), D("vec", "look", 0.1, turn=30), F("vec", "scream", "w7"), D("vec", "pose", "w7", pose="hands_on_head", keep=True, face="scream")],
         frames=[FR("robo", 0.6, 1.6, 0, 7.4, 7.6)], shots=[WS(0, "prop:robo", "medium", "chest", 8, amount=0.5, kick=0.15), WS("w6", "prop:robo", "medium", "chest", -14, punch="w7")],
         sfx=[["thud", 0.05, 0.7], OV("shriek_0", 0.05, 0.3), ["cloth", "w7", 0.8], ["whoosh", "w7", 0.7]]),
    # 1 en Nochebuena te roba el lugar
    dict(CENA, place={"vec": [6.0, 0.6, 150], "nora": [4, -10, 0], "nene": [-4, -10, 0]}, turkeys=[M("a", SILLA, "mesa:bufanda", z=MZ)], props=PLATOS,
         do=[SIT("nora", "chair4", "shock", recline=0), SIT("nene", "chair2", "terror", recline=0), F("vec", "shock"), D("vec", "point", 0.3, xy=[0, -9]), D("nora", "look", 0.1, turn=30), D("nene", "look", 0.1, turn=-30)],
         frames=[FR("mesa", 0, -8, 2.6, 11.0, 6.4), FR("cara", 0, -9, 3.6, 4.6, 5.4)], shots=[WS(0, "prop:mesa", "medium", "chest", -8), WS("w3", "prop:cara", "medium", "chest", 8, punch="w5")], sfx=[OV("sting_0", "w3", 0.35)]),
    # 2 y el mío ya tiene mi gorro
    dict(DIA, place={"pacu": [2.6, 2.4, 0]}, turkeys=[M("a", [-1.9, 0.6, -10], "quieto:gorro")], frames=[FR("los dos", 0.5, 1.6, 0, 8.0, 7.4)],
         do=[F("pacu", "shock"), D("pacu", "point", 0.1, xy=[-1.9, 0.6]), F("pacu", "terror", "w4"), D("pacu", "pose", "w5", pose="hands_on_head", keep=True, face="terror")],
         shots=[WS(0, "prop:los dos", "medium", "chest", -10, kick="w6")], sfx=[["boing", "w6", 0.5]]),
    # 3+4 soy Pacu, me mudé con mi abuela
    dict(DIA, merge=2, not_shown={"mud": "falso aviso: mudé = mudanza"}, place={"pacu": [-2.0, 2.4, 0], "abuela": [2.2, 1.8, 0]},
         props=[P("moving_box", 5.4, 0.8, n="caja"), P("moving_box", 5.4, 0.8, 1.8, n="caja2", yaw=12), P("moving_box", -5.2, 0.8, n="caja3", yaw=-15)],
         do=[D("pacu", "wave", 0.05), F("pacu", "happy"), F("abuela", "joy"), D("abuela", "wave", "w4"), F("pacu", "joy", "w3")],
         shots=[SH(0, "pacu", "medium", az=10), WS("w2", ["pacu", "abuela"], "medium", "chest", -12)]),
    # 5 casi no tengo ropa
    dict(DIA, place={"pacu": [0, 2.4, 0]}, do=[D("pacu", "pose", 0, pose=FRIO, keep=True, face="worried"), D("pacu", "loop", 0, kind="shake"), D("pacu", "look", "w3", nod=22)],
         shots=[WS(0, "pacu", "medium", "ground", 14)], sfx=[["boing", "w4", 0.35]]),
    # 6+7 la regla: no dejes de mirarlo
    dict(DIA, merge=2, place={"pacu": [2.8, 3.4, -140]}, turkeys=[M("a", [-1.4, -2.0, -20], "quieto:gorro")], signs=[dict(text="NO DEJES DE MIRARLO", pos=[0.2, -1.0, 9.0], show="w5", color="#ef4444", size=0.62)],
         do=[F("pacu", "blank"), D("pacu", "look", 0, turn=0)], frames=[FR("ojos", 0.4, 0.4, 0, 9.0, 10.0)],
         shots=[WS(0, "prop:ojos", "medium", "chest", -6), SH("w7", "pacu", "close", az=10)], sfx=[["ding", "w5", 0.5]]),
    # 8 si parpadeas, se acerca
    dict(DIA, place={"pacu": [2.6, 3.0, -8]}, turkeys=[M("a", [-3.8, -5.2, -20], "quieto:gorro", hide="w2"), M("b", [-1.4, 1.2, -20], "garra:gorro", show="w2")],
         do=[F("pacu", "blank"), F("pacu", "sleep", "w1"), F("pacu", "terror", "w2 + 0.1"), D("pacu", "shock", "w2 + 0.1")], frames=[FR("cerca", 0.5, 1.6, 0, 8.4, 7.8)],
         shots=[WS(0, "prop:cerca", "medium", "chest", -4, kick="w2")], sfx=[["ui_toggle", "w1", 0.5], ["thud", "w2", 0.9]]),
    # 9 el vecino parpadeó
    dict(DIA, place={"vec": [2.4, 2.6, 0]}, prendas={"vec": [["bufanda", "Torso", 0, "end"], ["bota", "Left Leg", 0, "end"], ["bota", "Right Leg", 0, "end"]]}, turkeys=[M("a", [-3.6, -4.6, -20], "quieto")],
         do=[F("vec", "blank"), F("vec", "sleep", "w2 + 0.2")], frames=[FR("vecino", 0.4, 1.0, 0, 8.4, 7.4)], shots=[WS(0, "prop:vecino", "medium", "chest", -6, amount=0.4)], sfx=[["ui_toggle", "w2 + 0.2", 0.5]]),
    # 10-12 zas, la bufanda; parpadeó otra vez
    dict(DIA, merge=3, place={"vec": [2.4, 2.6, 0]}, prendas={"vec": [["bota", "Left Leg", 0, "end"], ["bota", "Right Leg", 0, "end"]]}, turkeys=[M("a", [-1.9, -1.6, -20], "garra:bufanda")],
         do=[F("vec", "shock"), D("vec", "pose", 0.05, pose="hands_on_head", keep=True, face="shock"), D("vec", "look", "w3", nod=20), F("vec", "blank", "w5"), F("vec", "sleep", "w6")], frames=[FR("vecino", 0.4, 1.4, 0, 8.4, 7.4)],
         shots=[WS(0, "prop:vecino", "medium", "chest", 8, kick=0.1), SH("w5", "vec", "close", az=-8)], sfx=[["cloth", 0, 0.9], ["thud", 0.05, 0.8], ["ui_toggle", "w6", 0.5]]),
    # 13+14 zas, las botas
    dict(DIA, merge=2, place={"vec": [2.4, 2.6, 0]}, props=[P("bota", -0.2, 3.2, n="botas"), P("bota", -1.6, 3.5, n="bota2", yaw=20)], turkeys=[M("a", [-1.5, 0.9, -20], "garra:bufanda")],
         do=[F("vec", "terror"), D("vec", "hop", 0.1), D("vec", "loop", 0.2, kind="shake"), D("vec", "look", "w3", nod=26)], frames=[FR("vecino", 0.4, 1.8, 0, 8.4, 7.4), FR("pies", 1.4, 2.8, 0, 6.2, 4.2)],
         shots=[WS(0, "prop:vecino", "medium", "chest", -10, kick=0.1), WS("w2", "prop:pies", "medium", "high", 12)], sfx=[["cloth", 0, 0.9], ["thud", 0.05, 0.9]]),
    # 15+16 a la tercera faltaba el vecino
    dict(DIA, merge=2, place={"vec": [2.4, 2.6, 0]}, props=[P("bota", 1.6, 3.0, n="bota", yaw=-30)], turkeys=[M("a", [-0.9, 1.8, -30], "garra:bufanda", hide="w3")],
         do=[F("vec", "terror"), F("vec", "sleep", "w1"), D("vec", "hide", "w3")], frames=[FR("lugar", 0.8, 2.2, 0, 7.4, 7.4)],
         shots=[WS(0, "prop:lugar", "medium", "chest", 6), WS("w3", "prop:lugar", "medium", "high", -8, kick="w3")], sfx=[OV("heartbeat_0", 0, 0.4), ["whoosh", "w3", 0.8], OV("creak_1", "w5", 0.4)]),
    # 17 cenando con su familia
    dict(CENA, place={"nora": [4, -10, 0], "nene": [-4, -10, 0], "zoe": [8, -10, 0]}, turkeys=[M("a", SILLA, "mesa:bufanda", z=MZ)], props=PLATOS,
         do=[SIT("nora", "chair4", "happy", recline=0), SIT("nene", "chair2", "happy", recline=0), SIT("zoe", "chair5", "joy", recline=0), D("nora", "look", "w6", turn=35), F("nora", "worried", "w8"), D("nene", "look", "w6", turn=-35), F("nene", "terror", "w9")],
         frames=[FR("mesa", 1.4, -8, 2.4, 12.0, 6.6), FR("cara", 0, -9, 3.6, 4.6, 5.4)], shots=[WS(0, "prop:mesa", "medium", "chest", 10), WS("w7", "prop:cara", "medium", "chest", -8, amount=0.5)], sfx=[["plate", 0.3, 0.4], OV("sting_1", "w8", 0.35)]),
    # 18 y muy frío
    dict(CENA, place={"nora": [4, -10, 0], "nene": [-4, -10, 0]}, turkeys=[M("a", SILLA, "mesa:bufanda", z=MZ)], props=PLATOS,
         do=[SIT("nora", "chair4", "pain", recline=0), SIT("nene", "chair2", "pain", recline=0), D("nene", "loop", 0, kind="shake"), D("nora", "loop", 0, kind="shake")], frames=[FR("mesa", 0, -8, 2.4, 10.0, 6.0)],
         shots=[WS(0, "prop:mesa", "medium", "chest", -6)]),
    # 19 miré por la ventana
    dict(CENA, place={"pacu": [0.9, 3.0, 0]}, props=[P("marco_ventana", 0, 4.6, n="marco")], frames=[FR("ventana", 0, 4.6, 0.6, 7.4, 6.8, 1.0)], do=[F("pacu", "worried"), D("pacu", "look", 0.4, turn=-12, nod=4)],
         shots=[WS(0, "prop:ventana", "medium", "chest", 0, amount=0.4)]),
    # 20 estaba en el jardín
    dict(NOCHE, place={}, turkeys=[M("a", [0, 0.6, 0], "quieto:gorro", scale=1.15)], frames=[FR("muñeco", 0, 0.6, 0, 6.4, 8.2), FR("jardín", 0, 0, 0, 16, 11)],
         shots=[WS(0, "prop:jardín", "medium", "chest", 8, move="push", amount=0.6)], sfx=[OV("whoosh_dark_0", 0, 0.4)]),
    # 21 estornudé
    dict(CENA, place={"pacu": [0.9, 3.0, 0]}, props=[P("marco_ventana", 0, 4.6, n="marco")], frames=[FR("ventana", 0, 4.6, 0.6, 7.4, 6.8, 1.0)],
         do=[D("pacu", "pose", 0, pose={"torso.pitch": -10, "head.nod": -24}, face="pain", keep=True), D("pacu", "pose", 0.4, pose={"torso.pitch": 22, "head.nod": 22}, face="pain", keep=True)],
         shots=[WS(0, "prop:ventana", "medium", "chest", 0, punch=0.4)], sfx=[["cloth", 0.4, 0.6]]),
    # 22 estaba en la puerta
    dict(NOCHE, place={}, turkeys=[M("a", [0, -5.6, 0], "garra:gorro", scale=1.15)], frames=[FR("puerta", 0, -5.6, 0, 8.4, 8.2)], shots=[WS(0, "prop:puerta", "medium", "ground", -8, kick=0.1)],
         sfx=[["wood_knock", 0.1, 0.9], OV("sting_0", 0, 0.4)]),
    # 23 abuela, no parpadees
    dict(CENA, place={"pacu": [-0.6, 2.0, -35], "abuela": [4.6, 0.6, -12]}, props=[P("sillon", 4.6, 0.6, n="sillón", yaw=-12)],
         do=[SIT("abuela", "sillon", "happy"), F("pacu", "scream"), D("pacu", "pose", 0, pose={"arms.swing": [80, 80], "arms.raise": [14, 14]}, keep=True, face="scream"), D("abuela", "look", 0.2, turn=-25)],
         shots=[SH(0, "pacu", "close", az=14, punch="w1"), WS("w1", ["pacu", "abuela"], "medium", "chest", -10)], sfx=[OV("heartbeat_1", 0, 0.45)]),
    # 24+25 tranquilo, mi amor; y se quedó dormida
    dict(CENA, merge=2, place={"pacu": [-0.6, 2.0, -35], "abuela": [4.6, 0.6, -12]}, props=[P("sillon", 4.6, 0.6, n="sillón", yaw=-12)], signs=[dict(text="Z z z", pos=[4.0, 0.8, 7.4], show="w8", color="#60a5fa", size=1.0)],
         do=[SIT("abuela", "sillon", "love"), F("pacu", "worried"), F("abuela", "sleep", "w8"), D("abuela", "look", "w8", nod=18, turn=14), F("pacu", "terror", "w8 + 0.2"), D("pacu", "pose", "w8 + 0.2", pose="hands_on_head", keep=True, face="terror")],
         shots=[SH(0, "abuela", "medium", az=-6), WS("w6", ["pacu", "abuela"], "medium", "chest", -10)], sfx=[["boing", "w8", 0.4]]),
    # 26+27 se apagó la luz, pasos
    dict(OSC, merge=2, place={"pacu": [0, 2.4, 0]}, do=[F("pacu", "terror"), D("pacu", "pose", 0, pose=FRIO, keep=True, face="terror"), D("pacu", "loop", 0, kind="shake"), D("pacu", "look", "w4", turn=50), D("pacu", "look", "w5", turn=-45)],
         shots=[WS(0, "pacu", "medium", "chest", 8), SH("w4", "pacu", "close", az=-8)], sfx=[OV("switch_0", 0.1, 0.8), OV("creak_0", "w4", 0.5)]),
    # 28-30 crac crac crac: cada vez más cerca, detrás de Pacu
    dict(OSC, merge=3, place={"pacu": [2.2, 3.2, 0]}, turkeys=[M("a", [-7.4, -1.0, -35], "quieto:gorro", hide="w1"), M("b", [-4.6, 0.6, -35], "garra:gorro", show="w1", hide="w2"), M("c", [-1.3, 1.4, -35], "garra:gorro", show="w2")],
         do=[F("pacu", "terror"), D("pacu", "pose", 0, pose=FRIO, keep=True, face="terror"), D("pacu", "loop", 0, kind="shake"), F("pacu", "scream", "w2")], frames=[FR("pasillo", -1.6, 1.6, 0, 11.0, 8.0), FR("encima", 0.5, 2.2, 0, 7.6, 7.8)],
         shots=[WS(0, "prop:pasillo", "medium", "chest", 4, kick="w1"), WS("w2", "prop:encima", "medium", "ground", -6, kick="w2")], sfx=[OV("creak_1", "w0", 0.9), OV("creak_1", "w1", 1.0), OV("creak_1", "w2", 1.1), ["thud", "w2", 0.6]]),
    # 31 sentado en mi silla
    dict(CENA, place={"pacu": [5.0, 1.0, 140]}, turkeys=[M("a", SILLA, "mesa:gorro:bufanda", z=MZ)], do=[F("pacu", "shock"), D("pacu", "shock", "w4")], frames=[FR("silla", 0, -9, 2.6, 6.4, 6.8), FR("sala", 1.8, -4, 0, 11.0, 8.6)],
         shots=[WS(0, "prop:sala", "medium", "chest", -10), WS("w5", "prop:silla", "medium", "chest", 6, punch="w8")], sfx=[OV("switch_1", 0.1, 0.8, ), OV("sting_1", "w5", 0.4)]),
    # 32-34 mi gorro, mi bufanda, mi cara dibujada
    dict(CENA, merge=3, place={}, turkeys=[M("a", SILLA, "mesa:gorro:bufanda", z=MZ, hide="w6"), M("b", SILLA, "mesa:gorro:bufanda:cara", z=MZ, show="w6")], frames=[FR("gorro", 0, -7.8, 6.4, 2.8, 2.4), FR("bufanda", 0, -8.6, 3.4, 3.4, 2.6), FR("cara", 0, -6.4, 4.4, 3.2, 3.4)],
         shots=[WS(0, "prop:gorro", "medium", "chest", -12), WS("w3", "prop:bufanda", "medium", "chest", 12), WS("w6", "prop:cara", "medium", "chest", 0, amount=0.5, punch="w9")], sfx=[["ui_pop", "w2", 0.5], ["ui_pop", "w5", 0.5], ["ding", "w9", 0.5]]),
    # 35 aaaah
    dict(CENA, place={"pacu": [0, 1.6, 0]}, do=[D("pacu", "pose", 0, pose="hands_on_head", keep=True, face="scream"), D("pacu", "loop", 0, kind="shake")], shots=[SH(0, "pacu", "close", az=0, punch=0.1)], sfx=[OV("scream_0", 0.05, 0.25)]),
    # 36 pero no me atacó
    dict(CENA, place={"pacu": [3.0, 2.4, -40]}, turkeys=[M("a", [-1.6, 0.8, -35], "quieto:gorro:bufanda")], frames=[FR("los dos", 0.8, 1.6, 0, 8.4, 7.8)],
         do=[D("pacu", "pose", 0, pose={"arms.swing": [130, 130], "arms.raise": [-10, -10], "torso.pitch": -8, "head.nod": 14}, keep=True, face="pain"), F("pacu", "worried", "w3")], shots=[WS(0, "prop:los dos", "medium", "chest", 6)]),
    # 37+38 levantó una mano de rama y me mostró un papel
    dict(CENA, merge=2, place={"pacu": [3.4, 2.4, -40]}, turkeys=[M("a", [-1.6, 0.8, -25], "quieto:gorro:bufanda", hide="w1"), M("b", [-1.6, 0.8, -25], "papel:gorro:bufanda", show="w1", hide="w7"), M("c", [-1.6, 0.8, -25], "mesa:gorro:bufanda:carta", show="w7")],
         frames=[FR("mano", -1.6, 1.2, 1.2, 7.0, 6.8), FR("los dos", 0.8, 1.6, 0, 8.8, 7.8)], do=[F("pacu", "worried"), F("pacu", "blank", "w7")],
         shots=[WS(0, "prop:mano", "medium", "chest", -8), WS("w5", "prop:los dos", "medium", "chest", 6)], sfx=[OV("creak_1", "w1", 0.4), ["cloth", "w7", 0.6]]),
    # 39+40 nunca me invitaron a cenar
    dict(CENA, merge=2, place={}, turkeys=[M("a", [0, 0.8, 0], "mesa:gorro:bufanda:carta")], frames=[FR("papel", 0, 4.0, 2.2, 4.4, 2.8), FR("carita", 0, 2.0, 2.2, 5.0, 6.2)],
         shots=[WS(0, "prop:papel", "medium", "chest", 0, amount=0.3), WS("w4", "prop:carita", "medium", "chest", 8)], sfx=[OV("sob_0", "w1", 0.2)]),
    # 41 no quería mi lugar
    dict(CENA, place={"pacu": [2.8, 2.6, -20]}, turkeys=[M("a", [-1.8, 0.8, -20], "quieto:gorro:bufanda")], do=[F("pacu", "teary"), D("pacu", "look", 0, turn=0)], frames=[FR("los dos", 0.6, 1.6, 0, 8.4, 7.8)], shots=[SH(0, "pacu", "close", az=12)]),
    # 42 quería un lugar: solo en la nieve, mirando la casa
    dict(NOCHE, place={}, turkeys=[M("a", [1.0, 1.5, 155], "quieto", scale=1.15)], frames=[FR("solo", 0, -2, 0, 14, 11)], shots=[WS(0, "prop:solo", "medium", "chest", -10, move="pull", amount=0.5)], sfx=[["sparkle", 0.3, 0.3]]),
    # 43+44 el vecino estaba en la cocina sirviendo helado
    dict(set="cocina", life=[0, 0], merge=2, place={"vec": [2.4, 0.8, -15]}, turkeys=[M("a", [-2.2, 0.2, -25], "mesa:bufanda", hide="w12"), M("b", [-2.2, 0.2, -25], "fiesta:bufanda", show="w12")],
         props=[P("banquito", -1.4, 3.1, 0, n="banquito"), P("helado", -1.4, 3.1, 1.7, n="helado2")],
         do=[F("vec", "joy"), D("vec", "wave", 0.2), F("vec", "happy", "w8"), D("vec", "look", "w9", turn=-25), F("vec", "joy", "w11")], frames=[FR("cocina", 0.5, 1.2, 0, 9.8, 8.2)],
         shots=[SH(0, "vec", "medium", az=8), WS("w6", "prop:cocina", "medium", "chest", -6), WS("w10", "prop:cocina", "medium", "chest", 10, punch="w12")], sfx=[["ding", 0.1, 0.5], ["plate", "w10", 0.4], ["ui_pop", "w12", 0.5]]),
    # 45 un abrazo
    dict(CENA, place={"abuela": [1.7, 2.7, 125], "pacu": [5.2, 1.6, -15]}, turkeys=[M("a", [-1.0, 1.2, -52], "abrazo:gorro")], do=[D("abuela", "pose", 0, pose={"arms.swing": [86, 86], "arms.raise": [14, 14]}, keep=True, face="love"), F("pacu", "love")],
         frames=[FR("abrazo", 0.8, 1.8, 0, 8.4, 7.8)], shots=[WS(0, "prop:abrazo", "medium", "chest", 10, amount=0.4)], sfx=[OV("hug_0", "w4", 0.3), ["sparkle", "w6", 0.4]]),
    # 46 empezó a derretirse
    dict(CENA, place={"abuela": [2.9, 1.2, -30], "pacu": [6.3, 2.4, -30]}, turkeys=[M("a", [-1.0, 1.2, -10], "derrite:0.4:gorro")], props=[P("puddle", -1.0, 1.6, 0.02, n="charco", show="w3")],
         do=[F("abuela", "shock"), F("pacu", "shock"), F("abuela", "terror", "w3"), F("pacu", "terror", "w3"), D("abuela", "pose", "w3", pose="hands_on_head", keep=True, face="terror")], frames=[FR("muñeco", -1.0, 1.4, 0, 6.0, 7.6), FR("todos", 1.6, 1.6, 0, 10.0, 7.6)],
         shots=[WS(0, "prop:todos", "medium", "chest", -6), WS("w3", "prop:muñeco", "medium", "chest", 8)], sfx=[["fall", "w3", 0.5], OV("hug_1", "w5", 0.4)]),
    # 47 abran las ventanas
    dict(CENA, place={"pacu": [2.6, 1.6, 0], "abuela": [-2.6, 1.2, 0]}, props=[dict(VENT, show="w2")], do=[D("pacu", "hide", "w2"), D("abuela", "hide", "w2"), F("pacu", "scream"), D("pacu", "pose", 0, pose={"arms.swing": [150, 150], "arms.raise": [20, 20]}, keep=True, face="scream"), D("pacu", "loop", 0, kind="shake"), F("abuela", "scream"), D("abuela", "pose", 0.1, pose="both_arms_up", keep=True, face="shock")],
         frames=[FR("ventana", 0, -10, 2.8, 9.0, 6.4)], shots=[WS(0, ["pacu", "abuela"], "medium", "chest", 6), WS("w2", "prop:ventana", "medium", "chest", -4, kick="w2")], sfx=[["wood_knock", "w2", 0.8], OV("whoosh_dark_1", "w2", 0.6)]),
    # 48 cenamos todos juntos, con abrigo, a diez grados bajo cero
    dict(CENA, place={"vec": [-8, -10, 0], "pacu": [-4, -10, 0], "abuela": [4, -10, 0], "nora": [8, -10, 0]}, prendas=ABR("vec", "pacu", "abuela", "nora"), props=[VENT] + PLATOS, turkeys=[M("a", SILLA, "mesa:gorro:bufanda", z=MZ)],
         signs=[dict(text="-10 °C", pos=[0, -7.5, 9.6], show="w8", color="#60a5fa", size=0.8)],
         do=TODOS("joy") + [D("vec", "loop", "w6", kind="shake"), D("nora", "loop", "w6", kind="shake"), F("nora", "pain", "w8"), F("vec", "pain", "w8"), D("pacu", "loop", "w8", kind="shake")],
         frames=[FR("mesa", 0, -8, 2.0, 19.0, 7.6), FR("centro", 0, -8, 2.4, 11.0, 6.6), FR("lado", -6, -9, 2.4, 6.4, 5.0)],
         shots=[WS(0, "prop:mesa", "medium", "chest", 0, move="push", amount=0.4), WS("w3", "prop:lado", "medium", "chest", -10), WS("w6", "prop:centro", "medium", "chest", 8)], sfx=[["plate", 0.2, 0.4], ["ding", "w8", 0.4]]),
    # 49 la mejor Nochebuena del mundo
    dict(CENA, place={"vec": [-8, -10, 0], "pacu": [-4, -10, 0], "abuela": [4, -10, 0], "nora": [8, -10, 0]}, prendas=ABR("vec", "pacu", "abuela", "nora"), props=[VENT, P("regalos", 5.0, -1.4, n="regalos")] + PLATOS, turkeys=[M("a", SILLA, "fiesta:gorro:bufanda", z=MZ)],
         do=TODOS("joy") + [D("pacu", "pose", 0.05, pose={"arms.swing": [168, 168], "arms.raise": [16, 16]}, keep=True, face="joy"), D("abuela", "pose", 0.15, pose={"arms.swing": [168, 168], "arms.raise": [16, 16]}, keep=True, face="joy")],
         frames=[FR("centro", 0, -8, 2.4, 11.0, 7.0)], shots=[WS(0, "prop:centro", "medium", "chest", -6, amount=0.4)], sfx=[["sparkle", 0.05, 0.6], OV("applause_0", 0.1, 0.2)]),
    # 50 ¿y tú, a quién invitarías?
    dict(CENA, place={"pacu": [0, 2.0, 0]}, prendas=ABR("pacu"), props=[P("regalos", 5.4, 0.2, n="regalos")], do=[F("pacu", "talk"), D("pacu", "point", 0.05, xy=[0.2, 12.0], face="happy")], shots=[SH(0, "pacu", "medium", az=8), SH("w3", "pacu", "close", az=-6)]),
    # 51 comentarios y suscríbete
    dict(CENA, place={"pacu": [2.2, 2.0, 0]}, prendas=ABR("pacu"), turkeys=[M("a", [-2.2, 1.2, -5], "fiesta:gorro:bufanda", scale=1.0)], frames=[FR("los dos", 0, 1.6, 0, 8.2, 9.6)],
         signs=[dict(text="COMENTA", pos=[0.2, 1.0, 8.9], show="w3", color="#3b82f6", size=0.6), dict(text="SUSCRÍBETE", pos=[0.2, 1.0, 7.7], show="w5", color="#ef4444", size=0.6)], do=[F("pacu", "joy"), D("pacu", "wave", "w4")],
         shots=[WS(0, "prop:los dos", "medium", "chest", 0)], sfx=[["ui_pop", "w3", 0.5], ["ui_pop", "w5", 0.5]]),
    # 52+53 oye... ¿y mis pantalones?
    dict(CENA, merge=2, place={"pacu": [4, -10, 0]}, prendas=ABR("pacu"), turkeys=[M("a", [-2.4, 0.6, -15], "fiesta:gorro:pantalones")], props=PLATOS, do=[SIT("pacu", "chair4", "blank", recline=0), D("pacu", "look", 0.1, nod=16), F("pacu", "shock", "w1"), F("pacu", "scream", "w3")],
         frames=[FR("sentado", 4, -9, 2.8, 5.0, 4.6), FR("pantalones", -2.4, 0.8, 0, 6.4, 7.8)], shots=[WS(0, "prop:sentado", "medium", "chest", 0), WS("w1 + 0.1", "prop:pantalones", "medium", "ground", 6, punch="w3")], sfx=[["boing", "w1 + 0.1", 0.7]]),
]

cast = {"pacu": "pacu", "abuela": "grandma", "vec": "gary", "nora": "nora", "nene": "remy", "zoe": "zoe"}
beats, k = [], 0
for b in B:
    b = dict(b)
    n = b.pop("merge", 1)
    b["text"] = " ".join(sents[k:k + n])
    k += n
    beats.append(b)
assert k == len(sents), (k, len(sents), sents[k:k + 3])
json.dump(dict(cast=cast, belly=False, beats=beats), open(clip + "/plan.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
print(len(beats), "escenas")
