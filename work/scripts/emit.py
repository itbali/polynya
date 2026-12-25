#!/usr/bin/env python3
# emit.py [виды…] — карта свечения из готовой развёртки (без Blender): маска по цвету, внутри остаётся рисунок, края мягкие
import sys,numpy as np
from PIL import Image,ImageFilter
R=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+''
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
RULE={
 'soldier':lambda r,g,b:sm(r-g,.08,.20)*sm(r-b,.20,.35),
 'drone':lambda r,g,b:sm(r-g,.22,.42)*sm(r-b,.2,.4),
 'hound':lambda r,g,b:sm(g-r,.22,.45)*sm(g,.40,.66),
 'carrier':lambda r,g,b:sm((b-r)*9-.9,0,1)*sm(b,.3,.34),
 'spitter':lambda r,g,b:sm(g-b,.17,.36)*sm(g-r,-.075,.02),
 'skat':lambda r,g,b:sm(r-b,.27,.42)*sm(g-b,.10,.18)*sm(r,.34,.48),
 'leviathan':lambda r,g,b:sm(np.minimum(g,b)-r,.10,.18)*sm(g,.30,.45),
 'boss':lambda r,g,b:sm(b-g,.30,.46)*sm(r,.36,.56)*sm(b,.5,.75)}
COL={'skat':(1,.55,.14),'leviathan':(.35,.95,1),'soldier':(1,.55,.16),'drone':(1,.16,.10),'hound':(.12,.86,1),'carrier':(.35,.8,1),'spitter':(.62,1,.10),'boss':(.80,.28,1)}
for k in sys.argv[1:] or RULE:
    im=Image.open(f'{R}/game/models/tex/en_{k}_diff.jpg' if k in ('hound','boss') else f'{R}/work/detail/{k}/tex.jpg').convert('RGB'); a=np.asarray(im).astype('f4')/255; r,g,b=a[...,0],a[...,1],a[...,2]
    m=np.clip(RULE[k](r,g,b),0,1); m=np.asarray(Image.fromarray((m*255).astype('u1')).filter(ImageFilter.MaxFilter(3) if k=='leviathan' else ImageFilter.MedianFilter(3 if k=='boss' else 5)).filter(ImageFilter.GaussianBlur(6 if k=='spitter' else 1.8))).astype('f4')/255
    l=a.max(-1); on=m>.5; lo,hi=np.percentile(l[on],[4,99]) if on.sum()>50 else (0,1); d=np.clip((l-lo)/(hi-lo+1e-4),0,1)**1.6 # рисунок внутри свечения
    e=(m*(.16+.84*d))[...,None]*(np.array(COL[k])*(1-.35*d[...,None])+.35*d[...,None]*a/np.maximum(l[...,None],.05))
    Image.fromarray((np.clip(e,0,1)*255).astype('u1')).resize((1024,1024),Image.BOX).save(f'{R}/game/models/tex/en_{k}_emit.jpg',quality=92,subsampling=0); print(k,'cover %.4f'%m.mean(),'max %.2f'%e.max())
