#!/bin/bash
# tools/gait.sh <вид> [клипы] [азимуты] — пересобрать существо и показать шаг: 12 фаз, сбоку и спереди → work/shots/gait_<вид>.jpg
cd "$(dirname "$0")/.."; k=$1; /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P work/scripts/rig.py -- $k --gait ${2:-walk,run} 2>&1 | grep -E "Error|line [0-9]|GLB|ШАГ"
python3 - $k ${2:-walk,run} <<'P'
from PIL import Image,ImageDraw
import sys
k,A=sys.argv[1],sys.argv[2].split(','); S=f'work/shots/rig/{k}_g_'; R=[(a,z) for a in A for z in ('side','front')]; W=Image.new('RGB',(12*190,len(R)*230)); d=ImageDraw.Draw(W)
for j,(a,z) in enumerate(R):
    for i in range(12): im=Image.open(f'{S}{a}_{z}_{i}.jpg'); w,h=im.size; W.paste(im.resize((230,230)).crop((20,0,210,230)),(i*190,j*230))
    d.text((6,j*230+4),f'{a} {z}',fill=(255,220,80))
W.save(f'work/shots/gait_{k}.jpg')
P
