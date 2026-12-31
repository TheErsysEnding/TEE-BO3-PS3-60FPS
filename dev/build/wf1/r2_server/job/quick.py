import nonet; from base import *
import random
C=json.load(open(HERE+'part.json')); C['parts']['jobadd']['files']=[sys.argv[1]]; F_=HERE+'ppcout/part_q.json'; json.dump(C,open(F_,'w')); B_,P_,S=parts(F_,only=['jobadd'])
t=time.time(); A=mainthread(); B=mainthread(); install(B,B_,P_); quiet(A,[]); quiet(B,[]); print('machines %.1f s'%(time.time()-t))
import repair
for m in (A,B): print(repair.queues(m)[1]); m.keep()
AR=0x02c97a00
for m in (A,B): m.write(AR,bytes(range(1,200))); m.keep()
for d in (0xe0d000,0xe0ce20):
    for m in (A,B):
        t=time.time(); r=m.call(0x61e378,d,AR,0,limit=2*10**5,check=False); print('%x'%d,m.where(r) if not r.ok else 'ok',r.n,'%.2f s'%(time.time()-t))
        if not r.ok: print([hex(x) for x in r.regs.r[:13]],hex(r.regs.cr))
        m.reset()
A.close(); B.close()
