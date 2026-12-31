"""tab.py : the words of rep_fill's table out of the built binaries -> new_<place>.tab, and the first form without the window offset -> old_<place>.tab"""
import struct
def table(fn):
    b=open(fn,'rb').read(); i=b.index(struct.pack('>II',0x40194,0xfeed0000)); W=list(struct.unpack('>%dI'%((len(b)-i)//4),b[i:len(b)//4*4])); e=W.index(0x41d94)+2; return W[:e]
L=table('@BO3@/build/wf2/mem/rep/part/rep.bin'); F=table('@BO3@/build/wf2/mem/rep/final/rep.bin'); assert L==F; print(len(L),' '.join('%x'%x for x in L))
k=L.index(0x180208)+3; assert L[k]==0
for pl in (0x40000,0x70000):
    N=list(L); N[k]=pl; q=N.index(0x402b8); O=N[:q]+N[q+2:]
    for n,w in (('new',N),('old',O)): open('@BO3@/build/wf2/attack_rep/sim/%s_%x.tab'%(n,pl),'wb').write(struct.pack('>%dI'%len(w),*w))
