"""fxlib.py: templates of the effect programs, filling in numbers, the shortener of version 19 (PC copy), naming the finished programs of frame1"""
import sys, os, struct, subprocess, json, collections, pickle
_a=sys.argv; sys.argv=['x']; sys.path[:0]=['@BO3@/src','@BO3@/build/wf2/fpload','@BO3@/build/wf2/sim']
from dump import *; from simtool import fphash, fplen
sys.argv=_a; D='@BO3@/build/wf2/fx/'; F=0xffffffff
sw=lambda w:((w>>16)|(w<<16))&F
f4=lambda v:struct.pack('>4I',*[sw(struct.unpack('>I',struct.pack('>f',x))[0]) for x in v])
_S=None
def snap():
    global _S
    if _S is None: _S=Snap('r20c')
    return _S
def templates(part='effect_simple'):
    S=snap(); R={}
    for x in assets(S):
        if part in x['name']:
            t=load(S,x)
            if t: R[x['name'].split('#')[1]]=t
    return R
def fill(prog,con,vals):
    """program bytes with the numbers vals {entry: 4 floats} at their places"""
    b=bytearray(prog)
    for c,d,P in con:
        for p in P:
            if 16*p<len(b): b[16*p:16*p+16]=f4(vals[c])
    return bytes(b)
def blob_write(n,L):
    """L = [(program, control word, id)]"""
    with open(D+n,'wb') as f:
        f.write(struct.pack('>I',len(L)))
        for p,ct,i in L: f.write(struct.pack('>4I',i,ct,len(p)//16,1)+p)
def blob_read(n):
    b=open(D+n,'rb').read(); c,=struct.unpack_from('>I',b); o=4; O=[]
    for i in range(c): h=struct.unpack_from('>4I',b,o); o+=16; O.append((h,b[o:o+16*h[2]])); o+=16*h[2]
    return O
def shorten(L,name='x/tmp'):
    """list of (program, registers) -> list of (program, registers) after the shortener of version 19"""
    blob_write(name+'.blob',[(p,r<<24|0x400,i) for i,(p,r) in enumerate(L)]); env=dict(os.environ,MSYS_NO_PATHCONV='1',T='400')
    r=subprocess.run(['wsl','-e','sh','-c','T=400 sh @BO3_WSL@/build/wf2/fx/short.sh %s.blob %s.out'%(name,name)],stdin=subprocess.DEVNULL,capture_output=True,env=env); t=r.stdout.decode('utf8','replace')
    O=[(q,h[1]>>24) for h,q in blob_read(name+'.out')]; assert len(O)==len(L),t; return O,t
