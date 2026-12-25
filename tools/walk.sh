#!/bin/bash
# tools/walk.sh [json] [имя листа] — проходы существ в игре: раскадровка и проскальзывание стоп
cd "$(dirname "$0")/.."; j=${1:-work/gait.json}; o=work/shots/walk; mkdir -p $o; rm -f $o/*.jpg; l=work/logs/walk.log
perl -e 'alarm shift; exec @ARGV' ${LIM:-110} godot --fixed-fps 60 --audio-driver Dummy --path game --resolution 640x480 -- mute=1 nolock=1 nowarm=1 act=${ACT:-ZS} look=$PWD/$j out=$PWD/$o > $l 2>&1
grep -E -A2 "SCRIPT ERROR|Parse Error|SHADER ERROR" $l | grep -v "^--" | awk '!s[$0]++' | head -20; grep ПРОХОД $l
python3 - $j work/shots/${2:-walk}.jpg <<'P'
import json,sys,glob
from PIL import Image,ImageDraw
J=json.load(open(sys.argv[1])); C=10; W=Image.new('RGB',(C*270,len(J)*270)); d=ImageDraw.Draw(W)
for r,q in enumerate(J):
    for i,f in enumerate(sorted(glob.glob(f"work/shots/walk/{q['n']}_*.jpg"))[:C]): im=Image.open(f); W.paste(im.crop((80,0,560,480)).resize((270,270)),(i*270,r*270))
    d.text((5,r*270+4),q['n'],fill=(255,220,80))
W.save(sys.argv[2])
P
