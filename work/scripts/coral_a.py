"""blender -b --factory-startup -P work/scripts/coral_a.py — коралл-трубки кодом: полые ребристые трубки на каменном основании, карты запечены в 1024. Модель из генератора была рваной."""
import bpy,bmesh,math,os,random,sys
from mathutils import Vector,noise
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); R=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../..'); K='coral_a'; D=f'{R}/work/models/{K}'
bpy.ops.wm.read_factory_settings(use_empty=True); rnd=random.Random(5); V=[]; F=[]; UV=[]; C=[] # C: (сорт, высота по трубке, ребро)
NU=14; NV=10
def add(rows,u0,u1,vs,cap=False):
    """ряды точек → поверхность; у шва по u вершины повторяются, чтобы развёртка не рвалась"""
    b=[]
    for j,(ring,col) in enumerate(rows):
        b.append(len(V)); n=len(ring)
        for i in range(n+1): V.append(ring[i%n]); C.append(col(i%n) if callable(col) else col)
    for j in range(len(rows)-1):
        n=len(rows[j][0])
        for i in range(n): F.append((b[j]+i,b[j]+i+1,b[j+1]+i+1,b[j+1]+i)); UV.append([(u0+(u1-u0)*i/n,vs[j]),(u0+(u1-u0)*(i+1)/n,vs[j]),(u0+(u1-u0)*(i+1)/n,vs[j+1]),(u0+(u1-u0)*i/n,vs[j+1])])
T=[(0,0,1.86,.19,0),(.34,.6,1.55,.17,.24),(.30,2.3,1.42,.165,.30),(.30,4.1,1.62,.16,.26),(.36,5.3,1.22,.155,.42),(.46,1.4,1.02,.145,.52),(.48,3.2,.92,.14,.60),(.50,4.8,.80,.13,.66),(.52,.1,.74,.13,.62),(.24,3.6,1.16,.14,.12)]
for k,(d,a,h,rr,ln) in enumerate(T):
    o=Vector((math.cos(a),math.sin(a),0)); p0=o*d*.55+Vector((0,0,.12)); p2=o*(d+ln*h*.62)+Vector((0,0,h)); p1=p0.lerp(p2,.5)+Vector((0,0,.13*h))-o*.05
    P=lambda t:p0*(1-t)**2+p1*2*t*(1-t)+p2*t*t; cu,cv=k%5,k//5; u0,u1=cu*.2+.006,cu*.2+.194; v0=cv*.42+.006
    def ring(c,dr,r,rib,sd):
        up=dr.orthogonal().normalized(); up=(Vector((0,0,1)).cross(dr)).normalized() if abs(dr.z)<.999 else up; w=dr.cross(up); out=[]
        for i in range(NU):
            an=2*math.pi*i/NU; q=up*math.cos(an)+w*math.sin(an); out.append(c+q*r*(1+(rib*(1 if i%2 else -1))+.10*noise.noise(c*5+q*1.6+Vector((sd,0,0)))))
        return out
    rows=[]; vs=[]
    for j in range(NV+1):
        t=j/NV; dr=(P(min(1,t+.02))-P(max(0,t-.02))).normalized(); r=rr*(.74+.30*t+.05*math.sin(t*17+k)+.16*max(0,1-t*7)); rows.append((ring(P(t),dr,r,.055*min(1,(1-t)*5+.2),k),lambda i,t=t:(0,t,i%2))); vs.append(v0+t*.315)
    dr=(P(1)-P(.96)).normalized(); r1=rr*1.04; top=P(1)
    for (dz,q,s,vv) in ((.030,1.05,.4,.330),(.052,.93,.8,.343),(.030,.80,1,.356),(-.10,.74,1,.375),(-.28,.66,1,.395),(-.42,.40,1,.405),(-.44,.02,1,.412)): rows.append((ring(top+dr*(dz+.018*math.sin(k*2.1+dz*9)),dr,r1*q,.012,k),lambda i,s=s,dz=dz:(1,s,min(1,max(0,-dz*2.4))))); vs.append(v0+vv)
    add(rows,u0,u1,vs)
# основание: камень с ракушками
rows=[]; vs=[]; n=24
for j in range(9):
    th=math.pi*(.02+.60*j/8); ring_=[]
    for i in range(n):
        an=2*math.pi*i/n; q=Vector((math.sin(th)*math.cos(an),math.sin(th)*math.sin(an),math.cos(th))); s=1+.42*noise.fractal(q*1.6+Vector((3,1,7)),.7,2.1,4)+.16*abs(noise.noise(q*4)); ring_.append(Vector((q.x*.60*s,q.y*.56*s,max(-.10,q.z*.30*s+.05))))
    rows.append((ring_[::1],(2,j/8,0))); vs.append(.995-.145*j/8)
rows=rows[::-1]; vs=vs[::-1]; add(rows,.004,.996,vs)
me=bpy.data.meshes.new(K); me.from_pydata([tuple(v) for v in V],[],F); ul=me.uv_layers.new(name='UVMap')
for p in me.polygons:
    p.use_smooth=True
    for li,uv in zip(p.loop_indices,UV[p.index]): ul.data[li].uv=uv
at=me.attributes.new('sort','FLOAT_COLOR','POINT'); at.data.foreach_set('color',[x for c in C for x in (c[0]/2,c[1],c[2],1)]); me.update()
o=bpy.data.objects.new(K,me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True)
vol=0
for p in me.polygons:
    q=[me.vertices[i].co for i in p.vertices]
    for i in range(1,len(q)-1): vol+=q[0].dot(q[i].cross(q[i+1]))/6
print('CORAL объём',round(vol,3))
if vol<0: me.flip_normals()
# сшить повтор вершин по шву нормалей
bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bmesh.ops.triangulate(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
m=bpy.data.materials.new(K); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']; b.inputs['Metallic'].default_value=0
nd=lambda t,**k:[(n:=N.new(t)),[setattr(n,a,v) for a,v in k.items()]][0]
tc=nd('ShaderNodeTexCoord'); A=nd('ShaderNodeAttribute',attribute_name='sort'); sp=nd('ShaderNodeSeparateColor'); L.new(A.outputs['Color'],sp.inputs[0])
def ns(sc,det=6,rough=.6): n=nd('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=rough; L.new(tc.outputs['Object'],n.inputs['Vector']); return n.outputs[0]
def mth(op,a,b_=None):
    n=nd('ShaderNodeMath',operation=op); n.use_clamp=False
    for i,x in enumerate((a,b_)):
        if x is None: continue
        if isinstance(x,(int,float)): n.inputs[i].default_value=x
        else: L.new(x,n.inputs[i])
    return n.outputs[0]
def ramp(f,st):
    n=nd('ShaderNodeValToRGB'); L.new(f,n.inputs[0]); e=n.color_ramp.elements
    while len(e)<len(st): e.new(.5)
    for q,(p,c) in zip(e,st): q.position=p; q.color=(*c,1)
    return n.outputs[0]
def mix(f,a,c):
    n=nd('ShaderNodeMix',data_type='RGBA'); L.new(f,n.inputs[0]); L.new(a,n.inputs[6]); L.new(c,n.inputs[7]); return n.outputs[2]
srt,tt,rb=sp.outputs[0],sp.outputs[1],sp.outputs[2]
vo=nd('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=34; L.new(tc.outputs['Object'],vo.inputs['Vector']); pores=vo.outputs['Distance']
f=mth('ADD',mth('ADD',mth('MULTIPLY',rb,.34),mth('MULTIPLY',ns(9),.46)),mth('MULTIPLY',tt,.24))
wall=ramp(f,[(.18,(.030,.013,.020)),(.42,(.115,.058,.076)),(.62,(.235,.140,.155)),(.86,(.47,.35,.33))]); inner=ramp(mth('ADD',rb,mth('MULTIPLY',ns(14),.30)),[(.05,(.52,.26,.13)),(.35,(.26,.085,.035)),(.95,(.028,.008,.006))])
base=ramp(mth('ADD',mth('MULTIPLY',ns(7,8),.75),mth('MULTIPLY',pores,.30)),[(.25,(.030,.028,.022)),(.5,(.105,.10,.078)),(.72,(.27,.25,.19))])
i1=ramp(srt,[(.24,(0,0,0)),(.40,(1,1,1))]); i2=ramp(srt,[(.72,(0,0,0)),(.80,(1,1,1))]); col=mix(i2,mix(i1,wall,inner),base); L.new(col,b.inputs['Base Color'])
h=mth('ADD',mth('ADD',mth('MULTIPLY',ns(26,8,.7),1.0),mth('MULTIPLY',pores,.8)),mth('MULTIPLY',ns(7,4),.9)); bp=nd('ShaderNodeBump'); bp.inputs['Strength'].default_value=.85; bp.inputs['Distance'].default_value=.028; L.new(h,bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
me.materials.append(m); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.render.bake.margin=10; os.makedirs(D+'/textures',exist_ok=True); S=1024; im={}
import numpy as np
for t,ty,smp in (('diff','DIFFUSE',4),('nor','NORMAL',8),('ao','AO',64)):
    im[t]=bpy.data.images.new(t,S,S,float_buffer=False); im[t].colorspace_settings.name='sRGB' if t=='diff' else 'Non-Color'; n=nd('ShaderNodeTexImage'); n.image=im[t]; N.active=n; sc.cycles.samples=smp; k={'pass_filter':{'COLOR'}} if t=='diff' else {}; bpy.ops.object.bake(type=ty,**k); N.remove(n)
px=lambda i:np.array(i.pixels[:],dtype=np.float32).reshape(S,S,4)
def save(a,n):
    i=bpy.data.images.new(n,S,S); i.colorspace_settings.name='sRGB' if n=='diff' else 'Non-Color'; i.pixels=a.ravel().tolist()
    for p in (f'{D}/textures/{K}_{n}.jpg',f'{R}/game/tex/props/P_{K}_{n}.jpg'): i.filepath_raw=p; i.file_format='JPEG'; i.save(quality=92)
ao=px(im['ao'])[...,0]; d=px(im['diff']); d[...,:3]*=(.55+.45*ao)[...,None]; save(d,'diff'); save(px(im['nor']),'nor'); arm=np.ones((S,S,4),np.float32); arm[...,0]=ao; arm[...,1]=.80; arm[...,2]=0; save(arm,'arm')
# как у остальных пропов: простой материал и gltf
m2=bpy.data.materials.new(K); m2.use_nodes=True; q=m2.node_tree; pb=q.nodes['Principled BSDF']
for t,s in (('diff','Base Color'),('arm','Roughness')): n=q.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(f'{D}/textures/{K}_{t}.jpg'); q.links.new(n.outputs[0],pb.inputs[s])
me.materials.clear(); me.materials.append(m2); m.name='x'; m2.name=K; print('PROP',K,'tris',len(me.polygons))
bpy.ops.export_scene.gltf(filepath=f'{D}/{K}.gltf',use_selection=True,export_format='GLTF_SEPARATE',export_keep_originals=True)
n=q.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(f'{D}/textures/{K}_nor.jpg'); n.image.colorspace_settings.name='Non-Color'; nm=q.nodes.new('ShaderNodeNormalMap'); q.links.new(n.outputs[0],nm.inputs[1]); q.links.new(nm.outputs[0],pb.inputs['Normal'])
sc.cycles.samples=20; sc.cycles.use_denoising=True; sc.render.resolution_x=640; sc.render.resolution_y=640; w=bpy.data.worlds.new('q'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.45,.5,.55,1)
l=bpy.data.lights.new('s','SUN'); l.energy=3; lo=bpy.data.objects.new('s',l); lo.rotation_euler=(.7,.3,.4); sc.collection.objects.link(lo); cq=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cq); sc.camera=cq; O=Vector((0,0,.95))
for i,(a,e) in enumerate(((90,.2),(10,.5),(-80,.9))): a=math.radians(a); p=O+Vector((math.cos(a),math.sin(a),e))*3.9; cq.location=p; cq.rotation_euler=(O-p).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{R}/work/shots/rig/p3_{K}_{i}.jpg'; sc.render.image_settings.file_format='JPEG'; bpy.ops.render.render(write_still=True)
