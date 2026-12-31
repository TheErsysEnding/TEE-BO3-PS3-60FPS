"""What do the other threads do while the main thread sleeps below a function?  inv.py name fn [top]   states: ~ asleep, else runs or waits for the processor"""
import sys,json,collections; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
import prof,numpy as np
N=A[0]; F=int(A[1],16); top=int(A[2]) if len(A)>2 else 14
J=json.load(open(prof.D+N+'.prj')); TH=J['threads']; nt=len(TH); per=J.get('words',14); R=prof.load(N,nt,per); k=J['frame_ms']/len(R)
def ch(row,th):
    r=row[4+per*th:4+per*th+per].copy(); z=int(r[0])>>31; r[0]&=0x7fffffff; c=[prof.fstart(int(a)) for a in prof.chain(r)]; return z,[a for a in c if a<0xdcffff or a>0xdd0000] or c
m=TH.index('main'); sel=[]
for row in R:
    z,c=ch(row,m)
    if z and F in c: sel.append(row)
print('%s: Hauptthread schlaeft unter %x %.2f ms je Bild'%(N,F,len(sel)*k))
for t in('server','helper','draw','async','sound'):
    C=collections.Counter(); s=0
    for row in sel:
        z,c=ch(row,TH.index(t)); s+=z
        if not z: C[' < '.join('%x'%a for a in c[:9])]+=1
    print('  %-7s wach %.2f ms'%(t,(len(sel)-s)*k))
    if t in('helper',):
        G=collections.Counter()
        for row in sel:
            z,c=ch(row,TH.index(t))
            if 0x18434 in c:
                i=c.index(0x18434); G[('~' if z else ' ')+'%x'%(c[i-1] if i else 0)]+=1
        print('     Helfer in Job:',', '.join('%s %.2f'%(a,b*k) for a,b in G.most_common(top)))
