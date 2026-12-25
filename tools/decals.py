"""Наклейки, шум, знаки, пятна → game/tex/decals, game/tex/noise.png, hazard"""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,random,os,math
R='game/tex/decals/'; F='game/fonts/'; rng=np.random.default_rng(5); random.seed(5)
def fnt(n,s,w=None):
    f=ImageFont.truetype(F+n,s)
    if w:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f
def fbm(n,oct=6,base=4,per=.55,seed=0):
    r=np.random.default_rng(seed); o=np.zeros((n,n)); a=1; t=0
    for k in range(oct):
        g=base*2**k
        if g>n: break
        m=r.random((g,g)); m=np.pad(m,1,mode='wrap'); im=Image.fromarray((m*255).astype('uint8')).resize((int(n*(g+2)/g),)*2,Image.BICUBIC); s=int(n/g); o+=a*np.asarray(im,dtype=float)[s:s+n,s:s+n]/255; t+=a; a*=per
    return o/t
def norm(a): a=(a-a.min())/(a.max()-a.min()); return a
N=512; ch=[norm(fbm(N,7,4,.55,s)) for s in (1,2,3)]; Image.fromarray((np.dstack(ch)*255).astype('uint8')).save('game/tex/noise.png')
def wear(im,amt=.35,seed=1,scr=60):
    a=np.asarray(im.convert('RGBA'),dtype=float).copy(); h,w=a.shape[:2]; n=norm(fbm(1024,7,6,.7,seed))[:h,:w] if max(h,w)<=1024 else np.asarray(Image.fromarray((norm(fbm(1024,7,6,.7,seed))*255).astype('uint8')).resize((w,h)))/255.
    m=np.clip((n-amt)*9,0,1); a[...,3]*=.25+.75*m; g=norm(fbm(1024,5,3,.5,seed+9)); g=np.asarray(Image.fromarray((g*255).astype('uint8')).resize((w,h)))/255.; a[...,:3]*=(.62+.45*g)[...,None]
    im=Image.fromarray(np.clip(a,0,255).astype('uint8')); d=ImageDraw.Draw(im)
    for _ in range(scr): x,y=random.random()*w,random.random()*h; an=random.random()*6; L=random.random()*w*.06; d.line([x,y,x+math.cos(an)*L,y+math.sin(an)*L],fill=(0,0,0,0),width=1)
    return im
def sign(name,txt,w=1024,h=256,bg=(28,62,92),fg=(235,232,220),font='PTN.ttf',stripe=None,sub=None,amt=.33):
    im=Image.new('RGBA',(w,h),(*bg,255)); d=ImageDraw.Draw(im); m=int(h*.05); d.rectangle([m,m,w-m,h-m],outline=(*fg,255),width=max(2,h//42)); s=int(h*(.62 if not sub else .46)); f=fnt(font,s)
    while d.textlength(txt,font=f)>w*.9: s-=2; f=fnt(font,s)
    d.text((w/2,h*(.5 if not sub else .38)),txt,font=f,fill=(*fg,255),anchor='mm')
    if sub:
        s2=int(h*.22); f2=fnt(font,s2)
        while d.textlength(sub,font=f2)>w*.86: s2-=1; f2=fnt(font,s2)
        d.text((w/2,h*.75),sub,font=f2,fill=(*fg,255),anchor='mm')
    wear(im,amt,sum(map(ord,name))).save(R+name+'.png')
Y=((214,170,40),(20,20,18)); RD=((150,28,20),(240,235,225)); GR=((30,82,58),(235,235,220))
sign('sign_charger','ЗАРЯДКА КОСТЮМА',1280,240,(24,58,96),amt=.22); sign('sign_z0','ПОСТ ОБСЛУЖИВАНИЯ 9',1024,236); sign('sign_z1','СЕКТОР Б  →  ЛАБОРАТОРИЯ 2',1024,256); sign('sign_z2','ЛАБОРАТОРИЯ 2',1024,256,sub='ИССЛЕДОВАНИЕ ОБРАЗЦОВ · ДОПУСК «СИНИЙ»'); sign('sign_z3','СЕРВИСНЫЙ ТОННЕЛЬ',1024,256,*Y); sign('sign_z4','МАШИННЫЙ ЗАЛ',2048,512,(40,66,58),sub='ТУРБОАГРЕГАТЫ  ТГ-1 · ТГ-2 · ТГ-3'); sign('sign_z5','СКЛАД № 5',1600,400,(110,34,26),sub='МАТЕРИАЛЬНО-ТЕХНИЧЕСКОЕ СНАБЖЕНИЕ'); sign('sign_z6','ЛЕДЯНОЙ МОСТ',1024,512,*Y,sub='НЕ ЗАДЕРЖИВАТЬСЯ · −41 °C'); sign('sign_z7','ПОРТАЛЬНЫЙ ЗАЛ · ДОПУСК «КРАСНЫЙ»',1400,216,*RD); sign('sign_z8','ОБЪЕКТ «ПОЛЫНЬЯ»',1536,256,*RD); sign('sign_main','ОБЪЕКТ «ПОЛЫНЬЯ»  ·  АРКТИКА-9',2048,292,(120,28,22)); sign('sign_exit5','СКЛАД № 5  ◄',1300,250,*GR); sign('sign_arrow_lab','ЛАБОРАТОРИЯ 2  ▲',1024,256,*GR); sign('sign_cryo','КАМЕРА СОДЕРЖАНИЯ А',1280,200,*Y)
for k,t in (('sign_r1','АРХИВ'),('sign_r2','ДОЗИМЕТРИСТ'),('sign_r3','КЛАДОВАЯ'),('sign_r4','ВЕНТИЛЯЦИЯ'),('sign_r5','ОПЕРАТОРСКАЯ')): sign(k,t,700,220,(225,222,205),(30,32,34),amt=.28)
for i in range(1,5):
    im=Image.new('RGBA',(256,256),(0,0,0,0)); d=ImageDraw.Draw(im); d.ellipse([10,10,246,246],outline=(240,235,215,255),width=16); d.text((128,124),str(i),font=fnt('PTN.ttf',180),fill=(240,235,215,255),anchor='mm'); wear(im,.3,i).save(R+f'num{i}.png')
def tri(name,draw,txt):
    im=Image.new('RGBA',(512,512),(0,0,0,0)); d=ImageDraw.Draw(im); d.polygon([(256,20),(500,440),(12,440)],fill=(20,20,18,255)); d.polygon([(256,58),(466,420),(46,420)],fill=(222,178,40,255)); draw(d); d.text((256,474),txt,font=fnt('PTN.ttf',56),fill=(222,178,40,255),anchor='mm'); wear(im,.3,len(txt)).save(R+name+'.png')
def bio(d):
    for a in range(3): t=math.radians(a*120-90); x,y=256+62*math.cos(t),310+62*math.sin(t); d.ellipse([x-56,y-56,x+56,y+56],outline=(20,20,18,255),width=17)
    d.ellipse([232,286,280,334],fill=(20,20,18,255))
def cold(d):
    for a in range(6): t=math.radians(a*60); d.line([256,310,256+100*math.cos(t),310+100*math.sin(t)],fill=(20,20,18,255),width=15); [d.line([256+62*math.cos(t),310+62*math.sin(t),256+62*math.cos(t)+34*math.cos(t+s),310+62*math.sin(t)+34*math.sin(t+s)],fill=(20,20,18,255),width=11) for s in(.8,-.8)]
tri('sign_bio',bio,'БИООПАСНО'); tri('sign_cold',cold,'ХОЛОД')
# пятна
def blob(name,n,thr,col,var,edge=5,seed=0,radial=1.0,sx=1,alpha=1.0,streak=False):
    f=norm(fbm(n,7,3,.55,seed)); y,x=np.mgrid[0:n,0:n]/n*2-1; r=np.sqrt((x*sx)**2+y**2); 
    if streak: f=norm(np.asarray(Image.fromarray((norm(np.random.default_rng(seed).random((8,n//8)))*255).astype('uint8')).resize((n,n),Image.BICUBIC),dtype=float)*.7+f*90); 
    v=f*(1.25)-r*radial*.62; m=np.clip((v-thr)*edge,0,1); g=norm(fbm(n,6,8,.6,seed+3)); c=np.array(col)[None,None,:]*(1-var+2*var*g)[...,None]; a=np.dstack([np.clip(c,0,255),m*255*alpha]); Image.fromarray(a.astype('uint8')).save(R+name+'.png')
blob('blood_pool',512,.24,(62,5,4),.35,14,11); blob('grime_floor',512,.05,(18,16,13),.4,1.6,12,.8,1,.7); blob('oil',512,.2,(9,8,8),.4,4,13,.9,1,.88); blob('scorch',512,.08,(8,7,7),.5,2.2,14,1,1,.92); blob('grime1',512,.1,(24,21,15),.5,1.5,15,.65,1,.75); blob('blood_wall',512,.27,(66,6,4),.3,12,16,.9)
def leak():
    n=512; f=np.random.default_rng(3).random(64); s=np.asarray(Image.fromarray((f[None]*255).astype('uint8')).resize((n,1),Image.BICUBIC),dtype=float)[0]/255; y=np.linspace(0,1,n)[:,None]; L=.2+.85*s[None]**1.5; m=np.clip((L-y)/L*1.5,0,1)*np.clip((s[None]-.3)*2.2,0,1); w=norm(fbm(n,6,6,.6,8)); x=np.linspace(-1,1,n)[None]; m=m*(1-x**4)*(.6+.6*w); a=np.dstack([np.full((n,n),52.)*(.6+.8*w),np.full((n,n),33.)*(.6+.8*w),np.full((n,n),16.)*(.6+.8*w),np.clip(m,0,1)*210]); Image.fromarray(a.astype('uint8')).save(R+'leak1.png')
leak()
def drag():
    n=512; f=norm(fbm(n,6,4,.6,21)); s=norm(np.asarray(Image.fromarray((np.random.default_rng(5).random((4,48))*255).astype('uint8')).resize((n,n),Image.BICUBIC),dtype=float)); y,x=np.mgrid[0:n,0:n]/n*2-1; m=np.clip((s*.8+f*.5-.62-np.abs(x)*.55-np.clip(np.abs(y)-.75,0,1)*2)*5,0,1); a=np.dstack([np.full((n,n),58.)*(.6+.6*f),np.full((n,n),5.),np.full((n,n),4.),m*235]); Image.fromarray(a.astype('uint8')).save(R+'blood_drag.png')
drag()
def growth():
    n=512; f=norm(fbm(n,7,5,.6,31)); r=1-np.abs(norm(fbm(n,6,5,.55,32))*2-1); y,x=np.mgrid[0:n,0:n]/n*2-1; d=np.sqrt(x*x+y*y); v=np.clip((r-.80)*9,0,1); m=np.clip((f*.6+.55-d)*3,0,1); a=np.dstack([20+v*60,34+v*170,44+v*215,m*(120+135*v)*.9]); Image.fromarray(np.clip(a,0,255).astype('uint8')).save(R+'growth.png')
growth()
a=np.zeros((512,512,4)); f=norm(fbm(512,6,3,.5,41)); y,x=np.mgrid[0:512,0:512]/512*2-1; a[...,:3]=(10,13,15); a[...,3]=np.clip((f-.42+.2*(1-np.maximum(abs(x),abs(y))))*7,0,1)*np.clip((1-np.maximum(abs(x),abs(y)))*6,0,1)*170; Image.fromarray(a.astype('uint8')).save(R+'water.png')
im=Image.new('RGBA',(1024,64),(28,28,26,255)); d=ImageDraw.Draw(im); [d.polygon([(x,64),(x+32,64),(x+64,0),(x+32,0)],fill=(210,162,30,255)) for x in range(-64,1088,64)]; wear(im,.36,77).save(R+'hazard_floor.png')
im=Image.new('RGB',(512,512),(30,30,28)); d=ImageDraw.Draw(im); [d.polygon([(x,512),(x+128,512),(x+640,0),(x+512,0)],fill=(205,155,30)) for x in range(-768,768,256)]; g=norm(fbm(512,7,5,.6,55)); im=Image.fromarray((np.asarray(im)*(.45+.7*g)[...,None]).clip(0,255).astype('uint8')); im.save('game/tex/pbr/hazard_diff.jpg',quality=92); Image.new('RGB',(16,16),(128,128,255)).save('game/tex/pbr/hazard_nor.jpg'); Image.fromarray(np.dstack([np.full((512,512),255),(110+110*g),np.full((512,512),30)]).astype('uint8')).save('game/tex/pbr/hazard_arm.jpg')
# плакаты-заготовки (позже заменю на рисованные)
P=[('poster1','НАДЕНЬ «ПАНЦИРЬ»!','БЕЗ КОСТЮМА — НИ ШАГУ',(150,34,26)),('poster2','ТИШЕ!','ЛЁД СЛУШАЕТ',(24,60,88)),('poster3','НЕ ТРОГАЙ КРИСТАЛЛ','СООБЩИ ДЕЖУРНОМУ',(34,84,62)),('poster4','ПРОВЕРЬ ШЛЮЗ','ТЕПЛО — ЭТО ЖИЗНЬ',(176,110,30)),('poster5','ОБРАЗЕЦ НЕ ДРУГ','РАБОТАЙ В ПЕРЧАТКАХ',(60,60,70)),('poster6','СМЕНА №9','ВПЕРЁД — ЗА ГРАНЬ!',(140,40,30))]
for i,(n,a_,b_,c) in enumerate(P):
    im=Image.new('RGBA',(512,732),(226,214,184,255)); d=ImageDraw.Draw(im); d.rectangle([24,24,488,560],fill=(*c,255)); 
    for k in range(14): t=math.pi*k/13; d.polygon([(256,420),(256+900*math.cos(t+.05),420-900*math.sin(t+.05)),(256+900*math.cos(t-.05),420-900*math.sin(t-.05))],fill=tuple(min(255,int(x*1.35)) for x in c)+(255,)) if k%1==0 else 0
    d.rectangle([0,560,512,732],fill=(226,214,184,255)); d.rectangle([0,0,24,732],fill=(226,214,184,255)); d.rectangle([488,0,512,732],fill=(226,214,184,255)); d.rectangle([0,0,512,24],fill=(226,214,184,255)); d.ellipse([136,250,376,490],fill=(226,214,184,255)); d.ellipse([170,284,342,456],fill=(*c,255)); d.regular_polygon((256,370,60),5,fill=(226,214,184,255))
    s=58
    while d.textlength(a_,font=fnt('Russo.ttf',s))>470: s-=1
    d.text((256,612),a_,font=fnt('Russo.ttf',s),fill=(30,28,26,255),anchor='mm'); s=34
    while d.textlength(b_,font=fnt('PTN.ttf',s))>450: s-=1
    d.text((256,676),b_,font=fnt('PTN.ttf',s),fill=(30,28,26,255),anchor='mm'); wear(im,.12,90+i,20).save(R+n+'.png')
print(len(os.listdir(R)))
def hullname(name,txt): # имя судна белой краской: облупившиеся буквы без фона
    import numpy as np
    from PIL import ImageFilter
    w,h=1400,350; im=Image.new('L',(w,h),0); d=ImageDraw.Draw(im); f=fnt('PTN.ttf',300); d.text((w/2,h/2),txt,font=f,fill=255,anchor='mm',spacing=30); r=np.random.default_rng(4); n=np.zeros((h,w))
    for s,k in ((8,.5),(24,.35),(70,.3)): n+=k*np.asarray(Image.fromarray((r.random((h//s+2,w//s+2))*255).astype('u1')).resize((w,h),Image.BICUBIC))/255
    st=np.asarray(Image.fromarray((r.random((3,w//9))*255).astype('u1')).resize((w,h),Image.BICUBIC))/255; a=np.asarray(im)/255.*np.clip((n+.25*st-.60)*9,0,1)*.92
    o=np.zeros((h,w,4),'u1'); o[...,:3]=(214,208,196); o[...,3]=(a*255).astype('u1'); Image.fromarray(o).save(R+name+'.png')
hullname('sign_vega','ВЕГА')
