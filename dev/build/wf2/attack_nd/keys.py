import sys, io, contextlib, collections
b=io.StringIO(); sn=sys.argv[1] if len(sys.argv)>1 else 'fire'
with contextlib.redirect_stdout(b): import mats
S=mats.S; u=S.u32; name=mats.name
fd=u(0x195b7f0+6248); vp=u(fd+0xda2cc); T=u(vp+1904)
for i in range(24):
    a,n=u(T+48*i),u(T+48*i+4)
    if not n: continue
    K=[int(x) for x in S.arr(a,8*n).copy().view('>u8')]; so=collections.Counter(k>>58 for k in K)
    print('list %d n %d sorts %s'%(i,n,dict(so)),'types',dict(collections.Counter(k>>16&0xf for k in K)) if 0 else '', [ '%016x %s'%(k,name(u(u(0x1975580+4*(k>>32&0xfff))))[:44]) for k in (K[:3] if i not in (13,17,21) else K)])
