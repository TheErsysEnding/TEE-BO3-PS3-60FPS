"""snapdata.py: the few memory pieces of the job system out of the snapshot (kept in o/jobmem_<snap>.pkl for the simulator)"""
import sys, pickle; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv
for sn in ('fire','r20c'):
    m=sv.mk(sn,who='main'); q={}
    for a,b in ((0xe46400,0xe49000),(0xe0b000,0xe0e000),(0xdfe000,0xe00000),(0xe06000,0xe07000),(0xf1c000,0xf1d000),(0x1cc5000,0x1cc6000),(0x212b000,0x212c000),(0x38ef0000,0x38ef8000),(0x38f79000,0x38f7b000),(0x2552000,0x2553000)): q[a]=m.read(a,b-a)
    pickle.dump(q,open('@BO3@/build/wf1/attack_cache/pm/o/jobmem_%s.pkl'%sn,'wb')); m.close(); print(sn,sum(map(len,q.values())))
