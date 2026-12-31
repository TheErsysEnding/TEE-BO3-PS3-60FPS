"""dbg8.py heads: collision traces, both sides"""
import sys; sys.path.insert(0,'..')
from spuopt import *; import check as C; from lst import image
o=dict(x.split('=') for x in sys.argv[2:]); p=Prog(image('coll'),text_end=0x12b30).analyse(); path=np.fromfile('../path_coll.bin',np.uint16); rom=(0x12b30,0x13230)
s=sel.choose(p,path,maxlen=int(o.get('maxlen',400)),keep=float(o.get('keep',0.35)),dens=float(o.get('dens',20)))
hs=[int(x,16) for x in sys.argv[1].split(',')]; at=0x22000; res=[compile_trace(p,t,rom) for t in s.T if t.head in hs]; W,head=link(p,res,at); code={at+4*k:x for k,x in enumerate(W)}; back={a:pc for pc,a in head.items()}
C.DEBUG=int(o.get('d',0))
for r in res:
    b=r.b; print('--- %x -> %x, end %s, frames escaped %s nframe %s'%(r.head,r.addr,b.endpc,b.escaped,b.nframe)); print(' '.join('%x'%x for x in b.pcs))
    if 'ev' in o:
        for n in b.order:
            q=b.N[n]
            if q.k in('store','chan','exit','load'): print('  %4d %-5s %-6s base %s off %s priv %s pc %x args %s dep %s'%(n,q.k,q.op,q.base if q.k in('store','load') else '',q.off if q.k in('store','load') else '',getattr(q,'priv',''),q.pc or 0,q.a,q.dep[:12]))
    try: print(C.check(p,b.pcs,b.endpc,code,r.addr,back,rom))
    except C.Wrong as e: print(str(e)[:900])
