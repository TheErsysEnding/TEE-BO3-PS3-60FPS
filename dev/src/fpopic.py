"""fpopic.py name scenes [switch values, default 0,1,0,1] [now]: the crowd under fire is frozen with the pause menu while blood is in the air, then the shorter pixel programs (fpospe.py) are switched on and off.
Compared pixel by pixel: the picture of the scene in video memory (960x720, before menu and post-processing). now = the game is paused already, only this scene.  -> logs/shots/name_scene_*.png"""
import sys; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x','1']
from still import *; import hold,give,crowd,os
SWC=(lambda on:'code dc8404 %d; code dc8418 %d'%(on,8 if on else 0)) if '19' in os.environ.get('BUILD','') else (lambda on:'w32 2c96404 %d'%on)      # version 19 has the code built in: programs and register rule together
AD,PI,W,H=0xc0f80000,4096,960,720; N=int(A[1]) if len(A)>1 else 4; SW=[int(x) for x in A[2].split(',')] if len(A)>2 else [0,1,0,1]; NOW='now' in A; YAW=(0,20,340,90,0,45,315,0)
def shot(f,n):
    a=send(f,'wait 700; snap %x %x'%(AD,PI*H),25,1.5,1); assert 'snap ok' in a,a; time.sleep(1.5); d=get(f,T+'tee_dump.bin'); b=np.frombuffer(d[72:72+PI*H],np.uint8).reshape(H,PI)[:,:W*4].reshape(H,W,4)[:,:,1:4]; Image.fromarray(b).save(S+n+'.png'); time.sleep(1); return b.astype(int)
f=ftp(); g=0 if NOW else give.load(f,'minigun')
try:
    for i in range(1 if NOW else N):
        if not NOW: send(f,SWC(0)+'; '+crowd.prep(9)+'scall %x; wait 900; tp 857 -5331 128 0 %d; '%(g,YAW[i%8])+hold.cmd(f,0x800)+'; wait %d; pad 150 0008; wait 1500; '%(700+170*i)+hold.cmd(f,0),40,1.5,13)
        P=[]
        for k,on in enumerate(SW): send(f,SWC(on)+'; wait 300',10,1); P.append(shot(f,'%s_%d_%d%d'%(A[0],i,k,on)))
        def c(a,b): d=np.abs(a-b).max(2); return '%6d Pixel verschieden, groesster %3d, ueber 2: %5d, ueber 8: %5d'%((d>0).sum(),d.max(),(d>2).sum(),(d>8).sum())
        print('Szene %d Helligkeit %.1f'%(i,P[0].mean()))
        for k in range(1,len(SW)): print('   Schalter %d gegen %d: %s'%(SW[k],SW[0],c(P[k],P[0])),flush=True)
        for k in range(1,len(SW)):
            if SW[k]!=SW[0]: d=np.abs(P[0]-P[k]).max(2); Image.fromarray(np.clip(d*40,0,255).astype(np.uint8)).save(S+'%s_%d_diff%d.png'%(A[0],i,k)); break
        if not NOW: send(f,'pad 150 0008; wait 900',10,1.5)
finally: print(send(f,hold.cmd(f,0)+'; '+SWC(int('19' in os.environ.get('BUILD','')))+'; where',10,1).strip()[-120:]); f.quit()
