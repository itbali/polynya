from mk import *
import a
L=[dict(s,force=['ZT','ZO','ZU','ZV']) for s in a.L]
json.dump(L,open('b.json','w'))
