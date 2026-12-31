"""predcount.py WORK "commands" ...: how many snapshots keep the prediction / are calculated anew during the commands (built-in or loaded version)"""
import sys,re; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from abw import *
W=int(A[0],16); f=ftp()
def st():
    a=send(f,'r32 %x 8'%W,10,1); w=[int(x,16) for x in re.search(r'%08x: ((?:[0-9a-f]{8} ?)+)'%W,a)[1].split()]; return w[5],w[6]
for t in A[1:]:
    b=st(); a=send(f,'mark a; %s; mark b; where'%t.rstrip('; '),40,6); c=st(); M=[(int(m[1]),int(m[2])) for m in re.finditer(r'mark [ab] n=(\d+) t=(\d+)',a)]; h=re.search(r'health (\S+)',a)
    print('%-30s kurz %4d  ganz %4d  = %3d %%   %.1f FPS   Leben %s'%(t[:30],c[0]-b[0],c[1]-b[1],100*(c[0]-b[0])/max(1,c[0]-b[0]+c[1]-b[1]),1000*(M[1][0]-M[0][0])/(M[1][1]-M[0][1]),h and h[1]))
f.quit()
