# Genera plan.json (puesta en escena) del video mentira_hunde.  Uso: python3 plan_mentira_hunde.py <carpeta del clip>
import json,re,sys
clip=sys.argv[1]
text=open(clip+"/script.txt",encoding="utf8").read()
sents=[s.strip() for s in re.findall(r"[^.!?]+[.!?\"]*", text) if s.strip()]
B=[
 dict(set="school_front", place={"jax":[-9,0.5,-90],"leo":[8,2.5,-20]}, life=[3,1],
   do=[dict(who="jax",do="run",to=[-1,0.5],at=0),dict(who="jax",do="face",face="smug",at=0),
       dict(who="jax",do="sink",to=2.6,slam=True,at="w2"),dict(who="jax",do="face",face="scream",at="w2"),
       dict(who="jax",do="sink",to=3.8,at="w8"),dict(who="leo",do="shock",at="w3")]),
 dict(set="school_hall", place={"ben":[-2,0.5,10],"teacher":[3,0.5,-15]}, life=[3,0],
   do=[dict(who="ben",do="hold",item="homework",at=0,until="w8"),dict(who="ben",do="face",face="smug",at="w2"),
       dict(who="ben",do="sink",to=1.4,slam=True,at="w9"),dict(who="ben",do="face",face="shock",at="w9"),
       dict(who="teacher",do="pose",pose="arms_crossed",face="sus",at="w4")]),
 dict(set="cafeteria", place={"lunchlady":[-1,0.5,0],"leo":[4.5,1.5,-15]}, life=[2,2],
   do=[dict(who="lunchlady",do="hold",item="tray",at=0,until="w11"),dict(who="lunchlady",do="face",face="grin",at="w4"),
       dict(who="lunchlady",do="sink",to=7.5,dur=0.4,slam=True,at="w11"),dict(who="leo",do="shock",at="w12")]),
 dict(set="school_front", place={"leo":[0,0.5,0],"mia":[-4.5,0,10],"ben":[4.5,0,-10]}, life=[3,1],
   do=[dict(who="leo",do="face",face="worried",at=0),dict(who="mia",do="pose",pose="cover",face="worried",at="w1"),
       dict(who="ben",do="nod",at="w3")]),
 dict(set="driveway", place={"leo":[-2.5,2,10],"dad":[2.5,1,-10]}, life=[0,0],
   do=[dict(who="leo",do="point",xy=[2,1],face="sus",at="w1"),dict(who="dad",do="wave",face="happy",at="w2")]),
 dict(set="driveway", place={"leo":[-2.5,2,10],"dad":[2.5,1,-10,0.6]}, life=[0,0],
   do=[dict(who="leo",do="face",face="sad",at=0),dict(who="dad",do="pose",pose="flex_r",face="grin",at="w1"),
       dict(who="dad",do="sink",by=0.5,at="w3"),dict(who="leo",do="face",face="happy",at="w8")]),
 dict(set="dining_room", place={"leo":[-3,-2,10],"dad":[2.5,-2,-10,1.1]}, life=[0,0],
   do=[dict(who="dad",do="face",face="grin",at=0),dict(who="dad",do="sink",to=2.3,at="w6"),
       dict(who="leo",do="face",face="worried",at="w7")]),
 dict(set="dining_room", place={"leo":[-3,-2,10],"dad":[2.5,-2,-10,2.3]}, life=[0,0],
   do=[dict(who="dad",do="sink",to=4.4,slam=True,at="w5"),dict(who="dad",do="face",face="worried",at="w5"),
       dict(who="leo",do="pose",pose="hands_on_head",face="terror",at="w7")]),
 dict(set="baseplate", place={"leo":[0,0.5,0]}, life=[2,1],
   do=[dict(who="leo",do="pose",pose="think",face="sus",at="w2"),dict(who="leo",do="face",face="smug",at="w6")]),
 dict(set="baseplate", place={"mia":[0,0.5,0,2.4],"ben":[-5,-1,30]}, life=[1,1],
   do=[dict(who="mia",do="face",face="blushing",at="w3"),dict(who="mia",do="pose",pose="hands_on_face",face="blushing",at="w6"),
       dict(who="mia",do="pop",at="w9"),dict(who="mia",do="jump",height=6,at="w10"),dict(who="ben",do="shock",at="w11")],
   sfx=[["rise","w9",0.6]]),
 dict(set="dining_room", place={"leo":[-3,-2,10],"dad":[2.5,-2,-10,4.4]}, life=[0,0],
   do=[dict(who="leo",do="hop",at="w3"),dict(who="leo",do="pose",pose="both_arms_up",face="scream",at="w8"),
       dict(who="dad",do="face",face="shock",at="w10")]),
 dict(set="bedroom", place={"leo":[0,0.5,0]}, life=[0,0], look="night" ,
   props=[dict(prop="night_light",name="lucecita",pos=[-3.2,0.3,0.0],yaw=0)],
   do=[dict(who="leo",do="sleep",on="bed",at=0)],
   shots=[dict(at=0,on=["leo","prop:lucecita"],size="wide",height="high",az=0,pose_at="w2"),dict(at="w3",on="prop:lucecita",size="close",height="chest",az=0)],
   sfx=[["ding","w4",0.5]]),
 dict(set="dining_room", place={"leo":[-3.5,-2,10],"dad":[2,-2,-10,4.4]}, life=[0,0],
   do=[dict(who="leo",do="jump",height=4,at="w1"),dict(who="leo",do="face",face="joy",at="w1"),
       dict(who="dad",do="sink",to=0,dur=0.3,at="w9"),dict(who="dad",do="face",face="joy",at="w9")],
   sfx=[["rise","w1",0.6],["boing","w9",0.6]]),
 dict(set="dining_room", place={"leo":[-2.5,-2,10],"dad":[2.5,-2,-10]}, life=[0,0],
   do=[dict(who="leo",do="jump",height=4,at="w1"),dict(who="dad",do="jump",height=4,at="w1"),
       dict(who="leo",do="face",face="joy",at=0),dict(who="dad",do="face",face="joy",at=0)],
   sfx=[["sparkle","w2",0.5]]),
 dict(set="dining_room", place={"leo":[-4,-2,10],"dad":[0.5,-2,0],"mom":[5,-1,-10]}, life=[0,0],
   do=[dict(who="leo",do="face",face="happy",at=0),dict(who="dad",do="face",face="happy",at=0),
       dict(who="mom",do="wave",face="happy",at="w2")]),
 dict(set="dining_room", place={"leo":[-3,-2,10],"dad":[2.5,-2,-10]}, life=[0,0],
   do=[dict(who="dad",do="hold",item="pizza_slice",at=0,until="w6"),dict(who="dad",do="eat",item="pizza_slice",at="w2",until="w5"),
       dict(who="dad",do="face",face="pain",at="w6"),dict(who="leo",do="face",face="shock",at="w9")]),
 dict(set="dining_room", place={"leo":[-2.5,-2,10],"dad":[2.5,-2,-10]}, life=[0,0],
   do=[dict(who="leo",do="face",face="joy",at=0),dict(who="dad",do="face",face="grin",at=0),
       dict(who="leo",do="pose",pose="both_arms_up",face="joy",at="w3"),dict(who="dad",do="pose",pose="flex_r",face="grin",at="w4")],
   shots=[dict(at=0,on=["leo","dad"],size="wide",height="chest",az=0),dict(at="w4",on="dad",size="close",height="chest",az=0)]),
]
assert len(B)==len(sents),(len(B),len(sents))
def wnum(v): return -1 if v==0 else int(str(v)[1:].split('+')[0].split('-')[0])
for i,b in enumerate(B):
    if i==0 or "shots" in b: continue
    who=list(b["place"])
    acts=sorted({(wnum(d["at"]),d["who"],d["do"]) for d in b["do"] if d["do"] in("sink","pop","shock","pose","jump","hop","face","wave","point","high_five","eat")})
    shots=[dict(at=0,on=who if len(who)>1 else who[0],size="wide" if len(who)>1 else "medium",height="chest",az=0)]
    last=-99; sizes=["close","medium"]; k=0
    for w,a,v in acts:
        if w<=1 or w-last<3: continue
        shots.append(dict(at="w%d"%max(0,w-1),on=a,size="wide" if v in("sink","pop","jump","hop") else sizes[k%2],height="chest",az=(-15 if k%2 else 15))); k+=1; last=w
    if len(shots)==1:
        shots.append(dict(at="w3",on=who[0],size="close",height="chest",az=10))
    for sh in shots:
        if sh["size"]=="wide" and sh["on"]!=who and sh["on"] in who:
            sh["on"]=who if len(who)>1 else sh["on"]; sh["az"]=0
            sh["pose_at"]="w%d"%min(len(sents[i].split())-1,wnum(sh["at"])+3)
    if i==12: shots[1].update(size="medium",pose_at="w11",az=0)
    b["shots"]=shots
beats=[]
for s,b in zip(sents,B):
    b=dict(text=s,**b); beats.append(b)
json.dump(dict(cast={"leo":"red","jax":"jax","ben":"ben","mia":"mia","teacher":"teacher","lunchlady":"lunchlady","dad":"dad","mom":"mom"},beats=beats),
          open(clip+"/plan.json","w",encoding="utf8"),ensure_ascii=False,indent=1)
print(len(beats),"beats")
