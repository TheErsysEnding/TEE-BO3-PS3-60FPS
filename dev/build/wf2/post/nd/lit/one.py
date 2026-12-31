import sys; sys.path[:0]=['@BO3@/build/wf2/post/nd/lit']; sys.argv=['x']; from t_short import *; sys.path[:0]=['@BO3@/build/wf2/post','@BO3@/build/wf2/post/dz/cl']; import fx
m=Mem('fire'); fd=m.u(0x195b7f0+6248); view=m.u(fd+0xda2cc); base=[(N.AT,N.code)]; P=prepare('fire',view,[]); b,cb,_=chain(m,fd,base+P); D={}
for q,d,u,C in b: D.setdefault((q,'%x'%u),[0])[0]+=1
import exq
for (q,u),n in sorted(D.items(),key=lambda x:-x[1][0])[:3]: print(n,u); exq.show(q,8)
