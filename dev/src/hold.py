"""Keeps buttons pressed while other commands run: hold.cmd(f, buttons) -> command text 'w32 ...' ; hold.py buttons_hex | 0   (0800 = shoot, 0400 = aim)"""
import sys,re,json,os; sys.path.insert(0,'@BO3@/src')
from remote import send; from ps3 import *
J=json.load(open('@BO3@/build/%s.json'%os.environ.get('BUILD','bo3zm18m'))); _p=[0]
KP='@BO3@/build/hold_places.json'
def spots():
    """(place of the button words, TOC) inside the plugin: from the plugin built last, then all earlier ones. The words 0, 0, 80808080 in its data show the place (the first one is 1 after "take 1")"""
    import struct; L=[tuple(x) for x in json.load(open(KP))] if os.path.exists(KP) else [(0x77ec,0xf880)]; d=open('@BO3@/build/auto.sym.prx','rb').read()
    so=struct.unpack_from('>Q',d,40)[0]; n,sx=struct.unpack_from('>2H',d,60); S=[struct.unpack_from('>2I6Q',d,so+64*i) for i in range(n)]; nm=lambda s: d[S[sx][4]+s[0]:].split(b'\0',1)[0]
    toc=[s[3] for s in S if nm(s)==b'.toc'][0]+0x8000; H=[]
    for s in S:
        if s[1]!=1 or not s[2]&2: continue                       # contents that are loaded
        b=d[s[4]:s[4]+s[5]]; i=-1
        while (i:=b.find(struct.pack('>3I',0,0,0x80808080),i+1))>=0: H.append((s[3]+i,toc))
    assert len(H)==1,H
    if H[0] not in L: L.insert(0,H[0]); json.dump(L,open(KP,'w'))
    return H+[x for x in L if x!=H[0]]
def place(f):
    """address of the button word in the plugin, checked"""
    if not _p[0]:
        g=lambda a,n=1:[int(x,16) for x in re.search(r'^%08x: (.*)$'%a,send(f,'r32 %x %d'%(a,n),15,1.5),re.M)[1].split()]
        o=g(J['cbw'])[0]; fn,toc=g(o,2); bad=[]
        for q,tc in spots():
            p=q+toc-tc; w=g(p,3)
            if w[0]==1 and w[1] in(0,0x400,0x800,0xc00) and w[2]==0x80808080: _p[0]=p+4; break
            bad.append((hex(p),[hex(x) for x in w]))
        assert _p[0],('nicht gefunden',hex(o),hex(fn),hex(toc),bad)
    return _p[0]
def cmd(f,b): return 'w32 %x %x'%(place(f),b)
if __name__=='__main__': f=ftp(); print(send(f,cmd(f,int(sys.argv[1],16)),10,1).strip()[-60:]); f.quit()
