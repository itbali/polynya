"""проломы: воздух рядом с ходом, но вне хода и вдали от его входов. blender -b --python work/scripts/thin.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, abyss as A
from kit import Zone
class B: v=[];f=[];m=[];sm=[];uv=[]
class Z: b=B
A.rocks(Z); o,org,st=A.ROCK['o'],A.ROCK['org'],A.ROCK['st']; I=np.indices(o.shape).reshape(3,-1).T*st+org
MOUTH=dict(w=(0,-1),e=(0,),l=(0,),g=(0,-1),n=(0,),m=(0,))
for k,P in A.CAVES.items():
    T=np.full(len(I),-99.0)
    for a,b in zip(P[:-1],P[1:]):
        a=np.array((a[0],a[1],a[2]+A.H(a[0],a[1]),a[3])); b=np.array((b[0],b[1],b[2]+A.H(b[0],b[1]),b[3])); d=(b-a)[:3]; t=np.clip(((I-a[:3])@d)/(d@d),0,1); T=np.maximum(T,a[3]+(b[3]-a[3])*t-np.linalg.norm(I-a[:3]-d*t[:,None],axis=1))
    far=np.ones(len(I),bool)
    for m in MOUTH[k]: far&=np.hypot(I[:,0]-P[m][0],I[:,1]-P[m][1])>P[m][3]+3.2
    q=(o.reshape(-1)>0.05)&(T<-1.0)&(T>-1.9)&far&(I[:,2]>.2); L=I[q]
    print('ХОД',k,'проломов',len(L),[tuple(round(float(c),1) for c in p) for p in L[::max(1,len(L)//6)]],flush=True)
