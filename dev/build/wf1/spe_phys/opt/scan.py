"""scan.py kind name=v1,v2 ...: several settings, one image each; prints the sizes"""
import sys, time, itertools; sys.path.insert(0,'..')
from spuopt import *; from lst import image
K={'phys':(0x15940,(0x15940,0x15cb0)),'coll':(0x12b30,(0x12b30,0x13230))}
k=sys.argv[1]; te,rom=K[k]; p=Prog(image(k),text_end=te).analyse(); path=np.fromfile('../path_%s.bin'%k,np.uint16); G=[[(a.split('=')[0],float(v)) for v in a.split('=')[1].split(',')] for a in sys.argv[2:]]; n=0
for c in itertools.product(*G):
    o=dict(c); 
    for x in ('maxlen','rounds','budget','unroll','reps','mincount'):
        if x in o: o[x]=int(o[x])
    s=sel.choose(p,path,**o); res=[]; miss=0
    for t in s.T:
        r=compile_trace(p,t,rom)
        if r is None: miss+=1; continue
        res.append(r)
    W,head=link(p,res,0x22000); open('../s%d_%s.bin'%(n,k),'wb').write(patch(p,W,head,0x22000)); m=sum(r.nwords for r in res)
    print('s%d %s: covered %.1f %%, %d traces (%d not), %d bytes (main %d, exits %d)'%(n,' '.join('%s=%g'%x for x in c),100*s.cover,len(res),miss,4*len(W),4*m,4*(len(W)-m)),flush=True); n+=1
