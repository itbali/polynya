"""python remesh.py <вид> [сетка] [сигма] — воксели TRELLIS.2 (1024³, PBR) → сетка только из видимых снаружи поверхностей с цветом по вершинам: hi/<вид>.npz (v,f,c,mr). z вверх, как в GLB."""
import sys,os,time,json,numpy as np
from scipy import ndimage as nd, sparse as sp
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
k=sys.argv[1]; N=int(sys.argv[2]) if len(sys.argv)>2 else 512; sg=float(sys.argv[3]) if len(sys.argv)>3 else .85; t0=time.time(); D=os.path.dirname(os.path.abspath(__file__)); log=lambda *a:print(*a,round(time.time()-t0,1),flush=True)
c=np.load(f'{D}/dec/{k}_shape.npz')['coordinates'][:,1:4].astype(np.int32); a=np.load(f'{D}/dec/{k}_tex.npz')['attributes']; RS=int(json.loads(str(np.load(f"{D}/dec/{k}_tex.npz")["metadata_json"]))["decode_resolution"]); N=min(N,RS); q=RS//N
P=c+0.5; g=c//q; pd=26 if k.endswith('_h') else 6; mn=g.min(0)-pd; g=g-mn; sh=g.max(0)+pd+1; occ=np.zeros(sh,bool); occ[tuple(g.T)]=True
if os.environ.get('CAP'): # голова без дна: закрыть срез выпуклой крышкой, иначе кожа выйдет двойной
    from skimage.morphology import convex_hull_image
    z0=np.argwhere(occ.any((0,1)))[0,0]; occ[:,:,z0:z0+3]=convex_hull_image(occ[:,:,z0:z0+6].any(2))[:,:,None]
d=nd.distance_transform_edt(~occ); r=3; cl=nd.binary_fill_holes(d<=r); inn=cl&(d>r); inn=(nd.distance_transform_edt(~inn)<=r)|occ if inn.any() else occ; solid=inn|nd.binary_fill_holes(nd.binary_closing(occ,iterations=1)); log(k,'сетка',tuple(int(x) for x in sh),'оболочка',int(occ.sum()),'сплошных',int(solid.sum()))
head=k.endswith('_h')
if head: # голова: выбоины и ходы внутрь закрыть, борозды глубже трёх вокселей обрезать
    cr=int(os.environ.get('CR','7')); big=nd.distance_transform_edt(~solid)<=cr; full=nd.binary_fill_holes(nd.distance_transform_edt(big)>cr)|solid; solid|=nd.distance_transform_edt(full)>2.5; solid=nd.binary_fill_holes(nd.distance_transform_edt(nd.distance_transform_edt(~solid)<=2.6)>2.6)|solid
    if os.environ.get('CAP'): # внутри — там, откуда почти в любую сторону упираешься в оболочку (14 лучей)
        n_=np.zeros(solid.shape,'u1')
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                for dz in (-1,0,1):
                    if abs(dx)+abs(dy)+abs(dz) not in (1,3): continue
                    ax=0 if dx else 1 if dy else 2; st=(dx,dy,dz)[ax]; H=np.moveaxis(solid,ax,0); O_=np.zeros_like(H); cur=np.zeros(H.shape[1:],bool); sh2=[(dx,dy,dz)[i] for i in range(3) if i!=ax]
                    for i in (range(H.shape[0]) if st>0 else range(H.shape[0]-1,-1,-1)):
                        if any(sh2):
                            cur=np.roll(cur,sh2,(0,1)); cur[0 if sh2[0]>0 else -1]=False; cur[:,0 if sh2[1]>0 else -1]=False
                        cur=cur|H[i]; O_[i]=cur
                    n_+=np.moveaxis(O_,0,ax)
        ins=nd.gaussian_filter((n_>=int(os.environ.get('HIT','13'))).astype('f4'),2.0)>.55; solid|=ins; log('внутри',int(ins.sum())); solid=nd.binary_fill_holes(solid)
    solid=(nd.distance_transform_edt(~(nd.distance_transform_edt(solid)>OP))<=OP) if (OP:=float(os.environ.get('OP','0'))) else solid; lb,_=nd.label(solid); solid=lb==np.bincount(lb.ravel())[1:].argmax()+1; lb,_=nd.label(~solid); solid=lb!=lb[0,0,0]; del lb,big,full; log('голова: сплошных',int(solid.sum()))
v=nd.gaussian_filter(solid.astype('f4'),sg); V,F,_,_=marching_cubes(v,.42); del v,d,cl,inn
if np.einsum('ij,ij->i',V[F[:,0]],np.cross(V[F[:,1]],V[F[:,2]])).sum()<0: F=F[:,::-1]
fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); Nn=np.zeros_like(V); 
for i in range(3): np.add.at(Nn,F[:,i],fn)
Nn/=np.linalg.norm(Nn,axis=1,keepdims=True)+1e-9; log('вершин',len(V),'граней',len(F))
# видимость снаружи
n=220; i=np.arange(n)+.5; ph=np.arccos(1-2*i/n); th=np.pi*(1+5**.5)*i; dirs=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1); vis=np.zeros(len(V),bool); C=V-V.mean(0); C=C.astype('f4'); R=np.linalg.norm(C,axis=1).max()+2
for dr in dirs:
    u=np.cross(dr,[0,0,1] if abs(dr[2])<.9 else [1,0,0]); u/=np.linalg.norm(u); w=np.cross(dr,u); px=((C@u.astype('f4')+R)/1.25).astype(np.int32); py=((C@w.astype('f4')+R)/1.25).astype(np.int32); W=int(2*R/1.25)+2; id=px*W+py; z=C@dr.astype('f4'); b=np.full(W*W,-1e9,'f4'); np.maximum.at(b,id,z)
    m=b.reshape(W,W); m=nd.grey_closing(m,3) if False else m; vis|=(z>m.ravel()[id]-3.0)&(Nn@dr>.1)
vis|=head; log('видимых',round(float(vis.mean()),3)); E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); A=sp.coo_matrix((np.ones(len(E),'f4'),(E[:,0],E[:,1])),shape=(len(V),)*2).tocsr(); A=A+A.T
vs=vis.astype('f4')
for _ in range(6): vs=np.maximum(vs,(A@vs>0).astype('f4'))
for _ in range(4): vs=1-np.maximum(1-vs,(A@(1-vs)>0).astype('f4'))
keep=vs>.5; F=F[keep[F].all(1)]
# острова
nc,lb=sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(F)*2,'i1'),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),shape=(len(V),)*2),directed=False); cnt=np.bincount(lb,minlength=nc); F=F[cnt[lb[F[:,0]]]>900]
u,iv=np.unique(F,return_inverse=True); V=V[u]; F=iv.reshape(-1,3)
# сгладить ступеньки (Таубин)
E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); A=sp.coo_matrix((np.ones(len(E),'f4'),(E[:,0],E[:,1])),shape=(len(V),)*2).tocsr(); A=((A+A.T)>0).astype('f4'); dg=np.asarray(A.sum(1)).ravel()
X=V.copy()
for _ in range(3):
    for l in(.5,-.53): X=X+l*((A@X)/dg[:,None]-X)
V=X; V=(V+mn+.5)*q; T=cKDTree(P); d,i=T.query(V,k=4,workers=6); w=1/(d+.5)**2; w/=w.sum(1,keepdims=True); A=(a[i]*w[...,None]).sum(1)
os.makedirs(D+'/hi',exist_ok=True); np.savez(f'{D}/hi/{k}.npz',v=(V/RS).astype('f4'),f=F.astype('i4'),c=np.clip(A[:,:3],0,1).astype('f4'),mr=np.clip(A[:,3:5],0,1).astype('f4')); log('итог: вершин',len(V),'граней',len(F),'островов',int((cnt>900).sum()))
