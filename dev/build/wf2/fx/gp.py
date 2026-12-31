"""gp.py [-v] [hash..]: passes of the old and new finished effect programs with fpopt's units-only model (fit10.py): the chip fills a pass as long as a UNIT is free, registers only cost afterwards"""
import sys; A=sys.argv[1:]; sys.argv=['x']; sys.dont_write_bytecode=True
sys.path[:0]=['@BO3@/build/wf2/fx','@BO3@/src','@BO3@/build/wf2/fpopt','@BO3@/build/wf2/sim']
from fxlib import *; import cmp1,fxgen,fxgen6,fpdis,cyc,fit10; from fitlib import dec
O=dict(fit10.DEF)
def passes(b,o=O): return fit10.pack([dec(w) for w in cyc.words(b)],o)
def show(b,o=O):
    L=[l[4:] for l in fpdis.dec(b)[0]]; ps=passes(b,o); k=0; L=[l for l in L if not l.startswith(('FENC','NOP'))]; t=0
    for p in ps:
        n=len(p.ops); print('   %d  names %d wr %d | '%(fit10.price(p),len(p.names),len(p.wr))+' ; '.join('u%d '%u+l for (u,i),l in zip(p.ops,L[k:k+n]))); k+=n; t+=fit10.price(p)
    print('   =',t)
def cost(b,o=O): return sum(fit10.price(p) for p in passes(b,o))
if __name__=='__main__':
    H=[a for a in A if a[0]!='-']; O5=fxgen.text
    for k in (3,2):
        I=pickle.load(open(D+'x/id%d.pkl'%k,'rb')); MK=json.load(open(D+'x/mk%d.json'%k))['marks']; J=json.load(open(D+'out/s%d.json'%k)); sh=collections.Counter(); 
        for d in J['draws']:
            d=dict(zip(J['cols'],d))
            if d['step']==36: sh[d['fp']]+=4*d['shadedq']
        I={h:v for h,v in I.items() if v[0] in fxgen.ROLE and (not H or any(h.startswith(x) for x in H))}; tot=collections.Counter()
        N={}
        for ver,mod in (('v5',fxgen),('v6',fxgen6)):
            fxgen.text=O5 if ver=='v5' else fxgen6.text
            for mk in ((1,1),(1,0),(0,1),(0,0)): N[ver,mk]=cmp1.news(I,mk)
        fxgen.text=O5
        for h,n in sh.most_common():
            if h not in I: continue
            m=MK.get(h,[0,0]); m=(1 if 'k' not in fxgen.ROLE[I[h][0]] else m[0],m[1]); s=(m[0],0) if h[:4] in ('5251','c2c1') else m; old=open(D+'fp%d/%s.fp'%(k,h),'rb').read()
            r=[cost(old),cost(N['v5',s][h]),cost(N['v5',m][h]),cost(N['v6',s][h]),cost(N['v6',m][h])]; print(k,h,I[h][0],'pixels',n,'marks',m,'old %d | v5 part %d all %d | v6 part %d all %d'%tuple(r))
            for q,x in zip(('old','v5s','v5a','v6s','v6a'),r): tot[q]+=x*n
            if '-v' in A: print('old'); show(old); print('v5 part'); show(N['v5',s][h]); print('v6 part'); show(N['v6',s][h])
        print('frame',k,{q:'%.1f Mio = %.2f ms'%(x/1e6,x/24/5e5) for q,x in tot.items()})
