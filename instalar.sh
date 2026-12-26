#!/usr/bin/env bash
# Instala Town Story Engine (la skill para hacer Shorts estilo "En este pueblo...") con voz en español.
# Uso:  bash instalar.sh        (después abrí Claude Code dentro de town-story-engine/)
set -e
cd "$(dirname "$0")"
[ -d town-story-engine ] || git clone --depth 1 https://github.com/CocajolaOffical/town-story-engine.git
cp -r herramientas/engine/. town-story-engine/    # voz en español, salón de clases (classroom), asientos de pupitres
cd town-story-engine
[ -f settings.json ] || cp settings.example.json settings.json
python3 setup_check.py --fix
python3 setup_check.py --kokoro          # voz gratis sin internet (incluye voces en español)
python3 -m pip install faster-whisper    # tiempos de cada palabra en español
# usar la voz Kokoro (la voz de Microsoft necesita internet directo)
python3 -c "import json;s=json.load(open('settings.json'));s['voice']['provider']='kokoro';json.dump(s,open('settings.json','w'),indent=2)"
echo "Listo. Video de ejemplo en español:"
echo "  python3 make_video.py new mentira_hunde --text \"\$(cat ../videos/mentira_hunde/script.txt)\""
echo "  cp ../videos/mentira_hunde/plan.json bounce/clips/mentira_hunde/"
echo "  python3 audio_tools/voice_es.py bounce/clips/mentira_hunde 55"
echo "  python3 make_video.py check mentira_hunde && python3 make_video.py final mentira_hunde"
