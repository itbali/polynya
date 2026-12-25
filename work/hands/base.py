import bpy,math,sys
from mathutils import Vector as V
f=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+'/work/hands/x/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend'
import glob; f=glob.glob((__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+'/work/hands/x/*/*.blend')[0]
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(f) as (a,b): b.objects=[n for n in a.objects if n.startswith('Hand') and 'Realistic' in n]
o=b.objects[0]; bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True)
o.parent=None; o.animation_data_clear(); bpy.context.view_layer.update(); print('MW',o.matrix_world,o.scale,o.rotation_euler)
o.modifiers[0].levels=o.modifiers[0].total_levels; bpy.ops.object.modifier_apply(modifier=o.modifiers[0].name); o.location=(0,0,0); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
xs=[v.co for v in o.data.vertices]; print('BB',[round(min(c[i] for c in xs),4) for i in range(3)],[round(max(c[i] for c in xs),4) for i in range(3)],len(xs),len(o.data.polygons)); print('MATS',[m and m.name for m in o.data.materials],[g.name for g in o.vertex_groups])
bpy.ops.wm.save_as_mainfile(filepath=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+'/work/hands/base.blend')
mn=V([min(c[i] for c in xs) for i in range(3)]); mx=V([max(c[i] for c in xs) for i in range(3)]); c=(mn+mx)/2
m=bpy.data.materials.new('m'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.55,.4,.32,1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.55; o.data.materials.clear(); o.data.materials.append(m)
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=24; s.cycles.use_denoising=True; s.render.resolution_x=900; s.render.resolution_y=900; s.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.6,1); w.node_tree.nodes['Background'].inputs[1].default_value=.5
l=bpy.data.lights.new('s','SUN'); l.energy=3; L=bpy.data.objects.new('s',l); L.rotation_euler=(.6,.5,.2); bpy.context.collection.objects.link(L)
# сетка-линейка 2 см
g=bpy.data.materials.new('g'); g.use_nodes=True; g.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(0,.6,1,1); g.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1
for nm,ax,(u,v) in(('front',1,(0,2)),('back',1,(0,2)),('side',0,(1,2))):
    k=[]; sgn=-1 if nm!='back' else 1
    for q in(u,v):
        r=1-(0 if q==u else 1); other=v if q==u else u; a=math.floor(mn[q]/.02)
        while a*.02<=mx[q]+.01:
            p0=V((0,0,0)); p0[q]=a*.02; p0[other]=mn[other]-.01; p1=p0.copy(); p1[other]=mx[other]+.01; p0[ax]=p1[ax]=(mn[ax]-.03) if sgn<0 else (mx[ax]+.03); d=p1-p0
            bpy.ops.mesh.primitive_cylinder_add(radius=.00022 if a%5 else .0005,depth=d.length,location=(p0+p1)/2,rotation=d.to_track_quat('Z','Y').to_euler()); bpy.context.object.data.materials.append(g); k.append(bpy.context.object); a+=1
    cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=max(mx-mn)*1.08; C=bpy.data.objects.new('c',cd); bpy.context.collection.objects.link(C); p=c.copy(); p[ax]+=sgn; C.location=p; C.rotation_euler=(c-p).to_track_quat('-Z','Z').to_euler(); s.camera=C; s.render.filepath=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+f'/work/hands/b_{nm}.png'; bpy.ops.render.render(write_still=True)
    for x in k: bpy.data.objects.remove(x)
