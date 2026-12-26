# Puesta en escena (plan.json) del Short "SI DEJAS DE BAILAR, TE CAES AL VACÍO".
# Uso (desde town-story-engine): python3 ../herramientas/plan_si_dejas_de_bailar.py bounce/clips/si_dejas_de_bailar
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


def BA(who, kind="pump", at=0, **k):                            # bailar
    return D(who, "loop", at, kind="dance_" + kind, **k)


def SIT(who, seat, face="joy", **k):
    return D(who, "sit", 0, on=seat, ready=True, face=face, **k)


def OV(name, at, gain=0.6):
    return ["openverse/ov_" + name, at, gain]


BG = [[-9.5, -6.5, 5], [9.5, -6.5, -5], [-13, -9.5, 15], [13, -9.5, -15], [-5.5, -10, 0], [5, -10.5, 0], [0, -12, 0]]
MANY = BG + [[-5.0, -4.0, 0], [5.0, -4.2, 0], [0.2, -6.5, 0], [-9.5, -0.5, 0], [9.5, -0.8, 0], [-4.6, 1.2, 0], [4.8, 1.0, 0], [0.0, -1.5, 0]]
PLAZA = dict(set="plaza_baile", life=[0, 0], dancers=BG)
NOCHE = dict(set="plaza_baile", life=[0, 0], dancers=BG, look="noche_baile")
SILLON = dict(set="sillones", life=[0, 0])
SITS = [["s4"], ["s5"], ["s6"], ["s7"], ["s8"]]
LOOSE = {"pacu": [["zapatilla_suelta", "Left Leg"], ["zapatilla", "Right Leg"]]}
PARED = [dict(prop="pozo_pared", name="pozo", pos=[0, 0, -150], path=[[0, 0, 0, 0, -150], [3.0, 0, 0, 0, -30]])] + \
        [dict(prop="luz_rayo", name="rayo", pos=[x, y, -30], path=[[0, x, y, 0, -20 - k * 13], [3.0, x, y, 0, 190 - k * 13]])
         for k, (x, y) in enumerate(((-7, -6), (6, -8), (-10, 2), (9, 1), (-3, -11), (3, -13), (12, -6), (-13, -8), (1, -9), (-6, -14)))]
MANOS = {"arms.swing": [176, 176], "arms.raise": [10, 10], "head.nod": -4}           # manos en la nuca, sentado
AGARRE = {"torso.pitch": 52, "head.nod": -34, "arms.swing": [96, 96], "arms.raise": [-8, -8]}
COLGADA = {"arms.swing": [150, 150], "arms.raise": [-14, -14], "head.nod": -10}

B = [
    # 0 gancho: Pacu cae del cielo (así enlaza con el final) y a su lado el piso se traga a uno; después Mia deja de bailar
    dict(PLAZA, place={"pacu": [2.2, 2.0, 0], "rojo": [-2.0, 2.4, 0], "mia": [-6.6, 0.2, 0]},
         do=[D("pacu", "drop_in", 0.2, height=5.0, time=0.2), F("pacu", "terror"), BA("pacu", "pump", 0.3), F("rojo", "scream"), D("rojo", "plunge", 0.3, dur=0.55),
             BA("mia", "floss", 0, until="w5"), F("mia", "joy"), F("mia", "blank", "w5"), F("mia", "worried", "w7"), D("mia", "look", "w7", nod=30),
             D("mia", "plunge", "w11", dur=0.6)],
         holes=[[-2.0, 2.4, 0.12, 1.0], [-6.6, 0.2, "w9", 1.0]],
         props=[dict(prop="grieta", name="grieta", pos=[-6.6, 0.2, 0], show="w7")],
         frames=[FR("gancho", 0.1, 2.2, 0, 6.6, 5.4, 4.0), FR("boca", -6.6, 0.2, -1.0, 5.0, 3.0, 5.0)],
         shots=[WS(0, "prop:gancho", "medium", "high", 8, amount=0.45, kick=0.3), WS("w3", "mia", "medium", az=-12), WS("w7", "mia", "medium", "high", 25, kick="w9"),
                WS("w12", "prop:boca", "medium", "top", 10)],
         sfx=[["thud", 0.2, 0.7], OV("scream_0", 0.35, 0.25), OV("creak_0", "w7", 0.5), ["thud", "w9", 0.8], OV("shriek_0", "w12", 0.25)]),
    # 1 el zapato desatado
    dict(PLAZA, place={"pacu": [0, 1.5, 0]}, wear=LOOSE, frames=[FR("zapato", 0, 1.7, -1.2, 3.4, 2.6, 2.4)],
         do=[BA("pacu", "pump"), F("pacu", "worried"), F("pacu", "terror", "w5"), D("pacu", "look", "w5", nod=30)],
         shots=[SH(0, "pacu", "close"), WS("w5", "prop:zapato", "medium", "chest", 24, punch="w9")], sfx=[OV("sting_0", "w8", 0.35)]),
    # 2+3 soy Pacu; me mudé con mi abuela
    dict(set="driveway", merge=2, life=[0, 0], not_shown={"mud": "falso aviso: mudé = mudanza"}, place={"pacu": [-2.4, 2.0, 0], "abuela": [2.4, 1.6, 0]},
         props=[dict(prop="moving_box", name="caja", pos=[-5.4, 0.4, 0]), dict(prop="moving_box", name="caja2", pos=[-5.2, 0.4, 1.8], yaw=12),
                dict(prop="moving_box", name="caja3", pos=[5.6, 0.2, 0], yaw=-15)],
         do=[BA("pacu", "feet"), D("pacu", "wave", 0.05), F("pacu", "happy", "w2"), BA("abuela", "disco"), F("abuela", "joy"), BA("pacu", "pump", "w3")],
         shots=[SH(0, "pacu", "medium"), WS("w2", ["pacu", "abuela"], "medium", az=-15)]),
    # 4 bailo horrible
    dict(set="driveway", life=[0, 0], place={"pacu": [-1.8, 2.0, 0], "abuela": [3.0, 1.2, 25]},
         do=[BA("pacu", "bad"), F("pacu", "dizzy"), BA("abuela", "feet"), D("abuela", "pose", 0.1, pose="facepalm", keep=True), F("abuela", "worried")],
         shots=[WS(0, "pacu", "medium", "ground", 12), WS("w1", ["pacu", "abuela"], "medium", az=-10)], sfx=[["boing", 0.2, 0.5], ["boing", "w2", 0.5]]),
    # 5 el doctor opera bailando
    dict(set="doctor_office", life=[0, 0], place={"doc": [-2.0, -9.0, 0], "pac": [-2.0, -6.5, 90], "enf": [3.6, -7.6, 15]},
         do=[D("pac", "lie", 0, x=-2.0, y=-6.5, z=3.0, yaw=90), D("pac", "loop", 0, kind="foot"), F("pac", "terror"), BA("doc", "pump"), F("doc", "joy"), BA("enf", "up"), F("enf", "happy"),
             D("doc", "hold", 0, item="bisturi", arm="down")],
         contacts=[["doc", "pac", -1, "end"]], frames=[FR("mesa", -2.0, -7.2, 1.2, 7.4, 5.6, 4.0)],
         shots=[WS(0, "prop:mesa", "medium", "high", 12), WS("w3", ["doc", "enf"], "medium", "high", -12)], sfx=[["metal", 0.2, 0.3]]),
    # 6 hasta para dormir hay que mover un pie
    dict(set="bedroom", look="room_night", life=[0, 0], place={"nene": [-8.6, -3.6, 0]}, frames=[FR("pie", -8.6, -1.4, 1.3, 3.2, 2.8, 2.0), FR("cama", -8.4, -3.4, 2.0, 5.0, 3.6, 6.0)],
         do=[D("nene", "sleep", 0, on="bed"), D("nene", "loop", 0, kind="foot")],
         shots=[WS(0, "prop:cama", "medium", "high", -40), WS("w4", "prop:pie", "medium", "high", -28)], sfx=[["cloth", "w6", 0.4], ["cloth", "w8", 0.4]]),
    # 7-9 el vecino que estornudó
    dict(PLAZA, merge=3, place={"vec": [0, 1.6, 0], "mia": [-5.4, -1.0, -10], "kai": [5.4, -1.0, 10]},
         do=[BA("vec", "disco", 0, until="w3"), F("vec", "happy"), BA("mia", "floss"), BA("kai", "up"), D("vec", "pose", "w3", pose={"torso.pitch": -14, "head.nod": -26, "arms.swing": [30, 30]}, face="pain", keep=True),
             D("vec", "pose", "w5 + 0.15", pose={"torso.pitch": 44, "head.nod": 24, "arms.swing": [-40, -40]}, face="pain", keep=True),
             D("vec", "pose", "w6", pose="neutral", face="terror"), D("vec", "plunge", "w9", dur=0.6), F("mia", "terror", "w6"), F("kai", "terror", "w6")],
         props=[dict(prop="grieta", name="grieta", pos=[0, 1.6, 0], show="w6")], holes=[[0, 1.6, "w8", 1.0]],
         frames=[FR("pies", 0, 1.6, 0, 4.0, 2.4, 4.0)],
         shots=[SH(0, "vec", "medium", az=12), SH("w3", "vec", "close", punch="w5 + 0.15"), WS("w6", "prop:pies", "medium", "high", 15, kick="w6"), WS("w7", ["vec", "mia", "kai"], "medium", "high", kick="w9")],
         sfx=[["cloth", "w5", 0.6], ["thud", "w6", 0.8], OV("creak_1", "w6", 0.6), ["thud", "w9", 0.6]]),
    # 10 solo se escuchó un grito larguísimo
    dict(PLAZA, place={"mia": [-4.9, 0.8, -50], "kai": [4.9, 0.8, 50], "abuela": [0, -2.8, 0]}, holes=[[0, 1.6, -1, 1.15]], frames=[FR("boca", 0, 1.2, 0, 9.0, 5.0, 5.0), FR("fondo", 0, 1.6, -0.5, 4.6, 2.0, 4.6)],
         do=[BA("mia", "floss"), BA("kai", "pump"), BA("abuela", "disco"), F("mia", "terror"), F("kai", "terror"), F("abuela", "shock"), D("mia", "look", 0.1, nod=28), D("kai", "look", 0.1, nod=28), D("abuela", "look", 0.1, nod=28)],
         shots=[WS(0, "prop:boca", "medium", "high"), WS("w3", "prop:fondo", "medium", "top", 15)], sfx=[OV("scream_1", "w3", 0.12)]),
    # 11 Aaaaah
    dict(set="vacio", life=[0, 0], place={"vec": [0, 0, 0]}, props=PARED, do=[D("vec", "float", 0, roll=24), D("vec", "pose", 0, pose="both_arms_up", keep=True, face="scream")],
         shots=[SH(0, "vec", "medium", "high", 20, move="pull", amount=0.6)], sfx=[OV("whoosh_dark_0", 0, 0.5)]),
    # 12 nadie volvió nunca
    dict(PLAZA, place={"mia": [-3.4, 1.2, -40], "kai": [3.4, 1.2, 40]}, holes=[[0, 1.6, -1, 1.15]], props=[dict(prop="zapato_azul", name="zapato", pos=[1.0, 4.4, 0], yaw=35)],
         frames=[FR("boca", 0, 1.8, 0, 8.0, 5.0, 5.0)], do=[BA("mia", "tired"), BA("kai", "tired"), F("mia", "sad"), F("kai", "sad"), D("mia", "look", 0, nod=24), D("kai", "look", 0, nod=24)],
         shots=[WS(0, "prop:boca", "medium", "high", -14)], sfx=[OV("sob_0", 0.2, 0.25)]),
    # 13+14 el alcalde: bailen, bailen
    dict(PLAZA, merge=2, dancers=BG + [[-5.0, -3.5, 0], [5.0, -3.5, 0]], place={"alc": [0, 1.4, 0]}, do=[D("alc", "hold", 0, item="mic"), F("alc", "talk"), BA("alc", "feet"), F("alc", "furious", "w3"),
             D("alc", "pose", "w3", pose={"rarm.swing": 88, "larm.swing": 168, "larm.raise": -20}, keep=True, face="furious")],
         shots=[SH(0, "alc", "medium", "ground", -12), SH("w3", "alc", "medium", "chest", 10, punch="w4")], sfx=[["ding", 0, 0.3]]),
    # 15 compren mis zapatos
    dict(PLAZA, dancers=[[-11, -7, 0], [11, -7, 0], [-14, -3, 0], [14, -3, 0]], place={"alc": [-2.8, 2.6, -8]}, props=[dict(prop="puesto_zapatos", name="zapatos", pos=[0.8, -1.6, 0])],
         do=[D("alc", "hold", 0, item="zapato_azul"), BA("alc", "feet"), F("alc", "grin")],
         shots=[WS(0, ["alc", "prop:zapatos"], "medium", az=-8), SH("w3", "alc", "close", az=10)], sfx=[["ding", "w3", 0.6]]),
    # 16 la abuela lleva 70 años bailando
    dict(PLAZA, place={"abuela": [1.4, 1.8, 0], "pacu": [-4.6, 1.0, -15]}, signs=[dict(text="70 AÑOS", over="abuela", show="w4", z=6.9)],
         do=[BA("abuela", "disco", 0), BA("abuela", "up", "w4"), F("abuela", "joy"), BA("pacu", "bad"), F("pacu", "love")],
         shots=[WS(0, ["abuela", "pacu"], "medium", az=-12), SH("w3", "abuela", "medium", "chest", 10)]),
    # 17 esa noche le temblaron las rodillas
    dict(NOCHE, place={"abuela": [0.8, 1.8, 0], "pacu": [-3.4, 1.2, -20]}, frames=[FR("rodillas", 0.8, 1.8, -1.5, 3.0, 3.2, 2.2)],
         do=[BA("abuela", "tired"), D("abuela", "loop", "w2", kind="shake"), F("abuela", "pain"), BA("pacu", "pump"), F("pacu", "happy"), F("pacu", "worried", "w4")],
         shots=[WS(0, ["abuela", "pacu"], "medium", az=-10), WS("w3", "prop:rodillas", "medium", "chest", 20)], sfx=[OV("heartbeat_0", "w2", 0.5)]),
    # 18+19 Pacu, ya no puedo más
    dict(NOCHE, merge=2, place={"abuela": [1.8, 1.8, 20], "pacu": [-2.9, 1.4, -30]}, do=[BA("abuela", "tired"), D("abuela", "loop", 0, kind="shake"), F("abuela", "sad"), F("abuela", "teary", "w1"), BA("pacu", "pump"), F("pacu", "shock", "w3")],
         shots=[SH(0, "abuela", "close", az=-12), WS("w3", ["abuela", "pacu"], "medium", az=8)]),
    # 20 abuela, no pares
    dict(NOCHE, place={"abuela": [4.4, 1.0, 20], "pacu": [-0.8, 1.8, -10]}, do=[BA("pacu", "bad"), F("pacu", "scream"), BA("abuela", "tired"), F("abuela", "sad")],
         shots=[SH(0, "pacu", "close", punch="w1"), WS("w1", ["abuela", "pacu"], "medium", az=-12)], sfx=[OV("heartbeat_1", 0, 0.5)]),
    # 21 la levanté
    dict(NOCHE, place={"pacu": [0, 1.0, 0], "abuela": [0, 2.2, 0]}, contacts=[["pacu", "abuela", -1, "end"]],
         do=[D("pacu", "pose", 0, pose="both_arms_up", keep=True, face="furious"), BA("pacu", "feet"), D("abuela", "fly", 0.1, h=5.0, dur=0.3), D("abuela", "pose", 0.05, pose={"arms.swing": [70, 70], "arms.raise": [60, 60]}, keep=True, face="shock")],
         shots=[WS(0, ["pacu", "abuela"], "medium", "chest", -14, kick=0.3, pose_at=0.45)]),
    # 22 la hice girar
    dict(NOCHE, place={"pacu": [-2.0, 1.4, -35], "abuela": [1.2, 2.0, 0]}, do=[BA("pacu", "feet"), D("pacu", "pose", 0, pose={"rarm.swing": 140, "rarm.raise": 24}, face="joy", keep=True), D("abuela", "pose", 0, pose="both_arms_up", keep=True, face="shock"),
             D("abuela", "spin", 0.05, turns=3, dur=1.05)], contacts=[["pacu", "abuela", -1, "end"]], shots=[WS(0, ["pacu", "abuela"], "medium", "chest", 10)]),
    # 23 bailé por los dos
    dict(NOCHE, place={"pacu": [-2.6, 2.0, 0], "abuela": [2.4, 1.4, 10]}, do=[BA("pacu", "bad"), F("pacu", "furious"), BA("abuela", "tired"), F("abuela", "love")],
         shots=[WS(0, ["pacu", "abuela"], "medium", "ground", -10)], sfx=[OV("run_0", 0, 0.25)]),
    # 24 su pie se quedó quieto
    dict(NOCHE, place={"pacu": [-2.2, 1.8, 0], "abuela": [1.7, 1.8, 0]}, frames=[FR("pie", 0, 2.0, -1.1, 6.0, 3.0, 2.4), FR("pie2", 1.7, 2.0, -1.2, 2.8, 2.6, 2.2)], do=[BA("pacu", "pump"), BA("abuela", "tired", 0, until="w4"), F("abuela", "pain"), F("pacu", "worried")],
         shots=[WS(0, "prop:pie", "medium", "chest", 12), WS("w4", "prop:pie2", "medium", "chest", -15, punch="w5")], sfx=[OV("sting_1", "w5", 0.4)]),
    # 25+26 y el piso hizo... crac
    dict(NOCHE, merge=2, place={"pacu": [-2.8, 1.6, -15], "abuela": [1.8, 1.6, 10]}, props=[dict(prop="grieta", name="piso", pos=[1.8, 1.6, 0], show="w4")], frames=[FR("rotura", 1.8, 1.6, 0, 4.0, 2.6, 4.0)],
         do=[BA("pacu", "pump"), F("pacu", "worried"), D("pacu", "look", 0.2, turn=-25, nod=26), D("abuela", "look", 0.2, nod=26), F("abuela", "worried"), F("abuela", "terror", "w4"), F("pacu", "terror", "w4")],
         shots=[WS(0, ["pacu", "abuela"], "medium", az=-8), WS("w3 + 0.6", "prop:rotura", "medium", "high", 18, kick="w4")], sfx=[OV("creak_0", "w3", 0.4), ["thud", "w4", 0.9], OV("glass_0", "w4", 0.3)]),
    # 27 suéltame, mi amor
    dict(NOCHE, place={"abuela": [1.0, 1.8, 35, 3.1], "pacu": [-2.6, 1.8, -90]}, holes=[[1.0, 1.8, -1, 1.1]], frames=[FR("borde", -0.6, 1.8, 0, 6.4, 4.6, 4.0)],
         do=[D("pacu", "pose", 0, pose=AGARRE, keep=True, face="cry"), BA("pacu", "feet"), D("abuela", "pose", 0, pose=COLGADA, keep=True, face="teary"), F("abuela", "love", "w1")], contacts=[["pacu", "abuela", -1, "end"]],
         shots=[WS(0, "prop:borde", "medium", "high", -16), WS("w3", "abuela", "close", "high", -10)], sfx=[OV("heartbeat_0", 0, 0.4)]),
    # 28+29 en vez de soltarla, dejé de bailar
    dict(NOCHE, merge=2, place={"abuela": [1.0, 1.8, 35, 3.1], "pacu": [-2.6, 1.8, -90]}, holes=[[1.0, 1.8, -1, 1.1], [-1.6, 1.8, "w8 + 0.3", 1.5]],
         do=[D("pacu", "pose", 0, pose=AGARRE, keep=True, face="cry"), BA("pacu", "feet", 0, until="w6"), D("abuela", "pose", 0, pose=COLGADA, keep=True, face="teary"), F("pacu", "sad", "w4"), F("pacu", "smug", "w6"), F("abuela", "shock", "w7"),
             D("pacu", "plunge", "w8 + 0.4", dur=0.5), D("abuela", "plunge", "w8 + 0.4", dur=0.5)], contacts=[["pacu", "abuela", -1, "end"]], frames=[FR("borde", -0.6, 1.8, 0, 6.4, 4.6, 4.0), FR("quietos", -2.6, 1.8, -1.1, 3.4, 2.8, 3.0)],
         shots=[SH(0, "pacu", "close", az=35), WS("w4", "prop:borde", "medium", "high", -16), WS("w6", "prop:quietos", "medium", "chest", -20), WS("w8", "prop:borde", "medium", "high", -8, kick="w8 + 0.35")],
         sfx=[OV("sting_0", "w6", 0.35), ["thud", "w8 + 0.3", 0.9]]),
    # 30+31 caímos juntos, aaah
    dict(set="vacio", merge=2, life=[0, 0], place={"pacu": [-1.7, 0, -20], "abuela": [1.7, 0, 20]}, props=PARED, contacts=[["pacu", "abuela", -1, "end"]],
         do=[D("pacu", "float", 0, roll=16), D("abuela", "float", 0, roll=16), D("pacu", "pose", 0, pose="both_arms_up", keep=True, face="terror"), D("abuela", "pose", 0, pose="both_arms_up", keep=True, face="terror"), F("pacu", "scream", "w2"), F("abuela", "scream", "w2")],
         shots=[WS(0, ["pacu", "abuela"], "medium", "ground", -15, move="pull", amount=0.4), WS("w2", ["pacu", "abuela"], "medium", "high", 20, move="push", amount=0.5)], sfx=[OV("whoosh_dark_1", 0, 0.6), OV("whoosh_dark_0", "w2", 0.5)]),
    # 32+33 aterrizamos en un sillón
    dict(SILLON, merge=2, sitters=SITS, place={"pacu": [-1.25, 0, 0], "abuela": [1.25, 0, 0]}, contacts=[["pacu", "abuela", -1, "end"]], frames=[FR("sillón", 0, 0.6, 0, 7.6, 6.0)],
         do=[SIT("pacu", "pacu", "scream"), SIT("abuela", "abuela", "scream"), D("pacu", "drop_in", "w1 + 0.3", height=22), D("abuela", "drop_in", "w1 + 0.36", height=22), F("pacu", "dizzy", "w1 + 0.35"), F("abuela", "dizzy", "w1 + 0.4"),
             F("pacu", "blank", "w3"), F("abuela", "blank", "w3"), D("pacu", "look", "w3", turn=-30), D("abuela", "look", "w4", turn=30)],
         shots=[WS(0, "prop:sillón", "medium", "chest", 10, kick="w1 + 0.32"), WS("w3", ["pacu", "abuela"], "medium", "chest", -10)], sfx=[["thud", "w1 + 0.3", 1.0], ["boing", "w1 + 0.34", 0.7]]),
    # 34 miles de sillones
    dict(SILLON, sitters=SITS + [["s0"], ["s1"], ["s2"], ["s3"]], place={"pacu": [-1.25, 0, 0], "abuela": [1.25, 0, 0]}, contacts=[["pacu", "abuela", -1, "end"]], frames=[FR("sillones", 0, -20, 0, 22, 9, 16)],
         do=[SIT("pacu", "pacu", "shock"), SIT("abuela", "abuela", "shock"), D("pacu", "look", 0.1, turn=40), D("abuela", "look", 0.1, turn=-40)],
         shots=[WS(0, ["pacu", "abuela"], "wide", "high", 6, move="pull", amount=0.9), WS("w2", "prop:sillones", "wide", "high", -14, move="push", amount=0.4)], sfx=[["rise", 0.1, 0.5], ["sparkle", "w1", 0.5]]),
    # 35 todos los caídos estaban ahí con los pies en alto
    dict(SILLON, sitters=SITS + [["s2"]], place={"vec": [-8, -1, 0], "rojo": [8, -4.5, 0], "mia": [14.5, -1, 0], "pacu": [-1.25, 0, 0], "abuela": [1.25, 0, 0]}, contacts=[["pacu", "abuela", -1, "end"]],
         frames=[FR("pies", -8, 2.2, 0.3, 4.2, 3.0)],
         do=[SIT("vec", "s0"), SIT("rojo", "s1"), SIT("mia", "s3", "happy"), SIT("pacu", "pacu", "shock"), SIT("abuela", "abuela", "shock"), D("vec", "loop", 0, kind="foot"), D("rojo", "loop", 0, kind="foot"), D("mia", "loop", 0, kind="foot"),
             D("vec", "wave", "w6"), D("rojo", "pose", 0, pose=MANOS, keep=True, face="joy")],
         shots=[WS(0, ["rojo", "mia"], "medium", "high", -14), WS("w4", "vec", "medium", "chest", 18), WS("w9", "prop:pies", "medium", "chest", -30)]),
    # 36 Aaaaah (de gusto)
    dict(SILLON, sitters=SITS, place={"vec": [-8, -1, 0]}, do=[SIT("vec", "s0", "love"), D("vec", "loop", 0, kind="foot"), D("vec", "pose", 0, pose=MANOS, keep=True, face="love")],
         shots=[SH(0, "vec", "close", "chest", 14, amount=0.4)], sfx=[["sparkle", 0.05, 0.5]]),
    # 37+38 no era miedo, era alivio
    dict(SILLON, merge=2, sitters=SITS, place={"pacu": [-1.25, 0, 0], "abuela": [1.25, 0, 0]}, contacts=[["pacu", "abuela", -1, "end"]],
         do=[SIT("pacu", "pacu", "shock"), SIT("abuela", "abuela", "blank"), D("pacu", "look", 0.1, turn=30), D("abuela", "pose", "w6", pose=MANOS, keep=True, face="love"), D("pacu", "look", "w6", turn=0), F("pacu", "joy", "w6"), D("abuela", "loop", "w6", kind="foot")],
         shots=[SH(0, "pacu", "close", az=12), WS("w6", ["abuela", "pacu"], "medium", "chest", -12)], sfx=[["ding", "w6", 0.6]]),
    # 39+40 nadie quería volver
    dict(SILLON, merge=2, sitters=SITS + [["s2"]], place={"vec": [-8, -1, 0], "rojo": [8, -4.5, 0], "mia": [14.5, -1, 0]},
         do=[SIT("vec", "s0", "joy"), SIT("rojo", "s1", "happy"), SIT("mia", "s3", "joy"), D("rojo", "hold", 0, item="soda"), D("mia", "hold", 0, item="cookie"), D("vec", "loop", 0, kind="foot"), D("rojo", "loop", 0, kind="foot"),
             D("vec", "look", 0.1, turn=30), D("vec", "look", 0.4, turn=-30), D("vec", "look", 0.7, turn=25), F("vec", "sleep", 0.95)],
         shots=[WS(0, "vec", "medium", "chest", 15), WS("w2", ["rojo", "mia"], "medium", "chest", -12)]),
    # 41 el alcalde lo sabía
    dict(PLAZA, place={"alc": [-2.4, 0.8, -40]}, holes=[[0.6, 2.4, -1, 1.0]], do=[BA("alc", "feet"), D("alc", "pose", 0, pose={"torso.pitch": 24, "head.nod": 14, "arms.raise": [26, 26], "arms.twist": [22, 22]}, keep=True, face="evil")],
         shots=[WS(0, "alc", "medium", "chest", -8, amount=0.4)], sfx=[OV("laugh_0", 0.1, 0.3)]),
    # 42 la gente sentada no compra zapatos
    dict(PLAZA, dancers=[[-11, -7, 0], [11, -7, 0]], place={"alc": [-2.6, 2.4, 0]}, props=[dict(prop="puesto_zapatos", name="zapatos", pos=[1.4, -1.6, 0]), dict(prop="banquito", name="sentada", pos=[0.9, 3.0, 0])],
         frames=[FR("cartel", -0.5, 2.7, 0, 7.6, 6.0)], signs=[dict(text="NO SENTARSE", pos=[0.9, 3.0, 3.1], show="w2", size=0.5, color="#ef4444")],
         do=[BA("alc", "feet"), D("alc", "point", "w2", xy=[2.0, 6.0], face="angry"), D("alc", "pose", "w4", pose="shrug", keep=True, face="sad")],
         shots=[WS(0, "prop:cartel", "medium", "chest", 4), WS("w4", ["alc", "prop:zapatos"], "medium", "chest", -8)]),
    # 43 grité por el agujero
    dict(SILLON, sitters=SITS, place={"pacu": [-1.25, 0, 0], "abuela": [1.25, 0, 0]}, contacts=[["pacu", "abuela", -1, "end"]],
         do=[SIT("pacu", "pacu", "smug"), SIT("abuela", "abuela", "joy"), D("pacu", "pose", "w2", pose={"arms.swing": [138, 138], "arms.twist": [30, 30], "head.nod": -30}, keep=True, face="scream"), D("abuela", "look", "w2", turn=30, nod=-10)],
         shots=[WS(0, ["pacu", "abuela"], "medium", "chest", 8), WS("w3", "pacu", "medium", "high", -10)]),
    # 44 ¡dejen de bailar!
    dict(PLAZA, dancers=MANY, dancers_until="w2", dancers_face="shock", place={"alc": [0, 3.6, 0]}, do=[BA("alc", "pump", 0, until="w2"), F("alc", "shock"), D("alc", "look", 0.3, nod=20)],
         shots=[WS(0, "alc", "wide", "high", 0)], sfx=[["ui_toggle", "w2", 0.8]]),
    # 45 cayeron todos
    dict(PLAZA, dancers=MANY, dancers_until=-1, dancers_fall=0.2, dancers_face="terror", fall_step=0.055, place={"alc": [0, 5.0, 180]}, do=[F("alc", "terror"), D("alc", "pose", 0.2, pose="hands_on_head", keep=True, face="terror")], frames=[FR("todos", 0, -4, 0, 18, 6, 8)],
         shots=[WS(0, "prop:todos", "medium", "high", 0, kick=0.3), WS("w2", "prop:todos", "wide", "high", 12)], sfx=[["thud", 0.2, 0.9], OV("scream_0", 0.25, 0.3), OV("scream_1", 0.5, 0.25), ["thud", 0.6, 0.7]]),
    # 46 hasta el alcalde
    dict(PLAZA, dancers=[], place={"alc": [0, 1.6, 0]}, holes=[[0, 1.6, "w2", 1.0]] + [[p[0], p[1], -1, 0.95] for p in MANY if p[1] < 0.5], do=[F("alc", "terror"), D("alc", "pose", 0, pose="shrug", keep=True, face="worried"), D("alc", "plunge", "w2 + 0.12", dur=0.6)],
         shots=[WS(0, "alc", "medium", "chest", 0, kick="w2")], sfx=[["boing", "w2", 0.5]]),
    # 47 el banquito sin respaldo
    dict(SILLON, sitters=SITS, place={"alc": [8.6, 2.6, 0], "rojo": [14.5, -1, 0], "kai": [8, -4.5, 0]}, props=[dict(prop="banquito", name="banquito", pos=[8.6, 2.6, 0])], frames=[FR("asiento", 8.6, 2.6, 0, 5.0, 6.4)],
         do=[SIT("alc", "banquito", "scream", recline=-6), SIT("rojo", "s3", "joy"), SIT("kai", "s1", "joy"), D("alc", "drop_in", "w3", height=20), D("alc", "pose", "w5", pose={"arms.swing": [20, 20], "head.nod": 22}, keep=True, face="sad"),
             F("alc", "blank", "w3 + 0.1"), D("rojo", "point", "w5", xy=[8.6, 2.6], face="joy")],
         shots=[WS(0, "prop:asiento", "medium", "chest", 12, kick="w3"), WS("w5", ["alc", "rojo"], "medium", "chest", -14)], sfx=[["thud", "w3", 0.7], ["boing", "w3 + 0.05", 0.7], OV("laugh_0", "w6", 0.3)]),
    # 48+49 una sola regla: si te levantas, vuelves arriba
    dict(SILLON, merge=2, sitters=SITS, place={"pacu": [-1.25, 0, 0], "abuela": [1.25, 0, 0], "kai": [8, -4.5, 0]}, contacts=[["pacu", "abuela", -1, "end"]],
         do=[SIT("pacu", "pacu", "happy"), SIT("abuela", "abuela", "sleep"), D("pacu", "pose", 0.1, pose={"rarm.swing": 150, "rarm.raise": 8}, keep=True, face="talk"), SIT("kai", "s1", "joy"), D("kai", "stand", "w7", face="happy"), F("kai", "scream", "w9"), D("kai", "launch", "w9", h=46, dur=0.7)],
         shots=[SH(0, "pacu", "medium", az=10), WS("w3", ["pacu", "abuela"], "medium", "chest", -10), WS("w6", "kai", "wide", "chest", -10)], sfx=[["ding", "w5", 0.5], ["boing", "w9", 0.6]]),
    # 50 dale like, voy por agua
    dict(SILLON, sitters=SITS, place={"pacu": [-1.25, 0, 0], "abuela": [1.25, 0, 0]}, contacts=[["pacu", "abuela", -1, "end"]], signs=[dict(text="LIKE", pos=[-1.9, 0.6, 6.3], show="w1", color="#3b82f6", size=0.7), dict(text="SUSCRÍBETE", pos=[1.2, 0.6, 7.7], show="w3", color="#ef4444", size=0.7)],
         do=[SIT("pacu", "pacu", "joy"), SIT("abuela", "abuela", "happy"), D("pacu", "point", 0.05, xy=[-1.0, 12.0], face="joy"), F("pacu", "happy", "w5"), D("pacu", "stand", "w8", face="happy"), F("abuela", "shock", "w9"), D("abuela", "look", "w8", turn=35)],
         shots=[WS(0, ["pacu", "abuela"], "medium", "chest", 0), WS("w5", ["pacu", "abuela"], "medium", "chest", 14)], sfx=[["ui_pop", "w1", 0.5]]),
    # 51 ¡ay, no!
    dict(SILLON, sitters=SITS, place={"pacu": [-1.25, 5.2, 0], "abuela": [1.25, 0, 0]}, contacts=[["pacu", "abuela", -1, "end"]],
         do=[SIT("abuela", "abuela", "shock"), D("pacu", "pose", 0.05, pose="hands_on_head", keep=True, face="terror"), D("pacu", "launch", "w1", h=46, dur=0.55), F("pacu", "scream", "w1"), D("abuela", "look", "w1", nod=-25)],
         shots=[WS(0, "pacu", "medium", "ground", 6, punch=0.1)], sfx=[["boing", "w1", 0.7]]),
]

cast = {"pacu": "pacu", "abuela": "grandma", "alc": "mayor", "doc": "doctor", "enf": "nora", "pac": "teacher", "nene": "remy", "vec": "gary", "mia": "mia", "kai": "jax", "rojo": "red"}
beats, k = [], 0
for b in B:
    b = dict(b)
    n = b.pop("merge", 1)
    b["text"] = " ".join(sents[k:k + n])
    k += n
    beats.append(b)
assert k == len(sents), (k, len(sents), sents[k:k + 3])
json.dump(dict(cast=cast, belly=False, wear={"pacu": [["zapatilla", "Left Leg"], ["zapatilla", "Right Leg"]]}, beats=beats),
          open(clip + "/plan.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
print(len(beats), "escenas")
