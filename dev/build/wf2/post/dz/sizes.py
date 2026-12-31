"""sizes.py gen[:kind] ...: bytes of the packed programs (table + program + 16 head) against the place in the game"""
import sys; A=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/post/dz']
from lib import *; import tpl, importlib; from fxlib import load, assets, Tpl
S=snap(); L={x['name'].split('#')[1]:x for x in assets(S) if x['name'].startswith('effect_simple.hlsl#')}; P={}
for k in ROLE: x=L[[y for y in L if y.startswith(k)][0]]; load(S,x); P[k]=(x['total'],Tpl(S.rd(x['data'],x['total'])+bytes(32),1),x['data'])
def packed(G,k):
    t=P[k][1]; p,c=G.assemble(k); u=len(p)//16; con=[(a,c.get(a,[u])) for a,_,_ in t.con]; assert [a for a,_ in con]==list(range(len(con))) and u<4000
    tb=b''.join(struct.pack('>2B%dH'%len(q),a,len(q)-1,*q) for a,q in con); tb+=bytes(-len(tb)%16); m=bytearray(p)
    for a,q in con:
        for y in q:
            if y<u: m[16*y:16*y+16]=bytes(16)
    return tb,tpl.pack(bytes(m)),u
if __name__=='__main__':
    print('place',{k:v[0] for k,v in P.items()},'addresses',['%x'%v[2] for v in P.values()])
    for a in A:
        g,_,kind=a.partition(':'); G=importlib.import_module(g)
        if kind: G.KIND[0]=kind
        o=[]
        for k in ROLE: tb,pk,u=packed(G,k); n=16+len(tb)+len(pk); o.append('%s %d (%+d)'%(k,n,P[k][0]-n))
        print(a,'|'.join(o))
