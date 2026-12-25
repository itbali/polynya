# быстрый просмотр машин без сборки зоны: blender -b -P work/thru/carview.py
import sys,os,math,random; sys.path.insert(0,'work/scripts'); sys.argv=['x','--']
import bpy; from mathutils import Vector
import town; from kit import *
bpy.ops.wm.read_factory_settings(use_empty=True); Z=Zone('T'); r=random.Random(1); O=1700
for (x,y,a,c) in ((-14,-29.8,95,'toy_b'),(-6.4,-31.0,88,'tw_w')): town.tcar(Z,x,y,a,c,r)
for i in range(-46,4): 
    for j in range(-74,-50): Z.face([(O+u*.5,v*.5,town.H(u*.5,v*.5)) for u,v in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))],'snow',smooth=True)
b=Z.b; mats=[]; me=bpy.data.meshes.new('m'); me.from_pydata(b.v,[],b.f)
C=dict(toy_b=(.03,.12,.45),tw_w=(.7,.7,.66),black=(.01,.01,.01),lens_dark=(.01,.012,.015),rubber=(.02,.02,.02),steel_grey=(.35,.36,.38),chrome=(.7,.7,.72),snow=(.8,.85,.9),toy_y=(.8,.45,.05),steel_red=(.45,.03,.03))
for m in b.m:
    if m not in mats: mats.append(m); k=bpy.data.materials.new(m); k.use_nodes=True; n=k.node_tree.nodes['Principled BSDF']; n.inputs['Base Color'].default_value=(*C.get(m,(1,0,1)),1); n.inputs['Roughness'].default_value=.5; me.materials.append(k)
me.polygons.foreach_set('material_index',[mats.index(m) for m in b.m]); me.polygons.foreach_set('use_smooth',b.sm)
o=bpy.data.objects.new('m',me); S=bpy.context.scene; S.collection.objects.link(o)
for k in mats: 0
for m in me.materials: m.use_backface_culling=True
l=bpy.data.lights.new('s','SUN'); l.energy=2.5; q=bpy.data.objects.new('s',l); q.rotation_euler=(.8,.3,.6); S.collection.objects.link(q); w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.4,.5,1)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; cam.angle=math.radians(55)
S.render.engine='BLENDER_EEVEE'; S.render.resolution_x=800; S.render.resolution_y=500
for n,e,t in (('a',(-10.6,-26.6,1.9),(-14,-29.8,.8)),('b',(-17.6,-26.8,1.8),(-14,-29.8,.8)),('c',(-2.6,-32.2,1.5),(-6.4,-31,.7)),('d',(-9.8,-29.6,1.4),(-6.4,-31,.7)),('e',(-14.5,-27.6,1.0),(-14.5,-29.8,.7)),('f',(-6.4,-27.6,3.4),(-6.4,-31,.7))):
    co.location=(O+e[0],e[1],e[2]); co.rotation_euler=(Vector((t[0]-e[0],t[1]-e[1],t[2]-e[2]))).to_track_quat('-Z','Y').to_euler(); S.render.filepath=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+f'/work/shots/cv_{n}.png'; bpy.ops.render.render(write_still=True)
