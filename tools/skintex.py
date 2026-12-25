# tools/skintex.py <картинка> <имя> [сила нормали] [контраст] — бесшовная фактура pbr (diff/nor/arm) из рисунка
import sys,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
src,name=sys.argv[1:3]; ns=float(sys.argv[3]) if len(sys.argv)>3 else 3.0; N=1024
a=np.asarray(Image.open(src).convert('RGB').resize((N,N),Image.LANCZOS)).astype(np.float32)/255
seam=lambda x:(abs(x[0]-x[-1]).mean()+abs(x[:,0]-x[:,-1]).mean())/2
s0=seam(a); inner=(abs(a[1:]-a[:-1]).mean()+abs(a[:,1:]-a[:,:-1]).mean())/2
if s0>inner*1.8: # сшить: смешать со сдвинутой на половину копией по мягкой маске
    b=np.roll(a,(N//2,N//2),(0,1)); t=np.abs(np.linspace(-1,1,N)); m=np.clip((np.maximum(t[:,None],t[None])-.62)/.3,0,1); m=m*m*(3-2*m); a=a*(1-m[...,None])+b*m[...,None]
low=np.stack([gf(a[...,i],N/7,mode='wrap') for i in range(3)],-1); a=np.clip(a-(low-low.mean((0,1)))*.75,0,1) # крупные пятна мешают повтору
g=a@np.array([.3,.59,.11],np.float32); h=gf(g,1.2,mode='wrap')*.6+(gf(g,6,mode='wrap'))*1.6; dx=(np.roll(h,-1,1)-np.roll(h,1,1))*N/512*ns; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*N/512*ns
n=np.stack([-dx*4,dy*4,np.ones_like(dx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
ao=np.clip(1-(gf(g,14,mode='wrap')-gf(g,1.5,mode='wrap'))*3.0,.25,1); r=np.clip(.62-(g-g.mean())*.5,.2,1)
for k,v in (('diff',a),('nor',n*.5+.5),('arm',np.stack([ao,r,np.zeros_like(r)],-1))): Image.fromarray((np.clip(v,0,1)*255).astype(np.uint8)).save(f'game/tex/pbr/{name}_{k}.jpg',quality=88)
print(name,'шов %.3f внутри %.3f'%(s0,inner))
