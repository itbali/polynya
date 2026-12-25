import sys; sys.path.insert(0,'tools'); import voice_asr as A; from voice_lines import L; from concurrent.futures import ProcessPoolExecutor as P
def one(j): n,d=j; h=A.hear(f'{d}/{n}.mp3'); return n,A.match(L[n][1],h),h
if __name__=='__main__':
    with P(3) as p: r=list(p.map(one,[(n,d) for d in('work/voice_silero','game/audio') for n in L],chunksize=8))
    a,b=r[:len(L)],r[len(L):]; print('средняя разборчивость: старые %.3f новые %.3f'%(sum(x[1] for x in a)/len(a),sum(x[1] for x in b)/len(b)))
    for x,y in zip(a,b):
        if y[1]<.93: print(y[0],'было %.2f'%x[1],'стало %.2f'%y[1],y[2])
