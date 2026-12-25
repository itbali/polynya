#!/bin/bash
# раскадровки движения рук: tools/seq.sh <json> <лист.jpg> [WxH]
cd "$(dirname "$0")/.."; rm -f "$2"; d=work/shots/seq_$(basename $1 .json); mkdir -p $d; rm -f $d/*.jpg
perl -e 'alarm shift; exec @ARGV' ${LIM:-95} godot --audio-driver Dummy --path game --resolution ${3:-960x540} -- mute=1 nolock=1 snap=$PWD/$1 out=$PWD/$d > work/logs/seq_$(basename $1 .json).log 2>&1
grep -A2 -E "SCRIPT ERROR|Parse Error" work/logs/seq_$(basename $1 .json).log | awk '!s[$0]++' | head -8
python3 - "$1" "$d" "$2" <<'P'
import sys,json; from PIL import Image,ImageDraw
L=json.load(open(sys.argv[1])); w=426; rows=[]
for s in L:
    r=[Image.open(f"{sys.argv[2]}/{s['n']}_{i}.jpg") for i in range(len(s['at']))]; h=int(w*r[0].height/r[0].width); R=Image.new('RGB',(w*6,h*((len(r)+5)//6)))
    for i,im in enumerate(r): im=im.resize((w,h),Image.LANCZOS); ImageDraw.Draw(im).text((6,4),f"{s['n']} {s['at'][i]:.2f}",fill=(255,230,90)); R.paste(im,(i%6*w,i//6*h))
    rows.append(R)
o=Image.new('RGB',(w*6,sum(r.height for r in rows))); y=0
for r in rows: o.paste(r,(0,y)); y+=r.height
o.save(sys.argv[3],quality=88); print(o.size)
P
