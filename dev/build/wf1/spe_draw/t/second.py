# lines that the drawing jobs of one picture read through the waited small functions: what does the NEXT picture change in them?
import sys; sys.path.insert(0,'@BO3@/build/wf1/spe_draw/sim'); from dlog import *
sn=sys.argv[1]; S=DSim(sn); m=S.m; L=logs(S,DR[:4]); r=S.picture(); S.rest()
FN={'r_draw_lit':(0x20e78,0x21048,0x210e0,0x21920,0x21750),'r_draw_depth':(0x168d8,0x16aa8,0x16b40,0x17380,0x171b0),'r_draw_lit_bsp':(0x13108,0x132d8,0x13370,0x13bb0,0x139e0),'r_draw_lit_static_model':(0x142d0,0x144a0,0x14538,0x14d78,0x14ba8)}
A={}
for n,nr,R,x in L:
    for k,sz,ea,pc,lr in R:
        if k==0 and pc in FN[n]:
            for a in range(ea>>7,(ea+sz-1>>7)+1): A.setdefault(a<<7,set()).add((n,(lr&0xffffff)-4))
print(len(A),'lines read'); old={a:m.read(a,128) for a in A}
P={}                                                       # bytes really read
for n,nr,R,x in L:
    for k,sz,ea,pc,lr in R:
        if k==0 and pc in FN[n]:
            for i in range(ea&~3,ea+sz,4): P.setdefault(i,set()).add((n,(lr&0xffffff)-4))
puts=[(n,ea,sz,pc,(lr&0xffffff)-4) for n,nr,R,x in L for k,sz,ea,pc,lr in R if k==1]
own=[(n,'%x'%ea,sz,'%x'%c) for n,ea,sz,pc,c in puts if any((a<<7) in A for a in range(ea>>7,(ea+sz-1>>7)+1))]; print('own puts into such lines',len(own),own[:12])
k0=len(S.done); S.skip.add('fx_marks_draw')
def pad(m):                                               # right stick to the right, left stick forward: the camera moves
    p=m.regs.r[4]&0xffffffff; m.write(p,struct.pack('>I24H',24,*([0,0,0,0,0xff,0x60,0x80,0x00]+[0]*16))[:4+48]); return 0
if 'move' in sys.argv: m.hook('cellPadGetData',py=pad)
# the camera and the clock move on, so that everything that depends on them changes
try: r=S.picture(); print('second picture:',r.stop,str(S.m.where(r))[:120]); mid={a:m.read(a,128) for a in A}; print('drawing jobs of the second picture left:',collections.Counter(S.name(j) for j in S.jobs))
except Exception as e: print('second picture ERROR',str(e)[:500])
ch={a:[i for i in range(0,128,4) if m.read(a+i,4)!=old[a][i:i+4]] for a in A}; ch={a:v for a,v in ch.items() if v}; print(len(ch),'lines changed by the next picture')
G={}
for a,v in sorted(ch.items()):
    rd=[a+i for i in v if a+i in P]; G.setdefault(a>>12,[]).append((a,len(v),rd))
for pg,q in sorted(G.items()):
    print('%x000: %d lines, changed words %d, of them words that were READ %d; read by %s'%(pg,len(q),sum(x[1] for x in q),sum(len(x[2]) for x in q),sorted({'%s:%x'%(n[7:],c) for a,_,rd in q for w in rd for n,c in P[w]})[:9]))
