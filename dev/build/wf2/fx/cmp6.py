"""cmp6.py: passes (model of post) of the programs of version 5 and 6 for the draws of the pictures; -v listing"""
import sys; A=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/fx','@BO3@/src']
from prep import pc; from fxlib import *; import cmp1,fxgen,fxgen6,fpdis,cyc
def news(ids,marks,gen): 
    s=fxgen.text; 
    try: fxgen.text=gen.text if gen is not fxgen else s; return cmp1.news(ids,marks)
    finally: fxgen.text=s
O5=fxgen.text
if __name__=='__main__':
    T=templates()
    for n in fxgen6.NK:
        p,c=fxgen.asm(fxgen6.text(n)); u=len(p)//16; m=bytearray(p)
        for P in c.values():
            for q in P: m[16*q:16*q+16]=bytes(16)
        import tpl; k=tpl.pack(bytes(m)); t=T[n]; print(n,'units',u,'of',t.len,'bytes',16+(sum(2+2*len(c.get(i,[0])) for i in range(len(t.con)))+15&~15)+len(k),'constants',c)
    for k in (3,2):
        I=pickle.load(open(D+'x/id%d.pkl'%k,'rb')); I={h:v for h,v in I.items() if v[0] in fxgen6.NK}
        for mk in ((1,1),(1,0)):
            a=cmp1.news(I,mk); fxgen.text=fxgen6.text; b=cmp1.news(I,mk); fxgen.text=O5
            for h in b: print(k,h,I[h][0],'marks',mk,'instructions',len(cyc.words(a[h])),'->',len(cyc.words(b[h])),'cycles',pc.report(a[h]).split()[0],'->',pc.report(b[h]).split()[0]); 
            if '-v' in A and k==3:
                for h in b:
                    if h[:4] in ('5251','c2c1'): print(pc.report(b[h])); print('\n'.join(fpdis.dec(b[h])[0]))
