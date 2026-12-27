"""Musica de fondo del Short de los memes: se calla cuando suena la musica de un meme y en los chistes de silencio.
Uso: fondo_memes.py <clip> <cancion.wav>  -> <clip>/audio/music.wav"""
import json, subprocess, sys, wave, numpy as np
clip, song = sys.argv[1:3]; SR = 48000
s = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", song, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
I = json.load(open(clip + "/inserts.json")); tm = json.load(open(clip + "/timings.json")); W, T, fin = tm["words"], tm["times"], tm["duration"]
de = lambda w: T[W.index(w)][0]; fi = lambda k: I[k][0] + I[k][1]
mayo = de("Mayo."); q = np.zeros(int(fin * SR) + SR, np.float32); g = np.ones(len(q), np.float32)
def pon(a, b): n = min(int((b - a) * SR), len(s)); q[int(a * SR):int(a * SR) + n] = s[:n]
def calla(a, b): g[int(a * SR):int(b * SR)] = 0
pon(0, I["sax"][0]); pon(mayo, fi("vuelven")); pon(fi("vuelven"), fin)        # la cancion arranca de nuevo despues de cada corte grande
for k in ("cort", "folk", "morty", "vuelven"): calla(I[k][0], fi(k) - .1)
calla(I["sax"][0], mayo); calla(de("silencio..."), de("¡Jajajaja!") + 0)        # "hubo un silencio"
calla(T[W.index("aplaudió.")][0] - .9, fi("gato2"))                             # se escuchan los aplausos solos
k = int(.16 * SR); c = np.cumsum(np.pad(g, (k // 2 + 1, k - k // 2 - 1), "edge").astype(np.float64)); g = np.append(c[k - 1], c[k:] - c[:-k])[:len(q)] / k
x = q[:len(g)] * g; w = wave.open(clip + "/audio/music.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x.clip(-1, 1) * 32767).astype("<i2").tobytes()); w.close()
