"""python3 tools/ext_tex.py — улица: горизонт из work/art/mtn_a.png, следы гусениц и ботинок, материалы"""
import numpy as np,json
from PIL import Image,ImageDraw,ImageFilter
im=Image.open('work/art/mtn_a.png').convert('RGB'); a=np.asarray(im).astype(float)/255; h,w,_=a.shape; l=a.max(-1)
top=np.zeros(w,int)
for x in range(w):
    c=l[:,x]>.085; run=np.convolve(c,np.ones(6),'valid')>=5; i=np.argmax(run); top[x]=i
t2=np.median(np.stack([np.roll(top,k) for k in (-2,-1,0,1,2)]),0).astype(int); print('skyline',t2.min(),t2.max(),h)
y=np.arange(h)[:,None]; m=np.clip(y-t2[None]+.5,0,1); y0,y1=max(0,t2.min()-14),700
rgb=a.copy(); 
for x in range(w): rgb[:t2[x]+1,x]=a[min(h-1,t2[x]+2),x]
o=np.dstack([rgb,m])[y0:y1]; O=Image.fromarray((o*255).astype('u1'),'RGBA').resize((2048,384),Image.LANCZOS); O.save('game/tex/skyline.png'); print('rows',y0,y1,'base',(672-y0)/(y1-y0),'summit',(t2.min()-y0)/(y1-y0))
rs=np.random.default_rng(4)
def fbm(n,o=5,b=8):
    s=np.zeros((n,n)); A=1
    for k in range(o): s+=A*np.asarray(Image.fromarray((rs.random((b*2**k,b*2**k))*255).astype('u1')).resize((n,n),Image.BICUBIC),float)/255; A*=.55
    return (s-s.min())/(s.max()-s.min())
n=512; v,u=np.mgrid[0:n,0:n]/n; f=fbm(n)  # след: две гусеницы поперёк, траки вдоль v
A=np.zeros((n,n)); L=np.ones((n,n))*.10
for c in (.235,.765):
    d=np.abs(u-c); tr=np.clip((.125-d)*40,0,1); cl=.5+.5*np.sin(v*2*np.pi*12); cl=np.clip((cl-.35)*3,0,1); mid=np.clip((d-.018)*60,0,1); A=np.maximum(A,tr*(.16+.36*cl*mid)*(.65+.6*f)); rim=np.exp(-((d-.14)/.014)**2); L=np.where(rim>.25,.9,L); A=np.maximum(A,rim*.35*(.4+f))
Image.fromarray(np.dstack([L*150,L*185,L*235,np.clip(A,0,1)*255]).clip(0,255).astype('u1'),'RGBA').save('game/tex/decals/track.png')
im=Image.new('L',(256,512),0); d=ImageDraw.Draw(im)
for i in range(4):
    x=88 if i%2 else 168; y=40+i*122; d.ellipse((x-22,y,x+22,y+58),fill=215); d.ellipse((x-18,y+48,x+18,y+86),fill=215); d.rectangle((x-15,y+44,x+15,y+62),fill=190)
    for k in range(5): d.line((x-20,y+8+k*11,x+20,y+8+k*11),fill=120,width=3)
im=im.filter(ImageFilter.GaussianBlur(2.2)); al=np.asarray(im,float)/255*.72; Image.fromarray(np.dstack([np.full(al.shape,14.),np.full(al.shape,22.),np.full(al.shape,34.),al*255]).astype('u1'),'RGBA').save('game/tex/decals/steps.png')
p='game/data/materials.json'; M=json.load(open(p)); M['em_win']={'emit':[1.0,.56,.22],'e':1.5}; M['snowfar']=dict(M['snow']); M['insul']={'tex':'corrugated_iron_02','tile':1.2,'tint':[1.5,1.5,1.5],'sat':.1,'rough':.55}; json.dump(M,open(p,'w'),ensure_ascii=False)
