#!/usr/bin/env bash
# Clip "La tormenta de 1859 (prueba de 10 s)" (director src/tormenta.js, audio en audio_torm/).
# Voz: SCRIPT=tormenta/script.json SRC=<wavs Nacho> START=0.25 TAIL=1.0 python tools/make_voice.py - audio_torm
set -euo pipefail
cd "$(dirname "$0")"
python3 tools/envelope.py audio_torm/voice.wav audio_torm/env.json
python3 tools/sound_torm.py audio_torm/timeline.json audio_torm/bed.wav
Q="d=tormenta&a=audio_torm" AUDIO=audio_torm FRAMES=frames_torm WORKERS=${WORKERS:-4} node tools/render.mjs
ffmpeg -y -loglevel error -framerate 30 -i frames_torm/f%05d.jpg -i audio_torm/voice.wav -i audio_torm/bed.wav \
  -filter_complex "[1]highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=5:release=80,volume=1.6[v];[2]volume=0.55[b];[v][b]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
  -map 0:v -map "[a]" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -profile:v high -movflags +faststart \
  -c:a aac -b:a 192k -ar 48000 -shortest out/tormenta.mp4
echo out/tormenta.mp4
