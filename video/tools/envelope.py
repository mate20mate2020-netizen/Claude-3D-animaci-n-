"""Envolvente de volumen de la voz a 30 fps (para mover las bocas)."""
import json, subprocess, sys
import numpy as np
src, dst = sys.argv[1], sys.argv[2]
pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-f", "s16le", "-ac", "1", "-ar", "48000", "-"], capture_output=True, check=True).stdout
a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
hop = 48000 // 30
v = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a), hop)])
v = v / (np.percentile(v, 97) + 1e-9)
json.dump({"fps": 30, "v": [round(float(min(x, 1.2)), 3) for x in v]}, open(dst, "w"))
print("frames", len(v))
