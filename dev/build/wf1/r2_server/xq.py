"""xq.py lo hi: places of the PPE program (zm_t35s) that build an address in lo..hi (lis + addi / lwz / stw ... d(r)), with the function they stand in"""
import sys, struct, collections; import numpy as np
lo,hi=int(sys.argv[1],16),int(sys.argv[2],16)
E=open('@BO3@/build/patch/zm_t35s.elf','rb').read(); T0=0x10000; w=np.frombuffer(E[:0xdc0000],'>u4').astype(np.int64)
# track lis values per register linearly inside a function (reset at blr)
reg={}; out=[]
N=(0xa3b000-T0)//4
def sx(x): return x-0x10000 if x&0x8000 else x
rng=[(0,N),((0xd15b00-T0)//4,(0xdc3600-T0)//4)]
for a0,a1 in rng:
    reg={}
    for i in range(a0,min(a1,len(w))):
        x=int(w[i]); op=x>>26; rt=x>>21&31; ra=x>>16&31; d=sx(x&0xffff)
        if op==15:
            if ra==0: reg[rt]=(x&0xffff)<<16&0xffffffff
            elif ra in reg: reg[rt]=(reg[ra]+((x&0xffff)<<16))&0xffffffff
            else: reg.pop(rt,None)
        elif op==14 or op in (12,13):
            if ra in reg and not (op==14 and ra==0):
                v=(reg[ra]+d)&0xffffffff
                if lo<=v<hi: out.append((T0+4*i,'addi',v))
                if rt!=ra: reg[rt]=v
                else: reg[rt]=v
            elif op!=14 or ra!=0: reg.pop(rt,None)
            else: reg.pop(rt,None)
        elif 32<=op<=55 or op in (58,62):
            if ra in reg:
                v=(reg[ra]+(d&~3 if op in (58,62) else d))&0xffffffff
                if lo<=v<hi: out.append((T0+4*i,{32:'lwz',36:'stw',34:'lbz',38:'stb',40:'lhz',58:'ld',62:'std'}.get(op,'op%d'%op),v))
            if op in (32,33,34,35,40,41,42,43,58): reg.pop(rt,None)
        elif x==0x4e800020: reg={}
        elif op==31 or op==24 or op==21 or op==30:
            # results into ra (logical) or rt (arith)
            xo=x>>1&0x3ff
            if op==24:
                if (x&0xffff)==0 and rt in reg: reg[ra]=reg[rt]
                elif rt in reg: reg[ra]=reg[rt]|(x&0xffff); v=reg[ra]; lo<=v<hi and out.append((T0+4*i,'ori',v))
                else: reg.pop(ra,None)
            elif op==30:
                if rt in reg and (x&0xfffc)>>5 in (0x1000>>5,): pass
                # clrldi rA,rS,32 keeps
                if rt in reg: reg[ra]=reg[rt]
                else: reg.pop(ra,None)
            elif op==21: reg.pop(ra,None)
            else:
                if xo in (28,444,316,24,27,536,539,792,794,824,26,58,476,60,124,284,412): reg.pop(ra,None)
                else: reg.pop(rt,None)
C=collections.defaultdict(list)
for a,k,v in out: C[v].append((a,k))
for v in sorted(C): print('%x: %d  '%(v,len(C[v])),' '.join('%x:%s'%(a,k) for a,k in C[v][:24]))
