"""cmp7.py [-v]: sizes of the templates of fxgen7 and what the shortener makes of them with the four marks"""
from fxlib import *; import fxgen,fxgen7,fpdis; import try1
T=templates(); A=[a for a in sys.argv[1:] if a[0]!='-'] or list(fxgen.ROLE); J=[]; N=[]
for n in A:
    p,c=fxgen.asm(fxgen7.text(n)); print(n,'units new, old, bytes new, old:',try1.sizes(n,p,c,T[n]))
    for mk in ((1,1,1),(1,0,1),(1,1,0)):
        for lev in ((0,1,0,1),(0,.64448,.0588235,1)):
            if 'l' not in fxgen.ROLE[n] and lev!=(0,1,0,1): continue
            v=try1.vals(n,fxgen.ROLE[n],mk[:2],lev=lev); i=fxgen.ROLE[n].index('d'); v[i]=(0,*mk); J.append((fill(p,[(k,0,P) for k,P in c.items()],v),8)); N.append((n,'one' if mk[1] else 'two','no edge' if mk[2] else 'soft edge','levels' if lev[1]!=1 else ''))
O=[]
for i in range(0,len(J),24): o,t=shorten(J[i:i+24]); O+=o
for (q,r),(p,_),n in zip(O,J,N):
    L,K,R=fpdis.dec(q); print(*n,len(p)//16,'->',len(L),'instructions',len(q)//16,'units, regs',r)
    if '-v' in sys.argv: print('\n'.join(L))
