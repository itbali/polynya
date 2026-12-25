"""быстрая процедурная музыка (для часовой версии)"""
import sys; sys.argv=['x']; exec(open('tools/synth.py').read().split("S={}")[0])
def hz(m): return 440*2**((m-69)/12)
def saw(f0,d,det=.004): x=t(d); return sum(2*((x*f0*(1+k*det)+i*.31)%1)-1 for i,k in enumerate((-1,0,1)))/3
def note(m,d,cut,k=5,a=.004): return f(saw(hz(m),d),hi=cut)*env(d,a,k)
def pad(ms,d,cut=900): x=t(d); w=np.minimum(1,x/1.6)*np.minimum(1,(d-x)/1.6); return sum(f(saw(hz(m),d,.006),hi=cut) for m in ms)/len(ms)*w
def put(o,x,s): i=int(s*SR); j=min(len(o),i+len(x)); o[i:j]+=x[:j-i]
kick=mix(sw(.28,150,42,.35)*env(.28,.001,11)*1.6,f(n(.02),1500)*env(.02,.0003,150)*.3); snare=mix(f(n(.22),900,7000)*env(.22,.001,18),sw(.12,240,160)*env(.12,.001,22)*.8); hat=f(n(.05),6500)*env(.05,.0005,70)*.35
def beat(bpm,bars,root,cut,arp,dr,pads,vol=1):
    st=60/bpm/4; L=bars*16*st; o=np.zeros(int(SR*L)); 
    for b in range(bars):
        r=root+pads[b%len(pads)][0]
        for i in range(16):
            s=(b*16+i)*st; m=arp[i%len(arp)]
            if m is not None: put(o,note(r+m,st*1.6,cut*(1+.7*np.sin(b*.7+i*.2)),9)*.55,s)
            if dr[0][i]: put(o,kick*.9,s)
            if dr[1][i]: put(o,snare*.55,s)
            if dr[2][i]: put(o,hat*(.6+.4*(i%4==2)),s)
        put(o,pad([r+12+k for k in pads[b%len(pads)][1]],16*st+1.2,1300)*.28,b*16*st)
    return o
def amb(ch,d,L):
    o=np.zeros(int(SR*L))
    for i in range(int(L/d)): put(o,pad(ch[i%len(ch)],d+2.5,520)*.8,i*d); put(o,rev(note(ch[i%len(ch)][-1]+12,1.8,1600,2.2)*.12,2.5,.9),i*d+d*.4)
    return o
P=[(0,(0,3,7)),(0,(0,3,10)),(-4,(0,4,7)),(-2,(0,4,7))]
D=([1,0,0,0,0,0,1,0,0,0,1,0,0,0,0,0],[0,0,0,0,1,0,0,0,0,0,0,0,1,0,0,1],[1,0,1,0]*4); B=([1,0,0,1,0,0,1,0,1,0,0,1,0,0,1,0],[0,0,0,0,1,0,0,0,0,0,0,0,1,0,1,0],[1,1]*8)
save('mus_combat',beat(128,16,33,700,[0,None,0,12,0,None,3,0,0,None,0,10,7,None,3,2],D,P),.6); save('mus_boss',beat(142,16,31,850,[0,0,12,0,0,1,0,0,0,0,12,0,3,1,0,-2],B,[(0,(0,3,7)),(1,(0,3,7)),(0,(0,3,7)),(-4,(0,4,7))]),.62)
save('mus_ambient',amb([(33,40,45,48),(29,36,45,52),(31,38,46,50),(28,35,44,47)],9,72),.5); save('mus_cold',amb([(38,45,53,57),(34,41,50,57),(36,43,52,55)],10,60),.5); save('mus_menu',amb([(33,45,52,57,60),(29,41,53,57,60),(36,43,52,55,64),(31,43,50,55,59)],8,64),.5); save('mus_ending',amb([(41,48,57,60,64),(43,50,59,62,67),(45,52,57,60,64),(40,47,55,59,64)],8,64),.5); save('mus_intro',amb([(33,40,45),(32,39,45),(31,38,45),(30,37,45)],7,42),.5)
