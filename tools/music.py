"""ACE-Step flac → бесшовные петли ogg (кроссфейд хвоста с началом), −17 LUFS"""
import sys,os,glob,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly
NOLOOP={'ending'}
def lufs(x,sr):
    s1=butter(2,1500/(sr/2),'high',output='sos'); y=x+.58*sosfilt(s1,x,axis=0); y=sosfilt(butter(2,38/(sr/2),'high',output='sos'),y,axis=0); n=int(.4*sr); P=np.array([ (y[i:i+n]**2).mean(0).sum() for i in range(0,len(y)-n,n//2)]); L=-.691+10*np.log10(P+1e-12); g=L[L>-70]; m=-.691+10*np.log10((10**((g+.691)/10)).mean()); g=g[g>m-10]; return -.691+10*np.log10((10**((g+.691)/10)).mean())
for p in [f'work/music/{n}.flac' for n in sys.argv[1:]] or sorted(glob.glob('work/music/*.flac')):
    n=os.path.basename(p)[:-5]; x,sr=sf.read(p,dtype='float32'); 
    if x.ndim==1: x=np.stack([x,x],1)
    e=np.sqrt((x**2).mean(1)); w=int(.5*sr); env=np.sqrt(np.convolve(e**2,np.ones(w)/w,'same')); on=np.where(env>env.max()*.06)[0]; x=x[max(0,on[0]-sr//20):on[-1]]; env=env[max(0,on[0]-sr//20):on[-1]]
    # затухающий хвост отрезаем
    if n not in NOLOOP:
        med=np.median(env); k=len(x)-1
        while k>len(x)*.6 and env[k]<med*.55: k-=sr//10
        x=x[:k]; f=int(4*sr); t=np.linspace(0,1,f)[:,None]; head=x[:f]*np.sin(t*np.pi/2)+x[-f:]*np.cos(t*np.pi/2); x=np.concatenate([head,x[f:-f]])
    else: f=int(.02*sr); x[:f]*=np.linspace(0,1,f)[:,None]; f=int(3*sr); x[-f:]*=np.linspace(1,0,f)[:,None]
    L=lufs(x,sr); x=x*10**((-17-L)/20); pk=np.abs(x).max(); x=np.tanh(x/.95)*.95 if pk>.95 else x
    if sr==48000: x=resample_poly(x,147,160,axis=0).astype('f4'); sr=44100
    o=f'game/audio/mus_{n}.ogg'; 
    with sf.SoundFile(o,'w',sr,2,format='OGG',subtype='VORBIS',compression_level=.5) as h:
        for i in range(0,len(x),sr): h.write(x[i:i+sr])
    print(n,'%.0f c'%(len(x)/sr),'LUFS было %.1f'%L,'пик %.2f'%pk,os.path.getsize(o)//1024,'КБ',flush=True)
