import bpy,sys,math; from mathutils import Vector as V
k=sys.argv[-2]; z=float(sys.argv[-1]); bpy.ops.wm.open_mainfile(filepath=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+f'/work/blend/en_{k}.blend'); sys.path.insert(0,(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+'/work/scripts'); sys.argv+=['--',k]
import rigs,heads; C=rigs.R[k]
if 'head' in C: heads.attach(bpy.data.objects[k],C['head'])
for m in bpy.data.materials:
    if not m.name.startswith('en_'): m.diffuse_color=(.02,.02,.025,1)
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='TEXTURE'; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='JPEG'
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=.42; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; sc.render.resolution_x=sc.render.resolution_y=700
for i,az in enumerate((0,40,90)):
    d=V((math.sin(math.radians(az)),math.cos(math.radians(az)),.05)).normalized(); co.location=V((0,.05,z))+d*5; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+f'/work/shots/rig/head_{k}_{i}.jpg'; bpy.ops.render.render(write_still=True)
