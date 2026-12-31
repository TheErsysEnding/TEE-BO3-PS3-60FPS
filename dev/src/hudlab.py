"""Places and words of the shorter display code (patch/hud.S) for the running measuring version: make(ahead) -> (code, on, off)   on/off: name -> commands.   hudlab.py = load and check the values"""
import sys; sys.path.insert(0,'@BO3@/src')
import cload,ldfile,struct
AT,WORK=0xdcfa00,0x2c99000; EF=open('@BO3@/build/patch/zm_all9.elf','rb').read(0xe00000); word=lambda a: struct.unpack_from('>I',EF,a-0x10000)[0]; b=lambda a,t,l=0: 0x48000000|(t-a)&0x3fffffc|l
def make(ahead=6):
    p='@BO3@/build/leaf/hud.S'; s=open('@BO3@/src/patch/hud.S',encoding='utf8').read().replace('AHEAD','%d'%ahead).replace(' .text\n',' .text\n .set HUDW,%#x\n .globl _start\n_start:\n'%WORK,1); open(p,'w',newline='\n').write(s)
    code,sym=cload.build([p],AT,(),'hud'); assert AT+len(code)<=0xdcfff0,len(code)
    P={'push':[(0x796580,b(0x796580,sym['hud_push']))],'pop':[(0x796c68,b(0x796c68,sym['hud_pop']))],'draw':[(0x796f58,b(0x796f58,sym['hud_draw']))],'lay':[(0x795ca8,b(0x795ca8,sym['hud_lay']))],
       'opac':[(0x795df0,0x607a0000),(0x795df4,0x2c040003),(0x795dfc,0x4800002c),(0x795df8,0x4081004c)],'mat':[(0x7c2c30,b(0x7c2c30,sym['mat_mul'])),(0x7c2988,b(0x7c2988,sym['mat_copy']))]}
    on={k:'; '.join('code %x %08x'%x for x in v) for k,v in P.items()}; off={k:'; '.join('code %x %08x'%(a,word(a)) for a,w in v[::-1]) for k,v in P.items()}; return code,on,off
if __name__=='__main__':
    c,on,off=make(); print(len(c),'Byte'); print('\n'.join('%s | %s'%(on[k],off[k]) for k in on))
