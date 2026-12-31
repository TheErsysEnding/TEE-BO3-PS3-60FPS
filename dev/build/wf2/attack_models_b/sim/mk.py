"""mk.py: input of my simulator: regions of a snapshot, job programs out of zm_t33s.elf with and without the hook words of a models part (part.json), the filter.
mk.py [part.json filt.bin EA] -> run/<snap>.txt, run/<job>_o.img, run/<job>_n.img"""
import sys, json, struct, os
sys.path.insert(0,'@BO3@/build/wf2/attack_models_b'); import ext
D='@BO3@/build/wf2/attack_models_b/sim/run/'; os.makedirs(D,exist_ok=True)
def snaps(ea,n):
    for s in ('r20c','fire'):
        J=json.load(open('@BO3@/logs/snap/%s/snap.json'%s)); r=J['regions']; r=eval(r) if isinstance(r,str) else r; L=[]; hit=False
        for a,l,x,o in r:
            a=int(a,16); l=int(l,16) if isinstance(l,str) else l; o=int(o,16) if isinstance(o,str) else o
            p='@BO3_WSL@/logs/snap/%s/mem.bin'%('r20' if s=='r20c' else s); L.append('%s %x %x %x'%(p,a,l,o)); hit|=a<=ea and ea+n<=a+l
        if s=='r20c': L.append('@BO3_WSL@/build/patch/zm_t33s.elf 10000 dba000 0'); hit=ea+n<=0xdca000
        if not hit: L.append('- %x %x 0'%(ea&~0xffff,0x20000))
        open(D+s+'.txt','w',newline='\n').write('\n'.join(L)+'\n')
def imgs(part,ea,elf='@BO3@/build/patch/zm_t33s.elf',names=('depth','sm','bsp'),out=''):
    e=ext.Elf(elf); d=json.load(open(part)); W=[w for p in d['parts'].values() for w in p['places']]
    for n in names:
        a,l=ext.J[n]; b=bytearray(e.rd(a,l)); open(D+n+out+'_o.img','wb').write(b); k=0
        for w in W:
            v=int(w[0],16)
            if a<=v<a+l:
                assert b[v-a:v-a+4].hex()==w[1],(w,b[v-a:v-a+4].hex()); x=w[2]
                if x[:2]=='b ':
                    lab=x[2:]; off=LAB[lab](v) ; t=ea+off; assert 0<t-v<0x2000000 and (t-v)%4==0; x='%08x'%(0x48000000|t-v)
                b[v-a:v-a+4]=bytes.fromhex(x); k+=1
        open(D+n+out+'_n.img','wb').write(b); print(n,k,'words')
class Lab(dict):
    def __missing__(s,k): return lambda v: v&0xffff          # filt_ref_<job> = filt + (address of the word & ffff)
LAB=Lab()
if __name__=='__main__':
    A=sys.argv[1:]; part=A[0] if A else '@BO3@/build/wf2/models/part/final/part.json'; ea=int(A[2],16) if len(A)>2 else 0xd98000
    snaps(ea,0x8000); imgs(part,ea)
    f=A[1] if len(A)>1 else '@BO3@/build/wf2/models/part/final/filt.bin'; b=open(f,'rb').read(); open(D+'filt.bin','wb').write(b); print('filter',len(b),struct.unpack_from('>8I',b))
