"""Gemini TTS: общий клиент. Ключ — из переменной GEMINI_API_KEY. Журнал расходов — work/voice_gem/ledger.jsonl, потолок CAP."""
import os,json,base64,urllib.request,urllib.error,time,ssl
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/work/voice_gem/'; LG=R+'ledger.jsonl'; CAP=1.8
B='https://generativelanguage.googleapis.com/v1beta/'; CTX=ssl.create_default_context(cafile='/etc/ssl/cert.pem'); MODEL=os.environ.get('TTSM','gemini-3.8-flash-tts') # 100 запросов в день; TTSM=gemini-3.8-flash-lite-tts — отдельный лимит, те же голоса
def spent(): return sum(json.loads(l)['usd'] for l in open(LG)) if os.path.exists(LG) else 0.
def log(kind,sec,usd,**k):
    with open(LG,'a') as f: f.write(json.dumps({'t':time.strftime('%H:%M:%S'),'kind':kind,'sec':round(sec,2),'usd':round(usd,6),**k},ensure_ascii=False)+'\n')
def call(path,body=None,method=None):
    if body is not None and spent()>=CAP: raise SystemExit(f'потолок расходов ${CAP}')
    rq=urllib.request.Request(B+path,data=json.dumps(body).encode() if body is not None else None,headers={'x-goog-api-key':os.environ['GEMINI_API_KEY'],'Content-Type':'application/json'},method=method)
    for i in range(5):
        try: return json.load(urllib.request.urlopen(rq,timeout=180,context=CTX))
        except urllib.error.HTTPError as e:
            t=e.read().decode(errors='ignore')
            if e.code in(429,500,503) and i<4: time.sleep(4*2**i); continue
            raise RuntimeError(f'HTTP {e.code} {t[:500]}')
def dur(w): return max(0,(len(w)-44)/48000)
def tts(text,voice,style='',tag=''):
    c={'type':'text','text':text}
    if style: c['annotations']=[{'type':'speech_metadata','style':style}]
    d=call('interactions',{'model':MODEL,'input':[{'type':'user_input','content':[c]}],'response_format':{'type':'audio'},'generation_config':{'speech_config':[{'voice':voice}]}})
    a=[x for s in d.get('steps',[]) if s.get('type')=='model_output' for x in s.get('content',[]) if x.get('type')=='audio']
    u=d.get('usage',{}); w=base64.b64decode(a[-1]['data']) if a else b''; o=u.get('total_output_tokens') or dur(w)*25; log('tts',dur(w),o*9e-6+(u.get('total_input_tokens') or 60)*.5e-6,tag=tag,tok=o)
    if not a: raise RuntimeError('нет звука: '+json.dumps(d)[:300])
    return w
def design(name,desc,gender):
    d=call('voices',{'store':True,'voice':{'model':MODEL,'type':'prompted','display_name':name,'gender':gender,'language_code':'ru-RU','prompted':{'input':desc}}})
    v=d.get('voice',d); s=v.get('sample_audio') or d.get('sample_audio') or {}; w=base64.b64decode(s['data']) if s.get('data') else b''; log('voice',dur(w),dur(w)*25*9e-6,tag=name); return v.get('id') or v.get('name'),w
