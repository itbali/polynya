"""blender -b --factory-startup -P work/scripts/cat.py — вездеход: hi/cat3d.npz → work/models/snowcat (проп зоны ZX)"""
import sys,os,bpy,shutil; sys.path.append((__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+'/work/ml/env/lib/python3.13/site-packages')
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import low
R=low.ROOT; YAW=float(os.environ.get('YAW','180'))
o=low.build('cat3d',dict(h=3.1,tris=48000,yaw=YAW,cx='bb',tex=2048,charts=60,grade=dict(sat=1.05,gain=1.0,rough=1.0,metal=.8),bump=2.2))
D=R+'/work/models/snowcat'; os.makedirs(D+'/textures',exist_ok=True)
for k in ('diff','nor','arm'): shutil.copy(f'{R}/game/models/tex/en_cat3d_{k}.jpg',f'{D}/textures/snowcat_{k}.jpg'); shutil.copy(f'{R}/game/models/tex/en_cat3d_{k}.jpg',f'{R}/game/tex/props/P_snowcat_{k}.jpg'); os.remove(f'{R}/game/models/tex/en_cat3d_{k}.jpg')
m=bpy.data.materials.new('snowcat'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
for k,s in (('diff','Base Color'),('arm','Roughness')):
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{D}/textures/snowcat_{k}.jpg'); nt.links.new(t.outputs[0],b.inputs[s])
o.data.materials.clear(); o.data.materials.append(m); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
import numpy as np; v=np.array([x.co for x in o.data.vertices]); print('CAT bbox',v.min(0).round(2),v.max(0).round(2))
bpy.ops.export_scene.gltf(filepath=D+'/snowcat.gltf',use_selection=True,export_format='GLTF_SEPARATE',export_keep_originals=True)
# контрольные виды
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.render.resolution_x=900; sc.render.resolution_y=600; w=bpy.data.worlds.new('q'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.6,1); sc.view_settings.view_transform='AgX'
from mathutils import Vector; import math
l=bpy.data.lights.new('s','SUN'); l.energy=3; lo=bpy.data.objects.new('s',l); lo.rotation_euler=(.7,.3,.4); sc.collection.objects.link(lo); c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c; c.data.lens=45
for i,a in enumerate((-90,-50,0,-120)):
    a=math.radians(a); p=Vector((math.cos(a)*11,math.sin(a)*11,3.6)); c.location=p; c.rotation_euler=(Vector((0,0,1.3))-p).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{R}/work/shots/cat_{i}.png'; bpy.ops.render.render(write_still=True)
