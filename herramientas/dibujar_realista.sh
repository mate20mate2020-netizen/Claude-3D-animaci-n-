export MESA_SHADER_CACHE_DIR=/tmp/claude-0/s/297964072184/scratchpad/mesa_$(grep -m1 -A25 "model name" /proc/cpuinfo | grep -v MHz | md5sum | cut -c1-8); mkdir -p $MESA_SHADER_CACHE_DIR   # una memoria por tipo de procesador
# real_cola.sh <carpeta> "tramo:n ..." <paso> <tanda> <samples>
D=$(dirname $0)
for q in $2; do t=${q%%:*}; n=${q#*:}; F=""; c=0
 for i in $(seq 0 $3 $((n-1))); do [ -s $1/$t/f/$(printf %04d $i).png ] && continue; F="$F${F:+,}$i"; c=$((c+1)); [ $c = $4 ] && { echo "$t $F"; F=""; c=0; }; done
 [ -n "$F" ] && echo "$t $F"; done | xargs -P 3 -L 1 sh -c 'UNA_SOMBRA=1 MODO_REAL=1 bash '$D'/dibujar_tramo.sh '$1' $0 $1 720x1280 '$5
