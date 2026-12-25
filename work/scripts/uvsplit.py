"""развёртка света без наложений: складки одного куска (пещера под утёсом, петля трубы) разносятся по отдельным кускам"""
import numpy as np
from collections import deque
def split(me,name,R=3072):
    n=len(me.polygons); me.calc_loop_triangles(); nt=len(me.loop_triangles)
    lp=np.empty(nt*3,'i4'); me.loop_triangles.foreach_get('loops',lp); lp=lp.reshape(-1,3); tp=np.empty(nt,'i4'); me.loop_triangles.foreach_get('polygon_index',tp)
    uv=np.empty(len(me.loops)*2,'f4'); L=me.uv_layers[name]; L.data.foreach_get('uv',uv); uv=uv.reshape(-1,2); lv=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',lv)
    ls=np.empty(n,'i4'); lt=np.empty(n,'i4'); me.polygons.foreach_get('loop_start',ls); me.polygons.foreach_get('loop_total',lt)
    # куски: грани, у которых совпали вершина и её координата на развёртке
    key=np.stack([lv,np.round(uv[:,0]*1e5).astype('i4'),np.round(uv[:,1]*1e5).astype('i4')],1); _,ki=np.unique(key,axis=0,return_inverse=True); ki=ki.reshape(-1)
    par=np.arange(ki.max()+1)
    def find(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for p in range(n):
        r=find(ki[ls[p]])
        for l in range(ls[p]+1,ls[p]+lt[p]):
            q=find(ki[l])
            if q!=r: par[q]=r
    isl=np.array([find(ki[ls[p]]) for p in range(n)]); P=uv*R-.5; tex=[[] for _ in range(n)]
    for t in range(nt):
        p=P[lp[t]]; x0,y0=np.ceil(p.min(0)).astype(int); x1,y1=np.floor(p.max(0)).astype(int)
        if x1<x0 or y1<y0: continue
        d=(p[1,0]-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(p[1,1]-p[0,1])
        if abs(d)<1e-6: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); a=((X-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(Y-p[0,1]))/d; b=((p[1,0]-p[0,0])*(Y-p[0,1])-(X-p[0,0])*(p[1,1]-p[0,1]))/d; k=(a>.03)&(b>.03)&(a+b<.97); tex[tp[t]].extend((Y[k].astype('i8')*100000+X[k]).tolist())
    A=np.concatenate([np.fromiter(set(t),'i8',len(set(t))) for t in tex if t] or [np.empty(0,'i8')]); B=np.concatenate([np.full(len(set(t)),i,'i8') for i,t in enumerate(tex) if t] or [np.empty(0,'i8')])
    _,inv,cnt=np.unique(A+isl[B].astype('i8')*10**10,return_inverse=True,return_counts=True); two=cnt[inv.reshape(-1)]>1; I,c=np.unique(isl[B[two]],return_counts=True); bad={int(i):int(k)//2 for i,k in zip(I,c) if k>5}; off=0; moved=0
    by={}
    for p in range(n):
        if isl[p] in bad: by.setdefault(isl[p],[]).append(p)
    for i,F in by.items():
        nb={}
        for p in F:
            for l in range(ls[p],ls[p]+lt[p]): nb.setdefault(ki[l],[]).append(p)
        rem=set(F); lay=0
        while rem:
            # первым идёт самый большой связный слой: начинаем с крайней грани
            s=next(iter(rem)) if lay else F[0]; occ=set(tex[s]); cur=[s]; rem.discard(s); Q=deque([s])
            while Q:
                p=Q.popleft()
                for l in range(ls[p],ls[p]+lt[p]):
                    for q in nb[ki[l]]:
                        if q in rem and sum(c in occ for c in tex[q])<=max(1,.06*len(tex[q])): rem.discard(q); occ.update(tex[q]); cur.append(q); Q.append(q)
            if lay:
                off+=1; moved+=len(cur)
                for p in cur: uv[ls[p]:ls[p]+lt[p]]+=(2.0*(off%16),2.0*(off//16+1))
            lay+=1
    L.data.foreach_set('uv',uv.reshape(-1)); print(f'развёртка: кусков со складками {len(bad)}, наложенных точек {sum(bad.values())}, вынесено граней {moved} в {off} кусков',flush=True)
