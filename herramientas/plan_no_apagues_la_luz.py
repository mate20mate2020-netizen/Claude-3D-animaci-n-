# Puesta en escena (plan.json) del Short "NO APAGUES LA LUZ".
# Uso (desde town-story-engine): python3 ../herramientas/plan_no_apagues_la_luz.py bounce/clips/no_apagues_la_luz
import json
import re
import sys

clip = sys.argv[1]
text = open(clip + "/script.txt", encoding="utf8").read()
sents = [s.strip() for s in re.findall(r'[^.!?]+[.!?"]*', text) if s.strip()]


def L(id, at, pose="stand", **k):                      # El Largo
    return dict(id=id, at=at, style="largo:" + pose, scale=1.0, **k)


def FR(name, x, y, z=0.0, h=10.0, w=3.2):              # invisible framing box (for shots on El Largo)
    return dict(name=name, pos=[x, y, z], size=[w, w, h])


def SH(at, on, size="medium", height="chest", az=0, **k):
    return dict(at=at, on=on, size=size, height=height, az=az, **k)


def OV(name, at, gain=0.6):
    return ["openverse/ov_" + name, at, gain]


def LUZ(x, y, z=0.0, scale=2.6, **k):                  # la lucecita
    return dict(prop="night_light", name="lucecita", pos=[x, y, z], scale=scale, **k)


NIGHT_ROOM = dict(set="bedroom", look="room_night", life=[0, 0])
NIGHT_DINE = dict(set="dining_room", look="room_night", life=[0, 0])
DINE = dict(set="dining_room", life=[0, 0])
ROOM = dict(set="bedroom", life=[0, 0])
LUZ_POS = (3.8, -5.6)                                    # night light on the bedroom floor
SIT_POS = (1.4, -5.2)                                    # where El Largo crouches next to it

B = [
    # 0 hook: night street, El Largo strides in at a kid by a street lamp
    dict(set="school_front", look="night", life=[0, 0],
         place={"ben": [-3.0, 1.0, 30]},
         props=[dict(prop="lamp", name="luz", pos=[-5.5, -0.5, 0], scale=1.6)],
         turkeys=[L("l0", [7.5, -2.0, 90], "walk:1.8", walk=[[0, 1.5, 0.5]], speed=6.5)],
         frames=[FR("largo", 1.5, 0.5)],
         do=[dict(who="ben", do="face", face="worried", at=0), dict(who="ben", do="look", turn=-60, at="w2"),
             dict(who="ben", do="shock", at="w7"), dict(who="ben", do="face", face="scream", at="w7")],
         shots=[SH(0, ["ben", "prop:largo"], "medium", "chest", 0, world_az=True, move="push", amount=0.45),
                SH("w6", "prop:largo", "medium", "chest", 15, world_az=True, punch="w7")],
         sfx=[OV("sting_0", 0, 0.7), OV("shriek_0", "w7", 0.6)]),
    # 1 twice my dad's size, arms like sticks
    dict(set="driveway", look="night", life=[0, 0], place={"dad": [-2.6, 1.5, 30]},
         turkeys=[L("l1", [2.0, 0.0, -20], "stand", hide="w7"), L("l1b", [2.0, 0.0, -20], "reach", show="w7")],
         frames=[FR("largo", 2.0, 0.0)],
         do=[dict(who="dad", do="look", turn=-40, at="w1"), dict(who="dad", do="face", face="shock", at="w2")],
         shots=[SH(0, ["dad", "prop:largo"], "wide", "chest", 0, world_az=True),
                SH("w7", "prop:largo", "medium", "chest", 15)]),
    # 2 nobody switches off the light
    dict(DINE, place={"mom": [-3.0, 1.0, 20], "dad": [3.0, 1.0, -20]},
         props=[dict(prop="lamp", name="luz", pos=[0, 0.5, 0], scale=1.3)],
         do=[dict(who="mom", do="point", xy=[0, 0.5], face="sus", at="w2"), dict(who="dad", do="nod", at="w4")]),
    # 3 never.
    dict(DINE, place={"dad": [0.5, 1.0, 0]},
         do=[dict(who="dad", do="pose", pose="arms_crossed", face="angry", at=0, keep=True)],
         shots=[SH(0, "dad", "close", "chest", 0)]),
    # 4 not at school
    dict(set="school_hall", place={"mia": [0.0, -1.5, 0]}, life=[3, 0],
         do=[dict(who="mia", do="walk", to=[0.0, 1.5], at=0), dict(who="mia", do="face", face="happy", at=0)],
         shots=[SH(0, "mia", "medium", "chest", 0, follow=True)]),
    # 5 not in the street (street lamps on at night)
    dict(set="school_front", look="night", life=[2, 1], place={"ben": [-2, 1.5, 0]},
         props=[dict(prop="lamp", name="luz", pos=[-5, 0, 0], scale=1.6), dict(prop="lamp", name="lamp2", pos=[5, 0, 0], scale=1.6)],
         do=[dict(who="ben", do="walk", to=[2, 1.5], at=0)]),
    # 6 not even to sleep
    dict(ROOM, place={"mia": [-8.5, -3.0, 0]},
         props=[dict(prop="lamp", name="luz", pos=[-3.2, -6.0, 0], scale=1.1)],
         do=[dict(who="mia", do="sleep", on="bed", at=0)]),
    # 7 I'm Pacu
    dict(ROOM, place={"pacu": [0, 1.0, 0]},
         do=[dict(who="pacu", do="wave", face="happy", at=0)], shots=[SH(0, "pacu", "medium", "chest", 0)]),
    # 8 and yes, I sleep in boxers
    dict(ROOM, place={"pacu": [0, 1.0, 0]},
         do=[dict(who="pacu", do="pose", pose="shrug", face="blushing", at="w1")],
         shots=[SH(0, "pacu", "wide", "chest", 20)]),
    # 9 that doesn't matter now
    dict(ROOM, place={"pacu": [0, 1.0, 0]},
         do=[dict(who="pacu", do="point", xy=[0, 20], face="neutral", at="w0")],
         shots=[SH(0, "pacu", "close", "chest", -10)]),
    # 10 the electricity bill is the most expensive in town
    dict(DINE, place={"dad": [0.5, 1.0, 0]},
         do=[dict(who="dad", do="hold", item="homework", at=0), dict(who="dad", do="face", face="shock", at="w2"),
             dict(who="dad", do="face", face="terror", at="w9")],
         shots=[SH(0, "dad", "medium", "chest", 15), SH("w8", "dad", "close", "chest", -15, punch="w9")]),
    # 11 one day dad said: that's it.
    dict(DINE, place={"dad": [1.5, 1.0, -20], "pacu": [-3.0, 1.5, 20]},
         do=[dict(who="dad", do="pose", pose="hips", face="angry", at="w4"), dict(who="pacu", do="face", face="worried", at="w5")],
         shots=[SH(0, ["dad", "pacu"], "wide", "chest", 0, world_az=True), SH("w4", "dad", "medium", "chest", 0)]),
    # 12 tonight we switch everything off
    dict(DINE, place={"dad": [1.5, 1.0, -20], "pacu": [-3.0, 1.5, 20]},
         do=[dict(who="dad", do="point", xy=[0, -12], face="angry", at=0), dict(who="pacu", do="shock", at="w2")],
         shots=[SH(0, "dad", "close", "chest", -10), SH("w2", "pacu", "medium", "chest", 15)]),
    # 13 and he switched off the light: dad at the lamp, then dark
    dict(DINE, text_split=2, place={"dad": [2.2, 1.5, -60]},
         props=[dict(prop="lamp", name="luz", pos=[4.5, 0.5, 0], scale=1.3)],
         do=[dict(who="dad", do="point", xy=[4.5, 0.5], face="smug", at=0)],
         shots=[SH(0, ["dad", "prop:luz"], "medium", "chest", 0)]),
    dict(NIGHT_DINE, place={"dad": [2.2, 1.5, -60]},
         props=[dict(prop="lamp", name="luz", pos=[4.5, 0.5, 0], scale=1.3)],
         do=[dict(who="dad", do="face", face="worried", at=0.3)],
         shots=[SH(0, ["dad", "prop:luz"], "medium", "chest", 0)], sfx=[OV("switch_0", 0, 0.7)]),
    # 14 at first, nothing (Pacu in bed in the dark)
    dict(NIGHT_ROOM, place={"pacu": [-8.5, -3.0, 0]},
         do=[dict(who="pacu", do="lie", x=-8.5, y=-3.0, z=2.5, yaw=-90, at=0), dict(who="pacu", do="face", face="worried", at="w1")],
         shots=[SH(0, "pacu", "medium", "high", 10)], sfx=[OV("heartbeat_0", 0, 0.35)]),
    # 15 then I heard footsteps
    dict(NIGHT_DINE, turkeys=[L("l15", [-13, -1.0, -90], "walk", walk=[[0, 4, -1.0]], speed=4.5)],
         shots=[SH(0, {"x": -8, "y": -1.0, "yaw": 0}, "wide", "ground", 0, world_az=True)],
         sfx=[OV("creak_0", 0, 0.6)]),
    # 16 very long footsteps
    dict(NIGHT_DINE, turkeys=[L("l16", [-6, 1.0, -90], "walk", walk=[[0, 10, 1.0]], speed=4.5)],
         shots=[SH(0, {"x": 0, "y": 1.0, "yaw": 0}, "medium", "ground", 30, world_az=True)],
         sfx=[OV("creak_1", 0, 0.6)]),
    # 17 he was in my room
    dict(NIGHT_ROOM, place={"pacu": [-3.5, 1.5, 30]}, turkeys=[L("l17", [2.5, -4.0, 60], "stand")],
         frames=[FR("largo", 2.5, -4.0)],
         do=[dict(who="pacu", do="shock", at="w1")],
         shots=[SH(0, ["pacu", "prop:largo"], "medium", "chest", 20, world_az=True)], sfx=[OV("sting_1", 0, 0.6)]),
    # 18 looking at me
    dict(NIGHT_ROOM, turkeys=[L("l18", [2.5, -4.0, 60], "stand")],
         frames=[FR("cara", 2.5, -3.6, z=7.0, h=3.4, w=3.0)],
         shots=[SH(0, "prop:cara", "medium", "chest", 30, move="push", amount=0.35)], sfx=[OV("whoosh_dark_0", 0, 0.5)]),
    # 19 with his arms stretched out
    dict(NIGHT_ROOM, place={"pacu": [-3.5, 1.5, 30]}, turkeys=[L("l19", [2.5, -4.0, 70], "reach")],
         frames=[FR("largo", 2.0, -4.0, w=6.0)],
         do=[dict(who="pacu", do="face", face="terror", at=0)],
         shots=[SH(0, "prop:largo", "medium", "chest", -45)]),
    # 20 I screamed
    dict(NIGHT_ROOM, place={"pacu": [-3.5, 1.5, 30]},
         do=[dict(who="pacu", do="shock", at=0), dict(who="pacu", do="face", face="scream", at=0)],
         shots=[SH(0, "pacu", "close", "chest", 0, punch=0.1)], sfx=[OV("scream_0", 0, 0.55)]),
    # 21 he screamed
    dict(NIGHT_ROOM, turkeys=[L("l21", [2.5, -4.0, 60], "scream")],
         frames=[FR("largo", 2.5, -4.0, w=6.0)],
         shots=[SH(0, "prop:largo", "medium", "chest", 30, punch=0.1)], sfx=[OV("scream_1", 0, 0.55)]),
    # 22 we both screamed
    dict(NIGHT_ROOM, place={"pacu": [-3.5, 1.5, 30]}, turkeys=[L("l22", [2.5, -4.0, 60], "scream")],
         frames=[FR("largo", 2.5, -4.0, w=6.0)],
         do=[dict(who="pacu", do="face", face="scream", at=0)],
         shots=[SH(0, ["pacu", "prop:largo"], "medium", "chest", 20, world_az=True)],
         sfx=[OV("scream_0", 0, 0.45), OV("scream_1", 0.15, 0.45)]),
    # 23 I ran through the whole house, and he ran after me
    dict(NIGHT_DINE, place={"pacu": [-13, 2.0, -90]},
         turkeys=[L("l23", [-19, 2.0, -90], "walk:2.2", walk=[[0.5, 16, 2.0]], speed=8.0)],
         do=[dict(who="pacu", do="run", to=[14, 2.0], at=0), dict(who="pacu", do="face", face="scream", at=0)],
         shots=[SH(0, "pacu", "wide", "chest", 30, follow=True), SH("w5", "pacu", "wide", "ground", -20, follow=True)],
         sfx=[OV("run_0", 0, 0.5)]),
    # 24 dad hid under the table
    dict(NIGHT_DINE, place={"dad": [0, -6.0, 0]},
         do=[dict(who="dad", do="lie", x=0, y=-6.0, z=0.2, yaw=90, at=0), dict(who="dad", do="face", face="terror", at=0)],
         shots=[SH(0, "dad", "medium", "ground", 0)]),
    # 25 thanks, dad
    dict(NIGHT_DINE, place={"pacu": [0.5, 1.5, 0]},
         do=[dict(who="pacu", do="pose", pose="arms_crossed", face="sus", at=0, keep=True)],
         shots=[SH(0, "pacu", "close", "chest", 10)]),
    # 26 then I saw something strange
    dict(NIGHT_ROOM, place={"pacu": [-3.5, 2.0, 10]},
         do=[dict(who="pacu", do="look", turn=40, at=0), dict(who="pacu", do="face", face="sus", at="w1")],
         shots=[SH(0, "pacu", "medium", "chest", -15)]),
    # 27 El Largo wasn't chasing me
    dict(NIGHT_ROOM, place={"pacu": [-3.5, 2.0, 30]},
         turkeys=[L("l27", [1.0, 5.0, 175], "walk", walk=[[0, 1.6, -4.6]], speed=3.8)],
         do=[dict(who="pacu", do="face", face="shock", at="w2"), dict(who="pacu", do="look", turn=-60, at="w4")],
         shots=[SH(0, "pacu", "wide", "chest", 0, world_az=True)]),
    # 28 he was chasing my room's night light
    dict(NIGHT_ROOM, props=[LUZ(*LUZ_POS)], turkeys=[L("l28", [-0.5, -2.5, -120], "walk", walk=[[0, SIT_POS[0], SIT_POS[1]]], speed=2.5)],
         frames=[FR("largo", SIT_POS[0], SIT_POS[1])],
         shots=[SH(0, "prop:lucecita", "medium", "chest", -20), SH("w3", ["prop:largo", "prop:lucecita"], "medium", "chest", 10)],
         sfx=[OV("hum_0", 0, 0.3)]),
    # 29 he sat down next to it
    dict(NIGHT_ROOM, props=[LUZ(*LUZ_POS)],
         turkeys=[L("l29", [SIT_POS[0], SIT_POS[1], 40], "stand", hide="w1"), L("l29b", [SIT_POS[0], SIT_POS[1], 40], "sit", show="w1")],
         frames=[FR("largo", SIT_POS[0] + 1.0, SIT_POS[1], h=7.0, w=5.0)],
         shots=[SH(0, "prop:largo", "medium", "chest", 0)]),
    # 30 shaking
    dict(NIGHT_ROOM, props=[LUZ(*LUZ_POS)], turkeys=[L("l30", [SIT_POS[0], SIT_POS[1], 40], "sit:shake")],
         frames=[FR("largo", SIT_POS[0] + 1.0, SIT_POS[1], h=7.0, w=5.0)],
         shots=[SH(0, "prop:largo", "close", "chest", 20)]),
    # 31 El Largo didn't come to scare us
    dict(NIGHT_ROOM, place={"pacu": [-3.0, 1.5, -30]}, props=[LUZ(*LUZ_POS)],
         turkeys=[L("l31", [SIT_POS[0], SIT_POS[1], 40], "sit:shake")],
         frames=[FR("largo", SIT_POS[0] + 1.0, SIT_POS[1], h=7.0, w=5.0)],
         do=[dict(who="pacu", do="face", face="sad", at="w2")],
         shots=[SH(0, ["pacu", "prop:largo"], "wide", "chest", 0, world_az=True)]),
    # 32 he was afraid of the dark
    dict(NIGHT_ROOM, props=[LUZ(*LUZ_POS)], turkeys=[L("l32", [SIT_POS[0], SIT_POS[1], 40], "sit:shake")],
         frames=[FR("cara", SIT_POS[0] + 1.2, SIT_POS[1], z=2.5, h=4.5, w=4.0)],
         shots=[SH(0, "prop:cara", "medium", "chest", -10, move="push", amount=0.35)]),
    # 33 every time someone switched off a light, he went to the nearest one
    dict(set="playground", life=[0, 0],
         props=[dict(prop="lamp", name="luz", pos=[6, 1.0, 0], scale=1.6)],
         turkeys=[L("l33", [-12, 1.0, -90], "walk:1.4", walk=[[0, 3.8, 1.0]], speed=4.5)],
         frames=[FR("largo", 3.8, 1.0)],
         shots=[SH(0, {"x": -6, "y": 1.0, "yaw": 0}, "wide", "chest", 0, world_az=True),
                SH("w8", ["prop:largo", "prop:luz"], "wide", "chest", 20, world_az=True)]),
    # 34 and we always screamed and chased him away
    dict(set="driveway", look="night", life=[0, 0],
         place={"mom": [-5.5, 3.0, 30], "dad": [0.0, 3.5, 0], "ben": [5.0, 3.0, -20]},
         turkeys=[L("l34", [7, -3.0, 90], "walk:1.6", walk=[[0, 20, -3.0]], speed=5.0)],
         do=[dict(who="mom", do="face", face="scream", at=0), dict(who="dad", do="point", xy=[9, -3], face="angry", at=0),
             dict(who="ben", do="shock", at="w3"), dict(who="ben", do="face", face="scream", at="w3")],
         shots=[SH(0, ["mom", "dad", "ben"], "wide", "chest", 0, world_az=True), SH("w4", "dad", "medium", "chest", 20)]),
    # 35 so I gave him my night light
    dict(NIGHT_ROOM, place={"pacu": [-1.8, -1.6, -138]},
         props=[LUZ(-1.6, -2.4, 2.3, path=[[0, -1.6, -2.4, 0, 2.3], ["w4", -1.6, -2.4, 0, 2.3], ["w5", -0.2, -4.4, 0, 0.0]])],
         turkeys=[L("l35", [SIT_POS[0], SIT_POS[1], 40], "sit:shake")],
         frames=[FR("largo", 0.5, -3.5, h=7.0, w=6.0)],
         do=[dict(who="pacu", do="face", face="happy", at=0)],
         shots=[SH(0, ["pacu", "prop:largo"], "medium", "chest", -72, world_az=True)]),
    # 36 he got so happy that he hugged me
    dict(NIGHT_ROOM, place={"pacu": [0.0, 1.2, 0]},
         turkeys=[L("l36", [0.0, -2.5, 0], "happy", hide="w5", z_keys=[[0, 0], ["w2", 1.5], ["w3", 0], ["w3+0.3", 1.2], ["w4", 0]]),
                  L("l36b", [0.0, -1.1, 0], "hug", show="w5")],
         frames=[FR("largo", 0.0, -2.0, h=10.5, w=5.0)],
         do=[dict(who="pacu", do="face", face="shock", at="w5")],
         shots=[SH(0, ["pacu", "prop:largo"], "medium", "chest", 15, world_az=True), SH("w5", "pacu", "medium", "chest", 15)],
         sfx=[OV("hug_0", "w6", 0.6)]),
    # 37 with those arms
    dict(NIGHT_ROOM, place={"pacu": [0.0, 1.2, 0]}, turkeys=[L("l37", [0.0, -1.1, 0], "hug")],
         do=[dict(who="pacu", do="face", face="pain", at=0)],
         shots=[SH(0, "pacu", "close", "chest", -20)], sfx=[OV("hug_1", 0.2, 0.5)]),
    # 38 it was very uncomfortable
    dict(NIGHT_ROOM, place={"pacu": [0.0, 1.2, 0]}, turkeys=[L("l38", [0.0, -1.1, 0], "hug")],
         do=[dict(who="pacu", do="face", face="blank", at=0)],
         shots=[SH(0, "pacu", "medium", "chest", 25)]),
    # 39 now El Largo lives in our garden, with a hundred night lights
    dict(set="driveway", look="night", life=[0, 0], place={"pacu": [-3.5, 3.0, 20]},
         props=[LUZ(x, y, scale=2.2) if i == 0 else dict(prop="night_light", name="luces%d" % i, pos=[x, y, 0], scale=2.2)
                for i, (x, y) in enumerate([(3.5, 2.0), (6.5, 2.5), (9.0, 0.5), (1.5, -0.5), (9.5, -2.5), (1.0, -3.5),
                                            (5.0, -4.5), (8.0, -5.0), (3.0, 4.0), (7.5, 4.5), (11, 2.0), (-0.5, 1.0)])],
         turkeys=[L("l39", [5.2, -1.0, -20], "sit")],
         frames=[FR("largo", 5.5, -1.0, h=7.0, w=6.0)],
         do=[dict(who="pacu", do="wave", face="happy", at="w4")],
         shots=[SH(0, ["pacu", "prop:largo"], "wide", "chest", 0, world_az=True), SH("w6", "prop:largo", "medium", "high", -15)]),
    # 40 dad switches off the light every night, and the bill went down
    dict(DINE, place={"dad": [0.5, 1.0, 0]},
         props=[dict(prop="lamp", name="luz", pos=[3.5, 0.5, 0], scale=1.3)],
         do=[dict(who="dad", do="point", xy=[3.5, 0.5], face="happy", at="w1"),
             dict(who="dad", do="hold", item="homework", at="w8"), dict(who="dad", do="face", face="joy", at="w10")],
         shots=[SH(0, ["dad", "prop:luz"], "medium", "chest", 0), SH("w8", "dad", "close", "chest", 15, punch="w11")]),
    # 41 but now El Largo asks me to sing him to sleep
    dict(NIGHT_ROOM, place={"pacu": [-5.9, -3.0, -90]}, props=[LUZ(*LUZ_POS)],
         turkeys=[L("l41", [1.0, -3.5, 0], "lie")],
         do=[dict(who="pacu", do="sit", on="bed", at=0), dict(who="pacu", do="face", face="talk", at="w5"),
             dict(who="pacu", do="face", face="sad", at="w9")],
         shots=[SH(0, "pacu", "wide", "chest", -25), SH("w6", "pacu", "medium", "chest", 10)]),
    # 42 every single night
    dict(NIGHT_ROOM, place={"pacu": [-5.9, -3.0, -90]},
         do=[dict(who="pacu", do="sit", on="bed", at=0), dict(who="pacu", do="face", face="blank", at=0)],
         shots=[SH(0, "pacu", "close", "chest", 0)]),
    # 43 like and subscribe
    dict(set="driveway", look="night", life=[0, 0], place={"pacu": [-2.5, 2.0, 15]},
         props=[LUZ(1.0, 3.0, scale=2.2)], turkeys=[L("l43", [3.0, -1.0, -15], "happy")],
         frames=[FR("largo", 3.0, -1.0, h=10.5, w=5.0)],
         do=[dict(who="pacu", do="wave", face="joy", at=0)],
         shots=[SH(0, ["pacu", "prop:largo"], "wide", "chest", 0, world_az=True)]),
    # 44 and if you switch off the light, leave a night light on
    dict(NIGHT_ROOM, place={"pacu": [0.0, 2.0, 0]}, props=[LUZ(1.6, 3.4, scale=2.2)],
         turkeys=[L("l44", [0.0, -3.0, 0], "reach")],
         do=[dict(who="pacu", do="point", xy=[0, 20], face="sus", at="w1"), dict(who="pacu", do="face", face="smug", at="w6")],
         shots=[SH(0, "pacu", "medium", "chest", 0), SH("w5", "pacu", "close", "chest", 0)]),
]

# split sentence 13 ("Y apagó la luz.") into two beats: lit, then dark
beats = []
k = 0
for b in B:
    pass
out = []
si = 0
i = 0
while i < len(B):
    b = dict(B[i])
    if b.pop("text_split", None):
        w = sents[si].split()
        out.append(dict(b, text=" ".join(w[:2])))
        out.append(dict(B[i + 1], text=" ".join(w[2:])))
        i += 2
    else:
        out.append(dict(b, text=sents[si]))
        i += 1
    si += 1
assert si == len(sents), (si, len(sents))
cast = {"pacu": "pacu", "dad": "dad", "mom": "mom", "ben": "ben", "mia": "mia"}
json.dump(dict(cast=cast, beats=out), open(clip + "/plan.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
print(len(out), "beats")
