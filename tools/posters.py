"""Плакаты станции: рисунок (work/art/poster_N.png) + точная кириллица + потёртости → game/tex/decals/posterN.png"""
import numpy as np,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
F='game/fonts/'; W,H=832,1190
fnt=lambda n,s:ImageFont.truetype(F+n,s)
P=[('НАДЕНЬ «ПАНЦИРЬ»!','БЕЗ КОСТЮМА — НИ ШАГУ',(158,34,24)),('ТИШЕ!','ЛЁД СЛУШАЕТ',(24,58,92)),('НЕ ТРОГАЙ КРИСТАЛЛ','СООБЩИ ДЕЖУРНОМУ',(26,84,58)),('ПРОВЕРЬ ШЛЮЗ','ТЕПЛО — ЭТО ЖИЗНЬ',(170,92,22)),('ОБРАЗЕЦ НЕ ДРУГ','РАБОТАЙ В ПЕРЧАТКАХ',(58,46,72)),('СМЕНА № 9','ВПЕРЁД — ЗА ГРАНЬ!',(150,32,30))]
def noise(w,h,o,seed):
    r=np.random.default_rng(seed); a=np.zeros((h,w))
    for i in range(o): k=2**(i+2); a+=np.asarray(Image.fromarray((r.random((k+1,k+1))*255).astype('u1')).resize((w,h),Image.BICUBIC),float)/255*.6**i
    a-=a.min(); return a/a.max()
for i,(a,b,c) in enumerate(P,1):
    q=f'work/art/poster_{i}.png'
    if not os.path.exists(q): print('нет',q); continue
    im=Image.new('RGB',(W,H),(229,217,188)); d=ImageDraw.Draw(im); pw,ph=W-64,868; s=Image.open(q).convert('RGB'); k=max(pw/s.width,ph/s.height)*1.04; s=s.resize((int(s.width*k),int(s.height*k)),Image.LANCZOS); x=(s.width-pw)//2; y=(s.height-ph)//2; im.paste(s.crop((x,y,x+pw,y+ph)),(32,32)); d.rectangle([32,32,32+pw,32+ph],outline=c,width=5)
    z=110
    while d.textlength(a,font=fnt('Russo.ttf',z))>W-84: z-=1
    d.text((W//2,990),a,font=fnt('Russo.ttf',z),fill=c,anchor='mm'); z=58
    while d.textlength(b,font=fnt('PTN.ttf',z))>W-120: z-=1
    d.text((W//2,1088),b,font=fnt('PTN.ttf',z),fill=(38,34,30),anchor='mm'); d.rectangle([90,1140,W-90,1144],fill=c); d.text((W//2,1163),'СТАНЦИЯ «ПОЛЫНЬЯ» · ОТДЕЛ ТЕХНИКИ БЕЗОПАСНОСТИ',font=fnt('PTN.ttf',21),fill=(90,80,70),anchor='mm')
    n=noise(W,H,6,i); f=noise(W,H,8,i+40); A=np.asarray(im).astype(float); A*=(.80+.28*n)[...,None]; A=A*(1-.10*(f>.72))[...,None]+(np.array([225,214,186])*.10)*(f>.72)[...,None]
    e=np.minimum.reduce([np.arange(W)[None].repeat(H,0),np.arange(H)[:,None].repeat(W,1),W-1-np.arange(W)[None].repeat(H,0),H-1-np.arange(H)[:,None].repeat(W,1)]); A*=np.clip(.62+e/60,0,1)[...,None]
    # сгибы
    for yy in (H//3,2*H//3): A[yy-1:yy+1]*=.82; A[yy+1:yy+3]=np.minimum(255,A[yy+1:yy+3]*1.14)
    A[:,W//2-1:W//2]*=.86; al=np.clip((e-3-9*f*(n>.45))*.8,0,1); r=np.random.default_rng(i+7)
    if i%2==0: cx,cy=(W,H) if i%4==0 else (0,0); yy,xx=np.mgrid[0:H,0:W]; dd=np.hypot(xx-cx,yy-cy)+60*(f-.5); al*=np.clip((dd-95)*.4,0,1)   # оторван угол
    Image.fromarray(np.dstack([A.clip(0,255),al*255]).astype('u1')).save(f'game/tex/decals/poster{i}.png'); print('плакат',i)
