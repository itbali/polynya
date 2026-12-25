import json
a=json.load(open('../../game/level/ZS.json')); print(a['rooms'][:12]); print([e['id'] for e in a['ents'] if e['t']=='mark'][:40])
