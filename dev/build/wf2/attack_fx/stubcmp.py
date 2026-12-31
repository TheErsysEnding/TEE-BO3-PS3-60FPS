"""stubcmp.py elf: is the shortener (job image be8680, code behind it, head) in a finished executable the one of version 19 that my tests run?"""
import sys; A=sys.argv[1:]; sys.argv=['x']
from lib import *; from snapmem import Snap
d=np.memmap(A[0],np.uint8,'r'); ph=int.from_bytes(bytes(d[32:40]),'big'); n=int.from_bytes(bytes(d[56:58]),'big'); E=[struct.unpack('>IIQQQQQQ',bytes(d[ph+56*i:ph+56*i+56])) for i in range(n)]
def er(a,k):
    for t,fl,o,va,pa,fs,ms,al in E:
        if t==1 and va<=a<va+fs: return bytes(d[o+a-va:o+a-va+k])
S=Snap('r20'); a0=0xbe8680; k=0x7000; x=er(a0,k); y=S.rd(a0,k); D=[i for i in range(0,k,4) if x[i:i+4]!=y[i:i+4]]; print('job image be8680 + 7000: words different between the executable and version 19 in memory:',len(D),[(hex(i),x[i:i+4].hex(),y[i:i+4].hex()) for i in D[:20]])
p=0xbedf80; w=struct.unpack('>36I',er(p,144)); print('stub',[hex(v) for v in w[:24]])
for i in range(35):
    if w[i]>>23==0x82 and w[i]&127==4 or w[i]>>23==0xc1 and w[i]&127==4: print('  +%x %08x'%(4*i,w[i]))
hi=next((v for v in w if v>>23==0x82 and v&127==4),0); lo=next((v for v in w if v>>23==0xc1 and v&127==4),0); h=(hi>>7&0xffff)<<16|lo>>7&0xffff; print('head at %x'%h, 'executable',er(h,32).hex(' ',4),'| version 19',S.rd(h,32).hex(' ',4))
H=struct.unpack('>8I',er(h,32)); 
# code of the shortener that the stub fetches: address in the stub's other constants
for i in range(35):
    if w[i]>>23==0x82: print('  ilhu r%d %04x'%(w[i]&127,w[i]>>7&0xffff), 'at +%x'%(4*i))
    if w[i]>>23==0xc1: print('  iohl r%d %04x'%(w[i]&127,w[i]>>7&0xffff), 'at +%x'%(4*i))
