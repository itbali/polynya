#!/bin/bash
# очередь генераций по одной; сторож — свободное место на диске (swap)
cd "$(dirname "$0")/.."
for k in "$@"; do
  [ -s work/ml/dec/${k}_tex.npz ] && continue
  tools/gen3d.sh $k 20000 1024 ${PIPE:-512} & P=$!
  while kill -0 $P 2>/dev/null; do sleep 4; f=$(df -g /System/Volumes/Data | tail -1 | awk '{print $4}'); if [ "$f" -lt 6 ]; then pkill -f mlx-spatial-trellis2; echo "$k STOP disk $f" >> work/logs/gen3d.log; sleep 20; fi; done
done
echo ALLDONE >> work/logs/gen3d.log
