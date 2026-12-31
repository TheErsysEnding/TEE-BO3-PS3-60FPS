"""copies of the scenes of mkscene.py with 25 % (L1) or all (L2) table words set back to 'not known yet' (20000)"""
import numpy as np, random; R='@BO3@/build/wf2/attack_order4/run/'; rng=random.Random(5)
for s,b in (('r20','1997400'),('r20','1a8ac80'),('fire','1997400'),('fire','1a8ac80')):
    d=bytearray(open(R+'%s_%s_5.pool'%(s,b),'rb').read()); T=np.frombuffer(d,'>u4',0x2000,0x371b00); k=np.flatnonzero(T!=0x20000)
    for L,p in ((1,.25),(2,1.)):
        e=d.copy(); U=np.frombuffer(e,'>u4',0x2000,0x371b00); c=[x for x in k.tolist() if x!=0x1fff and rng.random()<p]; U[c]=0x20000; n='%s_%s_5_late%d.pool'%(s,b,L); open(R+n,'wb').write(e)
        for f in (0,1):
            t=open(R+'%sv5_%d.txt'%(s,f)).read()
            if '%s_%s_5.pool'%(s,b) in t: open(R+'%sv5L%d_%d.txt'%(s,L,f),'w',newline='\n').write(t.replace('%s_%s_5.pool'%(s,b),n)); print(s,b,'L%d'%L,'scene',f,'words set back',len(c),'of',len(k))
