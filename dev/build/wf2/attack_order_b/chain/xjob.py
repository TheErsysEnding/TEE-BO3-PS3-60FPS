"""xjob.py: every memory transfer of the extra command (no surfaces, mark) with the program of version 19 and with mine"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain')
import skinjob; from skinjob import *
name='fire'; m=snap.S(name); cur=m.u(0xe0be58); fd={0x1a8ac80:0x1997400,0x1997400:0x1a8ac80}[cur]; pool=m.u(fd+0xca508); pic=m.u(fd+0xca60c); m2=M2(m,fd); cull=open(H+'cull/cull.bin','rb').read(); cull+=bytes(-len(cull)%16)
for ver in ('skin19','skin'):
    s=simlib.Script(); load(s,ver); s.M(CULLEA,cull); s.M(pool+HEAD,simlib.P32(pic,pic,0,0,0,0,0,0)); job(s,m2,command(CULLEA,0,16,1,CULLEA,(0,0,0),mark=MARK))
    O,txt,rc=simlib.run(ver,setup(name)+[('-',VR,0x200000,0)],s,'k_'+ver,dict(SECS=60,LOG=1)); print(ver,'rc',rc); print('\n'.join(txt.splitlines()[-24:]))
