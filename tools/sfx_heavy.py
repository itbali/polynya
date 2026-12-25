# Голос тяжёлого: реплики солдата ниже тоном, через динамик шлема
import soundfile as sf, numpy as np
from scipy.signal import butter,sosfilt,resample_poly
A='game/audio/'
for src,dst,k in (('soldier_pain_1','heavy_pain_1',78),('soldier_pain_2','heavy_pain_2',76),('soldier_pain_3','heavy_pain_3',80),('soldier_die','heavy_die',74),('soldier_idle','heavy_idle',80)):
    x,sr=sf.read(A+src+'.wav'); x=x if x.ndim==1 else x.mean(1); r0=np.sqrt(np.mean(x**2)); y=resample_poly(x,100,k); lo=sosfilt(butter(2,[90,620],'bp',fs=sr,output='sos'),y); hi=sosfilt(butter(3,[420,3000],'bp',fs=sr,output='sos'),y)
    d=np.tanh(hi/max(1e-6,np.abs(hi).max())*3.2)*.5*np.abs(hi).max(); z=lo*.9+hi*.5+d*.7; n=int(.011*sr); e=np.zeros(len(z)+n*6); e[:len(z)]+=z; e[n:n+len(z)]+=z*.35; e[n*3:n*3+len(z)]-=z*.18; z=e*np.r_[np.ones(len(e)-n*6),np.linspace(1,0,n*6)]
    z*=r0/np.sqrt(np.mean(z**2))*1.1; m=np.abs(z).max(); z=z*.9/m if m>.9 else z; sf.write(A+dst+'.wav',z,sr,subtype='PCM_16'); print(dst,round(len(z)/sr,2),round(float(np.abs(z).max()),2))
