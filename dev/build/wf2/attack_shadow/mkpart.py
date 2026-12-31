"""mkpart.py live [at=da0000] [work=2c9e900]  -> part/live/part.json   (partlive.py; switch = word work + 128: 1 on, 0 off; variants: 0 nothing, 2 = installed: main program side + stub in the job, 1 = everything)
mkpart.py final                              -> part/final/part.json  (addparts / rec20gfx: one part, may lie anywhere behind bddf90, address divisible by 128)
Checker's copy of the author's mkpart.py + mkimg.py with own folders. Takes src_fix/{cut.S, stub.S} and the program bench/b/final/cut.bin that bench/mk.py has built out of src_fix and that the tests ran with."""
import sys, os, json, struct, shutil, subprocess
R='@BO3@/build/wf2/attack_shadow/'; REL='build/wf2/attack_shadow/'; BIN=R+'bench/b/final/cut.bin'; MAX=0x3600; W=lambda p: p.replace('C:','/mnt/c')
def g(b,a): return struct.unpack_from('>I',b,a)[0]
def words(blob=0xd42000):
    d=bytearray(open('@BO3@/build/spe/r_draw_depth.bin','rb').read()); old=bytes(d); size=(os.path.getsize(BIN)+127)&~127; assert size<=MAX,hex(size)
    P='/usr/local/ps3dev/spu/bin/spu-'; T=R+'work/'
    c='cd %s && %sgcc -I%ssrc_fix -nostdlib -DSIZE=%d -Wl,-Ttext=0x19d10,--defsym,g2ce8=0x6ce8,--defsym,g2f78=0x6f78,--defsym,g4428=0x8428,--defsym,lstat=0x27004,--defsym,lrigid=0x27008 -o stub.elf %ssrc_fix/stub.S && %sobjcopy -O binary -j .text stub.elf stub.bin && %snm stub.elf'%(W(T),P,W(R),size,W(R),P,P)
    r=subprocess.run(['wsl','-e','sh','-c',c],stdin=subprocess.DEVNULL,capture_output=True,text=True,env=dict(os.environ,MSYS_NO_PATHCONV='1')); assert not r.returncode,r.stderr; S={l.split()[2]:int(l.split()[0],16) for l in r.stdout.splitlines() if len(l.split())==3}
    s=bytearray(open(T+'stub.bin','rb').read()); assert len(s)==112,len(s); struct.pack_into('>I',s,0,0x48000000|blob-0x2070-0xbddf90); assert not any(d[0x15d10:0x15d80]); d[0x15d10:0x15d80]=s
    p=lambda a,v: struct.pack_into('>I',d,a,v); brsl=lambda a,t: 0x33000000|((t-(a+0x4000))>>2&0xffff)<<7
    assert g(d,0x2f74)==0x33000000|((0x2ce8-0x2f74)>>2&0xffff)<<7 and g(d,0x3ab8)==0x42000003|0x7af8<<7 and g(d,0x51d8)==0x33000000|((0x4428-0x51d8)>>2&0xffff)<<7 and g(d,0xfb58)==0x42000003|0x13b98<<7
    p(0x2f74,brsl(0x2f74,S['s1'])); p(0x3ab8,0x42000003|S['s2']<<7); p(0x51d8,brsl(0x51d8,S['s3'])); p(0xfb58,0x42000003|(S['s2']+1)<<7)
    img=open(R+'bench/b/final/job.img','rb').read(); assert bytes(d)==img,'the tested image of the job differs'      # exactly the words the tests ran with
    return old,d,[(0xbc8280+a,g(old,a),g(d,a)) for a in range(0,len(d),4) if d[a:a+4]!=old[a:a+4]]
def make(kind,at,work,out):
    P=R+'part/%s/'%out; os.makedirs(P,exist_ok=True); b=open(BIN,'rb').read(); b+=bytes(-len(b)&15); assert b[16:32]==struct.pack('>4I',0x2c9e900,0,0,0); open(P+'prog.bin','wb').write(b)
    open(P+'cut.S','w',encoding='utf8',newline='\n').write(open(R+'src_fix/cut.S',encoding='utf8').read().replace('.incbin PROG','.incbin "%sprog.bin"'%P)); old,d,L=words(); S=REL+'part/%s/cut.S'%out
    stub=[['%x'%(0xbc8280+a),'%08x'%g(old,a),'%08x'%g(d,a)] for a in range(0x15d10,0x15d80,4)]; stub[0][2]='b cut_ref'; ways=[['%x'%a,'%08x'%o,'%08x'%n] for a,o,n in L if not 0xbddf90<=a<0xbde000]; assert len(ways)==4 and len(stub)==28; pool=['40f8cc','7fc8292e','bl cut_pool']
    if kind=='live':
        J={'note':'shortened index lists for things that stand still (shadow maps), version of attack_shadow. Commands: words 2; wait 100; words 1; w32 2c9e980 1; wait 3000   (words 2 = installed but without effect; it must come first: the command writes page after page, the branches about 0.1 ms before the code they lead to). Then only the switch: w32 %x 1 / 0. After 24 pictures the memory is free, after 1 to 2 seconds more all lists are made. Counters: r32 %x 20 (32 words; word 2 = 3: ready, 9: given up; 8 lists made; 9, 10 triangles before / after; 13, 17, 21 short lists used in the last job of the far, near, lamp maps; 24 = 0, not 0: the game needs or needed nearly the whole command pool, comes back by itself after 900 calm pictures; 25 pictures; 27 room taken in this picture in units of 16 bytes, at most 12288; 28 largest use of a command pool so far). Way back: w32 2c9e980 0; wait 300; words 2; wait 100; words 0   (the waits are needed: the chip may still read lists of the last pictures)'%(work+128,work),
           'at':'%x'%at,'work':'%x'%work,'parts':{'cut':{'files':[S],'defs':{'HEAD':'work+0','SWITCH':'work+128'},'zero':144,'places':[pool]+stub},'ways':{'files':[REL+'part/words.S'],'places':ways}},'variants':{'0':[],'1':['cut','ways'],'2':['cut']}}
    else: J={'note':'shortened index lists for things that stand still (shadow maps), version of attack_shadow, form for the patch: one part, may lie anywhere behind bddf90','at':'%x'%at,'work':'%x'%work,'final':True,'parts':{'cut':{'files':[S],'defs':{'HEAD':'work+0','SWITCH':'work+0'},'zero':128,'final':{'SWITCH':1},'places':[pool]+stub+ways}},'variants':{'0':[],'1':['cut']}}
    json.dump(J,open(P+'part.json','w',newline='\n'),indent=1); print(P+'part.json',len(stub)+len(ways)+1,'places, program',len(b),'bytes')
if __name__=='__main__':
    A=sys.argv[1:]; o=dict(x.split('=') for x in A if '=' in x); make(A[0],int(o.get('at','da0000' if A[0]=='live' else 'd90000'),16),int(o.get('work','2c9e900'),16),o.get('out',A[0]))
