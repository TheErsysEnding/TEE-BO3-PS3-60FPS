"""inlist.py rec..: walks the command stream with its jumps; every report / condition / label command with the kind of memory it stands in (main stream of the drawing thread or a list built by a job) """
import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/mem')
from frame import *
for rec in sys.argv[1:]:
    m=Mem(rec); H=starts(m); base,slot=m.h[14],m.h[15]; u=m.u; a=H[0]; ret=[]; n=0; seg=[]; cur=a; st=-1; ev=[]; lastj=None
    while n<4000000:
        n+=1; w=u(a)
        if w is None: print('missing',hex(a)); break
        if w&0xe0000003==0x20000000 or w&3==1:
            t=m.base+(w&0x1ffffffc if w&3==0 else w&0xfffffffc); ev.append(('jump',a,t,len(ret)))
            if t==a: break
            a=t; continue
        if w&3==2:
            t=m.base+(w&0x1ffffffc)
            if u(t) is None: a+=4; continue
            ret.append(a+4); a=t; continue
        if w==0x20000:
            if not ret: print('return without call',hex(a)); break
            a=ret.pop(); continue
        c=w>>18&0x7ff; me=w&0xfffc
        if not c: a+=4; continue
        V=m.words(a+4,c)
        for i,v in enumerate(V):
            r=me if w&0x40000000 else me+4*i
            if r in (0x1800,0x1e98,0x17c8,0x17cc,0x1a8,0x64,0x68,0x6c,0x1d6c,0x1d70,0x1d74,0x60,0x1a4) : ev.append((r,a,v,len(ret)))
        a+=4+4*c
    J=[e for e in ev if e[0]=='jump']; print('=====',rec,'jumps',len(J),'commands',n)
    # memory areas by megabyte
    R=collections.Counter(e[1]>>16 for e in ev if e[0]!='jump'); 
    # lists: jumps from the main stream (area of the start) into others
    lo,hi=H[0]&~0xfffff,(H[0]&~0xfffff)+0x100000
    area=lambda x:'main' if lo<=x<hi else 'list'
    C=collections.Counter()
    for e in ev:
        if e[0]=='jump': C['jump %s->%s'%(area(e[1]),area(e[2]))]+=1; continue
        r,a,v,d=e; q=(v&0xffffff)>>4
        if r==0x1800: k='report %s'%('step stamp' if 0<=q-base-slot*96<96 else '<2048' if q<2048 else '<8192' if q<8192 else '>=8192')
        elif r==0x1e98: k='cond mode %x %s'%(v>>24,'n0' if q==0 else '<8192' if q<8192 else '>=8192')
        else: k='%x'%r
        C[(k,area(a),'depth %d'%d)]+=1
    for k,v in sorted(C.items(),key=str): print('  ',k,v)
    print('   main->list jumps:',[(hex(e[1]),hex(e[2])) for e in J if area(e[1])=='main' and area(e[2])=='list'][:60])
    print('   list->main jumps:',[(hex(e[1]),hex(e[2])) for e in J if area(e[1])=='list' and area(e[2])=='main'][:60])
