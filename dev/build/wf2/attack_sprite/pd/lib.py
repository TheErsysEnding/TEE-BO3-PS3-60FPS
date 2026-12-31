"""lib.py: shared pieces of attack_fx: templates, material numbers, shortener run in the own folder, cases for c/eq.c"""
import sys, os, struct, subprocess, pickle, collections, itertools
_a=sys.argv; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/attack_sprite/pd','@BO3@/build/wf2/fx','@BO3@/build/wf2/fpload','@BO3@/src','@BO3@/build/wf2/sim']
import numpy as np, fxlib, fxgen as G0
from fxlib import templates, fill, snap, f4
sys.argv=_a; HERE='@BO3@/build/wf2/attack_sprite/pd/'
ROLE=G0.ROLE; BL={'84eaf22a':0,'df736c10':0,'ba2b94b3':0,'ee56714d':0,'f8527630':1,'b40d2c2a':1,'4ca6cd11':2,'bbc1ecdb':2}
def wsl(cmd):
    env=dict(os.environ,MSYS_NO_PATHCONV='1'); r=subprocess.run(['wsl','-e','sh','-c',cmd],stdin=subprocess.DEVNULL,capture_output=True,env=env); return r.stdout.decode('utf8','replace')+r.stderr.decode('utf8','replace')
def blob(L,n):
    with open(HERE+n,'wb') as f:
        f.write(struct.pack('>I',len(L)))
        for i,(p,r) in enumerate(L): f.write(struct.pack('>4I',i,r<<24|0x400,len(p)//16,1)+p)
def unblob(n):
    b=open(HERE+n,'rb').read(); c,=struct.unpack_from('>I',b); o=4; O=[]
    for i in range(c): h=struct.unpack_from('>4I',b,o); o+=16; O.append((bytes(b[o:o+16*h[2]]),h[1]>>24)); o+=16*h[2]
    return O
def mats():
    """distinct (template, blend, numbers of the material) of the snapshot: list of dicts"""
    S=snap(); U=pickle.load(open(HERE+'x/uses_r20c.pkl','rb')); R={}
    for x in U:
        if x['ps'] not in ROLE: continue
        m=x['m']; n=(S.u32(m+20)>>4)&63; t=S.u32(m+32); K={}
        for i in range(n): a=t+32*i; K[S.u32(a)]=tuple(float(q) for q in struct.unpack('>4f',S.rd(a+16,16)))
        d=K.get(0x5daffd11,(0,0,0,0)); k=K.get(0x5b979c26,(1,0,0,0)); l=K.get(0x4bfb8031,(0,1,0,1)); f=K.get(0xe5273d62,(0,0,0,0)); key=(x['ps'],d,k,l,f); R.setdefault(key,[]).append(x['name'])
    return R
def nums(t,d,k,l,f,e,s,ti,n): V=dict(d=d,e=e,k=k,l=l,s=(s,0,0,0),t=(*ti,1),f=f,n=(*n,0,0)); return {i:V[x] for i,x in enumerate(ROLE[t])}
