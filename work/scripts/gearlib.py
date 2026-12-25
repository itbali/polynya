"""Общие помощники моделей: примитивы, материалы, экспорт. Ствол смотрит в +Y Blender (−Z Godot)."""
import bpy,bmesh,math,json,sys,os
from mathutils import Vector,Matrix,Euler
ROOT=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+''; OUT=ROOT+'/game/models/'
MATS=json.load(open(ROOT+'/game/data/materials.json')); used={}
def V(*a): return Vector(a)
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(n): return bpy.data.materials.get(n) or bpy.data.materials.new(n)
def uvbox(o,tile):
    me=o.data; uv=me.uv_layers.active or me.uv_layers.new(name='UVMap'); M=o.matrix_world
    for p in me.polygons:
        n=p.normal; a=[abs(c) for c in n]
        for li in p.loop_indices:
            q=M@me.vertices[me.loops[li].vertex_index].co
            u=(q.x,q.y) if a[2]>=max(a[0],a[1]) else ((q.y,q.z) if a[0]>=a[1] else (q.x,q.z)); uv.data[li].uv=(u[0]/tile,u[1]/tile)
def fin(o,m,bev=0.0,smooth=True,seg=2):
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=0.6; bpy.ops.object.modifier_apply(modifier='b')
    o.data.materials.clear(); o.data.materials.append(mat(m)); uvbox(o,MATS[m].get('tile',.4))
    for p in o.data.polygons: p.use_smooth=smooth
    if smooth: bpy.ops.object.shade_smooth_by_angle(angle=0.7)
    o.select_set(False); return o
def box(c,s,m,rot=(0,0,0),bev=0.003): bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=rot); o=bpy.context.object; o.scale=s; return fin(o,m,bev)
def cyl(a,b,r,m,r2=None,n=24,bev=0.0015):
    a,b=V(*a),V(*b); d=b-a; bpy.ops.mesh.primitive_cone_add(vertices=n,radius1=r,radius2=r if r2 is None else r2,depth=d.length,location=(a+b)/2,rotation=d.to_track_quat('Z','Y').to_euler()); return fin(bpy.context.object,m,bev)
def tor(c,R,r,m,rot=(math.pi/2,0,0),n=32): bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=n,minor_segments=10,location=c,rotation=rot); return fin(bpy.context.object,m,0)
def sph(c,r,m,s=(1,1,1)): bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14,radius=r,location=c); o=bpy.context.object; o.scale=s; return fin(o,m,0)
def cable(pts,r,m):
    cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3; sp=cu.splines.new('NURBS'); sp.points.add(len(pts)-1); sp.use_endpoint_u=True; sp.order_u=4
    for i,p in enumerate(pts): sp.points[i].co=(*p,1)
    o=bpy.data.objects.new('c',cu); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.convert(target='MESH'); return fin(bpy.context.object,m,0)
def blob(caps,m,vox=0.0035,smooth=6,ratio=0.35):
    """объединение капсул → ремеш → сглаживание (перчатки, рукава)"""
    obs=[]
    for a,b,r0,r1 in caps:
        a,b=V(*a),V(*b); d=b-a
        if d.length>1e-5: bpy.ops.mesh.primitive_cone_add(vertices=20,radius1=r0,radius2=r1,depth=d.length,location=(a+b)/2,rotation=d.to_track_quat('Z','Y').to_euler()); obs.append(bpy.context.object)
        for p,r in((a,r0),(b,r1)): bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=r,location=p); obs.append(bpy.context.object)
    for o in obs:o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.join(); o=bpy.context.object; bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=vox; bpy.ops.object.modifier_apply(modifier='r'); s=o.modifiers.new('s','SMOOTH'); s.iterations=smooth; s.factor=.5; bpy.ops.object.modifier_apply(modifier='s'); d=o.modifiers.new('d','DECIMATE'); d.ratio=ratio; bpy.ops.object.modifier_apply(modifier='d')
    f=fin(o,m,0); 
    for p in f.data.polygons:p.use_smooth=True
    return f
def ph(model,pre,keep=None,scale=1.0,M=None,skip=()):
    """модель Poly Haven: оставить объекты по фильтру"""
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{ROOT}/work/models/{model}/{model}.gltf'); new=[o for o in bpy.data.objects if o not in before]; ks=[]
    for o in new:
        if o.type!='MESH' or (keep and not any(k in o.name for k in keep)) or any(k in o.name for k in skip): bpy.data.objects.remove(o); continue
        ks.append(o)
    for i,o in enumerate(ks):
        mw=o.matrix_world.copy(); o.parent=None; o.matrix_world=(M or Matrix())@Matrix.Scale(scale,4)@mw
        for j,s in enumerate(o.material_slots):
            m=s.material; b=m.name.split('.')[0]; k=f'P_{model}' if len([x for x in {q.material.name.split(".")[0] for ob in ks for q in ob.material_slots}])==1 else f'P_{model}_{b}'; k=k.replace(' ','_'); tx={}
            for nd in m.node_tree.nodes:
                if nd.type=='TEX_IMAGE' and nd.image:
                    f=os.path.basename(nd.image.filepath) or nd.image.name; l=f.lower(); t='diff' if 'diff' in l else 'nor' if 'nor' in l else 'arm' if ('arm' in l or 'rough' in l) else 'x'; tx[t]=f
            used[k]={'model':model,'tex':tx}; s.material=mat(k)
    return ks
def empty(n,p): o=bpy.data.objects.new(n,None); o.location=p; bpy.context.collection.objects.link(o); return o
def join(obs,name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    if len(obs)>1: bpy.ops.object.join()
    o=bpy.context.object; o.name=name; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); return o
def out(name,tris=None):
    ms=[o for o in bpy.data.objects if o.type=='MESH' and o.name not in('pump','slide','mag','trigger')]; join(ms,'body'); n=sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH')
    if tris and n>tris:
        o=bpy.data.objects['body']; bpy.context.view_layer.objects.active=o; d=o.modifiers.new('d','DECIMATE'); d.ratio=tris/n; bpy.ops.object.modifier_apply(modifier='d')
    bpy.ops.export_scene.gltf(filepath=OUT+name+'.glb',export_format='GLB',export_yup=True,export_apply=True,export_materials='EXPORT',export_image_format='NONE',export_tangents=True,export_animations=False); print('OK',name,n)
RZ=lambda d: Matrix.Rotation(math.radians(d),4,'Z')
def center(obs):
    mn=V(9,9,9); mx=-mn
    for o in obs:
        for c in o.bound_box: q=o.matrix_world@V(*c); mn=V(*map(min,mn,q)); mx=V(*map(max,mx,q))
    return mn,mx
def move(obs,d):
    for o in obs:o.matrix_world=Matrix.Translation(d)@o.matrix_world
