"""stat.py gen[:kind] w: like now.py, but with the marks of the material alone (no marks per draw): y, z from the material (mkN.json), w as given (number for soft blended passes)"""
import sys; sys.path[:0]=['@BO3@/build/wf2/post/dz/cl','@BO3@/build/wf2/post/dz']; A=sys.argv[1:]; sys.argv=['x']
from clx import *; import pics, collections, re
from pics import *
HD=bytes.fromhex('0f020405ef03005900efff1100000100')
for a in A:
    g,w1,zz=a.split(','); g,_,kd=g.partition(':'); G=importlib.import_module(g); pics.G=G
    if kd: G.KIND[0]=kd
    D={}; PX={}
    for k in (2,3):
        MK=json.load(open(FX+'x/mk%d.json'%k))['marks']; M=marks(k); L=[]; H=list(M)
        for h in H:
            t,v,m,c=M[h]; s=MK.get(h,[0,0]); one=float(s[1]) if zz=='s' else m[1]; ww=0. if BL[t]==2 else (float(w1) if zz=='s' or m[2]>0 else m[2])
            p,con=G.assemble(t); w=dict(v); w[0]=(w[0][0],m[0],one,ww); L.append((fill(p,[(i,0,P) for i,P in con.items()],w),9))
        for h,(q,r) in zip(H,finish(L)): n='%d %s %s'%(k,h[:8],M[h][0]); D[n]=(HD,1,[(0,r,q)]); PX[n]=sum(M[h][3])
    r=model(D); tot=collections.Counter()
    for l in r.split('\n'):
        m=re.match(r'(\d) (\S+) (\S+) tag 0 family \d+ model ([\d.]+) regs (\d+) units (\d+)',l)
        if m: tot[m[1]]+=float(m[4])*PX[' '.join(m.group(1,2,3))]
    print('%-14s w=%s %s'%(g+':'+kd,w1,'marks of the material' if zz=='s' else 'marks per draw'),{k:'%.3f ms'%(v/12e6) for k,v in tot.items()})
