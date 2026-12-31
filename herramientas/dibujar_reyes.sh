# dibujar_reyes.sh <carpeta con tramos> <salida> "tramo:cuadros ..." [res] [samples]   ("tramo:" sin cuadros = todos)
S=/tmp/claude-0/s/297964072184/scratchpad; cd /home/user/Claude-3D-animaci-n-/town-story-engine; O=$2; R=${4:-360x640}; Q=${5:-4}
export MESA_SHADER_CACHE_DIR=$S/mesa_$(grep -m1 -A25 "model name" /proc/cpuinfo | grep -v MHz | md5sum | cut -c1-8); mkdir -p $MESA_SHADER_CACHE_DIR
for q in $3; do echo "${q%%:*} ${q#*:}"; done | xargs -P 3 -L1 sh -c 'mkdir -p '$O'/$0/f; env UNA_SOMBRA=1 MODO_REAL=1 NO_HOLES=1 ${1:+FRAME_LIST=$1} blender -b --python bounce/render/blender_render.py -- '$1'/$0/bake.json '$O'/$0/f --res '$R' --samples '$Q' --blur 0 --dof 0 --quality preview > '$O'/$0/log 2>&1; grep -hE "Error|line [0-9]+, in" '$O'/$0/log | grep -v EGL | tail -4 | sed "s/^/$0 /"'
