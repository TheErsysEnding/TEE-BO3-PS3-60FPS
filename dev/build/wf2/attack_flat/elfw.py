"""elfw.py: words of an ELF: elfw.py file addr[+n] ..  (hex)"""
import struct,sys
class Elf:
    def __init__(s,p):
        s.b=open(p,'rb').read(); b=s.b; ph=struct.unpack('>Q',b[32:40])[0]; k=struct.unpack('>H',b[56:58])[0]; s.S=[]
        for i in range(k):
            t,fl,off,va,pa,fs,ms,al=struct.unpack('>IIQQQQQQ',b[ph+56*i:ph+56*i+56])
            if t==1: s.S.append((va,fs,off))
    def r(s,a,n=4):
        for va,fs,off in s.S:
            if va<=a and a+n<=va+fs: return s.b[off+a-va:off+a-va+n]
    def u(s,a): q=s.r(a); return struct.unpack('>I',q)[0] if q else None
if __name__=='__main__':
    e=Elf(sys.argv[1])
    for x in sys.argv[2:]:
        a,_,n=x.partition('+'); a=int(a,16); n=int(n or '1'); print('%x:'%a,' '.join('%08x'%(e.u(a+4*i) or 0) for i in range(n)))
