#!/bin/bash
# tools/anim.sh <вид> [флаги] — экспорт скелета и лист анимаций work/shots/rig_s_<вид>.jpg
cd "$(dirname "$0")/.."; k=$1; shift; /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P work/scripts/rig.py -- $k --sheet all $@ 2>&1 | grep -E "Error|line|weights|GLB|emit|rifle|щуп|ШАГ"
python3 - $k <<'P'
from PIL import Image,ImageDraw
import glob,sys,re,os
k=sys.argv[1]; S='work/shots/rig/'; A=[]; 
for f in sorted(glob.glob(f'{S}{k}_*_0.jpg'),key=os.path.getmtime): A.append(re.match(rf'{k}_(.+)_0\.jpg',os.path.basename(f)).group(1))
W=Image.new('RGB',(8*230,len(A)*230)); d=ImageDraw.Draw(W)
for j,a in enumerate(A):
    for i in range(8): W.paste(Image.open(f'{S}{k}_{a}_{i}.jpg').resize((230,230)),(i*230,j*230))
    d.text((6,j*230+4),a,fill=(255,220,80))
W.save(f'work/shots/rig_s_{k}.jpg'); print(A)
P
