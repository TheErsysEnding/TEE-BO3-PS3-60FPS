"""tree.py fn [depth]: functions below a function (direct calls) and the fixed addresses they store to / load from (lis pairs)"""
import sys, struct; sys.path.insert(0,'@BO3@/src'); D=open('@BO3@/input/EBOOT.elf','rb').read(); N=0xdb36cc//4; W=struct.unpack('>%dI'%N,D[:N*4]); B=0x10000
def end(f):
    i=(f-B)//4; j=i+1; far=i
    while 1:
        w=W[j]
        if w>>26==16: t=B+j*4+((w&0xfffc)-(0x10000 if w&0x8000 else 0)); far=max(far,(t-B)//4)
        if w>>26==18 and not w&1:
            d=w&0x3fffffc; d-=(d&0x2000000)<<1; t=B+j*4+d
            if f<t<f+0x8000 and t>B+j*4 and (t-B)//4<j+0x800: far=max(far,(t-B)//4)
            if j>=far and (W[j+1]>>16==0xf821 or W[j+1]==0): return B+(j+1)*4
        if w==0x4e800020 and j>=far: return B+(j+1)*4
        j+=1
def calls(f):
    e=end(f); o=[]
    for a in range(f,e,4):
        w=W[(a-B)//4]
        if w>>26==18:
            d=w&0x3fffffc; d-=(d&0x2000000)<<1; t=a+d
            if w&1 or not f<=t<e: o.append((a,t))
        elif w==0x4e800421: o.append((a,-1))
    return e,o
def glob(f,e):
    st,ld=set(),set(); regs={}
    for a in range(f,e,4):
        x=W[(a-B)//4]; op=x>>26; d,s=x>>21&31,x>>16&31; im=(x&0xffff)-(0x10000 if x&0x8000 else 0)
        if op==15 and s==0: regs[d]=(x&0xffff)<<16; continue
        if op in (12,14) and s in regs: regs[d]=regs[s]+im&0xffffffff; ld.add(('&',regs[d])); continue
        if op==15 and s in regs: regs[d]=regs[s]+((x&0xffff)<<16)&0xffffffff; continue
        if 32<=op<56 or op in (58,62):
            if s in regs: ea=regs[s]+(im&~3 if op in (58,62) else im)&0xffffffff; (st if op in (36,37,38,39,44,45,52,53,54,55,62) else ld).add(('',ea))
            if 32<=op<36 or op in (40,41,42,43,58): regs.pop(d,None)
            continue
        if op==24 and d in regs: regs[s]=regs[d]|x&0xffff; continue
        if op in (31,30,21,28,20): regs.pop(s if op!=31 else d,None)
        if op==18 and x&1: [regs.pop(r,None) for r in range(3,13)]
    return st,ld
if __name__=='__main__':
    seen={}; Q=[(int(sys.argv[1],16),0)]; mx=int(sys.argv[2]) if len(sys.argv)>2 else 6
    while Q:
        f,dp=Q.pop(0)
        if f in seen or not 0x10000<=f<0xa39000: continue
        e,c=calls(f); seen[f]=dp; st,ld=glob(f,e)
        print('%s%x..%x calls %s'%('  '*dp,f,e,' '.join('%x'%t if t>0 else 'bctrl@%x'%a for a,t in c))); s=[x for x in sorted(st)]
        if s: print('%s   STORES %s'%('  '*dp,' '.join('%x'%x[1] for x in s)))
        g=[x[1] for x in sorted(ld) if 0xe00000<x[1]<0x3000000]
        if g: print('%s   uses %s'%('  '*dp,' '.join('%x'%x for x in g)))
        if dp<mx: Q[0:0]=[(t,dp+1) for a,t in c if t>0]
