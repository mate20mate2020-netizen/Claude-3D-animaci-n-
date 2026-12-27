"""Empareja los efectos: cada tipo de sonido queda a un volumen fijo respecto de la voz. Uso: ajustar_sfx.py <clip> (reescribe sfx.json)"""
import json, os, sys, numpy as np, subprocess, glob
clip = sys.argv[1]; SR = 48000; LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../town-story-engine/assets/sfx")
ALIAS = {"thud": "hit_soft", "pop": "ui_pop", "tick": "ui_toggle"}
# dB sobre/bajo la voz (parte mas fuerte, 80 ms); lo que no esta queda como estaba
META = dict(campana=-5, metal=-5, metal_heavy=-2, bodyfall=1, thud=-1, hit_soft=-3, wood_knock=-1, ui_pop=-7, ui_toggle=-8, whoosh=-10, cloth=-12)
def load(p): return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x * x)) + 1e-9)
def pico(x):
    k = int(.08 * SR); x = np.pad(x, (0, k)); return max(rms(x[j:j + k]) for j in range(0, len(x) - k + 1, k // 4))
vo = load(clip + "/audio/vo.wav"); vr = rms(vo[np.abs(vo) > .01]); K = 10 ** ((vr + 5) / 20) / .9; lib, out, todos = {}, [], []
for ev in json.load(open(clip + "/sfx.json")):
    t, n, g = ev[:3]; r = ALIAS.get(n, n)
    if r not in lib: lib[r] = [load(f) for f in sorted(glob.glob(f"{LIB}/{r}_[0-9]*.wav")) or sorted(glob.glob(f"{LIB}/{r}.wav"))]
    if n in META and lib[r] and g >= .3 or n == "whoosh" and lib[r]:
        x = lib[r][int(t * 1000 + 7) % len(lib[r])]; actual = pico(x) + 20 * np.log10(g * K); meta = vr + META[n] + (3 * np.log10(g / .6) if n == "hit_soft" else 0)
        c = float(np.clip(meta - actual, -10, 10)); out.append((n, round(actual - vr, 1), round(actual - vr + c, 1))); ev[2] = round(g * 10 ** (c / 20), 3)
    todos.append(ev)
json.dump(todos, open(clip + "/sfx.json", "w"))
for n in META:
    q = [o for o in out if o[0] == n]
    if q: print(n, "antes %.1f..%.1f  ahora %.1f..%.1f dB vs voz" % (min(o[1] for o in q), max(o[1] for o in q), min(o[2] for o in q), max(o[2] for o in q)))
