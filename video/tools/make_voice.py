"""Sintetiza la narración línea a línea con Piper y obtiene tiempos por palabra con faster-whisper.
Uso: python make_voice.py <voz.onnx> <dir_salida>
     SRC=<carpeta con id.wav> python make_voice.py - <dir_salida>   (usa audios ya generados)"""
import json, sys, subprocess, wave, os, re
from pathlib import Path
from faster_whisper import WhisperModel

voice, out = sys.argv[1], Path(sys.argv[2])
root = Path(__file__).resolve().parent.parent
lines = json.load(open(root / os.environ.get("SCRIPT", "script.json")))
out.mkdir(parents=True, exist_ok=True)
LEN = os.environ.get("LENGTH_SCALE", "0.92")
SRC = os.environ.get("SRC")  # carpeta con <id>.wav: reemplaza a Piper
model = WhisperModel("small", device="cpu", compute_type="int8")

def norm(w): return re.sub(r"[^\wáéíóúñü]", "", w.lower())

t = float(os.environ.get("START", "0.4"))  # silencio inicial
timeline, parts = [], []
for ln in lines:
    wav = out / f"{ln['id']}.wav"
    if SRC:  # audios ya sintetizados por otro motor (p. ej. voz "Nacho"), uno por línea
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(Path(SRC) / f"{ln['id']}.wav"), str(wav)], check=True)
    else:
        subprocess.run([sys.executable, "-m", "piper", "-m", voice, "-f", str(wav),
                        "--length-scale", LEN, "--sentence-silence", "0.15"],
                       input=ln.get("say", ln["text"]).encode(), check=True, capture_output=True)
    with wave.open(str(wav)) as w:
        dur = w.getnframes() / w.getframerate()
    pcm = subprocess.run(["ffmpeg","-loglevel","error","-i",str(wav),"-f","s16le","-ac","1","-ar","16000","-"],capture_output=True,check=True).stdout
    import numpy as np
    audio = np.frombuffer(pcm, np.int16).astype(np.float32)/32768
    segs, _ = model.transcribe(audio, language="es", word_timestamps=True)
    asr = [wd for s in segs for wd in s.words]
    words = ln["text"].split()
    # tramo hablado según whisper; las palabras se reparten por longitud dentro de ese tramo
    a0 = asr[0].start if asr else 0.0
    a1 = asr[-1].end if asr else dur
    weights = [len(norm(w)) + 2 for w in words]
    tot, acc, times = sum(weights), 0, []
    for wt in weights:
        s0 = a0 + (a1 - a0) * acc / tot; acc += wt
        times.append((s0, a0 + (a1 - a0) * acc / tot))
    timeline.append({"id": ln["id"], "text": ln["text"], "start": round(t, 3), "end": round(t + dur, 3),
                     "words": [{"w": w, "s": round(t + a, 3), "e": round(t + b, 3)} for w, (a, b) in zip(words, times)],
                     "asr": " ".join(x.word.strip() for x in asr)})
    parts.append((str(wav), t))
    t += dur + ln["gap"]
total = t + float(os.environ.get("TAIL", "0.5"))
# mezcla en una sola pista
inputs, filt = [], []
for k, (p, st) in enumerate(parts):
    inputs += ["-i", p]
    filt.append(f"[{k}]adelay={int(st*1000)}|{int(st*1000)},aresample=48000[a{k}]")
filt.append("".join(f"[a{k}]" for k in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,apad,atrim=0:{total:.3f}[out]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filt), "-map", "[out]",
                "-ac", "1", "-ar", "48000", str(out / "voice.wav")], check=True)
json.dump({"duration": round(total, 3), "lines": timeline}, open(out / "timeline.json", "w"), ensure_ascii=False, indent=1)
for l in timeline: print(f"{l['start']:6.2f}-{l['end']:6.2f} {l['id']:7s} | {l['asr']}")
print("TOTAL", round(total, 2))
