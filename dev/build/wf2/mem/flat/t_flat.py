"""t_flat.py [rec] [mode]: runs the built part (flat.bin) in the interpreter on the recorded memory of a picture and compares the command memory with the result of the same C code on the PC (pc.c)"""
import sys, os, struct, json, time; sys.path[:0]=['@BO3@/src/ppc']
import ppcrun
rec=sys.argv[1] if len(sys.argv)>1 else 'frame2'; mode=int(sys.argv[2],16) if len(sys.argv)>2 else 15; P='@BO3@/build/wf2/mem/flat/'; POOL=0x384d6500; TOP=0x184000
J=json.load(open(P+'part/%s.json'%('both' if 'both' in sys.argv else 'live'))); AT,WK=(0xd93240,0x2c9e200) if 'both' in sys.argv else (int(J['at'],16),int(J['work'],16)); code=open(P+'part/flat.bin','rb').read()
m=ppcrun.Machine('@BO3@/build/bo3zmt35s.elf'); F='@BO3@/logs/snap/%s/frame.cmd'%rec; IO=0x30000000; FO=0x48
def need(a,n):
    for p in range(a&~0xfff,a+n,0x1000):
        if not m.mapped(p): m.map(p,0x1000)
need(WK,0x1000); m.map(0x30000000,0x5000000); m.loadfile(0x30000000,F,FO,0x5000000); m.map(POOL&~0xffff,0x420000); m.loadfile(POOL,F,FO+POOL-IO,0x400000)
if not m.mapped(AT): m.map(AT&~0xfff,0x4000)
m.write(AT,code); m.write(WK,bytes(64)); m.write(WK,struct.pack('>2I',mode,0)); pb=m.r32(POOL+8); print('picture block',hex(pb),'picture',m.r32(POOL+12))
for a,v in ((0xe0be58,pb),(0x1987480,IO),(0x1b7e508,0x36c000),(pb+0xca508,POOL),(pb+0xda268,TOP),(pb+0xca60c,m.r32(POOL+12))): need(a,4); m.w32(a,v)
m.hook(0x61e7cc,ret=0x77); t=time.time(); r=m.call(AT,1,2,3,4,cost=True) if '-c' in sys.argv else m.call(AT,1,2,3,4); print(r,'%.1f s'%(time.time()-t)); print('counters',[hex(x) for x in m.r32(WK,12)])
top=m.r32(pb+0xda268); new=m.read(POOL,top); open(P+'ppc_%s.bin'%rec,'wb').write(new); old=open(P+'out_%s.bin'%rec,'rb').read(); d=[i for i in range(0,min(len(new),len(old)),4) if new[i:i+4]!=old[i:i+4] and not TOP<=i<TOP+0x8000]
print('command memory',hex(top),hex(len(old)),'equal (outside of the 32 KB of the work table)' if not d and len(new)==len(old) else 'DIFFERENT at %s'%[hex(i) for i in d[:10]])
