"""stackspu.py: deepest stack of the job by static analysis of version 19's image: frame of every function + deepest callee; indirect calls = deepest of the functions whose address is taken (list printed)"""
import struct,sys
sys.setrecursionlimit(10000)
b=open('@BO3@/build/spe/new/r_draw_depth.bin','rb').read(); W=struct.unpack('>%dI'%(len(b)//4),b); end=0x15500
def s16(x): return (x^0x8000)-0x8000
def s10(x): return (x^0x200)-0x200
from collections import defaultdict
calls=set(); 
for i in range(end//4):
    w=W[i]; op9=w>>23; t=4*i+s16((w>>7)&0xffff)*4&0x3ffff
    if op9==0x066: calls.add(t)
taken={w-0x4000 for i,w in enumerate(W) if i>=end//4 and 0x4000<=w<0x4000+end and w%4==0}
for i in range(end//4):
    w=W[i]
    if w>>25==0x21:
        x=((w>>7)&0x3ffff)-0x4000
        if 0<=x<end and x%4==0: taken.add(x)
F={}
def walk(f):
    """blocks of a function: returns frame size, direct calls with the frame at that moment, tail jumps, has indirect call"""
    seen={}; st=[(f,0,{})]; frame=0; C=[]; ind=[]; tails=[]
    while st:
        a,fr,K=st.pop()
        if a in seen or not 0<=a<end: continue
        seen[a]=1; w=W[a//4]; op9=w>>23; op8=w>>24; op11=w>>21; rt=w&127; ra=(w>>7)&127; rb=(w>>14)&127; t=a+s16((w>>7)&0xffff)*4&0x3ffff; K=dict(K)
        if op9==0x081: K[rt]=s16((w>>7)&0xffff)           # il
        elif op8==0x1c and rt==1 and ra==1: fr-=s10((w>>14)&0x3ff); frame=max(frame,fr)       # ai $1,$1,x
        elif op11==0x0c0 and rt==1 and ra==1 and rb in K: fr-=K[rb]; frame=max(frame,fr)       # a $1,$1,$x
        elif op11==0x0c0 and rt==1 and rb==1 and ra in K: fr-=K[ra]; frame=max(frame,fr)
        if op9==0x064:
            if t in calls and t!=f and fr==0: tails.append(t)
            else: st.append((t,fr,K))
            continue
        if op9==0x066: C.append((t,fr,a)); st.append((a+4,fr,K)); continue
        if op9 in (0x040,0x042,0x044,0x046): st.append((t,fr,K)); st.append((a+4,fr,K)); continue
        if op11==0x1a9: ind.append((fr,a)); st.append((a+4,fr,K)); continue
        if op11==0x1a8 or w>>21==0: 
            if op11==0x1a8 and ra!=0:           # jump table: bi $x
                for j in range(a//4+1,a//4+40):
                    x=W[j]
                    if x>>21==0 and x!=0 and 0x4000<=x<0x4000+end: st.append((x-0x4000,fr,K))
                    elif x>>21==0: continue
                    else: break
            continue
        st.append((a+4,fr,K))
    return frame,C,tails,ind
memo={}
def depth(f,stack=()):
    if f in memo: return memo[f]
    if f in stack: return (0,('recursion %x'%f,))
    frame,C,tails,ind=F.setdefault(f,walk(f)); best=(frame,('%x(%d)'%(f,frame),))
    for t,fr,a in C:
        d,p=depth(t,stack+(f,))
        if fr+d>best[0]: best=(fr+d,('%x(%d)'%(f,fr),)+p)
    for t in tails:
        d,p=depth(t,stack+(f,))
        if d>best[0]: best=(d,('%x>'%f,)+p)
    memo[f]=best; return best
if __name__=='__main__':
    for f in (0x12028,0x1a8,0x3950,0xfa18,0xa9a8,0x3af8,0xfb98,0xe418,0x100): d,p=depth(f); print('%x: %d'%(f,d),' '.join(p))
    print('functions with their address taken:'); 
    for f in sorted(taken): d,p=depth(f); print('  %x: %d %s'%(f,d,' '.join(p[:8])))
    I={f:v[3] for f,v in F.items() if v[3]}; print('indirect calls in',{hex(f):[(hex(a),fr) for fr,a in v] for f,v in I.items()})
