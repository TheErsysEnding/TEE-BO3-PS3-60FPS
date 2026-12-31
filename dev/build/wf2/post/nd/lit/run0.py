import sys; sys.path[:0]=['@BO3@/build/wf2/post/nd/lit']; from jr import *
img=open(H+'lit35.bin','rb').read()
for sn in ('fire','r20'):
    m=Mem(sn); cur=m.u(0xe0be58); 
    for fd in (0x1997400,0x1a8ac80):
        for kind in (19,20):
            try: x=run(m,'l35',img,kind,fd)
            except SystemExit as e: print(sn,'%x'%fd,kind,str(e)[-300:]); continue
            O=follow(x); D,E=draws(O); print(sn,'fd %x%s list %d: %.3f ms, %d instructions, %d transfers, %d commands, %d draws'%(fd,' (current)' if fd==cur else '',kind,x.cyc/3.192e6,x.ninst,x.dma,len(O),len(D)))
