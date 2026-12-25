"""разворачивает однострочные блоки GDScript, за которыми идёт более глубокий отступ"""
import re,sys,glob
KW=('if ','elif ','else:','for ','while ','func ','static func ','match ')
def scan(s):
    """позиции ';' верхнего уровня и первого ':' заголовка"""
    q=None; d=0; semi=[]; col=None; i=0; com=len(s)
    while i<len(s):
        c=s[i]
        if q:
            if c=='\\': i+=2; continue
            if c==q: q=None
        elif c in '"\'': q=c
        elif c=='#': com=i; break
        elif c in '([{': d+=1
        elif c in ')]}': d-=1
        elif c==';' and d==0: semi.append(i)
        elif c==':' and d==0 and col is None and s[i:i+2]!=':=':
            rest=s[:i]
            if not (rest.startswith(('var ','const ')) ): col=i
        i+=1
    return semi,col,com
def ind(l): return len(l)-len(l.lstrip('\t'))
def header(s): return s.startswith(KW) or s in('else:',)
def split_first(s):
    semi,col,com=scan(s)
    return s[:semi[0]].strip(),s[semi[0]+1:].strip() if semi else (s,None)
def expand(s,n):
    """строка без отступа → список строк"""
    out=[]
    while s:
        if header(s):
            semi,col,com=scan(s); body=s[col+1:].strip()
            out.append('\t'*n+s[:col+1])
            if body and not body.startswith('#'): out+=expand(body,n+1)
            return out
        semi,_,com=scan(s)
        if semi: out.append('\t'*n+s[:semi[0]].strip()); s=s[semi[0]+1:].strip()
        else: out.append('\t'*n+s); s=''
    return out
def run(f):
    L=open(f).read().split('\n'); ch=0; again=True
    while again:
        again=False; o=[]
        for i,l in enumerate(L):
            j=i+1
            while j<len(L) and not L[j].strip(): j+=1
            s=l.strip(); n=ind(l)
            if s and not s.startswith('#') and j<len(L) and ind(L[j])>n and not s.endswith((':','\\',',','(','[','{')) and not L[j].strip().startswith('#'):
                semi,col,com=scan(s)
                # лямбда или перенос скобок — пропустить
                t=re.sub(r'"[^"]*"','',s)
                if t.count('(')==t.count(')') and t.count('[')==t.count(']') and t.count('{')==t.count('}') and 'func():' not in s[-8:]:
                    e=expand(s,n)
                    if len(e)>1: o+=e; ch+=1; again=True; continue
            if s.startswith(('if ','elif ')) and j<len(L) and ind(L[j])==n and L[j].strip().startswith(('else:','elif ')) and not s.endswith(':'):
                e=expand(s,n)
                # тело содержит вложенный if → разворачиваем, чтобы else относился к внешнему
                if any(x.strip().startswith('if ') for x in e[1:]): o+=e; ch+=1; again=True; print('   else:',f,i+1,s[:90]); continue
            o.append(l)
        L=o
    if ch: open(f,'w').write('\n'.join(L))
    return ch
for f in sys.argv[1:] or glob.glob('game/scripts/*.gd'):
    c=run(f)
    if c: print(f,c)
