#!/usr/bin/env python3
# sheet.py <out.jpg> <колонок> <ширина> файлы…   или   sheet.py <папка> <out.jpg> [ширина] [колонок] [маска] — лист кадров
import sys,glob,os
from PIL import Image,ImageDraw
A=sys.argv[1:]
if A[0].endswith('.jpg'): o,C,W,fs=A[0],int(A[1]),int(A[2]),A[3:]
else: d,o=A[:2]; W=int(A[2]) if len(A)>2 else 480; C=int(A[3]) if len(A)>3 else 4; M=A[4] if len(A)>4 else "*"; fs=sorted(f for f in glob.glob(f"{d}/{M}") if f.endswith((".png",".jpg")) and "/_" not in f)
ims=[Image.open(f).convert("RGB") for f in fs]; H=int(W*ims[0].height/ims[0].width); R=(len(fs)+C-1)//C; s=Image.new("RGB",(W*C,H*R))
for i,(f,m) in enumerate(zip(fs,ims)): s.paste(m.resize((W,H),Image.LANCZOS),(i%C*W,i//C*H)); ImageDraw.Draw(s).text((i%C*W+5,i//C*H+3),os.path.basename(f)[:-4],fill=(255,230,80))
s.save(o,quality=88)
