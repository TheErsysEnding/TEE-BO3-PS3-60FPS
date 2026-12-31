"""Switch comparison while the Death Machine fires all the time:  mgab.py rounds name=command,command ... ; first variant = base. Commands of one variant separated by ','  |  mgab.py rounds teile=room,room+srv+tex+tmp  = parts of version 17"""
import sys; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from abw import *; import hold,give
R=int(A[0])
if A[1].startswith('teile='):
    import new17; B,H=new17.make(); A=A[:1]+['Version 16='+new17.words(H,())]+[p+'='+new17.words(H,p.split('+')) for p in A[1][6:].split(',')]
V=[(a.split('=')[0],a.split('=',1)[1].replace(',','; ')) for a in A[1:]]; f=ftp(); g=give.load(f,'minigun'); fire=hold.cmd(f,0x800)
try: abw(f,V,R,1500,250,pre='scall %x; wait 900; %s; wait 300'%(g,fire))
finally: print(send(f,hold.cmd(f,0)+'; '+V[0][1]+'; where',15,1.5).strip()[-170:]); f.quit()
