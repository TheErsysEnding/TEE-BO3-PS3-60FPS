"""kick4.py: all code that loads the pointer to the put register (19874e4 = 1987480 + 64), with the function it belongs to and who calls this function"""
import struct, collections, sys; sys.path[:0]=['@BO3@/src']
f=open('@BO3@/input/EBOOT.elf','rb').read(); ph=struct.unpack('>Q',f[32:40])[0]
for i in range(struct.unpack('>H',f[56:58])[0]):
    t,fl,off,va,pa,fs,ms,al=struct.unpack_from('>IIQQQQQQ',f,ph+56*i)
    if t==1 and fl&1: base=va; code=struct.unpack('>%dI'%(fs//4),f[off:off+fs])
s16=lambda v:(v&0xffff)-((v&0x8000)<<1); reg={}; hits=[]
for i,w in enumerate(code):
    op=w>>26; rt=w>>21&31; ra=w>>16&31
    if w==0x4e800020: reg={}; continue
    if op==15 and ra==0: reg[rt]=(w&0xffff)<<16; continue
    if op in (12,13,14) and ra in reg: reg[rt]=reg[ra]+s16(w)&0xffffffff; continue
    if op==24 and rt in reg: reg[ra]=reg[rt]|w&0xffff; continue
    if op==31 and w>>1&1023==444 and w>>11&31==rt and rt in reg: reg[ra]=reg[rt]; continue
    if op in (32,33) and ra in reg:
        a=reg[ra]+s16(w)&0xffffffff
        if a==0x19874e4: hits.append(base+4*i)
    if op in (32,33,34,40,58,42,48,50,12,13,14,31,21,7,28,29): reg.pop(rt if op not in (21,28,29) else ra,None)
    if op==18 and w&1:
        for r in (0,3,4,5,6,7,8,9,10,11,12): reg.pop(r,None)
def begin(a):
    i=(a-base)//4
    while code[i]>>16!=0xf821: i-=1
    while code[i-1]==0x7c0802a6 or code[i-1]>>16==0xf821: i-=1
    return base+4*i
K=collections.defaultdict(list)
for a in hits: K[begin(a)].append('%x'%a)
call=collections.defaultdict(list)
for i,w in enumerate(code):
    if w>>26==18:
        d=base+4*i+((w&0x3fffffc)-((w&0x2000000)<<1))
        if d in K: call[d].append('%x'%(base+4*i))
print(len(hits),'loads in',len(K),'functions'); [print('%x'%k,v,'called from',call[k][:12]) for k,v in sorted(K.items())]
