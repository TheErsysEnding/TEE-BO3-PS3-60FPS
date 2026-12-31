"""canon.py a.out b.out: which memory differs between two runs"""
import sys, struct, numpy as np
def rd(f):
    a=np.frombuffer(open(f,'rb').read(),np.dtype([('cap','<u4'),('ea','<u4'),('d','V16')])); return {int(x['ea']):bytes(x['d']) for x in a}
if __name__=='__main__':
    A,B=rd(sys.argv[1]),rd(sys.argv[2]); K=sorted(set(A)|set(B)); D=[k for k in K if A.get(k)!=B.get(k)]; print(len(A),len(B),'different',len(D))
    reg={}
    for k in K: reg.setdefault(k>>12,[0,0]); reg[k>>12][0]+=1; reg[k>>12][1]+=k in set(D)
    for p,(n,d) in sorted(reg.items()): print('%x000: %d written, %d different'%(p,n,d))
