import sys,struct; sys.argv=['x']; from tst import *
m=mach('fire','main',(),()); seen={}
for lo,hi in ((0xdd0000,0x2c90000),):
    d=m.read(lo,hi-lo); W=struct.unpack('>%dI'%((hi-lo)//4),d)
    for i,t in enumerate(W[:-6]):
        if 0xdd0000<t<0x2c90000 and not t&3 and W[i+1]<0x2000 and t+40<hi:
            j=(t-lo)//4; n=W[j]
            if 0x10000<n<0xdd0000:
                s=m.read(n,40).split(b'\0')[0]
                if len(s)>3 and all(32<c<127 for c in s) and W[i+5] in (0,0xe467d0,0xe46790,0xe46890,0xe46810,0xe46850,0xe46750) : seen.setdefault(t,(s.decode(),[]))[1].append(lo+4*i)
T=sorted(seen)
for t in T:
    w=[m.r32(t+4*k) for k in range(10)]
    if w[9] or not (0x1cc5000<=t<0x1cc6000): print('%x %-30s definitions %s | %s'%(t,seen[t][0],['%x'%a for a in seen[t][1]][:5],' '.join('%x'%v for v in w)))
print(len(T))
m.close()
