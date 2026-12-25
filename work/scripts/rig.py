"""blender -b --factory-startup -P work/scripts/rig.py -- <kind> [--view] [--sheet anim,anim]
work/ml/out/<kind>.glb → нормализация, кости, веса, анимации → game/models/en_<kind>.glb + tex/en_<kind>_{diff,arm,nor,emit}.jpg
Модель смотрит в +Y (Blender) = −Z (Godot). Право = +X."""
import bpy,sys,os,math,json,numpy as np
from mathutils import Vector as V,Quaternion as Qn,Matrix as M,Euler,kdtree
ROOT=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+''; sys.path.insert(0,ROOT+'/work/scripts'); sys.path.append(ROOT+'/work/ml/env/lib/python3.13/site-packages')
argv=sys.argv[sys.argv.index('--')+1:]; K=argv[0]
import rigs; C=rigs.R[K]
FPS=30
def srgb(a): return np.where(a<=.0031308,a*12.92,1.055*np.clip(a,1e-9,None)**(1/2.4)-.055)
import low
def bounds(o): a=np.array([v.co for v in o.data.vertices]); return a.min(0),a.max(0)
# ---------- скелет
class Rig:
    def __init__(s,o):
        s.o=o; s.B=[]; s.par={}; s.h={}; s.t={}; s.r={}; s.w={}
        for b in (C['bones'](o) if callable(C['bones']) else C['bones']): n,p,h,t,r=b[:5]; s.B.append(n); s.par[n]=p; s.h[n]=V(h); s.t[n]=V(t); s.r[n]=r; s.w[n]=b[5] if len(b)>5 else {}
        ad=bpy.data.armatures.new('A'); s.a=bpy.data.objects.new('A',ad); bpy.context.scene.collection.objects.link(s.a); bpy.context.view_layer.objects.active=s.a; bpy.ops.object.mode_set(mode='EDIT')
        for n in s.B: e=ad.edit_bones.new(n); e.head=s.h[n]; e.tail=s.t[n]; e.parent=ad.edit_bones[s.par[n]] if s.par[n] else None
        bpy.ops.object.mode_set(mode='OBJECT'); s.R={n:ad.bones[n].matrix_local.copy() for n in s.B}
        for pb in s.a.pose.bones: pb.rotation_mode='QUATERNION'
    def weights(s):
        me=s.o.data; X=np.array([v.co for v in me.vertices]); D=np.zeros((len(X),len(s.B)))
        for i,n in enumerate(s.B):
            a,b=np.array(s.h[n]),np.array(s.t[n]); ab=b-a; u=np.clip(((X-a)@ab)/(ab@ab),0,1); d=np.linalg.norm(X-(a+u[:,None]*ab),axis=1)/s.r[n]; w=s.w[n]
            if 'x' in w: d=np.where((X[:,0]*w['x']<w.get('xm',0)),d*6,d)
            if 'zmin' in w: d=np.where(X[:,2]<w['zmin'],d*(1+8*np.clip((w['zmin']-X[:,2])/.1,0,1)),d)
            if 'zmax' in w: d=np.where(X[:,2]>w['zmax'],d*(1+8*np.clip((X[:,2]-w['zmax'])/.1,0,1)),d)
            if 'f' in w: d=d*w['f'](X)
            D[:,i]=9e9 if w.get('none') else d
        W=1/(D**C.get('pw',5)+1e-6); W/=W.sum(1,keepdims=True)
        E=np.array([e.vertices for e in me.edges]); deg=np.bincount(E.ravel(),minlength=len(X)).clip(1)[:,None]
        for _ in range(C.get('smooth',5)):
            S=np.zeros_like(W); np.add.at(S,E[:,0],W[E[:,1]]); np.add.at(S,E[:,1],W[E[:,0]]); W=W*.5+.5*S/deg
        k=np.argsort(-W,1)[:,:4]; m=np.zeros_like(W); np.put_along_axis(m,k,np.take_along_axis(W,k,1),1); m[m<.02]=0; W=m/m.sum(1,keepdims=True); s.W=W
        for i,n in enumerate(s.B):
            g=s.o.vertex_groups.new(name=n); w=W[:,i]; q=np.round(w*64).astype(int)
            for lv in np.unique(q):
                if lv: g.add(np.where(q==lv)[0].tolist(),lv/64,'REPLACE')
        md=s.o.modifiers.new('arm','ARMATURE'); md.object=s.a; s.o.parent=s.a; print('weights',{n:round(float(W[:,i].sum())) for i,n in enumerate(s.B)})
class Pose:
    """повороты r[b] в осях арматуры относительно родителя; q[b] накопленный, p[b] положение головы кости"""
    def __init__(s,rg): s.g=rg; s.r={}; s.root=V((0,0,0)); s.rootq=Qn(); s.q={}; s.p={}; s.sc={}; s.off={}
    def rot(s,b,x=0,y=0,z=0):
        if b in s.g.par: s.r[b]=Euler([math.radians(a) for a in (x,y,z)],'XYZ').to_quaternion()@s.r.get(b,Qn())
    def fk(s,b):
        if b in s.q: return
        p=s.g.par[b]
        if p is None: s.q[b]=s.rootq@s.r.get(b,Qn()); s.p[b]=s.g.h[b]+s.root
        else: s.fk(p); s.q[b]=s.q[p]@s.r.get(b,Qn()); s.p[b]=s.p[p]+s.q[p]@(s.g.h[b]-s.g.h[p]+s.off.get(b,V((0,0,0))))
    def end(s,b): s.fk(b); return s.p[b]+s.q[b]@(s.g.t[b]-s.g.h[b])
    def aim(s,b,d):
        """кость b смотрит вдоль d (мир)"""
        p=s.g.par[b]; s.fk(p); d0=s.q[p]@(s.g.t[b]-s.g.h[b]); s.q[b]=d0.rotation_difference(V(d))@s.q[p]; s.p[b]=s.p[p]+s.q[p]@(s.g.h[b]-s.g.h[p])
    def setq(s,b,q): p=s.g.par[b]; s.fk(p); s.q[b]=q; s.p[b]=s.p[p]+s.q[p]@(s.g.h[b]-s.g.h[p])
    def ik(s,u,l,T,pole):
        g=s.g; par=g.par[u]; s.fk(par); H=s.p[par]+s.q[par]@(g.h[u]-g.h[par]); L1=(g.h[l]-g.h[u]).length; e=g.t[l]; L2=(e-g.h[l]).length; T=V(T); d=T-H; n=min(d.length,(L1+L2)*.999); n=max(n,abs(L1-L2)*1.01+1e-4); d.normalize(); ca=(L1*L1+n*n-L2*L2)/(2*L1*n); ca=max(-1,min(1,ca)); po=V(pole)-d*V(pole).dot(d); po.normalize(); el=H+d*L1*ca+po*L1*math.sqrt(1-ca*ca)
        d0=s.q[par]@(g.h[l]-g.h[u]); s.q[u]=d0.rotation_difference(el-H)@s.q[par]; s.p[u]=H; d0=s.q[u]@(e-g.h[l]); s.q[l]=d0.rotation_difference(H+d*n-el)@s.q[u]; s.p[l]=el
    def key(s,f):
        g=s.g
        for b in g.B: s.fk(b)
        for b in g.B:
            R0=g.R[b]; W=M.Translation(s.p[b])@(s.q[b].to_matrix().to_4x4())@M.Translation(-g.h[b])@R0
            if g.par[b]: pr=g.par[b]; PW=M.Translation(s.p[pr])@(s.q[pr].to_matrix().to_4x4())@M.Translation(-g.h[pr])@g.R[pr]; L=(g.R[pr].inverted()@R0).inverted()@PW.inverted()@W
            else: L=R0.inverted()@W
            pb=g.a.pose.bones[b]; pb.location=L.to_translation(); q=L.to_quaternion(); 
            if b in g.last and g.last[b].dot(q)<0: q=-q
            g.last[b]=q; pb.rotation_quaternion=q; pb.scale=V(s.sc.get(b,(1,1,1)))
            pb.keyframe_insert('location',frame=f); pb.keyframe_insert('rotation_quaternion',frame=f)
            if g.scaled and b in g.scaled: pb.keyframe_insert('scale',frame=f)
GAIT=('walk','run','turn')
def tips(g): return [b for b in g.B if b.startswith('foot_') or (len(b)==4 and b[2:]=='_c') or (b.startswith('leg') and b.endswith('_b'))]
def animate(g):
    """сцена идёт 48 к/с. Обычные клипы — ключ через кадр (длительность прежняя: 30-кадровая разметка на 24 к/с), шаг и бег — каждый кадр и ровно столько секунд, сколько написано"""
    sc=bpy.context.scene; sc.render.fps=48; g.a.animation_data_create(); g.scaled=set(C.get('scaled',())); out={}; NAT={}
    for name,(dur,fn) in C['anims'].items():
        ac=bpy.data.actions.new(name); ac.use_fake_user=True; g.a.animation_data.action=ac; g.last={}; gt=name in GAIT; n=max(1,round(dur*(48 if gt else FPS))); TR={b:[] for b in tips(g)}
        for f in range(n+1):
            P=Pose(g); fn(P,f/n); P.key(f if gt else 2*f)
            if gt:
                for b in TR: TR[b].append((tuple(P.end(b)),tuple(P.p[b]+P.q[b]@V((0,-.055,-g.h[b].z)))))
        if gt: # собственная скорость: с какой скоростью опорная стопа едет назад; разброс — проскальзывание
            v=[]
            for b,q_ in TR.items():
                for k in (0,1):
                    if k and (not b.startswith('foot_') or K=='spitter'): continue
                    z0=min(x[k][2] for x in q_); lim=max(z0,-.02 if k else z0)+.012; v+=[(q_[i][k][1]-q_[i+1][k][1])*48 for i in range(n) if q_[i][k][2]<lim and q_[i+1][k][2]<lim]
            v.sort(); m=v[len(v)//2] if v else 0; NAT[name]=dict(v=round(m,3),T=round(n/48,3)); print(f"ШАГ {K} {name}: {m:.2f} м/с, цикл {n/48:.2f} с, разброс опоры {(v[int(len(v)*.8)]-v[int(len(v)*.2)]) if v else 0:.2f}, ниже пола {min(min(x[0][2],x[1][2]) for q_ in TR.values() for x in q_ if 1) if K!='spitter' else 0:.3f}")
        out[name]=ac
        try:
            for fc in ac.fcurves:
                for kp in fc.keyframe_points: kp.interpolation='LINEAR'
        except Exception: pass
    if NAT: json.dump(NAT,open(f'{ROOT}/work/mocap/nat_{K}.json','w'))
    return out
def extras(g): return C['extra'](g) if 'extra' in C else []
# ---------- просмотр
def view(path,o,arm=None,acts=None,cols=6):
    sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='TEXTURE'; sh.show_cavity=False; sc.render.image_settings.file_format='JPEG'; sc.view_settings.view_transform='Standard'
    mn,mx=bounds(o); H=mx[2]-mn[2]; W=max(mx[0]-mn[0],mx[1]-mn[1],H); cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; c=V((0,0,(mn[2]+mx[2])/2)); return sc,co,cam,c,W
def shot(sc,co,c,az,el,path,res=640):
    d=V((math.sin(math.radians(az))*math.cos(math.radians(el)),math.cos(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(el)))); co.location=c+d*20; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.render.resolution_x=sc.render.resolution_y=res; sc.render.filepath=path; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    o=low.get(C.get('src',K),C,'--rebuild' in argv)
    if 'head' in C and os.path.exists(f"{ROOT}/work/blend/en_{C['head']['src']}.blend"): import heads; o=heads.attach(o,C['head'])
    print('tris',len(o.data.polygons),'bounds',*bounds(o)); TMP=f'{ROOT}/work/shots/rig'; os.makedirs(TMP,exist_ok=True)
    if '--view' in argv:
        sc,co,cam,c,W=view(TMP,o); cam.ortho_scale=W*1.1; print('VIEW scale',W*1.1,'center',tuple(c))
        for (n,az) in (('front',0),('side',90),('back',180),('top',0)): shot(sc,co,c,az,89.9 if n=='top' else 0,f'{TMP}/{K}_{n}.jpg',900)
        json.dump(dict(scale=float(W*1.1),cz=float(c.z)),open(f'{TMP}/{K}.json','w')); sys.exit()
    if 'bones' in C:
        g=Rig(o); ex=extras(g); g.weights(); acts=animate(g)
    bpy.ops.object.select_all(action='DESELECT')
    for x in bpy.data.objects: x.select_set(x.type in('MESH','ARMATURE'))
    if 'rest' in o.data.color_attributes: i=[c.name for c in o.data.color_attributes].index('rest'); o.data.color_attributes.active_color_index=i; o.data.color_attributes.render_color_index=i
    bpy.ops.export_scene.gltf(filepath=f'{ROOT}/game/models/en_{K}.glb',use_selection=True,export_format='GLB',export_image_format='NONE',export_yup=True,export_apply=False,export_tangents=False,export_animations='bones' in C,export_animation_mode='ACTIONS',export_force_sampling=False,export_optimize_animation_size=True,export_skins=True,export_all_influences=False,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_active_vertex_color_when_no_material=False)
    print('GLB',os.path.getsize(f'{ROOT}/game/models/en_{K}.glb')//1024,'KB')
    if '--sheet' in argv and 'bones' in C:
        sc,co,cam,c,W=view(TMP,o); cam.ortho_scale=W*1.35; want=argv[argv.index('--sheet')+1].split(','); want=list(acts) if want==['all'] else want
        for n in want:
            ac=acts[n]; g.a.animation_data.action=ac; f1=int(ac.frame_range[1])
            for i in range(8): sc.frame_set(round(f1*i/7)); shot(sc,co,c,-50,12,f'{TMP}/{K}_{n}_{i}.jpg',300)

    if '--gait' in argv and 'bones' in C:
        sc,co,cam,c,W=view(TMP,o); H=c[2]*2; cam.ortho_scale=max(H*1.32,W*1.12); me=bpy.data.meshes.new('fl'); me.from_pydata([(-6,-6,0),(6,-6,0),(6,6,0),(-6,6,0)],[],[(0,1,2,3)]); fl=bpy.data.objects.new('fl',me); sc.collection.objects.link(fl)
        for n in argv[argv.index('--gait')+1].split(','):
            ac=acts[n]; g.a.animation_data.action=ac; f1=int(ac.frame_range[1])
            for i in range(12):
                sc.frame_set(round(f1*i/12))
                for (z,az) in (('side',90),('front',0)): shot(sc,co,c,az,3,f'{TMP}/{K}_g_{n}_{z}_{i}.jpg',300)
