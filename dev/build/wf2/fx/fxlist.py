"""which templates do the steps 31 and 36 use (match.json of fpload): draws, indices, instructions"""
import json, collections, sys; sys.path[:0]=['@BO3@/src','@BO3@/build/wf2/fpload']
A=sys.argv[1:] or ['31','36']; sys.argv=['x']
from dump import *; import fpdis
S=Snap('r20c'); L={x['name']:x for x in assets(S)}; M=json.load(open('@BO3@/build/wf2/fpload/match.json'))
for st in map(int,A):
    C=collections.defaultdict(lambda:[0,0,0,0]); V={}
    for i,r in enumerate(('hf0','hf1')):
        for s,a,ct,nd,nv,hit in M[r]:
            if s==st: C[hit[0]][2*i]+=nd; C[hit[0]][2*i+1]+=nv
    print('step',st,'templates',len(C))
    for k,v in sorted(C.items(),key=lambda t:-t[1][3]-t[1][1]):
        t=load(S,L[k]); O,K,R=fpdis.dec(t.prog,3000); print('  %-60s hf0 %3d draws %6d idx | hf1 %3d draws %6d idx | %3d inst %d tex %d regs sw %02x con %d'%(k,*v,len(O),sum(' TEX' in o or ' TXP' in o or ' TXL' in o or ' TXB' in o for o in O),t.regs if hasattr(t,'regs') else -1,t.sw,len(t.con)))
