"""cost.py: passes (rough model) x pixels of step 36 in the two recorded pictures: game, fx's programs, corrected programs"""
from lib import *; import importlib, json, cyc
F='@BO3@/build/wf2/fx/'
for k in (2,3):
    I=pickle.load(open(F+'x/id%d.pkl'%k,'rb')); MK=json.load(open(F+'x/mk%d.json'%k))['marks']; J=json.load(open(F+'out/s%d.json'%k)); sh=collections.Counter(); R={}
    for d in J['draws']:
        d=dict(zip(J['cols'],d))
        if d['step']==36: sh[d['fp']]+=4*d['shadedq']
    for gn in ('fxgen','fx2gen'):
        g=importlib.import_module(gn); L=[]; H=[]
        for h,(t,v) in I.items():
            if t not in ROLE: continue
            m=MK.get(h,[0,0]); u=dict(v); u[0]=(u[0][0],1. if 'k' not in ROLE[t] else float(m[0]),float(m[1]),float(BL[t]<2 and getattr(g,'W',0))); p,c=g.assemble(t) if hasattr(g,'assemble') else G0.asm(g.text(t)); L.append((fill(p,[(i,0,P) for i,P in c.items()],u),8)); H.append(h)
        blob(L,'x/c_in.blob'); wsl('sh @BO3_WSL@/build/wf2/attack_fx/run.sh short x/c_in.blob x/c_out.blob'); R[gn]=dict(zip(H,unblob('x/c_out.blob')))
    T=[0,0,0]; print('frame%d'%k)
    for h,n in sh.most_common():
        a=cyc.cycles(open(F+'fp%d/%s.fp'%(k,h),'rb').read()); b,c=((cyc.cycles(R['fxgen'][h][0]),cyc.cycles(R['fx2gen'][h][0])) if h in R['fxgen'] else (a,a)); T[0]+=a*n; T[1]+=b*n; T[2]+=c*n
        if n*3>1e5: print('   %s %-9s marks %s pixels %8d passes %.0f %.0f %.0f'%(h,I[h][0] if h in I else '-',MK.get(h,[0,0])[:2],n,a,b,c))
    print('   ms at 24 pipes, 500 MHz: game %.2f, fx %.2f, corrected %.2f'%tuple(x/24/5e5 for x in T))
