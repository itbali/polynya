"""Выбранные дубли Gemini (work/voice_gem/pick.json) → обрезка, 48 кГц, рация/лента/костюм из voice.py, громкость → game/audio/*.mp3
python3 tools/voice_master.py [реплика …]"""
import sys,os,json,re,subprocess,types,numpy as np
from concurrent.futures import ThreadPoolExecutor as P
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from voice_lines import L
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; W=R+'work/voice_gem/'
s=open(R+'tools/voice.py').read(); s=s[s.index('SP={'):s.index("if __name__")]; ns={'np':np}; exec(s,ns); fx=ns['fx']; SR=48000
K={'vera':'V','observer':'N','suit':'K','misha':'M','gavrilov':'U','rudneva':'W','sold_a':'A','sold_b':'B'}
LIVE={'c_ship2','c_vera1','c_vera2','c_vera3','c_vera4','c_town1','c_town2'} # говорят рядом, а не по рации
LIVE|={'c5_vera1','c5_vera2','c5_vera3','c5_vera4','c5_vera9','v_z_who','v_z_go','v_p_hello','v_p_more','v_p_done','v_d_hello','v_d_lad'}
LIVE|={'c6_stay3','c6_fall','c6_choice','c6_stay1','c6_stay2','c6_stay4','c6_go1','c6_go2','c6_go3'}
HORN={'v_r_suit','v_o_lab1','v_o_lab2','c5_obs'}
K|={'captain':'U','doc':'U','zina':'M','petrovich':'M','sergei':'M'}
code=lambda n:'P' if n in LIVE else 'U' if n.startswith('v_log') and L[n][0] in ('sold_a','sold_b') else ('S' if n[0]=='c' else 'T') if L[n][0]=='sedov' else K[L[n][0]]
target=lambda n:-14.5 if n[0] in 'vc' else -15.2
def lufs(p):
    o=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr; return float(re.search(r'"input_i" : "([-\d.inf]+)"',o)[1]),float(re.search(r'"input_tp" : "([-\d.inf]+)"',o)[1])
def horn(x): # громкая связь: рупор, перегруз, эхо бетонного зала
    r=np.random.default_rng(5); X=np.fft.rfft(x,len(x)+SR); f=np.fft.rfftfreq(len(x)+SR,1/SR); H=1/(1+(330/np.maximum(f,1))**6)/(1+(f/7000)**6)*(1+1.5*np.exp(-((f-1500)/600)**2)); y=np.fft.irfft(X*H); y=np.tanh(y/np.abs(y).max()*2.6)
    t=np.arange(int(.9*SR))/SR; ir=r.standard_normal(len(t))*np.exp(-t*6.5); I=np.fft.rfft(ir); g=np.fft.rfftfreq(len(ir),1/SR); ir=np.fft.irfft(I/(1+(g/2600)**2),len(ir)); ir/=np.sqrt((ir**2).sum()); ir*=.22; ir[0]=1
    for d,a in((.031,.22),(.057,.16),(.093,.12)): ir[int(d*SR)]+=a
    n=len(y)+len(ir); z=np.fft.irfft(np.fft.rfft(y,n)*np.fft.rfft(ir,n),n)[:len(x)+int(.55*SR)]; k=int(.35*SR); z[-k:]*=np.linspace(1,0,k)**2; return z/np.abs(z).max()*.7
def near(x): # живой голос в двух шагах: чуть тела, короткое отражение от железа
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+(75/np.maximum(f,1))**4)*(1+.25*np.exp(-((f-3200)/1500)**2)); x=np.fft.irfft(X,len(x)); r=np.random.default_rng(8); t=np.arange(int(.35*SR))/SR; I=np.fft.rfft(r.standard_normal(len(t))*np.exp(-t*16)); g=np.fft.rfftfreq(len(t),1/SR); ir=np.fft.irfft(I/(1+(g/3400)**2),len(t)); ir/=np.sqrt((ir**2).sum()); ir*=.13; ir[0]=1
    n=len(x)+len(ir); z=np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(ir,n),n); return z/np.abs(z).max()*.8
def one(n):
    k=pick[n]; C=chk[f'{n}_{k}']; raw=subprocess.run(['ffmpeg','-v','error','-i',f'{W}takes/{n}_{k}.wav','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout; x=np.frombuffer(raw,'f4').astype('f8')
    x=x[int(max(0,C['a']-.03)*SR):int((C['z']+.08)*SR)].copy(); f=int(.012*SR); x[:f]*=np.linspace(0,1,f); g=int(.05*SR); x[-g:]*=np.linspace(1,0,g)
    y=horn(x) if n in HORN else near(x) if code(n)=='P' else fx(x,code(n)); t=f'{W}m_{n}.wav'; o=f'{R}game/audio/{n}.mp3'; subprocess.run(['ffmpeg','-y','-v','error','-f','f64le','-ar',str(SR),'-ac','1','-i','-',t],input=y.astype('f8').tobytes(),check=True)
    G=target(n)-lufs(t)[0]
    for _ in range(3):
        subprocess.run(['ffmpeg','-y','-v','error','-i',t,'-af',f'volume={G:.2f}dB,alimiter=limit=0.82:attack=3:release=80:level=disabled','-ar','44100','-c:a','libmp3lame','-q:a','3',o],check=True); l,tp=lufs(o); e=target(n)-l
        if abs(e)<.4: break
        G+=e
    os.remove(t); return n,len(y)/SR,l,tp
if __name__=='__main__':
    pick=json.load(open(W+'pick.json')); chk=json.load(open(W+'check.json')); ns_=sys.argv[1:] or list(L)
    with P(3) as p: r=list(p.map(one,ns_))
    print(' '.join(f'{n} {d:.1f}с {l:.1f}/{tp:.1f}' for n,d,l,tp in r)); w=[n for n,d,l,tp in r if abs(l-target(n))>1 or tp>-.5]; print('вне нормы:',w)
