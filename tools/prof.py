# blender -b --factory-startup -P tools/prof.py -- town zt — сколько граней даёт каждая функция модуля и сколько пропсов каждого вида
import sys,os,types,collections
sys.path.insert(0,'work/scripts'); a=sys.argv[sys.argv.index('--')+1:]; m=__import__(a[0]); C=collections.Counter(); N=collections.Counter(); st=[]
def wrap(n,f):
    def g(*q,**k):
        Z=next((x for x in q if hasattr(x,'b') and hasattr(x,'cols')),None)
        if Z is None: return f(*q,**k)
        t=len(Z.b.f); st.append(0); r=f(*q,**k); d=len(Z.b.f)-t; inner=st.pop(); C[n]+=d-inner; N[n]+=1
        if st: st[-1]+=d
        return r
    return g
for n,f in list(vars(m).items()):
    if isinstance(f,types.FunctionType): setattr(m,n,wrap(n,f))
Z=getattr(m,a[1])(); print('ВСЕГО граней',len(Z.b.f),'пропсов',len(Z.props))
for n,c in C.most_common(18): print('%8d  %5d× %s'%(c,N[n],n))
print(collections.Counter(p['name'] for p in Z.props).most_common(60))
