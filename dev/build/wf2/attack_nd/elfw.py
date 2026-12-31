"""elfw.py: words of an ELF by address"""
import struct
class Elf:
    def __init__(s,p):
        s.d=open(p,'rb').read(); ph,=struct.unpack_from('>Q',s.d,0x20); n,=struct.unpack_from('>H',s.d,0x38); s.S=[]
        for i in range(n):
            t,f,o,v,pa,fs,ms,al=struct.unpack_from('>IIQQQQQQ',s.d,ph+56*i)
            if t==1 and fs: s.S.append((v,o,fs))
    def rd(s,a,n):
        for v,o,l in s.S:
            if v<=a and a+n<=v+l: return s.d[o+a-v:o+a-v+n]
        raise KeyError('%x'%a)
    def u32(s,a): return struct.unpack('>I',s.rd(a,4))[0]
P='@BO3@/build/patch/'
if __name__=='__main__':
    import sys
    for f in ('zm_all10.elf','zm_t36.elf','zm_t36s.elf'):
        e=Elf(P+f); print(f,[('%x'%v,'%x'%l) for v,o,l in e.S])
        for a in range(0xbe8680+0x5900,0xbe8680+0x5990,4):
            w,x=e.u32(a),e.u32(a+4)
            if w&0xff80007f==0x41000004 and x&0xff80007f==0x60800004:
                h=(w>>7&0xffff)<<16|(x>>7&0xffff); print('  shortener at %x:'%h,[('%x'%e.u32(h+4*i)) for i in range(8)])
        for a in (0x24a86c,0x3cdc78,0x41f0d8,0x3cdcf4,0xb991b0,0xb99d90,0xce8970,0xcea484,0x3e4f44,0x3e5260): print('  %x: %08x'%(a,e.u32(a)),end='')
        print()
