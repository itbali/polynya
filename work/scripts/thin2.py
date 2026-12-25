"""план пещер: o — воздух хода, . — воздух снаружи (на любой высоте 0.5…5), # — камень, заглавная точка * — и то и другое. Заодно вершины наружных склонов в темноте"""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, abyss as A
from rocksdf import probe
from mathutils import Vector
class B: v=[];f=[];m=[];sm=[];uv=[]
class Z: b=B
A.rocks(Z); o,org,st=A.ROCK['o'],A.ROCK['org'],A.ROCK['st']
def T(p):
    b=-9
    for P in A.CAVES.values():
        for (a,c) in zip(P[:-1],P[1:]):
            a=Vector((a[0],a[1],a[2]+A.H(a[0],a[1]),a[3])); c=Vector((c[0],c[1],c[2]+A.H(c[0],c[1]),c[3])); d=(c-a).xyz; t=min(1,max(0,(p-a.xyz).dot(d)/d.dot(d))); b=max(b,a[3]+(c[3]-a[3])*t-(p-a.xyz-d*t).length)
    return b
if '--map' in sys.argv:
    for n,(x0,y0,x1,y1) in dict(w=(-21,-29,-4,-2),e=(5,-28,23,-11),l=(-49,1,-31,17),g=(30,3,49,22),n=(-30,42,-15,60),m=(15,42,30,60)).items():
        print('ХОД',n,'x от',x0,'шаг .5'); 
        for y in range(int(y0*1),int(y1)+1):
            r=''
            for i in range(int((x1-x0)*2)+1):
                x=x0+i*.5; s=set()
                for z in (.6,1.4,2.2,3.0,3.8,4.6):
                    p=Vector((x,y,z))
                    if probe(o,org,st,p)>0: s.add('o' if T(p)>-.9 else '.')
                r+='#' if not s else ('*' if len(s)>1 else s.pop())
            print('|%4d '%y+r,flush=True)
D=json.load(open('game/level/Z9.json'))['dark']
def dark(w):
    k=0
    for d in D:
        c,h,s,cy=d['c'],d['h'],d['s'],d['cy']; dx,dy,dz=w[0]-c[0],w[1]-c[1],w[2]-c[2]; hy=h[1]-abs(dy)
        if hy<=0: continue
        sy=max(0,1-cy*cy)**.5; q=(dx*cy-dz*sy,dx*sy+dz*cy); e=1
        for v,q2 in zip((h[0]+q[0],h[0]-q[0],h[2]+q[1],h[2]-q[1]),s): t=min(1,max(0,v/q2)); e*=t*t*(3-2*t)
        k=max(k,e*d['k'])
    return k
V=B.v; F=B.f; used=set(i for f in F for i in f); bad={}; ok={}
for i in used:
    v=V[i]
    if v[2]>7: continue
    p=Vector((v[0]+400,v[1],v[2])); k=dark((v[0],v[2],-v[1])); t=T(p); g=min(A.CAVES,key=lambda n:min((Vector(q[:2])-p.xy).length for q in A.CAVES[n]))
    if t<-1.4 and k>.08: bad.setdefault(g,[]).append(p)
    if t>-1.2 and k<.9: ok.setdefault(g,[]).append(p)
for g in A.CAVES: L=bad.get(g,[]); print('ЧЁРНЫЕ СНАРУЖИ',g,len(L),[tuple(round(c,1) for c in p) for p in L[::max(1,len(L)//7)]]); L=ok.get(g,[]); print('  светлые внутри',len(L),[tuple(round(c,1) for c in p) for p in L[::max(1,len(L)//9)]],flush=True)
