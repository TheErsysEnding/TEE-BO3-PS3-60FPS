import sys,struct,subprocess,collections; A=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/fpload']; from snapmem import Snap
sn=A[0]; S=Snap(sn); FE=S.u32(0xe0be58)
def out(n):
    b=subprocess.run(['wsl','-e','cat','/tmp/fxjob/%s.out'%n],stdin=subprocess.DEVNULL,capture_output=True).stdout; o=0; P=[]
    while o<len(b): a,l=struct.unpack_from('>2I',b,o); P.append((a,b[o+8:o+8+l])); o+=8+l
    return P
for n in A[1:]:
    P=out(n); R=[]
    for a,d in sorted(P,key=lambda x:x[0]):
        if R and R[-1][1]==a: R[-1][1]+=len(d); R[-1][2]+=1
        else: R.append([a,a+len(d),1])
    print(n,len(P),'writes; ranges:',[('%x'%a,'%x'%(b-a),c) for a,b,c in R][:40])
    print(collections.Counter(len(d) for a,d in P).most_common(8)); a,d=next((a,d) for a,d in P if a>=0xc0000000); print('%x'%a,d[:80].hex(' ',4))
T={}
for a,d in out('old_'+sn):
    if FE+0x40000<=a<FE+0x44000 and len(d)==16: T[(a-FE-0x40000)//16]=struct.unpack('>IIHH',d[:12])
print('surfaces: index addresses %x..%x'%(min(t[1] for t in T.values()),max(t[1]+6*t[0] for t in T.values())),'triangles',sum(t[0] for t in T.values()))
