#!/usr/bin/env bash
# Clip "¿Y si Mbappé fuera rey de Francia?" (director src/mbappe.js, audio en audio_mbap/).
# Voz: SCRIPT=mbappe/script.json SRC=<wavs Nacho> START=0.25 TAIL=1.4 python tools/make_voice.py - audio_mbap
set -euo pipefail
cd "$(dirname "$0")"
python3 tools/envelope.py audio_mbap/voice.wav audio_mbap/env.json
python3 tools/sound_mbappe.py audio_mbap/timeline.json audio_mbap/bed.wav
Q="d=mbappe&a=audio_mbap" AUDIO=audio_mbap FRAMES=frames_mbap WORKERS=${WORKERS:-4} node tools/render.mjs
ffmpeg -y -loglevel error -framerate 30 -i frames_mbap/f%05d.jpg -i audio_mbap/voice.wav -i audio_mbap/bed.wav \
  -filter_complex "[1]highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=5:release=80,volume=1.6[v];[2]volume=0.55[b];[v][b]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
  -map 0:v -map "[a]" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -profile:v high -movflags +faststart \
  -c:a aac -b:a 192k -ar 48000 -shortest out/mbappe.mp4
echo out/mbappe.mp4
