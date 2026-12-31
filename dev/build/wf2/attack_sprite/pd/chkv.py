import sys,struct,subprocess; A=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/fpload']; from snapmem import Snap
sn=A[0]; S=Snap(sn); FE=S.u32(0xe0be58); print('front end %x'%FE,[ '%x'%int(v) for v in S.words(0xe0be40,16)])
def sim(v):
    b=subprocess.run(['wsl','-e','cat','/tmp/fxjob/%s_%s.out'%(v,sn)],stdin=subprocess.DEVNULL,capture_output=True).stdout; o=0; T={}
    while o<len(b):
        a,n=struct.unpack_from('>2I',b,o); d=b[o+8:o+8+n]; o+=8+n
        if FE+0x40000<=a<FE+0x44000 and n==16: T[(a-FE-0x40000)//16]=d
    return T
T=sim('old'); print(len(T),'simulated surfaces; the first:',[(k,struct.unpack('>IIHH',T[k][:12])) for k in sorted(T)[:6]])
import collections
for d in (FE,):
    M=[S.rd(d+0x40000+16*i,16) for i in range(1024)]; same=sum(M[k][:12]==T[k][:12] for k in T); print('memory: count',S.u32(d+0xd5a28),'same entries',same,'of',len(T)); print([struct.unpack('>IIHHI',x) for x in M[:6]])
