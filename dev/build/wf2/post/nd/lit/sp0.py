import sys; sys.path[:0]=['@BO3@/build/wf2/post/nd/lit']; from t_job import *
m=Mem('fire'); fd=m.u(0x195b7f0+6248); view=m.u(fd+0xda2cc); base=[(N.AT,N.code)]
x=run(m,'l35',IMG,19,fd,put=base,log=True,dump=0x90000,extra=[(0x1c25700,0x400)])
L=x.txt.split('\n')
for l in L:
    q=re.match(r'\s+dma (\w+) ls (\w+) ea (\w+) n (\w+)  \((\w+)\)',l)
    if q:
        c,ls,ea,n,pc=(int(v,16) for v in q.groups())
        if c&0x20 and not c&0x40 and not (x.base<=ea<x.base+4*len(x.mem)): print(l.strip(),'LS now',x.ls[ls:ls+min(n,64)].hex(' ',4))
    elif 'llar' in l or 'llc' in l or 'channel' in l: print(l.strip())
h=(x.head-x.base)//4; print('head',['%x'%v for v in x.mem[h:h+32]])
b=x.extra[0x1c25700]; o=0x1c259f0-0x1c25700; print('queue entry',b[o:o+16].hex(' ',4)); 
E=struct.unpack('>4I',b[o:o+16])
for a in E:
    try: print('%x ->'%a,['%x'%v for v in (x.mem[(a-x.base)//4:(a-x.base)//4+32] if x.base<=a<x.base+4*len(x.mem) else m.arr(a,32))])
    except Exception as e: print('%x'%a,e)
