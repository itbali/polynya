"""Захват: кладёт кисть на рукоять и смыкает пальцы до касания модели. Результат — данные (деформация кисти + повороты суставов), сетка в оружие не вшивается."""
import bpy,math,json,sys
from mathutils import Vector as V,Matrix,Quaternion as Q
from mathutils.bvhtree import BVHTree
ROOT=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+''; F=['thumb','index','middle','ring','pinky']; MX=Matrix.Diagonal((-1,1,1,1)); RAD={'thumb':.0112,'index':.0098,'middle':.0100,'ring':.0096,'pinky':.0088}
C=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1))) # Blender -> Godot
GR={}; AR={}
def arm():
    """подгрузить скелет и перчатку (после каждого reset заново)"""
    if 'arm' in bpy.data.objects and AR.get('o') and AR['o'].name in bpy.data.objects: return
    with bpy.data.libraries.load(ROOT+'/work/hands/arm.blend') as (a,b): b.objects=['arm','glove','sleeve']
    for o in b.objects: bpy.data.collections.get('hands') or bpy.data.collections.new('hands'); bpy.data.collections['hands'].objects.link(o)
    if 'hands' not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(bpy.data.collections['hands'])
    AR['o']=b.objects[0]; AR['g']=b.objects[1]; AR['s']=b.objects[2]; A=AR['o'].data
    AR['B']={f+str(i):A.bones[f+str(i)].matrix_local.to_3x3() for f in F for i in(1,2,3)}; AR['J']={f:[A.bones[f+str(i)].head_local.copy() for i in(1,2,3)]+[A.bones[f+'3'].tail_local.copy()] for f in F}
    g=AR['g']; me=g.data; AR['bv']=BVHTree.FromPolygons([v.co.copy() for v in me.vertices],[p.vertices[:] for p in me.polygons]); bpy.context.view_layer.update()
def rots(f,q): # q: (сгиб1,сгиб2,сгиб3,разведение,поворот) в градусах -> повороты в координатах покоя
    r=[]
    for i in range(3):
        k=Q((1,0,0),math.radians(-q[i]))
        if i==0 and len(q)>3: k=Q((0,0,1),math.radians(q[3]))@Q((0,1,0),math.radians(q[4] if len(q)>4 else 0))@k
        B=AR['B'][f+str(i+1)]; r.append(B@k.to_matrix()@B.transposed())
    return r
def fk(D,f,q):
    J=AR['J'][f]; T=D.copy(); o=[]
    for i,R in enumerate(rots(f,q)): T=T@Matrix.Translation(J[i])@R.to_4x4()@Matrix.Translation(-J[i]); o.append(T)
    return o
def axis_pts(f,Ts):
    J=AR['J'][f]; o=[]
    for i in range(3):
        n=5; a,b=J[i],J[i+1]
        for k in range(n):
            t=(k+.5)/n
            if i==0 and f!='thumb' and t<.35: continue
            if i==0 and f=='thumb' and t<.55: continue
            p=a.lerp(b,t if i<2 else t*.86); o.append((i,Ts[i]@p))
    return o
def gap(bv,p): # расстояние со знаком до модели
    l,n,_,d=bv.find_nearest(p)
    if l is None: return 9
    return -d if (p-l).dot(n)<0 and d<.03 else d
def close(bv,D,f,q0,sp,lim,squeeze=.0012,step=3):
    q=list(q0); act=[1,1,1]; r=RAD[f]
    base={}
    for i,p in axis_pts(f,fk(D,f,q)): base[i]=min(base.get(i,9),gap(bv,p)-r)
    for _ in range(60):
        if not any(act): break
        t=list(q)
        for i in range(3):
            if act[i]:
                t[i]=min(lim[i],q[i]+step*sp[i])
                if t[i]>=lim[i]: act[i]=0
        g={}
        for i,p in axis_pts(f,fk(D,f,t)): g[i]=min(g.get(i,9),gap(bv,p)-r)
        hit=[i for i in g if g[i]<-squeeze and g[i]<base.get(i,0)-.0004]
        if hit:
            for j in range(max(hit)+1): act[j]=0
            # сустав дальше по пальцу продолжает сгибаться
            for j in range(max(hit)+1,3): q[j]=t[j]
            continue
        q=t; base={i:min(0,max(base[i],g[i])) if g[i]<0 else 9 for i in g} if False else base
    return q
import numpy as np
def rotv(ax,deg): # повороты вокруг оси 0/1/2, градусы (N,) -> (N,3,3)
    t=np.radians(deg); c,s_=np.cos(t),np.sin(t); R=np.zeros((len(t),3,3)); i,j=[(1,2),(2,0),(0,1)][ax]; R[:,ax,ax]=1; R[:,i,i]=c; R[:,j,j]=c; R[:,i,j]=-s_; R[:,j,i]=s_; return R
def fkv(D,f,q): # q (N,5) -> список (R (N,3,3), t (N,3)) трёх звеньев
    J=[np.array(p) for p in AR['J'][f]]; R=np.tile(np.array(D.to_3x3()),(len(q),1,1)); t=np.tile(np.array(D.to_translation()),(len(q),1)); o=[]
    for i in range(3):
        k=rotv(0,-q[:,i])
        if i==0: k=rotv(2,q[:,3])@rotv(1,q[:,4])@k
        B=np.array(AR['B'][f+str(i+1)]); L=B@k@B.T; t=t+np.einsum('nij,nj->ni',R,J[i]-np.einsum('nij,j->ni',L,J[i])); R=R@L; o.append((R,t))
    return o
def solve(bv,D,f,grid,pad,target,kp,rk,oth=(),reg=None):
    q=np.stack([g.ravel() for g in np.meshgrid(*grid,indexing='ij')],1).astype(float); best=(9,None)
    for lv in range(3):
        T=fkv(D,f,q); R,t=T[2]; e=np.linalg.norm(np.einsum('nij,j->ni',R,np.array(pad))+t-np.array(target),axis=1)
        if reg: e=e+reg(q)
        J=[np.array(p) for p in AR['J'][f]]; P=[]
        for i in range(3):
            for k in range(4):
                u=(k+.5)/4
                if i==0 and u<(.35 if f!='thumb' else .55): continue
                p=J[i]+(J[i+1]-J[i])*(u if i<2 else u*.86); P.append(np.einsum('nij,j->ni',T[i][0],p)+T[i][1])
        P=np.stack(P,1); r=RAD[f]
        for c,ro in oth: e=e+1.2*np.maximum(0,(r+ro)*.92-np.linalg.norm(P-np.array(c),axis=2)).sum(1)
        n=0
        for i in np.argsort(e):
            if e[i]>=best[0] or n>900: break
            n+=1; x=e[i]
            for p in P[i]:
                x+=kp*max(0,r*rk-gap(bv,V(p)))
                if x>=best[0]: break
            if x<best[0]: best=(x,q[i].copy())
        if lv<2: d=(3,1.5)[lv]; q=np.stack([g.ravel() for g in np.meshgrid(*[[best[1][k]-d,best[1][k],best[1][k]+d] if k<4 else [best[1][k]] for k in range(5)],indexing='ij')],1)
    return best
def reach(bv,D,f,target):
    """указательный на спусковой крючок: подушечка в точке target"""
    J=AR['J'][f]; B=AR['B'][f+'3']; pad=J[3]-(J[3]-J[2]).normalized()*.007-B.col[2]*.0075
    b=solve(bv,D,f,(range(-14,76,6),range(0,96,8),range(0,56,8),range(-18,15,6),[0]),pad,target,3,.92,reg=lambda q:.00006*np.abs(q[:,2]-q[:,1]*.5)); print('   спуск: промах мм',round(b[0]*1000,1),b[1]); return [float(x) for x in b[1]]
ADD={'index':-9,'middle':-4,'ring':1,'pinky':9}
def thumb_to(bv,D,target,oth,tw=(0,)):
    """большой палец: подушечка к точке target, без захода в модель и в остальные пальцы"""
    J=AR['J']['thumb']; B=AR['B']['thumb3']; pad=J[3]-(J[3]-J[2]).normalized()*.009-B.col[2]*.0088
    b=solve(bv,D,'thumb',(range(-24,49,8),range(-8,57,8),range(-10,47,8),range(-40,41,8),list(tw)),pad,target,2.5,.94,oth,reg=lambda q:.00004*(np.abs(q[:,3])+np.abs(q[:,1]-22)*.6+np.abs(q[:,2]-20)*.6)); print('   большой палец: промах мм',round(b[0]*1000,1),b[1]); return [float(x) for x in b[1]]
def obst(mir):
    vs=[]; fs=[]; dg=bpy.context.evaluated_depsgraph_get()
    for o in bpy.context.scene.objects:
        if o.type!='MESH' or o.name.split('.')[0] in('glove','sleeve','skin') or o.get('nohit'): continue
        M=(MX if mir else Matrix())@o.matrix_world; n=len(vs); vs+=[M@v.co for v in o.data.vertices]; fs+=[tuple(n+i for i in (p.vertices[:] if not mir else p.vertices[::-1])) for p in o.data.polygons]
    return BVHTree.FromPolygons(vs,fs)
def hand(w,g,up=V((0,0,1)),right=True,fwd=V((0,1,0)),rad=.021,elbow=None,trig=None,node='body',tilt=None,thumb=None,zc=-.083,xc=0.,lift=0.,roll=0.,curl=None,sq=.0012,temp=True,fix=None,tt=None,ttw=(-30,0,30),open_=(-10,2,2),mf=None,ms=.026):
    """w — оружие; g — центр рукояти; up — её ось (в сторону большого пальца); fwd — куда смотрят костяшки; rad — радиус; trig — точка спуска"""
    bpy.context.view_layer.update(); arm(); m=lambda p: p if right else V((-p.x,p.y,p.z)); bv=obst(not right); g=m(V(g)); up=m(V(up)).normalized(); fwd=m(V(fwd)); fwd=(fwd-up*fwd.dot(up)).normalized(); side=fwd.cross(up).normalized(); e=m(V(elbow))
    hit=AR['bv'].ray_cast(V((xc,.09,zc)),V((0,-1,0))); yp=hit[0].y; cr=V((xc,yp,zc)); R=Matrix((up,-side,-fwd)).transposed()
    d=e-g; d=(d-side*d.dot(side)).normalized(); al=math.degrees(math.atan2((-fwd).cross(d).dot(side),(-fwd).dot(d))); tl=al*.55 if tilt is None else tilt; tl=max(-34,min(34,tl))
    D=Matrix.Translation(g+side*(rad-sq)+up*lift)@(Matrix.Rotation(math.radians(roll),3,up)@Matrix.Rotation(math.radians(tl),3,side)@R).to_4x4()@Matrix.Translation(-cr)
    if mf is not None: # посадка от костяшек: mf — вперёд от центра рукояти, ms — вбок
        D=Matrix.Translation(g+side*ms+fwd*mf+up*lift)@(Matrix.Rotation(math.radians(roll),3,up)@Matrix.Rotation(math.radians(tl),3,side)@R).to_4x4()@Matrix.Translation(-V((xc,0,-.0965)))
    q={}
    for f in F[1:]:
        if fix and f in fix: q[f]=list(fix[f]); continue
        if f=='index' and trig is not None: q[f]=reach(bv,D,f,m(V(trig))); continue
        q[f]=close(bv,D,f,(curl or open_)+(ADD[f],0),(1,1.15,.75),(88,108,66))
    th=thumb or (0,0,0,0,0)
    oth=[(p,RAD[f]) for f in F[1:] for i,p in axis_pts(f,fk(D,f,q[f]))]
    q['thumb']=thumb_to(bv,D,m(V(tt)),oth,ttw) if tt is not None else close(bv,D,'thumb',th,(.55,1,1),(48,58,62)) if not (fix and 'thumb' in fix) else list(fix['thumb'])
    pull=None
    if trig is not None: p=q['index']; pull=[p[0]+5,p[1]+13,p[2]+9]+p[3:]
    print(w,'правая' if right else 'левая','наклон',round(tl),{k:[round(x) for x in v] for k,v in q.items()})
    W=D if right else MX@D; Dg=C@W@C.inverted(); qg=lambda M:(lambda k:[round(x,5) for x in(k.x,k.z,-k.y,k.w)])(M.to_quaternion())
    GR.setdefault(w,{})['R' if right else 'L']={'node':node,'D':[[round(x,6) for x in r] for r in Dg][:3],'f':{f+str(i+1):qg(R_) for f in F for i,R_ in enumerate(rots(f,q[f]))},'pull':{f'index{i+1}':qg(R_) for i,R_ in enumerate(rots('index',pull))} if pull else {}}
    # временная сетка — препятствие для второй руки и предпросмотр
    a=AR['o']
    for f in F:
        for i in range(3):
            b=a.pose.bones[f+str(i+1)]; b.rotation_mode='QUATERNION'; k=Q((1,0,0),math.radians(-q[f][i]))
            if i==0: k=Q((0,0,1),math.radians(q[f][3] if len(q[f])>3 else 0))@Q((0,1,0),math.radians(q[f][4] if len(q[f])>4 else 0))@k
            b.rotation_quaternion=k
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(AR['g'].evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(D if right else MX@D)
    if not right: me.flip_normals()
    o=bpy.data.objects.new('tmp_hand',me); bpy.context.scene.collection.objects.link(o)
def drop():
    for o in list(bpy.data.objects):
        if o.name.startswith('tmp_hand') or o.name.split('.')[0] in('arm','glove','sleeve'): bpy.data.objects.remove(o)
    AR.clear()
def save(w): json.dump(GR[w],open(f'{ROOT}/work/hands/grip_{w}.json','w'))
def view(w,ob=None):
    """два ракурса: из глаз и с другой стороны"""
    hs=[o for o in bpy.data.objects if o.name.startswith('tmp_hand')]; c=sum((o.matrix_world@V(k) for o in hs for k in o.bound_box),V())/(8*len(hs)); s=bpy.context.scene; s.render.engine='BLENDER_WORKBENCH'; sh=s.display.shading; sh.light='STUDIO'; sh.show_cavity=True; sh.cavity_type='BOTH'; sh.show_shadows=True; sh.color_type='OBJECT'; s.render.resolution_x=s.render.resolution_y=520; s.render.film_transparent=False
    for o in bpy.data.objects:
        if o.type=='MESH': o.color=(.95,.55,.25,1) if o.name.startswith('tmp_hand') else (.42,.47,.52,1)
        if o.name.split('.')[0] in('glove','sleeve'): o.hide_render=True
    for n,d in(('a',(-.45,-1,.75)),('b',(-1,.25,.05)),('c',(1,.35,.1)),('d',(.1,1,-.35))):
        d=V(d).normalized(); cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=.30 if len(hs)<2 or w=='pistol' else .62; k=bpy.data.objects.new('c',cd); s.collection.objects.link(k); k.location=c+d*2; k.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); s.camera=k; s.render.filepath=f'{ROOT}/work/hands/g_{w}_{n}.png'; bpy.ops.render.render(write_still=True)
