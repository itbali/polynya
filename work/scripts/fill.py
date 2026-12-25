# fill.py [виды…] — чистка карт после запекания: битые нормали, чёрные крапины и чёрный фон, который протекал на швы
import sys,glob,os,numpy as np
from PIL import Image
D=os.path.join(os.path.dirname(__file__),"../../game/models/tex/")
def ld(p,s=None):
    i=Image.open(p).convert("RGB"); i=i.resize((s,s),Image.LANCZOS) if s and i.width!=s else i; return np.asarray(i).astype(np.float32)
def pp(a,w): # пустое заполняется цветом ближайших соседей: пирамида вниз и обратно
    L=[(a*w[...,None],w)]
    while L[-1][1].shape[0]>1:
        c,v=L[-1]; h=v.shape[0]//2; c=c.reshape(h,2,h,2,3).sum((1,3)); v=v.reshape(h,2,h,2).sum((1,3)); m=np.maximum(v,1e-6); k=np.minimum(v,1.0); L.append((c/m[...,None]*k[...,None],k))
    r=L[-1][0]
    for c,v in L[-2::-1]:
        u=np.repeat(np.repeat(r,2,0),2,1)
        if u.shape[0]>4: u=(u+np.roll(u,1,0)+np.roll(u,-1,0)+np.roll(u,1,1)+np.roll(u,-1,1))/5
        r=c+u*(1-np.minimum(v,1.0))[...,None]
    return r
def box(a,r):
    for x in (0,1):
        s=np.zeros_like(a)
        for i in range(-r,r+1): s+=np.roll(a,i,x)
        a=s/(2*r+1)
    return a
def grow(b,n):
    for _ in range(n): b=b|np.roll(b,1,0)|np.roll(b,-1,0)|np.roll(b,1,1)|np.roll(b,-1,1)
    return b
def sv(a,p,q): Image.fromarray(np.clip(a+0.5,0,255).astype(np.uint8)).save(p,quality=q,subsampling=0 if "nor" in p else 2)
re_='--raw' in sys.argv; sys.argv=[q for q in sys.argv if q!='--raw']
ks=sys.argv[1:] or sorted(os.path.basename(p)[3:-8] for p in glob.glob(D+"en_*_nor.jpg"))
RAW=os.path.join(os.path.dirname(__file__),'../raw_tex/'); os.makedirs(RAW,exist_ok=True)
import shutil
for k in ks:
    for m in ('diff','nor','arm'): shutil.copy(RAW+f'en_{k}_{m}.jpg',D) if re_ else shutil.copy(D+f'en_{k}_{m}.jpg',RAW) if os.path.exists(D+f'en_{k}_{m}.jpg') else None # чистить дважды нельзя: исходник лежит здесь
    n=ld(D+f"en_{k}_nor.jpg"); S=n.shape[0]; v=n/127.5-1; ln=np.sqrt((v*v).sum(2)); nz=v[...,2]/np.maximum(ln,1e-3)
    bad=grow((nz<0.42)|(ln<0.55),1); soft=box(bad.astype(np.float32),2)>0.30; bad=grow(soft,3); o=[f"{k}: нормали {bad.mean()*100:.2f}%"]
    if bad.any():
        r=pp(n,(~bad).astype(np.float32))/127.5-1; r/=np.maximum(np.sqrt((r*r).sum(2,keepdims=True)),1e-3); f=np.clip(box(bad.astype(np.float32),2),0,1); f=np.where(bad,1.0,f)[...,None]; sv(n*(1-f)+(r*127.5+127.5)*f,D+f"en_{k}_nor.jpg",92)
    pd,pa=D+f"en_{k}_diff.jpg",D+f"en_{k}_arm.jpg"
    if os.path.exists(pd) and os.path.exists(pa):
        a=ld(pa); m=a.max(2)>44
        if m.mean()<0.97:
            core=~grow(~m,1); sv(np.where(m[...,None],a,pp(a,core.astype(np.float32))),pa,90)
        d=ld(pd); T=d.shape[0]; M=np.asarray(Image.fromarray((m*255).astype(np.uint8)).resize((T,T),Image.BILINEAR))>127; x=d.max(2); out=~M
        inv=out.copy(); lim=x<12 # честный чёрный (зрачки, щели) остаётся: убирается только то, что тянется от края развёртки
        for _ in range(14): inv=inv|(grow(inv,1)&lim)
        x0=box(x*~inv,6)/np.maximum(box((~inv).astype(np.float32),6),.05); dim=(x<x0*0.62)&(x<90) # кайма: точки заметно темнее соседей внутри острова
        for _ in range(4): inv=inv|(grow(inv,1)&dim)
        inv=grow(inv,1); r=pp(d,(~inv).astype(np.float32)); sv(np.where(inv[...,None],r,d),pd,92); o.append(f"пустого {inv.mean()*100:.0f}%")
    print(" ".join(o),flush=True)
