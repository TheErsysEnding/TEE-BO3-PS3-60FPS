"""Death Machine into the crowd: course of the frame time.  mg.py [seconds before] [seconds shooting] [seconds after]"""
import sys,re,time; sys.path.insert(0,'@BO3@/src'); A=[float(x) for x in sys.argv[1:]]; sys.argv=['x']
from abw import *; import hold,give
a,b,c=(A+[2,6,2])[:3] if len(A)<3 else A[:3]; f=ftp(); g=give.load(f,'minigun'); st=.25
m=lambda n:'; '.join(['mark a; wait %d'%(st*1000)]*n)
t=send(f,'scall %x; wait 1200; '%g+m(int(a/st))+'; '+hold.cmd(f,0x800)+'; '+m(int(b/st))+'; '+hold.cmd(f,0)+'; '+m(int(c/st))+'; mark a; where',60,a+b+c+2)
M=[(int(x[1]),int(x[2])) for x in re.finditer(r'mark a n=(\d+) t=(\d+)',t)]; print(re.search(r'client .*',t)[0][:90]); L=[]
for (n0,t0),(n1,t1) in zip(M,M[1:]): L.append((t1-t0)/max(1,n1-n0))
k0,k1=int(a/st),int((a+b)/st); s=lambda v:' '.join('%.0f'%(1000/x) for x in v)
print('vorher ',s(L[:k0])); print('schiesst',s(L[k0:k1])); print('danach ',s(L[k1:])); f.quit()
for n,v in(('vorher',L[:k0]),('schiesst',L[k0:k1]),('danach',L[k1:])): print('%-9s %.1f ms = %.1f FPS, langsamstes Viertelsekunden-Stueck %.1f FPS'%(n,sum(v)/len(v),1000*len(v)/sum(v),1000/max(v)))
