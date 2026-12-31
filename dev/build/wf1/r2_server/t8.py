"""t8.py snap part fn..: like t7.py with one of my parts loaded: causes of the time of its functions (names) and of game functions; hot instructions of the part"""
import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections, cmpsv
snap,parts=sys.argv[1],sys.argv[2].split(','); X,S=cmpsv.extra(parts); m=sv.mk(snap,extra=X); m.costs('game'); m.option('mode',2); m.option('coldcache'); MS=3192e3
FN=[(S[x] if x in S else int(x,16),x) for x in sys.argv[3:] if x!='hot']; hot='hot' in sys.argv
names=['issue','latency','load','unit','jump','wrong','text','L2','memory','page','LHS','TLB','sync','agen','compare']
lo=min(v for v in S.values()); hi=max(v for v in S.values())+0x4000
for n,r in cmpsv.steps(m,snap):
    p=m.profile(); F={x[0]:x for x in p.functions()}; A=p.A
    print('==',n,r.n,'%.3f ms'%(r.cyc/MS)); q=A[(A['a']>=lo)&(A['a']<hi)]; w=q['w'].sum(0)
    ent=max(1,int(q['n'][q['a']==S.get('link:rl_link',lo)].sum()) if len(q) else 1)
    print('  parts own %.4f ms %d instr, per entry %.0f cycles %.0f instr'%(q['c'].sum()/MS,q['n'].sum(),q['c'].sum()/ent,q['n'].sum()/ent),' '.join('%s %.0f%%'%(k,100*v/max(1,q['c'].sum())) for k,v in sorted(zip(names,w),key=lambda z:-z[1]) if v>.01*q['c'].sum()))
    if len(sys.argv)>3 and sys.argv[-1]=='hot': 
        for x in sorted(q,key=lambda x:-x['c'])[:28]: print('     %x n %d c/n %.0f'%(x['a'],x['n'],x['c']/max(1,x['n'])),' '.join('%s %.0f'%(k,v/max(1,x['n'])) for k,v in zip(names,x['w']) if v/max(1,x['n'])>3))
    for f,nm in FN:
        if f in F: x=F[f]; print('  %s own %.3f incl %.3f ms calls %d (%.0f cycles, %.0f instr per call)'%(nm,x[2]/MS,x[6]/MS,x[4],x[2]/max(1,x[4]),x[1]/max(1,x[4])))
    m.clearprofile()
