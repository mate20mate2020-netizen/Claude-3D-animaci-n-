# Alarga una cancion buscando el punto donde se repite, para que la union no se note.
# Uso: python3 alargar_cancion.py <entrada.wav mono 48k 16bit> <salida.wav> <segundos> [corte_final]
import sys
import wave

import numpy as np

src, dst, need = sys.argv[1], sys.argv[2], float(sys.argv[3])
sr, hop, n = 48000, 480, 2048
w = wave.open(src)
a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
if len(sys.argv) > 4:
    a = a[:int(float(sys.argv[4]) * sr)]
S = np.log1p(np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(a, n)[::hop] * np.hanning(n), axis=1))[:, :400])
S -= S.mean(1, keepdims=True)
S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-9
fps = sr / hop
L = int(3 * fps)
E = len(S) - int(0.6 * fps)
ref = S[E - L:E]
c, t = max((float(np.sum(ref * S[k - L:k]) / L), k) for k in range(int(6 * fps), int(32 * fps)))
e, s, X = int(E / fps * sr), int(t / fps * sr), int(0.08 * sr)
print("parecido %.3f: vuelve de %.2f s a %.2f s" % (c, E / fps, t / fps))
out = a[:e].copy()
f = np.linspace(0, 1, X)
while len(out) < need * sr:
    seg = a[s - X:e]
    out[-X:] = out[-X:] * (1 - f) + seg[:X] * f
    out = np.concatenate([out, seg[X:]])
out = out[:int(need * sr)]
F = int(2 * sr)
out[-F:] *= np.linspace(1, 0, F)
out[:int(.3 * sr)] *= np.linspace(0, 1, int(.3 * sr))
o = wave.open(dst, "w")
o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr)
o.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
o.close()
