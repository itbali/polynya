#!/bin/bash
# tools/gen3d.sh <вид> [граней] [текстура] [тип] [seed] — концепт → декодированный объём TRELLIS.2 (MLX, локально) в work/ml/dec/; дальше remesh.py и low.py
cd "$(dirname "$0")/../work/ml"; k=$1; F=${2:-20000}; T=${3:-2048}; P=${4:-1024_cascade}; S=${5:-42}
[ -s dec/${k}_tex.npz ] && exit 0
o=run_$k; mkdir -p $o dec; t0=$(date +%s)
nice -n 3 env/bin/mlx-spatial-trellis2 generate-textured w in/$k.png --dino-root w/dinov3 --output $o/$k.glb --pipeline-type $P --seed $S --texture-size $T --glb-target-faces $F --save-decoded > ../logs/gen_$k.log 2>&1 & p=$!
s0=-1; while kill -0 $p 2>/dev/null; do sleep 3; [ $(( $(date +%s)-t0 )) -gt ${LIMIT:-900} ] && { echo "$k завис"; kill $p; break; }; f=$o/decoded/texture_decoder_pbr.npz; if [ -s $f ]; then s=$(stat -f %z $f); [ $s = $s0 ] && { sleep 2; kill $p; break; }; s0=$s; fi; done
wait $p 2>/dev/null; [ -s $o/decoded/texture_decoder_pbr.npz ] && mv $o/decoded/shape_decoder_fields.npz dec/${k}_shape.npz && mv $o/decoded/texture_decoder_pbr.npz dec/${k}_tex.npz && r=OK || r=FAIL
echo "$k $r $(( $(date +%s)-t0 )) с" | tee -a ../logs/gen3d.log
