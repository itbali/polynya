"""ковры для квартир: орнамент рисуется кодом в четверти и отражается — game/tex/decals/carpet_*.png"""
import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
SS=2
def rosette(d,x,y,r,cols,n=8,rot=0):
    for q,c in zip((1.0,.72,.42),cols):
        P=[]
        for i in range(n*8):
            a=rot+i/(n*8)*2*math.pi; rr=r*q*(.72+.28*abs(math.cos(n*a/2))); P.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
        d.polygon(P,fill=c)
def leaf(d,x,y,a,L,w,c,c2=None):
    P=[(x+math.cos(a)*L*t-math.sin(a)*w*math.sin(math.pi*t**.8)*s,y+math.sin(a)*L*t+math.cos(a)*w*math.sin(math.pi*t**.8)*s) for s,T in ((1,range(0,11)),(-1,range(10,-1,-1))) for t in (q/10 for q in T)]
    d.polygon(P,fill=c)
    if c2: d.line([(x,y),(x+math.cos(a)*L*.85,y+math.sin(a)*L*.85)],fill=c2,width=max(1,int(w*.25)))
def vine(d,P,w,c): d.line(P,fill=c,width=w,joint='curve')
def medallion(d,cx,cy,A,B,k,cols,n=16):
    P=[]
    for i in range(720):
        a=i/720*2*math.pi; f=1+.075*abs(math.cos(n*a/2))-.05*(1-abs(math.cos(n*a/2)))**3; P.append((cx+math.cos(a)*A*k*f,cy+math.sin(a)*B*k*f))
    d.polygon(P,fill=cols)
def carpet(name,W,H,pal,seed=1):
    F,N,C,G,K,D=pal; w,h=W*SS,H*SS; im=Image.new('RGB',(w,h),D); d=ImageDraw.Draw(im); m=min(w,h)
    def box(i,c): d.rectangle((i,i,w-1-i,h-1-i),fill=c)
    b=m*.018; box(b,C); box(b*1.35,F); 
    t0=m*.045; box(t0,K); box(t0+m*.007,N); t1=t0+m*.115 # широкая кайма
    def along(t,step,f):
        L=w-2*t; n=max(2,round(L/step)); [f(t+L*(i+.5)/n,t,0,i) or f(t+L*(i+.5)/n,h-t,math.pi,i) for i in range(n)]
        L=h-2*t; n=max(2,round(L/step)); [f(t,t+L*(i+.5)/n,-math.pi/2,i) or f(w-t,t+L*(i+.5)/n,math.pi/2,i) for i in range(n)]
    tm=(t0+t1)/2; st=m*.105
    def bord(x,y,a,i):
        rosette(d,x,y,m*.040,(C,F,G) if i%2 else (G,N,C),8); 
        for s in (-1,1): q=a if abs(math.sin(a))<.5 else math.pi/2; leaf(d,x+math.cos(q)*s*m*.036,y+math.sin(q)*s*m*.036,q+(math.pi if s<0 else 0)+.5*s*(1 if i%2 else -1),m*.045,m*.012,K if i%2 else F,C)
    along(tm,st,bord)
    for (x,y) in ((tm,tm),(w-tm,tm),(tm,h-tm),(w-tm,h-tm)): rosette(d,x,y,m*.048,(K,F,C),8)
    box(t1,C); box(t1+m*.006,F); t2=t1+m*.040; along((t1+t2)/2,m*.040,lambda x,y,a,i:d.polygon([(x-m*.011,y),(x,y-m*.011),(x+m*.011,y),(x,y+m*.011)],fill=(C,G,N)[i%3])); box(t2,K); box(t2+m*.005,F)
    f0=t2+m*.005; fw,fh=w-2*f0,h-2*f0; cx,cy=w/2,h/2
    # поле: завитки в четверти с отражением
    q=Image.new('RGBA',(w,h),(0,0,0,0)); e=ImageDraw.Draw(q); R=np.random.default_rng(seed)
    for gx in np.arange(cx%(m*.12),w,m*.12):
        for gy in np.arange(cy%(m*.12),h,m*.12):
            ii=round((gx-cx)/(m*.12)); jj=round((gy-cy)/(m*.12))
            if (ii+jj)%2: rosette(e,gx,gy,m*.026,(C,F,G),6,.26)
            else:
                rosette(e,gx,gy,m*.018,(G,N,C),8)
                for k in range(4): a=math.pi/4+k*math.pi/2; leaf(e,gx+math.cos(a)*m*.020,gy+math.sin(a)*m*.020,a,m*.040,m*.009,N,G)
            for k in range(2): a=k*math.pi/2; P=[(gx+math.cos(a)*m*.12*t-math.sin(a)*m*.018*math.sin(t*2*math.pi)*(1 if (ii+jj)%2 else -1),gy+math.sin(a)*m*.12*t+math.cos(a)*m*.018*math.sin(t*2*math.pi)*(1 if (ii+jj)%2 else -1)) for t in (z/14 for z in range(15))]; vine(e,P,max(2,int(m*.0035)),K)
    mk=Image.new('L',(w,h),0); ImageDraw.Draw(mk).rectangle((f0,f0,w-f0,h-f0),fill=255); im.paste(q.convert('RGB'),(0,0),Image.fromarray(np.minimum(np.array(mk),np.array(q)[...,3])))
    d=ImageDraw.Draw(im)
    A,B=fw*.36,fh*.40; cl=Image.new('RGB',(w,h)); 
    # угловые четверти
    cq=Image.new('L',(w,h),0); cd=ImageDraw.Draw(cq); cc=im.copy(); c2=ImageDraw.Draw(cc)
    for sx in (0,1):
        for sy in (0,1):
            X=f0 if not sx else w-f0; Y=f0 if not sy else h-f0
            for k,c in ((1.0,C),(.965,N),(.80,K),(.77,N)): medallion(cd,X,Y,fw*.20,fh*.36,k,255) if k==1.0 else None; medallion(c2,X,Y,fw*.20,fh*.36,k,c)
            for j in range(5):
                a=(j+.5)/5*math.pi/2; a=math.pi-a if sx else a; a=-a if sy else a; rosette(c2,X+math.cos(a)*fw*.20*.58,Y+math.sin(a)*fh*.36*.58,m*.026,(C,F,G),8)
            rosette(c2,X+(-1 if sx else 1)*fw*.055,Y+(-1 if sy else 1)*fh*.10,m*.045,(G,F,C),8)
    im.paste(cc,(0,0),Image.fromarray(np.minimum(np.array(cq),np.array(mk)))); d=ImageDraw.Draw(im)
    for sx in (-1,1): # подвески
        leaf(d,cx+sx*A*1.0,cy,0 if sx>0 else math.pi,m*.12,m*.040,C); leaf(d,cx+sx*A*1.0,cy,0 if sx>0 else math.pi,m*.105,m*.030,N); rosette(d,cx+sx*(A+m*.045),cy,m*.020,(G,F,C),6)
    for k,c in ((1.0,C),(.97,N),(.86,G),(.84,N),(.64,C),(.62,F),(.36,C),(.34,K)): medallion(d,cx,cy,A,B,k,c)
    for j in range(16): a=j/16*2*math.pi; rosette(d,cx+math.cos(a)*A*.735,cy+math.sin(a)*B*.735,m*.024,(C,F,G) if j%2 else (G,K,C),8); 
    for j in range(12): a=(j+.5)/12*2*math.pi; x,y=cx+math.cos(a)*A*.49,cy+math.sin(a)*B*.49; leaf(d,x-math.cos(a)*m*.02,y-math.sin(a)*m*.02,a,m*.05,m*.014,G,C); 
    for j in range(8): a=j/8*2*math.pi; leaf(d,cx+math.cos(a)*A*.10,cy+math.sin(a)*B*.10,a,min(A,B)*.22,m*.016,C,F)
    rosette(d,cx,cy,m*.050,(C,F,G),8)
    im=im.resize((W,H),Image.LANCZOS); a=np.asarray(im).astype(float)/255
    # ворс: узлы, потёртость, выгоревшие места
    yy,xx=np.mgrid[0:H,0:W]; r=np.random.default_rng(seed); n=r.normal(0,1,(H,W)); kn=.94+.06*np.cos(xx*math.pi)*np.cos(yy*math.pi*.5)+.035*n
    s=np.asarray(Image.fromarray((r.random((max(4,H//60),max(4,W//60)))*255).astype('uint8')).resize((W,H),Image.BICUBIC)).astype(float)/255
    a=a*kn[...,None]*(.80+.32*s)[...,None]; g=a.mean(-1,keepdims=True); a=g+(a-g)*(.80+.18*s)[...,None]
    # бахрома по коротким краям
    al=np.ones((H,W)); fr=int(W*.022)
    for s_ in (0,1):
        for y in range(H):
            L=fr*(.55+.45*r.random()); on=(y//3)%2==0
            for x in range(fr):
                X=x if s_==0 else W-1-x
                if x<fr-1:
                    v=on and x>fr-L; al[y,X]=1.0 if v else 0.0
                    if v: a[y,X]=np.array([.62,.56,.45])*(.7+.4*r.random())
    out=np.dstack([np.clip(a,0,1),al]); Image.fromarray((out*255).astype('uint8'),'RGBA').save(f'game/tex/decals/{name}.png'); print(name,W,H)
c=lambda *v:tuple(v)
RED=(c(104,16,18),c(22,24,48),c(198,170,120),c(150,96,42),c(46,60,44),c(58,10,12))
GRN=(c(40,58,40),c(70,22,20),c(196,176,130),c(146,108,54),c(24,30,30),c(24,34,26))
BRN=(c(92,34,20),c(38,30,30),c(202,178,132),c(160,112,52),c(56,66,60),c(48,20,14))
if __name__=='__main__':
    carpet('carpet_wall',1024,576,RED,3); carpet('carpet_red',1024,804,RED,5); carpet('carpet_grn',1024,804,GRN,7); carpet('carpet_run',1024,402,BRN,9)
