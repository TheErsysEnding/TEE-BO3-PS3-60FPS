"""statik.py: is what the filter reads the same in other recordings (other sessions, other moments)? Then nothing writes it during a picture"""
import json,collections,numpy as np,sys
S='@BO3@/logs/snap/'
def snap(n):
    J=json.load(open(S+n+'/snap.json')); r=J['regions']; r=eval(r) if isinstance(r,str) else r; f=np.memmap(S+n+'/mem.bin',np.uint8,'r')
    for a,l,x,o in r:
        a=int(a,16); l=int(l,16) if isinstance(l,str) else l; o=int(o,16) if isinstance(o,str) else o
        if a==0x30000000: return lambda e,n: f[o+e-a:o+e-a+n]
def frame(n): f=np.memmap(S+n+'/frame.cmd',np.uint8,'r'); return lambda e,k: f[72+e-0x30000000:72+e-0x30000000+k]
M={'r20':snap('r20'),'fire':snap('fire'),'frame2':frame('frame2'),'frame3':frame('frame3')}
for s,b in (('fire','fire'),('r20c','r20')):
    for j in ('depth','sm'):
        R=collections.OrderedDict()
        for l in open('run/get_%s_%s.log'%(s,j)):
            ea,n,tag,k=l.split(); ea=int(ea,16); n=int(n,16); tag=int(tag)
            if ea<0x30000000 or tag==6 and n>4096: continue
            if 1<=tag<=16: R[ea,n]='idx' if tag<=8 else 'pos'
        T=collections.defaultdict(lambda:[0,0]); D=collections.defaultdict(list)
        for (ea,n),c in R.items():
            x=M[b](ea,n)
            for o in M:
                if o==b: continue
                y=M[o](ea,n); e=bool(np.array_equal(x,y)); T[c,o][0]+=1; T[c,o][1]+=not e
                if not e: D[c,ea>>16].append((o,int((np.asarray(x)!=np.asarray(y)).sum()),n))
        print(s,j,{k:tuple(v) for k,v in T.items()})
        for k,v in sorted(D.items(),key=lambda t:t[0][1]): print('   ',k[0],'%x0000'%k[1],len(v),v[:4])
