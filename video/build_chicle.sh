#!/usr/bin/env bash
# Clip "El chicle de Santa Anna" (director src/chicle.js, audio en audio_chic/).
# Voz: SCRIPT=chicle/script.json SRC=<wavs Nacho> START=0.25 TAIL=1.4 python tools/make_voice.py - audio_chic
set -euo pipefail
cd "$(dirname "$0")"
python3 tools/envelope.py audio_chic/voice.wav audio_chic/env.json
python3 tools/sound_chicle.py audio_chic/timeline.json audio_chic/bed.wav
Q="d=chicle&a=audio_chic" AUDIO=audio_chic FRAMES=frames_chic WORKERS=${WORKERS:-4} node tools/render.mjs
ffmpeg -y -loglevel error -framerate 30 -i frames_chic/f%05d.jpg -i audio_chic/voice.wav -i audio_chic/bed.wav \
  -filter_complex "[1]highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=5:release=80,volume=1.6[v];[2]volume=0.55[b];[v][b]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
  -map 0:v -map "[a]" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -profile:v high -movflags +faststart \
  -c:a aac -b:a 192k -ar 48000 -shortest out/chicle.mp4
echo out/chicle.mp4
