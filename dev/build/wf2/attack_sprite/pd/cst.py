"""cst.py gen name: bytes of every instruction in the packed form (difference of the length when the program ends one instruction later)"""
from lib import *; import importlib, tpl
G=importlib.import_module(sys.argv[1]); n=sys.argv[2]; T=G.text(n).split('\n'); from asm import asm
r=ROLE[n]; last=0
def ln(L):
    p,c=asm('\n'.join(L)); m=bytearray(p); u=len(p)//16
    for P in c.values():
        for q in P: m[16*q:16*q+16]=bytes(16)
    return len(tpl.pack(bytes(m))),u,sum(len(P) for P in c.values())
for i in range(1,len(T)+1):
    b,u,k=ln(T[:i]); print('%3d %+3d  %s'%(b,b-last,T[i-1])); last=b
