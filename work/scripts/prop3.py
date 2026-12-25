"""blender -b --factory-startup -P work/scripts/prop3.py -- <имя…> — объём из work/ml/dec → проп зоны: work/models/<имя> + game/tex/props/P_<имя>_*.jpg; листы видов work/shots/p3_<имя>.jpg"""
import sys,os,bpy,shutil,math,numpy as np; sys.path.append((__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+'/work/ml/env/lib/python3.13/site-packages')
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import low
from mathutils import Vector
R=low.ROOT
C={'skull':dict(h=14,axis=1,tris=26000,tex=2048,charts=50,grade=dict(sat=.95,gain=1.0,rough=1.0,ao=1.3),bump=2.4),
 'coral_a':dict(h=1.9,tris=3200,tex=1024,charts=50,grade=dict(sat=1.15,gain=1.1,ao=1.2),bump=2),
 'coral_b':dict(h=1.5,tris=5200,tex=1024,charts=50,grade=dict(sat=1.15,gain=1.1,ao=1.2),bump=2),
 'tent':dict(h=2.7,tris=12000,tex=2048,charts=50,grade=dict(sat=1.05,gain=1.0,ao=1.2),bump=2.2),
 'heli':dict(h=15,axis=1,tris=34000,tex=2048,charts=70,grade=dict(sat=1.05,gain=1.0,ao=1.2),bump=2.0)}
for k in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); c=dict(yaw=180,cx='bb'); c.update(C[k]); o=low.build(k,c)
    D=f'{R}/work/models/{k}'; os.makedirs(D+'/textures',exist_ok=True)
    for t in ('diff','nor','arm'): s=f'{R}/game/models/tex/en_{k}_{t}.jpg'; shutil.copy(s,f'{D}/textures/{k}_{t}.jpg'); shutil.copy(s,f'{R}/game/tex/props/P_{k}_{t}.jpg'); os.remove(s)
    for t in ('emit',):
        if os.path.exists(f'{R}/game/models/tex/en_{k}_{t}.jpg'): os.remove(f'{R}/game/models/tex/en_{k}_{t}.jpg')
    m=bpy.data.materials.new(k); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    for t,s in (('diff','Base Color'),('arm','Roughness')): n=nt.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(f'{D}/textures/{k}_{t}.jpg'); nt.links.new(n.outputs[0],b.inputs[s])
    o.data.materials.clear(); o.data.materials.append(m); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    v=np.array([x.co for x in o.data.vertices]); mn,mx=v.min(0),v.max(0); print('PROP',k,'tris',len(o.data.polygons),mn.round(2),mx.round(2))
    bpy.ops.export_scene.gltf(filepath=f'{D}/{k}.gltf',use_selection=True,export_format='GLTF_SEPARATE',export_keep_originals=True)
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=20; sc.cycles.use_denoising=True; sc.render.resolution_x=640; sc.render.resolution_y=520; w=bpy.data.worlds.new('q'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.6,1); sc.view_settings.view_transform='Standard'
    l=bpy.data.lights.new('s','SUN'); l.energy=3; lo=bpy.data.objects.new('s',l); lo.rotation_euler=(.7,.3,.4); sc.collection.objects.link(lo); q=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(q); sc.camera=q; q.data.lens=45; S=float(np.linalg.norm(mx-mn)); O=Vector((0,0,float(mn[2]+mx[2])/2)); sc.render.image_settings.file_format='JPEG'
    for i,a in enumerate((90,30,-40,-90)): a=math.radians(a); p=O+Vector((math.cos(a),math.sin(a),.35))*S*1.45; q.location=p; q.rotation_euler=(O-p).to_track_quat('-Z','Y').to_euler(); q.data.clip_end=500; sc.render.filepath=f'{R}/work/shots/rig/p3_{k}_{i}.jpg'; bpy.ops.render.render(write_still=True)
