cd "$(dirname "$0")/.."; python3 tools/gdx.py; tools/parse.sh 2>&1 | grep -v "Identifier not found" | tail -3; COLS=5 RES=1280x720 tools/film.sh work/film_npc 0.3 24 nointro=1 play=1 probe=npc npcq=1 cp=Z2 px=18.7 pgod=1 2>&1 | tail -3; python3 -c "
from PIL import Image
W=Image.new('RGB',(1600,1350))
for i,n in enumerate((8,10,12,13,14,17)): W.paste(Image.open(f'work/film_npc/f{n:03d}.jpg').crop((240,60,1040,510)),(800*(i%2),450*(i//2)))
W.save('work/shots/npc.jpg')"
