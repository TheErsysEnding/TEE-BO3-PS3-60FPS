"""Who reads or writes an address, also through a base register: simple walk through every function, keeps constants of the registers.  constref.py addr [addr ...] [+range]"""
import sys,struct
D=open('@BO3@/input/EBOOT.elf','rb').read(); n=0xdb36cc//4; W=struct.unpack('>%dI'%n,D[:4*n]); sx=lambda v:((v&0xffff)^0x8000)-0x8000
T=[int(a,16) for a in sys.argv[1:] if a[0]!='+']; R=max([int(a[1:],16) for a in sys.argv[1:] if a[0]=='+'] or [4]); hit={t:[] for t in T}
K={}; VOL=(0,)+tuple(range(3,13)); fn=0; names={32:'lwz',33:'lwzu',34:'lbz',36:'stw',38:'stb',40:'lhz',42:'lha',44:'sth',48:'lfs',50:'lfd',52:'stfs',54:'stfd',58:'ld',62:'std'}
def chk(a,ea,what):
    for t in T:
        if t<=ea<t+R: hit[t].append('%x %s%s (in %x)'%(a,what,'' if ea==t else '+%x'%(ea-t),fn))
for i,w in enumerate(W):
    a=0x10000+4*i; op=w>>26; rd=w>>21&31; ra=w>>16&31; rb=w>>11&31
    if w>>16==0xf821 or w&0xffff0003==0xf8210001: K={}; fn=a; continue
    if op==15: K[rd]=((w&0xffff)<<16)+(K[ra] if ra else 0) if (ra==0 or K.get(ra) is not None) else None
    elif op in(12,13,14): K[rd]=sx(w)+(K[ra] if ra or op!=14 else 0) if (K.get(ra) is not None or (op==14 and ra==0)) else None; K[rd] is not None and chk(a,K[rd]&0xffffffff,'addi')
    elif op==24: K[ra]=(K[rd]|(w&0xffff)) if K.get(rd) is not None else None
    elif op==31 and (w>>1&0x3ff) in(266,10): K[rd]=(K[ra]+K[rb]) if K.get(ra) is not None and K.get(rb) is not None else None
    elif op==31 and (w>>1&0x3ff)==444: K[ra]=K.get(rd) if rd==rb else None
    elif op in names:
        d=sx(w) if op not in(58,62) else sx(w&~3)
        if K.get(ra) is not None and ra: chk(a,(K[ra]+d)&0xffffffff,names[op])
        if op in(32,33,34,40,42,58): K[rd]=None
    elif op==18 and w&1 or op==19 and w&1 or op==16 and w&1:
        for r in VOL: K[r]=None
    elif op in(20,21,23,30,28,29,25,26,27): K[ra]=None
    elif op==31: K[rd]=None if (w>>1&0x3ff) not in(0,32,151,215,407,183,247,439,663,727,983,149,181,87) or True else K.get(rd); K[ra]=K.get(ra) if (w>>1&0x3ff) in(23,87,279,343,21,20,84,151,149,215,407,535,599,663,727,0,32,40,8,266,10,235,75,11,491,459,40,104,234,202,232,200) else None
    if K.get(rd,0) is None: K.pop(rd,None)
    if K.get(ra,0) is None: K.pop(ra,None)
for t in T: print('%x: %s'%(t,' | '.join(hit[t]) or 'niemand gefunden'))
