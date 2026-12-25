"""виды для дорисовки деталей: (имя, азимут°, подъём°, полоса высоты или None). Азимут 0 — спереди (+Y), 90 — справа"""
B4=[('front',0,0,None),('right',90,0,None),('back',180,0,None),('left',270,0,None)]
VIEWS={
'soldier':dict(gain=1.35,v=B4+[('bust',0,0,(1.12,1.95))]),'carrier':dict(gain=1.5,v=B4+[('bust',0,0,(1.02,1.85))]),'mite':dict(gain=1.1,v=[('front',0,12,None),('right',90,15,None),('back',180,15,None),('left',270,15,None),('top',0,89.9,None)]),
'hound':dict(gain=1.6,v=[('front',0,5,None),('right',90,5,None),('back',180,5,None),('left',270,5,None),('top',0,89.9,None),('face',35,5,(.55,1.2))]),'spitter':dict(gain=1.4,v=[('front',0,0,None),('right',90,0,None),('back',180,15,None),('left',270,0,None)]),
'drone':dict(gain=2,v=B4+[('top',0,89.9,None)]),'boss':dict(gain=1.8,v=[('front',0,0,None),('right',90,0,None),('back',180,0,None),('left',270,0,None),('face',0,0,(3.0,5.7))]),
'skat':dict(gain=2.1,v=[('front',0,0,None),('right',90,0,None),('left',270,0,None),('top',0,89.9,None),('under',0,-89.9,None)]),
'leviathan':dict(gain=1.7,v=[('front',0,0,None),('right',90,0,None),('left',270,0,None),('top',0,89.9,None),('under',0,-89.9,None)]),
}
