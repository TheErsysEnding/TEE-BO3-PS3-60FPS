"""show.py gen [draw hash ...]: finished programs of recorded draws, grouped into passes (my model cyc.py) + fpopt's model"""
import sys; A=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/post/dz/cl','@BO3@/build/wf2/post/dz']
from clx import *; import pics, importlib, re; from pics import *
sys.path[:0]=['@BO3@/build/wf2/post','@BO3@/build/wf2/fpopt','@BO3@/src']
g,_,kind=A[0].partition(':'); G=importlib.import_module(g)
kind=kind.replace('gun','')
if kind: G.KIND[0]=kind
import fpdis, cyc
for h in A[1:]:
    k=3; M=marks(3); H=[x for x in M if x.startswith(h)]
    if not H: M=marks(2); H=[x for x in M if x.startswith(h)]
    t,v,m,c=M[H[0]]; m=m[:2]+(2.0 if m[2]==1 and g[:2]=='dz' and 'gun' not in A[0] else m[2],); p,con=G.assemble(t); w=dict(v); w[0]=(w[0][0],)+m; (q,r),=finish([(fill(p,[(i,0,P) for i,P in con.items()],w),9)])
    O,K,R=fpdis.dec(q,3000); print('=====',h,t,'marks',m,'units',len(q)//16,'registers',r); print('\n'.join(O))
