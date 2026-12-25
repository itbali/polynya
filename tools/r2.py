# tools/r2.py [--check] — заливает work/parts/*.bin в хранилище R2 «polynya»: только новые куски, 6 сразу, с повтором.
# Ключ лежит вне проекта: ~/.config/secrets/r2-polynya.json {"account":…,"id":…,"secret":…} (права 600). Доступ у ключа только к этому хранилищу.
import os,sys,json,hmac,hashlib,datetime,http.client,ssl,re,time,concurrent.futures as cf
K=json.load(open(os.path.expanduser('~/.config/secrets/r2-polynya.json'))); H=K['account']+'.r2.cloudflarestorage.com'; B='polynya'; D='work/parts'
ctx=ssl.create_default_context(cafile='/etc/ssl/cert.pem')
def req(m,key='',q='',body=b'',hd={}):
    t=datetime.datetime.now(datetime.timezone.utc); a=t.strftime('%Y%m%dT%H%M%SZ'); d=a[:8]; ph=hashlib.sha256(body).hexdigest(); h={'host':H,'x-amz-content-sha256':ph,'x-amz-date':a,**hd}; n=sorted(h); p=f'/{B}' + (f'/{key}' if key else '')
    cr='\n'.join([m,p,q,*[f'{k}:{h[k]}' for k in n],'',';'.join(n),ph]); sc=f'{d}/auto/s3/aws4_request'; s='\n'.join(['AWS4-HMAC-SHA256',a,sc,hashlib.sha256(cr.encode()).hexdigest()]); k=('AWS4'+K['secret']).encode()
    for x in (d,'auto','s3','aws4_request'): k=hmac.new(k,x.encode(),hashlib.sha256).digest()
    h['authorization']=f"AWS4-HMAC-SHA256 Credential={K['id']}/{sc}, SignedHeaders={';'.join(n)}, Signature={hmac.new(k,s.encode(),hashlib.sha256).hexdigest()}"
    c=http.client.HTTPSConnection(H,context=ctx,timeout=180); c.request(m,p+('?'+q if q else ''),body=body or None,headers={k:v for k,v in h.items() if k!='host'}); r=c.getresponse(); b=r.read(); c.close(); return r.status,b
def listing():
    o={}; tok=''
    while True:
        q='&'.join(sorted(['list-type=2','max-keys=1000']+(['continuation-token='+__import__('urllib.parse').parse.quote(tok,safe='')] if tok else []))); s,b=req('GET',q=q); b=b.decode()
        if s!=200: sys.exit(f'R2 ответил {s}: '+re.sub(r'<[^>]+>',' ',b)[:200])
        for k,z in re.findall(r'<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>',b,re.S): o[k]=int(z)
        m=re.search(r'<NextContinuationToken>([^<]+)<',b)
        if not m: return o
        tok=m[1]
have=listing(); loc={n:os.path.getsize(f'{D}/{n}') for n in os.listdir(D) if n.endswith('.bin')}; todo=[n for n in loc if have.get(n)!=loc[n]]
print(f'в R2 {len(have)} кусков, {sum(have.values())/1e6:.0f} МБ; надо залить {len(todo)}, {sum(loc[n] for n in todo)/1e6:.0f} МБ',flush=True)
if '--check' in sys.argv: sys.exit()
def put(n):
    d=open(f'{D}/{n}','rb').read()
    for i in range(5):
        try:
            s,b=req('PUT',n,body=d,hd={'content-type':'application/octet-stream','cache-control':'public, max-age=31536000, immutable'})
            if s==200: return len(d)
            e=f'{s} '+re.sub(r'<[^>]+>',' ',b.decode(errors='ignore'))[:160]
        except Exception as x: e=repr(x)
        time.sleep(2*(i+1))
    raise SystemExit(f'{n}: {e}')
t=time.time(); done=0
with cf.ThreadPoolExecutor(6) as ex:
    for z in ex.map(put,todo): done+=z; print(f'\r{done/1e6:.0f} МБ, {done/1e6/(time.time()-t):.1f} МБ/с',end='',flush=True)
print(); have=listing(); bad=[n for n in loc if have.get(n)!=loc[n]]; print('в R2 всё на месте' if not bad else f'НЕ ДОЛИЛОСЬ {len(bad)}'); sys.exit(bool(bad))
