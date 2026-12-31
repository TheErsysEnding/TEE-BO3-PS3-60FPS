"""dead.py [image.bin] [prof files...]: code of the SPE program r_draw_depth that can never be reached (from the entry 12028, over calls, jumps, jump tables and addresses in constants and data)"""
import sys, struct, re
img=sys.argv[1] if len(sys.argv)>1 else '@BO3@/build/spe/r_draw_depth.bin'; B=open(img,'rb').read(); n=len(B)//4; W=struct.unpack('>%dI'%n,B)
def s(v,b): return v-(1<<b) if v>>(b-1)&1 else v
def succ(i):
    """following addresses (word numbers), address constants"""
    w=W[i]; o9=w>>23; o11=w>>21; o7=w>>25; N=[]; C=[]
    i16=s(w>>7&0xffff,16)
    if o9 in(0x64,0x66): N.append(i+i16) if o9==0x66 or o9==0x64 else 0
    if o9==0x66 or o9==0x64: return ([i+i16]+([i+1] if o9==0x66 else []),C)            # brsl 66 , br 64
    if o9==0x60: return ([(w>>7&0xffff)],C)
    if o9 in (0x62,): return ([(w>>7&0xffff),i+1],C)
    if o9 in (0x40,0x42,0x44,0x46): return ([i+i16,i+1],C)          # brz brnz brhz brhnz
    if o11==0x1a8: return ([],C)                                      # bi
    if w==0: return ([],C)                                            # stop
    if o11==0x000 : return ([i+1],C)
    if o7==0x21: C.append(w>>7&0x3ffff)                              # ila
    return ([i+1],C)
END=0x155a0//4
T=set(); seen=set(); st=[0x12028//4,0]; ptr=set()
def scan():
    while st:
        i=st.pop()
        while 0<=i<END and i not in seen:
            seen.add(i); N,C=succ(i)
            for c in C:
                k=(c-0x4000)//4
                if c%4==0 and 0<=k<END: ptr.add(k)
            if not N: break
            for x in N[:-1]: st.append(x)
            if len(N)==1 and N[0]!=i+1: st.append(N[0]); break
            i=N[-1]
scan()
# data words that look like code addresses, and constants
data=[k for k in range(n) if 0x4000<=W[k]<0x4000+len(B) and W[k]%4==0]
print('code reached directly: %d bytes; pointers in constants %d, words in the image that look like addresses %d'%(4*len(seen),len(ptr),len(data)))
def table(k):
    t=[]
    while k<n and 0x4000<=W[k]<0x4000+4*END and W[k]%4==0: t.append((W[k]-0x4000)//4); k+=1
    return t
TB={}
for r in range(9):
    a=len(seen)
    for k in list(ptr):
        t=table(k)
        if t: TB[k]=t; st.extend(x for x in t if x not in seen)
    for k in list(ptr):
        if k not in seen and W[k]!=0: st.append(k)
    for k in data:
        t=(W[k]-0x4000)//4
        if t<END and t not in seen and k not in seen and k>=END: st.append(t); T.add(t)
    scan()
    if len(seen)==a: break
print('with all pointers: %d bytes'%(4*len(seen)))
print('tables',{'%x'%(4*k):['%x'%(4*x) for x in t] for k,t in TB.items()}); print('from data:',['%x'%(4*t) for t in sorted(T)]); print('from constants:',['%x'%(4*t) for t in sorted(ptr)])
R=[]; i=0
while i<END:
    if i not in seen:
        j=i
        while j<END and j not in seen: j+=1
        if j-i>=12: R.append((4*i,4*j))
        i=j
    else: i+=1
for a,b in R:
    if a<0x15300: q=W[a//4:b//4]; print('%x..%x %d bytes, zero words %d, first %s'%(a,b,b-a,sum(x==0 for x in q),' '.join('%08x'%x for x in q[:4])))
