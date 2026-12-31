"""condjobs.py snap: jobs with a condition in a picture of the main thread: address, value, place in the order"""
import sys; sys.path[:0]=['@BO3@/build/wf1/r2_server','@BO3@/build/wf1/leaf_sys']; import sv, jobq, struct, collections
sn=sys.argv[1]; m=sv.mk(sn,who='main'); log=[]; jobq.prep(m,log); nm=lambda t:(lambda b:b[:b.index(0)].decode('latin1'))(m.read(m.r32(t),48))
for i in range(2):
    del log[:]; r=m.call(0x1e4de4,limit=10**8,check=False); jobq.drain(m,log); x=m.r32(0xe04b90)+0x2f4c; m.w32(x,m.r32(x)+20)
    L=[(k,nm(w[3]),'%x'%w[5],w[6],'-') for k,(q,w,b) in enumerate(log)]; C=[x for x in L if x[2]!='0']; print(sn,'picture',i,len(L),'jobs, with condition',len(C)); [print('  ',x) for x in C[:4]+C[-2:]]
    print('  different (cond, value):',collections.Counter((x[2],x[3]) for x in C)); print('  order:',' '.join('%s%s'%(x[1],'*' if x[2]!='0' else '') for x in L if 1)[:2500])
