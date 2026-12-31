import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections
snap=sys.argv[1]; m=sv.mk(snap); m.costs('game'); m.option('mode',2); m.option('coldcache')
r=sv.frame(m); print(r.n, m.where(r)[:80]); W=[(a,b) for a,o,b in m.changed() if 0x2c96300<=a<0x2ca0000]; m.reset()
for a,b in W: m.write(a,b)
m.clearprofile(); r=sv.frame(m); p=m.profile(); MS=3192e3
print('instr',r.n,'cycles ms',r.cyc/MS)
F=p.functions(); 
print('  own ms   instr    calls  incl ms   function')
for x in sorted(F,key=lambda x:-x[6])[:170]: print('%8.3f %8d %7d %8.3f  %s'%(x[2]/MS,x[1],x[4],x[6]/MS,m.name(x[0])))
