"""pict.py snap: the timed live file live/jobt.S, all five forms, in the whole main picture with real queues; shows also what the counters hold"""
import sys; SN=sys.argv[1]; FO=sys.argv[2:] or list('01234'); sys.argv=['x',SN]; exec(open('@BO3@/build/wf1/r2_server/job/picj.py',encoding='utf8').read())
import os; os.makedirs(D+'ppcout/live',exist_ok=True); W0=0x2c9e200; b,y=bld('live/jobt',WORK=W0); print(len(b),{k:'%x'%v for k,v in y.items() if k.startswith('jt_')}); K={}
_c=jobq.prep
def go2(k):
    import types
    ex=[(AT,b),(0xd20128,struct.pack('>I',0x48000000|(y['jt_'+k]-0xd20128)&0x3fffffc)),(W0,bytes(320))]
    global sv; old=sv.mk; box=[]
    def mk2(*a,**kw): m=old(*a,**kw); box.append(m); cl=m.close; m.close=lambda: (K.__setitem__(k,struct.unpack('>40Q',m.read(W0,320))),cl()); return m
    sv.mk=mk2
    try: return go(ex)
    finally: sv.mk=old
for k in FO:
    B=go2(k); ok=[p[2]==q[2] for p,q in zip(A[0],B[0])]; ca,cb=A[1],B[1]; d=sorted(x for x in set(ca)|set(cb) if ca.get(x,-1)!=cb.get(x,-1) and not W0<=x<W0+320); e=[x for x in d if x not in A[2] and x not in B[2]]
    q=K[k]; print(SN,'form',k,[(x[0],x[1],len(x[2])) for x in B[0]],'jobs the same',ok,'different bytes %d / %d'%(len(d)-len(e),len(e)),['%x'%x for x in e[:8]],'counters',[(q[8*i],q[8*i+1],q[8*i+2],q[8*i+3]) for i in range(5)],flush=True)
