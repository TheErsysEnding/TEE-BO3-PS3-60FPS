# overlays of all five programs: every transfer into the local store from our own code/data area, listed from the replay of both snapshots
import pickle, sys, collections; sys.path[:0]=['@BO3@/build/wf1/spe_draw/sim','@BO3@/build/wf1/spe_draw']
D='@BO3@/build/wf1/spe_draw/'
for sn in ('fire','r20c'):
    S={}
    for n,nr,rec,x in pickle.load(open(D+'sim/out/dl_%s.pkl'%sn,'rb')):
        for k,sz,ea,pc,lr in rec:
            if k==0 and (0x10000<=ea<0xe00000 or 0x2c90000<=ea<0x2d00000): q=S.setdefault((n,ea&~0x3fff,pc),[0,0,1<<32,0]); q[0]+=1; q[1]+=sz; q[2]=min(q[2],ea); q[3]=max(q[3],ea+sz)
    for (n,e,pc),q in sorted(S.items()): print(sn,'%-24s get at %x: %d times, %d bytes, %x..%x'%(n,pc,q[0],q[1],q[2],q[3]))
