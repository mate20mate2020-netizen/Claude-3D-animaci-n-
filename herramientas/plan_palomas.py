# Genera plan.json (puesta en escena) del video "palomas".  Uso: python3 plan_palomas.py <carpeta del clip>
import json, re, sys, random
clip = sys.argv[1]
text = open(clip + "/script.txt", encoding="utf8").read()
sents = [s.strip() for s in re.findall(r"[^.!?]+[.!?\"]*", text) if s.strip()]
D1, D2 = [-3.5, -6.0], [3.5, -6.0]            # chairs of desk1 (Pacu) and desk2 (Theo)
DESK2_TOP = [3.5, -3.0, 0]

def sit(who, on="desk1"): return dict(who=who, do="sit", on=on, at=0)
def P(id, at, z=0.0, scale=0.35, **k): return dict(id=id, at=at, style="pigeon", scale=scale, z=z, **k)
def flock(n, seed, area=(-14, -2, 14, 6), skip=None):
    r = random.Random(seed); out = []
    for i in range(n):
        x, y = r.uniform(area[0], area[2]), r.uniform(area[1], area[3])
        if skip and abs(x - skip[0]) < 3 and abs(y - skip[1]) < 3: x += 6
        out.append(P("f%d" % i, [round(x, 1), round(y, 1), r.choice([-60, -20, 0, 20, 60])],
                     pecks=["w%d" % r.randint(0, 2), "w%d" % r.randint(2, 4)]))
    return out
THEO_P = lambda **k: P("tp", DESK2_TOP, z=2.71, **k)
CLASS = dict(set="classroom", life=[0, 0])

B = [
 # 0 hook: Ben runs in, peeks at Mia's exam, poofs into a pigeon
 dict(CLASS, place={"ben": [-9, 0.5, -90], "mia": [3.5, -6, 0]},
      do=[sit("mia", "desk2"), dict(who="ben", do="run", to=[0.8, 0.2], at=0), dict(who="ben", do="face", face="sus", at=0),
          dict(who="ben", do="turn", yaw=-10, at="w4"), dict(who="ben", do="point", xy=[3.5, -3], at="w5"),
          dict(who="ben", do="turkey", id="bp", at="w9"), dict(who="mia", do="shock", at="w10")],
      turkeys=[P("bp", "ben", show="w9", pecks=["w11"])],
      shots=[dict(at=0, on="ben", size="wide", height="chest", az=-45, follow=True, world_az=True),
             dict(at="w4", on=["ben", "mia"], size="wide", height="chest", az=0, world_az=True),
             dict(at="w8", on=["ben", "mia"], size="medium", height="chest", az=0, world_az=True)]),
 # 1-2 park full of pigeons
 dict(set="park", place={"pacu": [0, -1, 0]}, life=[2, 1], turkeys=flock(12, 1, skip=(0, 1)),
      shots=[dict(at=0, on="pacu", size="wide", height="chest", az=0, follow=True)],
      do=[dict(who="pacu", do="walk", to=[0, 2], at=0), dict(who="pacu", do="face", face="happy", at=0)]),
 dict(set="park", place={"pacu": [2, 2, 0]}, life=[1, 1], turkeys=flock(10, 2, skip=(2, 2)),
      do=[dict(who="pacu", do="pose", pose="shrug", face="smug", at="w0")]),
 # 3 the fat pigeon is my uncle
 dict(set="park", place={"pacu": [-2.5, 2, 20]}, life=[1, 1],
      turkeys=[P("tio", [2.5, 1.5, -30], scale=0.6, pecks=["w2", "w5"])] + flock(5, 3, area=(-14, -4, 14, -1)),
      do=[dict(who="pacu", do="point", xy=[2.5, 1.5], face="smug", at="w1")]),
 # 4 he copied in the driving test
 dict(set="driveway", place={"tio": [0, 2, 0], "dad": [3.5, 1.5, -30]}, life=[0, 0],
      do=[dict(who="tio", do="hold", item="homework", at=0, until="w3"), dict(who="tio", do="face", face="sus", at=0),
          dict(who="tio", do="turkey", id="tp", at="w3"), dict(who="dad", do="shock", at="w4")],
      turkeys=[P("tp", "tio", show="w3", scale=0.6, pecks=["w5"])]),
 # 5 I'm Pacu, worst at math
 dict(CLASS, place={"pacu": D1 + [0], "zoe": [10.5, -13.5, 0]},
      do=[sit("pacu"), sit("zoe", "desk6"), dict(who="pacu", do="wave", at="w1"),
          dict(who="pacu", do="pose", pose="facepalm", face="sad", at="w6")]),
 # 6 my best friend Theo sits next to me
 dict(CLASS, place={"pacu": D1 + [0], "theo": D2 + [0]},
      do=[sit("pacu"), sit("theo", "desk2"), dict(who="theo", do="wave", face="happy", at="w3"),
          dict(who="pacu", do="face", face="joy", at="w6")]),
 # 7 Friday: the final exam
 dict(CLASS, place={"pacu": D1 + [0], "theo": D2 + [0], "teacher": [9, 2, -30]},
      do=[sit("pacu"), sit("theo", "desk2"), dict(who="teacher", do="point", xy=[0, -16], face="smug", at="w1"),
          dict(who="pacu", do="face", face="worried", at="w4"), dict(who="theo", do="face", face="worried", at="w4")]),
 # 8-9 Theo looks at my sheet
 dict(CLASS, place={"pacu": D1 + [0], "theo": D2 + [0]},
      do=[sit("pacu"), sit("theo", "desk2"), dict(who="theo", do="look", turn=45, at="w1"),
          dict(who="theo", do="face", face="sus", at="w1")]),
 dict(CLASS, place={"pacu": D1 + [0], "theo": D2 + [0]},
      do=[sit("pacu"), sit("theo", "desk2"), dict(who="theo", do="look", turn=45, at=0), dict(who="theo", do="face", face="sus", at=0)]),
 # 10-11 puf. pigeon.
 dict(CLASS, place={"pacu": D1 + [0], "theo": D2 + [0]},
      do=[sit("pacu"), sit("theo", "desk2"), dict(who="theo", do="turkey", id="tp", at="w1")],
      turkeys=[THEO_P(show="w1")]),
 dict(CLASS, place={"pacu": D1 + [0]}, turkeys=[THEO_P(pecks=["w0"])],
      do=[sit("pacu"), dict(who="pacu", do="face", face="shock", at=0)],
      shots=[dict(at=0, on={"x": 3.5, "y": -3.0, "yaw": 0}, size="medium", height="chest", az=0)]),
 # 12 he copied my answers
 dict(CLASS, place={"pacu": D1 + [0]}, turkeys=[THEO_P(pecks=["w3"])],
      do=[sit("pacu"), dict(who="pacu", do="point", xy=[3.5, -3], face="angry", at="w2")]),
 # 13 and I got a two
 dict(CLASS, place={"pacu": [-1, 0.5, 0]}, turkeys=[THEO_P(pecks=["w1"])],
      do=[dict(who="pacu", do="hold", item="homework", at=0), dict(who="pacu", do="face", face="sob", at="w3")]),
 # 14 the rule to turn back
 dict(set="baseplate", place={"pacu": [-3, 1, 20]}, life=[1, 1],
      turkeys=[P("tp", [2, 1, -20], pecks=["w4", "w10"])],
      do=[dict(who="pacu", do="pose", pose="think", face="sus", at="w1"),
          dict(who="pacu", do="point", xy=[2, 1], face="smug", at="w9"), dict(who="pacu", do="pose", pose="arms_crossed", face="neutral", at="w12")]),
 # 15-16 Monday, Theo takes the exam again, as a pigeon
 dict(CLASS, place={"pacu": D1 + [0], "teacher": [9, 2, -30]}, turkeys=[THEO_P(pecks=["w5", "w8"])],
      do=[sit("pacu"), dict(who="teacher", do="hold", item="homework", at=0, until="w6"), dict(who="pacu", do="face", face="worried", at="w4")]),
 dict(CLASS, place={"pacu": D1 + [0]}, turkeys=[THEO_P(pecks=["w0", "w1"])], do=[sit("pacu")],
      shots=[dict(at=0, on={"x": 3.5, "y": -3.0, "yaw": 0}, size="medium", height="chest", az=0)]),
 # 17-18 nobody could help him, not even me
 dict(CLASS, place={"pacu": D1 + [0], "mia": [-10.5, -13.5, 0], "ben": [10.5, -13.5, 0]}, turkeys=[THEO_P(pecks=["w1"])],
      do=[sit("pacu"), sit("mia", "desk3"), sit("ben", "desk6"), dict(who="mia", do="pose", pose="arms_crossed", face="sad", at="w1"),
          dict(who="ben", do="pose", pose="shrug", face="worried", at="w2")]),
 dict(CLASS, place={"pacu": D1 + [0]}, turkeys=[THEO_P()],
      do=[sit("pacu"), dict(who="pacu", do="pose", pose="cover", face="sad", at=0)]),
 # 19-20 the teacher laughed
 dict(CLASS, place={"teacher": [6.5, 1.5, -20]}, turkeys=[THEO_P()],
      do=[dict(who="teacher", do="pose", pose="hips", face="evil", at="w1"), dict(who="teacher", do="face", face="joy", at="w3")]),
 dict(CLASS, place={"teacher": [6.5, 1.5, -20]}, turkeys=[THEO_P(pecks=["w6"])],
      do=[dict(who="teacher", do="point", xy=[3.5, -3], face="smug", at="w2"), dict(who="teacher", do="face", face="evil", at="w8")]),
 # 21-22 Theo pecked letter A on every question
 dict(CLASS, place={"pacu": D1 + [0]}, turkeys=[THEO_P(pecks=["w0", "w1", "w2", "w3", "w4"])], do=[sit("pacu")],
      shots=[dict(at=0, on={"x": 3.5, "y": -3.0, "yaw": 0}, size="medium", height="high", az=0)], sfx=[["ding", "w4", 0.4]]),
 dict(CLASS, place={"pacu": D1 + [0]}, turkeys=[THEO_P(pecks=["w0", "w1", "w2", "w3"])],
      do=[sit("pacu"), dict(who="pacu", do="face", face="shock", at="w1")]),
 # 23 and got a ten: Theo is back
 dict(CLASS, place={"pacu": D1 + [0], "theo": D2 + [0], "teacher": [8, 2, -30]}, turkeys=[THEO_P(hide="w2")],
      do=[sit("pacu"), sit("theo", "desk2"), dict(who="theo", do="hide", at=0), dict(who="theo", do="unturkey", id="tp", at="w2"),
          dict(who="theo", do="face", face="joy", at="w2"), dict(who="pacu", do="face", face="joy", at="w2"),
          dict(who="teacher", do="shock", at="w2")], sfx=[["sparkle", "w2", 0.6]]),
 # 24-25 all answers were A: the teacher copied the exam from the internet
 dict(CLASS, place={"teacher": [6.5, 1.5, -10]},
      do=[dict(who="teacher", do="hold", item="homework", at=0), dict(who="teacher", do="face", face="worried", at="w2")]),
 dict(CLASS, place={"teacher": [6.5, 1.5, -10], "pacu": [-4, 1, 20]},
      do=[dict(who="teacher", do="hold", item="phone", at=0), dict(who="teacher", do="face", face="terror", at="w4"),
          dict(who="pacu", do="point", xy=[6.5, 1.5], face="sus", at="w2")]),
 # 26-27 puf. pigeon (the teacher)
 dict(CLASS, place={"teacher": [6.5, 1.5, -10]},
      do=[dict(who="teacher", do="turkey", id="mp", at="w1")], turkeys=[P("mp", "teacher", show="w1", scale=0.42)]),
 dict(CLASS, place={"pacu": [-1.5, 1, 20], "theo": [-5, 1, 20]}, turkeys=[P("mp", [6.5, 1.5, -10], scale=0.42, pecks=["w0"])],
      do=[dict(who="pacu", do="face", face="joy", at=0), dict(who="theo", do="face", face="joy", at=0)]),
 # 28 Theo sits next to me again
 dict(CLASS, place={"pacu": D1 + [0], "theo": D2 + [0]},
      do=[sit("pacu"), sit("theo", "desk2"), dict(who="theo", do="wave", face="happy", at="w3"), dict(who="pacu", do="face", face="joy", at="w2")]),
 # 29 the teacher lives in the park with my uncle
 dict(set="park", place={}, life=[2, 1],
      turkeys=[P("mp", [-1.5, 1.5, 20], scale=0.42, pecks=["w2", "w6"]), P("tio", [1.8, 1.5, -20], scale=0.6, pecks=["w4", "w8"])]
               + flock(6, 9, area=(-14, -4, 14, -1)),
      shots=[dict(at=0, on={"x": 0, "y": 1.5, "yaw": 0}, size="medium", height="chest", az=0)]),
 # 30 like and subscribe
 dict(set="baseplate", place={"pacu": [-3, 1, 10], "theo": [3, 1, -10]}, life=[0, 0],
      do=[dict(who="pacu", do="wave", face="joy", at=0), dict(who="theo", do="pose", pose="both_arms_up", face="joy", at="w1")]),
 # 31 if you copy this video...
 dict(set="baseplate", place={"pacu": [0, 1, 0]}, life=[0, 0],
      do=[dict(who="pacu", do="point", xy=[0, 20], face="sus", at="w1"), dict(who="pacu", do="face", face="smug", at="w6"),
          dict(who="pacu", do="turkey", id="end", at="w8")],
      turkeys=[P("end", "pacu", show="w8", pecks=["w9"])],
      shots=[dict(at=0, on="pacu", size="medium", height="chest", az=0), dict(at="w6", on="pacu", size="close", height="chest", az=0),
             dict(at="w8-0.05", on={"x": 0, "y": 1, "yaw": 0}, size="medium", height="chest", az=0)]),
]
assert len(B) == len(sents), (len(B), len(sents))
def wnum(v): return -1 if v == 0 else int(str(v)[1:].split('+')[0].split('-')[0])
for i, b in enumerate(B):
    if i == 0 or "shots" in b or not b.get("place"): continue
    who = list(b["place"])
    n = len(sents[i].split())
    acts = sorted({(wnum(d["at"]), d["who"], d["do"]) for d in b.get("do", []) if d["do"] in
                   ("shock", "pose", "face", "wave", "point", "turkey", "unturkey", "look", "hold")})
    shots = [dict(at=0, on=who if len(who) > 1 else who[0], size="wide" if len(who) > 1 else "medium", height="chest", az=0)]
    last, k = -99, 0
    for w, a, v in acts:
        if w <= 1 or w - last < 3 or w >= n - 1: continue
        if v in ("turkey", "unturkey"):
            shots.append(dict(at="w%d" % max(0, w - 1), on=who if len(who) > 1 else a, size="wide", height="chest", az=0))
        else:
            shots.append(dict(at="w%d" % max(0, w - 1), on=a, size=("close", "medium")[k % 2], height="chest", az=(15, -15)[k % 2]))
        k += 1; last = w
    b["shots"] = shots
beats = [dict(text=s, **b) for s, b in zip(sents, B)]
json.dump(dict(cast={"pacu": "red", "theo": "theo", "ben": "ben", "mia": "mia", "zoe": "zoe", "teacher": "teacher",
                     "tio": "gary", "dad": "dad"}, beats=beats),
          open(clip + "/plan.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
print(len(beats), "beats")
