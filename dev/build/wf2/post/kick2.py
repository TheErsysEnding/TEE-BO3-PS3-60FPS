"""kick2.py: static check: which code of the game can hand the command list to the chip (put register), and does the call tree between the first copy (3d5218) and our hook (3d52ac) reach it?"""
from t_cube import *
import collections, mmap, glob
# 1. pointers to the control registers of the chip (put = +40, get = +44) in the memory of the snapshot
for a in (0xa79bd4,): print('context pointer',hex(m.r32(a)),'context',hex(c),'callback',hex(m.r32(c+12)))
hits=[]
for base,size in ((0xde0000,0x1f00000-0xde0000),(0x1f00000,0x1100000)):
    for a in range(base,base+size,0x10000):
        if not m.mapped(a): continue
        try: b=m.read(a,0x10000)
        except Exception: continue
        for v in (0x40100000,0x40100040,0x40100044):
            i=b.find(struct.pack('>I',v))
            while i>=0:
                if i%4==0: hits.append((a+i,v))
                i=b.find(struct.pack('>I',v),i+1)
print('places that hold the address of the control registers:',[(hex(a),hex(v)) for a,v in hits][:20])
f=open('@BO3@/input/EBOOT.elf','rb').read(); ph=struct.unpack('>Q',f[32:40])[0]; W={}
for i in range(struct.unpack('>H',f[56:58])[0]):
    t,fl,off,va,pa,fs,ms,al=struct.unpack_from('>IIQQQQQQ',f,ph+56*i)
    if t==1 and fl&1: base=va; code=struct.unpack('>%dI'%(fs//4),f[off:off+fs])
s16=lambda v:(v&0xffff)-((v&0x8000)<<1); G={a for a,_ in hits}; use=collections.defaultdict(list)
for i,w in enumerate(code):
    if w>>26 in (32,14,33) :
        ra=w>>16&31; d=s16(w)
        for j in range(i-1,max(0,i-60),-1):
            x=code[j]
            if x>>26==15 and x>>21&31==ra and x>>16&31==0:
                v=((x&0xffff)<<16)+d
                if v&0xffffffff in G: use[v].append(base+4*i)
                break
            if x>>21&31==ra and x>>26 in (32,14,15): break
print('code that loads them:',{hex(k):[hex(x) for x in v][:12] for k,v in use.items()})
# 2. call tree
def func(a):
    """addresses of all calls and jumps out of the function that begins at a (up to its last blr before the next prologue)"""
    seen=set(); todo=[a]; out=set(); ind=0
    while todo:
        p=todo.pop()
        while p not in seen:
            seen.add(p); w=code[(p-base)//4]; op=w>>26
            if op==18:
                t=(p if not w&2 else 0)+((w&0x3fffffc)-((w&0x2000000)<<1))
                if w&1: out.add(t); p+=4; continue
                if abs(t-a)<0x6000: p=t; continue
                out.add(t); break
            if op==16:
                t=p+s16(w&0xfffc); todo.append(t); p+=4; continue
            if op==19 and w>>1&1023==16 and w>>21&31==20: break
            if op==19 and w>>1&1023==528: ind+=1; 
            if op==19 and w>>1&1023==528 and not w&1: break
            p+=4
    return out,ind,seen
start=[0x3c0774,0x426fc0,0x426ffc,0x428fdc,0x3bf060,0x3db9a8]; T={}; todo=list(start); kick={x for v in use.values() for x in v}
while todo:
    a=todo.pop()
    if a in T or not base<=a<base+4*len(code): continue
    o,ind,s=func(a); T[a]=(o,ind,s); todo+=list(o)
    if len(T)>4000: break
print('functions reached between the two draws: %d, with calls through registers: %d'%(len(T),sum(1 for v in T.values() if v[1])))
bad=[(hex(a),[hex(k) for k in kick if k in v[2]]) for a,v in T.items() if any(k in v[2] for k in kick)]
print('of them load the control registers:',bad)
ex=set(); 
# 3. what the run really executes between the two places
try:
    log=[]; 
    m.close()
except Exception as e: print(e)
