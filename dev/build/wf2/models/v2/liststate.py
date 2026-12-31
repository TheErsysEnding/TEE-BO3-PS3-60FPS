"""liststate.py rec step..: where a list sets the state that the filter needs, which blocks it calls"""
from lists import *
rec=sys.argv[1]; m,R,g=lists(rec)
for st in map(int,sys.argv[2:]):
    L=max(R,key=lambda L:L['steps'].get(st,0)); print('step',st,'head %x'%L['head']); calls=collections.Counter()
    for k,(s,b) in enumerate(L['spans']):
        W=m.arr(s,b//4,'>u4'); i=0; ev=[]; nd=0
        while i<len(W):
            w=int(W[i])
            if w==0: i+=1; continue
            if w&3==2: calls[w&~3]+=1; ev.append('call %x'%(w&~3)) if w&~3 < 0x2000 else None; i+=1; continue
            n=w>>18&0x7ff; me=w&0xfffc
            if me==0x1824: nd+=1
            if me in (0xa20,0x8c0,0x208,0x1834,0x183c,0x1738): ev.append('%x@%d'%(me,nd))
            if me==0x1efc and int(W[i+1]) in (372,373,374,375): ev.append('cam@%d'%nd)
            i+=1+n
        print('  span %2d %x %6d bytes %4d draws: %s'%(k,s,b,nd,' '.join(ev[:24])))
    print('  calls:',len(calls),'blocks',sum(calls.values()),'calls',[('%x'%a,n) for a,n in calls.most_common(20)])
