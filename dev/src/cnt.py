"""Counts calls of functions in the running game:  cnt.py [fire 0/1] [seconds[,wait for the crowd]] addr ...   -> calls per picture and per second.
Every function gets a small counter in front of its first instruction (must not be a branch). Code from 0xdcfa00, counters from 0x2c98c00 (one per thread register r13, slots by hash)."""
import sys,struct,re; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from remote import send; from ps3 import *; import ldfile,hold,give,crowd
AT,CT=0xdcfa00,0x2c98c00; E=open('@BO3@/build/patch/zm_all6.elf','rb').read(0xe00000); old=lambda a:struct.unpack_from('>I',E,a-0x10000)[0]; br=lambda a,t:0x48000000|(t-a)&0x3fffffc
def stub(at,fn,ctr):
    """counts atomically, keeps every register (r0, r11, r12 on the red zone of the stack)"""
    o=old(fn); assert o>>26 not in(16,18,19),hex(o); w=[0xf961ffe8,0xf981ffe0,0xf801ffd8,0x3d800000|ctr>>16,0x618c0000|ctr&0xffff,0x7d606028,0x396b0001,0x7d60612d,0,0xe961ffe8,0xe981ffe0,0xe801ffd8,o]
    # cr0 is changed by stwcx.: keep it in r0
    w=[0xf961ffe8,0xf981ffe0,0xf801ffd8,0x7c000026,0x3d800000|(ctr>>16),0x618c0000|(ctr&0xffff),0x7d606028,0x396b0001,0x7d60612d,0x40a2fff4,0x7c0ff120,0xe961ffe8,0xe981ffe0,0xe801ffd8,o]
    return struct.pack('>%dI'%(len(w)+1),*w,br(at+4*len(w),fn+4))
def run(f,F,secs=5,fire=True,pre='',pause=.9):
    b=b''; J=[]
    for i,a in enumerate(F): at=AT+len(b); b+=stub(at,a,CT+4*i); J.append((a,old(a),br(a,at)))
    assert AT+len(b)<=0xdcfff0,'zu viele'; ldfile.load(f,[(CT,bytes(4*len(F))),(AT,b)]); g=give.load(f,'minigun'); on='; '.join('code %x %08x'%(a,n) for a,o,n in J); off='; '.join('code %x %08x'%(a,o) for a,o,n in J)
    body=crowd.prep(pause)+'scall %x; wait 900; %s; %s%s; wait 600; r32 %x %d; mark a; wait %d; r32 %x %d; mark b; %s; %s; where'%(g,crowd.HOME,(hold.cmd(f,0x800)+'; ') if fire else '',on,CT,len(F),secs*1000,CT,len(F),off,hold.cmd(f,0))
    a=send(f,pre+body,secs+pause+27,secs+pause+2); R=[]; 
    for blk in re.findall(r'^%08x: .*(?:\n[0-9a-f]{8}: .*)*'%CT,a,re.M): R.append([int(x,16) for l in blk.split('\n') for x in l.split(': ')[1].split()][:len(F)])
    M=[(int(x[1]),int(x[2])) for x in re.finditer(r'mark [ab] n=(\d+) t=(\d+)',a)]; n=M[1][0]-M[0][0]; t=(M[1][1]-M[0][1])/1000; return n,t,[(y-x)&0xffffffff for x,y in zip(*R)]
if __name__=='__main__':
    fire=A[0]!='0'; s=float(A[1].split(',')[0]); pause=float((A[1].split(',')+['.9'])[1]); F=[int(x,16) for x in A[2:]]; f=ftp(); n,t,c=run(f,F,s,fire,'',pause); f.quit(); print('%d Bilder in %.1f s = %.1f FPS'%(n,t,n/t))
    for a,x in zip(F,c): print('  %-7x %8.2f je Bild  %8.1f je Sekunde'%(a,x/n,x/t))
