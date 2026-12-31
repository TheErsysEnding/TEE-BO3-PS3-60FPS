import sys; sys.path[:0]=['@BO3@/build/wf2/post/nd/lit']; from jr import *
img=open(H+'lit35.bin','rb').read(); m=Mem('fire'); fd=0x1a8ac80; x=run(m,'l35',img,19,fd,log=True); O=follow(x); n=0
for a,w,V in O[:260]:
    print('%x'%a,w if type(w) is str else '%x[%d]'%(w&0xfffc,w>>18&0x7ff),' '.join('%x'%v for v in V[:20]))
L=x.txt.split('\n'); print(len(L)); open('log19.txt','w').write(x.txt)
print('fd %x view %x input %x source %x'%(fd,m.u(fd+0xda2cc),m.u(m.u(fd+0xda2cc)+1908),0x195b7f0))
