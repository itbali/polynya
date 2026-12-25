"""blender -b --factory-startup -P work/scripts/recorder.py — кассетный диктофон «Иней-4» → game/models/recorder.glb + P_recorder_{diff,nor,arm}.jpg. Лежит на спинке, низ лицевой панели — к −Y."""
import bpy,math,random,sys,os; from mathutils import Vector as V,Matrix; R=os.path.abspath(os.path.dirname(__file__)+'/../..'); random.seed(5)
sys.path.append(R+'/work/ml/env/lib/python3.13/site-packages'); from PIL import Image,ImageDraw,ImageFont,ImageFilter; import numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; W,D,H=.30,.21,.062; PX=7000; Z=Matrix.Translation
# надписи и бумажки: RGBA-слой, проекция сверху
I=Image.new('RGBA',(int(W*PX),int(D*PX)),(0,0,0,0)); d=ImageDraw.Draw(I); f=lambda n,s:ImageFont.truetype(f'{R}/game/fonts/{n}.ttf',int(s*PX)); P=lambda x,y:((x+W/2)*PX,(D/2-y)*PX)
def tx(x,y,t,s,c=(18,20,22,255),n='Russo',an='mm'): d.text(P(x,y),t,font=f(n,s),fill=c,anchor=an)
def rc(x0,y0,x1,y1,c): a,b=P(x0,y1),P(x1,y0); d.rectangle((*a,*b),fill=c)
tx(-.128,.0835,'ИНЕЙ-4',.0125,an='lm'); tx(-.0745,.0830,'КАССЕТНЫЙ ДИКТОФОН',.0048,(60,64,66,255),an='lm')
rc(.018,.0105,.128,.0165,(150,24,18,255))
for i,t in enumerate(('ЗАП','ПУСК','СТОП','<<','>>','ВЫБР')): tx(-.1165+i*.0466,-.0385,t,.0050)
tx(.1155,.0885,'ЗАПИСЬ',.0040); tx(.035,.0885,'УРОВЕНЬ',.0040); tx(.073,-.0045,'СДЕЛАНО В СССР · ТУ 25-04',.0032,(70,74,76,255),an='mm')
# малярный скотч с пометкой от руки
s=Image.new('RGBA',(int(.082*PX),int(.017*PX)),(0,0,0,0)); q=ImageDraw.Draw(s); w_,h_=s.size; pts=[(random.uniform(0,9),y) for y in range(0,h_,14)]+[(w_-random.uniform(1,10),y) for y in range(h_,0,-14)]; q.polygon(pts,fill=(214,196,142,255))
for i in range(260): x=random.randrange(w_); q.line((x,0,x+random.randint(-6,6),h_),fill=(200,180,124,60))
q.text((w_/2,h_/2),'НЕ СТИРАТЬ!',font=f('PTN',.0125),fill=(28,38,96,255),anchor='mm'); s=s.rotate(2.6,expand=True,resample=Image.BICUBIC); I.alpha_composite(s,(int(P(-.128,.0)[0]),int(P(0,-.0085)[1])))
os.makedirs(R+'/work/tex',exist_ok=True); I.save(f'{R}/work/tex/recorder.png')
def mat(n,c,ro,me=0,wear=.0,wc=(.42,.42,.42),wm=.0,grain=0,dec=False,dirt=.5):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; N.clear(); O=N.new('ShaderNodeOutputMaterial'); E=N.new('ShaderNodeEmission'); L.new(E.outputs[0],O.inputs[0])
    def rgb(c): q=N.new('ShaderNodeRGB'); q.outputs[0].default_value=(*c,1); return q.outputs[0]
    def M(op,a,b=None):
        q=N.new('ShaderNodeMath'); q.operation=op
        for i,x in enumerate((a,b)):
            if x is None: continue
            if isinstance(x,(int,float)): q.inputs[i].default_value=x
            else: L.new(x,q.inputs[i])
        return q.outputs[0]
    def ss(x,a,b): q=N.new('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP'; L.new(x,q.inputs[0]); q.inputs[1].default_value=a; q.inputs[2].default_value=b; return q.outputs[0]
    def mix(k,a,b,t='MIX'): q=N.new('ShaderNodeMixRGB'); q.blend_type=t; (L.new(k,q.inputs[0]) if not isinstance(k,(int,float)) else setattr(q.inputs[0],'default_value',k)); L.new(a,q.inputs[1]); L.new(b,q.inputs[2]); return q.outputs[0]
    tc=N.new('ShaderNodeTexCoord').outputs['Object']
    def noise(s,det=8,v=tc): q=N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=s; q.inputs['Detail'].default_value=det; L.new(v,q.inputs[0]); return q.outputs[0]
    mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,40,1); L.new(tc,mp.inputs[0]); n1,n2,br=noise(22),noise(240,6),noise(60,4,mp.outputs[0])
    bv=N.new('ShaderNodeBevel'); bv.samples=8; bv.inputs[0].default_value=.0016; ge=N.new('ShaderNodeNewGeometry'); dt=N.new('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; L.new(bv.outputs[0],dt.inputs[0]); L.new(ge.outputs['Normal'],dt.inputs[1]); edge=ss(M('SUBTRACT',1,dt.outputs['Value']),.02,.25)
    k=ss(M('ADD',M('MULTIPLY',edge,wear),M('MULTIPLY',M('SUBTRACT',n1,.5),.9)),.30,.42) if wear else None
    col=mix(1,rgb(c),mix(ss(n1,.3,.72),rgb((.80,.80,.80)),rgb((1.1,1.1,1.09))),'MULTIPLY'); hg=M('MULTIPLY',n2,.25)
    if grain: col=mix(M('MULTIPLY',ss(br,.35,.7),.35),col,rgb([x*.55 for x in c])); hg=M('MULTIPLY',br,.5)
    if k: col=mix(k,col,rgb(wc))
    if dec:
        uv=N.new('ShaderNodeUVMap'); uv.uv_map='st'; t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{R}/work/tex/recorder.png',check_existing=True); t.extension='CLIP'; L.new(uv.outputs[0],t.inputs[0]); a=M('MULTIPLY',t.outputs[1],ss(n2,.26,.36)); col=mix(a,col,t.outputs[0])
    col=mix(M('MULTIPLY',ss(n1,.52,.75),dirt),col,rgb((.05,.043,.034)))
    r_=M('ADD',ro,M('MULTIPLY',M('SUBTRACT',n1,.4),.35)); m_=M('ADD',me,M('MULTIPLY',k,wm-me)) if k else M('ADD',me,0)
    if dec: r_=mix(a,r_,rgb((.7,.7,.7))); m_=mix(a,m_,rgb((0,0,0)))
    bm=N.new('ShaderNodeBump'); bm.inputs['Distance'].default_value=.00025; bm.inputs['Strength'].default_value=.8; L.new(hg,bm.inputs['Height']); L.new(bv.outputs[0],bm.inputs['Normal']); Df=N.new('ShaderNodeBsdfDiffuse'); L.new(bm.outputs[0],Df.inputs['Normal'])
    return m,{'c':col,'r':r_,'m':m_,'E':E,'D':Df,'O':O,'L':L}
BD=mat('body',(.030,.033,.036),.5,wear=.62,wc=(.13,.13,.13)); AL=mat('alu',(.50,.505,.50),.34,.9,wear=.5,wc=(.72,.72,.72),wm=1,grain=1,dec=True,dirt=.35); KY=mat('key',(.52,.51,.47),.45,wear=.4,wc=(.7,.69,.66),dirt=.45); RD=mat('red',(.42,.022,.016),.42,wear=.4,wc=(.55,.2,.16)); BK=mat('black',(.012,.012,.013),.6,dirt=.3); GL=mat('glass',(.018,.021,.022),.08,dirt=.25); CH=mat('chrome',(.62,.62,.62),.2,1,dirt=.3); CR=mat('cream',(.66,.60,.44),.6,dirt=.3); WH=mat('dial',(.75,.72,.6),.5,dirt=.15); obs=[]
def box(x,y,z0,z1,w,h,m,b=.0015,sg=2,rot=0,cx=0):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.data.transform(Matrix.Diagonal((w,h,z1-z0,1)))
    if b: md=o.modifiers.new('b','BEVEL'); md.width=b; md.segments=sg; bpy.ops.object.modifier_apply(modifier='b')
    o.data.transform(Z((x,y,(z0+z1)/2))@Matrix.Rotation(rot,4,'Z')@Matrix.Rotation(cx,4,'X')); o.data.materials.append(m[0]); obs.append(o); return o
def cyl(a,b,r,m,n=16): a,b=V(a),V(b); v=b-a; bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=v.length); o=bpy.context.object; o.data.transform(Z((a+b)/2)@v.to_track_quat('Z','Y').to_matrix().to_4x4()); o.data.materials.append(m[0]); obs.append(o); return o
box(0,0,0,.030,W,D,BD,.007,3); box(0,0,.0305,H-.004,W,D,BD,.006,3); box(0,0,.028,.033,W-.005,D-.005,BK,0); T=H-.004; box(0,.009,T-.002,T+.002,W-.018,D-.036,AL,.0012)
# динамик: тёмная ниша и ламели
box(-.070,.036,T,T+.0026,.118,.062,BK,.001,1)
for i in range(13): box(-.070,.009+i*.0046,T+.001,T+.0048,.112,.0022,BD,.0007,1)
for (x,y,w,h) in((-.070,.0675,.122,.004),(-.070,.0045,.122,.004),(-.1295,.036,.004,.067),(-.0105,.036,.004,.067)): box(x,y,T,T+.006,w,h,CH,.001,1)
# кассетный отсек с окном
box(.073,.043,T,T+.007,.124,.066,BD,.0022,2); box(.073,.040,T+.006,T+.0078,.096,.044,GL,.0008,1); box(.073,.068,T+.006,T+.0085,.098,.007,CH,.0008,1); box(.073,.0195,T+.0070,T+.0082,.070,.0045,CR,.0004,1); box(.073,.0565,T+.0072,T+.0084,.080,.0075,CR,.0004,1)
for sx in(-1,1): cyl((.073+sx*.021,.038,T+.007),(.073+sx*.021,.038,T+.0084),.0125,BK,28)
box(.073,.038,T+.0074,T+.0081,.018,.010,BK,.0003,1)
# индикатор уровня и ниша лампы
box(.035,.0815,T+.001,T+.0042,.034,.010,BK,.001,1); box(.035,.0815,T+.0036,T+.0046,.030,.0072,WH,.0003,1); box(.029,.0812,T+.0045,T+.0050,.0007,.0066,RD,0,1,.45); cyl((.0985,.0815,T),(.0985,.0815,T+.0040),.0052,CH,20)
for i in range(4): box(.063+i*.0062,.0815,T+.001,T+.0045,.0052,.009,BK,.0005,1); box(.063+i*.0062,.0815,T+.0042,T+.0049,.0032,.0060,CR,.0002,1)
# клавиши
box(0,-.068,T-.004,T+.0015,.284,.040,BK,.001,1)
for i in range(6): pr=i==1; x=-.1165+i*.0466; box(x,-.0675,T,T+(.0070 if pr else .0125),.0425,.031,RD if i==0 else KY,.0028,3,cx=.10 if not pr else .02); box(x,-.0675+.0095,T+(.007 if pr else .0127),T+(.0076 if pr else .0138),.030,.0016,BD,.0003,1)
# ручка, ремень-скобы, винты, колёсико громкости, гнёзда
for sx in(-1,1): cyl((sx*.128,D/2-.004,.040),(sx*.128,D/2+.030,.040),.0050,CH,14); cyl((sx*(W/2-.004),.045,.045),(sx*(W/2+.0025),.045,.045),.009,CH,20)
bpy.ops.mesh.primitive_uv_sphere_add; cyl((-.128,D/2+.030,.040),(.128,D/2+.030,.040),.0050,CH,14); cyl((-.095,D/2+.030,.040),(.095,D/2+.030,.040),.0082,BD,18)
for i in range(3): cyl((W/2-.003,-.030-i*.018,.044),(W/2+.0015,-.030-i*.018,.044),.0048,CH,14); cyl((W/2+.001,-.030-i*.018,.044),(W/2+.0019,-.030-i*.018,.044),.0025,BK,10)
for x in(-.139,.139):
    for y in(-.036,.088): cyl((x-.0 if abs(x)<.14 else x,y,T),(x,y,T+.0032),.0030,CH,12)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.join(); o=bpy.context.object; me=o.data; print('TRIS',sum(len(p.vertices)-2 for p in me.polygons))
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
st=me.uv_layers.new(name='st')
for p in me.polygons:
    for li in p.loop_indices: c=me.vertices[me.loops[li].vertex_index].co; st.data[li].uv=(c.x/W+.5,c.y/D+.5) if p.normal.z>.7 else (-1,-1)
bk=me.uv_layers.new(name='bake'); me.uv_layers.active=bk; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0025,area_weight=0); bpy.ops.object.mode_set(mode='OBJECT')
sc.render.engine='CYCLES'; sc.cycles.samples=32; sc.render.bake.margin=6; w=bpy.data.worlds.new('w'); sc.world=w; w.light_settings.distance=.03; S=1024; ML={m.name.split('.')[0]:m for m in me.materials}; DEF={n[0].name:n for n in(BD,AL,KY,RD,BK,GL,CH,CR,WH)}
def bake(ty,cs,ch=None):
    im=bpy.data.images.new(ty+str(ch),S,S,float_buffer=True); im.colorspace_settings.name='Non-Color'
    for m in me.materials:
        g=DEF[m.name][1]; L=g['L']; N=m.node_tree.nodes
        if ch: L.new(g[ch],g['E'].inputs[0]); L.new(g['E'].outputs[0],g['O'].inputs[0])
        else: L.new(g['D'].outputs[0],g['O'].inputs[0])
        n=N.new('ShaderNodeTexImage'); n.image=im; [setattr(q,'select',False) for q in N]; n.select=True; N.active=n
    for u in me.uv_layers: u.active_render=(u.name=='bake')
    bpy.ops.object.bake(type=ty); a=np.empty(S*S*4,np.float32); im.pixels.foreach_get(a); return a.reshape(S,S,4)[::-1,:,:3].copy()
C=np.clip(bake('EMIT','',ch='c'),0,1); Ro=bake('EMIT','',ch='r')[...,0]; Me=bake('EMIT','',ch='m')[...,0]; N_=bake('NORMAL',''); A=np.clip(bake('AO','')[...,0],0,1)
C=C*(.5+.5*A[...,None]); C=np.where(C<=.0031308,C*12.92,1.055*np.power(np.maximum(C,1e-6),1/2.4)-.055); PT=f'{R}/game/tex/props/P_recorder_'; sv=lambda a,n:Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8')).save(PT+n+'.jpg',quality=93); sv(C,'diff'); sv(N_,'nor'); sv(np.stack([A,np.clip(Ro,.06,1),np.clip(Me,0,1)],-1),'arm')
me.uv_layers.remove(me.uv_layers['st']); me.materials.clear(); m=bpy.data.materials.new('P_recorder'); m.use_nodes=True; me.materials.append(m); [setattr(p,'material_index',0) for p in me.polygons]
bpy.ops.export_scene.gltf(filepath=f'{R}/game/models/recorder.glb',export_format='GLB',export_yup=True,export_apply=True,export_materials='EXPORT',export_image_format='NONE',export_tangents=True,export_animations=False); print('OK recorder')
nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(PT+'diff.jpg'); nt.links.new(t.outputs[0],b.inputs[0]); q=nt.nodes.new('ShaderNodeTexImage'); q.image=bpy.data.images.load(PT+'nor.jpg'); q.image.colorspace_settings.name='Non-Color'; nm=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(q.outputs[0],nm.inputs[1]); nt.links.new(nm.outputs[0],b.inputs['Normal']); a_=nt.nodes.new('ShaderNodeTexImage'); a_.image=bpy.data.images.load(PT+'arm.jpg'); a_.image.colorspace_settings.name='Non-Color'; sp=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(a_.outputs[0],sp.inputs[0]); nt.links.new(sp.outputs[1],b.inputs['Roughness']); nt.links.new(sp.outputs[2],b.inputs['Metallic'])
w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.4,.45,1); l=bpy.data.lights.new('s','AREA'); l.energy=5; l.size=.5; lo=bpy.data.objects.new('s',l); lo.location=(.3,.35,.6); lo.rotation_euler=(-lo.location).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(lo); c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c; c.location=(.10,-.36,.36); c.data.lens=52; c.rotation_euler=(V((0,.008,.03))-c.location).to_track_quat('-Z','Y').to_euler(); sc.render.resolution_x=1200; sc.render.resolution_y=900; sc.cycles.use_denoising=True; sc.view_settings.view_transform='AgX'; sc.render.filepath=f'{R}/work/shots/recorder.png'; bpy.ops.render.render(write_still=True)
