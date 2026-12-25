#!/usr/bin/env python3
"""tools/decals3.py — вывески «Ледокола», «Посёлка» и «Привратника» (прочие наклейки не пересоздаются)"""
import os,sys
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'decals.py')).read(); exec(src.split("\nY=((214")[0])
i=src.index('def hullname'); exec(src[i:src.index("\nhullname(",i)])
sign('sign_brig','ТРЮМ № 2',1024,256,(118,28,20),sub='ЛАБОРАТОРИЯ — ПО ТРАПУ ВВЕРХ'); sign('sign_lab9','ЛАБОРАТОРИЯ ОБРАЗЦОВ',1024,256,(24,74,58),sub='ВХОД ТОЛЬКО В СМЕНУ'); sign('sign_eng','МАШИННОЕ ОТДЕЛЕНИЕ',1280,320,(24,58,96)); sign('sign_deck','РУБКА  →',700,175,(225,222,205),(30,32,34)); sign('sign_bridge','ХОДОВАЯ РУБКА',900,225,(118,78,22))
hullname('sign_ship','НАДЕЖДА')
# «Посёлок»
sign('sign_school','ШКОЛА № 3',1280,256,(24,58,96)); sign('sign_boiler','КОТЕЛЬНАЯ',900,225,(118,28,20)); sign('sign_shelter','УБЕЖИЩЕ',512,512,(196,150,30),(20,20,18),sub='ПОД СПОРТЗАЛОМ',amt=.24)
for i,t in enumerate(('ПОЛЯРНАЯ, 1','ПОЛЯРНАЯ, 2','ПОЛЯРНАЯ, 3'),1): sign(f'sign_h{i}',t,900,225,(24,58,96),amt=.24)
hullname('num_k','417')
