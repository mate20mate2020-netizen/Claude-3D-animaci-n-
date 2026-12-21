#!/usr/bin/env bash
# Clip "Torre de Pisa" (director src/pisa.js, audio en audio_pisa/). Voz: SCRIPT=pisa/script.json SRC=<wavs> START=0.2 TAIL=1.3 python tools/make_voice.py - audio_pisa
set -euo pipefail
cd "$(dirname "$0")"
python3 tools/envelope.py audio_pisa/voice.wav audio_pisa/env.json
python3 tools/sound_pisa.py audio_pisa/timeline.json audio_pisa/bed.wav
Q="d=pisa&a=audio_pisa" AUDIO=audio_pisa FRAMES=frames_pisa WORKERS=${WORKERS:-4} node tools/render.mjs
ffmpeg -y -loglevel error -framerate 30 -i frames_pisa/f%05d.jpg -i audio_pisa/voice.wav -i audio_pisa/bed.wav \
  -filter_complex "[1]highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=5:release=80,volume=1.6[v];[2]volume=0.6[b];[v][b]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
  -map 0:v -map "[a]" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -profile:v high -movflags +faststart \
  -c:a aac -b:a 192k -ar 48000 -shortest out/pisa.mp4
echo out/pisa.mp4
