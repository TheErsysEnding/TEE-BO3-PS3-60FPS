"""same.py: do the index lists and corners of the shadow casters ever change? The memory behind every draw of the shadow lists (snapshot r20, program 304e7950 and the other plain ones) compared between all recordings of the main memory"""
import os,sys,struct; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/shadow/cut'); import numpy as np, json, glob, hashlib
from cmpcut import *
S={}
for n in ('r20','fire'):
    j=json.load(open('@BO3@/logs/snap/%s/snap.json'%n)); mm=np.memmap('@BO3@/logs/snap/%s/mem.bin'%n,np.uint8,'r'); a,l,f,o=[x for x in j['regions'] if int(x[0],16)==0x30000000][0]; S[n]=mm[o:o+l]
for n in ('frame1','frame2','frame3'):
    p='@BO3@/logs/snap/%s/frame.cmd'%n
    if os.path.exists(p): mm=np.memmap(p,np.uint8,'r'); S[n]=mm[64:64+0x9f00000]
print({k:'%x'%len(v) for k,v in S.items()})

W={'r20':{},'fire':{}}; H='@BO3@/build/wf2/shadow/cut/run/out/'
import collections
keys={}
for t in range(23,29):
    m,D,nw,end=run(H+'ref_%d_0.bin'%t,t)
    for d in D:
        if not d[2] or (d[4]>>31)==0 or not 0<=(d[1]&0x7fffffff)<0x9f00000: continue
        i0=d[1]&0x7fffffff; keys[(i0,d[2],d[4]&0x7fffffff)]=(d[9],d[10] if len(d)>10 else 0)
print(len(keys),'different (index list, number, corners) of the shadow lists, corners and indices in main memory')

def h(k,key):
    i0,n,p0=key; mm=S[k]; ib=mm[i0:i0+2*n].tobytes(); ix=np.frombuffer(ib,'>u2'); lo,hi=int(ix.min()),int(ix.max()); return hashlib.md5(ib).hexdigest()[:6],hashlib.md5(mm[p0+8*lo:p0+8*hi+8].tobytes()).hexdigest()[:6]
Z=collections.Counter(); L=[]
for key in keys:
    a,b=h('r20',key),h('fire',key); c=[h(x,key) for x in ('frame1','frame2','frame3')]
    z=(a==b, c[0]==c[1]==c[2]); reg='%x'%(key[0]>>20); vp='%x'%keys[key][0]; Z[(z,vp)]+=1
    if not z[0]: L.append((key[0],key[1],key[2],a[0]==b[0],a[1]==b[1],vp))
print('((r20 = fire, frame1 = frame2 = frame3), vertex program): number'); [print(k,v) for k,v in sorted(Z.items(),key=lambda x:-x[1])]
print('different between r20 and fire:',len(L)); L.sort()
for x in L[:60:3]: print('%x n %d corners %x indices same %s corners same %s vp %s'%x)
print('address ranges of these:', collections.Counter('%x'%(x[0]>>16) for x in L).most_common(30))
