"""Кисть: анатомическая сетка Blender Human Base Meshes (CC0) + скелет + перчатка. blender -b -P hands.py -- rig|test"""
import bpy,bmesh,math,sys,os,json
import numpy as np
from mathutils import Vector as V,Matrix,Quaternion
ROOT=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+''; HB=ROOT+'/work/hands/hands_rig.blend'
# суставы правой кисти (x,z), y берётся из сечения. Пальцы −Z, тыл −Y, большой палец +X
J={'thumb':[(.0400,-.0300),(.0655,-.0690),(.0800,-.0930),(.0905,-.1115)],
'index':[(.0325,-.0955),(.0438,-.1395),(.0496,-.1665),(.0540,-.1890)],
'middle':[(.0085,-.0965),(.0142,-.1470),(.0170,-.1785),(.0188,-.2040)],
'ring':[(-.0135,-.0945),(-.0127,-.1415),(-.0126,-.1690),(-.0122,-.1925)],
'pinky':[(-.0325,-.0880),(-.0418,-.1265),(-.0468,-.1455),(-.0510,-.1655)]}
F=['thumb','index','middle','ring','pinky']
def sect(co,p,d,h=.005,r=.0135):
    """центр сечения пальца в точке p (x,z) вдоль d"""
    q=np.array([p[0],0,p[1]]); d=np.array([d[0],0,d[1]]); d/=np.linalg.norm(d); w=co-q; t=w@d; lat=w-np.outer(t,d); m=(abs(t)<h)&(np.hypot(lat[:,0],lat[:,2])<r); s=co[m]
    return np.array([(s[:,i].min()+s[:,i].max())/2 for i in range(3)]) if m.sum()>3 else q
def build():
    bpy.ops.wm.open_mainfile(filepath=ROOT+'/work/hands/base.blend')
    for o in list(bpy.data.objects):
        if not o.name.startswith('Hand'): bpy.data.objects.remove(o)
    o=[o for o in bpy.data.objects if o.type=='MESH'][0]; o.name='skin'; o.data.name='skin'; me=o.data; co=np.array([v.co[:] for v in me.vertices]); P={}
    for f in F:
        q=J[f]; P[f]=[]
        for i,p in enumerate(q):
            a=q[max(0,i-1)]; b=q[min(3,i+1)]; d=(b[0]-a[0],b[1]-a[1]); c=sect(co,p,d) if i<3 else sect(co,(p[0]-(d[0])*.10,p[1]-d[1]*.10),d,.004)
            if f=='thumb' and i==0: c=np.array([p[0],.006,p[1]])
            if i==0 and f!='thumb': c=np.array([p[0],np.mean(co[(abs(co[:,0]-p[0])<.006)&(abs(co[:,2]-p[1])<.006)][:,1]),p[1]])
            if i==3: c=np.array([p[0],c[1],p[1]])
            P[f].append(V(c))
    print('СУСТАВЫ',{f:[tuple(round(x,4) for x in p) for p in P[f]] for f in F})
    ar=bpy.data.armatures.new('rig'); a=bpy.data.objects.new('rig',ar); bpy.context.collection.objects.link(a); bpy.context.view_layer.objects.active=a; bpy.ops.object.mode_set(mode='EDIT')
    h=ar.edit_bones.new('hand'); h.head=(.003,.001,0); h.tail=(.004,.0,-.085); h.align_roll(V((0,-1,0)))
    fa=ar.edit_bones.new('fore'); fa.head=(.003,.002,.078); fa.tail=h.head; fa.align_roll(V((0,-1,0))); h.parent=fa
    for f in F:
        p=h
        for i in range(3):
            b=ar.edit_bones.new(f'{f}{i+1}'); b.head=P[f][i]; b.tail=P[f][i+1]; b.parent=p; b.use_connect=i>0; p=b
            d=(b.tail-b.head).normalized(); dors=V((0,-1,0)) if f!='thumb' else V((.62,-.55,.56)) # тыл большого пальца смотрит в сторону
            b.align_roll(dors-d*dors.dot(d)) # ось Z кости = тыл, X = ось сгиба
    bpy.ops.object.mode_set(mode='OBJECT')
    # веса: каждая вершина пальца — только своим костям, плавный переход на суставах
    G={b.name:o.vertex_groups.new(name=b.name) for b in ar.bones}; seg={f:P[f] for f in F}
    def proj(p,q): # лучшая точка на ломаной пальца: (расстояние, номер сегмента, t)
        best=(9,0,0)
        for i in range(3):
            d=q[i+1]-q[i]; t=max(0,min(1,(p-q[i]).dot(d)/d.length_squared)); l=(p-(q[i]+d*t)).length
            if l<best[0]: best=(l,i,t)
        return best
    # принадлежность пальцу: у пальцев — ближайшая ось; выше складок соседние оси плавно смешиваются
    W=np.zeros((len(co),len(ar.bones))); ix={b.name:i for i,b in enumerate(ar.bones)}; own={}; sm=lambda x:max(0,min(1,x))**2*(3-2*max(0,min(1,x)))
    dth=(P['thumb'][3]-P['thumb'][1]).normalized()
    def chain(p,f,k):
        q=P[f]; d1=(q[1]-q[0]).normalized(); d2=(q[2]-q[1]).normalized(); d3=(q[3]-q[2]).normalized()
        n1=(d1+d2).normalized(); n2=(d2+d3).normalized(); s1=sm(((p-q[1]).dot(n1)+.006)/.012); s2=sm(((p-q[2]).dot(n2)+.005)/.010); s0=sm(((p-q[0]).dot(d1)+.012)/.022) if f!='thumb' else sm(((p-q[0]).dot(d1)+.012)/.040)
        return {f'{f}1':k*s0*(1-s1),f'{f}2':k*s0*s1*(1-s2),f'{f}3':k*s0*s1*s2,'hand':k*(1-s0)}
    def flat(p,f):
        q=P[f]; best=9
        for i in range(3):
            a_=V((q[i].x,0,q[i].z)); b_=V((q[i+1].x,0,q[i+1].z)); d=b_-a_; t=(V((p.x,0,p.z))-a_).dot(d)/d.length_squared; t=max(-9 if i==0 else 0,min(1 if i<2 else 9,t)); best=min(best,(V((p.x,0,p.z))-a_-d*t).length)
        return best
    for i in range(len(co)):
        p=V(co[i]); w={}; q=P['thumb']; isth=(p-q[1]).dot(dth)>-.006 and p.x>.046 and p.z>-.125 and flat(p,'thumb')<.0165
        if isth: own[i]='thumb'; w=chain(p,'thumb',1)
        elif p.z<-.070:
            d=sorted((flat(p,f),f) for f in F[1:]); k=1.
            if p.z>-.1235: k=.5+.5*min(1,(d[1][0]-d[0][0])/.009); k=k+(1-k)*(1-sm((p.z+.1235)/.012))
            else: own[i]=d[0][1]
            for f,kk in ((d[0][1],k),(d[1][1],1-k)):
                for b_,v in chain(p,f,kk).items(): w[b_]=w.get(b_,0)+v
        else: w={'hand':1.}
        if not isth: # основание большого пальца
            d1=(q[1]-q[0]); t=(p-q[0]).dot(d1)/d1.length_squared; l=(p-(q[0]+d1*max(0,min(1,t)))).length; s=sm((t+.30)/.85)*sm((.031-l)/.019)*sm((p.z+.105)/.018)
            if s>0 and i not in own: w={k:v*(1-s) for k,v in w.items()}; w['thumb1']=w.get('thumb1',0)+s
        s=sm((p.z+.014)/.028)
        w={k:v*(1-s) for k,v in w.items()}; w['fore']=s
        for k,v in w.items(): W[i,ix[k]]=v
    # сглаживание весов по рёбрам, но не между пальцами
    E=np.array([e.vertices[:] for e in me.edges]); lab=np.array([F.index(own[i])+1 if i in own else 0 for i in range(len(co))]); E=E[(lab[E[:,0]]==lab[E[:,1]])|(lab[E[:,0]]==0)|(lab[E[:,1]]==0)]
    for _ in range(6):
        S=np.zeros_like(W); n=np.zeros(len(co)); np.add.at(S,E[:,0],W[E[:,1]]); np.add.at(S,E[:,1],W[E[:,0]]); np.add.at(n,E[:,0],1); np.add.at(n,E[:,1],1); W=W*.5+S/np.maximum(n,1)[:,None]*.5
    for i in range(len(co)):
        for k in F: # чужой палец не тянет никогда
            if lab[i] and F[lab[i]-1]!=k: W[i,[ix[k+c] for c in '123']]=0
    W/=W.sum(1)[:,None]
    for i in range(len(co)):
        for b,k in ix.items():
            if W[i,k]>.002: G[b].add([i],float(W[i,k]),'REPLACE')
    m=o.modifiers.new('arm','ARMATURE'); m.object=a; m.use_deform_preserve_volume=True; o.parent=a
    for p in me.polygons: p.use_smooth=True
    bpy.ops.wm.save_as_mainfile(filepath=HB); return o,a
def bend(a,ang):
    """ang: {'index':(основание,средний,кончик[,разведение,поворот])} в градусах; + это сгиб к ладони"""
    for f,t in ang.items():
        for i in range(3):
            b=a.pose.bones[f'{f}{i+1}']; b.rotation_mode='QUATERNION'; q=Quaternion((1,0,0),math.radians(-t[i])) if True else None
            if i==0 and len(t)>3: q=Quaternion((0,0,1),math.radians(t[3]))@(Quaternion((0,1,0),math.radians(t[4])) if len(t)>4 else Quaternion())@q
            b.rotation_quaternion=q
    bpy.context.view_layer.update()
def shoot(obs,path,views=('palm','back','side'),res=520,scale=.32):
    s=bpy.context.scene; s.render.engine='BLENDER_WORKBENCH'; s.display.shading.light='STUDIO'; s.display.shading.show_cavity=True; s.display.shading.color_type='OBJECT'; s.render.resolution_x=s.render.resolution_y=res; s.display.render_aa='8'
    for n in views:
        d={'palm':V((0,1,0)),'back':V((0,-1,0)),'side':V((1,.15,0)),'q':V((.7,-.8,-.5)),'tip':V((.1,.2,-1))}[n].normalized(); cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=scale; c=bpy.data.objects.new('c',cd); bpy.context.collection.objects.link(c); ce=V((.01,.02,-.07)); c.location=ce+d*1; c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        # вверх = запястье вниз
        s.camera=c; s.render.filepath=f'{path}_{n}.png'; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(c)
if __name__=='__main__':
    t=sys.argv[sys.argv.index('--')+1]
    if t=='rig':
        o,a=build(); T=ROOT+'/work/hands/t_'; o.color=(.75,.55,.45,1)
        for n,g in (('flat',{}),('index',{'index':(80,90,50)}),('middle',{'middle':(80,90,50)}),('pinky',{'pinky':(80,90,50)}),('ring',{'ring':(80,90,50)}),('fist',{'index':(78,95,55),'middle':(80,98,55),'ring':(80,98,55),'pinky':(78,95,50),'thumb':(25,35,40)}),('thumb',{'thumb':(30,40,50)})):
            bend(a,{f:(0,0,0) for f in F}); bend(a,g); shoot([o],T+n)
