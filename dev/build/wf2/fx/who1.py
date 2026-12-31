"""who1.py: draws of step 36 whose box touches the dark house wall (x 335..367, y 113..190) in frame2/frame3: programs, blending, numbers of the draw"""
import sys; sys.argv=['x']
from fxlib import *
for k in (2,3):
    I=pickle.load(open(D+'x/id%d.pkl'%k,'rb')); J=json.load(open(D+'out/s%d.json'%k)); MK=json.load(open(D+'x/mk%d.json'%k))['marks']; print('frame',k)
    for i,d in enumerate(J['draws']):
        d=dict(zip(J['cols'],d))
        if d['step']==36 and d['x0']<=367 and d['x1']>=335 and d['y0']<=190 and d['y1']>=113:
            v=I.get(d['fp'],('?',{})); print(d['draw'],d['fp'],v[0],'box',d['x0'],d['y0'],d['x1'],d['y1'],'tri',d['tri'],'blend',d['blend'],'written',d['written'],'unchanged',d['unchanged'],'marks',MK.get(d['fp'])); print('     ',{c:tuple(round(x,5) for x in q) for c,q in v[1].items()} if v[1] else '')
