"""order2.py: counter checks of the list option: (a) every second drop missing, (b) reversed order, (c) 5 random orders"""
from lists import *
rng=np.random.default_rng(1)
for f in ('frame2','frame3'):
    m,O=rain(f)
    for name,fn in (('half',lambda q:q[::2]),('reversed',lambda q:q[::-1]),('random',lambda q:q[rng.permutation(len(q))]),('random',lambda q:q[rng.permutation(len(q))])):
        L=[(s,k,len(ix),fn(ix.reshape(-1,6)).ravel()) for s,k,d,C,pos,ix in O]
        write(SIM+'o2.lst',L); t=sim(f,'o2.lst'); print(f,name,[l[:200] for l in t.split('\n') if ('36' in l[:12] and 'pixel' in l) or 'RESULT' in l or 'OUTPUT' in l][:6])
