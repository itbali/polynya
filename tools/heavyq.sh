#!/bin/bash
# tools/heavyq.sh [часов] — тяжёлая очередь: генератор голов и музыка запускаются по одному и только когда соседи освободили память и процессор
cd "$(dirname "$0")/.."; END=$(( $(date +%s) + ${1:-6} * 3600 ))
free_gb(){ vm_stat | awk '/page size/{p=$8} /Pages free|inactive|speculative|purgeable/{gsub("\\.","",$NF); s+=$NF} END{printf "%d",s*p/1073741824}'; }
calm(){ l=$(sysctl -n vm.loadavg | awk '{printf "%d",$2}'); [ "$(free_gb)" -ge ${1:-9} ] && [ $l -lt 60 ] && ! pgrep -f "tools/act9.sh|tools/zones.sh|build.py --" >/dev/null; }
wait_calm(){ while [ "$(date +%s)" -lt $END ]; do calm $1 && sleep 8 && calm $1 && return 0; sleep 25; done; return 1; }
for k in woman5_h man5_h; do [ -s work/ml/dec/${k}_tex.npz ] && continue; for t in 1 2 3; do wait_calm 9 || exit 1; echo "$(date +%T) $k попытка $t, свободно $(free_gb) ГБ"; LIMIT=1500 tools/gen3d.sh $k 20000 2048 $([ $t = 3 ] && echo 1024_cascade || echo 512) $((41+t)); [ -s work/ml/dec/${k}_tex.npz ] && break; done; done
for j in 3b 3a; do wait_calm 10 || exit 1; echo "$(date +%T) музыка $j"; SWP=14000 tools/music_when_free.sh work/music/jobs$j.json 90; done; echo "$(date +%T) всё"
