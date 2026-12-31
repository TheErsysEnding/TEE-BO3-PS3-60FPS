"""Pause after a load without a place, live in the running game:  backoff.py ab [rounds] [ms ...] | count [seconds] [ms] | off"""
import sys,struct,time,re; sys.path.insert(0,'@BO3@/src'); ARG=sys.argv[1:]; sys.argv=['x']
from abw import *; import ldfile,scantest
E=open('@BO3@/build/patch/zm_all6.elf','rb').read(0xe00000); W=scantest.W; H=((0x433828,0x4324d8,'tex_scan'),(0x433650,0x431990,'tex_done'),(0x4336b8,0x431990,'tex_done'))
for a,o,_ in H: assert struct.unpack_from('>I',E,a-0x10000)[0]==bl(a,o),hex(a)
OFF='; '.join('code %x %08x'%(a,bl(a,o)) for a,o,_ in H)
def on(s): return '; '.join('code %x %08x'%(a,bl(a,s[n])) for a,o,n in H)
if __name__=='__main__':
    c=ARG[0]; A=[int(x) for x in ARG[1:]]; f=ftp(); send(f,OFF,20,2)
    if c=='ab':
        ldfile.load(f,[(W,bytes(64))]); V=[('ohne',OFF)]
        for i,ms in enumerate(A[1:] or [100]): b,s=scantest.make(ms,scantest.AT+0x200*i); ldfile.load(f,[(scantest.AT+0x200*i,b)]); V.append(('Pause %d ms'%ms,on(s)))
        abw(f,V,A[0] if A else 16); send(f,OFF,20,2)
    f.quit()
