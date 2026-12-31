"""kick5.py: everything that runs between the first copy and our hook (3d521c..3d52ac), and all calls in these functions that did not run this time"""
from t_cube import *
f=open('@BO3@/input/EBOOT.elf','rb').read(); ph=struct.unpack('>Q',f[32:40])[0]
for i in range(struct.unpack('>H',f[56:58])[0]):
    t,fl,off,va,pa,fs,ms,al=struct.unpack_from('>IIQQQQQQ',f,ph+56*i)
    if t==1 and fl&1: base=va; code=struct.unpack('>%dI'%(fs//4),f[off:off+fs])
print('callback code %x'%m.r32(m.r32(c+12)))
m.hook(0x3d521c,stop=True); R=m.go(m.start(0x3d5ae0,(vp,)),check=False); print('stopped at %x'%m.regs.pc,R); m.unhook(0x3d521c); m.hook(0x3d52ac,stop=True)
m.option('mode',1); m.clearprofile(); q=m.go(check=False); print('then at %x'%m.regs.pc); P=m.profile(); F=P.functions(); print(len(F),'functions,',sum(x[1] for x in F),'instructions')
ran={int(x['a']) for x in P.A}; ext={}
for x in F:
    a=x[0]; print('  %x %-40s own %d calls %d'%(a,m.name(a)[:40],x[1],x[4]))
t=m.fstarts(); import numpy as np
for x in F:
    a=x[0]; e=int(t[t.searchsorted(a,'right')]) if t.searchsorted(a,'right')<len(t) else a+0x1000
    for p in range(a,e,4):
        w=code[(p-base)//4]
        if w>>26==18 and w&1 and p not in ran:
            d=p+((w&0x3fffffc)-((w&0x2000000)<<1)); ext.setdefault(d,[]).append(p)
        if w>>26==19 and w>>1&1023==528 and w&1 and p not in ran: ext.setdefault('register',[]).append(p)
print('calls that did not run:'); [print('  ->',('%x %s'%(d,m.name(d)[:50]) if isinstance(d,int) else d),'from',['%x'%p for p in v][:8]) for d,v in sorted(ext.items(),key=lambda x:str(x[0]))]
m.close()
