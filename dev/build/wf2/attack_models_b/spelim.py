"""spelim.py: every SPE program in the executable that uses the counter of the command memory (iohl/ila .. a268 behind ilhu ..d): places, limit constant and step. Reads zm_t35s.elf"""
import sys,struct,re; sys.path.insert(0,'@BO3@/build/wf2/attack_models_b'); from ext import Elf
E=Elf('@BO3@/build/patch/%s.elf'%(sys.argv[1] if len(sys.argv)>1 else 'zm_t35s')); 
for va,fs,o,ms in E.S:
    d=E.f[o:o+fs]; W=struct.unpack('>%dI'%(len(d)//4),d[:len(d)//4*4])
    for i,w in enumerate(W):
        # iohl rt, 0xa268 : opcode 9 bits 011000001 = 0xc1
        if w>>23==0xc1 and (w>>7&0xffff)==0xa268:
            L=[]
            for j in range(max(0,i-60),min(len(W),i+60)):
                v=W[j]
                if v>>23==0x82 and (v>>7&0xffff) in(0x37,0x36): L.append('ilhu %x@%x'%(v>>7&0xffff,va+4*j))
                if v>>23==0xc1 and (v>>7&0xffff) in(0x9b00,0x1b00,0xfb00): L.append('iohl %x@%x'%(v>>7&0xffff,va+4*j))
                if v>>25==0x21 and (v>>7&0x3ffff)==0x4000: L.append('ila 4000@%x'%(va+4*j))
                if v>>23==0x81 and (v>>7&0xffff)==0x4000: L.append('il 4000@%x'%(va+4*j))
            print('%x'%(va+4*i),' '.join(L))
