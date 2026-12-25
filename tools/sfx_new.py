"""Процедурные звуки новых глав: кристаллы-замки, глушилка, писк мин, раскрутка пулемёта → game/audio/*.wav (ACE venv)"""
import numpy as np, soundfile as sf, os
from scipy.signal import butter, sosfilt
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR=44100; rg=np.random.default_rng(9)
T=lambda s:np.arange(int(s*SR))/SR
def bp(x,a,b): return sosfilt(butter(2,[a,b],'bp',fs=SR,output='sos'),x)
def verb(x,s=1.8,k=.35):
    n=int(s*SR); h=rg.standard_normal(n)*np.exp(-np.arange(n)/SR*4.2/s*1.6); h=bp(h,180,5200); h/=np.sqrt((h**2).sum()); m=len(x)+n; y=np.fft.irfft(np.fft.rfft(x,m)*np.fft.rfft(h,m),m); return np.concatenate([x,np.zeros(n)])[:m]+y*k
def out(k,y,pk,loop=False):
    y=y/np.abs(y).max()*pk
    if not loop: n=int(.05*SR); y[-n:]*=np.linspace(1,0,n)
    sf.write(f'{R}/game/audio/{k}.wav',y.astype('f4'),SR,subtype='PCM_16'); print(k,round(len(y)/SR,2),'с, пик',pk)
def bell(t,f,d,a=1): return a*sum(np.sin(2*np.pi*f*r*t+i)*np.exp(-t*d*(1+i*.6))/(1+i*1.2) for i,r in enumerate((1,2.01,2.76,4.12,5.43)))
# замок просыпается: стеклянный подъём
t=T(2.2); y=np.zeros_like(t)
for i,f in enumerate((196,293.7,392,587.3,880)): q=int(i*.13*SR); y[q:]+=bell(t[:len(t)-q],f,2.2,.8/(1+i*.25))
ph=2*np.pi*np.cumsum(70+240*(t/2.2)**2)/SR; y+=.5*np.sin(ph)*np.sin(np.pi*t/2.2)+.25*bp(rg.standard_normal(len(t)),900,5000)*(t/2.2)**2*np.exp(-np.maximum(0,t-1.7)*9); out('lock_on',verb(y)[:int(3.4*SR)],.62)
# гул заряжающегося кристалла (бесшовная петля 4 с: целые периоды)
t=T(4); y=sum(a*np.sin(2*np.pi*f*t+p)*(1+.35*np.sin(2*np.pi*m*t+p)) for f,a,m,p in ((98,.9,.5,0),(147,.5,.75,1),(196.25,.4,1,2),(293.5,.22,1.25,.4),(587.25,.10,2,1.7),(880.5,.07,2.5,.2),(1174.5,.05,3,2.2))); y=y[:int(1.7*SR)]; y*=np.sin(np.pi*np.arange(len(y))/len(y))**1.2; out('lock_hum',y,.34,True)
# замок зажжён: удар, аккорд, волна вниз
t=T(3.2); y=sum(bell(t,f,1.1,.7/(1+i*.2)) for i,f in enumerate((146.8,220,293.7,440,659.3,987.8))); y+=1.6*np.sin(2*np.pi*np.cumsum(38+90*np.exp(-t*7))/SR)*np.exp(-t*2.1)+.7*bp(rg.standard_normal(len(t)),300,7000)*np.exp(-t*5); out('lock_done',verb(y,2.4,.5)[:int(5*SR)],.85)
# глушилка: сетевой гул и цифровой треск (петля 3 с)
t=T(3); y=.7*np.sign(np.sin(2*np.pi*50*t))*.35+.5*np.sin(2*np.pi*100*t)+.18*np.sin(2*np.pi*(1240)*t+3*np.sin(2*np.pi*8*t))*(np.sin(2*np.pi*3*t)>.2)+.12*np.sin(2*np.pi*2310*t+5*np.sin(2*np.pi*13*t))*(np.sin(2*np.pi*5*t+1)>.5); y=sosfilt(butter(2,5200,'lp',fs=SR,output='sos'),np.tile(y,2))[len(t):]; y=y[:int(1.5*SR)]; y*=np.sin(np.pi*np.arange(len(y))/len(y))**.7; out('jam_hum',y,.30,True)
# падающая мина: три коротких писка
t=T(.5); y=sum(np.sin(2*np.pi*f*t)*((t>s)&(t<s+.07))*np.minimum(1,np.minimum(np.abs(t-s),np.abs(s+.07-t))/.006) for s,f in ((0,1480),(.14,1480),(.28,1975))); out('mine_beep',y,.40)
# раскрутка пулемёта: мотор и шестерни
t=T(.95); f=60+520*(1-np.exp(-t*3.2)); p=2*np.pi*np.cumsum(f)/SR; y=(np.sin(p)+.6*np.sign(np.sin(p*2))*.5+.35*np.sin(p*5.02))*np.minimum(1,t*9)*np.minimum(1,(.95-t)*14)+.35*bp(rg.standard_normal(len(t)),1200,6000)*(.4+.6*(np.sin(p*.5)>.6))*np.minimum(1,t*4); y=sosfilt(butter(2,4200,'lp',fs=SR,output='sos'),y); out('mg_spin',y,.42)

# та сторона: гул океана над головой, ветер в рёбрах, капли (петля 26 с)
def lp(x,f): return sosfilt(butter(2,f,'lp',fs=SR,output='sos'),x)
N=30*SR; t=np.arange(N)/SR; n=rg.standard_normal(N); slow=lambda per,ph:.5+.5*np.sin(2*np.pi*t/per+ph)
y=1.5*lp(n,90)/lp(n,90).std()*(.5+.5*slow(13,0))+.42*sum(np.sin(2*np.pi*f*t+2*np.sin(2*np.pi*t/p_))*(.4+.6*slow(p_,q)) for f,p_,q in ((41,9,0),(61.6,13,1),(82.3,7.5,2),(123.1,11,3)))
w=rg.standard_normal(N); wind=np.zeros(N)
for f,p_,q in ((310,8.5,0),(520,6.1,2),(870,10.3,4)): b=bp(w,f*.93,f*1.07); wind+=b/b.std()*slow(p_,q)**2.2*(300/f)
y=y+.55*wind; dr=np.zeros(N)
for i in range(16):
    a=int(rg.uniform(.5,28)*SR); m=int(.22*SR); u=np.arange(m)/SR; f=rg.uniform(700,1700); dr[a:a+m]+=np.sin(2*np.pi*(f*u+f*2.2*u*u))*np.exp(-u*26)*rg.uniform(.4,1)
y=y/np.abs(y).max()+verb(dr,2.8,.8)[:N]*.16; F=int(4*SR); k_=np.linspace(0,1,F); z=np.concatenate([y[:F]*np.sqrt(k_)+y[-F:]*np.sqrt(1-k_),y[F:-F]]); out('amb_beyond',z,.42,True)
# ---- корабль: гул силовой установки, скрип корпуса, редкие стуки по обшивке
if __name__=='__main__':
    N=int(34*SR); t=np.arange(N)/SR; y=np.zeros(N)
    for f,a in ((49.6,.9),(50.3,.5),(99.4,.35),(74.8,.18),(149.2,.10)): y+=a*np.sin(2*np.pi*f*t+rg.uniform(0,6))*(.8+.2*np.sin(2*np.pi*t*rg.uniform(.05,.13)))
    n=rg.standard_normal(N); y+=bp(n,60,190)*2.2+bp(n,400,1400)*.10*(.7+.3*np.sin(2*np.pi*.07*t))
    cr=np.zeros(N)
    for i in range(7):  # скрип металла: медленно плывущий тон со срывами
        a=int(rg.uniform(1,27)*SR); m=int(rg.uniform(1.2,2.8)*SR); u=np.arange(m)/m; f=rg.uniform(130,320)*(1+.18*np.sin(2*np.pi*u*rg.uniform(.6,1.4))+.02*np.cumsum(rg.standard_normal(m))/np.sqrt(m)); ph=2*np.pi*np.cumsum(f)/SR; g=np.clip(np.sin(ph*.11)*3,0,1); cr[a:a+m]+=(np.sin(ph)+.5*np.sin(2.76*ph)+.3*np.sin(5.4*ph))*g*np.sin(np.pi*u)**2*rg.uniform(.3,1)
    for i in range(5):  # глухие удары льдин о борт
        a=int(rg.uniform(1,29)*SR); m=int(.9*SR); u=np.arange(m)/SR; cr[a:a+m]+=(np.sin(2*np.pi*58*u)*np.exp(-u*7)*2.2+bp(rg.standard_normal(m),180,900)*np.exp(-u*16)*1.2)*rg.uniform(.4,1)
    y=y/np.abs(y).max()+verb(cr,3.0,.9)[:N]*.20; F=int(4*SR); k_=np.linspace(0,1,F); z=np.concatenate([y[:F]*np.sqrt(k_)+y[-F:]*np.sqrt(1-k_),y[F:-F]]); out('amb_ship',z,.36,True)
