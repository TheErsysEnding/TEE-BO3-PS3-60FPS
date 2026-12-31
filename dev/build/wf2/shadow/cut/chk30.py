"""chk30.py elf: which words of r_draw_depth does a finished version change, and do they touch the places of the part 'cut'?"""
import struct, sys, mmap
A0=0xbc8280; old=open('@BO3@/build/spe/r_draw_depth.bin','rb').read(); N=len(old)
def seg(p):
    f=open(p,'rb'); E=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ); ph,n=struct.unpack_from('>Q',E,32)[0],struct.unpack_from('>H',E,56)[0]
    return E,[struct.unpack_from('>2I6Q',E,ph+56*i) for i in range(n)]
def rd(p,a,n):
    E,S=seg(p)
    for t,fl,o,v,pp,fs,ms,al in S:
        if t==1 and v<=a<v+fs: return E[o+a-v:o+a-v+n]
if __name__=='__main__':
    p=sys.argv[1]; d=rd(p,A0,N); L=[a for a in range(0,N,4) if d[a:a+4]!=old[a:a+4]]
    # ranges of changed words
    R=[]
    for a in L:
        if R and a-R[-1][1]<=16: R[-1][1]=a
        else: R.append([a,a])
    print(p,len(L),'words changed in r_draw_depth; ranges (address of the executable):'); print('  '.join('%x..%x'%(A0+x,A0+y) if x!=y else '%x'%(A0+x) for x,y in R))
    mine=[0x2f74,0x3ab8,0x51d8,0xfb58]+list(range(0x15d10,0x15d80,4)); print('mine touched by others:',['%x'%(A0+a) for a in mine if a in L] or 'none')
    print('4ab0 (sim):',d[0x4ab0:0x4ab4].hex(),' place 40f8cc:',rd(p,0x40f8cc,4).hex(),' 40f8bc..40f8dc:',rd(p,0x40f8bc,32).hex())
    open('@BO3@/build/wf2/shadow/cut/base30.bin','wb').write(d)
