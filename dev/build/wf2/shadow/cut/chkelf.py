"""chkelf.py build/patch/zm_tNN.elf: is my part right in a finished build? (1) the 33 places against part/final/part.json, (2) where the word at bddf90 leads to, (3) the program there against cut.bin, header address, load size against the length,
(4) every other changed word of r_draw_depth (other parts), join in or not, (5) main program side: call at 40f8cc and its code; and the base image of the job for the runner: base_<name>.bin = the job of this build without my words"""
import struct, json, sys, os
f=sys.argv[1]; H='@BO3@/build/wf2/shadow/cut/'; E=open(f,'rb').read(); pp=struct.unpack_from('>Q',E,32)[0]; S=[struct.unpack_from('>2I6Q',E,pp+56*i) for i in range(struct.unpack_from('>H',E,56)[0])]; A0=0xbc8280
def rd(a,l):
    for t,fl,o,v,pa,fs,ms,al in S:
        if t==1 and v<=a<v+fs: return E[o+a-v:o+a-v+l]
g=lambda a: struct.unpack('>I',rd(a,4))[0]; P=json.load(open(H+'part/final/part.json'))['parts']['cut']['places']; job=bytearray(rd(A0,89856)); old=open('@BO3@/build/spe/r_draw_depth.bin','rb').read(); bad=[(a,'%08x'%g(int(a,16)),n) for a,o,n in P if not n.startswith('b') and g(int(a,16))!=int(n,16)]
w=g(0xbddf90); at=0xbddf90+(w&0x3ffffff)+0x2070; size=g(0xbddfcc)>>7&0xffff; print(os.path.basename(f),'| places that differ from part/final:',bad,'| bddf90 %08x leads to %x, load size %x'%(w,at,size))
if w>>26==18:
    c=open(H+'cut.bin','rb').read(); x=bytearray(rd(at,len(c))); hd=struct.unpack_from('>4I',x,16); x[16:32]=c[16:32]; print('  program there the same as cut.bin (%d bytes): %s, header words %s, load size right: %s'%(len(c),bytes(x)==c,['%x'%q for q in hd],size==len(c)))
    if bytes(x)!=c: D=[i for i in range(0,len(c),4) if x[i:i+4]!=c[i:i+4]]; print('  first other words',[hex(i) for i in D[:6]],len(D))
    b=g(0x40f8cc); t=0x40f8cc+((b&0x3fffffc)-(0x4000000 if b&0x2000000 else 0)); print('  40f8cc %08x calls %x (%d bytes in front of the program): %s'%(b,t,at-t,rd(t,16).hex()))
mine={int(a,16) for a,o,n in P}; O=sorted(a for a in range(A0,A0+len(old),4) if job[a-A0:a-A0+4]!=old[a-A0:a-A0+4] and a not in mine); R=[]
for a in O:
    if R and a-R[-1][1]<=0x20: R[-1][1]=a
    else: R.append([a,a])
print('  other changed words in the job: %d in'%len(O),' '.join('%x..%x'%(p,q) if p!=q else '%x'%p for p,q in R)); print('  join:',{a:'%08x'%g(int(a,16)) for a in ('bc9ea4','bc9eac','bc9ed4')},'IN' if g(0xbc9ed4)==0x0823c78a else 'not in')
for a,o,n in P:
    if A0<=int(a,16)<A0+len(job): struct.pack_into('>I',job,int(a,16)-A0,int(o,16))
n=H+'base_%s.bin'%os.path.basename(f)[:-4]; open(n,'wb').write(job); print('  base image',n)
