#!/bin/bash
# держит сторожа gen3d.sh на паузе, пока генератор жив и считает; снимает паузу, когда файл готов, процесс умер или прошло 25 минут
cd "$(dirname "$0")/../.."; w=$1; k=$2; f=work/ml/run_$k/decoded/texture_decoder_pbr.npz; e=$(( $(date +%s)+1500 )); s0=-1
while [ $(date +%s) -lt $e ]; do sleep 4; pgrep -f "generate-textured w in/$k.png" >/dev/null || break; if [ -s $f ]; then s=$(stat -f %z $f); [ $s = $s0 ] && break; s0=$s; fi; done
echo "$(date +%T) $k: снимаю паузу, файл $(ls -la $f 2>/dev/null | awk '{print $5}')"; kill -CONT $w
