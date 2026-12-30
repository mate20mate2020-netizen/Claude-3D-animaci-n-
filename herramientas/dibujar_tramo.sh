# uso: tramo.sh <carpeta> <tramo> <cuadros> [res] [samples]
cd /home/user/Claude-3D-animaci-n-/town-story-engine
FRAME_LIST=$3 NO_HOLES=1 blender -b --python bounce/render/blender_render.py -- $1/$2/bake.json $1/$2/f --res ${4:-216x384} --samples ${5:-2} --blur 0 --dof 0 --quality preview > $1/$2/log 2>&1; grep -E "Error:|line [0-9]+, in" $1/$2/log | grep -v EGL | tail -5
