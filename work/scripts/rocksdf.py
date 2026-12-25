"""Скалы одной цельной поверхностью: поле «сколько воздуха вокруг» на сетке → сетка четырёхугольников (surface nets).
Дыр и вывернутых граней не бывает по построению: нормали всегда смотрят туда, где воздух."""
import numpy as np
_p=np.random.RandomState(7).permutation(256); PERM=np.concatenate([_p,_p,_p]).astype(np.int32); GR=np.array([[1,1,0],[-1,1,0],[1,-1,0],[-1,-1,0],[1,0,1],[-1,0,1],[1,0,-1],[-1,0,-1],[0,1,1],[0,-1,1],[0,1,-1],[0,-1,-1],[1,1,0],[-1,1,0],[0,-1,1],[0,-1,-1]],np.float32)
def perlin(x,y,z):
    xi,yi,zi=[np.floor(a).astype(np.int32) for a in (x,y,z)]; xf,yf,zf=x-xi,y-yi,z-zi; xi&=255; yi&=255; zi&=255; f=lambda t:t*t*t*(t*(t*6-15)+10); u,v,w=f(xf),f(yf),f(zf); r=0
    for i in (0,1):
        for j in (0,1):
            for k in (0,1):
                g=GR[PERM[PERM[PERM[xi+i]+yi+j]+zi+k]&15]; d=g[...,0]*(xf-i)+g[...,1]*(yf-j)+g[...,2]*(zf-k); r=r+d*(u if i else 1-u)*(v if j else 1-v)*(w if k else 1-w)
    return r.astype(np.float32)
def fbm(x,y,z,o=4,h=.55,l=2.1):
    a,s=1.0,0
    for i in range(o): s=s+perlin(x,y,z+i*17.3)*a; a*=h; x=x*l; y=y*l; z=z*l
    return s
def ssn(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def smax(a,b,k): h=np.clip(.5+.5*(a-b)/k,0,1); return b*(1-h)+a*h+k*h*(1-h)
def tubes(X,Y,Zz,paths,squash=1.0):
    """запас воздуха внутри цепочек капсул [(x,y,z,r),…]"""
    o=np.full(X.shape,-1e3,np.float32)
    for P in paths:
        for (a,b) in zip(P[:-1],P[1:]):
            ax,ay,az,ar=a; bx,by,bz,br=b; dx,dy,dz=bx-ax,by-ay,bz-az; L=dx*dx+dy*dy+dz*dz+1e-9; t=np.clip(((X-ax)*dx+(Y-ay)*dy+(Zz-az)*dz)/L,0,1); d=np.sqrt((X-ax-dx*t)**2+(Y-ay-dy*t)**2+((Zz-az-dz*t)*squash)**2); o=np.maximum(o,ar+(br-ar)*t-d)
    return o
def nets(o,org,st):
    """o>0 — воздух. Возвращает вершины и четырёхугольники, нормалью в воздух"""
    s=o>0; nx,ny,nz=o.shape; c=[s[i:nx-1+i,j:ny-1+j,k:nz-1+k] for i in (0,1) for j in (0,1) for k in (0,1)]; n=sum(a.astype(np.int8) for a in c); act=(n>0)&(n<8); idx=np.full(act.shape,-1,np.int64); I=np.argwhere(act); idx[act]=np.arange(len(I)); acc=np.zeros((len(I),3)); cnt=np.zeros(len(I))
    for ax in range(3):
        for a in (0,1):
            for b in (0,1):
                e=[0,0,0]; oth=[q for q in range(3) if q!=ax]; e[oth[0]]=a; e[oth[1]]=b; p0=I+e; p1=p0.copy(); p1[:,ax]+=1; v0=o[p0[:,0],p0[:,1],p0[:,2]]; v1=o[p1[:,0],p1[:,1],p1[:,2]]; m=(v0>0)!=(v1>0); t=np.where(m,v0/np.where(m,v0-v1,1),0); q=np.array(e,float)[None].repeat(len(I),0); q[:,ax]=t; acc[m]+=q[m]; cnt[m]+=1
    V=(I+acc/cnt[:,None])*st+org; F=[]
    for ax in range(3):
        b,c_=(ax+1)%3,(ax+2)%3; sl0=[slice(None)]*3; sl1=[slice(None)]*3; sl0[ax]=slice(0,-1); sl1[ax]=slice(1,None); d=s[tuple(sl0)]!=s[tuple(sl1)]; E=np.argwhere(d); E=E[(E[:,b]>0)&(E[:,c_]>0)&(E[:,b]<o.shape[b]-1)&(E[:,c_]<o.shape[c_]-1)]
        def cell(i,j): q=E.copy(); q[:,b]-=i; q[:,c_]-=j; return idx[q[:,0],q[:,1],q[:,2]]
        q=np.stack([cell(1,1),cell(0,1),cell(0,0),cell(1,0)],1); up=o[tuple(E.T)]>0 # воздух со стороны меньшей координаты — нормаль вниз по оси
        q[up]=q[up][:,::-1]; F.append(q)
    return V,np.concatenate(F)
def probe(o,org,st,p):
    """значение поля в точке (трилинейно)"""
    q=(np.array(p,float)-org)/st; i=np.clip(np.floor(q).astype(int),0,np.array(o.shape)-2); f=q-i; r=0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1): r+=o[i[0]+a,i[1]+b,i[2]+c]*(f[0] if a else 1-f[0])*(f[1] if b else 1-f[1])*(f[2] if c else 1-f[2])
    return r
