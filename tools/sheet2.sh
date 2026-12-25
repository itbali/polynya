#!/bin/bash
# tools/sheet2.sh <json> <имя> <глава|-> [столбцов] — снять виды из json и собрать лист work/shots/<имя>.jpg
cd "$(dirname "$0")/.."; o=work/shots/$2; mkdir -p $o; find $o -name '*.png' -delete; ACT=$([ "$3" = - ] || echo "$3") LIM=${LIM:-75} tools/snap2.sh $1 $o ${RES:-960x540}
python3 - $o ${4:-5} <<'P'
import sys,glob; from PIL import Image,ImageDraw
o,c=sys.argv[1],int(sys.argv[2]); f=sorted(glob.glob(o+'/*.png')); w,h=Image.open(f[0]).size; w2=min(w,2560//c); h2=h*w2//w; W=Image.new('RGB',(c*w2,((len(f)+c-1)//c)*h2))
for i,p in enumerate(f): im=Image.open(p).convert('RGB').resize((w2,h2)); ImageDraw.Draw(im).text((8,6),p.split('/')[-1][:-4],fill=(255,255,0)); W.paste(im,(i%c*w2,i//c*h2))
W.save(o+'.jpg',quality=88); print(len(f),'кадров',o+'.jpg')
P
