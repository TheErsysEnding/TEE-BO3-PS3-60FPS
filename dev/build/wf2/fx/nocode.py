"""nocode.py names: bytes of every instruction of the new templates in the packed form (4, 6, or 17 when there is no short code) + the bytes of its constant"""
from fxlib import *; import fxgen, tpl, fpdis
def table(n,text=None,only=True):
    p,c=fxgen.asm(text or fxgen.text(n)); T=text.split('\n') if text else fxgen.text(n).split('\n'); L=tpl.instrs(p); tot=0; at={q for P in c.values() for q in P}
    for (q,w,k),t in zip(L,T):
        w=(w[0]&~0x10000,)+tuple(w[1:]); e=tpl.encode(w); b=(4 if e[1] is None else 6) if e else 17; kb=0
        if k is not None and any(k): v=struct.unpack('>8H',k); kb=2+2*sum(1 for x in v if x)
        if q+1 in at or (k is not None): b+=2 if q+1 in at else 0
        tot+=b+kb
        if not only or b>12: print('%3d %2d+%2d  %s'%(q,b,kb,t))
    print(n,'sum',tot,len(L))
if __name__=='__main__':
    for n in sys.argv[1:] or ['ee56714d','84eaf22a']: table(n)
