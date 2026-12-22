# Renderiza solo las escenas que faltan (se puede cortar y seguir). Uso: python3 ../herramientas/render_escenas.py <clip> [trabajos]
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

clip = os.path.abspath(sys.argv[1])
sys.path.insert(0, clip)
import story  # noqa


def go(i):
    o = "%s/segs/%d" % (clip, i)
    if os.path.exists(o + "/listo"):
        return
    t = time.time()
    r = subprocess.run([sys.executable, "bounce/run.py", clip + "/story.py", "--fps", str(story.FPS), "--res", "540x960", "--samples", "3",
                        "--quality", "preview", "--sheet-only", "--out", o], capture_output=True, text=True, env=dict(os.environ, SEG=str(i)))
    ok = "done ->" in r.stdout
    if ok:
        open(o + "/listo", "w").close()
    print(i, "ok" if ok else "FALLO " + r.stdout[-500:] + r.stderr[-300:], round(time.time() - t), "s", flush=True)


with ThreadPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 3) as ex:
    list(ex.map(go, range(len(story.SEGMENTS))))
