"""Доска физиков и карта станции: work/art/{board1,map1}.png → game/tex/decals"""
import sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
F='game/fonts/'; 
b=Image.open('work/art/board1.png').convert('RGB').resize((1408,864),Image.LANCZOS); a=np.asarray(b).astype('f4')/255; a=np.clip(a*1.5+.015,0,1); Image.fromarray((np.dstack([a,np.ones(a.shape[:2])])*255).astype('u1')).save('game/tex/decals/board1.png')
m=Image.open('work/art/map1.png').convert('RGB'); m=m.resize((1024,1024),Image.LANCZOS); t=Image.new('L',m.size,0); d=ImageDraw.Draw(t); f=ImageFont.truetype(F+'Russo.ttf',44); f2=ImageFont.truetype(F+'PTN.ttf',19); d.text((452,30),'ПОЛЫНЬЯ',font=f,fill=255,anchor='mm'); d.text((452,58),'РАЗРЕЗ ПОДЛЁДНОЙ СТАНЦИИ',font=f2,fill=255,anchor='mm')
r=np.random.default_rng(2); n=np.asarray(Image.fromarray((r.random((128,128))*255).astype('u1')).resize(m.size,Image.BICUBIC)).astype('f4')/255; k=np.asarray(t).astype('f4')/255*np.clip(1.5-n*1.1,0,1)[...]; A=np.asarray(m).astype('f4')/255; A=A*(1-k[...,None])+np.array([.10,.18,.36])*k[...,None]
# рваный край
y,x=np.mgrid[0:1024,0:1024]; e=np.minimum(np.minimum(x,1023-x),np.minimum(y,1023-y)); al=np.clip((e-2-n*6)/2,0,1); Image.fromarray((np.dstack([np.clip(A*.95,0,1),al])*255).astype('u1')).save('game/tex/decals/map1.png'); Image.open('game/tex/decals/map1.png').convert('RGB').save('work/shots/c3.jpg')
