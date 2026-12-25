"""Наклейки, шум, знаки, пятна → game/tex/decals, game/tex/noise.png, hazard"""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,random,os,math
R='game/tex/decals/'; F='game/fonts/'; rng=np.random.default_rng(5); random.seed(5)
def fnt(n,s,w=None):
    f=ImageFont.truetype(F+n,s)
    if w:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f
def fbm(n,oct=6,base=4,per=.55,seed=0):
    r=np.random.default_rng(seed); o=np.zeros((n,n)); a=1; t=0
    for k in range(oct):
        g=base*2**k
        if g>n: break
        m=r.random((g,g)); m=np.pad(m,1,mode='wrap'); im=Image.fromarray((m*255).astype('uint8')).resize((int(n*(g+2)/g),)*2,Image.BICUBIC); s=int(n/g); o+=a*np.asarray(im,dtype=float)[s:s+n,s:s+n]/255; t+=a; a*=per
    return o/t
def norm(a): a=(a-a.min())/(a.max()-a.min()); return a
N=512; ch=[norm(fbm(N,7,4,.55,s)) for s in (1,2,3)]; Image.fromarray((np.dstack(ch)*255).astype('uint8')).save('game/tex/noise.png')
def wear(im,amt=.35,seed=1,scr=60):
    a=np.asarray(im.convert('RGBA'),dtype=float).copy(); h,w=a.shape[:2]; n=norm(fbm(1024,7,6,.7,seed))[:h,:w] if max(h,w)<=1024 else np.asarray(Image.fromarray((norm(fbm(1024,7,6,.7,seed))*255).astype('uint8')).resize((w,h)))/255.
    m=np.clip((n-amt)*9,0,1); a[...,3]*=.25+.75*m; g=norm(fbm(1024,5,3,.5,seed+9)); g=np.asarray(Image.fromarray((g*255).astype('uint8')).resize((w,h)))/255.; a[...,:3]*=(.62+.45*g)[...,None]
    im=Image.fromarray(np.clip(a,0,255).astype('uint8')); d=ImageDraw.Draw(im)
    for _ in range(scr): x,y=random.random()*w,random.random()*h; an=random.random()*6; L=random.random()*w*.06; d.line([x,y,x+math.cos(an)*L,y+math.sin(an)*L],fill=(0,0,0,0),width=1)
    return im
def sign(name,txt,w=1024,h=256,bg=(28,62,92),fg=(235,232,220),font='PTN.ttf',stripe=None,sub=None,amt=.33):
    im=Image.new('RGBA',(w,h),(*bg,255)); d=ImageDraw.Draw(im); m=int(h*.05); d.rectangle([m,m,w-m,h-m],outline=(*fg,255),width=max(2,h//42)); s=int(h*(.62 if not sub else .46)); f=fnt(font,s)
    while d.textlength(txt,font=f)>w*.9: s-=2; f=fnt(font,s)
    d.text((w/2,h*(.5 if not sub else .38)),txt,font=f,fill=(*fg,255),anchor='mm')
    if sub:
        s2=int(h*.22); f2=fnt(font,s2)
        while d.textlength(sub,font=f2)>w*.86: s2-=1; f2=fnt(font,s2)
        d.text((w/2,h*.75),sub,font=f2,fill=(*fg,255),anchor='mm')
    wear(im,amt,sum(map(ord,name))).save(R+name+'.png')
Y=((214,170,40),(20,20,18)); RD=((150,28,20),(240,235,225)); GR=((30,82,58),(235,235,220))

sign('sign_charger','ЗАРЯДКА КОСТЮМА',1280,240,(24,58,96),amt=.22)
