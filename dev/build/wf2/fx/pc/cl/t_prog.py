"""t_prog.py: which vertex programs does the part accept? all programs of the snapshots (as the game has them) and all shorter ones that version 20 makes out of them (vp's converter, results of its PC version)"""
import sys, struct; sys.argv=['x','0']; sys.path[:0]=['@BO3@/build/wf2/fx/pc/cl','@BO3@/build/wf2/vp/c','@BO3@/build/wf2/vp']
from t_cloud import *; import vpx, re
from scanall import findall
live(); mm=Mem().cmd('@BO3@/logs/snap/frame2/frame.cmd'); C=next(quads(mm,d)[0] for d in frame(mm,consts=True,allstate=True) if d.vp==0x3301cab0); EN=0x40003000; m.map(0x3f000000,0x10000)
def ask(words):
    b=struct.pack('>%dI'%len(words),*words)+bytes(256); m.write(0x3f000000,b); m.w32(EN+8,0x0f000000); setup(C,vp=EN); [m.w32(WK+64+4*i,0) for i in range(32)]; call(); return not fall
for sn in ('fire','r20c'):
    s=Mem().snap(sn); P=findall(s); ok=[]
    for a,(W_,K,O,n) in sorted(P.items()):
        if ask([s.u(a+4*i) for i in range(n)]): ok.append(a)
    use=[a for a,(W_,K,O,n) in P.items() if any(re.search(r'c\[38[6-9]\]|c\[39[01]\]',vpx.text(vpx.decode(w))) for w in W_)]
    print(sn,len(P),'programs, accepted:',[hex(a) for a in ok],'reading cloud numbers:',[hex(a) for a in use])
from mktab import blocks, D
R,P=blocks('fire'); o=open(D+'out5.bin','rb').read(); k=0; ok=[]; n=0
for a in R:
    q,nw=struct.unpack_from('<2I',o,k); w=list(struct.unpack_from('<%dI'%nw,o,k+8)); k+=8+4*nw; n+=1
    if ask(w): ok.append((hex(a),q>>16,w.index(0x20000) if 0x20000 in w else None))
    if a==0x3301cab0: print('short rain program',[hex(x) for x in w[:14]])
print('converted',n,'accepted (address, kind, words)',ok)
