#!/bin/bash
# очередь объёмов по одному; ждёт появления картинки в in/, сторож — свободное место на диске
cd "$(dirname "$0")/../.."
for k in "$@"; do
  for i in $(seq 1 240); do [ -s work/ml/in/$k.png ] && break; sleep 10; done; [ -s work/ml/in/$k.png ] || { echo "$k нет картинки"; continue; }
  tools/gen3d.sh $k 20000 2048 ${PIPE:-1024_cascade} & P=$!
  while kill -0 $P 2>/dev/null; do sleep 4; f=$(df -g /System/Volumes/Data | tail -1 | awk '{print $4}'); if [ "$f" -lt 6 ]; then pkill -f mlx-spatial-trellis2; echo "$k СТОП, диск $f ГБ"; sleep 20; fi; done
done; echo ОЧЕРЕДЬ ГОТОВА
