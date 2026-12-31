"""deadspu.py: dead code and depth of the stack in version 19's image of r_draw_depth (reachability over jumps, calls, tables and code addresses)"""
import struct,collections,sys
b=open('@BO3@/build/spe/new/r_draw_depth.bin','rb').read(); W=struct.unpack('>%dI'%(len(b)//4),b); end=0x15500
def s16(x): return (x^0x8000)-0x8000
ptr={w-0x4000 for i,w in enumerate(W) if 0x4000<=w<0x4000+end and w%4==0}
for i in range(end//4):
    w=W[i]
    if w>>25==0x21: x=((w>>7)&0x3ffff)-0x4000; ptr|={x} if 0<=x<end and x%4==0 else set()
def info(a):
    w=W[a//4]; op9=w>>23; op11=w>>21; t=a+s16((w>>7)&0xffff)*4&0x3ffff
    if op9==0x064: return 'j',t
    if op9==0x066: return 'c',t
    if op9 in (0x040,0x042,0x044,0x046): return 'b',t
    if op9==0x060: return 'j',(((w>>7)&0xffff)*4-0x4000)&0x3ffff
    if op9==0x062: return 'c',(((w>>7)&0xffff)*4-0x4000)&0x3ffff
    if op11==0x1a8: return 'r',None
    if op11==0x1a9: return 'i',None          # bisl
    if w>>21==0: return 'r',None
    return 'n',None
seen=set(); st=[0x12028]+list(ptr)
while st:
    a=st.pop()
    if a in seen or not 0<=a<end: continue
    seen.add(a); k,t=info(a)
    if t is not None: st.append(t)
    if k in 'cbni': st.append(a+4)
R=[]
for i in range(end//4):
    if 4*i not in seen:
        if R and R[-1][1]==4*i: R[-1][1]=4*i+4
        else: R.append([4*i,4*i+4])
print('reached',len(seen),'of',end//4,'words; not reached (>= 5 words):'); print([(hex(x),hex(y),(y-x)//4) for x,y in R if y-x>=20])
if len(sys.argv)>1:
    for x,y in R:
        if y-x>=20: print(hex(x),' '.join('%08x'%W[i] for i in range(x//4,min(y//4,x//4+10))))
