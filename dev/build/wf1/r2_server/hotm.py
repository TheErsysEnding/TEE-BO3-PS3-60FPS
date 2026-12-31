"""hotm.py snap part [fn of the game ..]: cost model of a part of mine inside the main thread's second picture: total, per call, causes, listing with cycles"""
import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections, cmpsv, mk
snap,parts=sys.argv[1],sys.argv[2].split(','); X,S=cmpsv.extra(parts); m=sv.mk(snap,who='main',extra=X); m.costs('game'); m.option('mode',2); m.option('coldcache'); MS=3192e3
names=['issue','latency','load','unit','jump','wrong','text','L2','memory','page','LHS','TLB','sync','agen','compare']
for i in range(2):
    m.clearprofile(); r=m.call(0x1e4de4,limit=10**8,check=False); p=m.profile(); A=p.A; print('picture',i,r.n,'%.3f ms'%(r.cyc/MS)); x=m.r32(0xe04b90)+0x2f4c; m.w32(x,m.r32(x)+20)
lo=min(S.values()); hi=lo+0x3000; q=A[(A['a']>=lo)&(A['a']<hi)]; w=q['w'].sum(0)
print('part own %.4f ms, %d instructions;'%(q['c'].sum()/MS,q['n'].sum()),' '.join('%s %.4f'%(k,v/MS) for k,v in sorted(zip(names,w),key=lambda z:-z[1]) if v>.01*q['c'].sum()))
F={x[0]:x for x in p.functions()}
for f in sys.argv[3:]:
    if f!='list':
        x=F.get(int(f,16)); print('  %s own %.3f incl %.3f ms calls %d'%(f,x[2]/MS,x[6]/MS,x[4]) if x else f+' not called')
if 'list' in sys.argv:
    D={}
    for l in mk.run(mk.BIN+'objdump.exe','-d','@BO3@/build/wf1/r2_server/t/%s.elf'%parts[-1]).splitlines():
        y=l.split('\t')
        if len(y)>2: D[int(y[0].strip().rstrip(':'),16)]=' '.join(y[2:])
    for x in q: print('%x n %5d cyc %6.0f  %-34s %s'%(x['a'],x['n'],x['c'],D.get(int(x['a']),'')[:34],' '.join('%s %.0f'%(k,v/max(1,x['n'])) for k,v in zip(names,x['w']) if v/max(1,x['n'])>6)))
