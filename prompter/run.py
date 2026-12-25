#!/usr/bin/env python3
"""Суфлёр: читает сценарий/СЦЕНАРИЙ.md, показывает текст, открывает нужные сцены и пишет метки времени для монтажа.
python3 prompter/run.py [--no-open] [--mute] [--port 8061]
Сцена — /stage, только с этого компьютера. Текст — /t/<ключ>, его можно открыть и с телефона в той же сети."""
import http.server,json,os,queue,re,secrets,signal,socket,subprocess,sys,threading,time,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent; sys.path.insert(0,str(ROOT)); import serve  # раздача файлов игры — та же, что у play.command
HERE=ROOT/'prompter'; WORK=ROOT/'work/suflyor'; LOGS=ROOT/'сценарий/запись'
SCRIPT=Path(os.environ.get('SUFLYOR_SCRIPT') or ROOT/'сценарий/СЦЕНАРИЙ.md'); LOGS=Path(os.environ.get('SUFLYOR_LOGS') or LOGS)
arg=lambda n,d=None: sys.argv[sys.argv.index(n)+1] if n in sys.argv else d
PORT=int(arg('--port','8061'))

def parse(md):
    """Сценарий → шаги. Шаг: say (речь), you (своими словами), play (играй), hush (молчи)."""
    out=[]; sec=None; stage=hint=None; cam='full'; buf=[]; wait=[]
    def add(kind,text,t=0):
        out.append({'i':len(out),'sec':sec,'kind':kind,'text':text,'t':t,'stage':stage,'hint':hint,'cam':cam,'ins':wait[:]}); wait.clear()
    def flush():
        if buf: x=' '.join(buf); buf.clear(); add('say',x,round(len(re.sub(r'\[[^\]]*\]|\*','',x))/836*60))  # 836 знаков в минуту — темп ведущего в прошлых выпусках
    for l in md.split('\n'):
        l=l.strip()
        if l.startswith('>'):
            x=l[1:].strip()
            if sec and x: buf.append(x)
            else: flush()
            continue
        flush()
        if l.startswith('## '):
            x=l[3:].split(' · ')[0].strip(); sec=x if re.match(r'\d+\. |Проба',x) else None; stage=hint=None; cam='full'
        if not sec: continue
        if l.startswith('🎥'):
            cam='full' if 'крупно' in l else 'off' if 'Камеры нет' in l else 'corner'
            if cam=='full': stage=hint=None
        elif l.startswith('🖥') and (m:=re.search(r'`(?:https?://[^/`]+)?/?([^`]+)`(?:\s*—\s*(.*))?',l)): stage='/'+m[1]; hint=m[2] or ''
        elif m:=re.match(r'(🎮|⏸)\s*(\d+)\s*с\s*—\s*(.+)',l): add('play' if m[1]=='🎮' else 'hush',m[3],int(m[2]))
        elif m:=re.match(r'\*\*\[ТЫ:\s*(.+?)\]\*\*$',l): add('you',m[1])
        elif l.startswith('🎞'): (out[-1]['ins'] if out and out[-1]['sec']==sec else wait).extend(int(n) for n in re.findall(r'ВСТАВКА (\d+)',l))  # заставка раздела — к его первому шагу
    flush(); return out

class State:
    def __init__(s):
        s.lock=threading.RLock(); s.beats=parse(SCRIPT.read_text()); s.rev=1; s.i=0; s.take=1; s.n=0; s.since=time.time(); s.t0=None; s.st={'url':None,'s':'off'}; s.clients=[]; s.log=None; s.mt=SCRIPT.stat().st_mtime
    def view(s): return {'i':s.i,'take':s.take,'n':s.n,'since':int(s.since*1000),'t0':s.t0,'now':int(time.time()*1000),'rev':s.rev,'stage':s.st}
    def write(s,ev,**k):
        now=int(time.time()*1000); b=s.beats[s.i]
        if not s.log: LOGS.mkdir(parents=True,exist_ok=True); s.log=LOGS/time.strftime('%Y-%m-%d_%H%M%S.jsonl')
        with open(s.log,'a') as f: f.write(json.dumps({'t':now,'ev':ev,'i':s.i,'take':s.take,'sec':b['sec'],'kind':b['kind'],'text':b['text'],'stage':b['stage'],'cam':b['cam'],'ins':b['ins'],**k},ensure_ascii=False)+'\n')
    def push(s):
        d=json.dumps(s.view())
        for q in list(s.clients): q.put(d)
    def go(s,i,ev):
        i=max(0,min(len(s.beats)-1,i)); s.take=1 if i!=s.i else s.take+1; s.i=i; s.since=time.time(); s.t0=s.t0 or int(s.since*1000); s.write(ev)
    def cmd(s,c,local):
        with s.lock:
            k=c.get('c')
            if k=='next':
                if s.t0 is None: s.t0=int(time.time()*1000); s.since=time.time(); s.write('step')  # первое нажатие — старт с первого шага
                elif s.i<len(s.beats)-1: s.go(s.i+1,'step')
                else: s.write('end')
            elif k=='back': s.go(s.i if time.time()-s.since>1.5 or s.i==0 else s.i-1,'retake')  # сразу второй раз — на шаг назад
            elif k=='goto' and isinstance(c.get('i'),int): s.go(c['i'],'jump')
            elif k=='restart': s.n+=1; s.write('restart')
            elif k in('good','bad'): s.write(k)
            elif k=='stage' and local and c.get('s') in('off','loading','ready','live'): s.st={'url':str(c.get('url') or ''),'s':c['s']}; s.t0 and s.write('stage',status=c['s'],url=s.st['url'])
            else: return False
            s.push(); return True
    def watch(s):
        while True:
            time.sleep(1)
            try:
                m=SCRIPT.stat().st_mtime
                if m==s.mt: continue
                s.mt=m; nb=parse(SCRIPT.read_text())
                if not nb: continue
                with s.lock:
                    old=s.beats[s.i]['text']; same=[b['i'] for b in nb if b['text']==old]; s.beats=nb; s.i=min(same,key=lambda x:abs(x-s.i)) if same else min(s.i,len(nb)-1); s.rev+=1; s.push()
            except OSError: pass

def key():
    p=WORK/'key'; WORK.mkdir(parents=True,exist_ok=True)
    if not p.exists(): p.write_text(secrets.token_hex(8)); p.chmod(0o600)
    return p.read_text().strip()
def lan():
    s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    try: s.connect(('192.0.2.1',9)); return s.getsockname()[0]  # пакет не уходит: только узнаём свой адрес в сети
    except OSError: return None
    finally: s.close()
KEY=key(); IP=lan(); PHONE=f'http://{IP}:{PORT}/t/{KEY}' if IP and IP!='127.0.0.1' else ''; ST=None

class H(serve.H):
    def local(s): return s.client_address[0] in('127.0.0.1','::1')
    def out(s,body,ct='text/html; charset=utf-8',code=200):
        b=body if isinstance(body,bytes) else body.encode(); s.send_response(code); s.send_header('Content-Type',ct); s.send_header('Content-Length',str(len(b))); s.end_headers(); s.wfile.write(b)
    def api(s):
        p=s.path.split('?')[0]; a=f'/t/{KEY}'; return p[len(a):] if p==a or p.startswith(a+'/') else None
    def do_GET(s):
        a=s.api(); p=s.path.split('?')[0]
        if a=='': return s.out((HERE/'text.html').read_text())
        if a=='/beats': return s.out(json.dumps(ST.beats,ensure_ascii=False),'application/json')
        if a=='/events': return s.events()
        if not s.local(): return s.out('нет такой страницы','text/plain; charset=utf-8',404)
        if p=='/ping': return s.out('suflyor '+KEY,'text/plain')
        if p in('/','/stage'): return s.out((HERE/'stage.html').read_text().replace('__KEY__',KEY).replace('__PHONE__',PHONE))
        if p=='/qr.png' and (WORK/'qr.png').exists(): return s.out((WORK/'qr.png').read_bytes(),'image/png')
        if re.fullmatch(r'/snapshots/\w+/index\.html',p):
            f=ROOT/p[1:]
            if f.exists(): return s.out(f.read_text().replace('<head>','<head><script src="/prompter/gate.js"></script>',1))
        return super().do_GET()
    def do_HEAD(s): return super().do_HEAD() if s.local() else s.send_error(404)
    def do_POST(s):
        if s.api()!='/cmd': return s.out('',code=404)
        try: c=json.loads(s.rfile.read(min(int(s.headers.get('Content-Length') or 0),2000)))
        except ValueError: c=None
        s.out('{}','application/json',200 if isinstance(c,dict) and ST.cmd(c,s.local()) else 400)
    def events(s):
        q=queue.Queue(); s.send_response(200); s.send_header('Content-Type','text/event-stream'); s.end_headers(); ST.clients.append(q); q.put(json.dumps(ST.view()))
        try:
            while True:
                try: d=q.get(timeout=10)
                except queue.Empty: d=None
                s.wfile.write((f'data: {d}\n\n' if d else ': \n\n').encode()); s.wfile.flush()
        except OSError: pass
        finally: ST.clients.remove(q)
class S(http.server.ThreadingHTTPServer): daemon_threads=True; allow_reuse_address=True

def jxa(code): return subprocess.run(['osascript','-l','JavaScript','-e',code],capture_output=True,text=True,timeout=20).stdout.strip()
def qr():
    (WORK/'qr.png').unlink(missing_ok=True)
    if PHONE: jxa('ObjC.import("AppKit");ObjC.import("CoreImage");const f=$.CIFilter.filterWithName("CIQRCodeGenerator");f.setDefaults;f.setValueForKey($(%s).dataUsingEncoding(4),"inputMessage");const i=f.outputImage.imageByApplyingTransform($.CGAffineTransformMakeScale(8,8));const r=$.NSBitmapImageRep.alloc.initWithCIImage(i);r.representationUsingTypeProperties(4,$()).writeToFileAtomically(%s,true)'%(json.dumps(PHONE),json.dumps(str(WORK/'qr.png'))))
def screens():
    try: r=json.loads(jxa('ObjC.import("AppKit");JSON.stringify($.NSScreen.screens.js.map(s=>[s.frame.origin.x,s.frame.origin.y,s.frame.size.width,s.frame.size.height]))'))
    except ValueError: r=[[0,0,1440,900]]
    h=r[0][3]; return [(int(x),int(h-y-b),int(a),int(b)) for x,y,a,b in r]  # Chrome считает от левого верхнего угла главного экрана
def chrome(name,url,x,y,w,h):
    return subprocess.Popen(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',f'--app={url}',f'--user-data-dir={WORK/name}','--no-first-run','--no-default-browser-check','--disable-features=Translate','--autoplay-policy=no-user-gesture-required','--disable-session-crashed-bubble','--hide-crash-restore-bubble',f'--window-position={x},{y}',f'--window-size={w},{h}',*(['--mute-audio'] if '--mute' in sys.argv else [])],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def windows():
    s=screens(); a=next((q for q in s[1:]),s[0]); b=s[0]; u=f'http://127.0.0.1:{PORT}'  # сцена — на внешний монитор, текст — на экран ноутбука
    one=len(s)==1; return [chrome('stage',u+'/stage',a[0]+40,a[1]+60,min(1280,a[2]-80),min(800,a[3]-120)),chrome('text',f'{u}/t/{KEY}',b[0]+(b[2]//2 if one else 60),b[1]+50,b[2]//2 if one else b[2]-120,b[3]-120)],one
def main():
    global ST
    try: srv=S(('0.0.0.0',PORT),H)
    except OSError:
        try: up=urllib.request.urlopen(f'http://127.0.0.1:{PORT}/ping',timeout=3).read().startswith(b'suflyor')
        except OSError: up=False
        raise SystemExit('Суфлёр уже запущен: закройте прошлое окно терминала и откройте снова.' if up else f'Порт {PORT} занят другой программой.')
    ST=State(); threading.Thread(target=ST.watch,daemon=True).start(); qr(); procs=[]; signal.signal(signal.SIGTERM,lambda *a:sys.exit()); signal.signal(signal.SIGHUP,lambda *a:sys.exit())
    print(f'Суфлёр: {len(ST.beats)} шагов\nСцена (её записываем): http://127.0.0.1:{PORT}/stage\nТекст (его не записываем): http://127.0.0.1:{PORT}/t/{KEY}\nТекст на телефоне: {PHONE or "нет сети"}\nМетки: {LOGS}\nЗакрыть — Ctrl+C или закрыть это окно.',flush=True)
    if '--no-open' not in sys.argv:
        procs,one=windows()
        if one: print('\nСейчас подключён один экран: откройте текст на телефоне или подключите монитор, иначе текст попадёт в кадр.',flush=True)
    try: srv.serve_forever()
    except (KeyboardInterrupt,SystemExit): pass
    finally:
        for p in procs: p.terminate()
if __name__=='__main__': main()
