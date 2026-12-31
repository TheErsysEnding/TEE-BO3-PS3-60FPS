# all calls of the copy function 4100 and the fill function 4128 of r_shaderpatch_ps3: address, size, overlap, alignment
import sys; sys.path.insert(0,'@BO3@/build/wf1/spe_draw/sim'); from draw import *
sn=sys.argv[1]; S=DSim(sn); m=S.m; S.picture(); m.call(SPUOPT,12,0x4100,0x4128); S.rest(); m.call(SPUOPT,12,0)
b=open(D+'sim/out/trace.bin','rb').read(); R=[struct.unpack_from('<10I',b,i) for i in range(0,len(b),40)]; R=[r for r in R if r[9]==0xbe8680]; print(len(R),'calls')
for pc in (0x4100,0x4128):
    Q=[r for r in R if r[1]==pc]; H=collections.Counter(); ov=0; al=collections.Counter(); u=0; by=collections.Counter(); byu=collections.Counter()
    for job,p,lr,r3,r4,r5,r6,r7,c,pr in Q:
        n=(r5&0xfffffff0)>>4; H[n if n<8 else n//8*8]+=1; u+=n; al[(r3&15,r4&15)]+=1; by[lr-4]+=1; byu[lr-4]+=n
        if pc==0x4100 and 0<((r3&~15)-(r4&~15))<n*16: ov+=1
    print('%x calls %d units %d overlap %d'%(pc,len(Q),u,ov)); print('  units (16 bytes) -> calls',sorted(H.items())[:40]); print('  align',al.most_common(10)); print('  callers',[('%x'%a,k,byu[a]) for a,k in by.most_common(20)])
