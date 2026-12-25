"""гильзы, стук по стеклу → game/audio (процедурно)"""
import numpy as np,wave,os; SR=44100; R=os.path.dirname(os.path.abspath(__file__))+'/../game/audio/'
def sv(n,x,pk=.8): x=x/np.abs(x).max()*pk; w=wave.open(R+n+'.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def ping(fs,dec,L,r):
    t=np.arange(int(L*SR))/SR; y=sum(a*np.sin(2*np.pi*f*t+r.random()*6)*np.exp(-t/(dec*d)) for f,a,d in fs); y[:20]*=np.linspace(0,1,20); n=r.standard_normal(len(t))*np.exp(-t/.0012)*.5; return y+n
for i in range(3):
    r=np.random.default_rng(10+i); b=r.uniform(.94,1.07); fs=[(4150*b,1,1),(6890*b,.7,.8),(9420*b,.5,.55),(12300*b,.3,.4),(5320*b,.25,.9)]; x=np.zeros(int(.42*SR)); p=0; g=1
    for k in range(3): y=ping(fs,.030,.12,r)*g; a=int(p*SR); y=y[:len(x)-a]; x[a:a+len(y)]+=y; p+=(.085+.03*r.random())*(.72**k); g*=.42
    sv(f'casing_{i+1}',x,.55)
for i in range(2):
    r=np.random.default_rng(30+i); x=np.zeros(int(.5*SR)); p=0; g=1
    for k in range(3): y=ping([(980*(1+.05*i),1,1),(1740,.6,.7),(2620,.4,.5),(5100,.15,.6)],.022,.12,r)*g; a=int(p*SR); y=y[:len(x)-a]; x[a:a+len(y)]+=y; p+=.12*(.7**k); g*=.4
    sv(f'shell_{i+1}',x,.55)
for i in range(3):
    r=np.random.default_rng(50+i); t=np.arange(int(.55*SR))/SR; b=r.uniform(.93,1.08); y=np.sin(2*np.pi*(86*b*t+6*np.exp(-t*40)))*np.exp(-t/.07)*1.0+.45*np.sin(2*np.pi*171*b*t)*np.exp(-t/.10)+.22*np.sin(2*np.pi*412*b*t)*np.exp(-t/.13)+.10*np.sin(2*np.pi*1130*b*t)*np.exp(-t/.09); n=r.standard_normal(len(t))*np.exp(-t/.006)*.5; n=np.convolve(n,np.ones(9)/9,'same'); y=y+n; y[:12]*=np.linspace(0,1,12); sv(f'thump_{i+1}',y,.85)
