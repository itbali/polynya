import math
from mathutils import Vector,Matrix
def T(x,y,z,rot=0): return Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(rot),4,'Z')
def locker(Z,x,y,z,rot=0,open_=False,mat='steel_green',h=1.85):
    M=T(x,y,z,rot); Z.box(-.2,-.24,.08,.2,.24,h,mat,.01,col=True,M=M,skip='s' if open_ else ''); Z.box(-.18,-.22,0,.18,.22,.08,'black',M=M)
    if open_:
        Z.box(-.18,-.2,.1,.18,.22,h-.02,'black',M=M,skip='s')
        D=M@Matrix.Translation((-.2,-.24,0))@Matrix.Rotation(math.radians(-105),4,'Z'); Z.box(0,-.02,.1,.39,0,h-.02,mat,.006,M=D)
    else:
        Z.box(-.185,-.262,.1,.185,-.24,h-.02,mat,.008,M=M)
        for k in range(5): Z.box(-.09,-.268,h-.2-k*.045,.09,-.26,h-.18-k*.045,'black',M=M)
        Z.box(.11,-.29,h*.5,.14,-.262,h*.5+.14,'chrome',.005,M=M); Z.box(-.05,-.266,h-.42,.05,-.262,h-.36,'plaster_white',M=M)
def bench(Z,x,y,z,rot=0,L=1.6):
    M=T(x,y,z,rot)
    for k in (-1,0,1): Z.box(-L/2,k*.12-.05,.42,L/2,k*.12+.05,.46,'lino',.008,M=M)
    for k in (-1,1): Z.box(k*(L/2-.2)-.03,-.17,0,k*(L/2-.2)+.03,.17,.42,'steel_grey',.006,M=M)
    Z.col(-L/2,-.18,0,L/2,.18,.46,'metal',M)
def lab_bench(Z,x,y,z,rot=0,L=2.4,d=.8,shelf=True):
    M=T(x,y,z,rot); Z.box(-L/2,-d/2,.86,L/2,d/2,.91,'black',.012,M=M); Z.box(-L/2+.02,-d/2+.05,.08,L/2-.02,d/2-.03,.86,'steel_grey',.01,M=M); Z.box(-L/2+.06,-d/2+.1,0,L/2-.06,d/2-.06,.08,'black',M=M)
    n=max(2,round(L/.6)); w=(L-.08)/n
    for i in range(n):
        a=-L/2+.04+i*w; 
        if i%3==1:
            for k in range(3): Z.box(a+.01,-d/2+.025,.12+k*.245,a+w-.01,-d/2+.05,.12+k*.245+.235,'plaster_white',.006,M=M); Z.box(a+w/2-.07,-d/2,.22+k*.245,a+w/2+.07,-d/2+.025,.235+k*.245,'chrome',.004,M=M)
        else: Z.box(a+.01,-d/2+.025,.12,a+w-.01,-d/2+.05,.85,'plaster_white',.006,M=M); Z.box(a+w-.07,-d/2,.55,a+w-.05,-d/2+.025,.75,'chrome',.004,M=M)
    if shelf:
        for hh in (1.35,1.7): Z.box(-L/2,d/2-.25,hh,L/2,d/2-.02,hh+.025,'steel_grey',.005,M=M)
        for k in (-1,0,1): Z.box(k*(L/2-.03)-.02,d/2-.06,.91,k*(L/2-.03)+.02,d/2-.02,1.75,'steel_grey',.004,M=M)
    Z.col(-L/2,-d/2,0,L/2,d/2,.91,'metal',M)
def console(Z,x,y,z,rot=0,L=1.8,scr='scr1',mat='steel_grey'):
    """пульт с наклонной панелью, кнопками и экранами"""
    M=T(x,y,z,rot); F=lambda p,m,uv=None:Z.face([M@Vector(q) for q in p],m,uv)
    a,b=-L/2,L/2; pr=[(-.4,0),(-.4,.72),(-.34,.78),(.08,.95),(.12,1.5),(.35,1.5),(.35,0)]
    for (p,q) in zip(pr[:-1],pr[1:]): F([(a,p[0],p[1]),(b,p[0],p[1]),(b,q[0],q[1]),(a,q[0],q[1])],mat)
    for s_ in (a,b):
        P=[(s_,p[0],p[1]) for p in pr]; F(P if s_==a else P[::-1],mat) if s_==b else F(P[::-1] if False else P,mat)
    n=max(1,int(L/.62))
    for i in range(n):
        c=a+(i+.5)*L/n; w=.25; q=[(c-w,.083+.02,1.02),(c+w,.083+.02,1.02),(c+w,.113,1.43),(c-w,.113,1.43)]
        q=[(p[0],p[1]-.012,p[2]) for p in q]; F(q,'scr_%d'%((i+int(x*7))%6),[(0,0),(1,0),(1,1),(0,1)])
        for (u0,u1,v0,v1) in ((-w-.02,-w,1.0,1.45),(w,w+.02,1.0,1.45)): Z.box(c+u0,.06,v0,c+u1,.12,v1,'black',.004,M=M)
    k=0
    for i in range(int(L/.075)):
        for j in range(4):
            if Z.rng.random()<.38: continue
            u=a+.06+i*.075; t=(j+.6)/4.6; yy=-.34+.42*t; zz=.78+.17*t
            Z.box(u-.02,yy-.018,zz,u+.02,yy+.018,zz+.022,['em_red','em_green','em_warm','plaster_white','black','black','steel_yellow'][Z.rng.randrange(7)],.004,M=M)
    Z.col(a,-.4,0,b,.35,1.5,'metal',M)
def rack(Z,x,y,z,rot=0,h=2.1):
    M=T(x,y,z,rot); Z.box(-.32,-.35,0,.32,.4,h,'steel_dark',.012,M=M,col=True)
    k=.1
    while k<h-.12:
        hh=Z.rng.choice([.09,.09,.18,.27]); hh=min(hh,h-.1-k); Z.box(-.28,-.372,k,.28,-.35,k+hh-.012,'black' if Z.rng.random()<.6 else 'steel_grey',.004,M=M)
        for i in range(Z.rng.randrange(2,9)): u=-.24+Z.rng.random()*.48; Z.box(u,-.378,k+hh*.4,u+.012,-.372,k+hh*.4+.012,Z.rng.choice(['em_green','em_green','em_blue','em_warm','em_red']),M=M)
        k+=hh
def container(Z,x,y,z,rot=0,mat='container_g',L=6.0,open_=False):
    M=T(x,y,z,rot); w,h=2.4,2.55
    n=int(L/.28); amp=.05
    for sd in (-1,1):
        pts=[]
        for i in range(n+1):
            u=-L/2+.1+i*(L-.2)/n
            for (du,o) in ((0,0),(.09,0),(.13,amp),(.22,amp)): pts.append((u+du,sd*(w/2-.02-o)))
        pts=[p for p in pts if p[0]<L/2-.08]
        for p,q in zip(pts[:-1],pts[1:]):
            P=[M@Vector((p[0],p[1],.14)),M@Vector((q[0],q[1],.14)),M@Vector((q[0],q[1],h-.12)),M@Vector((p[0],p[1],h-.12))]; Z.face(P if sd<0 else P[::-1],mat)
    for sx in (-1,1):
        for sy in (-1,1): Z.box(sx*L/2-.08*(sx>0)-.0*(sx<0),sy*w/2-.08*(sy>0),0,sx*L/2+.08*(sx<0),sy*w/2+.08*(sy<0),h,mat,.012,M=M)
        for zz in (0,h-.14): Z.box(sx*L/2-.08*(sx>0),-w/2,zz,sx*L/2+.08*(sx<0),w/2,zz+.14,mat,.012,M=M)
    for sy in (-1,1):
        for zz in (0,h-.14): Z.box(-L/2,sy*w/2-.08*(sy>0),zz,L/2,sy*w/2+.08*(sy<0),zz+.14,mat,.012,M=M)
    Z.box(-L/2+.02,-w/2+.02,h-.05,L/2-.02,w/2-.02,h-.01,mat,M=M); Z.box(-L/2+.02,-w/2+.02,.05,L/2-.02,w/2-.02,.13,'lino',M=M)
    Z.box(-L/2+.02,-w/2+.05,.1,-L/2+.07,w/2-.05,h-.1,mat,M=M)
    if open_: return
    Z.box(L/2-.07,-w/2+.05,.12,L/2-.03,0-.005,h-.12,mat,.01,M=M); Z.box(L/2-.07,.005,.12,L/2-.03,w/2-.05,h-.12,mat,.01,M=M)
    for u in (-.85,-.35,.35,.85): 
        a,b=M@Vector((L/2+.0,u,.1)),M@Vector((L/2+.0,u,h-.1)); Z.cyl(a,b,.022,'chrome',8); Z.box(L/2-.02,u-.05,1.1,L/2+.05,u+.16,1.14,'chrome',.005,M=M)
    Z.col(-L/2,-w/2,0,L/2,w/2,h,'metal',M)
def tank(Z,x,y,z,r=.55,h=2.6,liquid='liq_green'):
    """колба с образцом: основание, стекло, крышка, трубки"""
    Z.cyl((x,y,z),(x,y,z+.45),r+.12,'steel_dark',24); Z.cyl((x,y,z+.45),(x,y,z+.52),r+.06,'chrome',24); Z.cyl((x,y,z+h-.35),(x,y,z+h),r+.12,'steel_dark',24); Z.cyl((x,y,z+h-.42),(x,y,z+h-.35),r+.06,'chrome',24)
    seg=20
    for i in range(seg):
        a,b=2*math.pi*i/seg,2*math.pi*(i+1)/seg; P=[(x+math.cos(a)*r,y+math.sin(a)*r,z+.52),(x+math.cos(b)*r,y+math.sin(b)*r,z+.52),(x+math.cos(b)*r,y+math.sin(b)*r,z+h-.42),(x+math.cos(a)*r,y+math.sin(a)*r,z+h-.42)]
        Z.face(P,liquid,[(i/seg,0),((i+1)/seg,0),((i+1)/seg,1),(i/seg,1)],smooth=False,buf=Z.glass)
    for k in range(3): an=k*2.1; Z.pipe([(x+math.cos(an)*(r+.05),y+math.sin(an)*(r+.05),z+h-.1),(x+math.cos(an)*(r+.05),y+math.sin(an)*(r+.05),z+h+.5),(x+math.cos(an)*(r+.05),y+math.sin(an)*(r+.05),z+h+.9)],.035,'steel_plain',8,0)
    Z.col(x-r-.05,y-r-.05,z,x+r+.05,y+r+.05,z+h,'glass')
def vent(Z,ax,c,u,z,w,h,n=1,mat='steel_grey'):
    """решётка на стене (ax='x': плоскость x=c, u — y)"""
    k=int(h/.06)
    def b(a0,a1,z0,z1,d0,d1,m,bev=.004):
        if ax=='x': Z.box(c+d0*n,a0,z0,c+d1*n,a1,z1,m,bev)
        else: Z.box(a0,c+d0*n,z0,a1,c+d1*n,z1,m,bev)
    b(u-w/2,u+w/2,z,z+h,.002,.01,'black',0)
    for (a0,a1,z0,z1) in ((u-w/2-.04,u-w/2,z-.04,z+h+.04),(u+w/2,u+w/2+.04,z-.04,z+h+.04),(u-w/2,u+w/2,z-.04,z),(u-w/2,u+w/2,z+h,z+h+.04)): b(a0,a1,z0,z1,0,.03,mat)
    for i in range(k): b(u-w/2,u+w/2,z+.01+i*h/k,z+.03+i*h/k,.008,.024,mat,0)
def tray(Z,x0,y0,x1,y1,z,w=.35,cables=5,hang=None):
    """кабельный лоток вдоль x или y"""
    al='x' if abs(x1-x0)>abs(y1-y0) else 'y'
    if al=='x':
        for k in (-1,1): Z.box(x0,y0+k*w/2-.01,z,x1,y0+k*w/2+.01,z+.08,'steel_grey',.003)
        n=int(abs(x1-x0)/.4); [Z.box(min(x0,x1)+i*.4,y0-w/2,z,min(x0,x1)+i*.4+.03,y0+w/2,z+.012,'steel_grey') for i in range(n)]
    else:
        for k in (-1,1): Z.box(x0+k*w/2-.01,y0,z,x0+k*w/2+.01,y1,z+.08,'steel_grey',.003)
        n=int(abs(y1-y0)/.4); [Z.box(x0-w/2,min(y0,y1)+i*.4,z,x0+w/2,min(y0,y1)+i*.4+.03,z+.012,'steel_grey') for i in range(n)]
    for c in range(cables):
        o=-w/2+.05+c*(w-.1)/max(1,cables-1); r=Z.rng.uniform(.012,.028); L=abs(x1-x0) if al=='x' else abs(y1-y0); m=max(2,int(L/1.2)); 
        P=[(x0+(x1-x0)*i/m,y0+o+Z.rng.uniform(-.02,.02),z+.02+r) if al=='x' else (x0+o+Z.rng.uniform(-.02,.02),y0+(y1-y0)*i/m,z+.02+r) for i in range(m+1)]; Z.tube(P,r,Z.rng.choice(['cable','cable','black','steel_red','steel_blue']),6)
    if hang:
        L=abs(x1-x0) if al=='x' else abs(y1-y0); m=max(1,int(L/2.2))
        for i in range(m+1):
            for k in (-1,1):
                p=(x0+(x1-x0)*i/m,y0+k*w/2,z) if al=='x' else (x0+k*w/2,y0+(y1-y0)*i/m,z); Z.cyl(p,(p[0],p[1],hang),.008,'steel_plain',6,caps=False)
def fake_door(Z,ax,c,u,z,n=1,w=1.0,h=2.15,mat='steel_blue',sign=None):
    def b(a0,a1,z0,z1,d0,d1,m,bev=.008):
        if ax=='x': Z.box(c+d0*n,a0,z0,c+d1*n,a1,z1,m,bev)
        else: Z.box(a0,c+d0*n,z0,a1,c+d1*n,z1,m,bev)
    b(u-w/2-.1,u-w/2,z,z+h+.1,0,.08,'steel_grey'); b(u+w/2,u+w/2+.1,z,z+h+.1,0,.08,'steel_grey'); b(u-w/2,u+w/2,z+h,z+h+.1,0,.08,'steel_grey')
    b(u-w/2,u+w/2,z+.01,z+h,0,.03,mat,0)
    for (z0,z1) in ((z+.2,z+.95),(z+1.1,z+h-.15)): b(u-w/2+.12,u+w/2-.12,z0,z1,.03,.045,mat,.012)
    b(u+w/2-.14,u+w/2-.09,z+.95,z+1.12,.03,.09,'chrome',.01); 
    if sign:
        nn=(n,0,0) if ax=='x' else (0,n,0); p=(c+.09*n,u,z+h+.28) if ax=='x' else (u,c+.09*n,z+h+.28); Z.decal(sign,p,nn,.7,.22,off=0)
def turbine(Z,x,y,z,L=10,r=1.7):
    """горизонтальный турбоагрегат вдоль y"""
    Z.box(x-2.1,y-L/2-.4,z,x+2.1,y+L/2+.4,z+.7,'conc_dirty',.05,col=True); zc=z+.7+r+.15
    for k in (-1,1): Z.box(x-2.12,y+k*(L/2+.38)-.04,z+.05,x+2.12,y+k*(L/2+.38)+.04,z+.65,'hazard')
    a=y-L/2; secs=[(0,.5,.7,'steel_dark'),(.5,1.0,1.35,'steel_blue'),(1.0,4.2,1.7,'steel_blue'),(4.2,4.6,1.5,'steel_dark'),(4.6,8.2,1.45,'steel_green'),(8.2,8.7,1.2,'steel_dark'),(8.7,L,.8,'steel_yellow')]
    for (p,q,rr,m) in secs: Z.cyl((x,a+p,zc),(x,a+q,zc),rr*r/1.7,m,40)
    for u in (1.0,2.05,3.15,4.2,4.6,5.8,7.0,8.2):
        rr=(1.78 if u<4.4 else 1.53)*r/1.7; Z.cyl((x,a+u-.06,zc),(x,a+u+.06,zc),rr,'steel_dark',40)
        for i in range(20): an=2*math.pi*i/20; p=Vector((x+math.cos(an)*(rr-.0),a+u,zc+math.sin(an)*(rr-.0))); Z.cyl(p-Vector((0,.09,0)),p+Vector((0,.09,0)),.03,'chrome',6)
    for i in range(24): an=math.pi*(i/23); p=(x+math.cos(an)*1.72*r/1.7,0,zc+math.sin(an)*1.72*r/1.7); M=Matrix.Translation((p[0],a+2.6,p[2]))@Matrix.Rotation(-an+math.pi/2,4,'Y'); Z.box(-.035,-1.5,0,.035,1.5,.05,'steel_blue',.004,M=M)
    for u in (1.5,3.7,5.2,7.6):
        for k in (-1,1): Z.box(x+k*1.2-.25,a+u-.25,z+.7,x+k*1.2+.25,a+u+.25,zc-.6,'steel_dark',.03)
    Z.box(x-.6,a+4.9,zc+1.2*r/1.7,x+.6,a+6.4,zc+1.95*r/1.7,'steel_grey',.03); 
    Z.pipe([(x+.9,a+3.0,zc+1.2),(x+.9,a+3.0,zc+3.2),(x+.9,a+3.0+8,zc+3.2)],.28,'steel_plain',16,3); Z.pipe([(x-1.0,a+5.5,zc+.8),(x-1.0,a+5.5,zc+2.6),(x-1.0,a+5.5+8,zc+2.6)],.2,'steel_yellow',14,3)
    Z.col(x-r,a+.4,z+.7,x+r,a+8.7,zc+r*.8,'metal'); Z.col(x-.6,a-.0,z+.7,x+.6,a+L,zc+.6,'metal')
def growth(Z,x,y,z,n=(0,0,1),r=1.0,k=9):
    """кристаллы-наросты"""
    N=Vector(n).normalized(); a=N.orthogonal().normalized(); b=N.cross(a)
    for i in range(k):
        an=Z.rng.random()*6.28; d=Z.rng.random()**.7*r; p=Vector((x,y,z))+a*math.cos(an)*d+b*math.sin(an)*d; dr=(N+(a*math.cos(an)+b*math.sin(an))*Z.rng.uniform(.1,.8)).normalized(); h=Z.rng.uniform(.25,1.0)*r*(1.15-d/r*.7); w=h*Z.rng.uniform(.12,.2)
        m='crystal'; Z.cyl(p-dr*(.12+.5*d),p+dr*h*.72,w,m,6,r1=w*.85,caps=False,smooth=False); Z.cyl(p+dr*h*.72,p+dr*h,w*.85,m,6,r1=.004,caps=False,smooth=False)
