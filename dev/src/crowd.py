"""Fixed scene for the Death Machine: always the same place, endless zombies, full crowd.  crowd.py [bursts] [pictures] [wait s]  -> time of every single picture from the first shot on"""
import sys,re,time; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from remote import send; from ps3 import *; import hold,give,gscvar
HOME='tp 857 -5331 128 0 0'; _v={}
def total():
    if not _v:
        import json,os; J='@BO3@/build/crowd.json'; S='@BO3@/logs/zm6/auto.var'
        if not os.path.exists(J) or os.path.getmtime(J)<os.path.getmtime(S): V=gscvar.Vars('auto'); json.dump({n:[x for x in V.named(n) if x['type']==7][0]['addr'] for n in('round_number','zombie_total')},open(J,'w'))
        _v.update(json.load(open(J)))
    return _v['zombie_total']
def prep(wait=12): return 'w32 %x 1f4; %s; wait %d; '%(total(),HOME,wait*1000)
def burst(f,g,n=60,wait=12,pre='',post=''):
    a=send(f,prep(wait)+'scall %x; wait 900; %s; '%(g,HOME)+pre+hold.cmd(f,0x800)+'; repeat %d; mark a; next; '%(n+1)+hold.cmd(f,0)+post+'; where',wait+n/25+25,wait+n/40+1)
    M=[(int(x[1]),int(x[2])) for x in re.finditer(r'mark a n=(\d+) t=(\d+)',a)]; L=[]; n0,t0=M[0]
    for n1,t1 in M[1:]:                                   # two marks in the same picture (n equal) are no picture of their own
        if n1>n0: L+=[(t1-t0)/(n1-n0)]*(n1-n0); n0,t0=n1,t1
    return L,a
if __name__=='__main__':
    N=int(A[0]) if A else 3; n=int(A[1]) if len(A)>1 else 60; w=float(A[2]) if len(A)>2 else 12; f=ftp(); g=give.load(f,'minigun')
    for i in range(N):
        L,a=burst(f,g,n,w); print('Stoss %d: %d Bilder, %.1f ms = %.1f FPS, laengstes %d ms, %s'%(i+1,len(L),sum(L)/len(L),1000*len(L)/sum(L),max(L),re.search(r'client .*',a)[0][16:60])); print('  ',' '.join('%d'%x for x in L),flush=True)
    f.quit()
