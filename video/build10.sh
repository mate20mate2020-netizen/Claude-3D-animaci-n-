#!/usr/bin/env bash
# Clip de prueba de 10 s (director src/clip10.js, audio en audio10/). Voz: SCRIPT=clip10/script.json SRC=<wavs> python tools/make_voice.py - audio10
set -euo pipefail
cd "$(dirname "$0")"
python3 tools/envelope.py audio10/voice.wav audio10/env.json
python3 tools/sound10.py audio10/timeline.json audio10/bed.wav
Q="d=clip10&a=audio10" AUDIO=audio10 FRAMES=frames10 WORKERS=${WORKERS:-4} node tools/render.mjs
ffmpeg -y -loglevel error -framerate 30 -i frames10/f%05d.jpg -i audio10/voice.wav -i audio10/bed.wav \
  -filter_complex "[1]highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=5:release=80,volume=1.6[v];[2]volume=0.6[b];[v][b]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
  -map 0:v -map "[a]" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -profile:v high -movflags +faststart \
  -c:a aac -b:a 192k -ar 48000 -shortest out/clip10.mp4
echo out/clip10.mp4
