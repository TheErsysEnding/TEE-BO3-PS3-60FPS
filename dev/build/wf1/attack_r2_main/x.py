"""x.py o|n from to [from to ..] [-n columns]: plain disassembly of the original (o) or zm_t35s (n); module: line(kind, addr)"""
import sys, pickle; sys.path.insert(0,'@BO3@/src')
_a=sys.argv; sys.argv=['x']; import d; sys.argv=_a
R=pickle.load(open('@BO3@/build/wf1/attack_r2_main/x_dis.pkl','rb'))
import struct
def _text(p):
    e=open(p,'rb').read(); ph=struct.unpack_from('>Q',e,32)[0]
    t=struct.unpack_from('>2I6Q',e,ph); return t[3],e[t[2]:t[2]+t[5]]
F={'o':'@BO3@/input/EBOOT.elf','n':'@BO3@/build/patch/zm_t35s.elf'}; _T={}
def word(k,a):
    if k not in _T: _T[k]=_text(F[k])
    b,t=_T[k]; return struct.unpack_from('>I',t,a-b)[0] if b<=a<b+len(t) else 0
def line(k,a):
    if a in R[k]: return R[k][a]
    l=d.line(a)
    if l[:1]=='b' and '0x' in l:
        w=word(k,a)
        if w>>26==18: t=w&0x3fffffc; t-=(t&0x2000000)<<1; return '%s %x'%(['b','bl','ba','bla'][w&3],(t if w&2 else a+t)&0xffffffff)
    return l
def show(k,L,n=4):
    for a,b in L:
        X=['%x %s%s'%(x,'*' if x in R[k] else '',line(k,x)) for x in range(a,b,4)]; print('== %x'%a)
        for i in range(0,len(X),n): print(''.join('%-42s'%l for l in X[i:i+n]).rstrip())
if __name__=='__main__':
    A=sys.argv[1:]; n=4
    if '-n' in A: i=A.index('-n'); n=int(A[i+1]); del A[i:i+2]
    k=A[0]; A=[int(x,16) for x in A[1:]]; show(k,list(zip(A[::2],A[1::2])),n)
