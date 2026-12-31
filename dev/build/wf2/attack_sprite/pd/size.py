"""size.py gen[,gen]: bytes of the packed template against the room of the old one"""
from lib import *; import importlib, tpl
from fxlib import Tpl
import fxbet
from dump import assets
S=snap(); L={x['name'].split('#')[1][:8]:x for x in assets(S) if x['name'].startswith('effect_simple.hlsl#')}
def packed(g,k):
    x=L[k]; fxlib.load(S,x); old=S.rd(x['data'],x['total']); t=Tpl(old+bytes(32),1); p,c=g.assemble(k) if hasattr(g,'assemble') else G0.asm(g.text(k)); u=len(p)//16
    con=[(a,c.get(a,[u])) for a,_,_ in t.con]; assert set(c)<=set(a for a,_ in con),(c,con)
    tb=b''.join(struct.pack('>2B%dH'%len(P),a,len(P)-1,*P) for a,P in con); tb+=bytes(-len(tb)%16); m=bytearray(p)
    for a,P in con:
        for q in P:
            if q<u: m[16*q:16*q+16]=bytes(16)
    return len(old),16+len(tb)+len(tpl.pack(bytes(m))),t.len,u,p,m,tb,con,old
def costs(p):
    """cost of every instruction in the packed form"""
    O=[]; q=0
    while q<len(p)//16:
        w=p[16*q:16*q+16]; O.append(q); q+=1
    return O
if __name__=='__main__':
    for g in sys.argv[1].split(','):
        G=importlib.import_module(g); tot=0
        for k in ROLE:
            o,n,uo,un,*_=packed(G,k); tot+=n; print(g,k,'bytes',n,'of',o,'free',o-n,'| quads',un,'old',uo)
