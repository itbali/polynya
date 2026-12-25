"""Нарезка сетки на крупные лоскуты (рост областей по сглаженным нормалям) + развёртка с минимальным растяжением"""
import bpy,heapq,numpy as np,math,time
def unwrap(o,n=44,lim=80,wd=2.2,it=5,margin=.0035):
    t=time.time(); me=o.data; nf=len(me.polygons); X=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',X); X=X.reshape(-1,3); F=np.empty(nf*3,'i4'); me.loops.foreach_get('vertex_index',F); F=F.reshape(-1,3)
    H=np.ptp(X,0).max(); P=X[F]; Nn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ar=np.linalg.norm(Nn,axis=1)/2; C=P.mean(1)
    E=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); fid=np.tile(np.arange(nf),3); k=E[:,0].astype('i8')*len(X)+E[:,1]; od=np.argsort(k,kind='stable'); k=k[od]; f=fid[od]; same=np.where(k[1:]==k[:-1])[0]; A,B=f[same],f[same+1]
    nb=[[] for _ in range(nf)]
    for a,b in zip(A.tolist(),B.tolist()): nb[a].append(b); nb[b].append(a)
    S=Nn.copy()   # сглаженные нормали (взвешены площадью)
    for _ in range(10): T=S.copy(); np.add.at(T,A,S[B]); np.add.at(T,B,S[A]); S=T/np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-12)*ar.mean()
    N=S/np.maximum(np.linalg.norm(S,axis=1,keepdims=True),1e-12)
    # связные куски
    comp=-np.ones(nf,int); c=0
    for i in range(nf):
        if comp[i]<0:
            st=[i]; comp[i]=c
            while st:
                j=st.pop()
                for m in nb[j]:
                    if comp[m]<0: comp[m]=c; st.append(m)
            c+=1
    Q=np.concatenate([C/H*wd,N*.55],1); seeds=[int(np.where(comp==i)[0][np.argmax(ar[comp==i])]) for i in range(c)]; D=np.full(nf,9e9)
    for s in seeds: D=np.minimum(D,np.where(comp==comp[s],((Q-Q[s])**2).sum(1),9e9))
    while len(seeds)<n+c: s=int(np.argmax(D*np.sqrt(ar/ar.mean()).clip(0,2))); seeds.append(s); D=np.minimum(D,((Q-Q[s])**2).sum(1))
    cl=math.cos(math.radians(lim)); px=[(N[s],C[s]) for s in seeds]
    for r in range(it):
        L=-np.ones(nf,int); h=[(0.0,s,i) for i,s in enumerate(seeds)]; heapq.heapify(h); Nl=N.tolist(); Cl=(C/H).tolist()
        pl=[(p[0].tolist(),(p[1]/H).tolist()) for p in px]
        while h:
            c0,j,i=heapq.heappop(h)
            if L[j]>=0: continue
            L[j]=i; pn,pc=pl[i]
            for m in nb[j]:
                if L[m]<0:
                    a=Nl[m]; dt=a[0]*pn[0]+a[1]*pn[1]+a[2]*pn[2]
                    if dt<cl: continue
                    q=Cl[m]; d=math.sqrt((q[0]-pc[0])**2+(q[1]-pc[1])**2+(q[2]-pc[2])**2); heapq.heappush(h,((1-dt)+wd*d,m,i))
        # непокрытое — новые затравки
        left=np.where(L<0)[0]
        while len(left):
            s=int(left[np.argmax(ar[left])]); i=len(seeds); seeds.append(s); px.append((N[s],C[s])); st=[s]; L[s]=i
            while st:
                j=st.pop()
                for m in nb[j]:
                    if L[m]<0 and N[m]@N[s]>cl: L[m]=i; st.append(m)
            left=np.where(L<0)[0]
        if r<it-1:
            ns=[]; npx=[]
            for i in range(len(seeds)):
                w=np.where(L==i)[0]
                if len(w)<3: continue
                nn=(N[w]*ar[w,None]).sum(0); nn/=max(np.linalg.norm(nn),1e-9); cc=(C[w]*ar[w,None]).sum(0)/ar[w].sum(); ns.append(int(w[np.argmin(((C[w]-cc)**2).sum(1)/H/H*wd*wd+(1-N[w]@nn))])); npx.append((nn,cc))
            for i in range(c):   # каждый связный кусок не теряем
                if not any(comp[s]==i for s in ns): s=int(np.where(comp==i)[0][0]); ns.append(s); npx.append((N[s],C[s]))
            seeds,px=ns,npx
    # мелочь — к соседям
    for _ in range(6):
        cnt=np.bincount(L,minlength=len(seeds)); small=[i for i in np.where((cnt>0)&(cnt<max(12,nf//1200)))[0]]; done=0
        for i in small:
            w=np.where(L==i)[0]; v={}
            for j in w:
                for m in nb[j]:
                    if L[m]!=i: v[L[m]]=v.get(L[m],0)+1
            if v: L[w]=max(v,key=v.get); done+=1
        if not done: break
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; ev=np.empty(len(me.edges)*2,'i4'); me.edges.foreach_get('vertices',ev); ev=np.sort(ev.reshape(-1,2),1); ke=ev[:,0].astype('i8')*len(X)+ev[:,1]; ks=k[same]
    def seams(): cut=np.unique(ks[L[A]!=L[B]]); me.edges.foreach_set('use_seam',np.isin(ke,cut))
    seams()
    if not me.uv_layers: me.uv_layers.new(name='UVMap')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='MINIMUM_STRETCH',fill_holes=True,correct_aspect=True,margin=0.0,iterations=14)
    L=fix(o,L,X,F,ar,seams,nb)
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin_method='FRACTION',margin=margin,rotate=True,shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    u=np.empty(nf*6); me.uv_layers.active.data.foreach_get('uv',u); u=u.reshape(-1,3,2); a=(u[:,1,0]-u[:,0,0])*(u[:,2,1]-u[:,0,1])-(u[:,1,1]-u[:,0,1])*(u[:,2,0]-u[:,0,0]); print('charts',len(np.unique(L)),'перевёрнуто %.4f'%((a<0).mean()),'заполнено %.3f'%(np.abs(a).sum()/2),'диапазон',u.min().round(3),u.max().round(3),round(time.time()-t,1),flush=True)

def fix(o,L,X,F,ar,seams,nb):
    """лоскуты, где растяжение не сошлось, режем пополам и разворачиваем заново"""
    me=o.data; nf=len(F); P=X[F]; C=P.mean(1)
    def uv():
        bpy.ops.object.mode_set(mode='OBJECT'); u=np.empty(nf*6); me.uv_layers.active.data.foreach_get('uv',u); return u.reshape(-1,3,2)
    e=np.stack([np.linalg.norm(P[:,(i+1)%3]-P[:,i],axis=1) for i in range(3)],1)
    def stretch(u):
        r={}; d=np.stack([np.linalg.norm(u[:,(i+1)%3]-u[:,i],axis=1) for i in range(3)],1); q=d/np.maximum(e,1e-6); a=(u[:,1,0]-u[:,0,0])*(u[:,2,1]-u[:,0,1])-(u[:,1,1]-u[:,0,1])*(u[:,2,0]-u[:,0,0])
        for i in np.unique(L): w=L==i; z=q[w]; m=np.average(z.mean(1),weights=ar[w])+1e-9; z=np.clip(z/m,.02,50); r[i]=np.average((np.maximum(z,1/z)**2).mean(1),weights=ar[w])+20*(ar[w][a[w]<0].sum()/ar[w].sum())
        return r
    def comps(w):
        S=set(w.tolist()); out=[]
        while S:
            j=S.pop(); st=[j]; c=[j]
            while st:
                for m in nb[st.pop()]:
                    if m in S: S.remove(m); st.append(m); c.append(m)
            out.append(np.array(c))
        return out
    for r in range(5):
        s=stretch(uv()); bad=[i for i,v in s.items() if v>2.6 and (L==i).sum()>10]; print('  плохих',len(bad),[round(float(s[i]),1) for i in bad][:10],flush=True)
        if not bad or r==4: break
        sel=np.isin(L,bad); nx=L.max()+1
        for i in bad:
            w=np.where(L==i)[0]; c=C[w]-np.average(C[w],axis=0,weights=ar[w]); _,_,vt=np.linalg.svd(c*np.sqrt(ar[w,None]),full_matrices=False); hf=(c@vt[0])>0
            for part in (w[hf],w[~hf]):
                for q in comps(part) if len(part) else []: L[q]=nx; nx+=1
        seams(); me.polygons.foreach_set('select',sel); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.object.mode_set(mode='OBJECT'); me.polygons.foreach_set('select',sel); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.unwrap(method='MINIMUM_STRETCH',fill_holes=True,correct_aspect=True,margin=0.0,iterations=20)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); return L
