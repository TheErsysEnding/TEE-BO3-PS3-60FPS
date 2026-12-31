"""chkm.py snapshot shift sprite-outputs..: the marks that the changed job fx_draw gives to the surfaces against the corners that the game's own job sprite_geo builds for the same picture
corner: 40 bytes, +20 texture coordinates of both pictures (4 half floats), +36 weight of the second picture, +38 fade distance of the soft edge.
'one picture' must mean: weight 0 in all corners; 'no soft edge': fade 0 in all corners."""
import sys,struct,subprocess,collections; A=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/fpload']; from snapmem import Snap
sn,shift=A[0],int(A[1],16); S=Snap(sn); FE=S.u32(0xe0be58)
def out(n):
    b=subprocess.run(['wsl','-e','cat','/tmp/fxjob/%s.out'%n],stdin=subprocess.DEVNULL,capture_output=True).stdout; o=0; P=[]
    while o<len(b): a,l=struct.unpack_from('>2I',b,o); P.append((a,b[o+8:o+8+l])); o+=8+l
    return P
MEM={}; V=[]
for n in A[2:]:
    for a,d in out(n):
        if a>=0xc0000000:
            for i in range(0,len(d),2): MEM[a+i]=d[i:i+2]
            if len(d)==160: V.append(a)
VB=min(V); T={}
for a,d in out('new_'+sn):
    if FE+0x40000<=a<FE+0x44000 and len(d)==16: T[(a-FE-0x40000)//16]=struct.unpack('>IIHHI',d)
# vertex base: real surfaces of the snapshot use 16 bit numbers of corners from the start of the buffer of this picture
I={}
for k,(t,ia,ao,ac,m) in T.items(): I[k]=[struct.unpack('>H',MEM[ia-shift+2*j])[0] if ia-shift+2*j in MEM else None for j in range(3*t)]
ok=[i for v in I.values() for i in v if i is not None]; base=None
for b in range(VB-40*max(ok),VB+1,40):
    if all((b+40*i+36) in MEM for i in set(ok)) and min(ok)*40+b==VB: base=b; break
print('surfaces',len(T),'corner numbers found',len(ok),'missing',sum(i is None for v in I.values() for i in v),'corners',len(V)*4,'base of the corners','%x'%base if base else None)
C=collections.Counter(); bad=0; un=0; L=[]
for k in sorted(T):
    t,ia,ao,ac,m=T[k]; q=[i for i in I[k] if i is not None]
    if not q: un+=1; C['trail or unknown, marks %x'%m]+=1; continue
    f=[MEM[base+40*i+36][0] for i in q]; s=[MEM[base+40*i+38][0] for i in q]; uv=[b''.join(MEM[base+40*i+20+2*j] for j in range(4)) for i in q]; same=all(u[:4]==u[4:] for u in uv)
    one=(m&0x16)==0x10; hard=bool(m&0x20); b=(one and any(f)) or (hard and any(s)); bad+=b
    if b: L.append((k,hex(m),f[:8],s[:8]))
    C['mark %s, corners %s'%('one' if one else 'two','weight 0' if not any(f) else 'same pictures' if same else 'weight > 0')]+=1; C['mark %s, corners %s'%('hard' if hard else 'soft','fade 0' if not any(s) else 'fade > 0' if all(s) else 'mixed')]+=1
print('surfaces with a mark that is wrong:',bad,L[:5],'| without corners from the sprite job:',un)
for k,v in sorted(C.items()): print('   ',v,k)
