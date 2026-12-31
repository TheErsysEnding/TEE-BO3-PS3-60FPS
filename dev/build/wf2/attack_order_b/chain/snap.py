"""snap.py: memory of an older snapshot (r20 / fire): u(a), f(a), arr(a,n,t), dump(a,n)"""
import sys,struct,json,mmap,numpy as np
class S:
    def __init__(s,n='r20'):
        p='@BO3@/logs/snap/%s/'%n; f=open(p+'mem.bin','rb'); s.d=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ); s.R=[(int(a,16),l,o) for a,l,x,o in json.load(open(p+'snap.json'))['regions']]
    def off(s,a,n=4):
        for b,l,o in s.R:
            if b<=a and a+n<=b+l: return o+a-b
        raise KeyError(hex(a))
    def u(s,a): return struct.unpack_from('>I',s.d,s.off(a))[0]
    def h(s,a): return struct.unpack_from('>H',s.d,s.off(a,2))[0]
    def b(s,a): return s.d[s.off(a,1)]
    def f(s,a): return struct.unpack_from('>f',s.d,s.off(a))[0]
    def arr(s,a,n,t='>u4'): t=np.dtype(t); return np.frombuffer(s.d,t,n,s.off(a,n*t.itemsize))
    def dump(s,a,n,w=8):
        for i in range(0,n,w): print('%08x '%(a+4*i)+' '.join('%08x'%s.u(a+4*i+4*k) for k in range(min(w,n-i))))
if __name__=='__main__':
    m=S(sys.argv[1]); m.dump(int(sys.argv[2],16),int(sys.argv[3],0))
