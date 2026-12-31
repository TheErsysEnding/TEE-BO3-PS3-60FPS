import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections
snap=sys.argv[1]
for new in (True,False):
    m=sv.mk(snap,new=new); t0=m.r32(0x1744a00+2412); print('new' if new else 'old', 'time',t0, 'frame time words',[hex(x) for x in m.r32(0x1744a00+2400,8)])
    for i in range(4):
        r=m.call(0x328340,t0+50*(i+1),limit=10**8,check=False); print(i,r.n,m.where(r)[:400]); 
    print(collections.Counter(x[0] for x in m.seen2).most_common(20)); m.close()
