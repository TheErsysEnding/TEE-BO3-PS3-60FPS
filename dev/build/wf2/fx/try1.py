"""try1.py [names]: packed size of the new templates and the programs that the shortener makes of them for typical numbers"""
from fxlib import *; import fxgen, tpl, fpdis
from ident2 import SAMPLE, ROLE as R0
def sizes(name,p,c,t):
    n=len(t.con); con=[(k,0,c.get(k,[len(p)//16])) for k,_,_ in t.con]
    b=b''.join(struct.pack('>2B%dH'%len(P),k,len(P)-1,*P) for k,_,P in con); b+=bytes(-len(b)%16); pk=tpl.pack(p); old=sum(2+2*len(P) for _,_,P in t.con); old+=-old%16
    return (len(p)//16,len(t.prog)//16,16+len(b)+len(pk),16+old+len(tpl.pack(t.prog)))
def vals(name,role,marks=(1,1),k=10.,lev=(0,1,0,1),flag=0.):
    ex=SAMPLE['84eaf22a'][1]; ti=SAMPLE['84eaf22a'][5]; ne=SAMPLE['84eaf22a'][7]
    V={'d':(0,marks[0],marks[1],0),'e':ex,'k':(k,0,0,0),'l':lev,'s':(1,0,0,0),'t':ti,'f':(flag,0,0,0),'n':ne}; return {i:V[x] for i,x in enumerate(role)}
if __name__=='__main__':
    T=templates(); A=[a for a in sys.argv[1:] if a[0]!='-'] or list(fxgen.ROLE); J=[]; N=[]
    for n in A:
        p,c=asm_=fxgen.asm(fxgen.text(n)); print(n,'units new, old, bytes new, old:',sizes(n,p,c,T[n]))
        for mk in ((1,1),(1,0),(0,1),(0,0)):
            if 'k' not in fxgen.ROLE[n] and not mk[0]: continue
            for lev in ((0,1,0,1),(0,.64448,.0588235,1)):
                if 'l' not in fxgen.ROLE[n] and lev!=(0,1,0,1): continue
                v=vals(n,fxgen.ROLE[n],mk,lev=lev); con=[(k,0,P) for k,P in c.items()]; J.append((fill(p,con,v),8)); N.append((n,'mask white' if mk[0] else 'mask','one picture' if mk[1] else 'two pictures','levels' if lev[1]!=1 else ''))
    O=[]
    for i in range(0,len(J),24): o,t=shorten(J[i:i+24]); O+=o
    for (q,r),(p,_),n in zip(O,J,N):
        L,K,R=fpdis.dec(q); print(*n,len(p)//16,'->',len(L),'instructions',len(q)//16,'units, regs',r)
        if '-v' in sys.argv or n[2]=='one picture' and n[1]=='mask white' and n[0] in ('84eaf22a','ee56714d'): print('\n'.join(L))
