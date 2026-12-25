#!/usr/bin/env python3
"""Метки суфлёра → секунды записи. python3 prompter/align.py <метки.jsonl> <проект.screenstudio>
Screen Studio пишет время начала каждой сессии по часам компьютера, суфлёр — тоже, поэтому хлопушка не нужна.
Рядом с метками появится .json: шаг, дубль, сессия, начало и конец в секундах, годен ли."""
import json,sys
from pathlib import Path
def sessions(project):
    r=json.loads((Path(project)/'recording/metadata.json').read_text())['recorders']
    return [(s['unixStartMs'],s['unixEndMs']) for s in next(x for x in r if x['type']=='display')['sessions']]
def align(events,ses):
    def at(t): return next(((n,round((t-a)/1000,3)) for n,(a,b) in enumerate(ses) if a<=t<=b),None)
    out=[]; cur=None
    def close(t):
        if cur:
            p=at(cur.pop('t')); q=at(t); cur['session'],cur['from']=p or (None,None); cur['to']=q[1] if p and q and q[0]==p[0] else round((ses[p[0]][1]-ses[p[0]][0])/1000,3) if p else None; out.append(cur)
    for e in events:
        if e['ev'] in('step','jump','retake'): close(e['t']); cur={'t':e['t'],**{k:e[k] for k in('i','take','sec','kind','text','stage','cam','ins')},'marks':[],'live':None}
        elif cur and e['ev'] in('good','bad','restart'): cur['marks'].append(e['ev'])
        elif cur and e['ev']=='stage' and e['status']=='live': cur['live']=(at(e['t']) or (0,None))[1]
        elif e['ev']=='end': close(e['t']); cur=None
    close(events[-1]['t'] if events else 0)
    last={}  # в монтаж идёт последний дубль шага, если на нём нет отметки «брак»
    for k,x in enumerate(out):
        if x['session'] is not None and 'bad' not in x['marks']: last[x['i']]=k
    for k,x in enumerate(out): x['use']=last.get(x['i'])==k
    return out
if __name__=='__main__':
    log=Path(sys.argv[1]); r=align([json.loads(l) for l in log.read_text().split('\n') if l],sessions(sys.argv[2])); log.with_suffix('.json').write_text(json.dumps(r,ensure_ascii=False,indent=1))
    for x in r: print(f"{'✓' if x['use'] else '·'} {x['i']:>3} д{x['take']} "+(f"{x['session']}  {x['from']:8.2f}–{x['to']:8.2f}" if x['session'] is not None else 'вне записи          ')+f"  {x['kind']:<4} {' '.join(x['marks'])} {x['text'][:60]}")
