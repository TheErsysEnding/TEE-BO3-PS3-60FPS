import sys; from base import *
m=mk('fire','main')
for n,h in sorted(m._imp.items(), key=lambda x:x[1]):
    if 'lwcond' in n or 'lwmutex' in n or 'ppu_thread' in n or 'Pad' in n or 'Sysutil' in n: print('%x %s'%(h-16,n))
b=m.r32(0xded9f8)
for a in (0x18434,): pass
print('mutex e48998',['%08x'%x for x in m.r32(0xe48998,6)],'cond e489b0',['%08x'%x for x in m.r32(0xe489b0,3)])
