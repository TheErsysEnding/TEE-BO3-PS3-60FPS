"""tall1.py elf parts.json name: takes the job r_draw_depth and the shadow program out of a finished build and writes them into m/ (name.img, name.bin); says what differs from the author's own image and program"""
import sys,struct,json,hashlib
R='@BO3@/'; H=R+'build/wf2/attack_world/m/'
class E:
    """only the loaded pieces of the file, read when they are asked for"""
    def __init__(s,f):
        s.f=open(f,'rb'); h=s.f.read(64); o=struct.unpack_from('>Q',h,32)[0]; n=struct.unpack_from('>H',h,56)[0]; s.f.seek(o); b=s.f.read(56*n); s.p=[struct.unpack_from('>IIQQQQQQ',b,56*i) for i in range(n)]
    def rd(s,a,n):
        for t,fl,o,v,pa,fs,ms,al in s.p:
            if t==1 and v<=a and a+n<=v+fs: s.f.seek(o+a-v); return s.f.read(n)
        raise KeyError(hex(a))
    def u(s,a): return struct.unpack('>I',s.rd(a,4))[0]
def part(e,js):
    """-> address of the program, size, work memory, image"""
    d=json.load(open(js)); q=d['parts']['schatten_cut']; at=int(q['sym']['cut_prog'],16); n=int(q['at'],16)+q['size']-at; im=open(R+'build/spe/r_draw_depth.bin','rb').read(); return at,n,int(q['work'],16),e.rd(0xbc8280,len(im)),im
if __name__=='__main__':
    e=E(sys.argv[1]); at,n,wk,img,orig=part(e,sys.argv[2]); prog=e.rd(at,n); print('program at %x, %d bytes, work %x'%(at,n,wk)); s=bytearray(open(R+'build/wf2/shadow/mesh/part/final/prog.bin','rb').read()); h=struct.unpack_from('>4I',prog,16); print('header word in the program',[hex(x) for x in h]); s[16:32]=prog[16:32]
    print('program = the author\'s final one except the header word:',bytes(s)==prog[:len(s)],'rest',set(prog[len(s):])); w=e.u(0xbddf90); print('way to the program: word at bddf90 %08x -> %x'%(w,(w+0xb8be0000)&0xffffffff))
    D=[(0xbc8280+a,struct.unpack_from('>I',orig,a)[0],struct.unpack_from('>I',img,a)[0]) for a in range(0,len(img),4) if img[a:a+4]!=orig[a:a+4]]; mine=open(H+'std.img','rb').read(); X=[x for x in D if struct.unpack_from('>I',mine,x[0]-0xbc8280)[0]!=x[2]]; Y=[0xbc8280+a for a in range(0,len(img),4) if mine[a:a+4]!=orig[a:a+4] and img[a:a+4]==orig[a:a+4]]
    print(len(D),'changed words in the job; not from the shadow part:',[('%x %08x>%08x'%x) for x in X][:40],'missing:',[hex(y) for y in Y])
    open(H+sys.argv[3]+'.img','wb').write(img); open(H+sys.argv[3]+'.bin','wb').write(prog)
