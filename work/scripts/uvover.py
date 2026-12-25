"""наложения развёртки света: blender -b --python work/scripts/uvover.py -- Z9 [N]"""
import bpy,sys,numpy as np
a=sys.argv[sys.argv.index('--')+1:]; z=a[0]; N=int(a[1]) if len(a)>1 else 2048
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'game/level/{z}.glb')
UV=[];C=[];M=[]
for o in bpy.data.objects:
    if o.type!='MESH' or len(o.data.uv_layers)<2 or '_lm' not in o.name: continue
    me=o.data; me.calc_loop_triangles(); n=len(me.loop_triangles); L=np.empty(n*3,'i4'); me.loop_triangles.foreach_get('loops',L); u=np.empty(len(me.loops)*2,'f4'); me.uv_layers[1].data.foreach_get('uv',u); UV.append(u.reshape(-1,2)[L].reshape(-1,3,2)); c=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',c); V=np.empty(n*3,'i4'); me.loop_triangles.foreach_get('vertices',V); C.append(c.reshape(-1,3)[V].reshape(-1,3,3)); mi=np.empty(n,'i4'); me.loop_triangles.foreach_get('material_index',mi); M+= [me.materials[i].name for i in mi]
U=np.concatenate(UV); C=np.concatenate(C); own=np.full((N,N),-1,'i4'); bad={}; nb=0; ex=[]
P=U*N-.5
for t in range(len(P)):
    p=P[t]; x0,y0=np.ceil(p.min(0)).astype(int); x1,y1=np.floor(p.max(0)).astype(int)
    if x1<x0 or y1<y0: continue
    d=(p[1,0]-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(p[1,1]-p[0,1])
    if abs(d)<1e-6: continue
    X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); w1=((X-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(Y-p[0,1]))/d; w2=((p[1,0]-p[0,0])*(Y-p[0,1])-(X-p[0,0])*(p[1,1]-p[0,1]))/d; k=(w1>.02)&(w2>.02)&(w1+w2<.98); xs,ys=X[k]%N,Y[k]%N; o=own[ys,xs]; q=o[o>=0]
    if len(q):
        far=[int(i) for i in set(q.tolist()) if np.abs(C[i].mean(0)-C[t].mean(0)).max()>.05]
        if far: nb+=len(q); key=tuple(sorted((M[t],M[far[0]]))); bad[key]=bad.get(key,0)+len(q); ex.append((C[t].mean(0),C[far[0]].mean(0),U[t].mean(0),M[t],M[far[0]]))
    own[ys,xs]=t
print('ТРЕУГ',len(P),'НАЛОЖЕНО текселей',nb,'из',int((own>=0).sum()),bad)
for e in ex[::max(1,len(ex)//14)]: print('  ',np.round(e[0]+[400,0,0],1),'×',np.round(e[1]+[400,0,0],1),np.round(e[2],3),e[3],e[4])
