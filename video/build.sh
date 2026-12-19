#!/usr/bin/env bash
# Pipeline completo. Requisitos: node, ffmpeg, python3 (+ venv con piper-tts y faster-whisper para la voz)
set -euo pipefail
cd "$(dirname "$0")"
# 1) voz (opcional si audio/voice.wav ya existe):  SRC=<carpeta con <id>.wav> python tools/make_voice.py - audio   (la versión actual usa la voz "Nacho" de Inworld vía Speko; con Piper: python tools/make_voice.py <voz.onnx> audio)
python3 tools/envelope.py audio/voice.wav audio/env.json
python3 tools/sound.py audio/timeline.json audio/bed.wav
WORKERS=${WORKERS:-4} node tools/render.mjs
ffmpeg -y -loglevel error -framerate 30 -i frames/f%05d.jpg -i audio/voice.wav -i audio/bed.wav \
  -filter_complex "[1]highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=5:release=80,volume=1.6[v];[2]volume=0.55[b];[v][b]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
  -map 0:v -map "[a]" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -profile:v high -movflags +faststart \
  -c:a aac -b:a 192k -ar 48000 -shortest out/wald_short.mp4
echo "out/wald_short.mp4"
