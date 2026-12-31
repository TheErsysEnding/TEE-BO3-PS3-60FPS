"""seq.py snap job pc callers..: sequence of addresses of one transfer site"""
import sys, struct
D='@BO3@/build/wf1/spe_fx/sim/out/'; sn, job = sys.argv[1:3]; pc=int(sys.argv[3],16); cl=[int(x,16) for x in sys.argv[4:]]; L=open(D+'log_%s_%s.bin'%(sn,job),'rb').read(); o=[]
for i in range(0,len(L),64):
    q=struct.unpack_from('<16I',L,i)
    if q[0]==4: o.append('JOB'); continue
    if q[3]==pc and all(q[6+k]-4==c for k,c in enumerate(cl)): o.append('%x:%d'%(q[2],q[1]))
r=[]; 
for x in o:
    if r and r[-1][0]==x: r[-1][1]+=1
    else: r.append([x,1])
print(len(o), 'runs', len(r)); print(' '.join('%s*%d'%tuple(x) if x[1]>1 else x[0] for x in r)[:6000])
