import json,struct,sys
for k in sys.argv[1:]:
    b=open((__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+f'/game/models/en_{k}.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); print(k,{a['name']:round(max(j['accessors'][s['input']]['max'][0] for s in a['samplers']),2) for a in j['animations']},len(b)//1024,'КБ')
