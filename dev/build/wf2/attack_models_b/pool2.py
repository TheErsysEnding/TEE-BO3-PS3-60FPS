"""pool2.py: (1) which instructions build the addresses of the two picture blocks, (2) where the pool is made (fd + ca508) and with which size, (3) limits of the command memory in the SPE programs"""
import sys,struct; sys.path.insert(0,'@BO3@/build/wf2/attack_models_b'); from ext import Elf
E=Elf('@BO3@/build/patch/zm_t33s.elf'); va,fs,o,ms=E.S[0]; T=E.f[o:o+fs]; W=struct.unpack('>%dI'%(len(T)//4),T[:len(T)//4*4])
def find(hi,lo,name):
    R=[]
    for i,w in enumerate(W):
        if w>>26==15 and (w>>16&31)==0 and (w&0xffff)==hi:
            r=w>>21&31
            for j in range(i+1,min(len(W),i+24)):
                v=W[j]
                if (v&0xffff)==lo and ((v>>26==14 and (v>>16&31)==r) or (v>>26==24 and (v>>21&31)==r)): R.append(va+4*i); break
    print(name,' '.join('%x'%a for a in R[:30]),len(R))
for a in (0x1a8ac80,0x1997400): find((a+0x8000)>>16,a&0xffff,'%x'%a)
for a in (0x379b00,0x36fb00,0x375b00,0x36bb00,0x380000,0x400000): find((a+0x8000)>>16,a&0xffff,'size %x'%a); find(a>>16,a&0xffff,'size ori %x'%a)
for d in (0xa500,0xa504,0xa508): 
    R=[]
    for i,w in enumerate(W):
        if w>>26==24 and (w&0xffff)==d:
            ra=w>>21&31
            for j in range(i-1,max(0,i-60),-1):
                v=W[j]
                if v>>26==15 and (v>>21&31)==ra:
                    if v&0xffff==0xc: R.append(va+4*i)
                    break
    print('c%x'%d,' '.join('%x'%a for a in R[:30]),len(R))
