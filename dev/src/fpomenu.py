"""fpomenu.py [n]: with the pause menu open: a strip of the picture (buttons of the menu, 48 lines) with long and short pixel programs in turn: is the menu there?"""
import sys; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x','1']
from still import *
N=int(A[0]) if A else 3; AD=0xc23b0000+5120*140; LEN=5120*48; f=ftp(); L=[]
for i in range(N):
    for on in (0,1):
        a=send(f,'w32 2c96404 %d; wait 700; snap %x %x; wait 210; snap %x %x'%(on,AD,LEN,AD,LEN),20,1.5); assert 'snap ok' in a,a; time.sleep(1); d=get(f,T+'tee_dump.bin'); b=np.frombuffer(d[72:72+LEN],np.uint8).reshape(48,1280,4)[:,:,1:4].astype(int); L.append(b); time.sleep(2)
        o=b[:,150:255].mean((0,1)); print('%s  Knopf ZOMBIES %3d %3d %3d   Rest %5.1f'%('kurz' if on else 'lang',*o,b[:,700:].mean()),flush=True); Image.fromarray(b.astype(np.uint8)).save(S+'menu_%d_%d.png'%(i,on))
send(f,'w32 2c96404 0',8,1); f.quit()
