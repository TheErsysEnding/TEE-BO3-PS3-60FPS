"""dbg7.py head name=value..: one trace of the overlay selection, both sides"""
import sys; sys.path.insert(0,'..')
from spuopt import *; import check as C, physglue as G; from lst import image
o=dict(x.split('=') for x in sys.argv[2:]); w=list(words(image('phys'))); F,R,CC,S_=G.glue(0x38000,0x3800,0xda8000,0x1f000)
for q in (F,R,CC):
    for a,x in q.items(): w[(a-0x4000)>>2]=x
p=Prog(struct.pack('>%dI'%len(w),*w),text_end=0x15940); p.ext=RET0; p.analyse(); path=np.fromfile('../path_physr.bin',np.uint16); rom=(0x15940,0x15cb0)
s=sel.choose(p,path,avoid=G.AVOID,maxlen=int(o.get('maxlen',300)),keep=float(o.get('keep',0.3)),dens=float(o.get('dens',60)))
hs=[int(x,16) for x in sys.argv[1].split(',')]; at=0x39000; res=[compile_trace(p,t,rom) for t in s.T if t.head in hs]; W,head=link(p,res,at); code={at+4*k:x for k,x in enumerate(W)}; back={a:pc for pc,a in head.items()}
C.DEBUG=0
for r in res:
    b=r.b; print('--- %x -> %x, end %s, frames escaped %s'%(r.head,r.addr,b.endpc,b.escaped)); print(' '.join('%x'%x for x in b.pcs))
    print('ir events:'); 
    for n in b.order:
        q=b.N[n]
        if q.k in('store','chan','exit','load'): print('  %4d %-5s %-6s base %s off %s priv %s pc %x args %s dep %s'%(n,q.k,q.op,q.base if q.k in('store','load') else '',q.off if q.k in('store','load') else '',getattr(q,'priv',''),q.pc or 0,q.a,q.dep[:6]))
    try: print(C.check(p,b.pcs,b.endpc,code,r.addr,back,rom))
    except C.Wrong as e: print(str(e)[:900])
