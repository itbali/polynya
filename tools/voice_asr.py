"""Проверка дублей без ушей: распознанный текст (Parakeet), высота голоса, тишина по краям."""
import sys,importlib.util,numpy as np,re,difflib,os
sp=importlib.util.spec_from_file_location('pk',os.path.expanduser('~/Projects/YT/tts-models/asr/parakeet.py')); pk=importlib.util.module_from_spec(sp); sp.loader.exec_module(pk)
def hear(p):
    x=pk.decode(p); x=np.concatenate([np.zeros(4000,'f4'),x,np.zeros(8000,'f4')]); r=pk.recognizer(4); s=r.create_stream(); s.accept_waveform(16000,x); r.decode_stream(s); return s.result.text.strip()
def norm(t): return re.sub(r'[^а-я0-9 ]','',re.sub(r'<[^>]*>','',t).lower().replace('ё','е').replace('-',' ')).split()
def match(a,b): return difflib.SequenceMatcher(None,''.join(norm(a)),''.join(norm(b))).ratio()
def f0(p):
    x=pk.decode(p); v=[]
    for i in range(0,len(x)-1024,512):
        w=x[i:i+1024]*np.hanning(1024)
        if (w**2).mean()<1e-5: continue
        c=np.fft.irfft(np.abs(np.fft.rfft(w,4096))**2)[:400]; k=40+int(np.argmax(c[40:260]))
        if c[k]>.45*c[0]: v.append(16000/k)
    return (np.median(v),np.percentile(v,10),np.percentile(v,90)) if v else (0,0,0)
if __name__=='__main__':
    for p in sys.argv[1:]: print(os.path.basename(p),'F0 %.0f (%.0f–%.0f)'%f0(p),'|',hear(p)[:420])
