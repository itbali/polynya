import bpy,glob,numpy as np
f=glob.glob((__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+'/work/hands/x/**/human_base_meshes_bundle.blend',recursive=True)[0]
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(f) as (a,b): b.objects=[n for n in a.objects if n.startswith('Hand') and 'ealistic' in n]
for o in b.objects:
    bpy.context.collection.objects.link(o); print('ОБЪЕКТ',o.name,len(o.data.vertices),[(m.type,getattr(m,'total_levels',None),getattr(m,'render_levels',None)) for m in o.modifiers],[u.name for u in o.data.uv_layers])
o=b.objects[0]; m=[m for m in o.modifiers if m.type=='MULTIRES'][0]
for l in range(m.total_levels+1):
    m.levels=l; m.render_levels=l; bpy.context.view_layer.update(); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); print('уровень',l,len(e.data.vertices))
# развёртка картинкой
import math
uv=o.data.uv_layers[0].data; print('UV',min(u.uv.x for u in uv),max(u.uv.x for u in uv),min(u.uv.y for u in uv),max(u.uv.y for u in uv))
from mathutils import Vector as V
m.levels=m.total_levels; s=bpy.context.scene; s.render.engine='BLENDER_WORKBENCH'; s.display.shading.show_cavity=True; s.display.shading.cavity_type='BOTH'; s.render.resolution_x=s.render.resolution_y=1000
for p in o.data.polygons:p.use_smooth=True
for n,d,ce,sc in (('back',V((0,-1,0)),V((.01,0,-.10)),.21),('palm',V((0,1,0)),V((.01,0,-.10)),.21)):
    cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=sc; c=bpy.data.objects.new('c',cd); bpy.context.collection.objects.link(c); c.location=o.matrix_world.translation*0+ce+d; c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); s.camera=c; o.location=(0,0,0); s.render.filepath=f'hi_{n}.png'; bpy.ops.render.render(write_still=True)
