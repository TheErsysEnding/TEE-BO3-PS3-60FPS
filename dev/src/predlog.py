import sys,struct; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
import pred; from abw import *
fl=lambda x:struct.unpack('>f',struct.pack('>I',x))[0]
f=ftp()
for t in A:
    pred.clear(f); send(f,t,30,5); w=pred.rd(f,(pred.WORK+pred.BASE,16),(pred.WORK+pred.BASE+72+768,401)); T={}
    for i in range(80):
        k,s,u,c,tm=w[1][1+5*i:6+5*i]
        if k>>31 and (k&0xffff) in (48,52,56,60,64,68) and tm: T.setdefault(tm,{})[k&0xffff]=(abs(fl(s)-fl(u)),abs(fl(c)-fl(u)))
    m=sorted(max(x[0] for x in v.values()) for v in T.values())
    print('%-14s Staende %d gleich %d Konflikt %d | groesster Unterschied je Konflikt: %s'%(t[:14],w[0][0],w[0][1],w[0][2],' '.join('%.3g'%x for x in m)))
f.quit()
