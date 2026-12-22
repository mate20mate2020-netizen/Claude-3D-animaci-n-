# Puesta en escena (plan.json) del Short "TU SOMBRA HACE LO QUE NO TE ATREVES".
# Uso (desde town-story-engine): python3 ../herramientas/plan_tu_sombra.py bounce/clips/tu_sombra
import json
import re
import sys

clip = sys.argv[1]
text = open(clip + "/script.txt", encoding="utf8").read()
sents = [s.strip() for s in re.findall(r'[^.!?]+[.!?"]*', text) if s.strip()]


def SH(at, on, size="medium", height="chest", az=0, **k):
    return dict(at=at, on=on, size=size, height=height, az=az, **k)


def WS(at, on, size="medium", height="chest", az=0, **k):       # world-angle shot (camera on the +y side)
    return SH(at, on, size, height, az, world_az=True, **k)


def FR(name, x, y, z=0.0, w=3.0, h=5.0, d=3.0):
    return dict(name=name, pos=[x, y, z], size=[w, d, h])


def D(who, do, at=0, **k):
    return dict(who=who, do=do, at=at, **k)


def F(who, face, at=0):
    return D(who, "face", at, face=face)


def OV(name, at, gain=0.6):
    return ["openverse/ov_" + name, at, gain]


UP = -1.6                                                        # stands on the gym stage
CLASS = dict(set="classroom_festival", life=[0, 0])
HALL = dict(set="school_hall", life=[2, 1])
GYM = dict(set="gym", life=[0, 0])
ROOM = dict(set="bedroom", look="room_night", life=[0, 0])
DINE = dict(set="dining_room", life=[0, 0])
MICRO = dict(prop="microphone", name="micrófono", pos=[1.5, -9.8, 1.6])
CROWD = {"mia": [-6.0, 7.0, 180], "kai": [-2.4, 8.6, 180], "bruno": [1.4, 7.0, 180], "ivy": [5.0, 8.6, 180],
         "profe": [8.4, 7.0, 180]}
CR = list(CROWD)


def crowd(**extra):
    return dict(CROWD, **extra)


B = [
    # 0 hook: Pacu is frozen, his shadow leaps, dances and steals the scene
    dict(set="school_front", life=[4, 2], place={"pacu": [-2.8, 1.5, 0], "som": [2.4, 1.5, 0]},
         do=[F("pacu", "worried"), F("som", "joy"), D("som", "jump", 0.05, height=4.5), D("som", "loop", "w4", kind="tantrum"),
             D("pacu", "shock", "w7")],
         shots=[WS(0, ["pacu", "som"], amount=0.45), WS("w4", "som", "medium", "ground", 20), SH("w8", "pacu", "close")],
         sfx=[["whoosh", 0, 0.7], ["rise", "w4", 0.5]]),
    # 1 crush: his shadow runs and hugs her
    dict(set="park", life=[0, 2], place={"kai": [-6.0, 1.0, -20], "ksom": [-3.2, 1.2, -90], "mia": [4.0, 1.2, 0]},
         do=[F("kai", "blushing"), D("kai", "pose", 0.1, pose="hands_on_face", face="blushing"), F("ksom", "love"),
             D("ksom", "run", "w4", to=[1.0, 1.2], stop=True), D("ksom", "hug", "w8", to="mia", until="end"), D("kai", "shock", "w8")],
         contacts=[["ksom", "mia", "w8", "end"]],
         shots=[SH(0, "kai"), WS("w4", ["ksom", "mia"], "medium", az=-28), WS("w8", ["ksom", "mia"], "medium", az=-10)],
         sfx=[OV("run_0", "w4", 0.4), OV("hug_0", "w8", 0.4)]),
    # 2 soup out of the window
    dict(DINE, place={"ivy": [8.0, -10.0, 0], "isom": [12.6, -10.8, 0]},
         props=[dict(prop="soup", name="sopa", pos=[9.3, -5.2, 3.05],
                     path=[[0, 9.3, -5.2, 0, 3.05, 0], ["w6", 9.3, -5.2, 0, 3.05, 0], ["w7", 10.4, -7.4, 120, 8.0, 60],
                           ["w9", 11.0, -12.9, 300, 7.5, 200], ["w10", 11.0, -18.0, 400, 3.0, 300]])],
         frames=[FR("ventana", 9.8, -10.5, 0, 6.5, 9.0)],
         do=[D("ivy", "sit", 0, on="chair5"), F("ivy", "sad"), F("isom", "evil"), D("isom", "pose", "w6", pose="both_arms_up", face="joy", keep=True),
             F("ivy", "shock", "w7")],
         shots=[WS(0, ["ivy", "prop:sopa"], "medium", "high", -20), WS("w4", "prop:ventana", "medium")],
         sfx=[["whoosh", "w6", 0.7], ["plate", "w10", 0.6]]),
    # 3 boss: dancing on the desk
    dict(set="office", life=[0, 0], place={"jefe": [-2.4, -6.6, -10], "gary": [-6.4, -2.0, -30], "gsom": [1.4, -3.0, 0, -3.1]},
         do=[F("jefe", "angry"), F("gary", "worried"), F("gsom", "joy"), D("jefe", "pose", 0.05, pose="hips", face="angry", keep=True),
             D("gsom", "loop", 0, kind="tantrum"), D("jefe", "shock", "w9"), F("jefe", "furious", "w11"), D("gary", "pose", "w9", pose="hands_on_head", face="scream", keep=True)],
         shots=[WS(0, ["jefe", "gary"], "medium"), WS("w7", ["gsom", "jefe"], "medium"), WS("w11", "gsom", "medium", "ground", 15)],
         sfx=[["boing", "w8", 0.5], ["boing", "w11", 0.5]]),
    # 4 I'm Pacu, I moved on a Monday
    dict(set="driveway", life=[2, 0], not_shown={"mud": "falso aviso: mudé = mudanza, no barro"}, place={"pacu": [0, 2.0, 0]},
         props=[dict(prop="moving_box", name="caja", pos=[-3.2, 0.6, 0]), dict(prop="moving_box", name="caja2", pos=[-3.0, 0.6, 1.8], yaw=12),
                dict(prop="moving_box", name="caja3", pos=[3.2, 0.2, 0], yaw=-15)],
         do=[D("pacu", "wave", 0.05), F("pacu", "worried", "w4"), D("pacu", "pose", "w4", pose="shrug", face="worried")],
         shots=[SH(0, "pacu"), SH("w4", "pacu", "close", az=15)]),
    # 5 the shadow gets out of the car first
    dict(set="driveway", life=[2, 0], place={"pacu": [-2.2, -3.0, 0, -0.95], "som": [2.6, -3.0, 0, -0.95]},
         props=[dict(prop="car", name="auto", pos=[0, -3.0, 0])],
         do=[F("pacu", "worried"), F("som", "joy"), D("som", "jump", "w2", dy=5.0, height=3.2), D("som", "sink", "w3", to=0.0),
             D("som", "pose", "w5", pose="both_arms_up", face="joy", keep=True), D("pacu", "shock", "w5")],
         shots=[WS(0, ["pacu", "som"], "medium"), WS("w5", ["pacu", "som"], "medium", az=20)],
         sfx=[OV("cardoor_0", "w1", 0.6), ["whoosh", "w2", 0.6]]),
    # 6 greets everyone, three friends; I hide behind dad
    dict(set="school_front", life=[3, 0], place={"som": [0, 1.4, 0], "kai": [-4.2, 0.6, -25], "mia": [4.0, 0.6, 25], "ivy": [8.2, -0.4, 25],
                                "dad": [-20.0, 1.5, 0], "pacu": [-16.9, -0.8, 0]},
         do=[D("som", "wave", 0.05), D("kai", "wave", "w1"), D("mia", "wave", "w2"), F("som", "joy", "w3"), D("som", "pose", "w4", pose="both_arms_up", face="joy"), D("ivy", "hop", "w4"),
             F("kai", "joy", "w3"), F("pacu", "worried"), D("dad", "pose", 0, pose="shrug", face="happy"), D("pacu", "look", "w9", turn=-25)],
         contacts=[["som", "mia", "w3", "w7"]],
         shots=[WS(0, ["som", "kai", "mia"]), WS("w3", ["som", "mia", "ivy"], "medium"), WS("w7", ["dad", "pacu"], "medium"), SH("w11", "pacu", "close", az=15)]),
    # 7 school was worse
    dict(HALL, life=[0, 1], place={"pacu": [-2.6, -2.0, 0], "som": [2.4, -2.0, 0]},
         do=[D("pacu", "walk", 0, to=[-2.6, 1.5]), F("pacu", "sad"), F("som", "joy"), D("som", "loop", 0, kind="tantrum")],
         shots=[WS(0, ["pacu", "som"], "medium")]),
    # 8 who wants to sing at the festival?
    dict(CLASS, place={"profe": [0, 1.0, 0], "mia": [-6.5, -4.0, 0], "kai": [6.5, -4.0, 0]},
         do=[F("profe", "happy"), D("profe", "point", 0.1, xy=[-1.0, 20.0]), D("profe", "pose", "w4", pose="both_arms_up", face="joy")],
         shots=[SH(0, "profe"), SH("w4", "profe", "wide", "chest", 0)], sfx=[["ding", "w8", 0.5]]),
    # 9 I looked at the floor
    dict(CLASS, place={"pacu": [-3.5, -6.0, 0]},
         do=[D("pacu", "sit", 0, on="desk1"), F("pacu", "worried"), D("pacu", "look", "w1", nod=30)],
         shots=[SH(0, "pacu", "close")]),
    # 10 my shadow raised both hands
    dict(CLASS, place={"pacu": [-3.5, -6.0, 0], "som": [0.4, -0.6, 0]},
         do=[D("pacu", "sit", 0, on="desk1"), F("pacu", "shock", "w3"), D("som", "pose", "w2", pose="both_arms_up", face="joy", keep=True), D("som", "jump", "w3", height=2.5)],
         shots=[WS(0, ["pacu", "som"], "medium"), SH("w4", "som", "medium", "ground")], sfx=[["boing", "w3", 0.6]]),
    # 11+12 Perfect, Pacu! You sing on Friday!
    dict(CLASS, merge=2, place={"profe": [2.5, 1.0, 20], "pacu": [-3.5, -6.0, 0]},
         do=[D("pacu", "sit", 0, on="desk1"), D("profe", "point", 0.05, xy=[-6, 12], face="joy"), F("pacu", "terror", "w2"), D("pacu", "pose", "w2", pose="hands_on_head", face="terror", keep=True)],
         shots=[SH(0, "profe"), SH("w2", "pacu", "close", punch="w3")], sfx=[OV("sting_1", "w2", 0.4)]),
    # 13 only one boy had no shadow
    dict(HALL, life=[0, 0], place={"mia": [-6.4, -1.0, 0], "msom": [-9.0, -2.0, 0], "kai": [6.4, -1.0, 0], "ksom": [9.0, -2.0, 0], "bruno": [0, 1.2, 0]},
         do=[F("bruno", "angry"), D("bruno", "pose", 0.05, pose="arms_crossed", face="angry", keep=True), D("mia", "look", 0.4, turn=-35), D("kai", "look", 0.4, turn=35),
             F("mia", "sus"), F("kai", "sus"), F("msom", "worried"), F("ksom", "worried")],
         shots=[WS(0, ["mia", "msom"], "medium"), WS("w2", ["bruno"], "wide")]),
    # 14 Bruno, the meanest
    dict(HALL, life=[0, 0], place={"bruno": [-1.4, 1.0, -20], "ivy": [3.4, 0.8, 20]}, frames=[FR("empujón", 2.9, 0.8, 0, 10.0, 5.0)],
         do=[F("bruno", "smug"), D("bruno", "point", "w1", xy=[8, 6], face="evil"), D("ivy", "fall_back", "w3"), F("ivy", "cry", "w3")],
         shots=[SH(0, "bruno", "close"), WS("w2", "prop:empujón", "wide", kick="w3")]),
    # 15 I'm not afraid of anything
    dict(HALL, life=[0, 1], place={"bruno": [0, 1.2, 0]},
         do=[D("bruno", "pose", 0.05, pose="flex_r", face="smug", keep=True), D("bruno", "pose", "w5", pose="flex_l", face="smug", keep=True)],
         shots=[SH(0, "bruno", "medium", "ground"), SH("w5", "bruno", "close")]),
    # 16 that's why my shadow left
    dict(HALL, life=[0, 1], place={"bruno": [0, 1.2, 0]},
         do=[D("bruno", "pose", 0.05, pose="shrug", face="angry", keep=True), F("bruno", "sad", "w5"), D("bruno", "look", "w4", turn=35, nod=20)],
         shots=[SH(0, "bruno", "medium", az=-15), SH("w4", "bruno", "close", az=10)]),
    # 17 crying in the empty gym
    dict(GYM, look="gym_dim", place={"pacu": [-2.6, 13.0, 180], "kai": [2.6, 13.0, 180]},
         frames=[FR("escenario", 0, -9, 0, 14, 11)],
         do=[F("pacu", "worried"), F("kai", "worried"), D("pacu", "look", "w8", turn=40), D("kai", "look", "w8", turn=-40), D("pacu", "face", "w10", face="terror"), D("kai", "face", "w10", face="terror")],
         shots=[WS(0, "prop:escenario", "medium", move="push", amount=0.5), WS("w7", ["pacu", "kai"], "medium", az=180), SH("w11", "pacu", "close")],
         sfx=[OV("sob_0", "w4", 0.45)]),
    # 18 nobody knew who
    dict(GYM, look="gym_dim", place={"pacu": [-2.6, 13.0, 180], "kai": [2.6, 13.0, 180]},
         do=[D("pacu", "pose", "w1", pose="shrug", face="worried", keep=True), D("kai", "pose", "w2", pose="shrug", face="sus", keep=True)],
         shots=[WS(0, ["pacu", "kai"], "medium", az=195)]),
    # 19 the night before: this is all your fault!
    dict(ROOM, place={"pacu": [-2.2, 2.0, -35], "som": [2.2, 2.0, 35]},
         do=[F("pacu", "angry"), F("som", "happy"), D("pacu", "point", "w5", xy=[2.2, 3.5], angry=True, face="furious"), F("som", "shock", "w9"), F("som", "sad", "w12")],
         shots=[WS(0, ["pacu", "som"], "medium"), SH("w5", "pacu", "close", az=-10), SH("w11", "som", "close", az=10)]),
    # 20 leave me alone!
    dict(ROOM, place={"pacu": [-2.2, 2.0, -20]},
         do=[D("pacu", "pose", 0, pose="both_arms_up", face="scream", keep=True)],
         shots=[SH(0, "pacu", "close", punch="w1")]),
    # 21 and it left
    dict(ROOM, place={"som": [1.5, 1.0, -40], "pacu": [-3.4, 0.4, -60]},
         do=[F("som", "cry"), D("som", "walk", 0, to=[5.6, 3.2]), F("pacu", "sad")],
         shots=[SH(0, "som", "medium", az=0, follow=True)]),
    # 22 Friday came
    dict(GYM, place=crowd(), do=[F("bruno", "smug"), F("mia", "happy"), D("kai", "hop", 0.1), D("ivy", "wave", 0.2)],
         shots=[WS(0, CR, "medium", "high", 180)]),
    # 23 on stage, opened my mouth, nothing came out
    dict(GYM, place={"pacu": [-6.0, -10.6, -90, UP]}, props=[MICRO],
         do=[F("pacu", "worried"), D("pacu", "walk", 0, to=[-0.2, -10.6]), D("pacu", "turn", "w5", yaw=0), F("pacu", "scream", "w7"), F("pacu", "terror", "w9"), D("pacu", "look", "w10", turn=20)],
         shots=[WS(0, "pacu", "medium", follow=True, az=-28), WS("w5", ["pacu", "prop:micrófono"], "medium"), SH("w8", "pacu", "close")],
         sfx=[OV("mic_0", "w7", 0.4), OV("heartbeat_0", "w9", 0.6)]),
    # 24 everybody stared
    dict(GYM, place=crowd(), do=[F(c, "blank") for c in CR], shots=[WS(0, ["mia", "kai", "bruno"], "medium", "high", 180)]),
    # 25 Bruno laughed
    dict(GYM, place=crowd(), do=[D("bruno", "point", 0, xy=[0, -12], face="joy")] + [F(c, "worried") for c in ("mia", "kai", "ivy")],
         shots=[SH(0, "bruno", "medium")], sfx=[OV("laugh_0", 0, 0.45)]),
    # 26 then I saw her
    dict(GYM, place={"pacu": [-0.2, -10.6, 0, UP]}, props=[MICRO], do=[F("pacu", "worried"), D("pacu", "shock", "w2")],
         shots=[SH(0, "pacu", "close", punch="w3")], sfx=[["rise", "w1", 0.5]]),
    # 27 my shadow at the back, hugging another shadow
    dict(GYM, place={"som": [-0.9, 13.0, 160], "bsom": [0.9, 13.0, 200]}, frames=[FR("abrazo", 0, 13, 0, 4.2, 5.0)],
         do=[D("som", "hug", "w0", to="bsom", face="sad", until="end", cheat=-1), F("bsom", "cry", "w1")],
         contacts=[["som", "bsom", "w0", "end"]],
         shots=[WS(0, "prop:abrazo", "wide", az=180, amount=0.5), WS("w4", "prop:abrazo", "medium", az=165)]),
    # 28 a tiny one, crying
    dict(GYM, place={"bsom": [0, 13.0, 180]}, frames=[FR("chiquita", 0, 13, 0, 2.6, 3.4)],
         do=[D("bsom", "pose", 0, pose="hands_on_face", face="cry"), D("bsom", "pose", "w3", pose="neutral", face="sob")],
         shots=[WS(0, "prop:chiquita", "medium", az=180)], sfx=[OV("sob_1", 0, 0.45)]),
    # 29 it was Bruno's
    dict(GYM, place=crowd(), do=[F("bruno", "happy"), D("bruno", "shock", "w3")], shots=[SH(0, "bruno", "close", punch="w4")], sfx=[OV("sting_1", "w3", 0.35)]),
    # 30 it had never left
    dict(GYM, place={"bsom": [-9.0, 12.4, 180]}, frames=[FR("chiquita", -9, 12.4, 0, 2.6, 3.4)],
         do=[D("bsom", "sit", 0, on="floor"), F("bsom", "sad")], shots=[WS(0, "prop:chiquita", "wide", az=180)]),
    # 31 it hid there to do the one thing Bruno didn't dare: cry
    dict(GYM, place={"bsom": [-9.0, 12.4, 180], "bruno": [1.4, 5.0, 180]}, frames=[FR("chiquita", -9, 12.4, 0, 2.6, 3.4)],
         do=[D("bsom", "sit", 0, on="floor"), F("bsom", "cry"), D("bruno", "pose", 0, pose="arms_crossed", face="angry", keep=True), F("bruno", "sad", "w9"), F("bsom", "sob", "w11")],
         shots=[WS(0, "prop:chiquita", "medium", az=165), SH("w5", "bruno", "medium"), WS("w11", "prop:chiquita", "medium", az=195)], sfx=[OV("sob_0", "w11", 0.4)]),
    # 32 Bruno, I think this is yours
    dict(GYM, place={"pacu": [-4.4, 0.5, 0], "bsom": [-0.4, 0.8, 0], "bruno": [3.9, 0.5, 30]},
         do=[F("pacu", "happy"), F("bruno", "sus"), F("bsom", "sad"), D("pacu", "point", "w6", xy=[-0.4, 3.0], face="happy"), D("bruno", "shock", "w9")],
         shots=[WS(0, ["pacu", "bsom", "bruno"], "medium"), SH("w6", "pacu", "medium"), WS("w9", ["bsom", "bruno"], "medium")]),
    # 33 he looked at his shadow
    dict(GYM, place={"bsom": [-0.8, 0.8, -30], "bruno": [2.9, 0.5, 35]},
         do=[F("bruno", "worried"), D("bruno", "look", 0.1, turn=20, nod=22), F("bsom", "sad"), D("bsom", "look", 0.2, turn=-20, nod=-15)],
         shots=[WS(0, ["bsom", "bruno"], "medium")]),
    # 34 his lip trembled
    dict(GYM, place={"bruno": [2.6, 0.5, 10]}, do=[F("bruno", "sad"), F("bruno", "teary", "w3")], shots=[SH(0, "bruno", "close", amount=0.4)]),
    # 35 and hugged it, crying in front of everybody
    dict(GYM, place={"bsom": [-0.1, 1.0, -70], "bruno": [1.8, 1.0, 60], "mia": [-5.4, -2.6, -20], "kai": [6.6, -2.6, 20]},
         do=[D("bruno", "hug", 0.1, to="bsom", face="cry", until="end"), F("bruno", "sob", "w3"), F("mia", "teary"), F("kai", "sad")],
         contacts=[["bruno", "bsom", "w0", "end"]],
         shots=[WS(0, ["bruno", "bsom"], "medium"), WS("w4", ["bruno", "bsom", "mia", "kai"], "medium")], sfx=[OV("hug_1", 0.1, 0.3)]),
    # 36 nobody laughed
    dict(GYM, place={"mia": [-3.4, 7.0, 180], "kai": [0, 8.0, 180], "ivy": [3.4, 7.0, 180]},
         do=[F("mia", "teary"), F("kai", "sad"), F("ivy", "cry")], shots=[WS(0, ["mia", "kai", "ivy"], "medium", az=180)]),
    # 37 I gave him a microphone
    dict(GYM, place={"pacu": [-2.0, 0.8, -35], "bruno": [2.0, 0.8, 35]},
         do=[F("bruno", "teary"), D("pacu", "hold", 0, item="mic", until="w3"), F("pacu", "happy"), D("bruno", "hold", "w3", item="mic"), F("bruno", "shock", "w3")],
         contacts=[["pacu", "bruno", "w0", "end"]], shots=[WS(0, ["pacu", "bruno"], "medium")]),
    # 38 will you sing with me?
    dict(GYM, place={"pacu": [-1.7, 0.8, -15]}, do=[D("pacu", "hold", 0, item="mic", arm="down"), F("pacu", "happy"), D("pacu", "look", 0.2, turn=-15)],
         shots=[SH(0, "pacu", "close")]),
    # 39 we sang horribly
    dict(GYM, place={"pacu": [-2.0, -10.4, 0, UP], "bruno": [2.0, -10.4, 0, UP]},
         do=[D("pacu", "hold", 0, item="mic", face="scream"), D("bruno", "hold", 0, item="mic", face="scream"), D("pacu", "look", 0.35, nod=-18, turn=-12), D("bruno", "look", 0.5, nod=-18, turn=12), D("pacu", "look", 0.9, nod=10, turn=10), D("bruno", "look", 1.05, nod=8, turn=-10)],
         shots=[WS(0, ["pacu", "bruno"], "medium")], sfx=[OV("mic_0", 0.1, 0.6)]),
    # 40 two windows broke
    dict(GYM, place={"pacu": [-2.0, -10.4, 0, UP], "bruno": [2.0, -10.4, 0, UP]},
         props=[dict(prop="window_broken", name="ventanas", pos=[15.5, -16.3, 5.5], show="w2"), dict(prop="window_broken", name="ventana2", pos=[-15.5, -16.3, 5.5], show="w3")]
         + [dict(prop="glass_shard", name="vidrio%d" % i, pos=[x, -16, 7], show=w,
                 path=[[0, x, -16, 0, z, 0], [w, x, -16, 0, z, 0], [dt, x + dx, -13.0 + i % 3, 200, 0.1, 300]])
            for i, (x, z, w, dt, dx) in enumerate(((14.5, 7, "w2", "w4", 1), (15.8, 9, "w2", "w4", -1), (16.6, 8, "w2", "w4", 1.5), (15.2, 6.5, "w2", "w4", -2.5),
                                                   (-14.5, 7, "w3", 1.75, -1), (-15.8, 9, "w3", 1.75, 1), (-16.6, 8, "w3", 1.75, -1.5), (-15.2, 6.5, "w3", 1.75, 2.5)))],
         frames=[FR("v1", 15.5, -16, 2.5, 7, 9), FR("v2", -15.5, -16, 2.5, 7, 9)],
         do=[F("pacu", "scream"), F("bruno", "scream")],
         shots=[WS(0, "prop:v1", "medium", kick="w2"), WS("w3", "prop:v2", "medium", kick="w3")],
         sfx=[OV("glass_0", "w2", 0.7), OV("glass_1", "w3", 0.7)]),
    # 41 but this time my shadow did nothing
    dict(GYM, place={"som": [0, 9.0, 180], "mia": [-4.6, 9.4, 180], "kai": [4.6, 9.4, 180]},
         do=[F("som", "happy"), D("som", "alive", 0), D("mia", "hop", 0.2), D("kai", "hop", 0.5), F("mia", "joy"), F("kai", "joy")],
         shots=[WS(0, ["som", "mia", "kai"], "medium", az=180), SH("w5", "som", "close")]),
    # 42 it just sat down and clapped
    dict(GYM, place={"som": [-2.5, 9.0, 180], "bsom": [2.5, 9.0, 180]}, frames=[FR("sentados", 0, 9, 0, 9.0, 4.4)],
         do=[D("som", "sit", 0, on="floor"), D("bsom", "sit", 0.1, on="floor"), D("som", "loop", 0.5, kind="clap"), D("bsom", "loop", 0.6, kind="clap"), F("som", "joy"), F("bsom", "joy")],
         shots=[WS(0, "prop:sentados", "wide", az=180)], sfx=[OV("applause_0", 0.5, 0.35)]),
    # 43 because at last I had dared
    dict(GYM, place={"pacu": [0, -10.2, 0, UP]}, do=[D("pacu", "hold", 0, item="mic", arm="down"), F("pacu", "happy"), D("pacu", "pose", "w5", pose="both_arms_up", face="joy", keep=True)],
         shots=[SH(0, "pacu", "medium", "ground", 15), SH("w5", "pacu", "medium")], sfx=[["sparkle", "w6", 0.6]]),
    # 44 now I dare everything
    dict(DINE, place={"pacu": [-0.6, 2.0, 0]}, do=[D("pacu", "pose", 0, pose="hips", face="smug", keep=True), D("pacu", "pose", "w3", pose="both_arms_up", face="joy", keep=True)],
         shots=[SH(0, "pacu", "medium", "ground")]),
    # 45 well, almost
    dict(DINE, place={"pacu": [-0.6, 2.0, 0]}, do=[F("pacu", "sus"), D("pacu", "look", "w2", turn=-35), F("pacu", "worried", "w2")],
         shots=[SH(0, "pacu", "close")]),
    # 46 I haven't told mom I broke her lamp
    dict(DINE, place={"pacu": [-1.8, 2.0, 0], "mom": [9.0, 0.5, -60]}, props=[dict(prop="lamp_broken", name="lámpara", pos=[1.6, 2.0, 0], scale=1.2)],
         do=[D("pacu", "point", "w8", xy=[1.6, 4.0], face="worried"), F("pacu", "worried"), F("mom", "happy")],
         shots=[SH(0, "pacu", "close"), WS("w5", ["pacu", "prop:lámpara"], "medium")], sfx=[["ding", "w9", 0.4]]),
    # 47 hey, where's my shadow?
    dict(DINE, place={"pacu": [-0.6, 2.0, 0]}, do=[F("pacu", "worried"), D("pacu", "look", 0.1, turn=45), D("pacu", "look", "w3", turn=-45), F("pacu", "terror", "w4")],
         shots=[SH(0, "pacu", "medium"), SH("w3", "pacu", "close")]),
    # 48-50 no! come back! not the kitchen!
    dict(DINE, merge=3, place={"som": [-6.0, 1.0, -90], "pacu": [-10.0, 2.6, -90], "mom": [8.6, 0.5, 20]},
         do=[D("som", "hold", 0, item="lamp_broken", face="evil"), D("som", "run", 0, to=[5.4, 1.0], stop=True), D("pacu", "run", 0.1, to=[1.6, 2.6], stop=True), F("pacu", "scream"),
             F("som", "evil"), F("mom", "happy"), D("mom", "shock", "w3"), F("mom", "furious", "w5")],
         shots=[WS(0, "som", "medium", follow=True, az=-50), WS("w2", ["som", "mom"], "medium", az=-35), SH("w4", "pacu", "close", az=-30)],
         sfx=[OV("run_1", 0, 0.5), ["whoosh", 0, 0.5]]),
    # 51 call to action
    dict(DINE, place={"pacu": [-2.4, 2.0, 0], "som": [2.4, 2.0, 0]},
         do=[D("pacu", "point", 0.05, xy=[0, 20], face="happy"), F("som", "evil"), D("som", "pose", "w4", pose="hips", face="evil", keep=True), F("pacu", "worried", "w8")],
         shots=[WS(0, ["pacu", "som"], "medium"), SH("w5", "som", "close", punch="w8")], sfx=[["ding", "w2", 0.5]]),
]

beats, si = [], 0
for b in B:
    n = b.pop("merge", 1)
    beats.append(dict(b, text=" ".join(sents[si:si + n])))
    si += n
assert si == len(sents), (si, len(sents))
cast = {"pacu": "pacu", "som": "pacu_sombra", "bruno": "red", "bsom": "red_sombra_mini", "kai": "kai", "ksom": "kai_sombra", "mia": "mia",
        "msom": "mia_sombra", "ivy": "ivy", "isom": "ivy_sombra", "gary": "gary", "gsom": "gary_sombra", "jefe": "principal",
        "profe": "teacher", "dad": "dad", "mom": "mom"}
json.dump(dict(cast=cast, belly=False, beats=beats), open(clip + "/plan.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
print(len(beats), "beats")
