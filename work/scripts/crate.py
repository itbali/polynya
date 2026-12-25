"""blender -b --factory-startup -P work/scripts/crate.py — ящик с припасами: доски+рама+уголки+трафарет → запечённая текстура, game/models/crate.glb"""
import bpy,math,random,sys,os; from mathutils import Vector as V,Matrix; R=os.path.abspath(os.path.dirname(__file__)+'/../..'); random.seed(7)
sys.path.append(R+'/work/ml/env/lib/python3.13/site-packages'); from PIL import Image,ImageDraw,ImageFont,ImageFilter; import numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; S=.8; H=.4
# трафарет
f=lambda n,s:ImageFont.truetype(f'{R}/game/fonts/{n}.ttf',s); I=Image.new('L',(1024,1024),0); d=ImageDraw.Draw(I)
def ct(y,t,fo): w=d.textlength(t,font=fo); d.text(((1024-w)/2,y),t,font=fo,fill=255)
ct(262,'ПРИПАСЫ',f('Russo',146)); ct(436,'ПОЛЫНЬЯ-4',f('Russo',76)); ct(524,'ИНВ. 0417-К',f('Russo',48)); d.rectangle((180,236,844,242),fill=255); d.rectangle((180,424,844,430),fill=255)
for x in(300,680): d.polygon([(x,690),(x+44,620),(x+88,690)],fill=255); d.rectangle((x+32,690,x+56,760),fill=255)
d.rectangle((280,772,790,784),fill=255); I.save(f'{R}/work/tex/crate_stencil.png')
def mat(n,wood=True):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']
    if wood:
        uv=N.new('ShaderNodeUVMap'); uv.uv_map='src'; t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{R}/work/tex/rough_wood/diff.jpg',check_existing=True); L.new(uv.outputs[0],t.inputs[0])
        hs=N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=1.25; L.new(t.outputs[0],hs.inputs['Color']); va=N.new('ShaderNodeVertexColor'); va.layer_name='tone'; mu=N.new('ShaderNodeMixRGB'); mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; L.new(hs.outputs[0],mu.inputs[1]); L.new(va.outputs[0],mu.inputs[2]); c=mu.outputs[0]
        # трафарет по боковым граням
        u2=N.new('ShaderNodeUVMap'); u2.uv_map='st'; s=N.new('ShaderNodeTexImage'); s.image=bpy.data.images.load(f'{R}/work/tex/crate_stencil.png',check_existing=True); s.extension='CLIP'; s.image.colorspace_settings.name='Non-Color'; L.new(u2.outputs[0],s.inputs[0])
        ns=N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=38; ns.inputs['Detail'].default_value=6; tc=N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'],ns.inputs[0]); rp=N.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position=.27; rp.color_ramp.elements[1].position=.40; L.new(ns.outputs[0],rp.inputs[0]); ml=N.new('ShaderNodeMath'); ml.operation='MULTIPLY'; L.new(s.outputs[0],ml.inputs[0]); L.new(rp.outputs[0],ml.inputs[1]); m2=N.new('ShaderNodeMath'); m2.operation='MULTIPLY'; m2.inputs[1].default_value=.97; L.new(ml.outputs[0],m2.inputs[0])
        mx=N.new('ShaderNodeMixRGB'); mx.inputs[2].default_value=(.012,.018,.026,1); L.new(m2.outputs[0],mx.inputs[0]); L.new(c,mx.inputs[1]); L.new(mx.outputs[0],b.inputs['Base Color'])
        nn=N.new('ShaderNodeTexImage'); nn.image=bpy.data.images.load(f'{R}/work/tex/rough_wood/nor.jpg',check_existing=True); nn.image.colorspace_settings.name='Non-Color'; L.new(uv.outputs[0],nn.inputs[0]); nm=N.new('ShaderNodeNormalMap'); nm.uv_map='src'; nm.inputs[0].default_value=1.3; L.new(nn.outputs[0],nm.inputs[1]); L.new(nm.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.78
    else:
        ns=N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=30; ns.inputs['Detail'].default_value=8; rp=N.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position=.42; rp.color_ramp.elements[0].color=(.075,.085,.095,1); rp.color_ramp.elements[1].position=.66; rp.color_ramp.elements[1].color=(.17,.10,.06,1); tc=N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'],ns.inputs[0]); L.new(ns.outputs[0],rp.inputs[0]); L.new(rp.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.42
    return m
MW,MM=mat('w'),mat('m',False); obs=[]
def box(c,s,M=Matrix(),m=MW,bev=.004,tone=None):
    """s — размеры; длинная сторона вдоль волокон"""
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; me=o.data; s=V(s)
    for v in me.vertices: v.co=V((v.co.x*s.x,v.co.y*s.y,v.co.z*s.z))
    if bev: md=o.modifiers.new('b','BEVEL'); md.width=bev; md.segments=1; bpy.ops.object.modifier_apply(modifier='b')
    me.uv_layers[0].name='src'; ax=max(range(3),key=lambda i:s[i]); off=(random.random(),random.random()); t=tone or random.uniform(.72,1.12); vc=me.color_attributes.new('tone','BYTE_COLOR','CORNER')
    for p in me.polygons:
        n=max(range(3),key=lambda i:abs(p.normal[i])); a=[i for i in range(3) if i!=n]; 
        if ax in a: a=[ax]+[i for i in a if i!=ax]
        for li in p.loop_indices: co=me.vertices[me.loops[li].vertex_index].co; me.uv_layers['src'].data[li].uv=(co[a[1]]/.9+off[1],co[a[0]]/.9+off[0]); vc.data[li].color=(t,t*random.uniform(.985,1.0),t*.985,1)
    o.data.transform(M@Matrix.Translation(V(c))); me.materials.append(m); obs.append(o); return o
fb=.09; th=.022; inn=H-th
FACES=[(Matrix.Rotation(math.radians(a),4,'Z'),True) for a in(0,90,180,270)]+[(Matrix.Rotation(math.radians(-90),4,'X'),False),(Matrix.Rotation(math.radians(90),4,'X'),False)]
for k,(M,side) in enumerate(FACES):   # каждая грань строится как −Y
    q_=(H-th-.0005)/H; M=M@Matrix.Diagonal((q_ if k in(1,3) else 1,1,q_ if side else 1,1)); n=5; w=(S-.03)/n
    for i in range(n): box((-S/2+.015+w*(i+.5),-(H-th*1.5),0),(w-.006,th,S-.04),M,bev=.003,tone=random.uniform(.66,.96))
    for sx in(-1,1): box((sx*(H-fb/2),-(H-th/2),0),(fb,th,S-2*fb-.004),M,tone=random.uniform(.95,1.2))
    for sz in(-1,1): box((0,-(H-th/2),sz*(H-fb/2)),(S-.004,th,fb),M,tone=random.uniform(.95,1.2))
    if k in(1,3): L_=(S-2*fb)*math.sqrt(2)-.07; box((0,0,0),(fb*.9,th*.8,L_),M@Matrix.Translation((0,-(H-th*.55),0))@Matrix.Rotation(math.radians(45),4,'Y'),tone=1.06)
    for sx in(-1,1):
        for sz in(-1,1):
            box((sx*(H-.045),-(H+.0015),sz*(H-.006)),(.09,.004,.030),M,MM,.001); box((sx*(H-.006),-(H+.0015),sz*(H-.045)),(.030,.004,.09),M,MM,.001)
            for (a,b_) in((.07,.02),(.02,.07)): bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=5,radius=.007); o=bpy.context.object; o.data.uv_layers[0].name='src'; o.data.color_attributes.new('tone','BYTE_COLOR','CORNER'); o.data.transform(M@Matrix.Translation((sx*(H-a),-(H+.003),sz*(H-b_)))@Matrix.Diagonal((1,.5,1,1))); o.data.materials.append(MM); obs.append(o)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.join(); o=bpy.context.object; me=o.data; print('tris',sum(len(p.vertices)-2 for p in me.polygons))
st=me.uv_layers.new(name='st')
for p in me.polygons:
    for li in p.loop_indices:
        c=me.vertices[me.loops[li].vertex_index].co
        if abs(p.normal.y)>.7 and abs(c.y)>H-.06: st.data[li].uv=((c.x*(1 if p.normal.y<0 else -1))/S+.5,c.z/S+.5)
        else: st.data[li].uv=(-1,-1)
bk=me.uv_layers.new(name='bake'); me.uv_layers.active=bk; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0025,area_weight=0); bpy.ops.object.mode_set(mode='OBJECT')
sc.render.engine='CYCLES'; sc.cycles.samples=48; sc.render.bake.margin=6; sc.render.bake.use_pass_direct=sc.render.bake.use_pass_indirect=False
w=bpy.data.worlds.new('w'); sc.world=w; w.light_settings.distance=.25
def bake(ty,cs):
    im=bpy.data.images.new(ty,1024,1024); im.colorspace_settings.name=cs
    for m in me.materials: n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; n.select=True; m.node_tree.nodes.active=n
    for u in me.uv_layers: u.active_render=(u.name=='bake')
    bpy.ops.object.bake(type=ty,**({'pass_filter':{'COLOR'}} if ty=='DIFFUSE' else {})); a=np.empty(1024*1024*4,np.float32); im.pixels.foreach_get(a); return a.reshape(1024,1024,4)[::-1,:,:3].copy()
D=bake('DIFFUSE','sRGB'); N_=bake('NORMAL','Non-Color'); A=bake('AO','Non-Color')[...,0]; Ro=bake('ROUGHNESS','Non-Color')[...,0]
A=np.clip(A,0,1); D=np.clip(D*(.45+.55*A[...,None])*np.array([1.42,1.33,1.2]),0,1); P=f'{R}/game/tex/props/P_supply_crate_'; sv=lambda a,n:Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8')).save(P+n+'.jpg',quality=92); sv(D,'diff'); sv(N_,'nor'); sv(np.stack([A,Ro,np.zeros_like(A)],-1),'arm'); print('mean',D.mean((0,1)))
for n in('src','st'): me.uv_layers.remove(me.uv_layers[n])
[me.color_attributes.remove(c) for c in list(me.color_attributes)]; me.materials.clear(); m=bpy.data.materials.new('P_supply_crate'); m.use_nodes=True; me.materials.append(m); [setattr(p,'material_index',0) for p in me.polygons]
me.transform(Matrix.Translation((0,0,H))); bpy.ops.export_scene.gltf(filepath=f'{R}/game/models/crate.glb',export_format='GLB',export_yup=True,export_apply=True,export_materials='EXPORT',export_image_format='NONE',export_tangents=True,export_animations=False); print('OK crate')
b=m.node_tree.nodes['Principled BSDF']; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(P+'diff.jpg'); m.node_tree.links.new(t.outputs[0],b.inputs[0]); nt=m.node_tree.nodes.new('ShaderNodeTexImage'); nt.image=bpy.data.images.load(P+'nor.jpg'); nt.image.colorspace_settings.name='Non-Color'; nm=m.node_tree.nodes.new('ShaderNodeNormalMap'); m.node_tree.links.new(nt.outputs[0],nm.inputs[1]); m.node_tree.links.new(nm.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.75
w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.4,.45,1); l=bpy.data.lights.new('s','AREA'); l.energy=60; l.size=1; lo=bpy.data.objects.new('s',l); lo.location=(1.4,-1.8,2.2); lo.rotation_euler=(V((0,0,.4))-lo.location).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(lo); c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c; c.location=(1.3,-1.7,1.35); c.rotation_euler=(V((0,0,.38))-c.location).to_track_quat('-Z','Y').to_euler(); sc.render.resolution_x=900; sc.render.resolution_y=800; sc.cycles.use_denoising=True; sc.view_settings.view_transform='AgX'; sc.render.filepath=f'{R}/work/shots/crate.png'; bpy.ops.render.render(write_still=True)
