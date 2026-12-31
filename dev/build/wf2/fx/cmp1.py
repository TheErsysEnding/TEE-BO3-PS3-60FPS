"""cmp1.py: passes of the old finished programs of the pictures and of the new ones for the same numbers"""
from fxlib import *; import fxgen, cyc, fpdis
A=[a for a in sys.argv[1:] if a[0]!='-']
def news(ids,marks=(1,1),**k):
    """{hash: (template, numbers)} -> {hash: new finished program}"""
    J=[]; H=[]; C={}
    for h,(n,v) in ids.items():
        if n not in fxgen.ROLE: continue
        if n not in C: C[n]=fxgen.asm(fxgen.text(n,**k))
        p,c=C[n]; w=dict(v); w[0]=(0.,float(marks[0]),float(marks[1]),0.); J.append((fill(p,[(i,0,P) for i,P in c.items()],w),8)); H.append(h)
    O=[]
    for i in range(0,len(J),24): o,t=shorten(J[i:i+24]); O+=o
    return {h:q for h,(q,r) in zip(H,O)}
if __name__=='__main__':
    for k in (2,3):
        I=pickle.load(open(D+'x/id%d.pkl'%k,'rb')); J=json.load(open(D+'out/s%d.json'%k)); DR=[dict(zip(J['cols'],d)) for d in J['draws']]; sh=collections.Counter()
        for d in DR:
            if d['step']==36: sh[d['fp']]+=4*d['shadedq']
        N=news(I); t0=t1=0
        print('picture',k)
        for h,n in sh.most_common():
            b=open(D+'fp%d/%s.fp'%(k,h),'rb').read(); s=[]; c0=cyc.cycles(b); 
            if h in N:
                c1=cyc.cycles(N[h],s); print(h,I[h][0],'pixels',n,'instructions %d -> %d'%(len(cyc.words(b)),len(cyc.words(N[h]))),'passes %.1f -> %.1f'%(c0,c1),'dev' if 0 else '')
                if '-v' in A:
                    L=fpdis.dec(N[h])[0]
                    for c,ks,r in s: print('   %.2f %d regs | '%(c,r)+' ; '.join(L[q][4:] for q in ks))
            else: c1=c0; print(h,'-','pixels',n,'passes %.1f'%c0)
            t0+=c0*n; t1+=c1*n
        print('Mio passes %.1f -> %.1f'%(t0/1e6,t1/1e6),' = ms at 24 pipes, 500 MHz: %.2f -> %.2f'%(t0/24/5e5,t1/24/5e5))
