"""partpic.py name [parts]: frozen scene (pause menu), all new parts off and on, pictures compared pixel by pixel at the spawn in 4 directions"""
import sys; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x','1']
from still import *; import allab
B={0:(0x23b0000,5120,1280,1080)}; parts=A[1].split(',') if len(A)>1 else ['pred','light','cull','poly','pre']
def shot(f,n): return np.asarray(Image.open(still(f,n,B,'wait 500; ')[0]).convert('RGB')).astype(int)
f=ftp()
for yaw in (0,90,180,270):
    send(f,'tp 857 -5331 128 0 %d; wait 1500; pad 150 0008; wait 2500'%yaw,30,3)
    P=[]
    for on in (1,0,1,0): send(f,allab.state(on,parts)+'; wait 400',20,1.5); P.append(shot(f,'%s_%d_%d%d'%(A[0],yaw,on,len(P))))
    c=lambda a,b:(np.abs(a-b).max(2)>0).sum(); print('Blick %3d  neu/Original: %d und %d Pixel verschieden   (neu/neu %d, Original/Original %d)   mittlere Helligkeit %.1f'%(yaw,c(P[0],P[1]),c(P[2],P[3]),c(P[0],P[2]),c(P[1],P[3]),P[0].mean()))
    send(f,allab.state(1,parts)+'; pad 150 0008; wait 800',20,2)
f.quit()
