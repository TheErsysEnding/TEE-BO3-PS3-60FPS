"""lsuse.py: which SPE programs of the game name a local store address in 2a00..37ff (free area behind the kernel of the job queue)?"""
import json, struct, collections
P=json.load(open('@BO3@/build/wf1/spe_lib/programs.json')); E=open('@BO3@/build/patch/zm_t35s.elf','rb').read(); EB=open('@BO3@/input/EBOOT.elf','rb').read()
def rd(a,n,E=EB):
    for i in range(struct.unpack_from('>H',E,56)[0]):
        t,fl,o,v,p,fs,ms,al=struct.unpack_from('>2I6Q',E,struct.unpack_from('>Q',E,32)[0]+56*i)
        if t==1 and v<=a<v+fs: return E[o+a-v:o+a-v+n]
sx=lambda v,n:v-(1<<n) if v>>(n-1)&1 else v
tot=0
for n,(a,z) in sorted(P.items()):
    b=rd(int(a,16),z); tot+=1
    if b is None: print(n,a,'not in the file'); continue
    H=[]
    for i,w in enumerate(struct.unpack('>%dI'%(len(b)//4),b[:len(b)&~3])):
        pc=0x4000+4*i; o9=w>>23; o7=w>>25
        if o7==0x21: v=w>>7&0x3ffff; k='ila'
        elif o9==0x81: v=sx(w>>7&0xffff,16); k='il'
        elif o9 in (0x61,0x41): v=(w>>7&0xffff)<<2&0x3ffff; k='lqa/stqa'
        elif o9 in (0x67,0x47): v=(pc+(sx(w>>7&0xffff,16)<<2))&0x3ffff; k='lqr/stqr'
        elif o9 in (0x60,0x62,0x64,0x66): v=((w>>7&0xffff)<<2 if o9 in(0x60,0x62) else pc+(sx(w>>7&0xffff,16)<<2))&0x3ffff; k='branch'
        elif o9==0xc1: v=w>>7&0xffff; k='iohl'
        else: continue
        if 0x2a00<=v<0x3800: H.append((k,'%x:%x'%(pc,v)))
    c=collections.Counter(k for k,_ in H); print('%-32s %7d %s %s'%(n,z,dict(c),[x for k,x in H if k in('ila','lqa/stqa','lqr/stqr','branch')][:6]))
print(tot)
