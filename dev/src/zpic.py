"""zpic.py name [parts] [yaw,...]: frozen scene with the full crowd in view (pause menu); all new parts of version 16 off and on, among them the changed drawing of the figures (fig), the order
of drawing (rsx) and the main thread's parts (main); pictures compared pixel by pixel.  Pictures: logs/shots/name_yaw_onk_*.png"""
import sys,re,struct; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x','1']
from still import *; import allab,ldfile
src=open('@BO3@/src/patch/mkpatch.py',encoding='utf8').read(); allab.P['rsx']=[int(x,16) for x in re.findall(r'\((0x[0-9a-f]+), 0x[0-9a-f]+, 0x[0-9a-f]+\)',src[src.index('RSX = ['):src.index('# first instructions')])]; assert len(allab.P['rsx'])==14
ALL=['pred','light','cull','poly','pre','rsx','fig','main']
def apply(f,on,parts):
    """code words are changed with 'load' (the drawing thread stands still meanwhile), the switches with w32"""
    L=[ldfile.words(a,allab.W(allab.N if on else allab.O,a)) for p in parts if p in allab.P for a in allab.P[p]]
    if L: ldfile.load(f,L)
    send(f,'w32 2c91300 %d; '%(0 if on or 'pred' not in parts else 1)+('w32 1b7e508 %x; w32 2552460 %x; '%((0x379b00 if on else 0x379a80,)*2) if 'fig' in parts else '')+('w32 2c90e90 %x; '%(0 if on else 0x3f) if 'main' in parts else '')+'wait 500',20,1.5)
B={0:(0x23b0000,5120,1280,1080)}
def shot(f,n): return np.asarray(Image.open(still(f,n,B,'wait 500; ')[0]).convert('RGB')).astype(int)
def differ(P,on):
    """only pictures of the same kind (menu drawn already or not), without the pulsing menu fields"""
    menu=[bool(np.abs(p[20:60,60:180]).max(2).mean()>60) for p in P]; out=[]
    for a in range(len(P)):
        for b in range(a+1,len(P)):
            if menu[a]!=menu[b]: continue
            d=np.abs(P[a]-P[b]).max(2)
            if menu[a]: d[:250,:300]=0; d[:140]=0; d[670:]=0
            out.append('%s/%s max %d, >2: %d, >8: %d'%('neu' if on[a] else 'orig','neu' if on[b] else 'orig',d.max(),(d>2).sum(),(d>8).sum()))
    return out
if __name__=='__main__':
    parts=A[1].split(',') if len(A)>1 and A[1]!='alle' else ALL; yaws=[int(x) for x in A[2].split(',')] if len(A)>2 else [0,90,180,270]; f=ftp(); r=send(f,'r32 1b7e508 1; r32 2552460 1; r32 2c90e90 1',10,1); print(re.findall(r'^[0-9a-f]{8}: .*$',r,re.M))
    try:
        for yaw in yaws:
            send(f,'tp 857 -5331 128 0 %d; wait 1500; pad 150 0008; wait 2500'%yaw,30,3); P=[]; on=(1,0,1,0)
            for k in on: apply(f,k,parts); P.append(shot(f,'%s_%d_%d%d'%(A[0],yaw,k,len(P))))
            print('Blick %3d | '%yaw+' | '.join(differ(P,on)),flush=True); apply(f,1,parts); send(f,'pad 150 0008; wait 800',20,2)
    finally: apply(f,1,parts); print(send(f,'where',15,1.5).strip()[-90:]); f.quit()
