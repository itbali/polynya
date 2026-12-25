"""два недостающих звука главы 6: подъём в колодце света и третий хруст кристалла"""
import sys; sys.argv=['x']; import re
src=open('tools/synth.py').read().split('\nS={}')[0]; exec(src)
from scipy.signal import resample
def wv(p):
    with wave.open(p) as w: a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768; c=w.getnchannels(); return a.reshape(-1,c).mean(1),w.getframerate()
d=2.4; x=t(d); e=np.minimum(1,x/.5)*np.minimum(1,(d-x)/1.3)
air=f(n(d),500,2600)*e*(.35+.25*np.sin(2*np.pi*5.2*x)); low=sw(d,46,104,1.3)*e*.9
bell=sum(np.sin(2*np.pi*q*(1+.012*x)*x+i)*np.exp(-1.5*np.maximum(0,x-.12*i))*(x>.12*i)/(1+.5*i) for i,q in enumerate((523,784,1046,1568,2093)))*.45
save('well',rev(mix(low,air*.30,bell*np.minimum(1,x/.05)),1.2,.45),.42)
a,sr=wv('game/audio/crystal_2.wav'); b=resample(a,int(len(a)*1.14)); y=b*np.minimum(1,np.arange(len(b))/300.); y=mix(y/np.abs(y).max(),at(ring(1.0,(1870,2790,4120,5230),5)*.16,.07)); 
SR0=SR; SR=sr; save('crystal_3',y,.40)
