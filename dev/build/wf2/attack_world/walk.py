"""walk.py: own small walker over a recording frameN: main stream from the header, prints or returns (address, method, values, depth of call)"""
import mmap, struct, sys
class Fr:
    def __init__(s,name):
        f=open('@BO3@/logs/snap/%s/frame.cmd'%name,'rb'); s.m=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ); s.h=struct.unpack('>16I',s.m[:64]); s.main=64; s.nmain=None
    def w(s,a):
        return struct.unpack_from('>I',s.m,64+a-0x30000000)[0]
    def rd(s,a,n): return s.m[64+a-0x30000000:64+a-0x30000000+n]
if __name__=='__main__':
    F=Fr(sys.argv[1]); print(['%x'%x for x in F.h], len(F.m))
