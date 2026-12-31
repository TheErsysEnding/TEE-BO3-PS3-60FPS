import sys; sys.path[:0]=['@BO3@/build/wf2/mem']; from frame import *
rec=sys.argv[1]; want=[int(x) for x in sys.argv[2:]]
m=Mem(rec); n=0; buf=[]
for a,k,v in walk(m,starts(m)[0]):
    if not isinstance(k,int): continue
    buf.append((a,k,v))
    if k&0xffff==0x1808 and v and v[0]: n+=1
    if k&0xffff==0x1808 and v and not v[0]:
        if n in want:
            print('== draw',n); 
            for a,k,v in buf: print('  %x  %5x %s%s'%(a,k&0xffff,'(same) ' if k&0x10000 else '',' '.join('%08x'%x for x in v[:16])))
        buf=[]
