"""Анимации: функции (Pose P, фаза t 0..1). Оси: +Y вперёд, +X вправо, Z вверх. Наклон вперёд = −rx."""
import math
from mathutils import Vector as V,Quaternion as Qn,Euler
S=math.sin; C=math.cos; TAU=math.tau; PI=math.pi
def q(x=0,y=0,z=0): return Euler([math.radians(a) for a in (x,y,z)],'XYZ').to_quaternion()
def ease(a): a=max(0,min(1,a)); return a*a*(3-2*a)
def keys(t,ks):
    """[(время,значение)] → плавная интерполяция; значение число или кортеж"""
    if t<=ks[0][0]: return ks[0][1]
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if t<=b: k=ease((t-a)/max(1e-6,b-a)); return tuple(i+(j-i)*k for i,j in zip(x,y)) if isinstance(x,tuple) else x+(y-x)*k
    return ks[-1][1]
def noise1(t,s=0): return .5*S(t*TAU+s)+.3*S(2*t*TAU+s*1.7)+.2*S(3*t*TAU+s*2.3)
# ---------- нога двуногого
def leg(P,sd,off=(0,0,0),pitch=0,pole=(0,1,0),yaw=0):
    g=P.g; u,l,f='thigh_'+sd,'shin_'+sd,'foot_'+sd; T=g.h[f]+V(off); sx=1 if sd=='R' else -1; P.ik(u,l,T,V((pole[0]*sx,pole[1],pole[2]))); P.setq(f,q(pitch,0,yaw))
def stride(ph,s,lift,duty=.58,heel=22):
    """фаза → (смещение вперёд, подъём, наклон стопы)"""
    ph%=1
    if ph<duty: k=ph/duty; return s*(.5-k),0.0,(-heel*max(0,(k-.7)/.3) if k>.7 else heel*.6*max(0,1-k/.18))
    k=(ph-duty)/(1-duty); return s*(-.5+ease(k)),lift*S(k*PI)**.8,-heel*(1-k)*1.4+heel*.6*k
def arms_fk(P,sw=0,down=0,elbow=15,tw=0,sp=0):
    """руки вдоль тела: опустить от А-позы на down градусов (None — сколько нужно до почти вертикали), маятник sw"""
    g=P.g
    for sd,sx in (('R',1),('L',-1)):
        s_=sw*sx; v=g.t['uarm_'+sd]-g.h['uarm_'+sd]; a=math.degrees(math.atan2(abs(v.x),-v.z))-9 if down is None else down; P.rot('uarm_'+sd,0,a*sx,0); P.rot('uarm_'+sd,s_,0,0); P.rot('farm_'+sd,elbow+max(0,s_)*.5,0,0); P.rot('hand_'+sd,sp,0,0)
def biped(P,t,gait=None,s=.6,lift=.1,bob=.02,lean=0,crouch=0,wide=0,hipsw=6,toe=6):
    """ноги+таз: gait None — стойка"""
    if gait is None:
        P.root=V((0,0,-crouch+.006*S(t*TAU))); P.rootq=q(-lean*.3)
        for sd,sx in (('R',1),('L',-1)): leg(P,sd,(wide*sx,(.10 if sd=='L' else -.10)*(1 if wide else 0),0),0,yaw=-toe*sx)
    else:
        P.root=V((.018*S(t*TAU),0,-crouch-bob*C(2*t*TAU)*1.0-bob*.4)); P.rootq=q(-lean*.35,2.2*S(t*TAU),-hipsw*S(t*TAU+.3))
        for sd,sx,o in (('R',1,0),('L',-1,.5)): y,z,p=stride(t+o,s,lift,heel=22 if s else 0); leg(P,sd,(wide*sx,y,z),p,yaw=-toe*sx)
    P.rot('spine',-lean*.35,0,hipsw*.7*(S(t*TAU+.3) if gait else 0)); P.rot('chest',-lean*.3,0,hipsw*.9*(S(t*TAU+.3) if gait else 0)); P.rot('head',lean*.6,0,-hipsw*.8*(S(t*TAU+.3) if gait else 0))
def fall(P,t,back=True,arms=((60,30),(40,-20)),turn=12,legs=((20,-35),(35,-60)),zf=.13):
    """падение навзничь/ничком: колени подгибаются, корпус валится, руки разлетаются"""
    sg=1 if back else -1; H=P.g.h['hips'].z
    a=keys(t,[(0,0),(.16,8),(.42,42),(.68,92),(.78,84),(.88,90),(1,89)])*sg; z=keys(t,[(0,0),(.16,-.06*H),(.42,-.36*H),(.68,zf-H),(.78,zf-H+.03),(.88,zf-H),(1,zf-H)]); y=keys(t,[(0,0),(.42,-.18*sg*H),(.68,-.38*sg*H),(1,-.42*sg*H)])
    P.root=V((0,y,z)); P.rootq=q(0,0,turn*ease(t*1.3))@q(a,0,0)
    k=ease((t-.05)/.5); f=ease((t-.5)/.35)
    P.rot('spine',-14*sg*k+18*sg*f*.6,4*k,0); P.rot('chest',-10*sg*k+8*sg*f,0,-6*f); P.rot('neck',-22*sg*k+20*sg*f,0,0); P.rot('head',-14*sg*k+18*sg*f,0,34*f)
    for i,(sd,sx) in enumerate((('R',1),('L',-1))):
        (u,e)=arms[i]; w=S(min(1,t*1.6)*PI); P.rot('uarm_'+sd,(u*.5*k+40*w*(1-f))*sg,-sx*(14*k+8*f),0); P.rot('farm_'+sd,(18+abs(e))*k*sg if back else 25*k,0,sx*e*f); (a1,b1)=legs[i]; bend=S(min(1,t/.68)*PI)
        P.rot('thigh_'+sd,a1*k*sg*(1-.45*f)+48*bend*(.4+.6*(sg>0)),sx*-6*f,0); P.rot('shin_'+sd,b1*k*(1-.35*f)-70*bend*.7,0,0); P.rot('foot_'+sd,-18*f,0,sx*-22*f)
def flinch(P,t,k=1):
    a=S(min(1,t*1.15)*PI)**.7*k; P.rot('spine',10*a,5*a,8*a); P.rot('chest',9*a,0,9*a); P.rot('head',-12*a,0,-14*a); P.root=P.root+V((0,-.05*a,-.035*a))
# ---------- походка из записей живых людей (work/scripts/mocap.py → work/mocap/cycles.json)
import json,os
from mathutils import Matrix as Mx
_C={}
def cyc(k):
    if not _C: _C.update(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../mocap/cycles.json'))))
    return _C[k]
def mix(nm,a,b,k):
    """смесь двух циклов: оба начинаются с касания правой ноги"""
    if not _C: cyc(a)
    if nm not in _C:
        A,B=_C[a]['d'],_C[b]['d']; ln=lambda x,y:[ln(i,j) for i,j in zip(x,y)] if isinstance(x,list) else x+(y-x)*k; _C[nm]=dict(d={j:ln(A[j],B[j]) for j in A})
    return nm
def _at(a,t): n=len(a)-1; x=(t%1)*n; i=min(int(x),n-1); return a[i],a[i+1],x-i
def vec(c,k,t): a,b,u=_at(c['d'][k],t); return V(a).lerp(V(b),u)
def quat(c,k,t): a,b,u=_at(c['d'][k],t); return Mx(a).to_quaternion().slerp(Mx(b).to_quaternion(),u)
def part(q_,k): q_=q_ if q_.w>=0 else -q_; ax,an=q_.to_axis_angle(); return Qn(ax,an*k)
def pit(A,B): return math.degrees(math.atan2(B[2]-A[2],math.hypot(B[0]-A[0],B[1]-A[1])))
def foot(c,sd):
    """стопа записи: наклон, ширина постановки и просвет под подошвой по фазам (0 — опора)"""
    if 'ft'+sd not in c:
        A,B=c['d']['an'+sd],c['d']['to'+sd]; n=len(A)-1; I=sorted(range(n),key=lambda i:A[i][2]+B[i][2])[:max(5,n//5)]; m=lambda f:sorted(map(f,I))[len(I)//2]; p0=m(lambda i:pit(A[i],B[i])); z=[]
        for i in range(n): p=math.radians(pit(A[i],B[i])-p0); tl=math.dist(A[i],B[i]); z.append(A[i][2]+.095+min(-.065*S(p),.8*tl*S(p))-.095*C(p))
        m0=sorted(z)[max(1,n//8)]; z=[max(0,x-m0-.010) for x in z]; z=[(z[i-1]+2*z[i]+z[(i+1)%n])/4 if z[i]>0 else 0 for i in range(n)]; c['cl'+sd]=[[x] for x in z+[z[0]]]; c['ft'+sd]=(p0,abs(m(lambda i:A[i][0])))
    return c['ft'+sd]
def clear(c,sd,t): a,b,u=_at(c['cl'+sd],t); return a[0]+(b[0]-a[0])*u
def gait(P,t,name,width=.4,st=1.0,lift=1.0,drop=0.0,lean=0.0,hip=1.0,chest=1.0,head=.5,toe=3,bl=0,look=0,digi=False,bob=1.0,sway=1.0):
    """таз, ноги, корпус и голова по записи. width — доля собственной ширины стойки (0 — как у человека), st — длина шага, drop — ниже таз (м), lean — наклон вперёд (град), bl — разворот корпуса под автомат, digi — ходит на пальцах"""
    g=P.g; c=cyc(name); Lt=lambda sd:(g.h['shin_'+sd]-g.h['thigh_'+sd]).length+(g.t['shin_'+sd]-g.h['shin_'+sd]).length; L=(Lt('R')+Lt('L'))/2; mid=(g.h['thigh_R']+g.h['thigh_L'])/2; o=g.h['hips']; zf=(g.h['foot_R'].z+g.h['foot_L'].z)/2
    zs=c.setdefault('zm',sum(x[2] for x in c['d']['pc'][:-1])/(len(c['d']['pc'])-1)); pc=vec(c,'pc',t); Q=part(quat(c,'qhips',t),hip); P.rootq=part(q(-lean),.35)@Q
    z=mid.z-drop-(.985-zs)*L*(0 if digi else 1)+(pc.z-zs)*L*bob; P.root=V((pc.x*L*sway+mid.x,pc.y*L+mid.y,min(z,mid.z) if digi else z))-P.rootq@(mid-o)-o
    for sd,sx in (('R',1),('L',-1)):
        p0,w0=foot(c,sd); a=vec(c,'an'+sd,t); b=vec(c,'to'+sd,t); pitch=pit(a,b)-p0; f='foot_'+sd; h=g.h[f]; to=g.t[f]; cl=clear(c,sd,t)*L*lift; hw=abs((to if digi else h).x-mid.x)-w0*L; x=mid.x+a.x*L+sx*hw*width
        kn=vec(c,'kn'+sd,t); d=(a-vec(c,'hp'+sd,t)).normalized(); po=kn-d*kn.dot(d)+V((sx*.02,.05,0))
        if digi: # опора на пальцы: ведём носок, лодыжка поднята
            ql=q(max(-34,min(16,pitch*.55)),0,-toe*sx); y=to.y+a.y*L*st+.02; P.ik('thigh_'+sd,'shin_'+sd,V((x,y,to.z+cl))-ql@(to-h),V((sx*.15,1,0)))
        else:
            ql=q(pitch,0,-toe*sx); lo=min((ql@V((0,-.065*L,-h.z))).z,(ql@V(((to.x-h.x)*.8,(to.y-h.y)*.8,-h.z))).z); P.ik('thigh_'+sd,'shin_'+sd,V((x,mid.y+a.y*L*st,cl-lo)),po)
        P.setq(f,ql)
    qc=part(q(-lean),1)@part(quat(c,'qchest',t),chest)@q(0,0,-38*bl); rel=P.rootq.inverted()@qc; P.r['spine']=part(rel,.45); P.r['chest']=part(rel,.45).inverted()@rel
    r=qc.inverted()@(q(-lean*.3+look)@part(quat(c,'qhead',t),head)); P.r['neck']=part(r,.4); P.r['head']=part(r,.4).inverted()@r
def arms_mo(P,t,name,out=.12,keep=0.0):
    """руки по записи: плечо и предплечье вдоль записанных направлений, чуть шире, чтобы не задевали одежду"""
    c=cyc(name)
    for sd,sx in (('R',1),('L',-1)): P.aim('uarm_'+sd,vec(c,'ua'+sd,t)+V((sx*out,0,0))); P.aim('farm_'+sd,vec(c,'fa'+sd,t)+V((sx*out*.4,0,0)))
# ---------- солдат: приклад в плечо, стойка боком; автомат живёт в мировых осях, кисти тянутся к нему
def hold(P,aim=(0,0,0),d=(0,0,0),left=True):
    g=P.g; P.fk('chest'); O,Q=P.p['chest'],P.q['chest']; c=g.h['chest']; gq=q(*aim); G=O+Q@(g.h['uarm_R']-c)+gq@V((-.035,.33,-.05))+V(d)
    P.ik('uarm_R','farm_R',G+gq@V((.025,-.085,-.045)),V((.8,-.45,-.75))); P.aim('hand_R',gq@V((-.18,1,-.05)))
    if left: P.ik('uarm_L','farm_L',G+gq@V((-.05,.13,-.03)),V((-.5,-.1,-1))); P.aim('hand_L',gq@V((.42,.85,.28)))
    P.setq('gun',gq); P.p['gun']=G; return G,gq
def blade(P,k=1): P.rot('spine',0,0,-14*k); P.rot('chest',0,0,-24*k); P.rot('neck',0,0,12*k); P.rot('head',-3*k,-7*k,24*k)
def s_idle(P,t): biped(P,t,None,crouch=.05,wide=.07,lean=7); blade(P); P.rot('head',0,0,4*S(t*TAU)); hold(P,(1.2*S(t*TAU),0,.8*S(t*TAU+1)),(0,0,.006*S(t*TAU)))
def s_walk(P,t): gait(P,t,'walk',width=.42,drop=.035,lean=7,bl=1,head=.2,look=3); hold(P,(1.2*S(2*t*TAU),0,1.2*S(t*TAU)),(0,0,.006*S(2*t*TAU)))
def s_run(P,t): gait(P,t,'run',width=.25,drop=.02,lean=6,bl=.35,head=.3,look=4,chest=.7); hold(P,(-22+4*S(2*t*TAU+.6),0,42+5*S(t*TAU)),(-.09,-.08,-.14+.022*S(2*t*TAU+.6)))
def s_turn(P,t): biped(P,t,1,s=.0,lift=.07,bob=.012,crouch=.055,lean=6,wide=.03,hipsw=3); blade(P); hold(P,(1.0*S(2*t*TAU),0,0),(0,0,.005*S(2*t*TAU)))
def s_pain(P,t): biped(P,t,None,crouch=.05,wide=.07,lean=6); blade(P); flinch(P,t,1.3); hold(P,(-16*S(t*PI),0,10*S(t*PI)),(0,-.03*S(t*PI),-.04*S(t*PI)))
def s_attack(P,t):
    k=keys(t,[(0,0),(.28,-1),(.5,1),(.68,.8),(1,0)]); u,v=max(0,k),max(0,-k); biped(P,0,None,crouch=.06,wide=.07,lean=8+8*k); blade(P); P.rot('chest',0,0,34*u-10*v); P.rot('head',0,0,-26*u); hold(P,(6*u,0,78*u-14*v),(-.05*u,.10*u-.05*v,.02*u))
def s_throw(P,t):
    lean=4+10*ease((t-.3)/.3)*(1-ease((t-.7)/.3)); biped(P,0,None,crouch=.05,wide=.08,lean=lean); blade(P,.8); w=1-ease((t-.72)/.28); h=ease(t/.18); P.rot('chest',0,0,(26*S(min(1,t/.36)*PI/2)-44*ease((t-.38)/.16))*w); G,gq=hold(P,(-22*S(t*PI),0,8*S(t*PI)),(0,-.02,-.05*S(t*PI)))
    O=P.p['chest']; T=keys(t,[(0,(.05,.45,.10)),(.18,(-.35,.05,-.10)),(.36,(-.42,-.26,.38)),(.5,(-.24,.36,.48)),(.62,(-.04,.44,.05)),(.8,(.05,.45,.10)),(1,(.05,.45,.10))])
    if .02<t<.92: [P.q.pop(b,None) or P.p.pop(b,None) for b in ('uarm_L','farm_L','hand_L')]; P.ik('uarm_L','farm_L',O+V(T),V((-.9,-.3,-.4))); P.setq('hand_L',P.q['farm_L'])
def s_death(P,t):
    fall(P,t,True,((50,25),(65,-30)),16); P.fk('hand_R'); f=ease((t-.12)/.5); P.setq('gun',q(0,0,16)@q(0,82*f,30*f)); P.p['gun']=(P.p['hand_R']*(1-f)+V((.62,.1,.05))*f)+V((0,0,.18*S(min(1,t*1.5)*PI)))
# ---------- тяжёлый: в левой руке щит (кость shield), в правой пулемёт у бедра (кость gun)
def heavy(P,sh=0.0,aim=(0,0,0),d=(0,0,0),push=0.0,up=0.0):
    """sh: 0 — щит перед собой, 1 — отведён вбок; push — толчок щитом вперёд; up — ствол кверху"""
    g=P.g; P.fk('chest'); O,Q=P.p['chest'],P.q['chest']; Y=q(0,0,math.degrees(math.atan2(-(Q@V((0,1,0))).x,(Q@V((0,1,0))).y))); L=lambda a,b:tuple(x+(y-x)*sh for x,y in zip(a,b))
    gq=Y@q(aim[0]+58*up,aim[1],aim[2]); G=O+Y@(V((.36,.20+.06*up,-.34+.10*up))+V(d)); P.ik('uarm_R','farm_R',G+gq@V((.03,-.09,-.05)),V((.9,-.7,-.3))); P.aim('hand_R',gq@V((-.10,1,-.10))); P.setq('gun',gq); P.p['gun']=G
    sq=Y@q(-4-10*push,0,L((0,0,-5),(0,0,62))[2]); H=O+Y@(V(L((-.13,.50,-.30),(-.62,.16,-.36)))+V((.04,.40,.06))*push); P.ik('uarm_L','farm_L',H+sq@V((0,-.10,0)),V((-1,-.3,-.7))); P.aim('hand_L',sq@V((.25,1,-.2))); P.setq('shield',sq); P.p['shield']=H
def v_idle(P,t): biped(P,t,None,crouch=.05,wide=.06,lean=6); P.rot('chest',1.2*S(t*TAU),0,-6); P.rot('head',-2,0,6+5*S(t*TAU)); heavy(P,0,(1.0*S(t*TAU),0,0),(0,0,.008*S(t*TAU)))
def v_walk(P,t): gait(P,t,'walk',width=.6,drop=.045,lean=8,hip=1.2,chest=.7,head=.3,sway=1.5,bob=1.5); heavy(P,0,(1.5*S(2*t*TAU),0,2*S(t*TAU)),(0,0,.014*S(2*t*TAU)))
def v_turn(P,t): biped(P,t,1,s=.0,lift=.08,bob=.018,crouch=.06,lean=6,wide=.05,hipsw=4); heavy(P,0,(1.5*S(2*t*TAU),0,0),(0,0,.008*S(2*t*TAU)))
def v_shoot(P,t):
    k=(1-t)**2; biped(P,0,None,crouch=.07,wide=.08,lean=9-2*k); P.rot('chest',1.5*k,0,-8+2*k); P.rot('head',-3,0,8); heavy(P,.16,(2.2*k,0,1.2*k),(0,-.035*k,.008*k))
def v_bash(P,t):
    w=keys(t,[(0,0),(.17,-1),(.29,1),(.42,.9),(.75,0),(1,0)]); u,v=max(0,w),max(0,-w); biped(P,0,None,crouch=.06+.03*v,wide=.08,lean=6+18*u-8*v); P.root+=V((0,.26*u-.10*v,0)); P.rot('chest',0,0,-34*v+22*u); P.rot('head',0,0,24*v-16*u); heavy(P,.22*v,(0,0,10*u),(0,-.06*u,0),push=1.0*u-.45*v)
def v_reload(P,t):
    k=ease(t/.16)*(1-ease((t-.84)/.16)); biped(P,0,None,crouch=.05+.03*k,wide=.07,lean=6+5*k); P.rot('chest',0,0,-18*k); P.rot('head',10*k,0,20*k); r=S(ease((t-.3)/.4)*PI); heavy(P,k,(0,30*r*k,0),(0,-.05*r,-.05*r),up=k)
def v_pain(P,t): biped(P,t,None,crouch=.06,wide=.08,lean=6); flinch(P,t,1.2); heavy(P,.35*S(t*PI),(-10*S(t*PI),0,-8*S(t*PI)))
def v_death(P,t):
    fall(P,t,False,((50,25),(55,-30)),-10); P.fk('hand_R'); P.fk('hand_L'); f=ease((t-.12)/.5); P.setq('gun',q(0,70*f,-20*f)); P.p['gun']=P.p['hand_R']*(1-f)+V((.70,.5,.06))*f; P.setq('shield',q(-86*f,0,20*f)); P.p['shield']=P.p['hand_L']*(1-f)+V((-.75,.7,.06))*f
# ---------- носитель (зомби)
def reach(P,t,k=1,seed=0):
    P.rot('uarm_R',52*k+6*noise1(t,seed),10*k,0); P.rot('farm_R',28*k+7*noise1(t,seed+2),0,0); P.rot('hand_R',14*noise1(t,seed+4)-10,0,0)
    P.rot('uarm_L',30*k+6*noise1(t,seed+1),-16*k,0); P.rot('farm_L',38*k+7*noise1(t,seed+3),0,0); P.rot('hand_L',10*noise1(t,seed+5),0,0)
def twitch(P,t,k=1): P.rot('head',5*noise1(t,1)*k,11*noise1(t,2)*k+9,9*noise1(t,3)*k); P.rot('chest',2*noise1(t,5),3*noise1(t,6),0)
def z_idle(P,t): biped(P,t,None,crouch=.05,wide=.04,lean=14,toe=12); reach(P,t,.55); twitch(P,t); P.root+=V((.03*S(t*TAU),0,0))
def z_walk(P,t): gait(P,t,mix('zw','zomb','walk',.45),st=1.12,width=.35,drop=.02,lean=13,hip=1.2,chest=1.2,head=.5,toe=8,sway=1.3); reach(P,t,1); P.r['head']=P.r['head']@q(5*noise1(t,1),7*noise1(t,2)+8,8*noise1(t,3))
def z_run(P,t): gait(P,t,mix('zr','jog','zomb',.22),width=.35,drop=.05,lean=22,hip=1.2,chest=1.3,head=.4,toe=8,look=8); reach(P,t,1.25); P.r['head']=P.r['head']@q(6*noise1(t,1),8*noise1(t,2)+8,9*noise1(t,3))
def z_turn(P,t): biped(P,t,1,s=.0,lift=.05,bob=.02,crouch=.05,lean=14,wide=.03,hipsw=5,toe=10); reach(P,t,.7); twitch(P,t)
def z_attack(P,t):
    k=keys(t,[(0,0),(.32,-1),(.5,1),(.66,.9),(1,0)]); biped(P,0,None,crouch=.05+.05*max(0,k),wide=.05,lean=14+22*k,toe=12); P.root+=V((0,.16*max(0,k),0)); P.rot('chest',0,0,-26*k)
    P.rot('uarm_R',62+keys(t,[(0,0),(.32,75),(.5,-28),(.7,-34),(1,0)]),16*(-k),0); P.rot('farm_R',keys(t,[(0,30),(.32,72),(.5,6),(1,30)]),0,0); P.rot('hand_R',-20*k,0,0); P.rot('uarm_L',34-20*k,-14,0); P.rot('farm_L',40,0,0); P.rot('head',-14*k,8,14*k)
def z_pain(P,t): z_idle(P,0); flinch(P,t,1.6); P.rot('uarm_L',-20*S(t*PI),0,0)
def z_death(P,t): fall(P,t,False,((70,20),(110,-34)),-18,((-6,-3),(2,-8)),.14)
# ---------- плевун
def b_belly(P,t,k=.03,b=0): v=1+b+k*S(t*TAU); P.sc['belly']=(v,v,v)
def p_arms(P,t,k=1): P.rot('uarm_R',16+6*k*S(t*TAU),14,0); P.rot('farm_R',26+4*S(t*TAU+1),0,0); P.rot('uarm_L',16-6*k*S(t*TAU),-14,0); P.rot('farm_L',26+4*S(t*TAU+2),0,0)
def p_idle(P,t): biped(P,t,None,crouch=.05,wide=.03,lean=4); P.root+=V((0,0,.02*S(t*TAU))); p_arms(P,t); b_belly(P,t,.045); P.rot('head',4*S(t*TAU+1),0,5*S(t*TAU))
def p_walk(P,t): gait(P,t,'walk',width=.92,st=1.0,lift=1.5,drop=.05,lean=3,hip=1.3,digi=True,bob=1.4,sway=2.2); p_arms(P,t,2.4); b_belly(P,(2*t)%1,.05); P.r['head']=P.r['head']@q(4*S(2*t*TAU),-4*S(t*TAU),0)
def p_run(P,t): gait(P,t,'jog',width=.85,st=1.0,lift=1.0,drop=.06,lean=9,hip=1.2,digi=True,bob=.8,sway=1.6); p_arms(P,t,4); b_belly(P,(2*t+.1)%1,.09); P.r['head']=P.r['head']@q(6*S(2*t*TAU),-4*S(t*TAU),0)
def p_turn(P,t): biped(P,t,1,s=.0,lift=.12,bob=.03,crouch=.06,lean=4,wide=.02,hipsw=5); p_arms(P,t,1.5); b_belly(P,(2*t)%1,.04)
def p_attack(P,t):
    k=keys(t,[(0,0),(.3,-1),(.48,1.25),(.65,.8),(1,0)]); biped(P,0,None,crouch=.06+.05*max(0,k),wide=.05,lean=6+20*k); P.root+=V((0,.22*k,0)); P.rot('head',-14*k,0,0)
    for sd,sx in (('R',1),('L',-1)): P.rot('uarm_'+sd,20+52*max(0,k)-30*max(0,-k),sx*(12-24*max(0,-k)),0); P.rot('farm_'+sd,30+20*max(0,-k),0,0)
    b_belly(P,0,0,.05*k)
def p_spit(P,t):
    k=keys(t,[(0,0),(.22,-1),(.34,1),(.46,-.2),(.56,1),(.68,-.2),(.78,1),(1,0)]); biped(P,0,None,crouch=.07-.05*k,wide=.06,lean=2+13*k); P.rot('chest',-6*k,0,0); P.rot('head',-16*k,0,0); b_belly(P,0,0,-.10*k+.06); 
    for sd,sx in (('R',1),('L',-1)): P.rot('uarm_'+sd,14-22*k,sx*(16-16*k),0); P.rot('farm_'+sd,34,0,0)
def p_pain(P,t): p_idle(P,0); flinch(P,t,1.2); b_belly(P,0,0,.1*S(t*PI))
def p_death(P,t): fall(P,t,True,((30,20),(36,-24)),10,((26,-30),(34,-44)),.42); b=keys(t,[(0,0),(.55,.12),(.7,-.22),(.8,-.12),(1,-.3)]); P.sc['belly']=(1+b*.5,1+b,1+b*.6)
# ---------- люди
def h_idle(P,t): biped(P,t,None,crouch=0,lean=0); arms_fk(P,0,None,10+2*S(t*TAU)); P.rot('head',2*S(t*TAU),0,5*S(t*TAU+1)); P.rot('chest',.8*S(t*TAU),0,0)
def h_walk(P,t): gait(P,t,'walk',width=.35,lean=1); arms_mo(P,t,'walk')
def h_run(P,t): gait(P,t,'jog',width=.2,lean=3); arms_mo(P,t,'jog',.16)
def lie(P,back,A,head,z=.135):
    H=P.g.h['hips']; P.root=V((-H.x,-H.y,z-H.z)); P.rootq=q(88 if back else -89,0,0); P.rot('spine',2 if back else -2,0,3); P.rot('head',*head)
    for b,d in A: P.aim(b,d)
def h_dead(P,t): lie(P,True,(('uarm_R',(.78,-.5,-.16)),('farm_R',(.25,-.95,-.10)),('hand_R',(.1,-.9,-.12)),('uarm_L',(-.62,.72,-.22)),('farm_L',(.72,.55,.42)),('hand_L',(.95,.2,-.12)),('thigh_R',(.16,1,-.08)),('shin_R',(.14,1,-.02)),('foot_R',(.55,.35,.62)),('thigh_L',(-.42,.84,.36)),('shin_L',(-.02,.88,-.40)),('foot_L',(-.45,.7,.30))),(-6,0,38))
def h_dead2(P,t): lie(P,False,(('uarm_R',(.62,.76,-.14)),('farm_R',(-.22,.95,-.08)),('hand_R',(-.1,1,-.06)),('uarm_L',(-.72,-.66,-.10)),('farm_L',(-.25,-.96,-.04)),('hand_L',(-.1,-1,-.04)),('thigh_R',(.10,-1,-.05)),('shin_R',(.05,-1,-.03)),('foot_R',(.45,-.82,-.22)),('thigh_L',(-.50,-.85,.0)),('shin_L',(.14,-.98,-.03)),('foot_L',(-.55,-.78,-.15))),(-4,0,52),.125)
def h_talk(P,t): h_idle(P,t); P.rot('uarm_R',26+10*S(t*TAU*2),0,0); P.rot('farm_R',58+16*S(t*TAU*2+1),0,-20); P.rot('hand_R',0,0,14*S(t*TAU*3)); P.rot('head',4*S(2*t*TAU),0,0)
def h_reach(P,t): h_idle(P,0); k=keys(t,[(0,0),(.35,1),(.7,1),(1,0)]); P.rot('uarm_R',74*k,-8*k,0); P.rot('farm_R',4*k,0,0); P.rot('chest',-6*k,0,10*k)
def h_tie(P,t):
    h_idle(P,0); k=keys(t,[(0,0),(.36,1),(.74,1),(1,0)]); P.rot('head',-5*k,0,4*k); P.rot('chest',-2*k,0,5*k); w0=P.end('farm_R'); P.fk('chest'); T=P.p['chest']+P.q['chest']@(P.g.h['neck']-P.g.h['chest']+V((.045+.012*S(t*TAU*3)*k,.17,-.15))); w=w0*(1-k)+T*k+V((.10,.10,0))*S(k*PI)
    P.ik('uarm_R','farm_R',w,V((.9,-.5,-.5))); d0=P.q['farm_R']@(P.g.t['hand_R']-P.g.h['hand_R']); P.aim('hand_R',d0.normalized()*(1-k)+V((-.75,.15,.62))*k)
def h_pound(P,t):
    """бьёт кулаками в стекло"""
    biped(P,0,None,crouch=.03,wide=.05,lean=9); P.rot('head',-4+3*S(t*TAU),0,6*S(t*TAU+1)); P.fk('chest'); O=P.p['chest']
    for sd,sx,o in (('R',1,0),('L',-1,.5)): k=max(0,S((t+o)*TAU))**.6; P.ik('uarm_'+sd,'farm_'+sd,O+V((.17*sx,.46-.20*k,.20+.10*k)),V((.7*sx,-.3,-1))); P.aim('hand_'+sd,V((0,.45,1)))
def h_grab(P,t):
    """клещ на голове: пятится, рвёт его руками, падает ничком (последняя поза совпадает с концом z_death)"""
    c=.60; bk=-.42*ease(t/.5); sw=.10*S(t*17)
    if t<c:
        k=ease(t/.06); w=S(t*31); biped(P,(t*4.4)%1,1,s=-.34*k,lift=.07,bob=.03,crouch=.07*k,lean=-9*k+7*w,wide=.05,hipsw=9); P.root+=V((sw*k,bk,0)); P.rot('chest',6*w,8*S(t*23)*k,12*S(t*19)*k); P.rot('head',12*S(t*41)*k,10*S(t*29)*k,16*S(t*37)*k)
    else:
        b=(t-c)/(1-c); fall(P,b,False,((70,20),(110,-34)),-18,((-6,-3),(2,-8)),.14); P.root+=V((S(c*17)*.10*(1-ease(b)),bk,0)); k=1-ease((b-.22)/.30)
    if k>.02:
        P.fk('head'); H=P.p['head']; Q=P.q['head']
        for sd,sx in (('R',1),('L',-1)):
            T=H+Q@V((sx*(.15+.02*S(t*63)),.09+.05*S(t*47+sx),.15)); w0=P.end('farm_'+sd); P.ik('uarm_'+sd,'farm_'+sd,w0*(1-k)+T*k,V((.9*sx,.5,-.5))); P.aim('hand_'+sd,Q@V((-sx*.8,.1,.6)))
# ---------- Седов: висит в воздухе, кристалл двигает им, как куклой
def e_legs(P,t,k=1):
    w=S(t*TAU); u=S(t*TAU+1.1); P.rot('thigh_R',(15+3*w)*k,0,0); P.rot('shin_R',(-36-4*w)*k,0,0); P.rot('foot_R',-30*k,0,0); P.rot('thigh_L',(-1+3*u)*k,0,0); P.rot('shin_L',(-17-4*u)*k,0,0); P.rot('foot_L',-34*k,0,0)
def e_idle(P,t):
    w=S(t*TAU); P.root=V((.012*S(t*TAU+.6),0,.045*w)); e_legs(P,t); P.rot('spine',3*S(t*TAU+.5),0,2*w); P.rot('chest',5+2*w,3*S(t*TAU+.9),0); P.rot('neck',-3,0,0); P.rot('head',-7+4*noise1(t,1),9*noise1(t,2),8*noise1(t,3)); b_arms(P,(8+4*w,-10-3*w,26+5*w,-8),(3-4*w,-4-3*w,20-5*w,-12))
def e_cast(P,t):
    k=keys(t,[(0,0),(.2,1),(.82,1),(1,0)]); e_idle(P,0); w=S(t*TAU*5)*4*k; P.root+=V((0,.05*k,.05*k)); P.rot('chest',-4*k,0,24*k); P.rot('head',2*k,0,-18*k); P.rot('uarm_R',76*k+w,20*k,0); P.rot('farm_R',-20*k,0,0); P.rot('hand_R',22*k,0,0); P.rot('uarm_L',-22*k,-16*k,0); P.rot('farm_L',24*k,0,0)
def e_press(P,t):
    k=keys(t,[(0,0),(.16,1),(.28,.55),(.40,1),(.52,.55),(.64,1),(.76,.55),(.88,.9),(1,0)]); e_idle(P,0); P.rot('spine',-7*k,0,0); P.rot('chest',-10*k,0,0); P.rot('head',-8*k,0,0)
    for sd,sx in (('R',1),('L',-1)): P.rot('uarm_'+sd,46*k,-26*k*sx,0); P.rot('farm_'+sd,6*k,0,0); P.rot('hand_'+sd,46*k,0,0)
def e_slam(P,t):
    k=keys(t,[(0,0),(.24,-1),(.31,1),(.62,.9),(1,0)]); u,d=max(0,-k),max(0,k); e_idle(P,0); P.root+=V((0,.10*d,.12*u-.34*d)); P.rot('spine',10*u-20*d,0,0); P.rot('chest',12*u-24*d,0,0); P.rot('head',6*u-2*d,0,0)
    for sd,sx in (('R',1),('L',-1)): P.rot('uarm_'+sd,146*u+40*d,0,0); P.rot('farm_'+sd,30*u-14*d,0,0); P.rot('hand_'+sd,30*d,0,0)
    P.rot('thigh_R',50*d,0,0); P.rot('shin_R',-52*d,0,0); P.rot('thigh_L',14*d,0,0); P.rot('shin_L',-66*d,0,0)
def e_spread(P,t):
    k=keys(t,[(0,0),(.22,1),(.86,1),(1,0)]); e_idle(P,0); j=S(t*61)*1.6*k; P.root+=V((0,0,.14*k)); P.rot('spine',6*k,0,0); P.rot('chest',14*k,0,j); P.rot('neck',12*k,0,0); P.rot('head',18*k,j*2,0)
    for sd,sx in (('R',1),('L',-1)): P.rot('uarm_'+sd,-6*k,(-64*k+j)*sx,0); P.rot('farm_'+sd,-10*k,0,0); P.rot('hand_'+sd,-24*k,0,0)
def e_ray(P,t):
    k=keys(t,[(0,0),(.14,1),(.92,1),(1,0)]); e_idle(P,0); j=S(t*97)*1.2*k; P.root+=V((0,-.05*k,.08*k)); P.rot('spine',7*k,0,0); P.rot('chest',11*k,j,0); P.rot('neck',10*k,0,0); P.rot('head',16*k+j*2,0,j*2)
    for sd,sx in (('R',1),('L',-1)): P.rot('uarm_'+sd,-38*k+j,-30*k*sx,0); P.rot('farm_'+sd,10*k,0,0); P.rot('hand_'+sd,-26*k,0,0)
def e_kn(P,t,k): # на одном колене, рука упёрта в бедро
    w=S(t*TAU); H=P.g.h['hips'].z; P.root=V((0,-.04*k,(-.46*H+.008*w)*k)); P.rootq=q(-9*k,0,0); leg(P,'R',(.03*k,.27*k,0),0); leg(P,'L',(-.02*k,-.33*k,.05*k),-58*k,(0,1,-.2*k)); P.rot('spine',(-12+1.5*w)*k,0,0); P.rot('chest',(-14+2*w)*k,0,4*k); P.rot('neck',-8*k,0,0); P.rot('head',(-12+2*w)*k,0,-6*k); b_arms(P,((34)*k,6*k,38*k,-10*k),((12+2*w)*k,10*k,16*k,0))
def e_kneel(P,t): e_kn(P,t,1)
def e_rise(P,t): k=1-ease((t-.1)/.8); e_kn(P,0,k); b=1-k; g=P.g; [P.rot('uarm_'+sd,0,9*sx*b,0) for sd,sx in (('R',1),('L',-1))]
def e_fall(P,t):
    k=ease((t-.62)/.30); h=(1-k)*ease(t/.12); e_kn(P,0,k); P.rot('chest',(16-30*t)*h,0,0); P.rot('head',(22-40*t)*h,0,9*h)
    for sd,sx in (('R',1),('L',-1)): P.rot('uarm_'+sd,-10*h,-46*sx*h*(1-t),0); P.rot('shin_'+sd,-20*h,0,0); P.rot('foot_'+sd,-26*h,0,0)
# ---------- четвероногое
def qleg(P,nm,off,pitch=0,pole=(0,1,0)):
    g=P.g; u,l,f=nm+'_a',nm+'_b',nm+'_c'; Tt=g.t[f]+V(off); pq=q(pitch); T=Tt-pq@(g.t[f]-g.h[f]); P.ik(u,l,T,V(pole)); P.setq(f,pq)
FP=(0,-1,.1); HP=(0,1,.1)
def tail(P,t,k=1):
    for i,b in enumerate([b for b in P.g.B if b.startswith('tail')]): P.rot(b,6*S(2*t*TAU-i*.8)*k,0,13*S(t*TAU-i*.9)*k)
def d_idle(P,t): P.root=V((0,0,-.03+.012*S(t*TAU))); [qleg(P,n,(0,0,0),0,FP if n[0]=='f' else HP) for n in('fR','fL','bR','bL')]; P.rot('neck',4*S(t*TAU),0,8*S(t*TAU+1)); P.rot('head',5*S(t*TAU+2),6*S(t*TAU),8*S(t*TAU+1)); P.rot('jaw',-6-5*S(t*TAU),0,0); tail(P,t)
def paw(ph,s,lift,duty,reach=.0,fold=26):
    """лапа: опора едет назад равномерно, в переносе подбирается и выносится вперёд с запасом reach"""
    ph%=1
    if ph<duty: k=ph/duty; return s*(.5-k),0.0,-20*max(0,(k-.62)/.38)
    k=(ph-duty)/(1-duty); e=ease(k); y=s*(-.5+e)+reach*S(k*PI)*(2*k-1); return y,lift*S(min(1,k*1.12)*PI)**.9,-20*(1-k)**2-fold*S(k*PI)*(1-k)*1.6+10*k*k*(1-k)*4
def d_walk(P,t): # рысь: диагональные пары, спина почти ровная
    P.root=V((0,0,-.035-.020*C(2*t*TAU+.5))); P.rootq=q(1.2*S(2*t*TAU),2.2*S(t*TAU+.4),2.5*S(t*TAU)); P.rot('chest',1.0*S(2*t*TAU+1),-2*S(t*TAU+.4),-5*S(t*TAU))
    for n,o in dict(fR=0,bL=.03,fL=.5,bR=.53).items(): y,z,p=paw(t+o,.62,.13 if n[0]=='f' else .11,.46,.05); qleg(P,n,(0,y,z),p,FP if n[0]=='f' else HP)
    P.rot('neck',-3+3*S(2*t*TAU+1.2),0,2*S(t*TAU)); P.rot('head',3-3*S(2*t*TAU+1.2),0,0); P.rot('jaw',-8-4*S(2*t*TAU),0,0); tail(P,t,1.0)
def d_run(P,t): # галоп: толчок задними, полёт, приземление на передние, складывание спины
    w=t*TAU; P.root=V((0,.05*C(w-.6),-.05+.075*S(w-1.15)+.02*S(2*w))); P.rootq=q(7.5*S(w+.75),0,1.5*S(w)); P.rot('chest',-15*S(w+.35)-2,0,-2*S(w))
    for n,o in dict(bR=0,bL=-.09,fL=-.46,fR=-.57).items(): y,z,p=paw(t+o,.74,.24 if n[0]=='f' else .20,.27,.20); qleg(P,n,(0,y+(.10 if n[0]=='f' else .02),z),p*1.25,FP if n[0]=='f' else HP)
    P.rot('neck',6*S(w+.6)-8,0,0); P.rot('head',5*S(w+.2)+6,0,0); P.rot('jaw',-13-6*S(w),0,0)
    for i,b in enumerate([b for b in P.g.B if b.startswith('tail')]): P.rot(b,14*S(w-.4-i*.9)-6,0,4*S(w-i))
def d_attack(P,t):
    k=keys(t,[(0,0),(.45,-1),(.62,1),(.8,.6),(1,0)]); P.root=V((0,-.14*max(0,-k)+.12*max(0,k),-.05-.16*max(0,-k))); P.rootq=q(9*k)
    [qleg(P,n,(0,0,0),0,FP if n[0]=='f' else HP) for n in('fR','fL','bR','bL')]; P.rot('chest',-8*k,0,0); P.rot('neck',14*k,0,0); P.rot('head',10*k+4*S(t*40)*max(0,-k),0,5*S(t*46)*max(0,-k)); P.rot('jaw',-8-32*max(0,k),0,0); tail(P,t,2)
def d_pain(P,t): d_idle(P,0); a=S(t*PI); P.root+=V((.05*a,-.06*a,-.05*a)); P.rot('chest',0,6*a,16*a); P.rot('neck',10*a,0,20*a); P.rot('jaw',-22*a,0,0)
def d_death(P,t):
    k=ease(t/.62); H=P.g.h['hips'].z; P.root=V((.28*k,0,keys(t,[(0,0),(.3,-.22*H),(.62,.20-H),(.72,.25-H),(1,.2-H)]))); P.rootq=q(0,keys(t,[(0,0),(.3,16),(.62,88),(.72,80),(1,86)]),6*k)
    for i,n in enumerate(('fR','fL','bR','bL')): b=S(min(1,t/.6)*PI); s_=1 if n[0]=='f' else -1; P.rot(n+'_a',(14+12*i%30)*k+30*b*s_,0,0); P.rot(n+'_b',-(18+9*i)*k*s_-30*b*s_,0,0); P.rot(n+'_c',14*k,0,0)
    P.rot('neck',-22*k,0,10*k); P.rot('head',-12*k,0,0); P.rot('jaw',-24*k,0,0); [P.rot(b,-8*k,0,-14*k) for b in P.g.B if b.startswith('tail')]
# ---------- паучок
def legs8(P): return sorted({b[:-2] for b in P.g.B if b.startswith('leg')})
def m_legs(P,fn):
    g=P.g
    for i,n in enumerate(legs8(P)): a,b=n+'_a',n+'_b'; T=g.t[b]+V(fn(i,n)); d=(g.h[b]-g.h[a]); P.ik(a,b,T,V((d.x*.4,d.y*.4,1)))
def m_idle(P,t): P.root=V((0,0,.012*S(t*TAU)-.01)); P.rot('head',3*S(t*TAU),0,6*S(t*TAU+1)); m_legs(P,lambda i,n:(0,0,.02*max(0,S(t*TAU+i*1.9))**8)); P.rot('fang',8*S(2*t*TAU),0,0)
def m_gait(P,t,s,l,bob):
    P.root=V((0,0,bob*abs(S(2*t*TAU)))); P.rootq=q(0,3*S(t*TAU),2.5*S(t*TAU)); 
    def f(i,n): R=n[3]=='R'; k=int(n[4]); y,z,_=stride(t+(.5 if (k%2)^R else 0)+k*.04,s,l,.5); return (0,y,z)
    m_legs(P,f); P.rot('fang',10*S(3*t*TAU),0,0)
def m_walk(P,t): m_gait(P,t,.20,.055,.007)
def m_run(P,t): m_gait(P,t,.32,.085,.012)
def m_leap(P,t):
    k=keys(t,[(0,0),(.12,-1),(.3,1),(1,1)]); P.root=V((0,0,-.05*max(0,-k)+.04*max(0,k))); P.rootq=q(20*max(0,k))
    m_legs(P,lambda i,n:(0,(.20 if int(n[4])<2 else -.16)*max(0,k),(.24 if int(n[4])<2 else .05)*max(0,k))); P.rot('fang',36*max(0,k),0,0)
def m_attack(P,t):
    k=keys(t,[(0,0),(.3,-1),(.5,1),(1,0)]); P.root=V((0,.10*k,.02*max(0,-k))); P.rootq=q(14*max(0,-k)-9*max(0,k)); m_legs(P,lambda i,n:(0,.12*max(0,k) if int(n[4])==0 else 0,.16*max(0,-k) if int(n[4])==0 else 0)); P.rot('fang',30*max(0,-k)-14*max(0,k),0,0)
def m_pain(P,t): a=S(t*PI); P.root=V((0,-.04*a,.03*a)); P.rootq=q(9*a,7*a,0); m_legs(P,lambda i,n:(0,0,.04*a*(i%2)))
def m_death(P,t):
    k=ease(t/.5); P.root=V((0,0,.22*S(min(1,t/.5)*PI)-(P.g.h['body'].z-.10)*k)); P.rootq=q(0,178*k,0)
    for i,n in enumerate(legs8(P)): sx=1 if n[3]=='R' else -1; c=ease((t-.25)/.6); tw=6*S(t*30+i)*(1-t); P.rot(n+'_a',0,-sx*(34*c)+tw,0); P.rot(n+'_b',0,sx*(58*c)-tw,0)
# ---------- дрон
def o_idle(P,t): P.rot('rot_R',0,0,-360*7*t); P.rot('rot_L',0,0,360*7*t); P.rot('duct_R',9*S(t*TAU),0,0); P.rot('duct_L',9*S(t*TAU+PI),0,0); P.rot('gun',4*S(t*TAU+1),0,3*S(2*t*TAU)); P.rootq=q(1.5*S(t*TAU+.7),0,0)
def o_attack(P,t): k=S(t*PI)**.5; o_idle(P,0); P.rot('duct_R',-22*k,0,0); P.rot('duct_L',-22*k,0,0); P.rot('gun',-7*k,0,0); P.rootq=q(-5*k)
# ---------- босс
def tents(P,t,k=1,lift=0,sp=0):
    """кончики стоят на полу, середина гнётся за телом (FABRIK); sp>0 — вскидывает, sp<0 — вжимает наружу"""
    g=P.g; P.fk('hips'); ids=sorted({b[:4] for b in g.B if b.startswith('ten')}); n=4
    for i,nm in enumerate(ids):
        R=[g.h[f'{nm}_{j}'] for j in range(n)]+[g.t[f'{nm}_{n-1}']]; L=[(R[j+1]-R[j]).length for j in range(n)]; p0=P.p['hips']+P.q['hips']@(R[0]-g.h['hips']); D=p0-R[0]
        d=V((R[4].x,R[4].y,0)).normalized(); l=V((-d.y,d.x,0)); T=[p0]
        for j in range(1,n+1):
            w=j/n; T.append(R[j]+D*(1-w)*.9+l*(k*.15*w*S(t*TAU-j*1.15+i*1.7))+V((0,0,1))*(k*.055*w*(1+S(t*TAU-j*.95+i*2.3))+max(0,sp)*.045*w*(.55+.45*S(t*TAU+i*2.1)))+d*(k*.05*S(t*TAU+i*1.3)*w-min(0,sp)*.045*w-max(0,sp)*.012*w))
        end=T[n].copy()
        for _ in range(8):
            T[n]=end.copy()
            for j in range(n-1,-1,-1): T[j]=T[j+1]+(T[j]-T[j+1]).normalized()*L[j]
            T[0]=p0.copy()
            for j in range(n):
                T[j+1]=T[j]+(T[j+1]-T[j]).normalized()*L[j]
                m=(.30,.22,.14,.05)[j]
                if T[j+1].z<m: T[j+1].z=m
        for j in range(n): P.aim(f'{nm}_{j}',T[j+1]-T[j])
def b_arms(P,R,L):
    for sd,sx,(a,b_,e,h) in (('R',1,R),('L',-1,L)): P.rot('uarm_'+sd,a,sx*b_,0); P.rot('farm_'+sd,e,0,0); P.rot('hand_'+sd,h,0,0)
def f_idle(P,t): P.root=V((0,0,.10*S(t*TAU))); P.rot('spine',3*S(t*TAU+.5),0,3*S(t*TAU)); P.rot('chest',3*S(t*TAU),0,0); P.rot('neck',4*S(t*TAU+1),0,0); P.rot('head',3*S(t*TAU+2),4*S(t*TAU),7*S(t*TAU)); w=S(t*TAU); b_arms(P,(4+5*w,-2+4*w,20+6*w,-10),(8-5*w,-2-4*w,24-6*w,-10)); tents(P,t)
def f_slam(P,t):
    k=keys(t,[(0,0),(.4,-1),(.56,1),(.74,.85),(1,0)]); P.root=V((0,.25*max(0,k),.30*max(0,-k)-.45*max(0,k))); P.rot('spine',12*max(0,-k)-22*max(0,k),0,0); P.rot('chest',12*max(0,-k)-22*max(0,k),0,0); P.rot('head',10*k,0,0); a=keys(t,[(0,16),(.4,158),(.56,48),(.74,42),(1,16)]); e=keys(t,[(0,22),(.4,46),(.56,8),(1,22)]); b_arms(P,(a,8,e,10*k),(a,8,e,10*k)); tents(P,t,1,0,-6*k)
def f_volley(P,t): k=keys(t,[(0,0),(.25,1),(.8,1),(1,0)]); P.root=V((0,0,.12*k)); P.rot('chest',10*k,0,0); P.rot('head',-6*k,0,0); w=S(t*TAU*3)*7*k; b_arms(P,(16+54*k+w,-10-40*k,22+30*k,24*k),(16+54*k-w,-10-40*k,22+30*k,24*k)); tents(P,t,1.4,0,5*k)
def f_beam(P,t): P.root=V((0,0,.05*S(t*TAU))); P.rot('chest',-9,0,0); P.rot('neck',-8,0,0); P.rot('head',-3,0,2*S(t*TAU*2)); w=3*S(t*TAU*2); b_arms(P,(44+w,-30,64,20),(44-w,-30,64,20)); tents(P,t,1.2,0,3)
def f_stun(P,t): P.root=V((.04*S(t*TAU*2),0,-1.05+.04*S(t*TAU))); P.rot('spine',-20+2*S(t*TAU*2),0,0); P.rot('chest',-22,5*S(t*TAU),0); P.rot('neck',-12,0,0); P.rot('head',-18+5*S(t*TAU*2),0,9*S(t*TAU)); b_arms(P,(34+5*S(t*TAU),4,30,-14),(28-5*S(t*TAU),4,36,-14)); tents(P,t,1.8,0,16)
def f_roar(P,t): k=keys(t,[(0,0),(.25,1),(.8,1),(1,0)]); P.root=V((0,0,.35*k)); P.rot('spine',10*k,0,0); P.rot('chest',14*k,0,0); P.rot('neck',14*k,0,0); P.rot('head',10*k,0,6*S(t*50)*k); b_arms(P,(20*k+16,-46*k,22+16*k,16*k),(20*k+16,-46*k,22+16*k,16*k)); tents(P,t*2%1,1.8,0,9*k)
def f_death(P,t): k=ease(t/.8); P.root=V((0,-.3*k,-1.9*k)); P.rot('spine',-24*k+10*S(t*30)*(1-t),0,8*k); P.rot('chest',-30*k,10*k,0); P.rot('neck',-24*k,0,0); P.rot('head',-26*k,16*k,0); b_arms(P,(40*k+16,14*k,34*k+22,0),(20*k+16,10*k,50*k+22,0)); tents(P,t,1.6*(1-k)+.2,0,30*k)
# ---------- «Привратник»: выход из портала, прыжок, удар, добыча, рёв, гибель. Кромка кольца — радиус 4.65 м, центр на высоте 2.7 от начала координат сцены
def tents_air(P,t,drag=(0,0,0),k=1,cl=.5):
    """щупальца в воздухе: висят, тянутся за телом (drag на кончике) и извиваются"""
    g=P.g; P.fk('hips'); ids=sorted({b[:4] for b in g.B if b.startswith('ten')}); n=4; dr=V(drag)
    for i,nm in enumerate(ids):
        R=[g.h[f'{nm}_{j}'] for j in range(n)]+[g.t[f'{nm}_{n-1}']]; L=[(R[j+1]-R[j]).length for j in range(n)]; p=P.p['hips']+P.q['hips']@(R[0]-g.h['hips']); d=V((R[4].x,R[4].y,0)).normalized(); l=V((-d.y,d.x,0))
        for j in range(n):
            w=(j+1)/n; v=(R[j+1]-R[j]); v=V((v.x*cl,v.y*cl,-abs(v.z)-.25*L[j]))+dr*w*(.7+.5*S(i*2.1))+l*(k*.42*w*S(t*TAU*2-j*1.1+i*1.9))+d*(k*.30*w*S(t*TAU*2-j*.9+i*2.7)); v=v.normalized()*L[j]; P.aim(f'{nm}_{j}',v); p=p+v
def claw_to(P,sd,T,H,pole=(1,-.6,-.3)):
    """кисть sd в точку T, пальцы вдоль H"""
    sx=1 if sd=='R' else -1; P.ik('uarm_'+sd,'farm_'+sd,V(T),V((pole[0]*sx,pole[1],pole[2]))); P.aim('hand_'+sd,V(H))
def lp(a,b,k): return tuple(x+(y-x)*k for x,y in zip(a,b))
def f_emerge(P,t):
    s=t*6.0; Y=keys(s,[(0,-3.6),(1.0,-3.0),(2.1,-2.2),(3.0,-1.4),(4.1,.20),(4.7,.40),(5.4,-.10),(6.0,0)]); Z=keys(s,[(0,-.3),(1.0,-.1),(2.1,0),(3.2,-.35),(4.1,.15),(4.7,.2),(5.4,-.45),(6,-.5)]); X=keys(s,[(0,.1),(1.0,.55),(1.6,.45),(2.1,-.40),(2.9,0),(6,0)])
    pull=keys(s,[(2.2,0),(2.6,1),(3.7,1),(4.2,0)]); P.root=V((X+.03*pull*S(s*31),Y,Z+.03*pull*S(s*27))); P.rootq=q(0,keys(s,[(0,0),(1.0,7),(2.1,-7),(2.9,0),(6,0)]),0)
    a=keys(s,[(0,-14),(1.0,-20),(2.1,-22),(3.2,-46),(4.1,-6),(4.7,16),(5.4,-26),(6,-34)]); P.rot('spine',a*.45,0,keys(s,[(1.0,-8),(2.1,8),(2.9,0)])); P.rot('chest',a*.55,0,0)
    h=keys(s,[(0,-6),(3.2,-16),(4.1,22),(4.7,8),(5.4,24),(6,30)]); P.rot('neck',h*.5,0,0); P.rot('head',h*.5,0,keys(s,[(3.9,0),(4.35,16),(4.8,-16),(5.2,0)])+3*S(s*3))
    for sd,sx,t0 in (('R',1,.55),('L',-1,1.55)):
        an=math.radians(34 if sd=='R' else 30); o=V((sx*C(an),0,S(an))); rim=V((0,.62,2.7))+o*4.72; H=(o*.62+V((0,.62,-.30))).normalized(); G=rim-H*.80
        k=ease((s-t0)/.42); fr=P.root+V((sx*1.5,.9,3.9+.2*S(s*2))); w=S(max(0,min(1,(s-t0)/.42))*PI); T=fr.lerp(G,k)+V((0,1.1*w,.35*w)); claw_to(P,sd,T,V((sx*.3,.9,-.3)).lerp(H,k),(1,-.5,-.55))
    tents_air(P,t*3,(0,-.55-.5*pull,-.05),1.0,.62)
def f_jump(P,t):
    k=ease(t/.5); P.root=V((0,0,-.5*(1-k))); a=keys(t,[(0,-34),(.45,20),(1,4)]); P.rot('spine',a*.5,0,0); P.rot('chest',a*.5,0,0); P.rot('neck',10*(1-t),0,0); P.rot('head',keys(t,[(0,18),(1,-14)]),0,0)
    for sd,sx in (('R',1),('L',-1)): claw_to(P,sd,lp((sx*3.2,.2,4.9),(sx*1.7,.5,6.4),k),lp((sx*.6,.6,-.3),(sx*.1,.35,.9),k),(1,-.8,.2))
    tents_air(P,t,(0,-1.0*S(t*PI),.9*ease((t-.35)/.5)),1.2,.8)
def f_land(P,t):
    s=t*2.4; k=keys(s,[(0,.55),(.10,1),(.75,.92),(1.7,.12),(2.4,0)]); P.root=V((0,.35*k,-1.30*k+.05*S(s*3))); P.rot('spine',-30*k,0,0); P.rot('chest',-26*k,0,0); hk=keys(s,[(0,-10),(.10,-24),(.7,-20),(1.25,34),(2.4,2)]); P.rot('neck',hk*.5,0,0); P.rot('head',hk*.5,0,0)
    u=ease((s-.85)/.95)
    for sd,sx in (('R',1),('L',-1)):
        G=(sx*1.75,2.15,.62); T=lp((sx*1.7,.9,6.2),G,ease(s/.10)); claw_to(P,sd,lp(T,(sx*2.35,.35,2.25),u),lp((sx*.10,.55,-.85),(sx*.05,.5,-.85),u),(1,-.7,.6))
    tents(P,t,.8,0,-9*k)
def f_lift(P,t):
    s=t*4.2; ln=keys(s,[(0,0),(.55,1),(.8,1),(1.5,-.15),(2.7,-.2),(3.05,-.5),(3.25,.55),(4.2,0)]); P.root=V((.15*ln,.35*max(ln,0),-.75*max(ln,0))); P.rot('spine',-24*ln,0,keys(s,[(0,0),(.55,6),(1.5,-8),(2.9,-24),(3.25,20),(4.2,0)])); P.rot('chest',-20*ln,0,keys(s,[(0,0),(1.5,-6),(2.9,-16),(3.25,18),(4.2,0)]))
    P.rot('neck',keys(s,[(0,0),(.55,-6),(1.5,6),(2.6,-6),(3.2,4),(4.2,0)]),0,0); P.rot('head',keys(s,[(0,0),(.55,-10),(1.5,4),(2.4,-14),(3.2,6),(4.2,0)]),keys(s,[(1.4,0),(2.0,16),(2.5,16),(2.9,0)]),keys(s,[(0,0),(.55,-14),(1.5,-26),(2.6,-26),(3.2,0)]))
    T=keys(s,[(0,(2.35,.35,2.25)),(.55,(1.15,2.35,1.05)),(.8,(1.15,2.35,1.05)),(1.55,(1.05,2.00,4.55)),(2.55,(.85,1.75,4.70)),(2.95,(2.2,-.7,5.2)),(3.22,(.5,2.35,4.5)),(3.5,(-.1,2.1,3.0)),(4.2,(2.35,.35,2.25))]); H=keys(s,[(0,(.05,.5,-.85)),(.55,(-.05,.45,-.9)),(.8,(-.05,.45,-.9)),(1.55,(-.25,.85,.35)),(2.55,(-.35,.85,.35)),(2.95,(.4,-.2,.9)),(3.22,(-.1,1,.1)),(3.5,(-.3,.7,-.6)),(4.2,(.05,.5,-.85))]); claw_to(P,'R',T,H,(1,-.7,-.1))
    w=S(s*1.5); claw_to(P,'L',(-2.45-.1*w,.2+.2*max(ln,0),2.3+.1*w),(-.15,.5,-.8),(1,-.7,.2)); tents(P,t*1.5%1,1.1,0,2)
def f_howl(P,t):
    s=t*3.6; c=keys(s,[(0,0),(.55,1),(.85,0)]); k=keys(s,[(.55,0),(.85,1),(2.9,1),(3.6,0)]); j=k*S(s*47); P.root=V((.02*j,.45*k-.25*c,.32*k-.55*c)); P.rot('spine',-22*c+6*k,0,2*S(s*2.3)*k); P.rot('chest',-24*c+15*k+.8*j,0,0); P.rot('neck',-18*c-14*k,0,3*S(s*2.6)*k); P.rot('head',-14*c+24*k+1.2*j,0,5*S(s*2.6)*k+1.0*j)
    for sd,sx in (('R',1),('L',-1)):
        w=.10*S(s*3.1+sx)*k; A=(sx*2.35,.35,2.25); T=lp(lp(A,(sx*.75,1.5,3.7),c),(sx*2.95,.95,4.35+w),k); H=lp(lp((sx*.05,.5,-.85),(-sx*.55,.6,.5),c),(sx*.55,.75,.45),k); claw_to(P,sd,T,H,(1,-.9,-.55))
    tents(P,t*2.5%1,1.7*k+.6,0,13*k)
def f_drag(P,t):
    s=t*2.6; u=.06*S(s*19); P.root=V((u,.55,-1.15+.05*S(s*13))); P.rootq=q(-16,0,6*S(s*2.4)); P.rot('spine',-20,0,6*S(s*2.4)); P.rot('chest',-14+3*S(s*9),0,0); P.rot('neck',16,0,0); P.rot('head',22+4*S(s*11),0,12*S(s*3.1))
    for sd,sx,ph in (('R',1,0),('L',-1,PI)): a=S(s*4.8+ph); claw_to(P,sd,(sx*(1.35+.12*a),2.55+.55*a,.50+.40*max(0,C(s*4.8+ph))),(sx*.08,.75,-.60),(1,-.3,.9))
    tents(P,t*2%1,1.5,0,10)

# ---------- скат: крыло поднимается поворотом вокруг оси Y (право −, лево +), отводится назад вокруг Z
def wing(P,up,up2=None,back=0,back2=0,tw=0):
    up2=up if up2 is None else up2
    for sd,k in (('R',1),('L',-1)): P.rot('wing_%s_a'%sd,tw,-up*k,-back*k); P.rot('wing_%s_b'%sd,tw*1.3,-up2*k,-back2*k)
def stail(P,t,x=7,z=5,b=0):
    for i in (1,2,3): P.rot('tail%d'%i,b+x*S(t*TAU-1.0-i*.9),0,z*S(t*TAU*1-.4-i*.8))
def r_idle(P,t): a=S(t*TAU); wing(P,6+25*a,4+34*S(t*TAU-1.05),3+4*C(t*TAU),0,-7*C(t*TAU)); P.root=V((0,0,-.055*a)); P.rootq=q(3.5*C(t*TAU)); P.rot('head',-4*C(t*TAU),0,3*a); stail(P,t); v=1+.05*S(t*TAU*2); P.sc['sac']=(v,v,v)
def r_attack(P,t):
    k=keys(t,[(0,0),(.12,-.7),(.28,1),(.8,1),(1,0)]); u=max(0,k); j=S(t*TAU*9)*u; wing(P,40*max(0,-k)+16*u+1.2*j,30*max(0,-k)+6*u+2.4*j,34*u,38*u,8*max(0,-k)); P.rot('head',14*max(0,-k)-6*u,0,0); stail(P,t,3,2,9*max(0,-k)); P.rootq=q(14*max(0,-k)-4*u,0,0); v=1+.22*max(0,-k)-.1*u; P.sc['sac']=(v,v,v)
def r_spit(P,t):
    r_idle(P,(t*1.0)%1); k=keys(t,[(0,0),(.3,1),(.38,-1),(.52,.8),(.66,-1),(1,0)]); u,d=max(0,k),max(0,-k); P.rot('head',16*u-17*d,0,0); P.rootq=q(11*u-6*d); P.root=V((0,-.07*u+.09*d,0)); v=1+.30*u-.22*d; P.sc['sac']=(v,v,v)
def r_pain(P,t): a=S(t*PI); r_idle(P,0); wing(P,34*a,-20*a,12*a); P.rootq=q(-12*a,16*a,0); P.rot('head',-14*a,0,18*a); stail(P,t,4,16*a)
def r_death(P,t):
    k=ease(t/.45); tw=(1-t)**1.5*S(t*47); wing(P,46*S(min(1,t/.5)*PI)-13*k+7*tw,30*S(min(1,t/.6)*PI)-30*k+11*tw,20*k,24*k,10*k); P.rot('head',-20*k+5*tw,0,14*k); P.rot('tail1',-6*k,0,16*k); P.rot('tail2',-5*k,0,22*k+6*tw); P.rot('tail3',-4*k,0,26*k); v=1-.34*ease((t-.2)/.6); P.sc['sac']=(1+.1*k,1+.1*k,v)
