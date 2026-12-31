"""matref.py: which code reads the pointers of the post-processing materials (1987204..198724c)?  All instructions with the displacements 7200..7250 whose base register was loaded with 'lis rX,198', plus all other ways to such an address (addi/ori with the same low half)"""
import struct, collections, sys
sys.path[:0]=['@BO3@/src']; f=open('@BO3@/input/EBOOT.elf','rb').read(); ph=struct.unpack('>Q',f[32:40])[0]; n=struct.unpack('>H',f[56:58])[0]; S=[]
for i in range(n):
    t,fl,off,va,pa,fs,ms,al=struct.unpack_from('>IIQQQQQQ',f,ph+56*i)
    if t==1 and fl&1: S.append((va,f[off:off+fs]))
H=collections.defaultdict(list)
for va,b in S:
    W=struct.unpack('>%dI'%(len(b)//4),b); print('code %x..%x'%(va,va+len(b)))
    for i,w in enumerate(W):
        op=w>>26; d=w&0xffff
        if 0x7200<=d<0x7250 and op in (32,33,36,37,14,24,58,34,40):
            ra=w>>16&31; k=None
            for j in range(i-1,max(0,i-600),-1):
                x=W[j]
                if x>>26==15 and x>>21&31==ra and x>>16&31==0: k=x&0xffff; break
                if x==0x4e800020: break
            if k==0x198 or k is None: H[d].append(('%x'%(va+4*i),{32:'lwz',33:'lwzu',36:'stw',37:'stwu',14:'addi',24:'ori',58:'ld',34:'lbz',40:'lhz'}[op],'%x'%k if k else '?'))
NM={0x7204:'resample_final',0x7208:'cubic_final',0x720c:'shift',0x7210:'downsample',0x7214:'downsample_hq',0x7218:'convolution',0x721c:'convolution_hq',0x7220:'remap',0x7224:'blur_x',0x7228:'blur_y',0x722c:'combine',0x7230:'apply',0x7234:'apply_hq',0x7238:'apply_null',0x723c:'apply_exp',0x7240:'apply_hq_exp',0x7244:'apply_null_exp',0x7248:'apply_thermal',0x724c:'lut2dv'}
for d in sorted(H): print('%x %-14s'%(0x1980000+d,NM.get(d,'')),len(H[d]),H[d][:14])
