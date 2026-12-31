"""pools.py: records of the lists (state, head, finished?) and use of the command memory in the snapshots; piece by piece who owns what"""
import json,struct,mmap,os,sys
class Snap:
    def __init__(s,r):
        s.R=[]; F={}
        if r.startswith('frame'):
            h=open('@BO3@/logs/snap/%s/frame.cmd'%r,'rb'); m=mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ); p=64
            while p<len(m)-8: a,n=struct.unpack('>2I',m[p:p+8]); s.R.append((a,n,m,p+8)); p+=8+n
            return
        p='@BO3@/logs/snap/%s/'%r
        for a,n,f,o in json.load(open(p+'snap.json'))['regions']:
            f=os.path.normpath(os.path.join(p,f))
            if f not in F: h=open(f,'rb'); F[f]=mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ)
            s.R.append((int(a,16),n,F[f],o))
    def b(s,a,n):
        for x,l,f,o in s.R:
            if x<=a and a+n<=x+l: return f[o+a-x:o+a-x+n]
        return None
    def u(s,a): q=s.b(a,4); return struct.unpack('>I',q)[0] if q else None
if __name__=='__main__':
    for r in sys.argv[1:] or ['r20','r20c','fire','karte']:
        try: m=Snap(r)
        except Exception as e: print(r,e); continue
        if r.startswith('frame'): continue
        print('==',r,'limit',hex(m.u(0x1b7e508) or 0),'block now',hex(m.u(0xe0be58) or 0),'call block',hex(m.u(0x1980000+29824+120) or 0))
        for fd in (0x1997400,0x1a8ac80):
            pool=m.u(fd+0xca508)
            print(' fd %x pool %x number %x counter %x'%(fd,pool,m.u(fd+0xca60c),m.u(fd+0xda268)))
            for k in range(31):
                st=m.u(fd+0xda2d0+4*k); s=[m.u(fd+0xda350+48*k+4*i) for i in range(12)]
                if st or s[5]:
                    h=s[5]; print('   list %2d state %x head %8x (+%6x) words %s num %x'%(k,st,h,h-pool if h else 0,' '.join('%08x'%(m.u(h+4*i) or 0) for i in range(6)) if h else '',s[3]))
