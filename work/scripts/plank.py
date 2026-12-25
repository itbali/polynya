"""blender -b --factory-startup -P work/scripts/plank.py — доски баррикады: 3 целые и 2 обломка с расщепом → game/models/plank.glb (w0..w2, h0, h1) + P_plank_*.jpg"""
import bpy,bmesh,math,random,os,sys; from mathutils import Vector as V,Matrix; R=os.path.abspath(os.path.dirname(__file__)+'/../..'); random.seed(11)
sys.path.append(R+'/work/ml/env/lib/python3.13/site-packages'); from PIL import Image; import numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; HH,TH=.2,.045
def mat(n,wood):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord')
    def noise(s,d,v=None): q=N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=s; q.inputs['Detail'].default_value=d; L.new(v or tc.outputs['Object'],q.inputs[0]); return q.outputs[0]
    def ramp(x,a,ca,c,cc): q=N.new('ShaderNodeValToRGB'); e=q.color_ramp.elements; e[0].position=a; e[0].color=(*ca,1); e[1].position=c; e[1].color=(*cc,1); L.new(x,q.inputs[0]); return q.outputs[0]
    def mix(t,k,a,c): q=N.new('ShaderNodeMixRGB'); q.blend_type=t; (L.new(k,q.inputs[0]) if not isinstance(k,float) else setattr(q.inputs[0],'default_value',k)); L.new(a,q.inputs[1]); L.new(c,q.inputs[2]); return q.outputs[0]
    if wood:
        uv=N.new('ShaderNodeUVMap'); uv.uv_map='src'; t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{R}/work/tex/rough_wood/diff.jpg',check_existing=True); L.new(uv.outputs[0],t.inputs[0]); va=N.new('ShaderNodeVertexColor'); va.layer_name='tone'
        mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.2,12,14); L.new(tc.outputs['Object'],mp.inputs[0]); g=noise(3.2,8,mp.outputs[0])
        c=mix('MULTIPLY',1.0,t.outputs[0],va.outputs[0]); c=mix('MULTIPLY',.75,c,ramp(g,.34,(.30,.26,.22),.60,(1.08,1.05,1.0))); c=mix('MULTIPLY',.6,c,ramp(noise(2.6,7),.36,(.42,.38,.34),.60,(1.05,1.04,1.02)))
        at=N.new('ShaderNodeUVMap'); at.uv_map='end'; raw=N.new('ShaderNodeSeparateXYZ'); L.new(at.outputs[0],raw.inputs[0]); fresh=N.new('ShaderNodeRGB'); fresh.outputs[0].default_value=(.62,.40,.20,1); f2=mix('MULTIPLY',.8,fresh.outputs[0],ramp(g,.35,(.45,.36,.28),.62,(1.15,1.1,1.05))); ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; L.new(g,ad.inputs[0]); ad.inputs[1].default_value=1.9; ad.inputs[2].default_value=-.95; a2=N.new('ShaderNodeMath'); a2.operation='ADD'; L.new(raw.outputs[0],a2.inputs[0]); L.new(ad.outputs[0],a2.inputs[1]); mr=N.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; L.new(a2.outputs[0],mr.inputs[0]); mr.inputs[1].default_value=.35; mr.inputs[2].default_value=.75; mx=N.new('ShaderNodeMath'); mx.operation='MAXIMUM'; L.new(mr.outputs[0],mx.inputs[0]); L.new(raw.outputs[1],mx.inputs[1]); c=mix('MIX',mx.outputs[0],c,f2)
        L.new(c,b.inputs['Base Color']); nn=N.new('ShaderNodeTexImage'); nn.image=bpy.data.images.load(f'{R}/work/tex/rough_wood/nor.jpg',check_existing=True); nn.image.colorspace_settings.name='Non-Color'; L.new(uv.outputs[0],nn.inputs[0]); nm=N.new('ShaderNodeNormalMap'); nm.uv_map='src'; nm.inputs[0].default_value=1.5; L.new(nn.outputs[0],nm.inputs[1])
        bm=N.new('ShaderNodeBump'); bm.inputs['Strength'].default_value=.7; bm.inputs['Distance'].default_value=.004; L.new(g,bm.inputs['Height']); L.new(nm.outputs[0],bm.inputs['Normal']); L.new(bm.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.82
    else: L.new(ramp(noise(60,8),.4,(.09,.085,.08),.62,(.22,.09,.035)),b.inputs['Base Color']); b.inputs['Roughness'].default_value=.5
    return m
MW,MM=mat('w',True),mat('m',False); OB=[]
def plank(k,L_,split,nails):
    """split — концы с расщепом (−1 левый, +1 правый)"""
    def end(s): 
        n=13 if s in split else 5; o=[]
        for i in range(n): z=-HH/2+HH*i/(n-1); j=(random.uniform(-.02,.13) if i%2 else random.uniform(-.13,-.02)) if s in split else random.uniform(-.006,.006); o.append((s*(L_/2+j),z))
        return o
    bow=random.uniform(-.006,.006); top=[(-L_/2+L_*i/12,HH/2+random.uniform(-.004,.003)) for i in range(1,12)]; bot=[(-L_/2+L_*i/12,-HH/2+random.uniform(-.003,.004)) for i in range(1,12)]
    out=end(1)+top[::-1]+end(-1)[::-1]+bot; bm=bmesh.new(); F=[bm.verts.new((x,-TH/2+bow*math.cos(x),z)) for x,z in out]; B=[bm.verts.new((x*(1 if abs(x)<L_/2-.14 else random.uniform(.985,1.0)),TH/2+bow*math.cos(x),z)) for x,z in out]
    f=bm.faces.new(F); g=bm.faces.new(B[::-1]); n=len(F); sd=[bm.faces.new((F[(i+1)%n],F[i],B[i],B[(i+1)%n])) for i in range(n)]; bmesh.ops.triangulate(bm,faces=[f,g],quad_method='BEAUTY',ngon_method='EAR_CLIP'); bm.normal_update()
    if sum(q.normal.y*q.calc_area() for q in bm.faces if q.calc_center_median().y<-TH*.4)>0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    me=bpy.data.meshes.new(f'p{k}'); bm.to_mesh(me); o=bpy.data.objects.new(f'p{k}',me); sc.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True)
    md=o.modifiers.new('b','BEVEL') if not split else None
    if md: md.width=.0035; md.segments=1; md.limit_method='ANGLE'; md.angle_limit=math.radians(50); bpy.ops.object.modifier_apply(modifier='b')
    me=o.data; me.uv_layers.new(name='src'); me.uv_layers.new(name='end'); vc=me.color_attributes.new('tone','FLOAT_COLOR','CORNER'); off=(random.random(),random.random()); t=random.uniform(.80,1.12); me.materials.append(MW)
    for p in me.polygons:
        n=max(range(3),key=lambda i:abs(p.normal[i])); a=2 if n==1 else 1
        for li in p.loop_indices:
            c=me.vertices[me.loops[li].vertex_index].co; me.uv_layers['src'].data[li].uv=(c[a]/.9+off[0]+(n*.21),c.x/.9+off[1]); vc.data[li].color=(t,t*.985,t*.95,1)
            r=((split[0]*c.x-(L_/2-.13))/.11) if split else -9
            me.uv_layers['end'].data[li].uv=(r,.5 if abs(p.normal.x)>.6 else 0)
    P=[o]
    for (x,z) in nails:
        bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=random.uniform(.0085,.0105),depth=.007); q=bpy.context.object; q.data.transform(Matrix.Translation((x,-TH/2-.0025+bow*math.cos(x),z))@Matrix.Rotation(math.pi/2+random.uniform(-.2,.2),4,'X')); q.data.uv_layers[0].name='src'; q.data.uv_layers.new(name='end'); q.data.color_attributes.new('tone','FLOAT_COLOR','CORNER')
        q.data.materials.append(MM); P.append(q)
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in P]; bpy.context.view_layer.objects.active=o; bpy.ops.object.join(); o=bpy.context.object; o.data.transform(Matrix.Translation((0,0,k*.5))); OB.append(o)
nl=lambda L_,ss:[(s*(L_/2-random.uniform(.10,.19)),z+random.uniform(-.015,.015)) for s in ss for z in(-.05,.05)]
for k in range(3): plank(k,2.35,(),nl(2.35,(-1,1)))
plank(3,1.18,(1,),nl(1.18,(-1,))); plank(4,1.18,(-1,),nl(1.18,(1,)))
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in OB]; bpy.context.view_layer.objects.active=OB[0]; bpy.ops.object.join(); o=bpy.context.object; me=o.data; print('TRIS',sum(len(p.vertices)-2 for p in me.polygons)/5)
bk=me.uv_layers.new(name='bake'); me.uv_layers.active=bk; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.003,area_weight=0); bpy.ops.object.mode_set(mode='OBJECT')
sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.render.bake.margin=6; sc.render.bake.use_pass_direct=sc.render.bake.use_pass_indirect=False; w=bpy.data.worlds.new('w'); sc.world=w; w.light_settings.distance=.06; S=2048
def bake(ty,cs):
    im=bpy.data.images.new(ty,S,S); im.colorspace_settings.name=cs
    for m in me.materials: n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; [setattr(q,'select',False) for q in m.node_tree.nodes]; n.select=True; m.node_tree.nodes.active=n
    for u in me.uv_layers: u.active_render=(u.name=='bake')
    bpy.ops.object.bake(type=ty,**({'pass_filter':{'COLOR'}} if ty=='DIFFUSE' else {})); a=np.empty(S*S*4,np.float32); im.pixels.foreach_get(a); return a.reshape(S,S,4)[::-1,:,:3].copy()
D=bake('DIFFUSE','sRGB'); N_=bake('NORMAL','Non-Color'); A=np.clip(bake('AO','Non-Color')[...,0],0,1); Ro=bake('ROUGHNESS','Non-Color')[...,0]; print('mean',D.mean((0,1)))
D=np.clip(D*(.5+.5*A[...,None])*np.array([1.35,1.28,1.18]),0,1); PT=f'{R}/game/tex/props/P_plank_'; sv=lambda a,n:Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8')).resize((1024,1024),Image.LANCZOS).save(PT+n+'.jpg',quality=93); sv(D,'diff'); sv(N_,'nor'); sv(np.stack([A,Ro,np.zeros_like(A)],-1),'arm')
[me.uv_layers.remove(me.uv_layers[n]) for n in('src','end')]; [me.color_attributes.remove(c) for c in list(me.color_attributes)]; me.materials.clear(); m=bpy.data.materials.new('P_plank'); me.materials.append(m); [setattr(p,'material_index',0) for p in me.polygons]; out=[]
for k,n in enumerate(('w0','w1','w2','h0','h1')):
    q=o.copy(); q.data=me.copy(); q.name=n; sc.collection.objects.link(q); b=bmesh.new(); b.from_mesh(q.data); bmesh.ops.delete(b,geom=[f for f in b.faces if round(f.calc_center_median().z/.5)!=k],context='FACES'); b.to_mesh(q.data); q.data.transform(Matrix.Translation((0,0,-k*.5))); out.append(q)
bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in out]; bpy.context.view_layer.objects.active=out[0]
bpy.ops.export_scene.gltf(filepath=f'{R}/game/models/plank.glb',export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_materials='EXPORT',export_image_format='NONE',export_tangents=True,export_animations=False); print('OK plank')
