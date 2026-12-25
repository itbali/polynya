"""Экстерьер станции (меню, вступление, финал): центр x=400. Камеры смотрят на север (+y) с юга."""
import math,random,bmesh,os
from mathutils import Vector,Matrix,noise
from kit import *; from furn import *
WARM=(1,.74,.46); RED=(1,.15,.07); OX,OY=400,0
B=[(0,8,22,9,5,'corrug',0),(-17,2.5,9,7,4,'redsheet',18),(18,3.5,10,8,6.5,'factory',-14),(3,20,12,8,9,'steel_grey',0)]
ROAD=[(-.5,2),(-1,-10),(-2.5,-17),(-7,-28),(-15,-44),(-27,-70),(-40,-110)]
CAT=(9.6,-9.2,-32) # вездеход: x, y, поворот (модель смотрит вдоль −y)
SURF=False # второй двор «Поверхность» (зона ZS, центр x=800): озеро с полыньёй, площадка вертолёта, лагерь «Полюса», проход к мачте
LAKE=(17,-46,15.5); HOLE=2.5; ICE=-.34; PAD=(3.5,-25,8.6); MAST=(15.6,14.2)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
def seg(p,a,b):
    ax,ay=a; bx,by=b; dx,dy=bx-ax,by-ay; t=min(1,max(0,((p[0]-ax)*dx+(p[1]-ay)*dy)/(dx*dx+dy*dy))); return math.hypot(p[0]-ax-dx*t,p[1]-ay-dy*t)
def droad(x,y): return min(seg((x,y),a,b) for a,b in zip(ROAD[:-1],ROAD[1:]))
def dbox(x,y,b):
    a=math.radians(b[6]); dx,dy=x-b[0],y-b[1]; u=dx*math.cos(a)+dy*math.sin(a); v=-dx*math.sin(a)+dy*math.cos(a); qx,qy=abs(u)-b[2]/2,abs(v)-b[3]/2
    return math.hypot(max(qx,0),max(qy,0))+min(max(qx,qy),0)
def yard(x,y): # площадка перед станцией
    qx,qy=abs(x-1)-13,abs(y+4.5)-8.5; return math.hypot(max(qx+3,0),max(qy+3,0))+min(max(qx+3,qy+3),0)-3
DOORW=[] # места у дверей домов, куда можно войти: снег там протоптан
def H(x,y):
    d=math.hypot(x,y); big=noise.fractal(Vector((x*.018,y*.018,3.3)),.9,2.1,5)*5.5*ss(24,70,d)
    wx,wy=x*.94+y*.34,-x*.34+y*.94 # ветер вдоль wx
    sas=(1-abs(noise.noise(Vector((wx*.085,wy*.30,7.7))))*1.6)*.34+noise.noise(Vector((wx*.24,wy*.8,1.2)))*.13+noise.noise(Vector((x*.09,y*.09,9)))*.35
    ys,rd=yard(x,y),droad(x,y); clr=min(ss(0,3.2,ys),ss(1.9,4.6,rd)); h=(big+sas+.12)*clr
    n=.55+.75*max(0,noise.noise(Vector((x*.42,y*.42,4.4)))+.35)
    berm=math.exp(-((ys-1.5)/1.05)**2)*.95*ss(2.6,5.0,rd)+math.exp(-((rd-3.5)/.8)**2)*.5*ss(1,5,ys); h+=berm*n
    db=min(dbox(x,y,b) for b in B); gate=1-math.exp(-((x)/3.6)**4) if y<5 else 1; h+=.95*math.exp(-max(0,db)/1.0)*(.35+.9*max(0,noise.noise(Vector((x*.33,y*.33,8.8)))+.4))*gate
    h+=noise.noise(Vector((x*.9,y*.9,2)))*.035; o=math.hypot(x+9.5,y+21); h*=ss(1.5,5.5,o); h-=1.6*ss(60,100,d)*0
    if SURF:
        lx,ly=x-LAKE[0],y-LAKE[1]; a=math.atan2(ly,lx); lr=math.hypot(lx,ly)-LAKE[2]*(1+.13*math.sin(2*a+.6)+.07*math.sin(5*a+2)); h=h*ss(-.5,6,lr)+(ICE-.9)*(1-ss(-3.2,.9,lr))+.55*math.exp(-((lr-2.2)/1.3)**2)*(.4+.9*max(0,noise.noise(Vector((x*.3,y*.3,21)))+.35))
        pr=math.hypot(x-PAD[0],y-PAD[1])-PAD[2]; h=h*ss(-.4,3.4,pr)+.42*math.exp(-((pr-1.6)/.9)**2)*(.4+.9*max(0,noise.noise(Vector((x*.4,y*.4,31)))+.3))*(1 if droad(x,y)>3 else .15)
        mr=math.hypot((x-MAST[0])/1.15,y-MAST[1])-6; h=h*(.22+.78*ss(-1,3,mr)); al=seg((x,y),(14.6,-3),(14.9,9)); h=h*(.16+.84*ss(1.1,2.6,al))
        for (dx_,dy_) in DOORW: h*=.10+.90*ss(1.1,3.2,math.hypot(x-dx_,y-dy_))
        dd=math.hypot(x/1.02,(y+20)/1.18); h+=(5.2+2.4*noise.noise(Vector((x*.05,y*.05,41))))*ss(37,50,dd)
    return h
def snowcap(Z,M,w,d,z,t=.42,seed=0,lip=.22,mat='snow'):
    """снежная шапка с карнизом на прямоугольной крыше"""
    nx,ny=max(6,int(w/.55)),max(5,int(d/.55)); G=[]
    for i in range(nx+1):
        row=[]
        for j in range(ny+1):
            u,v=-w/2+w*i/nx,-d/2+d*j/ny; e=min(u+w/2,w/2-u,v+d/2,d/2-v); q=Vector((u*.45+seed*3.1,v*.45,seed)); k=t*(1-math.exp(-e/.3))*(.8+.55*noise.noise(q))+.05
            if e<.01: # край: свес наружу
                s=lip*(.55+.9*max(0,noise.noise(q*2.3)+.3)); u+=s*(1 if u>w/2-.01 else -1 if u<-w/2+.01 else 0); v+=s*(1 if v>d/2-.01 else -1 if v<-d/2+.01 else 0); k=-.04+.05*noise.noise(q*3)
            row.append(M@Vector((u,v,z+k)))
        G.append(row)
    for i in range(nx):
        for j in range(ny): Z.face([G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]],mat,smooth=True)
    for i in range(nx): Z.face([G[i+1][0],G[i][0],M@Vector((-w/2+w*i/nx,-d/2,z-.02)),M@Vector((-w/2+w*(i+1)/nx,-d/2,z-.02))],mat,smooth=True)
    for j in range(ny): Z.face([G[0][j],G[0][j+1],M@Vector((-w/2,-d/2+d*(j+1)/ny,z-.02)),M@Vector((-w/2,-d/2+d*j/ny,z-.02))],mat,smooth=True); Z.face([G[nx][j+1],G[nx][j],M@Vector((w/2,-d/2+d*j/ny,z-.02)),M@Vector((w/2,-d/2+d*(j+1)/ny,z-.02))],mat,smooth=True)
def icicles(Z,M,a,b,n,r,skip=None):
    a,b=Vector(a),Vector(b)
    for i in range(n):
        t=r.random(); p=a.lerp(b,t); 
        if skip and skip(p): continue
        q=noise.noise(Vector((p.x*.5,p.y*.5,3)))+.55; L=max(.1,(.12+.75*r.random()**2.2)*q*1.2); p=M@(p+Vector((0,r.uniform(-.03,.03),0))); Z.cyl(p,p-Vector((0,0,L)),.022+L*.045,'icicle',6,r1=.004,caps=False)
def window(Z,M,u,v,z,w,h,lit,r,snow=True):
    """окно с рамой, переплётом и шторкой; стена — плоскость y=v, наружу −y"""
    Z.box(u-w/2,v-.02,z,u+w/2,v+.01,z+h,'em_win' if lit else 'lens_dark',M=M)
    for q in ((u-w/2-.09,z-.09,u+w/2+.09,z),(u-w/2-.09,z+h,u+w/2+.09,z+h+.09),(u-w/2-.09,z,u-w/2,z+h),(u+w/2,z,u+w/2+.09,z+h)): Z.box(q[0],v-.13,q[1],q[2],v,q[3],'steel_dark',.015,M=M)
    Z.box(u-.025,v-.07,z,u+.025,v-.02,z+h,'steel_dark',M=M); Z.box(u-w/2,v-.07,z+h*.62,u+w/2,v-.02,z+h*.62+.04,'steel_dark',M=M)
    if lit and r.random()<.75:
        k=r.randint(3,7); [Z.box(u-w/2+.02,v-.045,z+h-.07*(i+1),u+w/2-.02,v-.028,z+h-.07*i-.022,'plaster_white',M=M) for i in range(k)]
    if lit and r.random()<.5: x0=u+r.uniform(-.3,.2)*w; Z.box(x0,v-.03,z,x0+.16,v-.024,z+r.uniform(.15,.3),'black',.01,M=M)
    if snow: Z.box(u-w/2-.14,v-.22,z-.14,u+w/2+.14,v,z-.09,'steel_dark',.01,M=M); Z.rock(M@Vector((u,v-.12,z-.08)),(w*.62,.12,.10),'snow',None,None,int(u*7+z),14,6,.25)
def bld(Z,b,r,win=None,ice=True,t=.42,core=None,ribs=True):
    x,y,w,d,h,m,rot=b; M=T(OX+x,OY+y,0,rot)
    if core: core(M)
    else: Z.box(-w/2,-d/2,-1,w/2,d/2,h,m,.05,M=M); Z.box(-w/2-.07,-d/2-.07,-1,w/2+.07,d/2+.07,.42,'conc_dirty',.03,M=M)
    for sx in (-1,1):
        for sy in (-1,1): Z.box(sx*w/2-.09,sy*d/2-.09,.4,sx*w/2+.09,sy*d/2+.09,h,'steel_dark',.02,M=M)
    n=max(2,round(w/3.4)); ribs and [Z.box(-w/2+w*i/n-.05,-d/2-.06,.4,-w/2+w*i/n+.05,-d/2,h-.2,'steel_dark',.012,M=M) for i in range(1,n) if abs(-w/2+w*i/n)>2.8 or x!=0]
    Z.box(-w/2-.28,-d/2-.28,h-.16,w/2+.28,d/2+.28,h+.06,'steel_dark',.03,M=M); Z.box(-w/2-.05,-d/2-.05,h*.40,w/2+.05,-d/2,h*.40+.07,'steel_dark',.01,M=M,) if x!=0 and ribs else None
    snowcap(Z,M,w+.4,d+.4,h+.06,t,seed=int(abs(x)*3+h)); 
    if ice: icicles(Z,M,(-w/2-.2,-d/2-.27,h-.13),(w/2+.2,-d/2-.27,h-.13),int(w*3.4),r); icicles(Z,M,(-w/2-.27,-d/2,h-.13),(-w/2-.27,d/2,h-.13),int(d*2.2),r)
    for (u,z,ww,hh,lit) in win or (): 
        window(Z,M,u,-d/2,z,ww,hh,lit,r)
        if lit: p=M@Vector((u,-d/2-.55,z+hh*.4)); Z.light(p.x,p.y,p.z,WARM,34,ww*.8,hh*.8,(-80,0,rot),rng=6)
    return M
def lamp(Z,x,y,rot=0,h=5.4,w=250):
    z=H(x,y); M=T(OX+x,OY+y,z,rot); Z.box(-.22,-.22,-.6,.22,.22,.28,'conc_dirty',.03,M=M); Z.cyl(M@Vector((0,0,.2)),M@Vector((0,0,h)),.085,'steel_grey',12,r1=.055); Z.tube([M@Vector((0,-1.15*math.sin(t*math.pi/2/7),h-.05+.42*(1-math.cos(t*math.pi/2/7))**.7)) for t in range(8)],.04,'steel_grey',8)
    Z.box(-.17,-1.75,h+.28,.17,-1.0,h+.42,'steel_dark',.04,M=M); Z.box(-.13,-1.70,h+.262,.13,-1.06,h+.282,'em_warm',M=M); Z.rock(M@Vector((0,-1.38,h+.42)),(.24,.42,.11),'snow',None,None,int(x),12,6,.25); icicles(Z,M,(-.15,-1.72,h+.28),(.15,-1.72,h+.28),4,Z.rng)
    Z.box(-.11,-.13,1.2,.11,-.05,1.6,'steel_grey',.01,M=M); p=M@Vector((0,-1.38,h+.15)); Z.light(p.x,p.y,p.z,WARM,w,.28,.6,(0,0,rot),kind='spot',angle=128,rng=15)
def tanksnow(Z,M,k):
    n,m=22,8; G=[]
    for i in range(n+1):
        u=-2.42+4.84*i/n; row=[]
        for j in range(m+1):
            a=(j/m-.5)*math.radians(118+16*noise.noise(Vector((u*.8,k*5,1)))); t=.96+.17*max(0,math.cos(a*1.5))*(1-math.exp(-min(u+2.42,2.42-u)/.2))*(.8+.6*noise.noise(Vector((u,k*3,a)))); row.append(M@Vector((u,math.sin(a)*t,1.35+math.cos(a)*t)))
        G.append(row)
    for i in range(n):
        for j in range(m): Z.face([G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]],'snow',smooth=True)
from houses import *
import houses as hs
FL1,FL2,TW2=.30,.20,3.2
def barrack(Z,r):
    """казарма: общая комната с печкой, тёмная кладовая, окна во все стороны, два выхода"""
    b=B[1]; x,y,w,d,h,m,rot=b; t=.22; ops=dict(s=[(3.75,FL1,5.25,2.5),(1.15,1.3,2.65,2.4),(6.65,1.3,8.15,2.4)],e=[(1.0,FL1,2.5,2.5)],n=[(1.2,1.3,2.7,2.4)],w=[(3.6,1.3,5.1,2.4)])
    def core(M):
        for k,(o,L) in hs.sides(M,w,d).items():
            panel(Z,o,L,-.7,h,t,ops[k],m,'plaster',inset=(t,t)); [frame(Z,o,q,t,'steel_dark',win=q[1]>1,glass='glass_dirty') for q in ops[k]]
            for u0,u1 in ((0,ops[k][0][0]),(ops[k][0][2],L)) if ops[k][0][1]<1 else ((0,L),): Z.box(u0-.07 if u0==0 else u0,-.07,-.7,u1+.07 if u1==L else u1,-.001,.42,'conc_dirty',.0,M=o)
        plate(Z,M,-w/2+t,-d/2+t,w/2-t,d/2-t,FL1,'lino'); plate(Z,M,-w/2+t,-d/2+t,w/2-t,d/2-t,h-.2,'ceiling',up=False); [Z.face([M@Vector(q) for q in p],'checker') for p in ([(-.75,-d/2,FL1),(.75,-d/2,FL1),(.75,-d/2+t,FL1),(-.75,-d/2+t,FL1)],[(w/2-t,-2.5,FL1),(w/2,-2.5,FL1),(w/2,-1.0,FL1),(w/2-t,-1.0,FL1)])]; Z.col(-.75,-d/2,0,.75,-d/2+t,FL1,'metal',M); Z.col(w/2-t,-2.5,0,w/2,-1.0,FL1,'metal',M)
        # кладовая в углу
        a=M@Matrix.Translation((-w/2+t,.7,0)); panel(Z,a,3.4,FL1,h-.2,.10,[(1.6,FL1,3.0,2.45)],'plaster','plaster'); frame(Z,a,(1.6,FL1,3.0,2.45),.10,'steel_grey'); leaf(Z,a,(1.6,FL1,3.0,2.45),.10,96,'steel_grey'); c=M@Matrix.Translation((-w/2+t+3.4,.7,0))@Matrix.Rotation(math.pi/2,4,'Z'); panel(Z,c,d/2-t-.7,FL1,h-.2,.10,(),'plaster','plaster')
        bunk(Z,M,3.72,1.9,FL1,90); bunk(Z,M,.35,2.82,FL1,0); stove(Z,M,-3.65,-2.6,FL1,h+.9); table(Z,M,1.5,-.4,FL1); q=M@Vector((0,0,0))
        for (u,v,n_,z_,a_) in ((.9,-1.25,'metal_stool_01',FL1,20),(2.2,.35,'metal_stool_01',FL1,70),(1.9,-.45,'vintage_radio_transceiver',FL1+.76,190),(1.0,-.2,'office_notepads',FL1+.76,30),(-1.6,2.6,'wooden_military_crate',FL1+.0,10),(-3.55,2.85,'steel_frame_shelves_03',FL1,0),(-2.5,2.75,'cardboard_box_01',FL1,25),(-3.8,1.35,'wooden_crate_02',FL1,80),(4.0,-2.9,'metal_jerrycan',FL1,40)): p=M@Vector((u,v,z_)); Z.prop(n_,p.x,p.y,p.z,rot+a_)
        for k,u in enumerate((-3.0,-2.55)): p=M@Vector((u-.9,.42,FL1)); locker(Z,p.x,p.y,p.z,rot,k==1)
        bulk(Z,M,1.4,-.3,h-.2,w=210,rng=8); bulk(Z,M,-2.4,-1.6,h-.2,w=130,rng=7)
        c=(OX+x,OY+y); Z.dark(-w/2+.12,-d/2+.12,FL1-.3,w/2-.12,d/2-.12,h-.1,(.1,.1,.1,.1),k=.42,yaw=rot,c=c); Z.dark(-w/2+.12,.75,FL1-.3,-.92,d/2-.12,h-.1,(.1,.1,.05,.1),yaw=rot,c=c)
    M=bld(Z,b,r,None,t=.5,core=core,ribs=False); Z.box(w/2,-2.45,-.3,w/2+.9,-1.05,.3,'grate',.02,M=M,col=True); Z.col(-.75,-d/2-.9,-.3,.75,-d/2,.3,'metal',M); hs.leaf(Z,hs.sides(M,w,d)['s'][0],(3.75,FL1,5.25,2.5),t,104,'steel_green')
    return M
def diesel(Z,r):
    """дизельная у мачты: внизу машина и полутьма, наверху антресоль с окнами на маяк"""
    b=B[2]; x,y,w,d,h,m,rot=b; t=.24; TW=3.2; ops=dict(s=[],e=[],w=[(1.0,FL2,3.0,2.7),(4.6,1.25,6.2,2.3),(3.4,4.1,5.2,5.3)],n=[(6.4,FL2,7.9,2.5),(8.3,1.25,9.5,2.3),(3.6,1.25,5.4,2.3),(1.4,4.1,3.2,5.3),(4.2,4.1,6.0,5.3),(7.0,4.1,8.8,5.3)])
    def core(M):
        for k,(o,L) in hs.sides(M,w,d).items(): panel(Z,o,L,-.7,h,t,ops[k],m,'conc_wall',inset=(t,t)); [frame(Z,o,q,t,'steel_dark' if q[1]>1 else 'steel_yellow',win=q[1]>1,glass='glass_dirty' if q[1]<3 else None) for q in ops[k]]
        plate(Z,M,-w/2+t,-d/2+t,w/2-t,d/2-t,FL2,'conc_dirty'); plate(Z,M,-w/2+t,-d/2+t,w/2-t,d/2-t,h-.2,'factory',up=False)
        for (o,q) in ((hs.sides(M,w,d)['w'][0],(1.0,3.0)),(hs.sides(M,w,d)['n'][0],(6.4,7.9))): Z.face([o@Vector((a_,b_,FL2)) for a_,b_ in ((q[0],0),(q[1],0),(q[1],t),(q[0],t))],'checker'); Z.col(q[0],0,-.2,q[1],t,FL2,'metal',o)
        # антресоль вдоль северной стены и лестница вдоль восточной
        ym=1.95; yn=d/2-t; xe=w/2-t; plate(Z,M,-w/2+t,ym,xe,yn,TW,'checker',th=.12,seg=1.2); plate(Z,M,-w/2+t,ym,xe,yn,TW-.12,'steel_dark',up=False,col=False); Z.box(-w/2+t,ym-.05,TW-.26,xe-1.15,ym+.05,TW,'steel_yellow',M=M); [Z.box(u-.07,ym-.02,FL2,u+.07,ym+.12,TW-.12,'steel_yellow',.01,M=M,col=True) for u in (-4.3,-1.2,2.0)]
        steps(Z,M,xe-1.1,xe-.05,-2.7,ym,FL2,TW,13,rail=(0,)); rail(Z,M,[(-w/2+t,ym),(xe-1.15,ym)],TW)
        # дизель: рама, блок, крышки цилиндров, радиатор, выхлоп
        bx=lambda a,b_,c,e,f,g,mm,bv=.02,cl=False:Z.box(a,b_,c,e,f,g,mm,bv,M=M,col=cl); z=FL2; bx(-3.4,-2.5,z,1.4,-.7,z+.35,'conc_layers',.03,True); bx(-2.6,-2.1,z+.35,.2,-1.1,z+1.35,'steel_green',.05,True); [Z.cyl(M@Vector((-2.2+k*.52,-1.6,z+1.35)),M@Vector((-2.2+k*.52,-1.6,z+1.72)),.19,'steel_dark',14) for k in range(5)]; [Z.cyl(M@Vector((-2.2+k*.52,-1.6,z+1.72)),M@Vector((-2.2+k*.52,-1.6,z+1.8)),.10,'copper',10) for k in range(5)]
        bx(-3.3,-2.2,z+.35,-2.75,-1.0,z+1.7,'steel_dark',.03,True); [bx(-3.33,-2.12+k*.13,z+.45,-3.30,-2.06+k*.13,z+1.6,'steel_grey',0) for k in range(8)]; Z.cyl(M@Vector((.2,-1.6,z+.85)),M@Vector((1.2,-1.6,z+.85)),.46,'steel_blue',22); Z.col(.2,-2.1,z+.3,1.25,-1.1,z+1.3,'metal',M); Z.pipe([M@Vector((-2.4,-1.95,z+1.5)),M@Vector((-.2,-1.95,z+1.5)),M@Vector((-.2,-1.95,h))],.11,'rust',12,1.5); Z.tube([M@Vector(p) for p in ((1.0,-1.6,z+1.3),(1.1,-1.6,z+2.0),(1.5,-2.6,z+2.4),(1.5,-d/2+t+.05,z+2.4))],.035,'cable',7)
        o=M@Matrix.Translation((2.4,-d/2+t+.02,FL2)); bx(1.6,-d/2+t,z+.1,3.0,-d/2+t+.38,z+2.0,'steel_grey',.02,True); [bx(1.7+k*.42,-d/2+t+.38,z+1.35,2.02+k*.42,-d/2+t+.40,z+1.7,('scr_1','scr_4','lens_dark')[k],0) for k in range(3)]; [bx(1.72+k*.15,-d/2+t+.38,z+1.12,1.78+k*.15,-d/2+t+.405,z+1.18,('em_red','em_green','em_amber')[k%3],0) for k in range(8)]
        for (u,v,n_,z_,a_) in ((-4.2,.3,'old_military_compressor',z,95),(-4.0,-3.2,'barrel_03',z,0),(-3.3,-3.35,'barrel_03',z,50),(.4,3.2,'wooden_military_crate',z+.0,8),(.2,2.6,'wooden_military_crate',z,70),(3.0,-.2,'metal_tool_chest',z,-90),(3.0,1.0,'steel_frame_shelves_03',z,90),(-3.6,3.1,'plastic_crate_02',TW,12),(1.2,3.3,'wooden_military_crate',TW,3),(2.0,2.45,'ammo_box',TW,40),(-1.6,3.35,'metal_toolbox',TW,0)): p=M@Vector((u,v,z_)); Z.prop(n_,p.x,p.y,p.z,rot+a_)
        bulk(Z,M,-2.6,.6,TW+1.9,'em_amber',(1,.62,.30),330,10); bulk(Z,M,2.2,2.9,h-.25,'em_cold',(.75,.88,1),130,8); bulk(Z,M,-2.2,2.9,TW-.14,'em_amber',(1,.62,.30),70,6); p=M@Vector((2.3,-3.0,1.6)); Z.light(p.x,p.y,p.z,(1,.3,.15),22,.4,.3,rng=4)
        c=(OX+x,OY+y); Z.dark(-w/2+.14,-d/2+.14,-.2,w/2-.14,d/2-.14,h-.1,(.6,.1,.1,.6),k=.55,yaw=rot,c=c)
    M=bld(Z,b,r,[(-3.4,3.2,1.5,1.05,False),(-1.1,3.2,1.5,1.05,True),(1.2,3.2,1.5,1.05,True),(3.5,3.2,1.5,1.05,True)],core=core); Z.box(-w/2-1.0,.85,-.4,-w/2,3.15,.2,'conc_dirty',.03,M=M,col=True); Z.box(-3.0,d/2,-.4,-1.4,d/2+.9,.2,'grate',.02,M=M,col=True); o=hs.sides(M,w,d)['w'][0]; Z.box(1.0,-.10,2.35,3.0,-.02,2.75,'shutter',M=o); p=M@Vector((-w/2-.5,2,2.9)); Z.box(-w/2-.22,1.7,2.86,-w/2-.02,2.3,2.98,'em_warm',.01,M=M); Z.light(p.x,p.y,p.z,WARM,60,.4,.3,(0,0,0),rng=6); return M
def garage(Z,r):
    """гараж за воротами: темно, укрытия, кладовая в глубине"""
    def core(M):
        w,d,h=22,9,5; t=.3
        for k in (-1,1): Z.box(min(k*5,k*11),-d/2,-1,max(k*5,k*11),d/2,h,'corrug',.0,M=M); Z.box(min(k*5,k*11.07),-d/2-.07,-1,max(k*5,k*11.07),d/2+.07,.42,'conc_dirty',.0,M=M); Z.col(min(k*5,k*11.08),-d/2-.08,-2,max(k*5,k*11.08),d/2+.08,h+.2,'metal',M)
        S=hs.sides(M,10,d); panel(Z,S['s'][0],10,-.7,h,t,[(3.0,-.7,7.0,3.1)],'corrug','corrug',inset=(t,t)); panel(Z,S['n'][0],10,-.7,h,t,(),'corrug','corrug',inset=(t,t)); [panel(Z,S[k][0],d,-.05,h,t,(),'corrug','corrug',col=False,outer=False,inset=(t,t)) for k in 'ew']
        for (a_,b_) in ((0,3.0),(7.0,10)): Z.box(a_,-.07,-.7,b_,-.001,.42,'conc_dirty',M=S['s'][0])
        plate(Z,M,-5+t,-d/2,5-t,d/2-t,.05,'conc_dirty',seg=1.5); plate(Z,M,-5+t,-d/2+t,5-t,d/2-t,h-.2,'factory',up=False); Z.col(-5,-d/2,h-.2,5,d/2,h+.2,'metal',M); [Z.box(-5+t,v-.06,h-.42,5-t,v+.06,h-.2,'steel_yellow',M=M) for v in (-2.6,0,2.4)]
        a=M@Matrix.Translation((1.4,1.7,0)); panel(Z,a,5-t-1.4,.05,h-.2,.12,(),'corrug','corrug'); c=M@Matrix.Translation((1.4,1.7,0))@Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Translation((0,-.12,0)); panel(Z,c,d/2-t-1.7,.05,h-.2,.12,[(.7,.05,2.1,2.3)],'corrug','corrug'); frame(Z,c,(.7,.05,2.1,2.3),.12,'steel_yellow')
        z=.05
        for (u,v,n_,z_,a_) in ((-3.9,3.2,'steel_frame_shelves_03',z,0),(-1.6,3.5,'metal_tool_chest',z,180),(-.2,3.5,'drill_press_01',z,180),(-4.2,.4,'old_military_compressor',z,90),(-1.7,.2,'wooden_crate_02',z,14),(-.7,.4,'wooden_military_crate',z,80),(-1.1,.3,'wooden_military_crate',z+.62,20),(3.9,-1.2,'barrel_03',z,0),(3.2,-.8,'barrel_03',z,40),(4.1,-.4,'barrel_03',z,70),(2.6,-2.6,'portable_welding_cart',z,-30),(-4.0,-2.9,'tool_cart',z,20),(3.6,3.2,'wooden_crate_01',z,10),(2.2,3.7,'cardboard_box_01',z,40),(4.1,2.2,'plastic_crate_01',z,0),(.8,-1.3,'hand_truck',z,60)): p=M@Vector((u,v,z_)); Z.prop(n_,p.x,p.y,p.z,a_)
        Z.dark(-4.9,-d/2+.1,-.6,4.9,d/2-.1,h-.1,(.1,.1,2.6,.1),yaw=0,c=(OX,OY+8))
    return bld(Z,B[0],r,[(-9,2.1,1.5,1.0,True),(-6.3,2.1,1.5,1.0,False),(6.6,2.1,1.5,1.0,True),(9.2,2.1,1.5,1.0,False)],core=core)
def radome(Z,c,R):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=R); c=Vector(c); cut=-R*.45
    for f in bm.faces:
        if f.calc_center_median().z>cut: Z.face([c+v.co*.985 for v in f.verts],'plaster_white')
    for e in bm.edges:
        a,b=e.verts[0].co,e.verts[1].co
        if (a.z+b.z)/2>cut: Z.cyl(c+a,c+b,.04,'steel_dark',5,caps=False)
    for f in bm.faces: # снег на верхних гранях
        q=f.calc_center_median()
        if q.z>R*.72: Z.face([c+v.co*1.012+Vector((0,0,.03)) for v in f.verts],'snow',smooth=True)
    bm.free(); Z.cyl(c-Vector((0,0,R*.95)),c-Vector((0,0,R*.38)),R*.93,'steel_grey',28); Z.cyl(c-Vector((0,0,R*.45)),c-Vector((0,0,R*.38)),R*.99,'steel_dark',28)
def dish(Z,c,az,el,R=1.1):
    c=Vector(c); M=Matrix.Translation(c)@Matrix.Rotation(math.radians(az),4,'Z')@Matrix.Rotation(math.radians(el),4,'X'); n=20; rr=[0,.35,.7,1]
    P=lambda i,k:M@Vector((math.cos(i*2*math.pi/n)*R*rr[k],-.32*R*rr[k]**2,math.sin(i*2*math.pi/n)*R*rr[k]))
    for i in range(n):
        for k in range(3):
            q=[P(i,k),P(i+1,k),P(i+1,k+1),P(i,k+1)] if k else [P(0,0),P(i+1,1),P(i,1)]; Z.face(q,'plaster_white',smooth=True); Z.face(q[::-1],'steel_grey',smooth=True)
    f=M@Vector((0,-R*.9,0)); [Z.cyl(P(i,3),f,.018,'steel_dark',5) for i in (0,7,13)]; Z.cyl(f,M@Vector((0,-R*.72,0)),.07,'steel_dark',10); Z.cyl(c+Vector((0,0,-1.3)),c,.08,'steel_dark',10); Z.box(c.x-.35,c.y-.35,c.z-1.45,c.x+.35,c.y+.35,c.z-1.25,'steel_dark',.02)
def lake(Z):
    """лёд озера с трещинами и полыньёй: из неё герой выбирается наверх"""
    r=random.Random(77); lx,ly=OX+LAKE[0],OY+LAKE[1]; n=56; edge=lambda a:LAKE[2]*(1+.13*math.sin(2*a+.6)+.07*math.sin(5*a+2))+1.6; hole=lambda a:HOLE*(1+.16*noise.noise(Vector((math.cos(a)*1.6,math.sin(a)*1.6,3)))+.10*noise.noise(Vector((math.cos(a)*5,math.sin(a)*5,8)))); i0=len(Z.b.f); R=[0,.045,.11,.2,.32,.46,.62,.8,1]
    P=lambda i,k:(lambda a,q:Vector((lx+math.cos(a)*q,ly+math.sin(a)*q,ICE+.02*noise.noise(Vector((math.cos(a)*q*.3,math.sin(a)*q*.3,5)))-(.05 if k==0 else 0))))(i*2*math.pi/n,hole(i*2*math.pi/n)+(edge(i*2*math.pi/n)-hole(i*2*math.pi/n))*R[k])
    for i in range(n):
        for k in range(8): Z.face([P(i,k),P(i,k+1),P(i+1,k+1),P(i+1,k)],'ice_lake',smooth=True)
    Z.solid_from(i0,'snow')
    for i in range(n): a,b=P(i,0),P(i+1,0); Z.face([a,b,b-Vector((0,0,.75))*1.0,a-Vector((0,0,.75))],'ice_edge',smooth=True)
    for i in range(20): # вода
        a,b=i*2*math.pi/20,(i+1)*2*math.pi/20; Z.face([Vector((lx,ly,ICE-.42)),Vector((lx+math.cos(a)*HOLE*1.35,ly+math.sin(a)*HOLE*1.35,ICE-.42)),Vector((lx+math.cos(b)*HOLE*1.35,ly+math.sin(b)*HOLE*1.35,ICE-.42))],'water_black')
    for i in range(17): # вздыбленные льдины вокруг: удар шёл снизу
        a=i*2*math.pi/17+r.uniform(-.12,.12); 
        if abs((a-2.05+math.pi)%(2*math.pi)-math.pi)<.38: continue # проход к берегу
        q=hole(a)+r.uniform(.25,1.5); M=T(lx+math.cos(a)*q,ly+math.sin(a)*q,ICE+r.uniform(-.02,.16),math.degrees(a)+r.uniform(-25,25)); M=M@Matrix.Rotation(math.radians(r.uniform(-34,-8)),4,'Y')@Matrix.Rotation(math.radians(r.uniform(-12,12)),4,'X'); m=r.randint(5,7); w=r.uniform(.45,1.15); t=r.uniform(.16,.30); p=[(math.cos(j*2*math.pi/m+.3)*w*r.uniform(.7,1.15),math.sin(j*2*math.pi/m+.3)*w*r.uniform(.6,1.1)) for j in range(m)]; T_=[M@Vector((x,y,t)) for x,y in p]; B_=[M@Vector((x*.94,y*.94,0)) for x,y in p]
        j0=len(Z.b.f); Z.face(T_,'ice_lake'); [Z.face([B_[j],B_[(j+1)%m],T_[(j+1)%m],T_[j]],'ice_edge') for j in range(m)]; Z.solid_from(j0,'snow',nav=False)
    for k in range(9): # трещины от края проруби
        a=k*2*math.pi/9+r.uniform(-.25,.25); q=hole(a); L=r.uniform(3.5,8.5); s_=.35; x,y=lx+math.cos(a)*q,ly+math.sin(a)*q; Z.decals.append(('ice_crack',[Vector((x-math.sin(a)*-.9,y+math.cos(a)*-.9,ICE+.045)),Vector((x+math.cos(a)*L-math.sin(a)*-.9,y+math.sin(a)*L+math.cos(a)*-.9,ICE+.045)),Vector((x+math.cos(a)*L-math.sin(a)*.9,y+math.sin(a)*L+math.cos(a)*.9,ICE+.045)),Vector((x-math.sin(a)*.9,y+math.cos(a)*.9,ICE+.045))]))
    Z.light(lx,ly,ICE-.25,(.25,.75,1),130,1.6,1.6,(180,0,0),rng=9)
def flood(Z,x,y,a):
    """полевой прожектор на треноге: две фары, a — куда светит (градусы, 0 = +x)"""
    z=H(x,y); M=T(OX+x,OY+y,z,a-90); top=M@Vector((0,0,3.0))
    for k in range(3): q=k*2*math.pi/3+.5; Z.cyl(M@Vector((math.cos(q)*.85,math.sin(q)*.85,-.08)),M@Vector((0,0,1.25)),.026,'steel_yellow',8); Z.cyl(M@Vector((math.cos(q)*.44,math.sin(q)*.44,.58)),M@Vector((0,0,.62)),.014,'steel_dark',6)
    Z.cyl(M@Vector((0,0,.5)),top,.032,'steel_grey',10); Z.cyl(M@Vector((-.62,0,3.0)),M@Vector((.62,0,3.0)),.026,'steel_dark',8)
    for u in (-.36,.36):
        N=M@Matrix.Translation((u,.05,3.1))@Matrix.Rotation(math.radians(-24),4,'X'); Z.box(-.26,-.10,-.19,.26,.10,.19,'steel_yellow',.03,M=N); Z.box(-.21,.101,-.145,.21,.112,.145,'em_cold',M=N); [Z.box(-.22+i*.088,-.16,-.15,-.20+i*.088,-.10,.15,'steel_dark',M=N) for i in range(6)]; Z.box(-.29,.10,-.22,.29,.13,-.19,'steel_dark',M=N); Z.box(-.29,.10,.19,.29,.16,.22,'steel_dark',M=N)
    Z.box(-.30,-.22,.0,.30,.22,.34,'steel_dark',.03,M=T(OX+x,OY+y,z,a-60)); Z.rock((OX+x,OY+y,z-.06),(.75,.75,.16),'snow',None,None,int(x*7),14,6,.25)
def camp(Z,r):
    """лагерь «Полюса»: палатка, укрытия, прожекторы, генератор; глушилка и маяк — отдельные предметы игры"""
    P=lambda n,x,y,rot=0,dz=-.05,**k:Z.prop(n,OX+x,OY+y,H(x,y)+dz,rot,**k); have=lambda n:os.path.exists(f'{ROOT}/work/models/{n}/{n}.gltf')
    if have('tent'): P('tent',-7.6,-8.6,205,-.08)
    P('portable_generator',-3.2,-10.6,24); P('portable_generator',7.6,1.3,-70); P('metal_jerrycan',-2.4,-10.1,40); P('metal_jerrycan',-2.2,-10.6,95); P('barrel_03',8.7,1.6,10); P('barrel_03',9.3,1.1,60)
    for (x,y,q) in ((1.8,-8.8,8),(4.4,-8.3,18),(-10.8,-13.2,-24),(-1.0,-14.6,4),(6.8,-13.6,-12),(-4.4,-4.2,82),(10.6,-3.4,70),(12.2,-13.4,-40)): P('concrete_road_barrier_02',x,y,q,-.02)
    for (x,y,q,z) in ((-10.4,-6.2,14,0),(-10.5,-6.1,-6,.62),(-9.2,-5.4,40,0),(2.6,-3.3,-12,0),(3.7,-3.0,20,0),(2.9,-3.2,4,.62),(11.6,-7.4,33,0),(-3.0,-6.9,12,0)): P('wooden_military_crate',x,y,q,.12+z)
    for (x,y,q) in ((-11.8,-10.2,60),(5.8,-5.6,-30),(-.6,-10.9,0)): P('ammo_box',x,y,q,.0)
    for (x,y,q,tx,ty) in ((-12.4,-2.6,0,-2,-9),(13.4,-9.8,0,3,-6),(-2.2,-16.8,0,1,-7)):
        a=math.degrees(math.atan2(ty-y,tx-x)); 
        flood(Z,x,y,a)
        p=Vector((OX+x,OY+y,H(x,y)+3.1)); e=Vector((OX+tx,OY+ty,0)); D=(e-p).normalized(); Z.light(p.x+D.x*.3,p.y+D.y*.3,p.z,(.86,.94,1),1500,.4,.3,(-math.degrees(math.acos(-D.z)),0,math.degrees(math.atan2(D.x,-D.y))),kind='spot',angle=78,rng=20)
    # двор у мачты: укрытия на время обороны маяка и свет
    for (x,y,q) in ((12.4,10.4,24),(18.9,11.6,-38),(18.6,17.4,14),(12.2,17.0,72),(15.9,19.6,-6),(21.6,14.4,84)): P('concrete_road_barrier_02',x,y,q,-.02)
    for (x,y,q,z) in ((20.4,10.2,24,0),(20.6,10.1,-8,.62),(11.5,13.6,80,0),(19.6,18.9,40,0)): P('wooden_military_crate',x,y,q,.12+z)
    P('portable_generator',17.8,9.4,30); P('metal_jerrycan',18.5,9.2,10); P('propane_tank',11.3,15.4,0); P('propane_tank',11.7,15.8,60); P('ammo_box',14.2,10.9,15,.0); P('old_military_compressor',22.6,17.6,-50)
    for (x,y,tx,ty) in ((21.9,11.6,15.5,14.0),(12.0,19.4,16.4,13.0)):
        flood(Z,x,y,math.degrees(math.atan2(ty-y,tx-x))); p=Vector((OX+x,OY+y,H(x,y)+3.1)); e=Vector((OX+tx,OY+ty,0)); D=(e-p).normalized(); Z.light(p.x+D.x*.3,p.y+D.y*.3,p.z,(.86,.94,1),1100,.4,.3,(-math.degrees(math.acos(-D.z)),0,math.degrees(math.atan2(D.x,-D.y))),kind='spot',angle=78,rng=18)
    # вертолётная площадка: вешки с красными огнями и буква H, насыпанная золой
    px,py,pr=PAD
    for i in range(8): a=i*math.pi/4+.39; x,y=px+math.cos(a)*(pr-.5),py+math.sin(a)*(pr-.5); z=H(x,y); Z.cyl((OX+x,OY+y,z-.3),(OX+x,OY+y,z+.55),.03,'steel_red',7); Z.cyl((OX+x,OY+y,z+.55),(OX+x,OY+y,z+.68),.055,'em_red',10); Z.light(OX+x,OY+y,z+.8,RED,16,.12,.12,(180,0,0),rng=5,dyn=False)
    n=12; g=lambda i,j:(px-4.6+9.2*i/n,py-4.6+9.2*j/n)
    for i in range(n):
        for j in range(n): Z.decal_uv.append(('heli_h',[Vector((OX+a,OY+b,H(a,b)+.03)) for a,b in (g(i,j),g(i+1,j),g(i+1,j+1),g(i,j+1))],[(i/n,j/n),((i+1)/n,j/n),((i+1)/n,(j+1)/n),(i/n,(j+1)/n)]))
    # колючая линия дороги: шлагбаум и бочки с огнём
    for (x,y) in ((-6.4,-19.4),(-.9,-19.0)): P('barrel_03',x,y,r.random()*90)
    # ракетницы-фальшфейеры у дороги светят красным
    for (x,y) in ((-9.8,-30.5),(-4.6,-22.0),(9.6,-36.0),(6.2,-31.5)): z=H(x,y); Z.cyl((OX+x-.12,OY+y,z+.05),(OX+x+.12,OY+y+.05,z+.09),.022,'em_red',8); Z.light(OX+x,OY+y,z+.35,(1,.16,.07),120,.2,.2,(180,0,0),rng=8); Z.ent('flare',OX+x+.12,OY+y+.05,z+.09)
def solids(Z):
    """коллизии зданий, баков и столбов: в меню и вступлении они не нужны"""
    for b in B[3:]: Z.col(-b[2]/2-.08,-b[3]/2-.08,-2,b[2]/2+.08,b[3]/2+.08,b[4]+.2,'metal',T(OX+b[0],OY+b[1],0,b[6]))
    for (x,y,rot) in ((-8.6,-7.4,0),(7.0,-3.4,0),(-24,-6,0),(23.5,-7.5,0),(-10.2,-31,0)): Z.col(-.22,-.22,-.6,.22,.22,5.4,'metal',T(OX+x,OY+y,H(x,y),rot))
    for (x,y) in ((-22,-14),(-24.4,-13.2)): Z.col(-2.45,-.95,-1,2.45,.95,2.35,'metal',T(OX+x,OY+y,H(x,y),70))
    Z.col(-1.5,-1.5,-1,1.5,1.5,14,'metal',T(OX+MAST[0],OY+MAST[1],0,0)); [Z.col(a,-.62,-1,b,0,3.6,'metal',T(OX,OY+3.5,0,0)) for a,b in ((-2.5,-2.0),(2.0,2.5))]; Z.col(-2.5,-.62,3.1,2.5,0,3.6,'metal',T(OX,OY+3.5,0,0)); Z.col(3.35,-.95,-1,5.05,0,.38,'metal',T(OX,OY+3.5,0,0))
def surf_ents(Z):
    """предметы, метки и отряды раунда «Поверхность»; координаты местные"""
    E=lambda t,x,y,z=.05,rot=0,**k:Z.ent(t,OX+x,OY+y,max(H(x,y),ICE if math.hypot(x-LAKE[0],y-LAKE[1])<LAKE[2] else -9)+z,rot,**k); mk=lambda i,x,y,z=.05:E('mark',x,y,z,id=i)
    lx,ly=LAKE[:2]; mk('startx',lx-1.9,ly+3.6); mk('hole',lx,ly); mk('jam',-.8,-7.4,0); mk('tent',-7.6,-8.6); mk('pad',PAD[0],PAD[1],0); mk('mast',MAST[0],MAST[1]); mk('yard',1,-7); mk('obs',-5.2,-24.5); mk('beacon',MAST[0]-.6,MAST[1]-2.35,0)
    for i,(x,y) in enumerate(((-29,-74),(-22,-60),(-15,-44),(-8.5,-31),(-4.2,-20.5),(-1.6,-13.2),(6.4,-10.6),(14.5,-14.5),(13,-20.5),(3.5,-17.6),(-7.5,-16.2),(-13.5,-19))): mk('cat%d'%i,x,y)
    S=lambda tr,L:[E('spawn',x,y,.08,q,kind=k,trig=tr) for (k,x,y,q) in L]
    S('s_hole',[('mite',lx-1.0,ly-1.2,0),('mite',lx+1.2,ly-.6,0),('mite',lx+.4,ly+1.5,0),('hound',lx+2.4,ly-2.2,0),('mite',lx-1.6,ly+.6,0)])
    # укрытия: дома, баки, контейнеры, камни. Враг выходит оттуда, откуда его сейчас не видно
    def bl(k,u,v): b=B[k]; a=math.radians(b[6]); return (b[0]+u*math.cos(a)-v*math.sin(a),b[1]+u*math.sin(a)+v*math.cos(a))
    D=dict(gar=(2.7,10.7),gar2=(-3.2,9.6),bar=bl(1,-1.9,1.75),barw=bl(1,-6.2,.5),shed=bl(2,6.3,-1.2),sheds=bl(2,1.5,-5.6),alley=(-12.6,14.2),b3=(2.6,27.4),b3w=(-7.2,22.0),b3e=(8.6,26.4),tank=(-27.0,-12.4),cr=(-16.6,-2.9),cb=(27.3,-5.4),r1=(13.8,-24.0),r2=(-22.4,-32.0),r3=(35.8,13.6),r4=(33.2,-8.8),r5=(29.6,-19.4),r6=(-33.4,-20.4),r7=(-37.6,2.0),tent=(-11.0,-9.9))
    F=dict(f_gar=(-4,16.5,5.5),f_b3=(2,30,7),f_shed=(28.5,3,5.5),f_bar=(-20,9,5),f_w=(-34,-14,6),f_e=(36,-16,6),f_n=(16,33,7))
    for i,(x,y) in D.items(): Z.den(i,OX+x,OY+y,(FL1 if i=='bar' else .05 if i[:3]=='gar' else H(x,y))+.06)
    for i,(x,y,z) in F.items(): Z.den(i,OX+x,OY+y,H(x,y)+z,via='air')
    def sp(tr,L):
        for (k,ds) in L: d=ds.split(); q=D.get(d[0]) or F[d[0]]; Z.ent('spawn',OX+q[0],OY+q[1],H(q[0],q[1])+(q[2] if len(q)>2 else .06),0,kind=k,trig=tr,dens=d)
    sp('s_road',[('hound','r2 r6 tank'),('hound','r6 tank r2'),('hound','r1 r5'),('soldier','tank tent r6'),('soldier','r1 r5 tank'),('soldier','cr tank barw')])
    sp('s_camp',[('soldier','gar gar2 cr'),('soldier','bar cr barw'),('soldier','gar2 shed cb'),('soldier','cr tank tent'),('soldier','cb sheds r4'),('drone','f_gar f_shed f_bar')])
    sp('s_jam',[('soldier','r1 r5 r2'),('soldier','tank r6 r2'),('drone','f_w f_bar'),('drone','f_e f_shed')])
    sp('s_mast',[('carrier','b3e b3 b3w'),('carrier','r3 shed b3'),('mite','b3 b3e'),('mite','shed r3'),('mite','b3e b3 b3w')])
    sp('h0',[('hound','r3 shed cb'),('hound','b3e b3 r3'),('mite','b3 b3e'),('mite','b3e b3'),('mite','b3w b3 alley')])
    sp('h1',[('soldier','cb r4 sheds'),('soldier','gar gar2 cb'),('soldier','r4 cb r5'),('drone','f_gar f_b3 f_n')])
    sp('h2',[('spitter','r3 b3e b3'),('hound','b3w b3 alley'),('hound','shed r3 cb')])
    sp('h3',[('drone','f_b3 f_gar f_n'),('drone','f_shed f_e f_n'),('soldier','cb gar r4'),('soldier','gar2 r4 sheds')])
    sp('s_cat',[('soldier','r1 r2 tank'),('soldier','r2 r1 r5')])
    for (x,y,q,k) in ((-13.6,-22.6,70,'guard'),(19.8,17.2,-30,'guard'),(17.6,-31.6,20,'sci')): Z.ent('corpse',OX+x,OY+y,H(x,y)+.03,q,kind=k)
    for (k,x,y,rs) in (('medkit',12.2,-33.6,0),('ammo_pistol',11.4,-32.8,0),('ammo_shotgun',12.8,-32.4,0),('cells',-6.0,-11.4,50),('medkit',-9.4,-9.6,45),('ammo_shotgun',-9.0,-11.0,40),('battery',-6.2,-6.2,60),('grenade',3.2,-4.3,60),('ammo_pistol',4.4,-4.2,50),('mine',-11.6,-11.4,70),('medkit',19.4,11.4,45),('cells',12.4,17.4,50),('ammo_shotgun',18.6,10.4,45),('battery',13.4,11.2,60),('grenade',20.2,13.0,60),('ammo_pistol',12.2,15.8,45),('medkit',11.4,-13.0,45),('cells',12.4,-11.6,45),('ammo_shotgun',-13.6,-14.0,45),('battery',-12.0,-15.4,55)): E('pickup',x,y,.12,0,kind=k,respawn=rs)
    for (k,i,u,v,z,rs) in (('medkit',1,1.9,-.9,FL1+.84,60),('ammo_shotgun',1,1.2,.2,FL1+.84,60),('mine',1,-3.4,1.6,FL1+.1,0),('grenade',1,-1.6,3.0-.2,FL1+.72,0),('battery',1,3.7,2.9,FL1+.6,0),('cells',2,.4,3.2,FL2+.72,45),('medkit',2,-3.4,2.7,TW2+.1,60),('ammo_shotgun',2,.2,2.6,TW2+.1,45),('grenade',2,2.6,2.9,TW2+.1,0),('mine',0,-3.6,-1.6,.15,0),('ammo_pistol',0,-.8,2.6,.15,50),('cells',0,3.0,2.6,.15,60)): q=bl(i,u,v); Z.ent('pickup',OX+q[0],OY+q[1],z,0,kind=k,respawn=rs)
    q=bl(1,-1.7,-2.2); Z.ent('corpse',OX+q[0],OY+q[1],FL1+.03,40,kind='sci')
    for (x,y) in ((6.9,.4),(-2.4,-9.4),(10.9,-8.0),(-9.2,-14.4),(-1.6,-19.8),(20.4,9.6)): E('barrel',x,y,.02)
    Z.ent('steam',OX+13.6,OY+5.2,3.6,dir=[.2,-.6,-.4]); 
def zs():
    global SURF,OX,B,CAT,ROAD; SURF=True; OX=800; B=[B[0],B[1],(21.2,2.6,10,8,6.5,'factory',-14),(1,21.5,12,8,9,'steel_grey',0)]; CAT=(26.0,-13.0,-118); ROAD=[(-.5,2),(-1,-10),(-2.5,-17),(-7,-28),(-15,-44),(-27,-70),(-40,-110)]
    for b,P in ((B[1],((0,-4.4),(5.4,-1.75))),(B[2],((-6.0,2.0),(-2.2,4.9)))): a=math.radians(b[6]); DOORW.extend((b[0]+u*math.cos(a)-v*math.sin(a),b[1]+u*math.sin(a)+v*math.cos(a)) for u,v in P)
    return zx('ZS')
def zx(name='ZX'):
    Z=Zone(name); r=Z.rng
    # ---- земля: частая сетка у станции, дальше реже
    s=[0]; st=.40
    while s[-1]<112: s.append(s[-1]+st); st*=1.0 if s[-1]<19 else (1.04 if SURF else 1.075)
    ax=[-a for a in s[:0:-1]]+s; n=len(ax); print('grid',n)
    ay=[a-6 for a in ax]; hh=[[H(x,y) for y in ay] for x in ax]
    CELL=[(i,j) for i in range(n-1) for j in range(n-1)]; cc=lambda c:((ax[c[0]]+ax[c[0]+1])/2,(ay[c[1]]+ay[c[1]+1])/2); solid=lambda c:SURF and abs(cc(c)[0])<56 and -80<cc(c)[1]<34; CELL.sort(key=lambda c:not solid(c)); i0=len(Z.b.f); done=not SURF
    for i,j in CELL:
        if not done and not solid((i,j)): Z.solid_from(i0,'snow'); done=True
        if 1:
            cx,cy=(ax[i]+ax[i+1])/2,(ay[j]+ay[j+1])/2; d=math.hypot(cx,cy+6)
            if d<114 and not (SURF and math.hypot(cx-LAKE[0],cy-LAKE[1])<LAKE[2]*.72) and not (dbox(cx,cy,B[0])<(-.3 if SURF else -1.2) or dbox(cx,cy,B[1])<(-.3 if SURF else -1.2) or dbox(cx,cy,B[2])<(-.3 if SURF else -1.2) or dbox(cx,cy,B[3])<-1.2): Z.face([Vector((OX+ax[a],OY+ay[b],hh[a][b])) for a,b in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))],'snow' if d<(56 if SURF else 44) else 'snowfar',smooth=True)
    # ---- следы: колея вездехода и цепочки шагов
    def strip(tex,P,w,L,off=.03):
        acc=0
        for a,b in zip(P[:-1],P[1:]):
            a,b=Vector(a),Vector(b); D=(b-a); m=max(1,round(D.length/L)); D=D/m; nn=Vector((D.y,-D.x)).normalized()*w/2
            for k in range(m):
                p,q=a+D*k,a+D*(k+1); Z.decals.append((tex,[Vector((OX+c.x,OY+c.y,H(c.x,c.y)+off)) for c in (p-nn,p+nn,q+nn,q-nn)]))
    curve=lambda P,n:[tuple(sum((Vector(P[i])*(math.comb(len(P)-1,i)*(1-t/n)**(len(P)-1-i)*(t/n)**i) for i in range(len(P))),Vector((0,0)))) for t in range(n+1)]
    a=math.radians(CAT[2]); fx,fy=math.sin(a),-math.cos(a); SURF and strip('track',curve([(-1.5,-12),(-3,-19),(-9,-30),(-16,-46),(-27,-70)],30),3.0,2.4); SURF or strip('track',curve([(CAT[0]-fx*2.6,CAT[1]-fy*2.6),(CAT[0]+fx*7,CAT[1]+fy*7),(-3,-17),(-9,-30),(-16,-46),(-27,-70)],34),3.0,2.4)
    strip('steps',curve([(.4,2.6),(.6,-2),(-.9,-7),(-1.6,-16)],10),1.0,1.9); SURF or strip('steps',curve([(CAT[0]-2.2,CAT[1]+.4),(6,-4),(4.4,1.6)],7),.9,1.7); strip('steps',curve([(-12.5,-3.2),(-9,-6),(-3,-6),(-.2,-1)],9),.9,1.7)
    # ---- главное здание с воротами
    M0=garage(Z,r) if SURF else bld(Z,B[0],r,[(-9,2.1,1.5,1.0,True),(-6.3,2.1,1.5,1.0,False),(-3.9,2.1,1.3,1.0,True),(6.6,2.1,1.5,1.0,True),(9.2,2.1,1.5,1.0,False)]); y0=OY+3.5
    Z.box(OX-2.5,y0-.62,0,OX-2.0,y0,3.55,'steel_yellow',.04); Z.box(OX+2.0,y0-.62,0,OX+2.5,y0,3.55,'steel_yellow',.04); Z.box(OX-2.5,y0-.62,3.1,OX+2.5,y0,3.55,'steel_yellow',.04); Z.box(OX-2.0,y0-.10,2.35 if SURF else 0,OX+2.0,y0-.02,3.1,'shutter',.0,col=SURF); SURF and Z.box(OX-2.0,y0-.14,2.28,OX+2.0,y0+.02,2.38,'hazard',.0)
    for k in (-1,1): Z.box(OX+k*2.25-.27,y0-.645,.1,OX+k*2.25+.27,y0-.615,1.5,'hazard',M=None)
    Z.box(OX-2.7,y0-.95,3.6,OX+2.7,y0,3.72,'steel_dark',.02); snowcap(Z,T(OX,y0-.48,0),5.4,.95,3.72,.24,5,.1); icicles(Z,T(OX,y0,0),(-2.65,-.94,3.61),(2.65,-.94,3.61),26,r)
    for k in (-1.25,1.25): Z.box(OX+k-.3,y0-.72,3.42,OX+k+.3,y0-.62,3.56,'em_warm',.0); 
    Z.light(OX,y0-1.0,3.35,WARM,150,3.4,.25,(-14,0,0),rng=9); Z.decal('sign_main',(OX,y0-.02,4.32),(0,-1,0),7,1.0,off=.13)
    for u in (-2.2,2.2): Z.tube([(OX+u,y0,5.0),(OX+u,y0-.5,5.22),(OX+u,y0-.95,5.12)],.022,'steel_dark',7); Z.cyl((OX+u,y0-.95,5.14),(OX+u,y0-.88,5.0),.05,'steel_dark',12,r1=.17); Z.cyl((OX+u,y0-.885,5.012),(OX+u,y0-.88,5.0),.14,'em_warm',12); Z.light(OX+u,y0-.86,4.96,WARM,60,.3,.2,(38,0,0),rng=4)
    Z.box(OX+3.65,y0-.10,.42,OX+4.75,y0-.0,2.55,'steel_blue',.02); Z.box(OX+3.55,y0-.14,.42,OX+3.65,y0,2.65,'steel_dark',.01); Z.box(OX+4.75,y0-.14,.42,OX+4.85,y0,2.65,'steel_dark',.01); Z.box(OX+3.55,y0-.14,2.55,OX+4.85,y0,2.65,'steel_dark',.01); Z.box(OX+4.55,y0-.16,1.35,OX+4.60,y0-.1,1.55,'chrome',.005)
    Z.box(OX+4.0,y0-.115,1.75,OX+4.4,y0-.1,2.2,'em_win'); Z.box(OX+3.95,y0-.18,2.78,OX+4.45,y0,2.88,'steel_dark',.02); Z.box(OX+4.05,y0-.16,2.74,OX+4.35,y0-.04,2.78,'em_warm'); Z.light(OX+4.2,y0-.4,2.65,WARM,38,.3,.2,(-15,0,0),rng=5)
    for k in range(2): Z.box(OX+3.4,y0-.95+k*.35,-.2,OX+5.0,y0-.05,.18+k*.2,'grate',.01)
    Z.tube([(OX+3.35,y0-.95,0),(OX+3.35,y0-.95,1.15),(OX+3.35,y0-.1,1.5)],.025,'steel_yellow',8); Z.tube([(OX+5.05,y0-.95,0),(OX+5.05,y0-.95,1.15),(OX+5.05,y0-.1,1.5)],.025,'steel_yellow',8)
    Z.pipe([(OX-10.9,y0-.16,4.6),(OX-3.8,y0-.16,4.6),(OX-3.8,y0-.16,4.72)],.06,'steel_grey',10,3); Z.pipe([(OX+10.6,y0-.2,.2),(OX+10.6,y0-.2,4.75)],.09,'steel_grey',12,1.6); Z.pipe([(OX-10.6,y0-.2,.2),(OX-10.6,y0-.2,4.75)],.09,'steel_grey',12,1.6)
    for (u,z) in ((-7.7,3.6),(5.4,3.7)): Z.box(OX+u-.45,y0-.16,z,OX+u+.45,y0,z+.55,'steel_dark',.02); [Z.box(OX+u-.38,y0-.2,z+.06+k*.09,OX+u+.38,y0-.15,z+.09+k*.09,'steel_grey') for k in range(5)]
    # крыша: вентиляция, трубы, купол, антенны, ограждение
    for (u,v,w_,d_,h_) in ((-1.2,7.2,2.2,1.5,1.0),(3.0,9.0,1.6,1.6,1.2)):
        Z.box(OX+u-w_/2,OY+v-d_/2,5.1,OX+u+w_/2,OY+v+d_/2,5.4+h_,'steel_grey',.04); [Z.box(OX+u-w_/2+.1,OY+v-d_/2-.03,5.75+k*.13,OX+u+w_/2-.1,OY+v-d_/2,5.8+k*.13,'steel_dark') for k in range(int((h_-.45)/.13))]; snowcap(Z,T(OX+u,OY+v,0),w_,d_,5.4+h_,.26,int(u*5),.1)
    for (u,v,h_) in ((7.4,9.4,2.6),(8.3,9.6,1.9)): Z.cyl((OX+u,OY+v,5),(OX+u,OY+v,5+h_),.24,'steel_plain',16); Z.cyl((OX+u,OY+v,5+h_+.12),(OX+u,OY+v,5+h_+.42),.42,'steel_dark',16,r1=.05); Z.cyl((OX+u,OY+v,5+h_-.35),(OX+u,OY+v,5+h_-.25),.29,'steel_red',16)
    radome(Z,(OX-6.6,OY+8.2,8.0),2.75); dish(Z,(OX+5.4,OY+5.6,6.6),-24,-38,1.05); dish(Z,(OX+1.2,OY+5.0,6.2),20,-32,.62)
    Z.railing([(OX-10.8,OY+3.7),(OX-3.4,OY+3.7)],5.06,mat='steel_yellow',col=False)
    # ---- красный жилой блок
    M1=barrack(Z,r) if SURF else bld(Z,B[1],r,[(-2.6,1.5,1.4,1.0,True),(2.9,1.5,1.4,1.0,True)],t=.5); v=-3.5
    SURF or Z.box(-.55,v-.08,.42,.55,v,2.5,'steel_green',.02,M=M1); Z.box(-.65,v-.12,2.5,.65,v,2.6,'steel_dark',.01,M=M1); Z.box(-.9,v-1.1,2.75,.9,v,2.83,'steel_dark',.02,M=M1); snowcap(Z,M1@Matrix.Translation((0,v-.55,0)),1.8,1.1,2.83,.26,9,.08); icicles(Z,M1,(-.88,v-1.08,2.76),(.88,v-1.08,2.76),12,r); Z.box(-.75,v-.9,-.3,.75,v,.3,'grate',.02,M=M1)
    Z.box(-.14,v-.2,2.62,.14,v-.02,2.73,'em_warm',M=M1); p=M1@Vector((0,v-.5,2.6)); Z.light(p.x,p.y,p.z,WARM,42,.3,.3,(-15,0,18),rng=5); [Z.cyl(M1@Vector((u,1.2,4)),M1@Vector((u,1.2,5.5)),.13,'steel_dark',12) for u in (2.2,)]; Z.cyl(M1@Vector((2.2,1.2,5.55)),M1@Vector((2.2,1.2,5.8)),.24,'steel_dark',12,r1=.03)
    # ---- зелёный цех справа
    M2=diesel(Z,r) if SURF else bld(Z,B[2],r,[(-3.4,3.2,1.5,1.05,False),(-1.1,3.2,1.5,1.05,True),(1.2,3.2,1.5,1.05,True),(3.5,3.2,1.5,1.05,True)]); v=-4
    for k in range(3): Z.box(-4.2+k*2.7,v-.05,.42,-2.0+k*2.7,v,2.4,'steel_green',.02,M=M2); 
    Z.pipe([M2@Vector((-4.6,v-.25,.3)),M2@Vector((-4.6,v-.25,6.2)),M2@Vector((-4.6,1,6.95))],.16,'insul',14,1.5)
    bld(Z,B[3],r,[(-3.6,6.4,1.4,1.0,True),(.6,6.4,1.4,1.0,False)],ice=False)
    # ---- теплотрасса между корпусами
    for (o,zz) in ((0,3.9),(.42,3.9)): Z.pipe([(OX+10.9,OY+6+o,zz),(OX+(17.2 if SURF else 13.6),OY+(5.0 if SURF else 5.6)+o,zz)],.17,'insul',14,1.6)
    Z.rock((OX+(14 if SURF else 12.2),OY+(5.75 if SURF else 6.0),4.12),((2.6 if SURF else 1.2),.3,.14),'snow',None,None,3,14,6,.2)
    # ---- мачта с растяжками
    bx,by=(OX+MAST[0],OY+MAST[1]) if SURF else (OX+11.5,OY+13)
    for lv in range(11):
        f=lambda k:1.5*(1-k/12.5); w0,w1=f(lv),f(lv+1); za,zb=-.5+lv*2.6,-.5+(lv+1)*2.6; C=lambda w,z:[Vector((bx+a*w,by+b*w,z)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]
        for k in range(4): Z.cyl(C(w0,za)[k],C(w1,zb)[k],.07,'steel_red' if lv%4<2 else 'plaster_white',6,caps=False); Z.cyl(C(w0,za)[k],C(w1,zb)[(k+1)%4],.035,'steel_dark',5,caps=False); Z.cyl(C(w1,zb)[k],C(w1,zb)[(k+1)%4],.035,'steel_dark',5,caps=False); Z.cyl(C(w0,za)[(k+1)%4],C(w1,zb)[k],.035,'steel_dark',5,caps=False)
    Z.cyl((bx,by,28),(bx,by,34),.06,'steel_red',6); Z.cyl((bx,by,34),(bx,by,34.28),.17,'em_red',12); Z.light(bx,by,34.1,RED,160,.4,.4,rng=20); Z.cyl((bx-1.0,by-1.0,13.9),(bx-1.0,by-1.0,14.12),.12,'em_red',10); Z.light(bx-1.2,by-1.2,14,RED,70,.3,.3,rng=12)
    dish(Z,(bx-.9,by-1.1,18.5),10,-4,.75); dish(Z,(bx+.8,by-1.1,21),-35,-4,.6)
    for (gx,gy) in ((-13,-1),(12,-9),(6,14)): Z.cable((bx,by,27),(bx+gx,by+gy,.2),.5,.018,'cable',8)
    # ---- освещение, столбики, контейнеры, баки
    lamp(Z,-8.6,-7.4,165); lamp(Z,7.0,-3.4,10,w=210); lamp(Z,-24,-6,200,w=190); lamp(Z,23.5,-7.5,150,w=190); lamp(Z,-10.2,-31,62,w=230)
    container(Z,OX-15.5,OY-5.2,0,25,'container_r'); snowcap(Z,T(OX-15.5,OY-5.2,0,25),6,2.44,2.55,.3,3,.1); cb=(25.6,-6.8,-52) if SURF else (20.5,-4.6,-30); container(Z,OX+cb[0],OY+cb[1],0,cb[2],'container_b'); snowcap(Z,T(OX+cb[0],OY+cb[1],0,cb[2]),6,2.44,2.55,.3,4,.1)
    for k,(x,y) in enumerate(((-22,-14),(-24.4,-13.2))): M=T(OX+x,OY+y,H(x,y),70); Z.cyl(M@Vector((-2.4,0,1.35)),M@Vector((2.4,0,1.35)),.95,'steel_yellow' if k else 'steel_grey',26); [Z.box(u-.12,-.85,-.8,u+.12,.85,.7,'conc_dirty',.02,M=M) for u in (-1.5,1.5)]; tanksnow(Z,M,k); [Z.cyl(M@Vector((u,0,1.35)),M@Vector((u+.05,0,1.35)),.98,'steel_dark',26) for u in (-1.5,0,1.5)]
    for (x,y) in ((5.6,-.2),(6.3,.3),(5.9,.9),(-6.6,1.9)): Z.prop('barrel_03',OX+x,OY+y,H(x,y)-.05,r.random()*90); Z.rock((OX+x,OY+y,H(x,y)+.86),(.31,.31,.10),'snow',None,None,int(x*9),14,6,.18)
    for (x,y,q) in ((-7.6,1.4,12),(-8.9,1.7,-8)): Z.prop('wooden_military_crate',OX+x,OY+y,H(x,y)+.18,q)
    Z.prop('wooden_military_crate',OX-8.2,OY+1.6,H(-8.2,1.6)+.64,6); Z.prop('exterior_aircon_unit',OX+8.0,y0-.02,1.35,0); Z.prop('utility_box_02',OX-5.2,y0-.44,.62,0); Z.prop('concrete_road_barrier_02',OX-8.6,OY-12.2,.22,14); Z.prop('concrete_road_barrier_02',OX+3.6,OY-12.9,.22,-6)
    for i in range(14): # вехи вдоль дороги
        k=i//2; a_,b_=Vector(ROAD[2+k//3]),Vector(ROAD[3+k//3]); q=a_.lerp(b_,(k%3)/3+.1); nn=Vector(((b_-a_).y,-(b_-a_).x)).normalized()*(3.9 if i%2 else -3.9); x,y=q.x+nn.x,q.y+nn.y; z=H(x,y)
        if seg((x,y),(-12,-24.5),(-.6,-6.6))<2.4: continue
        Z.cyl((OX+x,OY+y,z-.5),(OX+x,OY+y,z+1.7),.035,'steel_red',7); Z.box(OX+x-.05,OY+y-.05,z+1.5,OX+x+.05,OY+y+.05,z+1.72,'em_red' if i%4<2 else 'plaster_white',.01)
    for i,(x,y,s_) in enumerate(((-30,-20,2.2),(26,-18,2.6),(31,-10,1.7),(-34,4,3),(33,12,3.4),(15,-27,2.0),(17.4,-26,1.2),(-20,-34,1.8),(38,-32,3.2),(-44,-30,3.6))): Z.rock((OX+x,OY+y,H(x,y)-.1),(s_*1.2,s_,s_*.75),'rock',None,None,i,26,16)
    if SURF: lake(Z); camp(Z,r); solids(Z); surf_ents(Z)
    if os.path.exists(ROOT+'/work/models/snowcat/snowcat.gltf'):
        x,y,q=CAT; Z.prop('snowcat',OX+x,OY+y,.0,q); M=T(OX+x,OY+y,0,q)
        for k in (() if SURF else (-1,1)): p=M@Vector((k*LAMP[0],LAMP[1],LAMP[2])); e=M@Vector((k*LAMP[0]*1.3,LAMP[1]-5.5,0)); D=(e-p).normalized(); rx=math.degrees(math.acos(-D.z)); rz=math.degrees(math.atan2(D.x,-D.y)); Z.light(p.x+D.x*.12,p.y+D.y*.12,p.z,(1,.90,.74),2600,.1,.1,(-rx,0,rz),kind='spot',angle=46,rng=18); Z.cyl(p,p+D*.05,.13,'em_warm',14)
    if SURF: # полдень полярной ночи: багровая полоса на юге, синий свет сверху
        for (dx,dy,dz,c,w,sx,sy) in ((-.28,-.93,.16,(1,.40,.30),150000,46,9),(.35,.2,.9,(.32,.52,1),62000,40,40)):
            m=Vector((dx,dy,dz)).normalized()*150; Z.light(OX+m.x,OY+m.y,m.z,c,w,sx,sy,(math.degrees(math.acos(m.z/150)),0,math.degrees(math.atan2(m.x,-m.y))),rng=200,dyn=False)
        Z.light(OX-30,OY+80,60,(.20,.85,.62),9000,60,20,(-50,0,0),rng=200,dyn=False); return Z
    # ---- луна сбоку и сияние сзади
    m=Vector((.84,-.22,.44)).normalized()*170; Z.light(OX+m.x,OY+m.y,m.z,(.50,.68,1),150000,5,5,(math.degrees(math.acos(m.z/170)),0,math.degrees(math.atan2(m.x,-m.y))),rng=200,dyn=False)
    Z.light(OX-30,OY+80,60,(.16,.95,.55),13000,60,20,(-50,0,0),rng=200,dyn=False)
    return Z
LAMP=(.96,-2.70,1.55)
