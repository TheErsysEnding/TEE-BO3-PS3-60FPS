"""t_put.py : is the end of the list told to the chip (9083d0) between the words of the colour correction and glow_apply, which takes these words back and writes its own?  All places where 'put' is moved during the post-processing"""
from t_glow import *
for x,o,n in J['parts']['glow']['places']: x=int(x,16); m.w32(x,0x48000001|(sym[n.split()[1]]-x)&0x3fffffc)
for a,t in ((0x9083d0,'put_moved'),(0x403f0c,'new_block'),(sym['glow_split'],'glow_split'),(sym['glow_apply'],'glow_apply'),(0x3db9a8,'draw')): m.hook(a,trace=True,args=5,name=t)
lists(); r=m.call(0x3d5ae0,vp); L=r.ext; print([k for k in dir(r) if k[0]!='_']); print('%x'%m.r32(c+8)); print([str(x)[:110] for x in (L or [])][:60]); m.close()
