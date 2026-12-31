"""proglen.py name round: vertex programs of the shadow draws: length, draws, triangles, transforms (queue of 22)"""
import sys, collections; NM_=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/shadow/cut','@BO3@/build/wf2/mem']; from cmpcut import *; from vcache import fifo
P='@BO3@/build/wf2/shadow/cut/run/out/'
def plen(m,a):
    a=0x30000000|a&0xffffffc; w=[m.u(a+4*i) for i in range(2)]; return w
if __name__=='__main__':
    for t0,ts in (('step 8',(23,24)),('step 9',(25,26,27,28))):
        S=collections.defaultdict(collections.Counter)
        for t in ts:
            m,D,nw,end=run(P+'%s_%d_%s.bin'%(NM_[0],t,NM_[1]),t)
            for d in D:
                p=d[9]; c=S[p]; c['draws']+=1
                if d[3] is None or len(d[3])%3: continue
                c['tri']+=len(d[3])//3; c['T']+=fifo(d[3],22)
        for p,c in sorted(S.items(),key=lambda q:-q[1]['T']):
            w=[]; n=0; a=0x30000000|(p&0x1ffffffc)
            try:
                k=a; w=[m.u(k+4*i) for i in range(160)]; i=0; mask=None; res=None
                while i<160 and w[i] is not None:
                    h=w[i]
                    if h&3 or h==0x20000: break
                    cnt=h>>18&0x7ff; me=h&0xfffc
                    if 0xb80<=me<0xc00: n+=cnt/4
                    if me==0x1ff0: mask=[hex(x) for x in w[i+1:i+1+cnt]]
                    i+=1+cnt
            except Exception as e: w=[str(e)]
            print(t0,'program',hex(p),'instructions',n,dict(c),'| masks',mask,'| head',[hex(x) if isinstance(x,int) else x for x in w[:4]])
