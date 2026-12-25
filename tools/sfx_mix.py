"""work/sfx/raw/*.wav (Stable Audio) + work/sfx/proc/*.wav (процедурные) → game/audio/*.wav: обрезка по началу, длина, громкость как у процедурного, слой «удара».
ACE venv. python tools/sfx_mix.py [звук …]"""
import sys,os,json,glob,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR=44100
RAW,PR,OUT=R+'/work/sfx/raw/',R+'/work/sfx/proc/',R+'/game/audio/'
pick=json.load(open(R+'/work/sfx/pick.json'))
# длина (с), доля процедурного слоя, прибавка дБ
L={'pistol':(1.1,.55,0),'shotgun':(1.8,.5,0),'pump':(.75,.35,0),'reload_pistol':(1.35,0,0),'arc':(.42,.5,0),'orb':(1.0,.4,0),'orb_hit':(1.8,.4,0),'explode':(3.4,.45,1),'blast_far':(4.6,.4,0),'swing':(.4,.3,0),'clang':(.8,.35,0),'flesh_hit':(.38,.4,0),'rifle':(.75,.4,0),
'glass_break':(1.7,.3,0),'wood_break':(1.1,.2,0),'mite_idle':(1.5,.3,0),'mite_leap':(.9,.2,0),'mite_die':(1.3,.3,0),'carrier_idle':(2.6,.2,0),'carrier_attack':(1.4,.15,1),'carrier_die':(2.6,.15,0),'hound_idle':(1.9,.3,0),'hound_charge':(1.6,.35,0),'hound_blast':(2.2,.5,0),'hound_die':(2.6,.2,0),
'spitter_idle':(1.9,.25,0),'spit':(.7,.3,0),'acid_hit':(1.3,.25,0),'spitter_die':(2.6,.2,0),'soldier_die':(1.6,.1,0),'soldier_pain':(.6,0,0),'drone_idle':(0,.4,0),'drone_shot':(.4,.5,0),'drone_die':(1.8,.4,0),'boss_roar':(4.4,.35,1),'boss_pain':(2.7,.3,0),'boss_die':(6.4,.35,0),'boss_emerge':(5.6,.4,0),'boss_shot':(1.0,.45,0),'boss_slam':(2.6,.45,1),
'shield_hit':(.6,.5,0),'portal_surge':(4.6,.4,0),'blast_door':(3.9,.3,0),'door_open':(1.4,.35,0),'turbine_start':(5.6,.35,0),'coil':(2.6,.45,0),'switch':(.7,.4,0),'step_concrete':(.32,.35,0),'step_metal':(.36,.35,0),'step_snow':(.42,.3,0),'step_tile':(.3,.35,0),'player_hurt':(.6,.25,0),'medkit':(1.2,.25,0),'mine_place':(.7,.5,0),
'amb_base':(0,.35,0),'amb_hall':(0,.35,0),'amb_cave':(0,.3,0),'amb_wind':(0,.35,0),
'skat_idle':(1.6,0,0),'skat_aim':(.9,0,0),'skat_dive':(1.1,0,0),'skat_shot':(.8,0,0),'skat_pain':(.6,0,0),'skat_die':(2.6,0,0),'whale':(7.5,0,0),'splash':(2.6,0,0),'amb_beyond':(0,0,0),'loop_heli':(0,0,0),'loop_engine':(0,0,0),'mg':(.7,0,0),'groan':(3.6,0,0),
'rifle_far':(1.9,.3,1),'reload_rifle':(1.7,0,0),'zev_big':(1.1,0,0),'zev':(.6,0,0),'zev_dry':(.8,0,0),'amb_ship':(0,0,0),'amb_sea':(0,0,0),'amb_engine':(0,0,0),'horn':(5,0,0),'heavy_step':(.45,0,0),'shield':(.7,0,0),'heavy_bash':(.9,0,0),'steam':(2.4,0,0),'cage_open':(2.4,0,0),'flood':(0,0,0),
'tent_slam':(2.2,0,1),'kraken_roar':(4.6,0,1),'kraken_pain':(2.6,0,0),'kraken_die':(5.6,0,0),'ice_crack':(2.6,0,0),'swim':(.8,0,0),'amb_town':(0,0,0),'amb_flip':(0,0,0),'flip':(3.4,0,1),'rubble':(3.6,0,0),'amb_keeper':(0,0,0),'crystal':(1.4,0,0),'amb_boiler':(0,0,0),'amb_shelter':(0,0,0),'wheel_turn':(1.9,0,0),'rocket':(1.6,0,1),'shield_up':(2.4,0,0),'drone_alert':(.8,0,0)}
def rd(p):
    a,s=sf.read(p,dtype='float32',always_2d=True); a=a.mean(1); return a if s==SR else resample_poly(a,SR,s).astype('f4')
def kw(x):  # громкость: максимум скользящего RMS 50 мс после подъёма верхов (грубый K-фильтр)
    y=sosfilt(butter(2,90,'hp',fs=SR,output='sos'),x); y=y+.6*sosfilt(butter(1,1800,'hp',fs=SR,output='sos'),y); n=int(.05*SR); c=np.convolve(y*y,np.ones(n)/n,'same') if len(y)>n else np.array([np.mean(y*y)]); return float(np.sqrt(c.max()+1e-12))
def onset(x,th=.12):
    e=np.abs(x); n=int(.003*SR); e=np.convolve(e,np.ones(n)/n,'same'); i=np.argmax(e>th*e.max()); return max(0,i-int(.004*SR))
def second(x,i0,mind=.16):  # второй удар после первого (для шагов и одиночных звуков)
    n=int(.01*SR); e=np.sqrt(np.convolve(x*x,np.ones(n)/n,'same'))[i0:]; pk=e[:int(.12*SR)].max(); k=int(mind*SR); lo=np.minimum.accumulate(e)
    for j in range(k,len(e)-1,n):
        if e[j]>.45*pk and e[j]>3.2*lo[j-1]: return i0+max(k,j-int(.02*SR))
    return None
def base(k): b=k.rsplit('_',1); return b[0] if b[-1].isdigit() else k
def loop(x,f=2.5):
    n=int(f*SR); w=np.linspace(0,1,n); h=x[:n]*np.sqrt(w)+x[-n:]*np.sqrt(1-w); return np.concatenate([h,x[n:-n]])
CAP={'rifle_far':.36,'tent_slam':.40,'kraken_roar':.42,'kraken_die':.42,'kraken_pain':.38,'flip':.40,'ice_crack':.36,'rubble':.38,'explode':.43,'shotgun':.40,'boss_roar':.42,'boss_die':.42,'boss_slam':.42,'boss_emerge':.40,'boss_pain':.36,'pistol':.30,'orb_hit':.36,'hound_blast':.38,'coil':.38,'glass_break':.34,'wood_break':.32,'portal_surge':.36,'player_hurt':.26,'soldier_pain':.28}
PROC={'shield_hit','turbine_start','drone_idle','amb_base','amb_hall'}
rep=[]
for k in (sys.argv[1:] or sorted(pick)):
    if k not in pick or base(k) not in L: print('пропуск',k); continue
    ln,mix,db=L[base(k)]; x=rd(RAW+k+'.wav'); x-=x.mean(); has=os.path.exists(PR+k+'.wav'); p=rd(PR+k+'.wav') if has else None
    x=sosfilt(butter(2,35,'hp',fs=SR,output='sos'),x).astype('f4')
    if (pick[k]['score']<.12 or k in PROC) and has: print(k,'слабая оценка — остаётся процедурный',pick[k]['score']); sf.write(OUT+k+'.wav',p,SR,subtype='PCM_16'); continue
    if ln==0:  # петля
        y=loop(x,2.5 if len(x)>10*SR else .5); q=np.sqrt(np.mean(y**2))
        if has: r=np.sqrt(np.mean(p**2)); t=np.tile(p,int(np.ceil(len(y)/len(p))))[:len(y)] if len(p)<len(y) else loop(p,min(2,len(p)/SR/4))[:len(y)]; t=np.pad(t,(0,max(0,len(y)-len(t)))) if len(t)<len(y) else t; y=y*(r/q)*(1-mix*.4)+t*mix
        else: r={'loop_heli':.13,'loop_engine':.12}.get(k,.08)
        y*=r/np.sqrt(np.mean(y**2))
        if k=='drone_idle': y=y[:int(3*SR)]; y=loop(y,.4)
    else:
        i=onset(x); e=i+int(ln*SR); s=second(x,i,.36 if base(k) in('soldier_pain','player_hurt','mite_leap','swing') else .16) if base(k) in('step_concrete','step_metal','step_snow','step_tile','pistol','shotgun','rifle','swing','clang','flesh_hit','soldier_pain','player_hurt','mite_leap','switch') else None
        if s and s<e: e=s
        y=x[i:e].copy(); fo=min(len(y)//2,int(max(.05,min(.6,ln*.3))*SR)); y[-fo:]*=np.linspace(1,0,fo)**1.6; y[:40]*=np.linspace(0,1,40)
        y/=kw(y)
        if has and mix>0:
            q=p[onset(p):]/kw(p); n=max(len(y),len(q)); z=np.zeros(n,'f4'); z[:len(y)]+=y*(1-mix*.45); z[:len(q)]+=q*mix; y=z/kw(z)
        y=y*min(kw(p) if has else .16,CAP.get(base(k),.30))*10**(db/20)
    m=np.abs(y).max()
    if m>.94: y=np.tanh(y/m*1.35)/np.tanh(1.35)*.94 if m>1.25 else y*.94/m
    sf.write(OUT+k+'.wav',y,SR,subtype='PCM_16'); rep.append((k,round(len(y)/SR,2),round(float(np.abs(y).max()),2),round(kw(y),3)))
print(len(rep),'звуков'); print('; '.join(f'{a} {b}s pk{c} rms{d}' for a,b,c,d in rep))
