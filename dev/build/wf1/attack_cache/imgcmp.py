"""imgcmp.py: images of my parts in the finished builds against version 19: every changed word must belong to my parts"""
import json, struct
def words(n):
    E=open(n,'rb').read(); ph=struct.unpack_from('>Q',E,32)[0]; k=struct.unpack_from('>H',E,56)[0]; S=[struct.unpack_from('>2I6Q',E,ph+56*i) for i in range(k)]
    def f(a,m):
        for t,fl,o,v,p,fs,ms,al in S:
            if t==1 and v<=a and a+m<=v+fs: return E[o+a-v:o+a-v+m]
    return f
J=lambda p: json.load(open('@BO3@/build/wf1/'+p))['parts']
K=J('r2_server/pm/part_kernel.json')
SETS={'kernel':(0xb0a100,0x1dc0,[w for p in K.values() for w in p['places']]),'shader copy':(0xbe8680,0x6000,J('spe_draw/shpatch/part.json')['shcopy']['places']),'figures':(0xda5280,123776,J('attack_cache/cache2/part.json')['cache']['places'])}
A=words('@BO3@/build/patch/zm_all10.elf')
for n in ('zm_talls','zm_tall'):
    f=words('@BO3@/build/patch/%s.elf'%n)
    for s,(b,z,L) in SETS.items():
        x=A(b,z); best=None
        for off in (0,0x1f90000):
            y=f(b+off,z)
            if y is None: continue
            d=[i for i in range(0,z,4) if x[i:i+4]!=y[i:i+4]]
            if best is None or len(d)<len(best[1]): best=(off,d,y)
        off,d,y=best; M={int(a,16)-b:w for a,o,w in L}; ex=[i for i in d if i not in M]; ms=[i for i in M if len(M[i])==8 and M[i]!='%08x'%struct.unpack_from('>I',y,i)[0]]
        print(n,s,'at %x'%(b+off),'words that differ from version 19:',len(d),'of my parts:',len(M),'not explained:',['%x'%(b+i) for i in ex][:6],len(ex),'missing:',ms[:4])
        if s=='figures':
            g=lambda a: struct.unpack_from('>I',y,a-b)[0]; h,l=g(0xdc08c8),g(0xdc08d0); at=(h>>7&0xffff)<<16|(l>>7&0xffff); e=f(at,1504); print('    extension at %x (mod 128 = %d), the bytes of ext.bin: %s'%(at,at%128,e==open('@BO3@/build/wf1/r2_waitscene/cache2/ext.bin','rb').read()), 'behind it',(f(at+1504,32) or b'').hex())
