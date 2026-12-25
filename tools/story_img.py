"""Картинки для story.html: python3 tools/story_img.py. Сначала story_mesh.py (Привратник до упрощения и сетка); ролик — story_clip.sh. Исходники: work/art, work/ml/in, work/shots."""
import numpy as np
from PIL import Image,ImageFilter,ImageDraw
O='shots/story/'; op=lambda f:Image.open(f)
def sv(i,n,q=82): i.convert('RGB').save(O+n+'.webp',quality=q,method=6)
# строй существ: вырезанные концепты на туманном фоне
W,H=2400,1000; y,x=np.mgrid[0:H,0:W].astype('f4'); r=np.sqrt(((x-W*.5)/(W*.56))**2+((y-H*.47)/(H*.62))**2); a=np.clip(1-r,0,1)[...,None]**1.15
bg=np.array([4,8,13.])*(1-a)+np.array([92,124,144.])*a; bg+=np.random.default_rng(3).normal(0,1.2,bg.shape); L=Image.fromarray(np.clip(bg,0,255).astype('u1')).convert('RGBA')
G=int(H*.93)
def put(n,cx,h,base=G,flip=False):
    i=op(f'work/ml/in/{n}.png').convert('RGBA'); i=i.crop(i.getchannel('A').point(lambda v:255*(v>20)).getbbox()); s=h/i.height; i=i.resize((int(i.width*s),int(h)),Image.LANCZOS)
    if flip: i=i.transpose(Image.FLIP_LEFT_RIGHT)
    X=int(cx-i.width/2); Y=int(base-h)
    if base==G: sh=Image.new('RGBA',L.size,(0,0,0,0)); ImageDraw.Draw(sh).ellipse((X+i.width*.08,G-26,X+i.width*.92,G+22),fill=(2,5,9,190)); L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    L.alpha_composite(i,(X,Y))
put('boss',1200,870); put('carrier',1690,600); put('soldier',740,600); put('hound',415,430); put('spitter',1985,480,flip=True); put('mite',985,165); put('mite',1450,135,flip=True); put('drone',560,150,base=330)
f=np.clip((y-H*.80)/(H*.20),0,1)[...,None]; A=np.asarray(L.convert('RGB')).astype('f4'); A=A*(1-f)+np.array([4,8,13.])*f; sv(Image.fromarray(A.astype('u1')),'lineup',84)
# босс: рисунок, модель, сетка, движения
c=op('work/ml/in/boss.png').convert('RGBA'); b=Image.new('RGBA',c.size,(64,64,64,255)); b.alpha_composite(c); bb=c.getchannel('A').getbbox(); m=max(bb[2]-bb[0],bb[3]-bb[1])*1.09; cx,cy=(bb[0]+bb[2])/2,(bb[1]+bb[3])/2
t=Image.new('RGB',(int(m),)*2,(64,64,64)); t.paste(b.convert('RGB'),(int(m/2-cx),int(m/2-cy))); sv(t.resize((720,720),Image.LANCZOS),'boss1')
sv(op('work/shots/boss_raw.png').resize((720,720),Image.LANCZOS),'boss2')
sv(op('work/shots/boss_wire.png').resize((720,720),Image.LANCZOS),'boss3')
s=op('work/shots/rig_s_boss.jpg').convert('RGB'); t=Image.new('RGB',(720,720))
for j,(rw,cs) in enumerate(((1,(1,2,4)),(2,(1,2,5)),(6,(2,4,6)))):
    for k,cc in enumerate(cs): t.paste(s.crop((cc*230,rw*230,cc*230+230,rw*230+230)).resize((240,240),Image.LANCZOS),(k*240,j*240))
sv(t,'boss4')
# было и стало с одной точки
P={'carrier':((640,440),(662,440)),'drone':((625,320),(640,325)),'hound':((655,480),(655,480)),'mite':((690,585),(692,600)),'soldier':((640,420),(645,440)),'spitter':((625,450),(628,480))}
for n,cc in P.items():
    for t,p,(cx,cy) in(('0',f'work/shots/e_{n}.png',cc[0]),('1',f'work/shots/site_e/e_{n}.png',cc[1])):
        i=op(p).convert('RGB'); k=i.width/1280; w,h=252,336; X=cx-w/2; Y=min(max(cy-h/2,0),720-h); sv(i.crop(tuple(int(q*k) for q in(X,Y,X+w,Y+h))).resize((420,560),Image.LANCZOS),f'e_{n}{t}',84)
for t,p in(('0','work/shots/e_mite.png'),('1','work/shots/site_e/e_mite.png')): sv(op(p).resize((1600,900),Image.LANCZOS),f'hall{t}',80)
# плакаты
i=op('work/art/poster_1.png').convert('RGB'); w=int(i.height*832/1190); x0=(i.width-w)//2; sv(i.crop((x0,0,x0+w,i.height)).resize((416,595),Image.LANCZOS),'poster0')
for k in range(1,7): sv(op(f'game/tex/decals/poster{k}.png').resize((416,595),Image.LANCZOS),f'poster{k}')
