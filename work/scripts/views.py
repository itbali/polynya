"""blender -b --factory-startup -P work/scripts/views.py -- <вид> [размер] — плоские виды подробной сетки (цвет+мягкое затенение) и карты глубины: work/detail/<вид>/<угол>.png/.npz"""
import bpy,sys,os,math,json,time,numpy as np
from mathutils import Vector as V
ROOT=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+''; sys.path.insert(0,ROOT+'/work/scripts'); sys.path.append(ROOT+'/work/ml/env/lib/python3.13/site-packages')
argv=sys.argv[sys.argv.index('--')+1:]; K=argv[0]; S=int(argv[1]) if len(argv)>1 else 1280
import low; from detail_cfg import VIEWS
import rigs; C=rigs.R[K]; t=time.time(); hi=low.hi_mesh(K,C); O=f'{ROOT}/work/detail/{K}'; os.makedirs(O,exist_ok=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=12; sc.cycles.use_denoising=False; sc.view_settings.view_transform='Raw'; sc.render.resolution_x=sc.render.resolution_y=S; sc.render.film_transparent=False
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.5,.5,1)
m=bpy.data.materials.new('m'); m.use_nodes=True; nt=m.node_tree; hi.data.materials.append(m); N=nt.nodes; out=N['Material Output']; at=N.new('ShaderNodeVertexColor'); at.layer_name='c'; ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=C['h']*.12; ao.samples=8
geo=N.new('ShaderNodeNewGeometry'); vt=N.new('ShaderNodeVectorTransform'); vt.vector_type='NORMAL'; vt.convert_from='WORLD'; vt.convert_to='CAMERA'; nt.links.new(geo.outputs['Normal'],vt.inputs[0])
dt=N.new('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; nt.links.new(vt.outputs[0],dt.inputs[0]); dt.inputs[1].default_value=(-.25,.45,-.86)
mp=N.new('ShaderNodeMapRange'); mp.inputs[1].default_value=0; mp.inputs[2].default_value=1; mp.inputs[3].default_value=.62; mp.inputs[4].default_value=1.05; nt.links.new(dt.outputs['Value'],mp.inputs[0])
a2=N.new('ShaderNodeMapRange'); a2.inputs[3].default_value=.45; a2.inputs[4].default_value=1; nt.links.new(ao.outputs['AO'],a2.inputs[0]); mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; nt.links.new(mp.outputs[0],mu.inputs[0]); nt.links.new(a2.outputs[0],mu.inputs[1])
g=C.get('grade',{}); vm=N.new('ShaderNodeVectorMath'); vm.operation='SCALE'; nt.links.new(at.outputs[0],vm.inputs[0]); mm=N.new('ShaderNodeMath'); mm.operation='MULTIPLY'; mm.inputs[1].default_value=VIEWS[K].get('gain',1.25); nt.links.new(mu.outputs[0],mm.inputs[0]); nt.links.new(mm.outputs[0],vm.inputs['Scale']); em=N.new('ShaderNodeEmission'); nt.links.new(vm.outputs[0],em.inputs[0]); nt.links.new(em.outputs[0],out.inputs[0])
X=np.array([v.co for v in hi.data.vertices]); from mathutils.bvhtree import BVHTree
co=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(co); sc.camera=co; co.data.type='ORTHO'; sc.render.use_compositing=False; vl=bpy.context.view_layer; vl.use_pass_z=True; J={}
for nm,az,el,zr in VIEWS[K]['v']:
    a,e=math.radians(az),math.radians(el); d=np.array([math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)]); f=-d; r=np.cross(f,[0,0,1] if abs(el)<80 else [-math.sin(a)*0,1,0] ); r/=np.linalg.norm(r); u=np.cross(r,f)
    q=X if zr is None else X[(X[:,2]>zr[0])&(X[:,2]<zr[1])]; px,py=q@r,q@u; c=((px.min()+px.max())/2,(py.min()+py.max())/2); sz=max(np.ptp(px),np.ptp(py))*1.06
    P=V((r*c[0]+u*c[1]+d*30).tolist()); from mathutils import Matrix as M; co.matrix_world=M(((r[0],u[0],d[0],P[0]),(r[1],u[1],d[1],P[1]),(r[2],u[2],d[2],P[2]),(0,0,0,1))); co.data.ortho_scale=sz; co.data.clip_end=100
    sc.render.image_settings.file_format='PNG'; sc.render.filepath=f'{O}/{nm}.png'; bpy.ops.render.render(write_still=True)
    J[nm]=dict(r=r.tolist(),u=u.tolist(),d=d.tolist(),c=[float(x) for x in c],s=float(sz)); print('VIEW',K,nm,round(sz,2),round(time.time()-t,1),flush=True)
json.dump(J,open(f'{O}/views.json','w'))
