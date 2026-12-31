import json,os,sys,subprocess
from concurrent.futures import ThreadPoolExecutor as T
g=lambda u,o: subprocess.run(["curl","-s","-f","-m","90","-o",o,u]).returncode
def b(a):
    d=json.loads(subprocess.run(["curl","-s","-m","40","https://api.polyhaven.com/files/"+a],capture_output=True).stdout); q=d["gltf"]["1k"]["gltf"]; o="mod/"+a; os.makedirs(o,exist_ok=True); r=[(q["url"],o+"/m.gltf")]
    for k,v in q["include"].items():
        if ".." in k or k.startswith("/"): continue
        os.makedirs(os.path.dirname(o+"/"+k),exist_ok=True); r.append((v["url"],o+"/"+k))
    e=[g(*x) for x in r]; return a,len(r),sum(e),q["size"]+sum(v["size"] for v in q["include"].values())
with T(6) as p:
    for x in p.map(b,sys.argv[1:]): print(x)
