"""rest.py name list: draws that still continue the index range of the draw before with the same state (after a version of the job): what kind of thing are they, how many words lie between"""
import sys; A=sys.argv[1:]; from cmprun import *; import collections
def seq(name,t):
    m=Mem('@BO3@/build/wf2/shadow/run/%s%d.bin'%(name,t)); start=V_.w(V_.w(0xe0be58)+0xda2d0+128+48*t+8); G={}; C={}; T=[]; O=[]; W=[]
    for a,me,V in walk(m,start):
        if isinstance(me,str): break
        if me==0x20001: G[-1]=V[0]; W.append('CALL'); continue
        ni=me>>16; me&=0xffff
        if me==0x1efc:
            for i,v in enumerate(V[1:]): C[4*V[0]+i]=v
            W.append('C%d+%d'%(V[0],len(V)//4)); continue
        for i,v in enumerate(V):
            r=me+(0 if ni else 4*i)
            if r==0x1824: T.append((G.get(0x181c,0)+2*(v&0xffffff),(v>>24)+1)); continue
            if r==0x1808:
                if v: T=[]
                elif T: O.append((a,hash((tuple(sorted((k,x) for k,x in G.items() if k not in (0x181c,0x1714,0x1808,0x100))),tuple(sorted(C.items())))),T,W,G.get(0x1680,0),G.get(0x181c,0))); W=[]; T=[]
                continue
            G[r]=v; 
            if r not in (0x1808,0x100): W.append('%x'%r)
    return O
if __name__=='__main__':
    O=seq(A[0],int(A[1])); n=0; Z=collections.Counter(); ex=[]
    for p,q in zip(O,O[1:]):
        if p[1]==q[1] and p[2][-1][0]+2*p[2][-1][1]==q[2][0][0]:
            n+=1; Z[' '.join(q[3])]+=1
            if len(ex)<12: ex.append((hex(q[0]),'idx %x'%q[2][0][0],sum(x[1] for x in p[2]),sum(x[1] for x in q[2])))
    print(n,Z.most_common(6)); print(*ex,sep='\n'); print('all kinds of changes between draws:',collections.Counter(' '.join(q[3])[:70] for q in O).most_common(12))
