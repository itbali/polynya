"""blender -b --factory-startup -P work/scripts/veh.py — вертолёт и вездеход как подвижные модели: game/models/en_heli.glb, en_snowcat.glb (нос в +Y Blender)"""
import bpy,math,os,shutil,numpy as np,json
from mathutils import Matrix,Vector
R=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+''
def load(n):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{R}/work/models/{n}/{n}.gltf'); o=[x for x in bpy.data.objects if x.type=='MESH'][0]; mw=o.matrix_world.copy(); o.parent=None; o.data.transform(mw); o.matrix_world=Matrix(); return o
def out(o,n,tris):
    bpy.context.view_layer.objects.active=o; k=len(o.data.polygons)
    if k>tris: d=o.modifiers.new('d','DECIMATE'); d.ratio=tris/k; bpy.ops.object.modifier_apply(modifier='d')
    m=bpy.data.materials.new('en_'+n); o.data.materials.clear(); o.data.materials.append(m); o.name=n; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    X=np.array([v.co for v in o.data.vertices]); G=np.stack([X[:,0],X[:,2],-X[:,1]],1); ce=(G.min(0)+G.max(0))/2; M=float(np.ptp(G,0).max())*1.04; RC=np.ones((len(X),4),'f4'); RC[:,:3]=(G-ce)/M+.5
    for a in list(o.data.color_attributes): o.data.color_attributes.remove(a)
    ca=o.data.color_attributes.new('rest','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',RC.ravel()); o.data.color_attributes.active_color=ca; o.data.color_attributes.render_color_index=0
    p=R+'/game/data/rest.json'; J=json.load(open(p)); J['en_'+n]=[round(float(x),4) for x in (*ce,M)]; json.dump(J,open(p,'w'))
    bpy.ops.export_scene.gltf(filepath=f'{R}/game/models/en_{n}.glb',use_selection=True,export_format='GLB',export_image_format='NONE',export_yup=True,export_apply=False,export_animations=False,export_vertex_color='ACTIVE',export_all_vertex_colors=False)
    print('VEH',n,'tris',len(o.data.polygons),X.min(0).round(2),X.max(0).round(2),os.path.getsize(f'{R}/game/models/en_{n}.glb')//1024,'KB'); return X
if os.path.exists(R+'/work/models/heli/heli.gltf'):
    o=load('heli'); X=np.array([v.co for v in o.data.vertices]); q=X[:,:2]-X[:,:2].mean(0); w,v=np.linalg.eigh(q.T@q); a=v[:,1]; p=q@a; z=X[:,2]
    hi=p[(z>z.max()*.62)&(np.abs(p)>np.abs(p).max()*.80)].mean(); a=-a if hi>0 else a # хвост высоко — нос в другую сторону
    ang=math.degrees(math.atan2(a[1],a[0])); print('нос был под углом',round(ang,1)); o.data.transform(Matrix.Rotation(math.radians(90-ang),4,'Z'))
    X=np.array([v.co for v in o.data.vertices]); s=17.6/np.ptp(X[:,1]); o.data.transform(Matrix.Scale(s,4)); X*=s; hub=X[X[:,2]>X[:,2].max()-.55]; c=(hub.min(0)+hub.max(0))/2; o.data.transform(Matrix.Translation((-c[0],-c[1],-X[:,2].min())))
    X=out(o,'heli',34000); T=X[(X[:,1]<X[:,1].min()+1.6)&(X[:,2]>X[X[:,1]<X[:,1].min()+1.6][:,2].max()-1.2)]; print('втулка z',X[:,2].max().round(2),'хвост',X[X[:,1]<X[:,1].min()+2.2].min(0).round(2),X[X[:,1]<X[:,1].min()+2.2].max(0).round(2))
    for t in ('diff','nor','arm'):
        shutil.copy(f'{R}/work/models/heli/textures/heli_{t}.jpg',f'{R}/game/models/tex/en_heli_{t}.jpg'); f=f'{R}/game/tex/props/P_heli_{t}.jpg'
        for g in (f,f+'.import'): os.path.exists(g) and os.remove(g)
o=load('snowcat'); o.data.transform(Matrix.Rotation(math.pi,4,'Z')); out(o,'snowcat',36000)
# виды сверху и сбоку для разметки
sc=bpy.context.scene
