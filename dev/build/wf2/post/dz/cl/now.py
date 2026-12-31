"""now.py: finished programs of the recorded pictures with marks per draw: pixels, cycles by fpopt's model"""
import sys; sys.path[:0]=['@BO3@/build/wf2/post/dz/cl','@BO3@/build/wf2/post/dz']; A=sys.argv[1:]; sys.argv=['x']
from clx import *; import pics, collections, re
from pics import *
g,_,kd=(A[0] if A else 'fx3gen').partition(':'); G=importlib.import_module(g)
if kd.replace('gun',''): G.KIND[0]=kd.replace('gun','')
DZ=g[:2]=='dz' and 'gun' not in kd; HD=bytes.fromhex('0f020405ef03005900efff1100000100'); D={}; PX={}; WM=hasattr(G,'REGS') and 0
for k in (2,3):
    M=marks(k); L=[]; H=list(M)
    for h in H:
        t,v,m,c=M[h]; m=m[:2]+(2.0 if m[2]==1 and (WM or DZ) else m[2],); p,con=G.assemble(t); w=dict(v); w[0]=(w[0][0],)+m; L.append((fill(p,[(i,0,P) for i,P in con.items()],w),9))
    for h,(q,r) in zip(H,finish(L)): n='%d %s %s'%(k,h[:8],M[h][0]); D[n]=(HD,1,[(0,r,q)]); PX[n]=(sum(M[h][3]),M[h][2])
r=model(D); tot=collections.Counter(); O=[]
for l in r.split('\n'):
    m=re.match(r'(\d) (\S+) (\S+) tag 0 family \d+ model ([\d.]+) regs (\d+) units (\d+)',l)
    if not m: (print(l) if 'readable' not in l or not l.strip().endswith('0 not readable') else 0); continue
    n=' '.join(m.group(1,2,3)); c=float(m[4]); px,mk=PX[n]; tot[m[1]]+=c*px; O.append((c*px/12e6,n,c,px,mk,m[5],m[6]))
for o in sorted(O,reverse=True): print('%.4f ms  %s  %5.1f cycles  %8d pixels  marks %s  regs %s units %s'%o)
print({k:'%.3f ms'%(v/12e6) for k,v in tot.items()})
