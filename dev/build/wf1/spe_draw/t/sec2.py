import sys; sys.path.insert(0,'@BO3@/build/wf1/spe_draw/sim'); from draw import *
S=DSim('fire'); m=S.m; S.picture(); S.rest(); k0=len(S.done)
try: r=S.picture(); print('second picture:',r.stop)
except Exception as e: print('ERR',str(e)[:300])
print(collections.Counter(S.name(j) for j in S.jobs)); print(len(S.done)-k0,'jobs done in the second; last',[S.name(j) for j in S.done[-12:]])
for j in S.jobs:
    x=struct.unpack('>32I',j.b); print(S.name(j),j.nr,j.tries,'cond %x val %x now %s'%(j.cond,j.val,'%x'%m.r32(j.cond) if j.cond else '-'),j.res and [x for x in j.res][:9],' '.join('%x'%v for v in x))
j=S.jobs[0]; f=m.r32(m.r32(j.mod+8)); print('function %x'%f)
m.option and None
x=struct.unpack('>32I',j.b)
# registers at the end of the refusing call: step through with a list of executed addresses
try:
    m.w32(JOBAT+0x500,0)
    a=JOBAT+0x80*8; m.write(a,j.b); t=m.regs.r[13]&0xffffffff; old=m.r32(t-0x7000); m.w32(t-0x7000,a); g=m.r32(j.mod+8)
    r=m.call(m.r32(g),a,regs={'r2':m.r32(g+4)},trace=True) if 0 else m.call(m.r32(g),a,regs={'r2':m.r32(g+4)})
    print('r3',r.r3,'instr',r.n)
except Exception as e: print(e)
