#!/bin/bash
# tools/publish.sh [--dry] — собрать сайт игры в work/site и выложить: страницы и движок на сервер (ssh-имя в POLYNYA_HOST → ~/projects/polynya),
# пакеты игры кусками в хранилище R2 (polynya-files.dyuzhev.dev). Те же куски лежат на сервере как запасной путь.
set -euo pipefail; cd "$(dirname "$0")/.."; S=work/site; V="01_minute 02_hour 03_final 05_suit 06_boss 07_worlds 08_rooms 09_icebreaker 10_town 11_keeper"; HOST=${POLYNYA_HOST:-contabo}; R=projects/polynya
mkdir -p $S/snapshots; python3 tools/parts.py $V
for v in $V; do mkdir -p $S/snapshots/$v; rsync -a --exclude .DS_Store --exclude index.html --exclude '*.pck' snapshots/$v/ $S/snapshots/$v/; done
bq(){ [ "$1.br" -nt "$1" ] || { brotli -f -q 10 "$1" -o "$1.br"; touch "$1.br"; }; }
for v in $V; do bq $S/snapshots/$v/index.wasm; bq $S/snapshots/$v/index.js; done
VERS="$V" python3 -I tools/publish_pages.py $S; find $S -name '*.html' | while read f; do bq "$f"; done; du -sh $S | cut -f1
[ "${1:-}" = --dry ] && exit 0
# сначала куски, потом страницы: страница никогда не ссылается на то, чего ещё нет
ssh $HOST "mkdir -p $R/site"; python3 tools/r2.py & P=$!
# связь с сервером рвётся на больших файлах: повторяем, rsync продолжает с того же места
up(){ for i in 1 2 3 4 5; do rsync -a --partial --timeout=60 "$@" && return 0; echo "rsync оборвался, попытка $i"; sleep 5; done; echo "СТРАНИЦЫ НЕ ВЫЛОЖЕНЫ: rsync не прошёл"; return 1; }
up $S/parts $HOST:$R/site/; wait $P; [ "$(ls $S/parts | wc -l)" -le "$(ssh $HOST "ls $R/site/parts | wc -l")" ]; echo "куски на сервере"
up --exclude parts $S/ $HOST:$R/site/; echo "страницы на сервере"
rsync -ai server/ $HOST:$R/ | grep -q "^<f" && ssh $HOST "cd $R && docker compose up -d --force-recreate" 2>&1 | tail -1
curl -s -o /dev/null -w "https://polynya.dyuzhev.dev/ → %{http_code}\n" https://polynya.dyuzhev.dev/
for v in $V; do curl -s --compressed https://polynya.dyuzhev.dev/snapshots/$v/ | cmp -s - $S/snapshots/$v/index.html && echo "$v — на сайте свежая" || { echo "$v — НА САЙТЕ СТАРАЯ СТРАНИЦА"; exit 1; }; done
