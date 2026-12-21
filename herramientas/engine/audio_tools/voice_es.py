"""Spanish narration for a clip, fully offline: Kokoro (Spanish voice) + faster-whisper word timings.

    python audio_tools/voice_es.py <clip_dir> [target_seconds] [voice=em_alex] [speed=1.1]

Use it instead of `make_video.py voice` when the script is in Spanish (the default aligner only knows English).
Writes <clip>/audio/vo_raw.wav, <clip>/audio/vo.wav (48 kHz mono), <clip>/timings.json and <clip>/captions.json
(the same words with accents, for the one-word captions).
"""
import difflib
import json
import os
import re
import subprocess
import sys
import unicodedata
import wave

import numpy as np
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import narrate as N  # noqa: E402

SR = N.SR
GAP = 0.28


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", w)


def write(path, a, sr):
    f = wave.open(path, "w")
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr)
    f.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()); f.close()


def read(path, sr):
    tmp = path + ".tmp.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ar", str(sr), "-ac", "1", tmp], check=True)
    f = wave.open(tmp)
    a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768
    f.close(); os.remove(tmp)
    return a


def main():
    clip = sys.argv[1]
    target = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    voice = sys.argv[3] if len(sys.argv) > 3 else "em_alex"
    speed = float(sys.argv[4]) if len(sys.argv) > 4 else 1.1
    A = os.path.join(clip, "audio")
    os.makedirs(A, exist_ok=True)
    script = open(os.path.join(clip, "script.txt"), encoding="utf8").read().strip()

    have = [os.path.join(A, f) for f in sorted(os.listdir(A)) if f.startswith("vo_raw.")]
    raw = have[0] if have else os.path.join(A, "vo_raw.wav")     # a recording (ElevenLabs, your own) always wins
    if not have:
        from kokoro_onnx import Kokoro
        cache = os.path.join(os.path.expanduser("~"), ".cache", "kokoro")
        tts = Kokoro(os.path.join(cache, "kokoro-v1.0.onnx"), os.path.join(cache, "voices-v1.0.bin"))
        sents = [s.strip() for s in re.findall(r"[¡¿]?[^.!?]+[.!?]+|[^.!?]+$", script) if s.strip()]
        parts, gap = [], np.zeros(int(GAP * SR), np.float32)
        for s in sents:
            smp, sr = tts.create(s, voice=voice, speed=speed, lang="es")
            assert sr == SR
            parts += [N.tidy(np.asarray(smp, np.float32), SR), gap]
        write(raw, np.concatenate(parts[:-1]), SR)

    a = read(raw, SR) if have else N.tidy(read(raw, SR), SR, 0.22)   # keep a recording's own pacing
    d0 = len(a) / SR
    tempo = min(1.25, max(1.0, d0 / target)) if target else 1.0
    tight = os.path.join(A, "_tight.wav")
    write(tight, a, SR)
    vo = os.path.join(A, "vo.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tight, "-filter:a", "atempo=%.4f" % tempo, "-ar", "48000",
                    "-ac", "1", vo], check=True)
    os.remove(tight)
    pcm = read(vo, 16000)
    dur = len(pcm) / 16000

    from faster_whisper import WhisperModel
    model = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(pcm, language="es", word_timestamps=True, beam_size=5, initial_prompt=script[:800])
    heard = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
    toks = script.split()
    T = [None] * len(toks)
    sm = difflib.SequenceMatcher(None, [norm(t) for t in toks], [norm(h[0]) for h in heard], autojunk=False)
    for i, j, n in sm.get_matching_blocks():
        for k in range(n):
            T[i + k] = [heard[j + k][1], heard[j + k][2]]
    miss = sum(1 for x in T if x is None)
    T = N.fill(T, toks, dur)
    times = [[round(s, 3), round(e, 3)] for s, e in T]
    for name in ("timings.json", "captions.json"):
        json.dump(dict(words=toks, times=times, duration=round(dur, 3)),
                  open(os.path.join(clip, name), "w", encoding="utf8"), ensure_ascii=False, indent=0)
    print("raw %.1fs  tempo %.3f  final %.1fs  words %d  aligned %d  filled %d" % (
        d0, tempo, dur, len(toks), len(toks) - miss, miss))


if __name__ == "__main__":
    main()
