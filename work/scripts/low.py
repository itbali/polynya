"""hi/<вид>.npz → лёгкая модель с развёрткой и запечёнными картами (цвет, рельеф, затенение, шероховатость/металл). Кэш: work/blend/en_<вид>.blend"""
import bpy,os,math,time,numpy as np
from mathutils import Matrix as M
ROOT=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+''
def mesh_from(v,f,name):
    me=bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype('f4').ravel()); me.loops.add(len(f)*3); me.loops.foreach_set('vertex_index',f.astype('i4').ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,len(f)*3,3,dtype='i4')); me.update(calc_edges=True); me.validate(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def cutmat(z): return z
def hi_mesh(K,C,src=None):
    bpy.ops.wm.read_factory_settings(use_empty=True); z=np.load(f'{ROOT}/work/ml/hi/{src or K}.npz'); v=z['v'].astype('f8')
    if 'abs' in z.files: # модель построена кодом: размеры уже в метрах, грани чёткие
        hi=mesh_from(v,z['f'],'hi'); hi.data.shade_smooth(); hi.data.set_sharp_from_angle(angle=math.radians(32)); hi['abs']=1
        for n,a in (('c',z['c']),('mr',z['mr'])): A=np.ones((len(v),4),'f4'); A[:,:a.shape[1]]=a; ca=hi.data.color_attributes.new(n,'FLOAT_COLOR','POINT'); ca.data.foreach_set('color',A.ravel())
        return hi
    v-=.5; y=math.radians(C.get('yaw',180)); v=np.stack([v[:,0]*math.cos(y)-v[:,1]*math.sin(y),v[:,0]*math.sin(y)+v[:,1]*math.cos(y),v[:,2]],1)
    if 'tilt' in C: x=math.radians(C['tilt']); v=np.stack([v[:,0],v[:,1]*math.cos(x)-v[:,2]*math.sin(x),v[:,1]*math.sin(x)+v[:,2]*math.cos(x)],1)
    mn,mx=v.min(0),v.max(0); s=C['h']/((mx-mn)[C.get('axis',2)]); lo=v[v[:,2]<mn[2]+(mx[2]-mn[2])*.1]; cx=(mn[0]+mx[0])/2 if C.get('cx')=='bb' else (lo[:,0].min()+lo[:,0].max())/2; cy=(mn[1]+mx[1])/2 if C.get('cx')=='bb' else (lo[:,1].min()+lo[:,1].max())/2
    v=(v-[cx,cy,mn[2]])*s; f=z['f']
    if C.get('mirror'): v[:,0]*=-1; f=f[:,::-1]
    hi=mesh_from(v,f,'hi'); hi.data.shade_smooth()
    for n,a in (('c',z['c']),('mr',z['mr'])):
        A=np.ones((len(v),4),'f4'); A[:,:a.shape[1]]=a; ca=hi.data.color_attributes.new(n,'FLOAT_COLOR','POINT'); ca.data.foreach_set('color',A.ravel())
    return hi
def dense(o,X,n=900000): # точки по площади граней — для карты глубины при проекции видов
    F=np.empty(len(o.data.loops),'i4'); o.data.loops.foreach_get('vertex_index',F); F=F.reshape(-1,3); a,b,c=X[F[:,0]],X[F[:,1]],X[F[:,2]]; w=np.linalg.norm(np.cross(b-a,c-a),axis=1); g=np.random.default_rng(1); i=g.choice(len(F),n,p=w/w.sum()); u,t=g.random((2,n)); k=u+t>1; u[k]=1-u[k]; t[k]=1-t[k]; return np.concatenate([X,a[i]+(b[i]-a[i])*u[:,None]+(c[i]-a[i])*t[:,None]])
def build(K,C,src=None):
    t=time.time(); hi=hi_mesh(K,C,src)
    lo=hi.copy(); lo.data=hi.data.copy(); lo.name='low'; bpy.context.scene.collection.objects.link(lo); bpy.context.view_layer.objects.active=lo
    n=len(lo.data.polygons); m=lo.modifiers.new('d','DECIMATE'); m.ratio=C['tris']/n; bpy.ops.object.modifier_apply(modifier='d'); 
    for ca in list(lo.data.color_attributes): lo.data.color_attributes.remove(ca)
    import chart; chart.unwrap(lo,C.get('charts',44)); lo.data.shade_smooth(); lo.data.set_sharp_from_angle(angle=math.radians(42)) if 'abs' in hi else None; print('low',n,'→',len(lo.data.polygons),'verts',len(lo.data.vertices),round(time.time()-t,1),flush=True)
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=2; sc.render.bake.use_selected_to_active=True; sc.render.bake.cage_extrusion=C['h']*.012*C.get('cage',1); sc.render.bake.max_ray_distance=C['h']*.035*C.get('cage',1); sc.render.bake.margin=8; sc.view_settings.view_transform='Raw'
    sz=C.get('tex',1024); T=f'{ROOT}/game/models/tex/en_{K}'; os.makedirs(os.path.dirname(T),exist_ok=True)
    mh=bpy.data.materials.new('mh'); mh.use_nodes=True; nt=mh.node_tree; hi.data.materials.append(mh); at=nt.nodes.new('ShaderNodeVertexColor'); em=nt.nodes.new('ShaderNodeEmission'); nt.links.new(at.outputs[0],em.inputs[0]); out=nt.nodes['Material Output']; bs=nt.nodes['Principled BSDF']
    ml=bpy.data.materials.new('en_'+K); ml.use_nodes=True; lo.data.materials.clear(); lo.data.materials.append(ml); tn=ml.node_tree.nodes.new('ShaderNodeTexImage'); ml.node_tree.nodes.active=tn
    def bake(kind,attr=None,spp=2):
        im=bpy.data.images.new('b',sz,sz,float_buffer=True); im.colorspace_settings.name='Non-Color'; tn.image=im; sc.cycles.samples=spp
        if attr: at.layer_name=attr; nt.links.new(em.outputs[0],out.inputs[0])
        else: nt.links.new(bs.outputs[0],out.inputs[0])
        bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active=lo; bpy.ops.object.bake(type=kind); a=np.empty(sz*sz*4,'f4'); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(sz,sz,4)[::-1,:,:3].copy()
    sc.world=bpy.data.worlds.new('w'); sc.world.light_settings.distance=C['h']*.25
    det=os.path.exists(f'{ROOT}/work/detail/{K}/front_f.png') and not C.get('plain')
    def up(a,z): # вдвое крупнее, без ступенек
        a=a.repeat(z//a.shape[0],0).repeat(z//a.shape[0],1)
        for ax in (0,1): a=(np.roll(a,1,ax)+2*a+np.roll(a,-1,ax))/4
        return a
    def small(kind,attr=None,spp=2):   # гладкие карты хватает вдвое мельче
        nonlocal sz
        z0=sz; sz=min(sz,1024); a=bake(kind,attr,spp); sz=z0; return up(a,z0) if a.shape[0]<z0 else a
    D=bake('EMIT','c'); Q=small('EMIT','mr'); N=bake('NORMAL',spp=3); A=small('AO',spp=20); print('bake',round(time.time()-t,1),flush=True)
    if det:
        import detail; v=np.empty(len(hi.data.vertices)*3,'f4'); hi.data.vertices.foreach_get('co',v); v=v.reshape(-1,3).astype('f8'); v=dense(hi,v) if 'abs' in hi else v; R0=float(np.abs(v).max())*1.1; ge=nt.nodes.new('ShaderNodeNewGeometry'); mad=nt.nodes.new('ShaderNodeVectorMath'); mad.operation='MULTIPLY_ADD'; mad.inputs[2].default_value=(.5,)*3; nt.links.new(mad.outputs[0],em.inputs[0])
        def vec(src,k): mad.inputs[1].default_value=(k,)*3; [nt.links.remove(l) for l in list(mad.inputs[0].links)]; nt.links.new(ge.outputs[src],mad.inputs[0]); return (small('EMIT','c',1) if src=='Normal' else bake('EMIT','c',1)).astype('f8')
        P_=(vec('Position',.5/R0)-.5)*2*R0; Nr=(vec('Normal',.5)-.5)*2; Nr/=np.linalg.norm(Nr,axis=-1,keepdims=True)+1e-6
        D0=D.copy(); D1,cov=detail.project(K,P_,Nr,D*0,v,D0); c1=cov[...,0]>.9; lum=lambda a:a.mean(-1); k=float(np.median(lum(D0)[c1]/np.maximum(lum(D1)[c1],.02))); D=D0*(1-cov)+np.clip(D1*k,0,1)*cov; print('деталь: тон ×%.2f'%k,round(time.time()-t,1),flush=True)
        if 1: I_=__import__('PIL.Image',fromlist=['x']); I_.fromarray((np.clip(D,0,1)*255).astype('u1')).save(f'{ROOT}/work/detail/{K}/tex.jpg',quality=92)
    from PIL import Image as I
    g=C.get('grade',{}); D=C['paint'](D) if 'paint' in C else D; raw=D.copy(); l=D.mean(-1,keepdims=True); D=np.clip(l+(D-l)*g.get('sat',1.0),0,1)**g.get('gamma',1.0)*g.get('gain',1.0)
    ao=np.clip(A[...,:1],0,1)**g.get('ao',1.0); D=D*((.55+.45*ao) if not det else (.80+.20*ao))
    def blur(x,k):
        for ax in (0,1): c=np.cumsum(np.pad(x,[(k,k) if i==ax else (0,0) for i in (0,1)],'edge'),ax); x=(np.take(c,range(2*k,c.shape[ax]),ax)-np.take(np.concatenate([np.zeros_like(np.take(c,[0],ax)),c],ax),range(0,c.shape[ax]-2*k),ax))/(2*k+1)
        return x
    h=raw.mean(-1); hp=np.clip(h-blur(h,8)[:sz,:sz],-.12,.12); hp=(np.clip(h-blur(h,5)[:sz,:sz],-.10,.10) if det else hp); k=C.get('bump',2.5)*(sz/1024 if not det else 1.25); gx=(np.roll(hp,-1,1)-np.roll(hp,1,1))*k; gy=(np.roll(hp,-1,0)-np.roll(hp,1,0))*k; n=N*2-1; n[...,0]-=gx; n[...,1]+=gy; bad=n[...,2]<.15; n[...,2]=np.maximum(n[...,2],.15); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    arm=np.concatenate([ao,np.clip(Q[...,1:2]*g.get('rough',1.0)+g.get('radd',0.0),.05,1),np.clip(Q[...,:1]*g.get('metal',1.0),0,1)],-1); sv=lambda a,p,q=92:I.fromarray((np.clip(a,0,1)*255+.5).astype('u1')).save(p,quality=q,subsampling=0)
    if det: arm[...,1]=np.clip(arm[...,1]+np.clip(blur(h,3)[:sz,:sz]-h,-.12,.12)*C.get('rdet',1.0),.05,1); half=lambda a:(a[0::2,0::2]+a[1::2,0::2]+a[0::2,1::2]+a[1::2,1::2])/4
    else: half=lambda a:a
    if sz<=1024: half=lambda a:a
    if 'emit' in C:
        r,gg,b=raw[...,0],raw[...,1],raw[...,2]; mk=np.clip(C['emit'](r,gg,b),0,1); mk=np.clip(blur(mk,1)[:sz,:sz]*1.2,0,1); sv(half(raw*mk[...,None]*1.15*np.array(C.get('ecol',(1,1,1)))),T+'_emit.jpg',90); print('emit cover %.4f'%mk.mean())
    sv(D,T+'_diff.jpg',93); sv(half(arm),T+'_arm.jpg',90); sv(n*.5+.5,T+'_nor.jpg',93)
    ml.node_tree.nodes.remove(tn); di=bpy.data.images.load(T+'_diff.jpg'); tn=ml.node_tree.nodes.new('ShaderNodeTexImage'); tn.image=di; ml.node_tree.links.new(tn.outputs[0],ml.node_tree.nodes['Principled BSDF'].inputs['Base Color']); ml.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.6
    X_=np.empty(len(lo.data.vertices)*3,'f4'); lo.data.vertices.foreach_get('co',X_); X_=X_.reshape(-1,3); G_=np.stack([X_[:,0],X_[:,2],-X_[:,1]],1); ce=(G_.min(0)+G_.max(0))/2; M_=float(np.ptp(G_,0).max())*1.04; RC=np.ones((len(X_),4),'f4'); RC[:,:3]=(G_-ce)/M_+.5
    ca=lo.data.color_attributes.new('rest','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',RC.ravel()); lo.data.color_attributes.active_color=ca; import json; rj=f'{ROOT}/game/data/rest.json'; J_=json.load(open(rj)) if os.path.exists(rj) else {}; J_['en_'+K]=[round(float(x),4) for x in (*ce,M_)]; json.dump(J_,open(rj,'w'))
    bpy.data.objects.remove(hi); bpy.data.meshes.remove(bpy.data.meshes['hi']); lo.name=K; bpy.ops.wm.save_as_mainfile(filepath=f'{ROOT}/work/blend/en_{K}.blend',compress=True); print('LOW',K,round(time.time()-t,1)); return lo
def get(K,C,force=False):
    p=f'{ROOT}/work/blend/en_{K}.blend'
    if not force and os.path.exists(p) and (not os.path.exists(h:=f'{ROOT}/work/ml/hi/{K}.npz') or os.path.getmtime(p)>os.path.getmtime(h)): bpy.ops.wm.open_mainfile(filepath=p); return bpy.data.objects[K]
    return build(K,C)
