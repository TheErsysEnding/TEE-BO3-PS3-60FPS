import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections, struct
snap=sys.argv[1]; m=sv.mk(snap); A=0x2c71060; N=0x2c71460; f3=lambda a: tuple(round(x,1) for x in struct.unpack('>3f',m.read(a,12)))
print('at the start',m.r32(N),[m.r32(A+4*i) for i in range(min(m.r32(N),40))])
C=collections.Counter(); L=[]; first=[0]
def h(m):
    ent=m.regs.r[5]&0xffffffff; n=(ent-0x17bb2e8)//848; q=m.regs.r[4]&0xffffffff; o=m.regs.r[3]&0xffffffff; L.append((n,q,o)); C[n]+=1
    if not first[0]:
        first[0]=1; k=m.r32(N); print('list in the frame',k,[m.r32(A+4*i) for i in range(k)])
        for i in range(k):
            e=m.r32(A+4*i); b=0x17bb2e8+e*848; print('  ent',e,'type',m.read(b+359,1)[0],'model+494',m.read(b+494,2).hex(),'contents %08x'%m.r32(b+404),'origin',f3(b+432),'box',f3(b+380),f3(b+392),'mins',f3(b+356+0) if 0 else '')
    return 'original'
m.hook(0x66d4d0,py=h,log=False); r=sv.frame(m); print(r.n,len(L),'pairs',C.most_common(40))
