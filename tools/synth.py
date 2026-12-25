"""процедурные звуки: numpy → wav 44.1k моно"""
import numpy as np,wave,os
from scipy.signal import butter,sosfilt
SR=44100; O='game/audio/'; R=np.random.default_rng(5)
def t(d): return np.arange(int(SR*d))/SR
def n(d): return R.standard_normal(int(SR*d))
def f(x,lo=None,hi=None,o=2):
    if lo and hi: s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif lo: s=butter(o,lo,'high',fs=SR,output='sos')
    else: s=butter(o,hi,'low',fs=SR,output='sos')
    return sosfilt(s,x)
def env(d,a=.002,k=8.): x=t(d); return np.minimum(1,x/a)*np.exp(-k*x)
def sw(d,f0,f1,p=1.,k=None): x=t(d); fr=f0+(f1-f0)*(x/d)**p; return np.sin(2*np.pi*np.cumsum(fr)/SR)
def mix(*a): L=max(len(x) for x in a); o=np.zeros(L); [o.__setitem__(slice(0,len(x)),o[:len(x)]+x) for x in a]; return o
def at(x,d): return np.concatenate([np.zeros(int(SR*d)),x])
def rev(x,d=.5,w=.25):
    ir=n(d)*np.exp(-6*t(d)/d); ir=f(ir,200,5000); L=len(x)+len(ir); y=np.fft.irfft(np.fft.rfft(x,L)*np.fft.rfft(ir,L),L); y/=max(1e-9,np.abs(y).max()); z=np.zeros(L); z[:len(x)]=x; return z/max(1e-9,np.abs(x).max())+y*w
def sat(x,g): return np.tanh(x*g)/np.tanh(g)
def save(name,x,peak=.85):
    x=np.nan_to_num(x); x=x/max(1e-9,np.abs(x).max())*peak; k=min(len(x)//2,220); x[-k:]*=np.linspace(1,0,k)
    with wave.open(O+name+'.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes())
def gun(low,body,d,cr=1.):
    x=mix(sat(f(n(d),hi=body)*env(d,.0005,16/d*.4),3),sw(d,low*3,low,.4)*env(d,.001,18/d*.35)*1.2,f(n(.03),2500)*env(.03,.0002,120)*cr); return rev(x,.7,.35)
def voice(d,f0,f1,form=(500,1300,2600),rough=.5,k=3.,vib=8.):
    x=t(d); fr=f0+(f1-f0)*(x/d); fr=fr*(1+.06*np.sin(2*np.pi*vib*x)+.10*rough*f(n(d),hi=60)*6); ph=np.cumsum(fr)/SR; s=2*(ph%1)-1; s=s+rough*n(d)*.5; o=sum(f(s,a*.8,a*1.25)*g for a,g in zip(form,(1,.7,.4))); return sat(o/np.abs(o).max()*np.minimum(1,x/.02)*np.exp(-k*x),2.5)
def ring(d,fs,k=6.): x=t(d); return sum(np.sin(2*np.pi*q*x+i)*np.exp(-k*(1+i*.35)*x)/(1+i*.4) for i,q in enumerate(fs))
S={}
for i in(1,2,3):
    S[f'pistol_{i}']=gun(70+4*i,5200,.32); S[f'rifle_{i}']=gun(95+6*i,6500,.2,1.3); S[f'step_metal_{i}']=mix(ring(.22,(310+i*30,720+i*45,1500),22),f(n(.12),300,3000)*env(.12,.002,40)*1.2); S[f'step_concrete_{i}']=mix(f(n(.16),120,1800+i*200)*env(.16,.003,38),sw(.09,120,60)*env(.09,.002,40)*.6); S[f'step_snow_{i}']=f(n(.24),700,5200)*env(.24,.03,16)*(1+.6*np.sign(f(n(.24),hi=90))); S[f'step_tile_{i}']=mix(f(n(.1),900,6000)*env(.1,.0008,60),sw(.08,190,90)*env(.08,.001,50)*.8)
    S[f'ric_{i}']=mix(sw(.4,3800-i*400,1500,.6)*env(.4,.001,11)*.5,f(n(.06),2000)*env(.06,.0004,70)); S[f'hit_metal_{i}']=mix(ring(.35,(620+i*80,1430,2700,4100),16),f(n(.05),1500)*env(.05,.0003,90)); S[f'hit_concrete_{i}']=f(n(.22),200,4200)*env(.22,.0006,30); S[f'flesh_hit_{i}']=mix(f(n(.2),100,900)*env(.2,.002,24),sw(.14,150,50)*env(.14,.001,26),f(n(.12),900,3500)*env(.12,.02,34)*.35)
    S[f'mite_pain_{i}']=voice(.2,900+90*i,520,(1200,2600,4200),.6,10,24); S[f'carrier_pain_{i}']=voice(.42,150+14*i,95,(480,1100,2400),.8,5); S[f'hound_pain_{i}']=voice(.4,300+30*i,170,(700,1500,2900),.7,6); S[f'spitter_pain_{i}']=voice(.5,110+12*i,70,(330,900,2100),.9,4,14); S[f'soldier_pain_{i}']=voice(.28,190+20*i,120,(620,1250,2600),.45,8,5); S[f'clang_{i}']=mix(ring(.5,(410+i*40,980,1890,3300),10),f(n(.05),800)*env(.05,.0004,70)); S[f'arc_{i}']=f(n(.12),900,9000)*env(.12,.001,18)*(np.sign(np.sin(2*np.pi*(97+i*9)*t(.12)))*.5+.6)
    S[f'spark_{i}']=mix(*[at(f(n(.02),2500)*env(.02,.0003,160),R.random()*.2) for _ in range(9)]); S[f'swing_{i}']=f(n(.26),300+i*60,2200)*np.sin(np.pi*t(.26)/.26)**3; S[f'player_hurt_{i}']=mix(voice(.3,175+15*i,120,(600,1100,2500),.4,7,5),sw(.15,110,45)*env(.15,.001,18))
S['shotgun']=gun(48,3800,.55,1.3); S['explode']=rev(mix(sat(f(n(1.4),hi=1400)*env(1.4,.001,3.2),4),sw(1.1,95,24,.5)*env(1.1,.002,3)*1.6),1.6,.5); S['blast_far']=rev(mix(f(n(3),hi=320)*env(3,.02,1.4),sw(2.6,60,18)*env(2.6,.01,1.4)*1.5),2.2,.5)
S['hit_glass']=ring(.3,(2900,4300,5700,7300),20); S['glass_break']=mix(*[at(ring(.5,(2200+R.random()*5000,4000+R.random()*5000),14)*R.random(),R.random()*.35) for _ in range(26)],f(n(.4),2500)*env(.4,.001,9)); S['hit_snow']=f(n(.15),500,4000)*env(.15,.002,34); S['hit_wood']=mix(ring(.16,(240,530,890),34),f(n(.06),400,3000)*env(.06,.001,60)); S['wood_break']=mix(*[at(mix(ring(.14,(200+R.random()*300,600),30),f(n(.06),500,4000)*env(.06,.001,50)),R.random()*.25) for _ in range(10)])
S['unlock']=mix(ring(.1,(1200,),30),at(ring(.25,(1800,),14),.1),f(n(.05),800,4000)*env(.05,.001,60)); S['door_open']=mix(f(n(.9),150,1400)*np.sin(np.pi*t(.9)/.9)**.7*.5,sw(.9,70,110)*np.sin(np.pi*t(.9)/.9),at(ring(.3,(180,420,900),14),.8)); S['blast_door']=rev(mix(f(n(2.4),60,700)*np.minimum(1,t(2.4)/.1)*np.exp(-.5*t(2.4)),sw(2.4,42,55)*.8,at(ring(.8,(90,210,470),6)*2,2.1)),1.2,.4)
S['button']=mix(ring(.05,(900,),70),at(ring(.16,(1400,2100),22),.05)); S['turbine_start']=mix(sw(4,30,240,1.5)*np.minimum(1,t(4)/1.5)*.7,f(n(4),200,2400)*(t(4)/4)**2*.4)*np.minimum(1,(4-t(4))/1.2); S['charge']=mix(sw(.35,500,900)*env(.35,.01,6),f(n(.35),2000)*env(.35,.02,9)*.2)
for k,(a,b,fo,d) in dict(mite_die=(1000,250,(1100,2500,4000),.5),carrier_die=(170,60,(450,1000,2300),1.1),hound_die=(340,90,(650,1500,2800),.9),spitter_die=(120,38,(300,800,2000),1.4),soldier_die=(210,90,(600,1200,2500),.6),mite_leap=(700,1300,(1400,2900,4400),.35),carrier_attack=(120,230,(520,1300,2500),.6),hound_charge=(200,620,(700,1600,3000),.8),mite_idle=(1300,1100,(1600,3000,4600),.3),carrier_idle=(95,75,(420,900,2200),1.3),hound_idle=(210,160,(600,1300,2700),.7),spitter_idle=(70,60,(280,700,1900),1.2),soldier_idle=(150,140,(600,1100,2400),.2),boss_roar=(75,42,(220,560,1500),2.6),boss_pain=(130,55,(260,700,1700),1.7),boss_die=(110,24,(230,560,1500),4.2),boss_emerge=(28,90,(180,420,1200),3.4)).items(): S[k]=rev(voice(d,a,b,fo,.8,2.2/d,9),.8,.35 if 'boss' in k else .15)
S['hound_blast']=rev(mix(sw(.7,220,40)*env(.7,.001,6),f(n(.6),hi=900)*env(.6,.001,8)),.9,.4); S['spit']=mix(f(n(.25),300,2600)*env(.25,.02,14),sw(.2,260,90)*env(.2,.005,14)); S['acid_hit']=f(n(.7),1500,8000)*env(.7,.002,5); S['soldier_grenade']=ring(.12,(1500,2600),30); S['drone_pain']=ring(.2,(1500,2700,3900),22); S['drone_die']=mix(sw(.7,1400,120)*env(.7,.001,4),f(n(.5),1000)*env(.5,.001,8)); S['drone_idle']=sw(.4,520,540)*np.sin(np.pi*t(.4)/.4)*.4; S['drone_aim']=np.sign(np.sin(2*np.pi*1250*t(.3)))*(np.sin(2*np.pi*14*t(.3))>0)*.4; S['drone_shot']=mix(sw(.25,2300,300,.4)*env(.25,.001,14),f(n(.1),1000)*env(.1,.001,40)*.4)
S['flashlight']=ring(.05,(1800,3100),80); S['medkit']=mix(f(n(.5),2000,7000)*env(.5,.05,7)*.5,at(ring(.4,(660,990),8),.12)); S['battery']=mix(sw(.4,300,1200)*env(.4,.01,5),at(ring(.3,(1320,),9),.3)); S['ammo']=mix(ring(.12,(1900,3300),30),at(ring(.12,(1500,2700),30),.08)); S['weapon']=mix(f(n(.08),900,5000)*env(.08,.001,40),at(ring(.2,(700,1500,2600),18),.09)); S['switch']=f(n(.12),500,3500)*env(.12,.02,24)
S['player_die']=rev(mix(voice(1.0,170,60,(560,1050,2400),.6,3,4),sw(1,80,30)*env(1,.01,3)),.8,.3); S['land']=mix(sw(.2,130,45)*env(.2,.002,18),f(n(.15),200,1500)*env(.15,.002,26)*.6); S['jump']=f(n(.15),300,1500)*env(.15,.02,20)
S['reload_pistol']=mix(ring(.08,(1300,2400),40),at(f(n(.1),500,3000)*env(.1,.002,40),.35),at(mix(ring(.12,(900,2100),30),f(n(.05),800)*env(.05,.001,60)),.75),at(mix(ring(.1,(1600,2900),30),f(n(.04),1500)*env(.04,.001,80)),1.05)); S['reload_shotgun']=mix(ring(.08,(700,1500),36),f(n(.09),500,3000)*env(.09,.002,40)); S['pump']=mix(mix(f(n(.09),600,4200)*env(.09,.002,36),ring(.1,(620,1300),30)),at(mix(f(n(.09),700,5000)*env(.09,.002,36),ring(.12,(820,1700),26)),.15)); S['empty']=ring(.04,(2100,3600),90)
S['orb']=mix(sw(.5,180,760)*env(.5,.01,5),f(n(.4),1200,7000)*env(.4,.002,9)*.5); S['orb_hit']=rev(mix(sw(.4,900,90)*env(.4,.001,7),f(n(.3),900)*env(.3,.001,12)*.6),.6,.35); S['throw']=f(n(.2),300,1500)*np.sin(np.pi*t(.2)/.2)**2; S['mine_place']=mix(ring(.12,(500,1100),26),at(ring(.12,(2000,),18),.2),at(ring(.2,(2600,),14),.36))
S['coil']=rev(mix(f(n(1.1),500,9000)*env(1.1,.001,3)*(np.sign(np.sin(2*np.pi*50*t(1.1)))*.4+.7),sw(1.1,120,40)*env(1.1,.001,3)),1.4,.5); S['shield_hit']=ring(.25,(880,1320,2210),16); S['boss_shot']=mix(sw(.45,700,120)*env(.45,.004,7),f(n(.3),300,2400)*env(.3,.01,10)*.4); S['boss_slam']=rev(mix(sw(1.1,110,22,.5)*env(1.1,.001,3.5)*1.5,f(n(.9),hi=1100)*env(.9,.001,6)),1.4,.5); S['boss_charge']=sw(.14,400,900)*env(.14,.01,8); S['boss_beam']=mix(np.sign(np.sin(2*np.pi*88*t(.26)))*.4,f(n(.26),900,6000)*.4)*np.sin(np.pi*t(.26)/.26)**.5; S['portal_surge']=rev(mix(sw(2.6,40,320,2)*np.minimum(1,t(2.6))*.8,f(n(2.6),200,3000)*(t(2.6)/2.6)**2*.7),1.6,.5)
S['ui']=ring(.08,(1200,1800),40); S['ui_h']=ring(.04,(2200,),70); S['kill']=mix(ring(.08,(1500,),40),at(ring(.12,(2100,),24),.06))
def loop(x,c=.8): k=int(SR*c); w=np.linspace(0,1,k); y=x[:-k].copy(); y[:k]=y[:k]*w+x[-k:]*(1-w); return y
def drone(d,fs,nz=(80,400),na=.4): x=t(d); return sum(np.sin(2*np.pi*q*x+R.random()*6)*(.6+.4*np.sin(2*np.pi*(.05+.03*i)*x+i)) for i,q in enumerate(fs))/len(fs)+f(n(d),*nz)*na*(.7+.3*np.sin(2*np.pi*.08*x))
S['amb_base']=loop(drone(20.8,(50,75,100.4),(90,600),.5)); S['amb_hall']=loop(drone(20.8,(36,54,72.3,108),(60,900),.7)); S['amb_cave']=loop(drone(20.8,(41,61.5),(250,1200),.9)*.9+f(n(20.8),500,900)*(.4+.35*np.sin(2*np.pi*.09*t(20.8)))); S['amb_wind']=loop(f(n(20.8),200,900)*(.6+.4*np.sin(2*np.pi*.11*t(20.8)))+f(n(20.8),1400,2600)*.35*(.5+.5*np.sin(2*np.pi*.07*t(20.8)+1)))
os.makedirs(O,exist_ok=True)
import sys
for k,v in S.items(): save(k,v,.5 if k.startswith(('amb','step')) else .85)
print(len(S),'звуков')
