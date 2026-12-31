import sys; sys.path.insert(0,'@BO3@/src/ppc'); import ppcrun
for sn in ('fire','r20c'):
    m=ppcrun.Machine('@BO3@/build/patch/zm_t35s.elf',snap='@BO3@/logs/snap/'+sn); r=m.r32; S=r(0x16f961c); print(sn,'S %x'%S)
    for i in range(0x8c0,0xa40,32): print('  +%x: '%i,' '.join('%08x'%v for v in r(S+i,8)))
    A=r(S+0x9c8); print('  A %x'%A, ' '.join('%x'%v for v in r(A,12))); print('  A+830', ' '.join('%x'%v for v in r(A+0x830,16)))
    m.close()
