"""order.py: what does the picture change when the drops of a cloud are drawn in another order (sorted groups instead of the order of the game)?"""
from lists import *; from kd import order
for f in ('frame2','frame3'):
    m,O=rain(f); L=[]
    for s,k,d,C,pos,ix in O:
        q=ix.reshape(-1,6); G=np.concatenate(order(pos[:1024],8)); L.append((s,k,len(ix),q[G].ravel()))
    write(SIM+'o_%s.lst'%f,L); t=sim(f,'o_%s.lst'%f); print(f,[(l[0],l[1]) for l in L]); print('\n'.join(l[:220] for l in t.split('\n') if ' 36' in l[:12] or 'step 36' in l or 'RESULT' in l or 'lists' in l.lower() or '023b0000' in l or '009c0000' in l)[-2600:])
