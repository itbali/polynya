#!/bin/bash
# music_when_free.sh <jobs.json> [минут] — ждёт, пока на компьютере освободится память, и только тогда генерирует музыку.
# Модель занимает около 12 ГБ; если рядом работают эмуляторы, она уходит в своп и забивает диск, поэтому за диском следит сторож.
cd "$(dirname "$0")/.."; J=$1; END=$(( $(date +%s) + ${2:-180} * 60 )); ACE=~/Projects/YT/music-models
swp(){ sysctl -n vm.swapusage | sed -E 's/.*used = ([0-9]+).*/\1/'; }; dsk(){ df -m /System/Volumes/Data | tail -1 | awk '{print $4}'; }
while [ "$(date +%s)" -lt $END ]; do
  if [ "$(swp)" -lt "${SWP:-9000}" ] && [ "$(dsk)" -gt "${DSK:-16000}" ]; then
    echo "$(date +%T) старт: своп $(swp) МБ, диск $(dsk) МБ"
    nice -n 5 $ACE/ACE-Step-1.5/.venv/bin/python $ACE/gen.py --lm none --jobs "$J" > work/logs/music_free.log 2>&1 & P=$!
    while kill -0 $P 2>/dev/null; do sleep 10; [ "$(dsk)" -lt 5000 ] && { echo "$(date +%T) диска мало ($(dsk) МБ) — остановлено"; kill $P; sleep 60; break; }; done
    wait $P 2>/dev/null; python3 -c "import json,os,sys; L=[q['out'] for q in json.load(open('$J'))]; m=[o for o in L if not os.path.exists(os.path.expanduser(o))]; print('нет:',m) if m else print('готово',L); sys.exit(bool(m))" && exit 0
  fi
  sleep 60
done
echo "не дождались"; exit 1
