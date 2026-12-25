#!/usr/bin/env python3
"""Локальный сервер игры: python3 serve.py [порт] [--open]"""
import http.server,io,os,re,sys,webbrowser
os.chdir(os.path.dirname(os.path.abspath(__file__)))
args=[a for a in sys.argv[1:] if not a.startswith('-')]; port=int(args[0]) if args else 8060
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.wasm':'application/wasm','.pck':'application/octet-stream','.js':'text/javascript'}
    def end_headers(self): self.send_header('Cache-Control','no-cache'); super().end_headers()
    def log_message(self,*a): pass
    def send_head(self):  # отдача файла по частям: без неё Safari не играет видео и звук
        m=re.fullmatch(r'bytes=(\d*)-(\d*)',self.headers.get('Range','')); p=self.translate_path(self.path)
        if not m or not any(m.groups()) or not os.path.isfile(p): return super().send_head()
        n=os.path.getsize(p); a,b=m.groups(); lo=int(a) if a else max(0,n-int(b)); hi=min(int(b),n-1) if a and b else n-1
        if lo>hi: self.send_response(416); self.send_header('Content-Range',f'bytes */{n}'); self.send_header('Content-Length','0'); self.end_headers(); return None
        with open(p,'rb') as f: f.seek(lo); d=f.read(hi-lo+1)
        self.send_response(206); self.send_header('Content-Type',self.guess_type(p)); self.send_header('Content-Range',f'bytes {lo}-{hi}/{n}'); self.send_header('Content-Length',str(len(d))); self.send_header('Accept-Ranges','bytes'); self.end_headers(); return io.BytesIO(d)
class S(http.server.ThreadingHTTPServer): daemon_threads=True; allow_reuse_address=True
if __name__=='__main__':
    for p in range(port,port+20):
        try: s=S(('127.0.0.1',p),H); break
        except OSError: continue
    u=f'http://127.0.0.1:{p}/'; print('Игра:',u,'(Ctrl+C — остановить)',flush=True)
    if '--open' in sys.argv: webbrowser.open(u)
    try: s.serve_forever()
    except KeyboardInterrupt: pass
