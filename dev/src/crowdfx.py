"""crowdfx.py rounds [variants] [weapon]: what do the effects cost in the full horde under constant fire? Same place, endless zombies, the thing is switched every 2 s in the running fire (abw.py).
normal | nofx = no new effects at all | noblood = no effect at the hit place (blood, sparks, marks on walls) | marks = marks not drawn | ray = no ... (see OFF)"""
import sys; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from abw import *; import hold,give,crowd,struct
EF=open('@BO3@/build/patch/zm_all9.elf','rb').read(0xe00000); word=lambda a: struct.unpack_from('>I',EF,a-0x10000)[0]; FX,RET0,HIT=0x28b3d0,0x14d3c,0x284b18
OFF={'nofx':'code %x %08x'%(FX,0x48000000|(RET0-FX)&0x3fffffc),'noblood':'code %x 60000000'%HIT,'marks':'w32 25fcf90 0','normal':''}; ON='code %x %08x; code %x %08x; w32 25fcf90 1000000'%(FX,word(FX),HIT,word(HIT))
if __name__=='__main__':
    R=int(A[0]); VV=A[1].split(',') if len(A)>1 else ['nofx','noblood']; W=A[2] if len(A)>2 else 'minigun'; f=ftp(); g=give.load(f,W)
    V=[(n,crowd.HOME+'; '+ON+('; '+OFF[n] if OFF[n] else '')) for n in ['normal']+VV]
    a=send(f,crowd.prep(12)+'scall %x; wait 900; %s; %s; wait 1500; where'%(g,crowd.HOME,hold.cmd(f,0x800)),45,1,14.5); print(a.strip().split('\n')[-2][:120],flush=True)
    try: abw(f,V,R,1100,900)
    finally: print(send(f,hold.cmd(f,0)+'; '+ON+'; where',15,1.5).strip()[-150:-30]); f.quit()
