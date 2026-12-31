import sys,collections; sys.path.insert(0,'@BO3@/build/wf2/attack_order4'); sys.argv=['x']; from h4 import *
for name,cur in (('r20',0),('fire',1)):
    sc=Scene(name,cur); m=sc.m; want={e[0]>>2 for e in sc.E}
    for st in (2,13):
        a=sc.cmd(st)[3]; L=np.frombuffer(m.arr(m.u(a),2*m.u(a+4)).tobytes(),'>u2').reshape(-1,4); hit=np.isin(L[:,3],list(want)); print(name,st,len(L),'first halfwords: figures',collections.Counter(['%04x'%x for x in L[hit,0]]).most_common(6),'others',collections.Counter(['%04x'%x for x in L[~hit,0]]).most_common(8))
