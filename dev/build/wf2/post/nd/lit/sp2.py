import sys; sys.path[:0]=['@BO3@/src','@BO3@/build/wf2/post/nd/lit']; from elfppc import Elf; import struct; from mkjob import make
H='@BO3@/build/wf2/post/nd/lit/'; E=Elf('@BO3@/build/bo3zmt35s.elf'); g=lambda a,n: b''.join(struct.pack('>I',E.u(a+4*i)) for i in range(n//4)); open(H+'fpo35.bin','wb').write(g(0xdc8400,0x2220)); make('p35',[H+'pat35.bin@4000',H+'fpo35.bin@20e00'])
