"""stat.py snap: the jobs of two pictures of the main thread by queue, program, condition, group"""
import sys; sys.path[:0]=['@BO3@/build/wf1/r2_server','@BO3@/build/wf1/leaf_sys']; import sv, jobq, struct, collections
sn=sys.argv[1]; m=sv.mk(sn,who='main'); log=[]; jobq.prep(m,log)
for i in range(2):
    del log[:]; r=m.call(0x1e4de4,limit=10**8,check=False); jobq.drain(m,log); x=m.r32(0xe04b90)+0x2f4c; m.w32(x,m.r32(x)+20)
    C=collections.Counter(); G=collections.Counter(); N={}
    for q,w,b in log:
        pr,sz=struct.unpack('>2I',b[120:]); t=w[3]; nm=m.cstr(m.r32(t)) if hasattr(m,'cstr') else ''
        C[(q,pr,sz,w[5]!=0,w[4]!=0,t)]+=1; G[(w[4]&127)]+=1; N[t]=nm
    print(sn,'picture',i,len(log),'jobs; queues',{ '%x'%a:n for a,n in collections.Counter(x[0] for x in log).items()},'type mod 128',sorted({(t+24)&127 for t in N}))
    for (q,pr,sz,c,g,t),n in sorted(C.items(),key=lambda x:-x[1]): print('  %3d q %x prog %7x size %6d %s %s type %x %s'%(n,q,pr,sz,'COND' if c else '    ','group' if g else '     ',t,N[t]))
    print('  group address mod 128:',sorted(G.items()))
