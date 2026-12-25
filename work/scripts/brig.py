"""Глава «Ледокол»: трюм, лаборатория, машинное отделение, надстройка с рубкой и бак. Ось корабля по +Y, ox — диаметральная плоскость"""
import math,random
from mathutils import Vector,Matrix
from kit import *
from furn import T,locker,bench,lab_bench,console,rack,container,tank,vent,tray,fake_door,turbine,growth
from rooms import side,shut,duct,can
O=1200.; WARM=(1,.72,.42); COOL=(.70,.88,1); RED=(1,.14,.07)
# ---------- общий набор
def bhd(Z,ax,c,a0,a1,z0,z1,n,ops=(),lo='ship_lo',hi='ship_hi',split=1.25,step=1.6,rib='ship_hi',dep=.13,rails=True,seg=2.0):
    """переборка: краска в два цвета, тавровые рёбра и полки между ними"""
    Z.wall(ax,c,a0,a1,z0,z1,lo,ops,n,split,hi,seg=seg); k=max(1,round((a1-a0)/step)); B=lambda u0,u1,d0,d1,w0,w1,m,b=.0,sk='':Z.box(*((c+d0*n,u0,w0,c+d1*n,u1,w1) if ax=='x' else (u0,c+d0*n,w0,u1,c+d1*n,w1)),m,b,skip=sk)
    for i in range(k+1):
        u=min(max(a0+(a1-a0)*i/k,a0+.05),a1-.05)
        if any(o[0]-.22<u<o[1]+.22 for o in ops): continue
        B(u-.012,u+.012,0,dep,z0,z1,rib); B(u-.05,u+.05,dep-.02,dep,z0,z1,rib)
    if rails:
        for z in (z0+split,z1-.55):
            u=a0
            for o in sorted([o for o in ops if o[2]<z+.1 and o[3]>z-.1])+[(a1,a1)]:
                if o[0]-u>.05: B(u,o[0],0,.07,z-.02,z+.02,rib); B(u,o[0],.055,.075,z-.05,z+.05,rib)
                u=max(u,o[1])
def deck(Z,x0,y0,x1,y1,z,mat='hull_deck',**k): Z.floor(x0,y0,x1,y1,z,mat,**k)
def head(Z,x0,y0,x1,y1,z,step=1.6,mat='ship_hi',h=.22,ax='x',big=0):
    """подволок: лист, бимсы поперёк, карлингс вдоль"""
    Z.floor(x0,y0,x1,y1,z,mat,up=False); n=max(1,round((y1-y0)/step)) if ax=='x' else max(1,round((x1-x0)/step))
    for i in range(n+1):
        u=(y0+(y1-y0)*i/n) if ax=='x' else (x0+(x1-x0)*i/n)
        if ax=='x': Z.box(x0,u-.015,z-h,x1,u+.015,z,mat,skip='t'); Z.box(x0,u-.07,z-h-.02,x1,u+.07,z-h,mat)
        else: Z.box(u-.015,y0,z-h,u+.015,y1,z,mat,skip='t'); Z.box(u-.07,y0,z-h-.02,u+.07,y1,z-h,mat)
def coam(Z,ax,c0,c1,a0,a1,z0,z1,mat='ship_orange',w=.12,d=.08):
    """проём в переборке: комингс и косынки в углах, как у судовой двери"""
    Z.frame(ax,c0,c1,a0,a1,z0,z1,mat,w,d,'ship_hi',sill=True); lo,hi=min(c0,c1)-d+.02,max(c0,c1)+d-.02; r=.20
    for (a,s) in ((a0,1),(a1,-1)):
        for (z,t) in ((z1,-1),):
            for c in (lo,hi):
                P=[(a,z),(a+s*r,z),(a,z+t*r)]; n=-1 if c==lo else 1
                Q=[(c,p[0],p[1]) if ax=='x' else (p[0],c,p[1]) for p in P]; e1,e2=Vector(Q[1])-Vector(Q[0]),Vector(Q[2])-Vector(Q[0]); want=Vector((n,0,0)) if ax=='x' else Vector((0,n,0)); Z.face(Q if e1.cross(e2).dot(want)>0 else Q[::-1],mat)
            Q=[(lo,a+s*r,z),(hi,a+s*r,z),(hi,a,z+t*r),(lo,a,z+t*r)] if ax=='x' else [(a+s*r,lo,z),(a+s*r,hi,z),(a,hi,z+t*r),(a,lo,z+t*r)]
            nn=(Vector(Q[1])-Vector(Q[0])).cross(Vector(Q[2])-Vector(Q[0])); want=Vector((0,s,-1)) if ax=='x' else Vector((s,0,-1)); Z.face(Q if nn.dot(want)>0 else Q[::-1],mat)
def port(Z,ax,c,u,z,n,r=.2,mat='em_win',ring='chrome'):
    """иллюминатор: кольцо с барашками и стекло"""
    P=lambda a,d,rr:(c+d*n,u+math.cos(a)*rr,z+math.sin(a)*rr) if ax=='x' else (u+math.cos(a)*rr,c+d*n,z+math.sin(a)*rr)
    Z.tube([P(math.tau*i/20,.05,r+.03) for i in range(20)],.035,ring,8,closed=True); q=[P(math.tau*i/20,.025,r+.02) for i in range(20)]; e=(Vector(q[1])-Vector(q[0])).cross(Vector(q[2])-Vector(q[0])); want=Vector((n,0,0)) if ax=='x' else Vector((0,n,0)); Z.face(q if e.dot(want)>0 else q[::-1],mat)
    for i in range(3): a=math.tau*i/3+.5; Z.cyl(P(a,.03,r+.10),P(a,.11,r+.10),.022,ring,8)
def lampc(Z,ax,c,u,z,n,col=WARM,mat='em_warm',w=45,rng=6,blink=0,kind='area'):
    """судовой светильник-«черепаха» на переборке"""
    P=lambda d,a,h:(c+d*n,u+a,z+h) if ax=='x' else (u+a,c+d*n,z+h); B=lambda d0,d1,a0,a1,h0,h1,m,b:Z.box(*[min(p,q) for p,q in zip(P(d0,a0,h0),P(d1,a1,h1))],*[max(p,q) for p,q in zip(P(d0,a0,h0),P(d1,a1,h1))],m,b)
    B(0,.05,-.15,.15,-.09,.09,'steel_grey',.02); B(.05,.12,-.11,.11,-.06,.06,mat,.03)
    for a in (-.07,0,.07): B(.05,.14,a-.006,a+.006,-.08,.08,'steel_dark',0)
    B(.05,.14,-.13,.13,-.006,.006,'steel_dark',0); p=P(.35,0,0); Z.light(*p,col,w,.3,.3,rot=(0,90*n if False else 0,0),rng=rng,blink=blink)
def runs(Z,x0,x1,y0,y1,z,mats=('steel_red','steel_plain','ship_blue','rust'),ax='y',r=.05,gap=.17,seg=10):
    """пучок труб под подволоком с хомутами"""
    for i,m in enumerate(mats):
        rr=r*(1+.4*((i*7)%3)); 
        if ax=='y': x=x0+i*gap; Z.cyl((x,y0,z),(x,y1,z),rr,m,seg,caps=False); [Z.cyl((x,yy-.05,z),(x,yy+.05,z),rr*1.5,m,seg) for yy in [y0+1.3+(i%2)*.8+k*4.1 for k in range(int((y1-y0-1.5)/4.1)+1)]]
        else: y=y0+i*gap; Z.cyl((x0,y,z),(x1,y,z),rr,m,seg,caps=False); [Z.cyl((xx-.05,y,z),(xx+.05,y,z),rr*1.5,m,seg) for xx in [x0+1.3+(i%2)*.8+k*4.1 for k in range(int((x1-x0-1.5)/4.1)+1)]]
def valve(Z,x,y,z,n=(0,0,1),r=.13,mat='steel_red'):
    q=Vector(n).normalized().to_track_quat('Z','Y').to_matrix().to_4x4(); M=Matrix.Translation((x,y,z))@q; Z.tube([M@Vector((math.cos(math.tau*i/14)*r,math.sin(math.tau*i/14)*r,.10)) for i in range(14)],.013,mat,6,closed=True); Z.cyl(M@Vector((0,0,-.02)),M@Vector((0,0,.12)),.018,'steel_plain',8)
    for i in range(3): a=math.tau*i/3; Z.cyl(M@Vector((0,0,.10)),M@Vector((math.cos(a)*r,math.sin(a)*r,.10)),.009,mat,6,caps=False)
def cratec(Z,x,y,z,rot=0,s=1.0,glow='crystal'):
    """клетка с образцом той стороны: рама, прутья и светящийся кристалл внутри"""
    M=T(x,y,z,rot); w=.62*s; h=1.25*s
    Z.box(-w,-w,0,w,w,.14*s,'steel_yellow',.02,M=M,col=True); Z.box(-w,-w,h,w,w,h+.07*s,'steel_yellow',.02,M=M)
    for a in (-1,1):
        for b in (-1,1): Z.box(a*w-.03,b*w-.03,.1,a*w+.03,b*w+.03,h,'steel_yellow',.008,M=M)
    for i in range(-2,3):
        for sd in (-1,1): Z.cyl(M@Vector((i*w/3,sd*w,.1)),M@Vector((i*w/3,sd*w,h)),.012*s,'steel_dark',6,caps=False); Z.cyl(M@Vector((sd*w,i*w/3,.1)),M@Vector((sd*w,i*w/3,h)),.012*s,'steel_dark',6,caps=False)
    r=Z.rng
    for i in range(7):
        a=r.uniform(0,6.28); t=r.uniform(.05,.5); d=Vector((math.cos(a)*t,math.sin(a)*t,1)).normalized(); b=Vector((math.cos(a)*.16*s,math.sin(a)*.16*s,.13*s)); L=r.uniform(.4,.95)*s; q0=r.uniform(.05,.10)*s; Z.cyl(M@b,M@(b+d*L*.75),q0,glow,6,r1=q0*.85,smooth=False); Z.cyl(M@(b+d*L*.75),M@(b+d*L),q0*.85,glow,6,r1=.004,smooth=False)
    Z.col(-w,-w,0,w,w,h,'metal',M); p=M@Vector((0,0,h*.55)); Z.light(p.x,p.y,p.z,(.25,.85,1),70*s,.3,.3,rng=5.5); Z.light(p.x,p.y,p.z+.1,(.25,.85,1),60*s,.3,.3,rot=(180,0,0),rng=5,dyn=False)
# ---------- трюм
def za():
    Z=Zone('ZA'); r=Z.rng; o=O; x0,x1=o-12,o+12; y0,y1=4.8,34.0; H=8.0
    # карцер и караулка за южной переборкой
    Z.room(o-12,0,o-8.4,4.2,0,2.6,'hull_deck','ship_lo','ship_hi',ops={'e':[(1.5,2.5,0,2.1),(3.05,3.85,1.05,1.75)]},split=1.25,wl2='ship_hi')
    Z.room(o-8.1,0,o-2.4,4.5,0,2.6,'hull_deck','ship_lo','ship_hi',ops={'w':[(1.5,2.5,0,2.1),(3.05,3.85,1.05,1.75)],'n':[(o-4.9,o-3.7,0,2.1)]},split=1.25,wl2='ship_hi'); Z.rooms+= [(o-12.3,-.3,-.5,o-8.25,4.4,2.7),(o-8.25,-.3,-.5,o-2.2,4.65,2.7)]
    coam(Z,'x',o-8.4,o-8.1,1.5,2.5,0,2.1,'steel_grey'); Z.frame('x',o-8.4,o-8.1,3.05,3.85,1.05,1.75,'steel_dark',.06,.03,'ship_hi',sill=False); Z.box(o-8.4,3.05,1.02,o-8.1,3.85,1.05,'steel_dark'); [Z.cyl((o-8.25,3.05+.8*(i+.5)/5,1.05),(o-8.25,3.05+.8*(i+.5)/5,1.75),.016,'steel_dark',8,caps=False) for i in range(5)]; Z.col(o-8.4,3.05,0,o-8.1,3.85,2.1)
    Z.ent('door',o-8.25,2.0,0,90,id='da0',w=1.0,h=2.1,style='slide',lock='cell')
    for (a,b,c,d) in ((o-12,0,o-8.4,4.2),(o-8.1,0,o-2.4,4.5)):
        for i in range(3): y=b+(d-b)*(i+.5)/3; Z.box(a,y-.015,2.42,c,y+.015,2.6,'ship_hi',skip='t'); Z.box(a,y-.06,2.40,c,y+.06,2.42,'ship_hi')
        Z.trim(a,b,c,d,0,.10,.03,'steel_dark',{'e':[(1.4,2.6)] if a<o-9 else [],'w':[(1.4,2.6)] if a>o-9 else [],'n':[(o-5.0,o-3.6)] if a>o-9 else []})
    from houses import bunk
    Z.box(o-11.95,.15,.42,o-11.1,2.25,.50,'steel_grey',.015,col=True); Z.box(o-11.9,.2,.50,o-11.15,2.2,.60,'insul',.05); Z.box(o-11.85,.25,.60,o-11.2,.62,.70,'plaster_white',.06); Z.box(o-11.92,1.0,.585,o-11.13,2.22,.63,'steel_blue',.02); [Z.cyl((o-11.1,y,.42),(o-11.95,y,1.15),.012,'steel_plain',6) for y in (.2,2.2)]
    Z.cyl((o-11.55,3.75,0),(o-11.55,3.75,.40),.17,'steel_plain',18,r1=.21); Z.tube([(o-11.55+math.cos(a*.449)*.2,3.75+math.sin(a*.449)*.2,.41) for a in range(14)],.022,'steel_plain',8,closed=True); Z.box(o-10.55,3.80,.72,o-10.0,4.2,.90,'steel_plain',.05); Z.pipe([(o-10.28,4.12,.72),(o-10.28,4.12,.1)],.03,'steel_plain',8,0); Z.pipe([(o-10.2,4.14,.98),(o-10.2,4.14,2.5)],.018,'steel_plain',8,0); Z.pipe([(o-10.2,4.14,1.05),(o-10.2,3.98,1.05),(o-10.2,3.98,1.0)],.014,'chrome',8,0)
    lampc(Z,'y',.0,o-10.0,2.15,1,COOL,'em_cool',34,5,blink=1); Z.light(o-10.2,2.1,2.35,COOL,26,1.2,1.2,rng=5); runs(Z,o-11.9,0,0,4.2,2.28,('rust','steel_plain'),r=.04); Z.decal('grime1',(o-11.99,3.0,1.3),(1,0,0),1.8,1.8); Z.decal('leak1',(o-9.4,4.19,1.3),(0,-1,0),1.0,2.2); Z.decal('grime_floor',(o-10.2,2.0,0),(0,0,1),3,3)
    Z.prop('metal_office_desk',o-6.4,.55,0,180); Z.prop('SchoolChair_01',o-6.4,1.35,0,20); Z.prop('desk_lamp_arm_01',o-7.0,.5,.79,150,1,None); Z.light(o-6.9,.62,1.18,WARM,30,.2,.2,rng=5); Z.prop('vintage_radio_transceiver',o-5.75,.45,.79,185,1,None); Z.prop('office_notepads',o-6.3,.75,.79,10,1,None); locker(Z,o-2.75,.7,0,-90,True); locker(Z,o-2.75,1.4,0,-90); Z.prop('metal_toolbox',o-3.1,3.7,0,75); Z.prop('fire_alarm',o-2.42,2.5,1.5,-90,1,None); Z.prop('television_02',o-7.6,.45,1.5,150,.8,None); Z.box(o-8.05,.1,1.42,o-7.2,.75,1.47,'steel_dark',.01)
    Z.ent('pickup',o-3.15,3.05,.05,30,kind='wrench'); Z.ent('pickup',o-6.0,.72,.84,20,kind='lamp'); Z.ent('pickup',o-7.6,4.1,.05,0,kind='medkit'); lampc(Z,'y',4.5,o-6.4,2.15,-1,WARM,'em_warm',26,5); Z.decal('map1',(o-2.41,3.6,1.55),(-1,0,0),1.0,.7); Z.ent('tape',o-6.85,.80,.79,-20,id='log_brig')
    # сам трюм: борта с глубокими рамами
    deck(Z,x0,y0,x1,y1,0,'bilge',seg=2.4); Z.floor(x0,y0,x1,y1,H,'hull_dark',up=False,seg=3); DO=[(o-8.0,o-6.0,4,6.5)]
    for (ax,c,a,b,n,ops) in (('x',x0,y0,y1,1,()),('x',x1,y0,y1,-1,()),('y',y0,x0,x1,1,[(o-4.9,o-3.7,0,2.1)]),('y',y1,x0,x1,-1,DO)): Z.wall(ax,c,a,b,0,H,'hull_dark',ops,n,2.6,'hull_white',seg=2.4)
    coam(Z,'y',4.5,4.8,o-4.9,o-3.7,0,2.1); coam(Z,'y',34,34.3,o-8.0,o-6.0,4,6.5)
    for i in range(13):
        y=y0+.25+i*2.4
        if y>y1-.1: break
        for (x,s) in ((x0,1),(x1,-1)):
            Z.box(x,y-.02,0,x+s*.42,y+.02,H,'hull_white',skip='e' if s<0 else 'w'); Z.box(x+s*.40,y-.11,0,x+s*.43,y+.11,H,'hull_white',.004)
            for zz in (1.3,3.6,5.9): Z.face([(x+s*.12+(.2*math.cos(math.tau*k/10)+.1)*s*.5,y-.022,zz+.16*math.sin(math.tau*k/10)) for k in range(10)][::(1 if s>0 else -1)],'black'); 
            Q=[(x+s*.42,H),(x+s*1.5,H),(x+s*.42,H-1.1)]
            for d in (-.02,.02): P=[(q[0],y+d,q[1]) for q in Q]; Z.face(P if (s>0)==(d>0) else P[::-1],'hull_white')
        Z.box(x0,y-.03,H-.75,x1,y+.03,H,'hull_white',skip='t'); Z.box(x0,y-.16,H-.78,x1,y+.16,H-.74,'hull_white',.004)
    for (x,s) in ((x0,1),(x1,-1)):
        for zz in (2.6,5.2): Z.box(x,y0,zz-.02,x+s*.36,y1,zz+.02,'hull_white',skip='e' if s<0 else 'w'); Z.box(x+s*.33,y0,zz-.09,x+s*.36,y1,zz+.09,'hull_white')
    for (y,n,ops) in ((y0,1,(o-5.4,o-3.2)),(y1,-1,(o-8.4,o-5.6))):
        for i in range(11):
            x=x0+1.2+i*2.16; 
            zz=2.4 if n>0 and ops[0]<x<ops[1] else 0; tz=H
            if n<0 and ops[0]<x<ops[1]: Z.box(x-.02,y+n*.0,0,x+.02,y+n*.26,3.7,'hull_white'); zz=6.8
            Z.box(x-.02,min(y,y+n*.28),zz,x+.02,max(y,y+n*.28),tz,'hull_white'); Z.box(x-.09,min(y+n*.26,y+n*.29),zz,x+.09,max(y+n*.26,y+n*.29),tz,'hull_white')
    # крышка люка с открытой щелью: снег и лунный свет
    Z.box(o-4.2,11.5,H-.30,o+5.2,24.5,H-.16,'steel_yellow',.02); [Z.box(o-4.2,11.5+i*2.17-.06,H-.42,o+5.2,11.5+i*2.17+.06,H-.28,'steel_yellow',.01) for i in range(7)]
    Z.box(o-.7,16.4,H-.45,o+1.9,19.0,H-.42,'em_cold'); Z.light(o+.6,17.7,H-.6,(.55,.75,1),5200,2.4,2.4,kind='spot',angle=36,rng=12); [Z.box(o+.6+a*1.4-.08,16.3,H-.52,o+.6+a*1.4+.08,19.1,H-.36,'steel_yellow',.01) for a in (-1,1)]; [Z.box(o-.8,17.7+a*1.4-.08,H-.52,o+2.0,17.7+a*1.4+.08,H-.36,'steel_yellow',.01) for a in (-1,1)]
    for i in range(5): a=r.uniform(0,6.28); q=r.uniform(.6,1.2); Z.rock((o+.6+math.cos(a)*r.uniform(0,1.2),17.7+math.sin(a)*r.uniform(0,1.2),-.05),(q,q*.8,.22),'snow',seed=i,nu=14,nv=6,amp=.25)
    # контейнеры
    CN=[(-7.6,10.2,0,'container_g'),(1.0,8.8,90,'container_r'),(7.4,10.5,0,'container_b'),(-4.4,17.4,90,'container_b'),(6.3,17.2,90,'container_g'),(-7.2,24.6,0,'container_r'),(9.9,15.6,90,'container_r')]
    for (x,y,a,m) in CN: container(Z,o+x,y,0,a,m)
    for (x,y,a,m) in ((7.1,10.6,3,'container_r'),(-4.5,17.0,88,'container_g'),(-7.7,24.5,-3,'container_b'),(9.9,15.6,90,'container_g')): container(Z,o+x,y,2.56,a,m)
    can(Z,o-9.7,16.6,0,90,'container_b','ca1',6.0,.95); can(Z,o+1.8,25.3,0,180,'container_g','ca2',6.0,.95)
    Z.ent('pickup',o-9.7,14.6,.2,0,kind='medkit'); Z.prop('wooden_military_crate',o+4.2,25.8,.13,85); Z.ent('pickup',o+4.2,25.8,.62,0,kind='medkit')
    # груз: клетки с кристаллами, вездеход под брезентом, бочки, ящики
    cratec(Z,o+.4,14.0,0,12); cratec(Z,o+1.9,14.4,0,-20,.8); cratec(Z,o-1.4,21.3,0,30,.9)
    for (x,y,a) in ((-1.9,5.6,8),(-1.0,5.75,-4),(-1.5,5.65,3)): pass
    Z.prop('snowcat',o+5.4,28.6,0,96,.9) if False else None
    for (x,y,a,zz) in ((-1.7,5.7,5,0),(-.75,5.6,-3,0),(-1.2,5.65,12,.8),(4.6,6.2,20,0),(5.6,6.0,-6,0),(8.9,21.5,10,0),(-10.9,28.6,4,0),(-10.8,29.6,-6,0),(-10.85,29.1,20,.8),(3.0,20.9,33,0)): Z.prop('wooden_crate_02',o+x,y,zz,a,1.0)
    for (x,y) in ((-11.2,6.2),(-10.7,6.9),(3.5,12.6),(4.0,13.2),(-2.3,28.6)): Z.prop('Barrel_01',o+x,y,0,r.uniform(0,360))
    for (x,y) in ((8.6,6.4),(9.1,7.0),(-6.6,20.6)): Z.ent('barrel',o+x,y,0,0)
    Z.prop('hand_truck',o+3.4,5.6,0,150); Z.prop('old_military_compressor',o-11.0,21.4,0,85); Z.prop('industrial_storage_cart',o+11.0,24.3,0,90) if False else None; Z.prop('metal_jerrycan',o-2.6,8.2,0,20); Z.prop('trashbag',o+11.2,6.4,0,0); Z.prop('propane_tank',o-11.3,12.4,0,0)
    # антресоль на севере, трап на востоке
    g=4.0
    Z.floor(x0,31.4,x1,y1,g,'grate',seg=2,thick=.12); Z.floor(x0,31.4,x1,y1,g-.12,'steel_dark',up=False,col=False,seg=2); Z.floor(o+9.6,27.6,x1,31.4,g,'grate',seg=2,thick=.12); Z.floor(o+9.6,27.6,x1,31.4,g-.12,'steel_dark',up=False,col=False,seg=2)
    Z.box(x0,31.4,g-.26,o+9.6,31.48,g,'steel_yellow',.01); Z.box(o+9.6,27.6,g-.26,o+9.68,31.4,g,'steel_yellow',.01); Z.box(x0,y1-.08,g-.26,x1,y1,g-.12,'steel_yellow',.01)
    for x in (-9,-4.5,0,4.5): Z.box(o+x-.07,31.42,0,o+x+.07,31.56,g-.12,'steel_grey',.01,col=True); Z.box(o+x-.05,31.5,g-.3,o+x+.05,y1,g-.12,'steel_grey',.01)
    Z.stairs(o+9.8,20.6,o+11.6,27.6,0,g,22,'checker','y'); Z.railing([(x0+.1,31.5),(o+9.7,31.5),(o+9.7,27.65)],g)
    vent(Z,'y',y1,o+2.0,6.4,1.6,.8,-1); runs(Z,x0+.6,0,y0+.3,y1-.2,6.7,('rust','steel_plain','steel_red')); runs(Z,o+10.6,0,y0+.3,y1-.2,7.0,('steel_plain','ship_blue')); tray(Z,x0+1.6,31.9,x1-.6,31.9,6.9,.4,7,7.2)
    Z.prop('utility_box_02',o-4.6,33.7,g,0,1,None); Z.prop('korean_fire_extinguisher_01',o-9.2,33.75,g,0,1,None); locker(Z,o+3.2,33.6,g,180); locker(Z,o+3.9,33.6,g,180,True); Z.ent('pickup',o+5.2,33.3,g+.05,0,kind='medkit')
    Z.ent('door',o-7.0,34.15,g,0,id='da',w=2.0,h=2.5,style='slide',lock='')
    # свет: редкие лампы, между ними темнота
    for (x,y,z,w,k) in ((-4.3,5.6,3.4,240,0),(8.6,8.0,6.4,900,1),(-8.2,13.0,6.4,900,0),(3.6,22.6,6.4,1000,0),(-7.6,28.4,3.7,420,1),(10.7,29.0,6.4,480,0)):
        Z.cyl((o+x,y,min(H-.1,z+1.6) if z>4 else z+.25),(o+x,y,z+.05),.018,'cable',6,caps=False); Z.cyl((o+x,y,z+.12),(o+x,y,z-.24),.10,'steel_green',18,r1=.34); Z.cyl((o+x,y,z-.25),(o+x,y,z-.18),.15,'em_warm',14); Z.light(o+x,y,z-.3,WARM,w,.35,.35,kind='spot',angle=88,rng=9,blink=k)
    lampc(Z,'y',y1,o-5.2,6.2,-1,(.3,1,.5),'em_green',26,5); lampc(Z,'x',x1,22.0,2.9,-1,RED,'em_red',34,6); lampc(Z,'x',x0,21.0,3.0,1,RED,'em_red',28,6)
    Z.decal('sign_brig',(o-7.4,33.98,7.1),(0,-1,0),3.2,.8); Z.decal('hazard_floor',(o+10.7,20.0,0),(0,0,1),1.8,.4); Z.decal('oil',(o-2.5,12.6,0),(0,0,1),4,4); Z.decal('oil',(o+3.6,27.6,0),(0,0,1),5,5,1); Z.decal('water',(o+.4,18.2,0),(0,0,1),4.5,4.5); Z.decal('leak1',(x0+.01,14.0,4.6),(1,0,0),2.4,6); Z.decal('leak1',(x1-.01,11.4,4.8),(-1,0,0),2.4,6)
    # обход: маршруты трёх часовых
    Z.ent('spawn',o-2.4,13.0,0,0,kind='soldier',trig='watch',calm=1,route=[(o-2.4,13.0,0),(o-2.4,21.8,0),(o-10.8,21.6,0),(o-10.9,12.6,0),(o-3.2,12.4,0)])
    Z.ent('spawn',o+3.4,21.8,0,0,kind='soldier',trig='watch',calm=1,route=[(o+3.6,22.0,0),(o+3.4,13.2,0),(o+3.4,7.0,0),(o+3.4,13.6,0),(o+3.8,22.4,0),(o+8.4,22.8,0)])
    Z.ent('spawn',o-6.0,32.6,g,90,kind='soldier',trig='watch',calm=1,route=[(o-9.8,32.6,g),(o+8.0,32.6,g),(o+10.8,29.0,g),(o+8.0,32.6,g)])
    Z.ent('den',o-9.7,15.0,.15,0,id='ca1',via='cave') if False else None
    Z.ent('mark',o-10.0,2.0,.02,0,id='startZA'); Z.ent('mark',o-5.0,3.0,.02,0,id='guard'); Z.ent('mark',o,18,1.6,0,id='midZA')
    Z.ent('trigger',o-4.3,5.8,1.2,0,id='za_hold',s=[2.4,2.0,2.4]); Z.ent('trigger',o+10.7,29.5,5,0,id='za_top',s=[2.4,3,2.4])
    return Z
def jar(Z,x,y,z,r,h,liq):
    """банка с образцом"""
    Z.cyl((x,y,z),(x,y,z+h*.86),r*.93,liq if False else 'glass_dirty',14) if False else None
    for i in range(12):
        a,b=math.tau*i/12,math.tau*(i+1)/12; Z.face([(x+math.cos(a)*r,y+math.sin(a)*r,z),(x+math.cos(b)*r,y+math.sin(b)*r,z),(x+math.cos(b)*r,y+math.sin(b)*r,z+h*.84),(x+math.cos(a)*r,y+math.sin(a)*r,z+h*.84)],liq,[(i/12,0),((i+1)/12,0),((i+1)/12,1),(i/12,1)],buf=Z.glass)
    Z.cyl((x,y,z+h*.84),(x,y,z+h),r*1.08,'steel_dark',14); Z.rock((x,y,z+h*.38),(r*.55,r*.5,h*.26),'seabed',seed=int(x*37+y*11)%99,nu=8,nv=6,amp=.6)
def cab(Z,x0,y0,x1,y1,z,h,n,face='w'):
    """железная тумба: дверцы, ручки, столешница"""
    Z.box(x0,y0,z,x1,y1,z+h-.05,'ship_lo',.015,col=True); Z.box(x0-.03,y0-.03,z+h-.05,x1+.03,y1+.03,z+h,'steel_plain',.01)
    for i in range(n):
        if face=='w': a,b=y0+(y1-y0)*i/n,y0+(y1-y0)*(i+1)/n; Z.box(x0-.02,a+.03,z+.08,x0,b-.03,z+h-.10,'ship_lo',.006); Z.box(x0-.045,b-.12,z+h*.55,x0-.02,b-.09,z+h*.55+.14,'chrome',.004)
        else: a,b=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n; Z.box(a+.03,y0-.02,z+.08,b-.03,y0,z+h-.10,'ship_lo',.006); Z.box(b-.12,y0-.045,z+h*.55,b-.09,y0-.02,z+h*.55+.14,'chrome',.004)
# ---------- лаборатория образцов и оружейная
def optable(Z,x,y,z,rot=0):
    """стол вскрытия: сталь, желоб, лампа-«ромашка» над ним"""
    M=T(x,y,z,rot); Z.box(-1.25,-.5,.82,1.25,.5,.90,'chrome',.02,M=M); Z.box(-1.2,-.52,.90,1.2,-.46,.95,'chrome',.01,M=M); Z.box(-1.2,.46,.90,1.2,.52,.95,'chrome',.01,M=M); Z.box(-.32,-.28,.1,.32,.28,.82,'steel_plain',.03,M=M); Z.box(-.6,-.42,0,.6,.42,.1,'steel_dark',.03,M=M); Z.col(-1.25,-.5,0,1.25,.5,.9,'metal',M)
    q=M@Vector((0,0,2.35)); Z.cyl(q,q+Vector((0,0,.10)),.62,'plaster_white',28,r1=.5); Z.cyl(q+Vector((0,0,.10)),q+Vector((0,0,1.95)),.035,'chrome',10)
    for i in range(7): a=math.tau*i/6; p=q+(Vector((math.cos(a)*.38,math.sin(a)*.38,0)) if i<6 else Vector()); Z.cyl(p-Vector((0,0,.02)),p,.13,'em_cool',18)
    Z.light(q.x,q.y,q.z-.08,(.88,.96,1),380,.8,.8,kind='spot',angle=74,rng=8)
def cell(Z,x0,x1,y0,y1,z,h,kind,col,mat):
    """камера с образцом: кафель, решётка в полу, яркий свет, бронестекло на лабораторию (y0)"""
    c=(x0+x1)/2; Z.room(x0,y0,x1,y1,z,z+h,'grate','tile_white','ceiling',ops={'s':[(x0,x1,z,z+h)]}); Z.floor(x0,y0,x1,y1,z-.18,'black',col=False)
    Z.trim(x0,y0,x1,y1,z,.12,.03,'steel_dark',{'s':[(x0,x1)]}); vent(Z,'y',y1,c,z+h-.75,.9,.4,-1); Z.box(c-.9,y1-.9,z+h-.12,c+.9,y1-.5,z+h-.02,'steel_grey',.01); Z.box(c-.8,y1-.85,z+h-.14,c+.8,y1-.55,z+h-.11,mat); Z.light(c,y1-.7,z+h-.2,col,150,1.6,.3,rng=6)
    Z.decal('blood_wall_g',(c-.5,y1-.01,z+1.2),(0,-1,0),1.6,1.6); Z.decal('grime_floor',(c,(y0+y1)/2,z),(0,0,1),2.6,2.6); Z.rooms.append((x0,y0-.05,z-.5,x1,y1,z+h)); Z.den('cl_'+kind,c,(y0+y1)/2+.2,z+.02,via='cell')
def zb():
    Z=Zone('ZB'); r=Z.rng; o=O; g=4.0; H=8.4; x0,x1,y0,y1=o-12,o+6,34.3,50.0
    CX=[(-7.7,-4.5,'carrier',(.72,1,.62),'em_green'),(-3.9,-.7,'spitter',(.75,.95,1),'em_cool'),(-.1,3.1,'hound',(.5,.85,1),'em_blue')]
    on=[(o+a,o+b,g+.12,g+2.95) for (a,b,_,_,_) in CX]+[(o-11.3,o-9.5,g,g+2.4)]; oe=[(36.4,37.8,g,g+2.3),(43.4,46.6,g+.95,g+2.35),(47.6,48.8,g,g+2.2)]
    deck(Z,x0,y0,x1,y1,g,'tile_floor',seg=2); head(Z,x0,y0,x1,y1,H,2.0,h=.3)
    bhd(Z,'y',y0,x0,x1,g,H,1,[(o-8,o-6,g,g+2.5)],split=1.3,step=1.8); bhd(Z,'y',y1,x0,x1,g,H,-1,on,split=1.3,step=1.8); bhd(Z,'x',x0,y0,y1,g,H,1,(),split=1.3,step=1.75); bhd(Z,'x',x1,y0,y1,g,H,-1,oe,split=1.3,step=1.75)
    Z.trim(x0,y0,x1,y1,g,.12,.04,'steel_dark',{'s':[(o-8.2,o-5.8)],'n':[(o-11.5,o-9.3)],'e':[(36.2,38.0),(47.4,49.0)]})
    # камеры
    for (a,b,k,c,m) in CX:
        cell(Z,o+a,o+b,50.3,53.6,g,3.1,k,c,m); Z.frame('y',50.0,50.3,o+a,o+b,g+.12,g+2.95,'steel_yellow',.10,.10,'steel_dark',sill=False); Z.box(o+a,50.0,g,o+b,50.3,g+.12,'steel_dark',.01,col=True); Z.box(o+a,49.92,g+.08,o+b,50.05,g+.14,'steel_yellow',.01); Z.box(o+a-.3,49.7,g,o+a-.1,50.0,g+2.9,'steel_grey',.02)
        Z.ent('glass',o+(a+b)/2,50.12,g+1.54,0,w=b-a-.02,h=2.80,nonav=1,id='cg_'+k); Z.decal('sign_bio',(o+(a+b)/2,49.98,g+3.5),(0,-1,0),1.0,1.0); lampc(Z,'y',50.0,o+(a+b)/2,g+3.25,-1,c,m,16,4) if False else None
    # выход: коридор на север
    Z.room(o-11.5,50.3,o-9.3,59.7,g,g+2.7,'hull_deck','ship_lo','ship_hi',ops={'s':[(o-11.3,o-9.5,g,g+2.4)],'n':[(o-11.3,o-9.5,g,g+2.5)],'e':[(55.2,56.4,g,g+2.2)]},split=1.25,wl2='ship_hi'); coam(Z,'y',50.0,50.3,o-11.3,o-9.5,g,g+2.4)
    Z.rooms.append((o-11.6,50.2,g-.5,o-9.2,59.8,g+2.8)); runs(Z,o-11.3,0,50.4,59.6,g+2.5,('rust','steel_plain','steel_red')); [Z.box(o-11.5,y-.05,g+2.42,o-9.3,y+.05,g+2.44,'ship_hi') or Z.box(o-11.5,y-.012,g+2.44,o-9.3,y+.012,g+2.7,'ship_hi') for y in (51.6,53.2,54.8,56.4,58.0)]
    for y in (52.4,57.2): port(Z,'x',o-11.5,y,g+1.65,1,.2,'em_cold'); Z.light(o-11.3,y,g+1.65,(.5,.72,1),26,.3,.3,rot=(0,-90,0),rng=4)
    lampc(Z,'x',o-9.3,53.6,g+2.2,-1,WARM,'em_warm',34,5); lampc(Z,'x',o-9.3,58.2,g+2.2,-1,RED,'em_red',24,5,blink=1); Z.ent('door',o-10.4,59.85,g,0,id='db',w=1.8,h=2.5,style='slide',lock='zb_clear')
    side(Z,'x',o-9.3,-1,54.4,58.8,4.6,g,2.6,[(55.2,56.4,g,g+2.2)],'hull_deck','ship_lo','ship_hi',k=.9,split=1.25,wl2='ship_hi',mat='ship_orange'); Z.den('sb1',o-5.6,57.6,g+.02); Z.prop('steel_frame_shelves_03',o-7.0,58.5,g,0); Z.prop('plastic_crate_02',o-5.2,55.0,g,20); Z.ent('pickup',o-7.0,58.2,g+.9,0,kind='battery'); Z.ent('crate',o-8.4,58.2,g,6)
    # стол, «Зев», лаборатория
    optable(Z,o-3.6,41.6,g,8); Z.ent('mark',o-3.6,41.6,g+.95,0,id='zb_table'); Z.decal('blood_pool_g',(o-3.2,40.6,g),(0,0,1),2.2,2.2); Z.decal('blood_drag',(o-4.4,43.6,g),(0,0,1),1.2,2.6,.3)
    M=T(o+1.6,40.6,g,0); Z.box(-.75,-.45,0,.75,.45,.88,'steel_grey',.02,M=M,col=True); Z.box(-.8,-.5,.88,.8,.5,.93,'steel_dark',.01,M=M); Z.box(-.55,-.30,.93,.55,.30,.97,'em_green',.005,M=M); [Z.cyl(M@Vector((a*.66,b*.38,.93)),M@Vector((a*.66,b*.38,1.85)),.018,'chrome',8) for a in (-1,1) for b in (-1,1)]; Z.box(-.72,-.44,1.85,.72,.44,1.93,'steel_yellow',.015,M=M); Z.light(o+1.6,40.6,g+1.8,(.45,1,.3),90,.8,.4,rng=5); Z.light(o+1.6,40.6,g+1.02,(.45,1,.3),40,.8,.4,rot=(180,0,0),rng=4,dyn=False)
    Z.ent('pickup',o+1.6,40.6,g+1.12,90,kind='zev'); Z.decal('hazard_floor',(o+1.6,39.7,g),(0,0,1),2.4,.4); Z.decal('hazard_floor',(o+1.6,41.5,g),(0,0,1),2.4,.4)
    lab_bench(Z,o-1.0,34.85,g,180,3.0); lab_bench(Z,o+2.6,34.85,g,180,3.0); Z.prop('industrial_microscope',o-1.6,34.8,g+.91,10,1,None); Z.prop('chemistry_set',o-.4,34.8,g+.91,0,1,None); Z.prop('vintage_microscope',o+2.2,34.8,g+.91,-20,1,None); Z.prop('classic_laptop',o+3.2,34.9,g+.91,180,1,None); Z.prop('metal_stool_01',o-1.2,35.8,g,0); Z.prop('metal_stool_01',o+2.4,35.7,g,40)
    for (x,y,l) in ((4.9,40.2,'liq_green'),(4.9,41.9,'liq_dead')): tank(Z,o+x,y,g,.55,2.9,l)
    Z.ent('tankbody',o+4.9,40.2,g,0,k=1); Z.ent('tankbody',o+4.9,41.9,g,0,k=2); Z.light(o+4.9,40.2,g+1.4,(.3,1,.55),50,.3,.3,rng=5); console(Z,o-6.4,46.2,g,0,1.8); console(Z,o-6.4,47.1,g,180,1.8) if False else None; rack(Z,o-11.5,47.6,g,-90); rack(Z,o-11.5,48.4,g,-90); Z.prop('tool_cart',o-5.6,42.6,g,70); Z.prop('medical_box',o-1.6,42.6,g,30) ; Z.prop('wheelchair_01',o-8.2,48.2,g,200)
    # обстановка: пульты у простенков, острова столов, стеллаж с образцами, баллоны, шторы, кабели
    for x in (-4.2,-.4): console(Z,o+x,49.45,g,0,.62)
    for (x,y,a) in ((-8.4,40.6,90),(-7.55,40.6,-90),(2.4,43.6,0),(2.4,44.45,180)): lab_bench(Z,o+x,y,g,a,2.4,.8,shelf=False)
    for (x,y,n,a) in ((-8.3,39.9,'industrial_microscope',90),(-7.6,41.2,'classic_laptop',-60),(-8.4,41.3,'bunsen_burner',0),(1.8,43.6,'chemistry_set',0),(3.0,44.4,'vintage_microscope',150),(3.2,43.7,'retro_multimeter',20)): Z.prop(n,o+x,y,g+.91,a,1,None)
    for i in range(5): jar(Z,o+1.5+i*.42,44.55,g+.91,.09,.30,['liq_green','liq_dead','liq_green','liq_dead','liq_green'][i])
    for i in range(3): jar(Z,o-7.95,39.7+i*.35,g+.91,.08,.26,'liq_green')
    for k,(x,y) in enumerate(((-11.65,36.9),(-11.65,37.8))):
        for j in range(4): Z.box(o+x-.28,y-.42,g+.35+j*.5,o+x+.28,y+.42,g+.38+j*.5,'steel_grey',.006); [jar(Z,o+x-.02,y-.28+i*.28,g+.38+j*.5,.085,.30,['liq_green','liq_dead'][(i+j+k)%2]) for i in range(3) if (i*3+j+k)%4]
        [Z.box(o+x+a*.26-.02,y+b*.4-.02,g,o+x+a*.26+.02,y+b*.4+.02,g+2.0,'steel_dark') for a in (-1,1) for b in (-1,1)]; Z.col(o+x-.28,y-.42,g,o+x+.28,y+.42,g+2.0,'metal')
    for (x,y,m) in ((-9.0,34.75,'steel_blue'),(-9.4,34.75,'steel_red'),(-9.8,34.75,'steel_blue'),(-5.0,34.7,'steel_yellow')): Z.cyl((o+x,y,g),(o+x,y,g+1.35),.15,m,18); Z.cyl((o+x,y,g+1.35),(o+x,y,g+1.45),.15,m,18,r1=.05); Z.cyl((o+x,y,g+1.45),(o+x,y,g+1.58),.035,'copper',8); Z.col(o+x-.15,y-.15,g,o+x+.15,y+.15,g+1.5,'metal')
    Z.cyl((o-6.2,37.9,H-1.1),(o-1.0,37.9,H-1.1),.02,'chrome',8)
    for i in range(9): x=o-6.1+i*.27; yy=37.86+(i%2)*.05; Z.pane([(x,yy,g+.30),(x+.29,yy,g+.30),(x+.29,yy,H-1.12),(x,yy,H-1.12)],'pvc')
    for (a,b,c,d) in ((-5.0,49.9,-3.4,42.2),(3.2,49.9,1.7,41.0),(-11.8,40.0,-4.6,41.4)): Z.cable((o+a,b,H-.9),(o+c,d,g+2.35 if c>0 else H-.5),.7,.022,'cable',12)
    Z.prop('steel_frame_shelves_01',o-2.6,34.8,g,180,1.0) if False else None; Z.prop('plastic_crate_01',o-5.0,48.9,g,12); Z.prop('plastic_crate_02',o-5.1,48.9,g+.0,12) if False else None; Z.prop('metal_trash_can',o+5.4,35.0,g,0); Z.prop('industrial_pastic_container',o+5.3,48.9,g,20); Z.prop('trashbag',o-9.0,49.3,g,40)
    for (x,y,s_) in ((-3.8,43.0,3.5),(2.0,39.0,3),(-9.0,44.0,4),(3.6,47.6,3)): Z.decal('grime_floor',(o+x,y,g),(0,0,1),s_,s_,x)
    for x in (-6.0,1.4): vent(Z,'y',y0,o+x,g+3.2,.9,.5,1)
    # ниша с костюмом
    Z.box(x0,43.0,g,x0+.5,43.15,g+2.5,'steel_yellow',.02,col=True); Z.box(x0,44.85,g,x0+.5,45.0,g+2.5,'steel_yellow',.02,col=True); Z.box(x0,43.0,g+2.35,x0+.5,45.0,g+2.5,'steel_yellow',.02); Z.box(x0+.02,43.15,g+.10,x0+.06,44.85,g+2.35,'steel_dark'); Z.box(x0+.02,43.15,g,x0+1.1,44.85,g+.10,'checker',.02,col=True); [Z.box(x0+.44,y-.03,g+.3,x0+.5,y+.03,g+2.2,'em_cool',.004) for y in (43.2,44.8)]; Z.light(x0+.9,44.0,g+2.3,COOL,120,.9,.3,rng=5); Z.ent('mark',o-11.35,44.0,g+1.22,0,id='zb_suit'); Z.decal('num4',(x0+.08,44.0,g+2.0),(1,0,0),.4,.4)
    # кабинет наблюдателя
    Z.room(o+6.3,42.6,o+12,50.0,g,g+2.9,'lino','ship_lo','ship_hi',ops={'w':oe[1:]},split=1.0,wl2='ship_hi'); Z.rooms.append((o+6.15,42.5,g-.5,o+12.2,50.1,g+3)); Z.frame('x',o+6.0,o+6.3,43.4,46.6,g+.95,g+2.35,'steel_dark',.08,.05,'steel_grey',sill=False); Z.box(o+6.0,43.4,g+.9,o+6.3,46.6,g+.95,'steel_dark',.01); Z.col(o+6.05,43.4,g,o+6.25,46.6,g+2.35,'glass'); Z.pane([(o+6.15,43.4,g+.95),(o+6.15,46.6,g+.95),(o+6.15,46.6,g+2.35),(o+6.15,43.4,g+2.35)],'glass'); coam(Z,'x',o+6.0,o+6.3,47.6,48.8,g,g+2.2)
    Z.ent('door',o+6.15,48.2,g,90,id='dbo',w=1.2,h=2.2,style='slide',lock='zb_office'); console(Z,o+7.0,45.0,g,-90,2.6); Z.prop('metal_office_desk',o+10.6,43.3,g,0); Z.prop('television_02',o+10.9,43.2,g+.79,170,1,None); Z.prop('SchoolChair_01',o+10.4,44.2,g,-160); locker(Z,o+11.65,46.0,g,-90); locker(Z,o+11.65,46.6,g,-90,True); Z.prop('wall_clock',o+9.2,49.96,g+2.1,0,1,None); port(Z,'x',o+12,48.4,g+1.65,-1,.2,'em_cold'); Z.tube_light(o+9.2,46.4,g+2.9,'y',color=WARM,mat='em_warm',power=52); Z.ent('mark',o+7.75,45.0,g,0,id='zb_obs'); Z.ent('mark',o+10.6,49.0,g,0,id='zb_obs2')
    Z.ent('button',o+8.6,42.72,g+1.3,180,id='sw_arm',label='ОТКРЫТЬ ОРУЖЕЙНУЮ'); Z.box(o+8.35,42.6,g+1.0,o+8.85,42.68,g+1.6,'steel_yellow',.01); Z.ent('pickup',o+11.0,43.4,g+.83,0,kind='battery'); fake_door(Z,'y',50.0,o+10.6,g,-1,1.0,2.15,'steel_blue'); Z.den('ob1',o+10.6,49.2,g+.02,via='door'); Z.ent('tape',o+10.0,43.3,g+.80,10,id='log_lab')
    # оружейная
    Z.room(o+6.3,34.3,o+12,42.3,g,g+2.9,'checker','steel_dark','ship_hi',ops={'w':[(36.4,37.8,g,g+2.3)]},split=1.4,wl2='ship_hi'); Z.rooms.append((o+6.15,34.2,g-.5,o+12.2,42.4,g+3)); Z.frame('x',o+6.0,o+6.3,36.4,37.8,g,g+2.3,'hazard',.14,.08,'steel_dark'); Z.ent('door',o+6.15,37.1,g,90,id='dba',w=1.4,h=2.3,style='slide',lock='sw_arm')
    for i,(y,k,zz) in enumerate(((35.4,'pistol',1.1),(36.6,'shotgun',1.1),(37.8,'rifle',1.1),(39.0,'arcgun',1.1),(40.2,'crowbar',1.1))): cab(Z,o+11.2,y-.6,o+12,y+.6,g,.94,2); Z.box(o+11.9,y-.55,g+.94,o+11.96,y+.55,g+2.1,'steel_dark',.01); [Z.cyl((o+11.86,y+a,g+.98),(o+11.90,y+a,g+.98),.02,'chrome',8) for a in (-.4,.4)]; Z.box(o+11.86,y-.45,g+2.06,o+11.94,y+.45,g+2.12,'em_cool'); Z.ent('pickup',o+11.55,y,g+1.0,90,kind=k); Z.light(o+11.6,y,g+2.02,COOL,24,.1,.8,rng=3,dyn=i%2==0)
    for (x,y,k) in ((8.0,41.8,'grenade'),(8.7,41.8,'mine'),(9.4,41.8,'ammo_rifle'),(10.1,41.8,'ammo_shotgun'),(7.3,41.8,'ammo_pistol')): Z.ent('pickup',o+x,y,g+.95,0,kind=k)
    cab(Z,o+6.9,41.5,o+10.6,42.3,g,.92,5,'s'); locker(Z,o+8.0,34.62,g,180); locker(Z,o+8.45,34.62,g,180); locker(Z,o+10.4,34.62,g,180,True); Z.decal('hazard_floor',(o+9.2,38.2,g),(0,0,1),4.4,.4); Z.decal('grime_floor',(o+8.6,38,g),(0,0,1),4,4); runs(Z,o+6.7,0,34.4,42.2,g+2.65,('rust','steel_plain','ship_blue')); Z.prop('wooden_military_crate',o+7.2,34.9,g,90); Z.prop('wooden_military_crate',o+7.25,34.9,g+.47,80); Z.ent('pickup',o+7.3,35.9,g+.05,0,kind='cells'); Z.ent('pickup',o+9.4,34.8,g+.05,0,kind='battery'); Z.ent('charger',o+11.94,41.6,g+1.2,-90); Z.tube_light(o+9.0,38.2,g+2.9,'y',color=(1,.93,.82),power=60)
    # свет, трубы, короба с тварями
    for (x,y,w,k,off) in ((-9.4,38.0,52,0,0),(-9.4,46.0,46,1,0),(2.6,46.2,0,0,1),(2.6,37.2,46,0,0),(-3.2,46.4,40,2,0)): Z.tube_light(o+x,y,H-.3,'x',mat='em_cool',color=COOL,power=w,blink=k,off=bool(off),drop=.5)
    duct(Z,'vb1',o-12,38.6,g+2.7,1,0,1.1,.8,.6,air=True); duct(Z,'vb2',o+4.4,50.0,g+3.35,0,-1,1.1,.75,.6,air=True); runs(Z,o-11.4,0,y0+.2,y1-.2,H-.75,('steel_red','steel_plain','ship_blue','rust')); tray(Z,x0+.4,48.6,x1-.3,48.6,H-.9,.4,7,H-.3); runs(Z,x0+.2,x1-.2,35.0,0,H-.8,('steel_plain','steel_yellow'),ax='x')
    Z.decal('sign_lab9',(o-7.0,34.32,g+3.1),(0,1,0),3.2,.8); Z.decal('grime1',(x0+.01,36.4,g+2.4),(1,0,0),2.2,2.6); Z.decal('leak1',(x1-.01,40.6,g+2.9),(-1,0,0),1.6,2.8); Z.decal('poster3',(x0+.15,41.2,g+1.9),(1,0,0),.7,1.0)
    Z.ent('trigger',o-7,36.8,g+1.2,0,id='zb_in',s=[4,2,2.6]); Z.ent('pickup',o-10.9,35.2,g+.05,0,kind='medkit'); Z.ent('charger',o-3.0,34.42,g+1.25,0) if False else None
    for (k,x,y,t,d) in (('mite',-11,38.6,'zb_w1','vb1 vb2'),('mite',4.4,49.0,'zb_w1','vb2 vb1'),('mite',-11,38.6,'zb_w1','vb1 sb1'),('carrier',-5.6,57.6,'zb_w1','sb1'),('soldier',-10.4,58.6,'zb_w2','sb1 ob1'),('soldier',10.6,49.0,'zb_w2','ob1'),('soldier',-5.6,57.6,'zb_w2','sb1'),('mite',4.4,49,'zb_w2','vb2 vb1')): Z.ent('spawn',o+x,y,g,0,kind=k,trig=t,dens=d.split())
    Z.ent('mark',o-7,38.6,g,0,id='zb_mid')
    return Z
# ---------- машинное отделение и затопленный отсек
def diesel(Z,x,y,z,L=13.0,mat='ship_blue'):
    """главный дизель: рама, картер с лючками, цилиндры, крышки, коллекторы, площадка обслуживания"""
    w=1.55; Z.box(x-w-.35,y-L/2-.3,z,x+w+.35,y+L/2+.3,z+.35,'conc_dirty',.05,col=True); Z.box(x-w,y-L/2,z+.35,x+w,y+L/2,z+1.95,mat,.06,col=True); Z.box(x-w+.35,y-L/2+.15,z+1.95,x+w-.35,y+L/2-.15,z+3.0,mat,.08,col=True); n=8
    for i in range(n):
        c=y-L/2+.9+i*(L-1.8)/(n-1)
        for s in (-1,1):
            Z.box(x+s*w-.02*(s<0)-.0,c-.52,z+.6,x+s*w+.05*s,c+.52,z+1.5,'steel_grey',.02); [Z.cyl((x+s*(w+.04),c+a*.44,z+1.05+b*.36),(x+s*(w+.09),c+a*.44,z+1.05+b*.36),.03,'chrome',6) for a in (-1,1) for b in (-1,1)]; Z.cyl((x+s*(w+.04),c,z+1.05),(x+s*(w+.12),c,z+1.05),.10,'steel_red',12)
            Z.cyl((x+s*(w-.2),c,z+1.95),(x+s*(w-.2),c,z+3.05),.055,'steel_plain',8)
            Z.pipe([(x+s*.55,c,z+3.35),(x+s*1.15,c,z+3.35),(x+s*1.15,c,z+3.05)],.05,'copper',8,0)
        Z.cyl((x,c,z+3.0),(x,c,z+3.42),.56,'steel_dark',18); Z.cyl((x,c,z+3.42),(x,c,z+3.60),.50,'steel_yellow',18); Z.box(x-.18,c-.30,z+3.60,x+.18,c+.30,z+3.80,'steel_dark',.03); [Z.cyl((x+math.cos(a)*.48,c+math.sin(a)*.48,z+3.42),(x+math.cos(a)*.48,c+math.sin(a)*.48,z+3.50),.035,'chrome',6) for a in [math.tau*k/8 for k in range(8)]]
    Z.pipe([(x-1.05,y-L/2+.3,z+3.95),(x-1.05,y+L/2-.3,z+3.95),(x-1.05,y+L/2-.3,z+8.6)],.30,'rust',16,2.4); Z.pipe([(x+1.05,y-L/2+.3,z+3.9),(x+1.05,y+L/2-1.0,z+3.9)],.22,'steel_plain',14,2.4); [Z.cyl((x-1.05,y-L/2+.9+i*(L-1.8)/(n-1),z+3.65),(x-.3,y-L/2+.9+i*(L-1.8)/(n-1),z+3.45),.09,'rust',8) for i in range(n)]
    Z.cyl((x,y+L/2,z+1.3),(x,y+L/2+.9,z+1.3),.85,'steel_yellow',28); Z.cyl((x,y+L/2+.9,z+1.3),(x,y+L/2+1.05,z+1.3),.4,'chrome',18); Z.col(x-.85,y+L/2,z,x+.85,y+L/2+1.05,z+2.1,'metal'); Z.box(x-.9,y+L/2+.05,z,x+.9,y+L/2+.9,z+.5,'steel_dark',.03)
    Z.box(x-w-.05,y-L/2-.55,z+.9,x-w+.9,y-L/2,z+2.0,'steel_grey',.03); 
    for i in range(3): Z.cyl((x-w+.12+i*.26,y-L/2-.57,z+1.7),(x-w+.12+i*.26,y-L/2-.55,z+1.7),.09,'plaster_white',16)
    for i in range(4): Z.box(x-w+.02+i*.2,y-L/2-.58,z+1.2,x-w+.12+i*.2,y-L/2-.55,z+1.28,['em_red','em_green','em_green','em_warm'][i],.004)
def zc():
    Z=Zone('ZC'); r=Z.rng; o=O; x0,x1,y0,y1=o-12,o+12,60.0,86.0; H=9.4; g=4.0
    # машинное: пол 0, площадки на 4
    deck(Z,x0,y0,x1,y1,0,'bilge',seg=2.4); Z.floor(x0,y0,x1,y1,H,'hull_dark',up=False,seg=3)
    OS=[(o-11.3,o-9.5,g,g+2.5)]; ON=[(o-1.2,o+1.2,0,2.6),(o+8.6,o+10.0,g,g+2.3)]
    for (ax,c,a,b,n,ops) in (('x',x0,y0,y1,1,()),('x',x1,y0,y1,-1,[(64.2,65.4,0,2.2)]),('y',y0,x0,x1,1,OS),('y',y1,x0,x1,-1,ON)): Z.wall(ax,c,a,b,0,H,'ship_lo',ops,n,2.2,'ship_hi',seg=2.4)
    coam(Z,'y',59.7,60.0,o-11.3,o-9.5,g,g+2.5); coam(Z,'y',86.0,86.3,o-1.2,o+1.2,0,2.6,w=.16); coam(Z,'y',86.0,86.3,o+8.6,o+10.0,g,g+2.3)
    for i in range(11):
        y=y0+.2+i*2.56
        for (x,s) in ((x0,1),(x1,-1)):
            if s<0 and 63.9<y<65.7: continue
            Z.box(x,y-.02,0,x+s*.34,y+.02,H,'ship_hi',skip='e' if s<0 else 'w'); Z.box(x+s*.32,y-.10,0,x+s*.35,y+.10,H,'ship_hi',.004)
            Q=[(x+s*.34,H),(x+s*1.3,H),(x+s*.34,H-1.0)]
            for d in (-.02,.02): P=[(q[0],y+d,q[1]) for q in Q]; Z.face(P if (s>0)==(d>0) else P[::-1],'ship_hi')
        Z.box(x0,y-.03,H-.6,x1,y+.03,H,'ship_hi',skip='t'); Z.box(x0,y-.13,H-.63,x1,y+.13,H-.59,'ship_hi',.004)
    for (x,s) in ((x0,1),(x1,-1)): Z.box(x,y0,2.18,x+s*.3,y1,2.22,'ship_hi',skip='e' if s<0 else 'w')
    for x in (-5.6,5.6): diesel(Z,o+x,73.4,0,13.0,'ship_blue' if x<0 else 'steel_green')
    # площадки
    def deckg(a,b,c,d): Z.floor(a,b,c,d,g,'grate',seg=2,thick=.12); Z.floor(a,b,c,d,g-.12,'steel_dark',up=False,col=False,seg=2); [Z.box(*q,'steel_yellow',.01) for q in ((a,b,g-.24,c,b+.07,g),(a,d-.07,g-.24,c,d,g),(a,b,g-.24,a+.07,d,g),(c-.07,b,g-.24,c,d,g))]
    deckg(x0,60.0,x1,63.2); deckg(o-1.1,63.2,o+1.1,80.4); deckg(x0,63.2,o-9.4,82.6); deckg(o+7.6,83.2,x1,86.0); deckg(o+9.4,80.4,x1,83.2)
    Z.railing([(o-9.4,63.2),(o-1.1,63.2),(o-1.1,80.35)],g); Z.railing([(o+1.1,76.6),(o+1.1,63.2),(x1-.1,63.2)],g); Z.railing([(o+1.1,80.35),(o+1.1,79.0)],g); Z.railing([(o-9.4,63.2),(o-9.4,82.5),(x0+.1,82.5)],g); Z.railing([(o+7.65,86-.1),(o+7.65,83.25),(o+9.45,83.25),(o+9.45,80.45),(o+9.9,80.45)],g); Z.railing([(o-1.05,80.35),(o-.9,80.35)],g)
    for (x,y) in ((-8,63.1),(-4,63.1),(4,63.1),(8,63.1),(-1,67),(1,67),(-1,72),(1,72),(-1,77),(1,77),(-9.5,68),(-9.5,74),(-9.5,80),(7.75,83.3),(9.5,80.6)): Z.box(o+x-.06,y-.06,0,o+x+.06,y+.06,g-.12,'steel_grey',.01,col=True)
    Z.stairs(o-.9,80.4,o+.9,86.0-.0,g,0,20,'checker','y') if False else None
    Z.stairs(o+1.1,77.0,o+7.6,78.8,g,g,1,'checker','x') if False else None
    # трап со среднего мостика вниз и трап наверх к выходу
    Z.stairs(o+1.15,79.0,o+8.0,77.2,g,0,22,'checker','x') if False else None
    Z.stairs(o-.95,80.4,o+.95,84.6,g,.0,20,'checker','y'); Z.stairs(o+10.0,73.6,o+11.8,80.4,0,g,22,'checker','y')
    # пост управления, верстак, щиты
    console(Z,o-6.0,60.6,g,180,2.6); console(Z,o-3.0,60.6,g,180,2.6); [Z.prop('utility_box_02',o+x,60.25,g,180,1,None) for x in (3.0,4.2,5.4)]; Z.prop('korean_fire_extinguisher_01',o+8.4,60.3,g,180,1,None); Z.prop('fire_alarm',o-8.8,60.06,g+1.5,180,1,None)
    Z.prop('drill_press_01',o+11.3,68.4,0,-90); Z.prop('metal_tool_chest',o+11.3,67.2,0,-90); Z.prop('tool_cart',o+10.0,70.6,0,30); Z.prop('old_military_compressor',o-10.9,65.4,0,90); Z.prop('portable_welding_cart',o-10.6,84.6,0,40); Z.prop('industrial_storage_cart',o+3.2,63.2,0,5); Z.prop('hand_truck',o-3.0,84.9,0,170); Z.prop('ladder_sectioned_01',o-11.6,71,0,90,1.4,None)
    for (x,y) in ((-10.8,77.6),(-10.2,78.2),(3.0,84.4),(3.7,84.8)): Z.prop('Barrel_01',o+x,y,0,r.uniform(0,360))
    for (x,y) in ((-2.6,66.0),(9.2,66.0),(2.6,82.2)): Z.ent('barrel',o+x,y,0,0)
    cratec(Z,o-10.6,81.0,0,14,.9); [Z.prop('wooden_crate_02',o+x,y,zz,a,1.0) for (x,y,zz,a) in ((6.6,84.9,0,4),(7.6,84.8,0,-8),(7.1,84.9,.8,14))]
    for i in range(6): xx=o-11.4+i*.0; Z.pipe([(o-3.2+i*.3,60.3+i*.02,0),(o-3.2+i*.3,60.3+i*.02,3.5)],.07,['steel_red','steel_plain','steel_yellow','rust','steel_blue','steel_plain'][i],10,2.6); 
    for (x,y) in ((-2.9,61.2),(-2.3,61.2),(-1.7,61.2)): valve(Z,o+x,60.42,1.4,(0,1,0),.16)
    runs(Z,x0+.6,0,y0+.3,y1-.3,3.3,('steel_red','steel_plain','rust')); runs(Z,o+10.4,0,y0+.3,72.0,3.4,('steel_yellow','steel_plain','ship_blue')); runs(Z,o-3.4,0,y0+.3,y1-.3,8.3,('steel_red','steel_plain','steel_yellow','rust'),r=.08,gap=.3,seg=14); tray(Z,o+2.6,y0+.2,o+2.6,y1-.2,8.2,.45,9,8.8)
    # мостовой кран
    [Z.box(x0+.35 if s<0 else x1-.75,y0,7.0,x0+.75 if s<0 else x1-.35,y1,7.35,'steel_yellow',.02) for s in (-1,1)]; [Z.box(x0+.4,y,7.35,x1-.4,y+.3,7.9,'steel_yellow',.02) for y in (69.0,70.2)]; Z.box(o+1.6,68.9,7.9,o+3.2,70.6,8.35,'steel_blue',.03); Z.box(o+2.2,69.5,6.4,o+2.7,70.0,7.35,'steel_dark',.04); [Z.box(o+2.35+k*.18,69.74,4.6,o+2.38+k*.18,69.77,6.5,'cable') for k in (0,1)]; Z.box(o+2.28,69.6,4.2,o+2.62,69.9,4.65,'steel_yellow',.05)
    # кладовая механиков: логово
    side(Z,'x',x1,-1,63.0,67.0,3.6,0,2.6,[(64.2,65.4,0,2.2)],'hull_deck','ship_lo','ship_hi',k=.95,split=1.25,wl2='ship_hi',mat='ship_orange'); shut(Z,'kc1',o+12,64.8,0,-1,0,mat='ship_blue'); Z.den('kc1',o+13.6,64.8,.02,via='door'); Z.den('kc2',o+14.6,66.2,.02); Z.ent('pickup',o+14.9,63.6,.05,0,kind='medkit'); Z.ent('pickup',o+14.2,66.5,.05,0,kind='ammo_rifle')
    duct(Z,'vc1',x0,69.4,5.6,1,0,1.2,.9,.7,air=True); duct(Z,'vc2',x1,75.0,5.8,-1,0,1.2,.9,.7,air=True)
    # свет
    for (x,y,w,k) in ((-5.6,66.6,1100,0),(-5.6,79.8,1100,1),(5.6,66.6,1100,0),(5.6,79.8,1100,0),(0,73.4,700,0)): Z.cyl((o+x,y,H-.1),(o+x,y,7.05),.02,'steel_plain',6,caps=False); Z.cyl((o+x,y,7.05),(o+x,y,6.62),.12,'steel_green',20,r1=.42); Z.cyl((o+x,y,6.58),(o+x,y,6.66),.2,'em_warm',16); Z.light(o+x,y,6.5,WARM,w,.4,.4,kind='spot',angle=112,rng=12,blink=k)
    for (y,c,m) in ((62.0,RED,'em_red'),(76.0,RED,'em_red')): lampc(Z,'x',x0,y,5.9,1,c,m,40,7); 
    lampc(Z,'y',y0,o+0.5,5.9,1,COOL,'em_cool',55,7); lampc(Z,'y',y1,o+9.3,6.75,-1,(.3,1,.5),'em_green',28,5); lampc(Z,'y',y1,o+2.6,2.2,-1,WARM,'em_warm',50,6); lampc(Z,'x',x1,70.6,2.4,-1,COOL,'em_cool',46,6)
    Z.ent('steam',o-3.9,68.0,3.6,0,dir=[1,0,.5]); Z.ent('steam',o+7.4,80.2,1.2,0,dir=[1,.2,.4]); Z.ent('sparks',o+11.5,72.4,3.0,0)
    Z.decal('sign_eng',(o,60.02,7.6),(0,1,0),5,1.25); [Z.decal('oil',(o+x,y,0),(0,0,1),s,s,x) for (x,y,s) in ((0,70,5),(-9.4,72,4),(8.6,74,5),(1,82,4))]; Z.decal('leak1',(o+5,85.99,5.4),(0,-1,0),2.4,6); Z.decal('hazard_floor',(o,85.4,0),(0,0,1),2.4,.5)
    Z.ent('pickup',o+11.4,62.4,g+.05,0,kind='medkit'); Z.ent('pickup',o-11.4,81.8,g+.05,0,kind='cells'); Z.ent('pickup',o-10.7,83.4,.05,0,kind='battery'); Z.ent('pickup',o-8.6,61.0,g+.05,0,kind='ammo_rifle'); Z.ent('crate',o-11.2,75.0,0,5); Z.ent('crate',o+9.0,62.6,0,-6); Z.ent('crate',o-7.6,84.9,0,4)
    # затопленный отсек: пол −1.3, вода −.35
    fy0,fy1=86.3,98.0; F=-1.3; WL=-.35; FH=5.2
    deck(Z,x0,fy0,x1,fy1,F,'bilge',seg=2.4); Z.floor(x0,fy0,x1,fy1,FH if False else 7.6,'hull_dark',up=False,seg=3)
    for (ax,c,a,b,n,ops) in (('x',x0,fy0,fy1,1,()),('x',x1,fy0,fy1,-1,()),('y',fy0,x0,x1,1,ON),('y',fy1,x0,x1,-1,[(o-10.4,o-9.0,F,F+2.2)])): Z.wall(ax,c,a,b,F,7.6,'hull_red',ops,n,1.6,'hull_dark',seg=2.4)
    for i in range(5):
        y=fy0+.5+i*2.65
        for (x,s) in ((x0,1),(x1,-1)): Z.box(x,y-.02,F,x+s*.38,y+.02,7.6,'hull_white',skip='e' if s<0 else 'w'); Z.box(x+s*.36,y-.1,F,x+s*.39,y+.1,7.6,'hull_white',.004)
        Z.box(x0,y-.03,7.0,x1,y+.03,7.6,'hull_white',skip='t'); Z.box(x0,y-.14,6.97,x1,y+.14,7.0,'hull_white',.004)
    Z.stairs(o-1.2,86.3,o+1.2,88.5,0,F,7,'checker','y',rail=False)
    # пробоина в борту: рваные края, за ней тёмная вода и лёд
    for i in range(9): a=math.tau*i/9; Z.face([(x0+.05,93.2+math.cos(a)*1.0,.55+math.sin(a)*.8),(x0+.05,93.2+math.cos(a+.7)*1.0,.55+math.sin(a+.7)*.8),(x0+.55,93.2+math.cos(a+.35)*1.75,.55+math.sin(a+.35)*1.5)],'hull_red'); Z.face([(x0+.05,93.2+math.cos(a)*1.0,.55+math.sin(a)*.8),(x0+.55,93.2+math.cos(a+.35)*1.75,.55+math.sin(a+.35)*1.5),(x0+.05,93.2+math.cos(a+.7)*1.0,.55+math.sin(a+.7)*.8)],'hull_red')
    Z.face([(x0+.03,93.2+math.cos(math.tau*k/14)*1.05,.55+math.sin(math.tau*k/14)*.85) for k in range(14)],'black'); Z.rock((x0+.2,93.0,-.9),(.9,1.3,.9),'ice',seed=4,nu=14,nv=8,amp=.4)
    Z.ent('mark',x0+.4,93.2,.5,0,id='zc_hole'); Z.ent('water',o,(fy0+fy1)/2,WL,0,s=[24,fy1-fy0,.9],id='zc_water')
    # путь поверх воды: трубы, ящики, площадки
    for (x,y,w,d,h) in ((3.0,89.4,2.0,1.6,.55),(5.8,90.8,1.8,1.8,.75),(8.4,92.6,1.8,1.8,.75),(-3.6,90.4,2.2,1.4,.55),(-6.6,92.0,1.8,1.8,.7),(-7.8,95.2,1.8,1.6,.7)): Z.box(o+x-w/2,y-d/2,F,o+x+w/2,y+d/2,WL+h-.1,'steel_yellow' if x>0 else 'steel_grey',.03,col=True); Z.box(o+x-w/2-.04,y-d/2-.04,WL+h-.1,o+x+w/2+.04,y+d/2+.04,WL+h,'checker',.01,col=True)
    Z.floor(o+7.4,94.8,x1,fy1,.6,'grate',seg=2,thick=.14); Z.floor(o+7.4,94.8,x1,fy1,.46,'steel_dark',up=False,col=False); [Z.box(o+x-.06,y-.06,F,o+x+.06,y+.06,.46,'steel_grey',.01) for (x,y) in ((7.5,94.9),(11.8,94.9),(7.5,97.8))]; Z.box(o+7.4,94.8,.36,x1,94.88,.6,'steel_yellow',.01); Z.box(o+7.4,94.8,.36,o+7.48,fy1,.6,'steel_yellow',.01)
    Z.prop('utility_box_02',o+11.0,97.8,.6,0,1,None); Z.prop('utility_box_01',o+9.8,97.8,.6,0,1,None); Z.ent('button',o+10.4,97.80,1.9,0,id='sw_water',label='ОБЕСТОЧИТЬ ОТСЕК'); lampc(Z,'y',fy1,o+10.4,2.7,-1,RED,'em_red',34,6)
    # от пола машинного к выходу — трап; от выхода площадка в затопленный отсек и трап на палубу 8
    Z.floor(o+7.6,86.3,x1,89.2,g,'grate',seg=2,thick=.12); Z.floor(o+7.6,86.3,x1,89.2,g-.12,'steel_dark',up=False,col=False); Z.box(o+7.6,89.12,g-.24,x1,89.2,g,'steel_yellow',.01); Z.box(o+7.6,86.3,g-.24,o+7.68,89.2,g,'steel_yellow',.01); Z.railing([(o+7.65,86.35),(o+7.65,89.15),(o+10.0,89.15)],g)
    Z.stairs(o+10.1,89.2,o+11.9,94.8,g,.6,18,'checker','y')
    for (x,y,c,m,w) in ((-4,97.96,COOL,'em_cool',70),(3.4,97.96,COOL,'em_cool',50)): lampc(Z,'y',fy1,o+x,3.0,-1,c,m,w,8,blink=1)
    lampc(Z,'y',fy0,o-6,3.0,1,RED,'em_red',44,7); Z.light(x0+.6,93.2,.8,(.35,.6,1),160,1.2,1.0,rot=(0,-90,0),rng=7); runs(Z,o-8,0,fy0+.2,fy1-.2,4.6,('rust','steel_plain','steel_red')); Z.cable((o-2.0,97.6,4.4),(o+1.2,91.0,WL-.1),1.2,.03,'cable',12); Z.cable((o+4.6,86.6,4.2),(o+1.8,93.6,WL-.1),1.0,.03,'cable',12); Z.ent('mark',o+1.2,91.0,WL,0,id='zc_arc1'); Z.ent('mark',o+1.8,93.6,WL,0,id='zc_arc2')
    # подъёмник на жилую палубу: нижняя кабина
    coam(Z,'y',98.0,98.3,o-10.4,o-9.0,F,F+2.2); Z.ent('door',o-9.7,98.15,F,0,id='dcw',w=1.4,h=2.2,style='slide',lock='sw_water'); lift(Z,o-9.7,99.5,F); Z.ent('mark',o-9.7,99.5,F,0,id='lift0'); Z.ent('button',o-10.82,99.9,F+1.25,90,id='sw_lift',label='НАВЕРХ')
    return Z

def lift(Z,x,y,z,top=False):
    """кабина грузового подъёмника 2,4×2,4: двери на юг и на восток. Внизу и наверху она одинакова, поэтому подъём — это перенос игрока"""
    x0,x1,y0,y1=x-1.2,x+1.2,y-1.2,y+1.2; h=2.6; S=(x-.7,x+.7,z,z+2.2); E=(y-.7,y+.7,z,z+2.2)
    Z.room(x0,y0,x1,y1,z,z+h,'checker','ship_orange','steel_dark',ops={'s':[S],'e':[E]},split=1.1,wl2='steel_grey'); Z.rooms.append((x0-.05,y0-.05,z-.5,x1+.05,y1+.05,z+h+.1))
    for (a0,a1,b0,b1) in ((x0,x0+.03,y0,y1),(x0,x1,y1-.03,y1)):
        for k in range(4): zz=z+.5+k*.5; Z.box(a0,b0,zz-.05,a1+.02*(a1-a0<.1),b1,zz+.05,'steel_yellow',.006)
    Z.box(x-.55,y-.16,z+h-.10,x+.55,y+.16,z+h,'steel_grey',.02); Z.box(x-.5,y-.11,z+h-.12,x+.5,y+.11,z+h-.09,'em_white'); Z.light(x,y,z+h-.16,(1,.93,.82),62,1.0,.25,rng=5)
    if top: # закрытая южная дверь
        Z.box(x-.7,y0-.12,z,x+.7,y0-.02,z+2.2,'steel_grey',.01,col=True); Z.box(x-.015,y0-.02,z,x+.015,y0+.0,z+2.2,'black')
    else: Z.box(x1+.02,y-.7,z,x1+.12,y+.7,z+2.2,'steel_grey',.01,col=True); Z.box(x1-.0,y-.015,z,x1+.02,y+.015,z+2.2,'black')
# ---------- жилая палуба и рубка
def cabin(Z,x0,y0,x1,y1,g,h,ops,wl='ship_lo',wh='insul',fl='lino',split=1.0):
    Z.room(x0,y0,x1,y1,g,g+h,fl,wl,'ship_hi',ops=ops,split=split,wl2=wh); Z.trim(x0,y0,x1,y1,g,.10,.03,'steel_dark',{k:[(a-.12,b+.12) for (a,b,c,d) in v] for k,v in ops.items()}); Z.rooms.append((x0-.12,y0-.12,g-.4,x1+.12,y1+.12,g+h+.05))
def galley(Z,o,g):
    """камбузная стенка кают-компании: кафель, вытяжка, полки с посудой, плита, раздача"""
    x0,x1,y=o-8.15,o-4.3,97.985
    Z.wall('y',y,x0,x1,g+1.0,g+2.38,'tile_white',(),-1,col=False)
    for i in range(3): # плита: конфорки, дверцы, ручки
        a=x0+.25+i*.62; Z.cyl((a+.22,97.2,g+1.0),(a+.22,97.2,g+1.025),.19,'steel_dark',18); Z.box(a,96.93,g+.18,a+.5,96.97,g+.78,'steel_dark',.015); Z.cyl((a+.05,96.90,g+.70),(a+.45,96.90,g+.70),.014,'chrome',8); [Z.cyl((a+.1+k*.14,96.97,g+.87),(a+.1+k*.14,96.92,g+.87),.026,'black',10) for k in range(3)]
    for (a,r_,h_,m) in ((.47,.17,.26,'chrome'),(1.09,.15,.16,'steel_blue'),(1.71,.12,.20,'copper')): Z.cyl((x0+a,97.2,g+1.03),(x0+a,97.2,g+1.03+h_),r_,m,20); Z.cyl((x0+a,97.2,g+1.03+h_),(x0+a,97.2,g+1.05+h_),r_*1.04,m,20); Z.cyl((x0+a,97.2,g+1.05+h_),(x0+a,97.2,g+1.09+h_),.025,'black',8); [Z.cyl((x0+a+q*r_,97.2,g+1.0+h_),(x0+a+q*(r_+.05),97.2,g+1.0+h_),.014,m,6) for q in (-1,1)]
    # вытяжка трапецией над плитой
    a,b=x0+.05,x0+2.15; P=[(a,96.95,g+1.92),(b,96.95,g+1.92),(b,97.98,g+1.92),(a,97.98,g+1.92)]; Q=[(a+.35,97.45,g+2.36),(b-.35,97.45,g+2.36),(b-.35,97.98,g+2.36),(a+.35,97.98,g+2.36)]
    Z.box(a,96.93,g+1.84,b,97.98,g+1.93,'chrome',.012); [Z.face([P[i],P[(i+1)%4],Q[(i+1)%4],Q[i]],'steel_plain') for i in (0,1,3)]; Z.box(a+.3,97.2,g+1.815,a+1.0,97.5,g+1.84,'em_warm',.005); Z.light(a+.7,97.3,g+1.78,WARM,34,.4,.2,rng=4)
    # полки
    for k,z in enumerate((1.45,1.85)):
        Z.box(b+.12,97.70,g+z,x1-.02,97.98,g+z+.03,'chrome',.004); [Z.box(q-.01,97.72,g+z-.13,q+.01,97.98,g+z,'steel_dark') for q in (b+.25,x1-.16)]
        for i in range(8):
            q=b+.24+i*.19; 
            if (i*5+k*3)%7==0: continue
            if k==0: Z.cyl((q,97.84,g+z+.03),(q,97.84,g+z+.12),.036,('plaster_white','steel_blue','ship_red')[i%3],12); Z.cyl((q+.036,97.84,g+z+.075),(q+.06,97.84,g+z+.075),.008,('plaster_white','steel_blue','ship_red')[i%3],6)
            else: [Z.cyl((q,97.84,g+z+.03+j*.018),(q,97.84,g+z+.044+j*.018),.078,'plaster_white',16) for j in range(2+(i*3)%5)]
    for i in range(6): q=x0+2.35+i*.21; Z.cyl((q,97.93,g+1.36),(q,97.93,g+1.12-.03*(i%2)),.007,'chrome',6); Z.cyl((q,97.93,g+1.12-.03*(i%2)),(q,97.915,g+1.06-.03*(i%2)),.036,'chrome',10,r1=.05)
    Z.box(x0+2.4,97.02,g+1.0,x0+3.0,97.32,g+1.022,'planks',.004); [Z.box(x0+2.52+i*.055,97.08,g+1.022,x0+2.56+i*.055,97.26,g+1.12,'ship_wood',.012) for i in range(5)]; Z.cyl((x0+3.3,97.2,g+1.0),(x0+3.3,97.2,g+1.30),.10,'steel_green',16); Z.cyl((x0+3.3,97.2,g+1.3),(x0+3.3,97.2,g+1.36),.06,'steel_green',12)
def zd():
    Z=Zone('ZD'); r=Z.rng; o=O; g=8.0; h=2.6; D=2.15
    # поперечный коридор от подъёмника
    lift(Z,o-9.7,99.5,g,True); Z.ent('mark',o-9.7,99.5,g,0,id='lift1'); Z.ent('door',o-8.35,99.5,g,90,id='dl1',w=1.4,h=2.2,style='slide',lock='lift_up'); coam(Z,'x',o-8.5,o-8.2,98.8,100.2,g,g+2.2)
    n1=[(o-1.1,o+1.1,g,g+h)]; cs=[(o-1.1,o+1.1,g,g+h)]
    cabin(Z,o-8.2,98.3,o+9,100.7,g,h,{'w':[(98.8,100.2,g,g+2.2)],'n':[(o-1.1,o+1.1,g,g+h),(o-5.3,o-4.2,g,g+D),(o+4.4,o+5.5,g,g+D)],'s':[(o-1.1,o+1.1,g,g+h)]},'ship_blue','ship_hi','lino')
    cabin(Z,o-1.1,90,o+1.1,98.3,g,h,{'n':[(o-1.1,o+1.1,g,g+h)],'w':[(95.6,96.9,g,g+D)],'e':[(91.4,92.4,g,g+D),(95.8,96.8,g,g+D)]},'ship_blue','ship_hi','lino')
    # кают-компания
    cabin(Z,o-8.2,90,o-1.4,98.0,g,h,{'e':[(95.6,96.9,g,g+D)]},'ship_wood','plaster_white','lino',.95); coam(Z,'x',o-1.4,o-1.1,95.6,96.9,g,g+D,'ship_wood')
    for (x,y) in ((-6.4,92.0),(-3.6,92.0),(-6.4,95.2)): 
        M=T(o+x,y,g,0); Z.box(-.95,-.42,.72,.95,.42,.76,'ship_wood',.015,M=M); Z.box(-.98,-.45,.74,.98,.45,.755,'steel_plain',.004,M=M); [Z.box(a-.05,-.3,0,a+.05,.3,.72,'steel_dark',.01,M=M) for a in (-.6,.6)]; Z.col(-.95,-.42,0,.95,.42,.76,'concrete',M)
        for sy in (-.75,.75): Z.box(-.9,sy-.16,.42,.9,sy+.16,.47,'ship_red',.02,M=M); [Z.box(a-.03,sy-.12,0,a+.03,sy+.12,.42,'steel_dark',.005,M=M) for a in (-.7,.7)]; Z.col(-.9,sy-.16,0,.9,sy+.16,.47,'concrete',M)
    Z.box(o-8.2,97.0,g,o-4.2,97.35,g+.95,'steel_grey',.02,col=True); Z.box(o-8.2,96.95,g+.95,o-4.15,97.4,g+1.0,'chrome',.01); galley(Z,o,g); Z.prop('industrial_pastic_container',o-4.5,97.2,g+1.0,10,.5,None); Z.prop('television_02',o-2.0,90.4,g+1.5,-150,1,None); Z.box(o-2.4,90.05,g+1.42,o-1.5,90.8,g+1.47,'steel_dark',.01); Z.prop('wall_clock',o-5.0,97.96,g+2.3,0,.8,None)
    for y in (91.4,94.6): port(Z,'x',o-8.2,y,g+1.55,1,.26,'em_cold','copper'); Z.light(o-8.0,y,g+1.55,(.5,.72,1),40,.4,.4,rot=(0,-90,0),rng=5)
    Z.tube_light(o-5.0,92.4,g+h,'x',color=WARM,mat='em_warm',power=58); Z.tube_light(o-5.0,95.8,g+h,'x',color=WARM,mat='em_warm',power=0,off=True); Z.decal('poster2',(o-6.8,90.02,g+1.5),(0,1,0),.8,1.1); Z.decal('map1',(o-4.8,90.02,g+1.55),(0,1,0),1.7,1.15); Z.decal('blood_drag',(o-3.2,94.4,g),(0,0,1),1.3,2.8,1.1); Z.decal('blood_wall',(o-1.42,93.6,g+1.2),(-1,0,0),1.8,1.8); Z.ent('corpse',o-4.6,94.0,g,140,kind='guard'); duct(Z,'vd1',o-6.0,90,g+1.6,0,1,.95,.7,.5,air=True)
    # каюта и медблок по правому борту
    cabin(Z,o+1.4,90,o+7.4,94.0,g,h,{'w':[(91.4,92.4,g,g+D)]},'ship_wood','plaster_white','lino',.95); coam(Z,'x',o+1.1,o+1.4,91.4,92.4,g,g+D,'ship_wood'); from houses import bunk
    for (x,y) in ((6.9,91.2),(6.9,93.0)):
        for zz in (.42,1.45): Z.box(o+x-.45,y-.85,g+zz,o+x+.45,y+.85,g+zz+.07,'ship_wood',.015); Z.box(o+x-.42,y-.82,g+zz+.07,o+x+.42,y+.82,g+zz+.2,'insul',.05); Z.box(o+x-.38,y+.45,g+zz+.2,o+x+.38,y+.78,g+zz+.31,'plaster_white',.05); Z.box(o+x-.44,y-.83,g+zz+.18,o+x+.44,y+.2,g+zz+.24,'steel_blue' if zz<1 else 'ship_red',.03)
        Z.col(o+x-.45,y-.85,g,o+x+.45,y+.85,g+1.7); [Z.box(o+x-.45,y+b*.83-.03,g,o+x-.40,y+b*.83+.03,g+1.9,'ship_wood',.005) for b in (-1,1)]
    Z.prop('metal_office_desk',o+3.4,93.5,g,0); Z.prop('classic_laptop',o+3.2,93.5,g+.79,20,1,None); Z.prop('SchoolChair_01',o+3.3,92.6,g,190); locker(Z,o+2.0,90.3,g,180,mat='ship_wood'); locker(Z,o+2.5,90.3,g,180,True,mat='ship_wood'); Z.ent('pickup',o+3.9,93.4,g+.83,0,kind='ammo_rifle'); Z.ent('pickup',o+5.4,90.5,g+.05,0,kind='grenade'); lampc(Z,'y',94.0,o+4.4,g+2.0,-1,WARM,'em_warm',40,5); Z.decal('poster5',(o+4.6,90.02,g+1.5),(0,1,0),.7,1.0); port(Z,'x',o+7.4,92.1,g+1.95,-1,.2,'em_cold','copper')
    cabin(Z,o+1.4,94.3,o+7.4,98.0,g,h,{'w':[(95.8,96.8,g,g+D)]},'tile_white','plaster_white','tile_floor',1.5); coam(Z,'x',o+1.1,o+1.4,95.8,96.8,g,g+D,'plaster_white'); optable(Z,o+5.0,96.2,g,90) if False else None
    Z.box(o+4.0,95.6,g+.72,o+6.0,96.5,g+.80,'chrome',.02); Z.box(o+4.05,95.65,g+.80,o+5.95,96.45,g+.92,'plaster_white',.04); [Z.cyl((o+a,b,g),(o+a,b,g+.72),.025,'chrome',8) for a in (4.1,5.9) for b in (95.7,96.4)]; Z.col(o+4,95.6,g,o+6,96.5,g+.92,'metal'); Z.box(o+6.95,94.4,g,o+7.4,97.0,g+1.9,'plaster_white',.02,col=True); [Z.pane([(o+6.94,a,g+.95),(o+6.94,a+1.2,g+.95),(o+6.94,a+1.2,g+1.8),(o+6.94,a,g+1.8)][::-1],'glass') for a in (94.45,95.75)]; Z.ent('charger',o+3.0,97.94,g+1.25,0); Z.ent('pickup',o+6.6,97.5,g+.05,0,kind='medkit'); Z.ent('pickup',o+2.2,94.8,g+.05,0,kind='medkit'); Z.prop('medical_box',o+3.6,94.6,g+.0,0); Z.tube_light(o+4.4,96.2,g+h,'x',color=COOL,mat='em_cool',power=64,blink=1); Z.prop('wheelchair_01',o+2.4,97.2,g,140)
    # каюта капитана и радиорубка
    cabin(Z,o-8.2,101.0,o-1.4,106.0,g,h,{'s':[(o-5.3,o-4.2,g,g+D)]},'ship_wood','plaster_white','lino',1.1); coam(Z,'y',100.7,101.0,o-5.3,o-4.2,g,g+D,'ship_wood'); Z.box(o-8.1,103.6,g,o-6.9,105.9,g+.45,'ship_wood',.03,col=True); Z.box(o-8.05,103.65,g+.45,o-6.95,105.85,g+.62,'insul',.06); Z.box(o-7.95,105.2,g+.62,o-7.05,105.75,g+.75,'plaster_white',.06); Z.box(o-8.07,103.65,g+.6,o-6.93,104.9,g+.67,'ship_red',.03)
    Z.box(o-4.2,104.3,g+.70,o-2.2,105.3,g+.78,'ship_wood',.02); [Z.box(o+a-.25,104.4,g,o+a+.25,105.2,g+.70,'ship_wood',.01) for a in (-3.9,-2.5)]; Z.col(o-4.2,104.3,g,o-2.2,105.3,g+.78); Z.prop('desk_lamp_arm_01',o-3.9,104.9,g+.78,120,1,None); Z.light(o-3.7,104.7,g+1.2,WARM,46,.25,.25,rng=5); Z.prop('vintage_radio_transceiver',o-2.6,105.0,g+.78,190,1,None); Z.prop('office_notepads',o-3.3,104.6,g+.78,10,1,None); Z.prop('SchoolChair_01',o-3.2,103.7,g,170); Z.ent('tape',o-3.0,104.55,g+.79,10,id='log_vera'); [Z.box(o-8.2,y,g+.2,o-7.8,y+.9,g+2.2,'ship_wood',.02,col=True) for y in (101.4,102.4)]; [Z.box(o-7.82,y+.08+k*.13,g+.4+j*.45,o-7.78,y+.17+k*.13,g+.75+j*.45,['ship_red','ship_blue','steel_green','lino','black'][(k+j)%5],.004) for y in (101.4,102.4) for k in range(6) for j in range(4)]
    port(Z,'x',o-8.2,104.7,g+1.7,1,.24,'em_cold','copper'); Z.decal('map1',(o-3.2,105.98,g+1.6),(0,-1,0),1.8,1.2); Z.decal('blood_wall',(o-6.2,101.02,g+1.3),(0,1,0),1.2,1.4); lampc(Z,'y',106,o-5.6,g+2.1,-1,WARM,'em_warm',46,6); Z.ent('pickup',o-7.4,104.4,g+.72,0,kind='battery')
    cabin(Z,o+1.4,101.0,o+7.4,106.0,g,h,{'s':[(o+4.4,o+5.5,g,g+D)]},'ship_lo','insul','rubber',1.1); coam(Z,'y',100.7,101.0,o+4.4,o+5.5,g,g+D,'steel_grey'); [rack(Z,o+1.85,102.0+i*.72,g,-90) for i in range(4)]; console(Z,o+4.6,105.3,g,0,3.0); Z.prop('SchoolChair_01',o+4.4,104.2,g,10); Z.prop('vintage_radio_transceiver',o+6.8,105.3,g+1.5,180,.9,None) if False else None; Z.ent('pickup',o+6.9,101.5,g+.05,0,kind='ammo_shotgun'); Z.ent('pickup',o+6.9,102.2,g+.05,0,kind='cells'); lampc(Z,'x',o+7.4,103.5,g+2.0,-1,(.3,1,.5),'em_green',34,6); duct(Z,'vd2',o+7.4,102.0,g+1.7,-1,0,.95,.7,.5,air=True); Z.ent('crate',o+6.8,104.6,g,6); Z.den('rd1',o+6.4,104.0,g+.02)
    # северный коридор, вестибюль с трапом в рубку
    cabin(Z,o-1.1,100.7,o+1.1,106.3,g,h,{'s':[(o-1.1,o+1.1,g,g+h)],'n':[(o-1.1,o+1.1,g,g+h)]},'ship_blue','ship_hi','lino'); u=11.6
    Z.floor(o-4.6,106.3,o+4.6,112,g,'lino',seg=2); Z.floor(o-4.6,106.3,o+4.6,112,g+3.3,'ship_hi',up=False,col=False,seg=2,holes=[(o-4.5,106.8,o-2.6,111.6)]); Z.rooms.append((o-4.8,106.2,g-.4,o+4.8,112.2,g+3.35)); bhd(Z,'x',o-4.6,106.3,112,g,g+3.3,1,(),'ship_blue','ship_hi'); bhd(Z,'x',o+4.6,106.3,112,g,g+3.3,-1,(),'ship_blue','ship_hi'); bhd(Z,'y',106.3,o-4.6,o+4.6,g,g+3.3,1,[(o-1.1,o+1.1,g,g+h)],'ship_blue','ship_hi'); bhd(Z,'y',112.0,o-4.6,o+4.6,g,g+3.3,-1,[(o+.8,o+2.8,g,g+2.4)],'ship_blue','ship_hi')
    coam(Z,'y',112,112.3,o+.8,o+2.8,g,g+2.4); Z.ent('door',o+1.8,112.15,g,0,id='dd',w=2.0,h=2.4,style='slide',lock='zd_clear'); Z.stairs(o-4.4,110.6,o-2.7,106.82,g,u,18,'checker','y'); [Z.box(o+a,106.8,g+3.3,o+b,111.6,u,'ship_hi') for (a,b) in ((-4.52,-4.5),(-2.6,-2.58))]; Z.box(o-4.5,106.78,g+3.3,o-2.6,106.8,u,'ship_hi'); Z.box(o-4.5,111.6,g+3.3,o-2.6,111.62,u,'ship_hi')
    Z.tube_light(o+1.6,109.2,g+3.3,'y',color=(1,.93,.82),power=62); bench(Z,o+4.2,108.6,g,90,1.8); Z.prop('korean_fire_extinguisher_01',o+4.55,110.6,g,-90,1,None); Z.ent('crate',o+4.0,107.0,g,5); Z.decal('sign_bridge',(o+0.0,106.32,g+2.95),(0,1,0),2.0,.5); Z.ent('charger',o-1.8,106.36,g+1.25,180)
    # коридоры: лампы, трубы, следы
    for (x,y,k) in ((-5.4,99.5,0),(3.0,99.5,1),(7.6,99.5,0)): Z.tube_light(o+x,y,g+h,'x',L=.9,color=(1,.93,.82),power=40,blink=k)
    for (y,k) in ((92.0,1),(96.4,0),(103.4,0)): Z.tube_light(o,y,g+h,'y',L=.9,color=(1,.93,.82),power=40,blink=k)
    runs(Z,o-.95,0,90.1,106.2,g+2.42,('steel_red','steel_plain'),r=.035,gap=.13); runs(Z,o-8.1,o+8.9,100.5,0,g+2.42,('rust','steel_plain'),ax='x',r=.035,gap=.10); Z.decal('blood_pool',(o+6.4,99.4,g),(0,0,1),1.8,1.8); Z.decal('blood_wall',(o+8.98,99.5,g+1.2),(-1,0,0),2,2); Z.ent('corpse',o+7.0,99.7,g,40,kind='soldier'); fake_door(Z,'x',o+9,99.5,g,-1,1.0,2.1,'ship_orange'); fake_door(Z,'y',90,o,g,1,1.0,2.1,'ship_orange'); Z.den('cd1',o+8.3,99.5,g+.02,via='door'); Z.den('cd2',o,90.6,g+.02,via='door'); Z.decal('sign_deck',(o-3.0,98.32,g+2.0),(0,1,0),1.4,.35)
    Z.ent('trigger',o-6.4,99.5,g+1.2,0,id='zd_in',s=[2,2.4,2.4]); Z.ent('trigger',o,103.4,g+1.2,0,id='zd_mid',s=[2.2,2,2.4]); Z.ent('trigger',o-3.6,107.6,u+.8,0,id='zd_top',s=[2,1.6,2.2])
    for (k,x,y,t,d) in (('mite',-6.0,91,'zd_in','vd1'),('carrier',-5.0,93.4,'zd_in','cd2'),('hound',0,90.6,'zd_in','cd2 cd1'),('soldier',8.3,99.5,'zd_in','cd1'),('soldier',8.3,99.5,'zd_in','cd1'),('mite',6.8,102,'zd_mid','vd2'),('mite',6.8,102,'zd_mid','vd2 rd1')): Z.ent('spawn',o+x,y,g,0,kind=k,trig=t,dens=d.split())
    # рубка
    bx0,bx1,by0,by1=o-9.0,o+9.0,103.0,112.0; bh=3.1; W=(u+1.05,u+2.35); hole=[(o-4.5,106.8,o-2.6,111.6)]
    Z.floor(bx0,by0,bx1,by1,u,'rubber',seg=2,holes=hole,thick=.25); head(Z,bx0,by0,bx1,by1,u+bh,1.8,h=.16); Z.rooms.append((bx0-.2,by0-.2,u-.05,bx1+.2,by1+.2,u+bh+.1))
    FW=[(bx0+.35+i*1.93,bx0+.35+i*1.93+1.7,*W) for i in range(9)]; SW=[(105.6+i*1.6,105.6+i*1.6+1.4,*W) for i in range(4)]
    Z.wall('y',by1,bx0,bx1,u,u+bh,'ship_lo',FW,-1,1.05,'ship_hi'); Z.wall('x',bx0,by0,by1,u,u+bh,'ship_lo',SW,1,1.05,'ship_hi'); Z.wall('x',bx1,by0,by1,u,u+bh,'ship_lo',SW,-1,1.05,'ship_hi'); bhd(Z,'y',by0,bx0,bx1,u,u+bh,1,(),'ship_lo','ship_hi',1.05,2.25)
    for (a,b,c,d) in FW: Z.frame('y',by1,by1+.28,a,b,c,d,'steel_dark',.07,.03,'ship_hi',sill=False); Z.pane([(b,by1+.14,c),(a,by1+.14,c),(a,by1+.14,d),(b,by1+.14,d)],'glass'); Z.col(a,by1+.1,c,b,by1+.18,d,'glass')
    for (a,b,c,d) in SW:
        for (x,s) in ((bx0,-1),(bx1,1)): Z.frame('x',x,x+.28*s,a,b,c,d,'steel_dark',.07,.03,'ship_hi',sill=False); Z.pane([(x+.14*s,a,c),(x+.14*s,b,c),(x+.14*s,b,d),(x+.14*s,a,d)],'glass'); Z.col(x+.1*s,a,c,x+.18*s,b,d,'glass')
    Z.railing([(o-2.55,111.65),(o-2.55,106.75)],u); Z.railing([(o-4.55,106.75),(o-4.55,111.65)],u); Z.col(o-4.55,111.6,u,o-2.55,111.7,u+1.05)
    for (x,l) in ((-7.1,2.6),(-.4,2.6),(2.6,2.6),(5.6,2.6)): console(Z,o+x,110.95,u,0,l)
    Z.cyl((o+1.1,109.5,u),(o+1.1,109.5,u+.95),.09,'steel_dark',14); Z.tube([(o+1.1+math.cos(math.tau*k/20)*.34,109.62,u+1.1+math.sin(math.tau*k/20)*.34) for k in range(20)],.024,'ship_wood',8,closed=True); [Z.cyl((o+1.1,109.62,u+1.1),(o+1.1+math.cos(a)*.34,109.62,u+1.1+math.sin(a)*.34),.014,'copper',8) for a in [math.tau*k/6 for k in range(6)]]; Z.col(o+.8,109.3,u,o+1.4,109.8,u+1.4,'metal')
    M=T(o+4.6,106.6,u,0); Z.box(-1.3,-.75,0,1.3,.75,.86,'ship_wood',.03,M=M,col=True); Z.box(-1.35,-.8,.86,1.35,.8,.91,'ship_wood',.015,M=M); Z.decal('map1',(o+4.6,106.6,u+.915),(0,0,1),2.2,1.4,.06); Z.prop('desk_lamp_arm_01',o+3.6,107.0,u+.91,40,1,None); Z.light(o+4.0,106.8,u+1.45,WARM,42,.25,.25,rng=5)
    for x in (3.2,-7.0): Z.cyl((o+x,109.0,u),(o+x,109.0,u+.55),.07,'chrome',12); Z.box(o+x-.32,108.7,u+.55,o+x+.32,109.3,u+.68,'black',.05); Z.box(o+x-.32,108.62,u+.66,o+x+.32,108.76,u+1.42,'black',.05); Z.col(o+x-.32,108.6,u,o+x+.32,109.3,u+1.2,'concrete')
    [rack(Z,o-8.55,103.7+i*.72,u,-90) for i in range(2)]; locker(Z,o+8.6,103.5,u,180); Z.prop('utility_box_02',o+7.2,103.1,u,180,1,None); Z.prop('television_02',o-1.6,103.35,u+1.7,180,.9,None); Z.box(o-2.0,103.05,u+1.62,o-1.2,103.7,u+1.67,'steel_dark',.01)
    for (x,y,c,m,w) in ((-6.4,106.0,COOL,'em_cool',40),(2.4,108.6,COOL,'em_cool',44),(6.8,108.6,COOL,'em_cool',40)): Z.tube_light(o+x,y,u+bh-.17,'x',mat=m,color=c,power=w)
    lampc(Z,'y',by0,o+1.6,u+2.45,1,RED,'em_red',44,7); Z.light(o,by1-.1,u+1.8,(.42,.62,1),240,16,1.2,rot=(-90,0,0),rng=9,dyn=False); Z.ent('mark',o+6.4,104.4,u,0,id='zd_vera'); Z.ent('mark',o+1.8,107.0,u,0,id='zd_br'); Z.ent('pickup',o+8.2,105.0,u+.05,0,kind='medkit'); Z.ent('pickup',o-8.4,106.4,u+.05,0,kind='ammo_rifle'); Z.den('br1',o+7.8,103.8,u+.02); Z.ent('mark',o-3.6,108,g+1.2,0,id='zd_st')
    for (k,x,y,t) in (('heavy',2.0,105.0,'zd_br'),('soldier',6.6,104.2,'zd_br'),('soldier',-6.6,105.4,'zd_br')): Z.ent('spawn',o+x,y,u,180,kind=k,trig=t)
    return Z
# ---------- бак: открытая палуба, лёд и вода вокруг
BOW=[(12.6,112.3),(12.6,136.0),(12.0,141.5),(10.6,146.5),(8.2,151.2),(5.2,155.2),(2.2,158.0),(0,158.8)]
def shroom(Z,x,y,z,h=1.1,r=.22,mat='ship_orange',col=True):
    """грибок вентиляции"""
    Z.cyl((x,y,z),(x,y,z+h*.72),r*.62,mat,16); Z.cyl((x,y,z),(x,y,z+.05),r*.9,'steel_dark',16); Z.cyl((x,y,z+h*.66),(x,y,z+h*.80),r*1.25,mat,20); Z.cyl((x,y,z+h*.80),(x,y,z+h),r*1.25,mat,20,r1=r*.35); Z.cyl((x,y,z+h*.83),(x,y,z+h*1.05),r*1.12,'snow',16,r1=r*.3)
    if col: Z.col(x-r,y-r,z,x+r,y+r,z+h,'metal')
def hatch(Z,o,y,g,h):
    """рёбра и задрайки трюмного люка"""
    for s in (-1,1):
        for i in range(8): x=o-3.3+i*.943; Z.box(x-.035,y+s*2.8-(0 if s>0 else .12),g,x+.035,y+s*2.8+(.12 if s>0 else 0),g+h-.06,'ship_orange',.008); Z.cyl((x+.47,y+s*2.86,g+h-.22),(x+.47,y+s*2.86,g+h+.06),.028,'steel_plain',8)
        for i in range(6): a=y-2.4+i*.96; Z.box(o+s*3.6-(0 if s>0 else .12),a-.035,g,o+s*3.6+(.12 if s>0 else 0),a+.035,g+h-.06,'ship_orange',.008); Z.cyl((o+s*3.66,a+.48,g+h-.22),(o+s*3.66,a+.48,g+h+.06),.028,'steel_plain',8)
    for s in (-1,1): Z.box(o-3.72,y+s*2.86-.05,g+h-.08,o+3.72,y+s*2.86+.05,g+h-.02,'steel_yellow',.012); Z.box(o+s*3.66-.05,y-2.9,g+h-.08,o+s*3.66+.05,y+2.9,g+h-.02,'steel_yellow',.012)
def buoy(Z,x,y,z,ax,n,r=.34):
    P=lambda a,rr,d:(x+d*n,y+math.cos(a)*rr,z+math.sin(a)*rr) if ax=='x' else (x+math.cos(a)*rr,y+d*n,z+math.sin(a)*rr)
    for k in range(8): Z.tube([P(math.tau*(k+i/4)/8,r,.09) for i in range(5)],.065,'ship_hi' if k%2 else 'ship_red',10)
def winchhouse(Z,o,g,X0,X1,Y0,Y1):
    """рубка лебёдок снаружи: пояса, иллюминаторы, трап, круги, рукав, грибки, прожектор"""
    for z in (1.15,2.62):
        for (a,b,c,d) in ((X0-.05,Y0-.05,X1+.05,Y0),(X0-.05,Y1,X1+.05,Y1+.05)): Z.box(a,b,g+z-.03,c,d,g+z+.03,'steel_grey',.006)
        for (a,s,lo,hi) in ((X0,-1,125.7,127.1),(X1,1,125.9,127.3)):
            for (p,q) in ((Y0,lo),(hi,Y1)): Z.box(min(a,a+s*.05),p,g+z-.03,max(a,a+s*.05),q,g+z+.03,'steel_grey',.006)
    for s,Y in ((-1,Y0),(1,Y1)):
        for x in (-1.7,0,1.7): port(Z,'y',Y,o+x,g+1.85,s,.21,'em_win','copper')
        buoy(Z,o+(-.85),Y,g+1.75,'y',s); Z.box(o+.55,min(Y,Y+s*.24),g+1.35,o+1.15,max(Y,Y+s*.24),g+2.15,'ship_red',.03); Z.box(o+.60,min(Y+s*.235,Y+s*.25),g+1.40,o+1.10,max(Y+s*.235,Y+s*.25),g+2.10,'ship_hi',.01)
        for x in (-2.5,2.5): Z.box(o+x-.04,min(Y,Y+s*.1),g,o+x+.04,max(Y,Y+s*.1),g+2.85,'steel_grey',.008)
        Z.cyl((o+2.15,Y+s*.10,g),(o+2.15,Y+s*.10,g+2.8),.05,'steel_red',10); Z.cyl((o+2.32,Y+s*.09,g),(o+2.32,Y+s*.09,g+2.8),.035,'steel_plain',10); lampc(Z,'y',Y,o,g+2.42,s,WARM,'em_warm',60,7)
    for (a,b) in ((-.26,.26),): [Z.cyl((o-2.2+q,Y1+.14,g+.2),(o-2.2+q,Y1+.14,g+3.75),.022,'steel_yellow',8) for q in (a,b)]; [Z.cyl((o-2.2+a,Y1+.14,g+.35+i*.3),(o-2.2+b,Y1+.14,g+.35+i*.3),.016,'steel_yellow',6) for i in range(11)]
    t=g+3.1; Z.railing([(X0+.1,Y0+.1),(X1-.1,Y0+.1),(X1-.1,Y1-.1),(X0+2.0,Y1-.1)],t,h=.95,col=False); Z.railing([(X0+.1,Y0+.1),(X0+.1,Y1-.1),(X0+.35,Y1-.1)],t,h=.95,col=False)
    for (x,y,h,r) in ((-2.0,125.3,1.1,.24),(2.0,127.6,1.2,.26),(1.5,125.2,.9,.18)): shroom(Z,o+x,y,t,h,r,'steel_yellow',False)
    Z.box(o-1.9,127.1,t,o-.9,128.0,t+.75,'steel_grey',.04); Z.box(o-1.95,127.05,t+.75,o-.85,128.05,t+.85,'snow',.05); [Z.cyl((o-1.4,127.55,t+.3),(o-1.4,127.08,t+.3),.26,'steel_dark',16)]
def decklife(Z,o,g):
    """палубная мелочь: грибки, спасательные плоты в кранцах, бухты троса, пожарные рожки, дорожка"""
    for (x,y,h,r) in ((-5.2,117.4,1.2,.26),(5.0,121.8,1.2,.26),(5.0,117.6,.95,.2),(-5.0,132.2,1.3,.28),(5.2,134.8,1.1,.24),(-4.9,136.0,.9,.2),(7.4,146.6,1.0,.22),(-7.4,146.6,1.0,.22)): shroom(Z,o+x,y,g,h,r)
    for s in (-1,1):
        for y in (123.2,125.4,139.0):
            x=o+s*(11.35 if y<137 else 11.0); [Z.box(x-.32,y+q-.05,g,x+.32,y+q+.05,g+.42,'steel_dark',.01) for q in (-.45,.45)]; Z.cyl((x,y-.72,g+.72),(x,y+.72,g+.72),.33,'ship_hi',20); [Z.cyl((x,y+q-.03,g+.72),(x,y+q+.03,g+.72),.345,'ship_orange',20) for q in (-.45,0,.45)]; Z.col(x-.35,y-.75,g,x+.35,y+.75,g+1.08,'metal')
        for y in (118.2,134.2): x=o+s*12.25; Z.cyl((x,y,g),(x,y,g+.8),.06,'ship_red',10); Z.cyl((x,y,g+.8),(x-s*.22,y,g+.8),.05,'ship_red',10); valve(Z,x,y,g+.86,(0,0,1),.12); Z.box(x-.1,y+.25,g+.35,x+.1,y+.85,g+1.0,'ship_red',.02)
    for (x,y,r) in ((-3.0,144.6,.42),(6.6,141.9,.36),(10.0,126.9,.40),(-10.4,128.0,.38)):
        for k in range(5): Z.tube([(o+x+math.cos(math.tau*i/18)*(r-.02*k),y+math.sin(math.tau*i/18)*(r-.02*k),g+.05+k*.065) for i in range(18)],.036,'planks',6,closed=True)
    for s in (-1,1): # жёлтые линии безопасного прохода
        for i in range(9): a=114.4+i*2.6; Z.box(o+s*4.45-.05,a,g,o+s*4.45+.05,a+1.7,g+.004,'steel_yellow',0)
    for s in (-1,1): Z.cyl((o+s*4.0,114,g+.09),(o+s*4.0,140,g+.09),.06,'steel_red',10); [Z.box(o+s*4.0-.1,114.8+i*3.1,g,o+s*4.0+.1,115.0+i*3.1,g+.17,'steel_dark',.01) for i in range(9)]
def bowx(y): # полуширина палубы
    for (a,b),(c,d) in zip(BOW[:-1],BOW[1:]):
        if b<=y<=d: return a+(c-a)*(y-b)/(d-b)
    return BOW[0][0] if y<BOW[0][1] else 0.
def ze():
    from mathutils import noise
    from ext import flood,snowcap,icicles
    Z=Zone('ZE'); r=Z.rng; o=O; g=8.0; SEA=1.4
    # палуба полосами по обводу носа
    ys=[112.3+i*1.98 for i in range(12)]+[b for a,b in BOW[1:]]; ys=sorted(set(round(y,3) for y in ys))
    for a,b in zip(ys[:-1],ys[1:]):
        wa,wb=bowx(a),bowx(b); n=8
        for i in range(n):
            u0,u1=-1+2*i/n,-1+2*(i+1)/n; P=[(o+wa*u0,a,g),(o+wa*u1,a,g),(o+wb*u1,b,g),(o+wb*u0,b,g)]
            if wb<.01: P=P[:3] if i<n-1 else P[:3]
            Z.face(P,'hull_deck')
        w=max(wa,wb); Z.col(o-w,a,g-.4,o+w,b,g,'metal')
    # фальшборт, планширь, стойки; ниже — чёрный борт с белой полосой
    L=[(x,y) for x,y in BOW]; R_=[(x,y) for x,y in L]+[(-x,y) for x,y in L[-2::-1]]
    for (p,q) in zip(R_[:-1],R_[1:]):
        P0,Q0=Vector((o+p[0],p[1],0)),Vector((o+q[0],q[1],0)); d=Q0-P0; ln=d.length; k=max(1,round(ln/2.2)); nn=Vector((d.y,-d.x,0)).normalized() # наружу
        if nn.dot(Vector(((p[0]+q[0])/2,((p[1]+q[1])/2-125)*.4,0)))<0: nn=-nn
        for i in range(k):
            a,b=P0+d*i/k,P0+d*(i+1)/k
            def quad(p1,p2,z0,z1,off0,off1,mat,flip):
                S=[p1+nn*off0+Vector((0,0,z0)),p2+nn*off0+Vector((0,0,z0)),p2+nn*off1+Vector((0,0,z1)),p1+nn*off1+Vector((0,0,z1))]; e=(S[1]-S[0]).cross(S[2]-S[0]); w=nn*(1 if not flip else -1); Z.face(S if e.dot(w)>0 else S[::-1],mat)
            quad(a,b,g,g+1.15,0,.10,'ship_hi',True); quad(a,b,g-.1,g+1.15,.06,.16,'hull_dark',False); quad(a,b,g-3.2,g-.1,-.5,.06,'hull_dark',False); quad(a,b,SEA-1.5,g-3.2,-1.4,-.5,'hull_red',False)
            M=Matrix.Translation((a+b)/2+Vector((0,0,g+1.15))+nn*.12)@Matrix.Rotation(math.atan2(d.y,d.x),4,'Z'); lk=(b-a).length; Z.box(-lk/2-.02,-.12,-.03,lk/2+.02,.12,.03,'steel_grey',.01,M=M)
            Z.box(-lk/2-.03,-.10,0,lk/2+.03,.10,.035,'snow',.015,M=M@Matrix.Translation((0,0,.03)))
            c=a+nn*.02; Z.face([c+Vector((0,0,g)),c-nn*.55+Vector((0,0,g)),c+Vector((0,0,g+1.05))],'ship_hi'); Z.face([c+Vector((0,0,g)),c+Vector((0,0,g+1.05)),c-nn*.55+Vector((0,0,g))],'ship_hi')
        M=Matrix.Translation((P0+Q0)/2)@Matrix.Rotation(math.atan2(d.y,d.x),4,'Z'); s=1 if (M.to_3x3()@Vector((0,1,0))).dot(nn)>0 else -1; Z.col(-ln/2-.1,0,g-.2,ln/2+.1,.3*s,g+1.2,'metal',M); Z.col(-ln/2-.1,0,g+1.2,ln/2+.1,.3*s,g+6,'clip',M,nav=False)
    # надстройка: лобовая стенка с окнами рубки и крыльями
    f=112.3; Z.wall('y',f,o-12.6,o+12.6,g,g+3.6,'ship_hi',[(o+.8,o+2.8,g,g+2.4)],1,None,seg=2.4)
    for i in range(12): x=o-12.2+i*2.2; (o+.3<x<o+3.3) or Z.box(x-.03,f,g,x+.03,f+.14,g+3.6,'ship_hi',skip='s')
    Z.box(o-12.6,f-.2,g+3.55,o+12.6,f+.5,g+3.75,'steel_grey',.02); u=g+3.75
    for (a,b,s) in [(-12.6,-9.35,1),(9.35,12.6,1)]: Z.box(o+a,f-6,u-.2,o+b,f+.5,u,'steel_grey',.02); Z.railing([(o+a+.05,f+.45),(o+b-.05,f+.45)],u,col=False)
    Z.wall('y',f+.0,o-9.4,o+9.4,u,u+.86,'ship_hi',(),1,seg=2.2); Z.wall('y',f+.0,o-9.4,o+9.4,u+2.2,u+3.5,'ship_hi',(),1,seg=2.2)
    for i in range(10): x=o-9.4+i*2.0889; Z.box(x-.10,f-.18,u+.8,x+.10,f+.05,u+2.25,'ship_hi',.01)
    for i in range(9): x=o-9.3+i*2.0889; Z.face([(x+1.92,f-.05,u+.86),(x,f-.05,u+.86),(x,f-.12,u+2.2),(x+1.92,f-.12,u+2.2)],'em_win' if i in(1,2,4,5,7) else 'black')
    Z.box(o-9.9,f-9,u+3.45,o+9.9,f+.7,u+3.65,'steel_grey',.03); Z.box(o-9.8,f-8.9,u+3.65,o+9.8,f+.6,u+3.80,'snow',.06)
    for k in range(20): x=o-9.5+k*1.0; Z.cyl((x,f+.62,u+3.45),(x,f+.62,u+3.45-r.uniform(.15,.7)),.035,'icicle',6,r1=.004)
    Z.cyl((o,f-4,u+3.6),(o,f-4,u+11),.28,'ship_hi',14,r1=.16); [Z.box(o-w,f-4.08,u+zz,o+w,f-3.92,u+zz+.14,'ship_hi',.02) for (w,zz) in ((2.2,6.4),(1.5,8.6))]; Z.box(o-1.4,f-4.5,u+7.1,o+1.4,f-4.2,u+7.35,'steel_grey',.03); Z.box(o-.12,f-4.1,u+11,o+.12,f-3.9,u+11.3,'em_red'); Z.light(o,f-4,u+11.6,RED,300,.5,.5,rng=9)
    for (x,a) in ((-8.6,-6),(-3.4,-2),(4.6,3),(8.8,7)):
        M=T(o+x,f+.35,u+3.35,0)@Matrix.Rotation(math.radians(-30),4,'X'); Z.box(-.28,-.16,-.24,.28,.16,.24,'steel_yellow',.04,M=M); Z.box(-.23,.16,-.19,.23,.175,.19,'em_cold',M=M); p=M@Vector((0,.3,0)); Z.light(p.x,p.y,p.z,(.80,.90,1),3000,.4,.4,rot=(58,0,a*2.2),kind='spot',angle=62,rng=26,dyn=True)
    coam(Z,'y',112.0,112.3,o+.8,o+2.8,g,g+2.4); lampc(Z,'y',f,o-.2,g+2.5,1,WARM,'em_warm',70,8); Z.decal('sign_ship',(o-6.2,f+.02,g+2.4),(0,1,0),6.4,1.1)
    # люки, рубка лебёдок с мачтой, кран, брашпиль, волнолом
    for (y,h) in ((119.2,.95),(133.6,.95)):
        Z.box(o-3.6,y-2.8,g,o+3.6,y+2.8,g+h,'ship_orange',.04,col=True); hatch(Z,o,y,g,h); [Z.box(o-3.7,y-2.8+k*1.4-.08,g+h-.0,o+3.7,y-2.8+k*1.4+.08,g+h+.10,'steel_yellow',.02) for k in range(5)]; Z.box(o-3.4,y-2.6,g+h,o+3.4,y+2.6,g+h+.07,'snow',.03)
    X0,X1,Y0,Y1=o-2.9,o+2.9,124.4,128.6; ops={'w':[(125.8,127.0,g,g+2.15)],'e':[(126.0,127.2,g,g+2.15)]}; Z.room(X0+.12,Y0+.12,X1-.12,Y1-.12,g+.02,g+2.6,'checker','ship_lo','ship_hi',ops=ops,split=1.2,wl2='ship_hi',floor=True); Z.rooms.append((X0,Y0,g-.4,X1,Y1,g+2.7))
    for (ax,c,a,b,n,op) in (('x',X0,Y0,Y1,-1,ops['w']),('x',X1,Y0,Y1,1,ops['e']),('y',Y0,X0,X1,-1,()),('y',Y1,X0,X1,1,())): Z.wall(ax,c,a,b,g,g+2.9,'ship_orange',op,n,1.15,'ship_hi',col=False)
    for (a,b,x) in ((125.8,127.0,X0),(126.0,127.2,X1-.12)): Z.frame('x',x,x+.12,a,b,g,g+2.15,'ship_orange',.10,.05,'ship_hi')
    Z.box(X0-.1,Y0-.1,g+2.85,X1+.1,Y1+.1,g+3.0,'steel_grey',.02,col=True); Z.box(X0-.05,Y0-.05,g+3.0,X1+.05,Y1+.05,g+3.14,'snow',.06); lampc(Z,'y',Y1-.12,o,g+2.2,-1,WARM,'em_warm',50,6); Z.ent('charger',o+1.4,Y0+.18,g+1.25,180); Z.ent('pickup',o-2.2,128.0,g+.07,0,kind='medkit',respawn=30); Z.ent('pickup',o+2.2,128.0,g+.07,0,kind='ammo_rifle',respawn=30); Z.ent('pickup',o-2.2,125.0,g+.07,0,kind='cells',respawn=40); Z.ent('pickup',o,128.1,g+.07,0,kind='ammo_shotgun',respawn=35); Z.prop('metal_tool_chest',o-1.2,125.0,g+.02,180)
    winchhouse(Z,o,g,X0,X1,Y0,Y1); decklife(Z,o,g)
    Z.cyl((o,126.5,g+3.0),(o,126.5,g+12.5),.22,'steel_yellow',14,r1=.14); Z.box(o-1.6,126.42,g+9.0,o+1.6,126.58,g+9.14,'ship_hi',.02); Z.box(o-.1,126.4,g+12.5,o+.1,126.6,g+12.75,'em_warm'); Z.light(o,126.5,g+13,(1,.8,.5),260,.5,.5,rng=9); [Z.cable((o+a*1.5,126.5,g+9.05),(o+a*11.9,112.8,g+7.6),.7,.018,'cable',10) for a in (-1,1)]
    cx,cy=o-8.8,129.6; Z.cyl((cx,cy,g),(cx,cy,g+4.6),1.05,'steel_yellow',28,r1=.85); Z.cyl((cx,cy,g),(cx,cy,g+.25),1.3,'steel_dark',28); Z.col(cx-1.0,cy-1.0,g,cx+1.0,cy+1.0,g+4.6,'metal'); Z.box(cx-1.3,cy-1.5,g+4.6,cx+1.3,cy+1.7,g+5.0,'steel_dark',.04); Z.box(cx-1.2,cy-1.4,g+5.0,cx-.1,cy+.4,g+6.9,'steel_yellow',.05); Z.box(cx-1.22,cy+.0,g+5.8,cx-.08,cy+.42,g+6.6,'black')
    tip=Vector((o-.6,149.4,g+12.2)); b0=Vector((cx+.7,cy+1.0,g+5.4)); dd=(tip-b0); up=Vector((0,0,1)); sdv=dd.cross(up).normalized()*.38; upv=sdv.cross(dd).normalized()*.38; n=13
    for q in (sdv+upv,sdv-upv,-sdv+upv,-sdv-upv): Z.cyl(b0+q*1.3,tip+q*.6,.055,'steel_yellow',8)
    for i in range(n):
        a,b=b0+dd*i/n,b0+dd*(i+1)/n; ka,kb=1.3-.7*i/n,1.3-.7*(i+1)/n
        for (p,q) in ((sdv+upv,sdv-upv),(sdv-upv,-sdv-upv),(-sdv-upv,-sdv+upv),(-sdv+upv,sdv+upv)): Z.cyl(a+(p if i%2 else q)*ka,b+(q if i%2 else p)*kb,.028,'steel_yellow',6,caps=False)
    Z.cyl(Vector((cx+.2,cy-.6,g+6.9)),tip+Vector((0,0,.2)),.02,'cable',6); Z.ent('mark',tip.x,tip.y,tip.z,0,id='ze_tip'); Z.ent('mark',cx+1.8,cy-.4,g,0,id='ze_crane')
    Z.box(cx+1.35,cy-.9,g,cx+1.85,cy+.1,g+1.15,'steel_yellow',.03,col=True); Z.ent('button',cx+1.9,cy-.4,g+.95,90,id='sw_crane',label='СБРОСИТЬ ГРУЗ',group='crane')
    for s in (-1,1):
        x=o+s*3.3; y=147.2; Z.box(x-1.5,y-1.2,g,x+1.5,y+1.2,g+.35,'steel_dark',.04,col=True); Z.cyl((x-1.2,y,g+1.05),(x+1.2,y,g+1.05),.62,'rust',22); [Z.cyl((x+a-.09,y,g+1.05),(x+a+.09,y,g+1.05),.92,'steel_green',26) for a in (-1.2,-.1,1.2)]; Z.box(x-1.6,y-.5,g+.35,x-1.3,y+.5,g+1.6,'steel_green',.04); Z.box(x+1.3,y-.5,g+.35,x+1.6,y+.5,g+1.6,'steel_green',.04); Z.col(x-1.6,y-.9,g,x+1.6,y+.9,g+1.9,'metal')
        for i in range(12): p=Vector((x+.45*s,y+.8,g+1.2)).lerp(Vector((o+s*2.6,153.6,g+.15)),i/11); M=Matrix.Translation(p)@Matrix.Rotation(math.radians(90*(i%2)),4,'Y'); Z.tube([M@Vector((math.cos(math.tau*k/10)*.10,math.sin(math.tau*k/10)*.24,0)) for k in range(10)],.045,'rust',6,closed=True)
        Z.cyl((o+s*2.6,153.7,g-.05),(o+s*2.6,153.7,g+.18),.42,'steel_dark',18)
        for (x,y) in ((11.3,115.4),(11.3,130.6),(9.2,144.8)): [Z.cyl((o+s*x+a,y,g),(o+s*x+a,y,g+.62),.16,'steel_dark',14) or Z.cyl((o+s*x+a,y,g+.62),(o+s*x+a,y,g+.70),.21,'steel_dark',14) for a in (-.32,.32)]; Z.box(o+s*x-.65,y-.28,g,o+s*x+.65,y+.28,g+.08,'steel_dark',.01); Z.col(o+s*x-.5,y-.2,g,o+s*x+.5,y+.2,g+.7,'metal')
    for s in (-1,1): # волнолом
        M=Matrix.Translation((o+s*6.2,141.6,g))@Matrix.Rotation(math.radians(-s*16),4,'Z'); Z.box(-4.3,-.05,0,4.3,.05,1.35,'ship_hi',.01,M=M); [Z.box(a-.03,-.7,0,a+.03,-.05,1.1,'ship_hi',M=M) for a in (-3.9,-2.3,-.7,.9,2.5,4.0)]; Z.box(-4.35,-.12,1.32,4.35,.10,1.40,'steel_yellow',.02,M=M); Z.col(-4.3,-.7,0,4.3,.08,1.4,'metal',M)
    container(Z,o-9.6,119.4,g,90,'container_b'); container(Z,o+9.4,119.0,g,90,'container_r'); can(Z,o+9.2,133.4,g,-90,'container_g','ce1',6.0,.8); Z.ent('pickup',o+9.2,136.0,g+.2,0,kind='medkit',respawn=40); container(Z,o-9.6,119.6,g+2.56,92,'container_g')
    for (x,y) in ((-6.0,137.4),(-5.3,137.9),(6.8,123.6),(5.8,138.2),(-6.6,122.6)): Z.ent('barrel',o+x,y,g,0)
    for (x,y,a,zz) in ((5.6,115.2,4,0),(6.5,115.4,-8,0),(6.0,115.3,14,.8),(-4.6,137.8,10,0)): Z.prop('wooden_crate_02',o+x,y,g+zz,a,1.0)
    cratec(Z,o+6.4,129.6,g,18,1.0); cratec(Z,o-6.2,115.8,g,-14,1.0); cratec(Z,o+1.8,138.6,g,30,.85); Z.prop('hand_truck',o-4.6,116.2,g,60); Z.ent('crate',o+11.2,127.6,g,5); Z.ent('crate',o-11.2,125.0,g,-5); Z.ent('crate',o+4.8,144.6,g,10)
    for i in range(46): # снежные намёты у бортов и препятствий
        y=r.uniform(113,150); s=r.choice((-1,1)); x=s*(bowx(y)-r.uniform(.2,1.0)); Z.rock((o+x,y,g-.06),(r.uniform(.5,1.2),r.uniform(.8,2.2),r.uniform(.12,.3)),'snow',seed=i,nu=12,nv=5,amp=.25)
    for (x,y,q) in ((-3.7,122.2,1.0),(3.7,130.6,1.1),(-3.4,136.6,1.2),(2.9,124.2,.9),(-8.6,122.8,1.2),(8.3,115.6,1.0)): Z.rock((o+x,y,g-.06),(q,q*.7,.24),'snow',seed=int(q*70),nu=12,nv=5,amp=.25)
    for (x,y,s) in ((4,122.6,4),(-5,133,5),(1,144,5),(7,140,4)): Z.decal('oil',(o+x,y,g),(0,0,1),s,s,x)
    Z.decal('heli_h',(o,133.6,g+1.03),(0,0,1),3.6,3.6) if False else None
    # лёд и канал битого льда вокруг корабля
    n=44; rings=[17,21,26,33,43,58,80,115,170,235]; ctr=(o,128.)
    def ice(a,q): x,y=ctr[0]+math.cos(a)*q*(.86 if q<60 else 1),ctr[1]+math.sin(a)*q*(1.72 if q<30 else 1.72-(min(q,60)-30)/30*.72); h=SEA+.10+(.55*max(0,noise.noise(Vector((x*.05,y*.05,1.7))))+1.7*max(0,noise.noise(Vector((x*.016,y*.016,5.1)))-.12))*min(1,max(0,(q-24)/30)); return Vector((x,y,h))
    for i in range(n):
        a,b=math.tau*i/n,math.tau*(i+1)/n
        for k in range(1,len(rings)-1): Z.face([ice(a,rings[k]),ice(a,rings[k+1]),ice(b,rings[k+1]),ice(b,rings[k])],'snowfar' if rings[k]>40 else 'ice_lake' if noise.noise(Vector((i*.6,k*1.1,2)))>.12 else 'snow',smooth=True)
        q0,q1=ice(a,rings[1]),ice(b,rings[1]); Z.face([q0,q1,q1-Vector((0,0,1.0)),q0-Vector((0,0,1.0))][::-1],'ice_edge')
    Z.floor(o-40,70,o+40,190,SEA-.35,'water_black',col=False,seg=9)
    for i in range(70): # битый лёд в канале
        a=r.uniform(0,math.tau); q=r.uniform(15.4,21); p=ice(a,q); 
        if abs(p.x-o)<bowx(p.y)+.8 and 100<p.y<159.5: continue
        m=r.randrange(5,8); s=r.uniform(.6,2.0); M=Matrix.Translation((p.x,p.y,SEA-.18))@Matrix.Rotation(r.uniform(0,6),4,'Z')@Matrix.Rotation(r.uniform(-.09,.09),4,'X'); T_=[M@Vector((math.cos(math.tau*k/m)*s*r.uniform(.75,1.1),math.sin(math.tau*k/m)*s*r.uniform(.75,1.1),.12)) for k in range(m)]; B_=[v-Vector((0,0,.4)) for v in T_]; Z.face(T_,'snow' if i%3 else 'ice_lake'); [Z.face([B_[k],B_[(k+1)%m],T_[(k+1)%m],T_[k]],'ice_edge') for k in range(m)]
    for i in range(16): a=r.uniform(0,math.tau); q=r.uniform(34,110); p=ice(a,q); Z.rock((p.x,p.y,p.z-.3),(r.uniform(1.5,5),r.uniform(1,3),r.uniform(.8,2.8)),'ice',top='snow',seed=i+40,nu=14,nv=8,amp=.5)
    # метки боя
    for i,(x,y) in enumerate(((-13.4,121.5),(13.4,123.0),(-13.2,137.0),(13.2,135.5))): Z.ent('mark',o+x,y,g,0,id='tent%d'%i)
    Z.ent('mark',o,160.5,g,0,id='ze_head'); Z.ent('mark',o+1.8,114.4,g,0,id='ze_start'); Z.ent('mark',o,130,g+6,0,id='midZE'); Z.ent('start9' if False else 'mark',o,121,g+1,0,id='ze_mid')
    return Z
