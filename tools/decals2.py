#!/usr/bin/env python3
"""tools/decals2.py — наклейки второго двора: трещины льда и посадочный знак. Отдельно, чтобы не пересоздавать остальные"""
import random,math,os
from PIL import Image,ImageDraw,ImageFilter,ImageChops
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/game/tex/decals/'
r=random.Random(5); W,H=2048,512; im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
def crack(x,y,a,L,w,dep=0):
    n=int(L/14); 
    for i in range(n):
        a+=r.gauss(0,.16); nx,ny=x+math.cos(a)*14,y+math.sin(a)*14; k=1-i/n; d.line((x,y,nx,ny),fill=int(255*(.35+.65*k)),width=max(1,round(w*k))); x,y=nx,ny
        if dep<3 and r.random()<.13*(1-dep*.25): crack(x,y,a+r.choice((-1,1))*r.uniform(.4,1.1),L*r.uniform(.2,.5)*k,w*.55,dep+1)
for yy,L,w in ((250,1900,9),(262,1500,6),(240,1000,5),(258,700,4)): crack(0,yy,r.uniform(-.08,.08),L,w)
soft=im.filter(ImageFilter.GaussianBlur(9)).point(lambda v:min(255,int(v*1.5))); a=ImageChops.lighter(im,soft.point(lambda v:int(v*.45))); fade=Image.new('L',(W,H)); fade.putdata([int(255*min(1,(W-x)/500)*min(1,min(y,H-y)/90)) for y in range(H) for x in range(W)]); a=ImageChops.multiply(a,fade)
o=Image.new('RGBA',(W,H),(205,232,245,0)); o.putalpha(a.point(lambda v:int(v*.8))); o.resize((1024,256),Image.LANCZOS).save(R+'ice_crack.png')
S=1024; im=Image.new('L',(S,S),0); d=ImageDraw.Draw(im); d.ellipse((40,40,S-40,S-40),outline=255,width=52); [d.rectangle(q,fill=255) for q in ((330,280,420,744),(604,280,694,744),(330,470,694,556))]
n=Image.new('L',(64,64)); n.putdata([r.randint(0,255) for _ in range(4096)]); n=n.resize((S,S),Image.BICUBIC); f=Image.new('L',(256,256)); f.putdata([r.randint(0,255) for _ in range(65536)]); f=f.resize((S,S),Image.BICUBIC)
m=Image.blend(n,f,.55); im=im.filter(ImageFilter.GaussianBlur(5)); a=ImageChops.multiply(im,m.point(lambda v:max(0,min(255,int((v-70)*2.6))))); o=Image.new('RGBA',(S,S),(24,22,22,0)); o.putalpha(a.point(lambda v:int(v*.85))); o.save(R+'heli_h.png'); print('наклейки: ice_crack, heli_h')
