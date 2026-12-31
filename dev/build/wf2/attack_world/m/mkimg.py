"""mkimg.py out.img [in.bin] [rigid] [lamps] [blob=d42000]: r_draw_depth with the ways into cut.bin; prints the changed words as places of the executable (memory address = bc8280 + image address)"""
import sys, struct, subprocess, os; A=sys.argv[1:]; H='@BO3@/build/wf2/attack_world/m/'
def words(src=None, rigid=False, lamps=False, blob=0xd42000):
    d=bytearray(open(src or '@BO3@/build/spe/r_draw_depth.bin','rb').read()); old=bytes(d); size=(os.path.getsize(H+'cut.bin')+127)&~127; assert 0x4000<size<=0x4c80
    P='/usr/local/ps3dev/spu/bin/spu-'; c='cd @BO3_WSL@/build/wf2/attack_world/m && %sgcc -nostdlib -DSIZE=%d -Wl,-Ttext=0x19d10,--defsym,g2ce8=0x6ce8,--defsym,g2f78=0x6f78,--defsym,g4428=0x8428,--defsym,lstat=0x27004,--defsym,lrigid=0x27008 -o stub.elf stub.S && %sobjcopy -O binary -j .text stub.elf stub.bin && %snm stub.elf'%(P,0x4000,P,P)
    r=subprocess.run(['wsl','-e','sh','-c',c],stdin=subprocess.DEVNULL,capture_output=True,text=True,env=dict(os.environ,MSYS_NO_PATHCONV='1')); assert not r.returncode,r.stderr; S={l.split()[2]:int(l.split()[0],16) for l in r.stdout.splitlines() if len(l.split())==3}
    s=bytearray(open(H+'stub.bin','rb').read()); assert len(s)==112,len(s); assert 0<=blob-0x2070-0xbddf90<0x2000000; struct.pack_into('>I',s,0,0x48000000|blob-0x2070-0xbddf90); assert not any(d[0x15d10:0x15d80]); d[0x15d10:0x15d80]=s; g=lambda a: struct.unpack_from('>I',d,a)[0]; p=lambda a,v: struct.pack_into('>I',d,a,v)
    brsl=lambda a,t: 0x33000000|((t-(a+0x4000))>>2&0xffff)<<7
    assert g(0x2f74)==0x33000000|((0x2ce8-0x2f74)>>2&0xffff)<<7 and g(0x3ab8)==0x42000003|0x7af8<<7 and g(0x51d8)==0x33000000|((0x4428-0x51d8)>>2&0xffff)<<7 and g(0xfb58)==0x42000003|0x13b98<<7
    p(0x2f74,brsl(0x2f74,S['s1'])); p(0x3ab8,0x42000003|S['s2']<<7)
    if rigid: p(0x51d8,brsl(0x51d8,S['s3']))
    if lamps: p(0xfb58,0x42000003|(S['s2']+1)<<7)
    L=[(0xbc8280+a,struct.unpack_from('>I',old,a)[0],g(a)) for a in range(0,len(d),4) if d[a:a+4]!=old[a:a+4]]; return d,L,size
if __name__=='__main__':
    src=next((x for x in A[1:] if x.endswith('.bin')),None); blob=int(next((x[5:] for x in A if x.startswith('blob=')),'d42000'),16); d,L,size=words(src,'rigid' in A,'lamps' in A,blob); b=open(H+'cut.bin','rb').read(); open(A[0],'wb').write(bytes(d)); print(len(L),'words changed, blob',size,'bytes'); print(' '.join('%x:%08x>%08x'%x for x in L if not 0xbddf90<=x[0]<0xbde000))
