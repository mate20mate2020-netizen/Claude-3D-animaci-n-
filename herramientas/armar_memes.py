"""Arma los cuadros finales del Short de los memes: color + palabras mas abajo (sin tapar caras).
Uso (desde town-story-engine): armar_memes.py <clip> <escenas_nuevas> <salida> <parte> <de>   ("" = sin escenas nuevas)"""
import sys, os, glob, json
clip, nuevas, sal, k, n = *sys.argv[1:4], int(sys.argv[4]), int(sys.argv[5])
sys.path[:0] = [clip, "bounce/tools"]
import story, grade, post
post.STYLES["word"]["base"] = .765
LETRA = os.environ.get("LETRA_MORTY") == "1"
SOLO = [int(x) for x in os.environ.get("ESCENAS", "").split(",") if x]
os.makedirs(sal, exist_ok=True); tmp = f"{sal}_{k}"; os.makedirs(tmp, exist_ok=True); pares = []
for i, (_, t0, t1, _, _) in enumerate(story.SEGMENTS):
    f0, f1 = story.frames_of(t0, t1); d = f"{nuevas}/{i}/frames"
    if not (nuevas and os.path.isdir(d)): d = f"{clip}/segs/{i}/frames"
    if SOLO and i not in SOLO: continue
    q = sorted(glob.glob(d + "/*.png")); assert len(q) == f1 - f0, (i, len(q), f1 - f0)
    pares += [(s, "%s/%04d.png" % (tmp, f0 + j + 1)) for j, s in enumerate(q)]
pares = pares[k * len(pares) // n:(k + 1) * len(pares) // n]
grade.grade_files(pares, "vivid")
c = json.load(open(clip + "/captions.json", encoding="utf8")); W, T = c["words"], c["times"]; fin = json.load(open(clip + "/timings.json"))["duration"]; caps = []
for j, w in enumerate(W):
    t0, t1 = T[j][0], T[j + 1][0] if j + 1 < len(W) else fin
    if not LETRA and 67.6 <= t0 < 69.6: continue                   # sin la letra de Morty (version sin la cancion)
    if not LETRA and j + 1 < len(W) and 67.6 <= t1 < 69.7 and t0 < 67.6: t1 = min(t1, 67.72)
    x = w.strip('".,!?;:¿¡').lower()
    if x: caps.append([t0, t1, x, "word"])
post.captions(tmp, dict(fps=24, captions=caps, effects=[]))
for f in os.listdir(tmp): os.replace(f"{tmp}/{f}", f"{sal}/{f}")
os.rmdir(tmp); print("listo", k, len(pares))
