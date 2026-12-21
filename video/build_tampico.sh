#!/usr/bin/env bash
# Clip "Tampico 1914" (director src/tampico.js, audio en audio_tamp/).
# Voz: SCRIPT=tampico/script.json SRC=<wavs Nacho> START=0.25 TAIL=1.4 python tools/make_voice.py - audio_tamp
set -euo pipefail
cd "$(dirname "$0")"
python3 tools/envelope.py audio_tamp/voice.wav audio_tamp/env.json
python3 tools/sound_tampico.py audio_tamp/timeline.json audio_tamp/bed.wav
Q="d=tampico&a=audio_tamp" AUDIO=audio_tamp FRAMES=frames_tamp WORKERS=${WORKERS:-4} node tools/render.mjs
ffmpeg -y -loglevel error -framerate 30 -i frames_tamp/f%05d.jpg -i audio_tamp/voice.wav -i audio_tamp/bed.wav \
  -filter_complex "[1]highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=5:release=80,volume=1.6[v];[2]volume=0.55[b];[v][b]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
  -map 0:v -map "[a]" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -profile:v high -movflags +faststart \
  -c:a aac -b:a 192k -ar 48000 -shortest out/tampico.mp4
echo out/tampico.mp4
