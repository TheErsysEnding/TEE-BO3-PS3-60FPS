"""matmarks.py: model time of step 36 in the recorded pictures: marks of the material only (version 20) against real marks per draw (one picture / no soft edge), programs fx3 (version 20) and fx4.
Pixels: shaded quads x 4 per draw (x/mkN.json), share without a soft edge per program (cnt/frameN.txt), materials by their first picture (lit/t0mat.py)"""
import sys; sys.path[:0]=['@BO3@/build/wf2/fx/pd/cl','@BO3@/build/wf2/fx/pd']; A=sys.argv[1:]; sys.argv=['x']
from clx import *; import pics, collections, re, pickle, json
from pics import *
HD=bytes.fromhex('0f020405ef03005900efff1100000100')
MAT={'430c700':(1,0,1),'31a9680':(1,1,1),'2fac380':(1,1,1),'317eb80':(1,0,1),'38c0680':(1,1,1),'313c000':(1,0,1),'3ed7f00':(1,1,1),'575ac00':(1,1,1),'5636d80':(1,1,1),'3f59580':(1,0,1),'317c080':(1,0,1),'3f04000':(1,0,1),'59bd980':(1,1,0),'2fa3800':(1,1,1)}
Q={}                                                                          # (frame, variant) -> {(hash, marks): pixels}
for k in (2,3):
    J=json.load(open(FX+'x/mk%d.json'%k)); I=pickle.load(open(FX+'x/id%d.pkl'%k,'rb')); C=collections.defaultdict(lambda:[0]*4)
    for l in open(FX+'cnt/frame%d.txt'%k): q=l.split(); [C[q[3]].__setitem__(j,C[q[3]][j]+int(q[7+j])) for j in range(4)]
    for st,no,h,n,w,one,f0,t2,t0,tw,th in J['draws']:
        if st!=36 or not n or h not in I or I[h][0] not in G.ROLE: continue
        t=I[h][0]; m=MAT.get(t0,(1,0,0)); c=C[h]; s=sum(c) or 1; soft=(c[0]+c[1])/s; two=(c[0]+c[2])/s if not one else 0; y=1.0 if 'k' not in G.ROLE[t] else float(w); W=float(m[2]) if BL[t]!=2 else 0.
        def add(v,mk,p):
            if p: d=Q.setdefault((k,v),collections.Counter()); d[h,mk]+=p
        add('material',(y,float(m[1]),W),n)
        for z,a in ((1.,1-two),(0.,two)):
            z=max(z,float(m[1])); add('one picture per draw',(y,z,W),n*a); add('per draw',(y,z,W),n*a*soft); add('per draw',(y,z,-1. if W==1 else W),n*a*(1-soft)); add('no soft edge per draw',(y,float(m[1]),W),n*a*soft); add('no soft edge per draw',(y,float(m[1]),-1. if W==1 else W),n*a*(1-soft))
sys.path.append('@BO3@/build/wf2/post/dz')
for g in (A or ('fx3gen','fx4gen')):
    G=importlib.import_module(g.split(':')[0]); D={}; key={}
    if ':' in g: G.KIND[0]=g.split(':')[1]
    for k in (2,3):
        I=pickle.load(open(FX+'x/id%d.pkl'%k,'rb')); need=sorted({x for (kk,v),d in Q.items() if kk==k for x in d}); L=[]
        for h,m in need:
            t,v=I[h]; p,con=G.assemble(t); w=dict(v); w[0]=(w[0][0],)+m; L.append((fill(p,[(i,0,P) for i,P in con.items()],w),9))
        for i,((h,m),(q,r)) in enumerate(zip(need,finish(L))): n='%d %s %d'%(k,h[:8],i); D[n]=(HD,1,[(0,r,q)]); key[n]=(k,h,m)
    r=model(D); cy={}
    for l in r.split('\n'):
        x=re.match(r'(\d) (\S+) (\S+) tag 0 family \d+ model ([\d.]+) regs (\d+) units (\d+)',l)
        if x: cy[key[' '.join(x.group(1,2,3))]]=float(x[4])
    print(g)
    for (k,v),d in sorted(Q.items()): print('  frame%d %-24s %.3f ms'%(k,v,sum(cy[(k,)+a]*p for a,p in d.items())/12e6), 'pixels %d'%sum(d.values()))
    for (k,h,m),c in sorted(cy.items(),key=str):
        if k==3 and h[:8] in('5251ee8f','c2c177ac','03118491','18c822f1'): print('     ',h[:8],m,c)
