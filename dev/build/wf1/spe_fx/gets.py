"""gets.py snap job [prog]: transfers of the logged job(s) by call place: number, sizes, address range (kinds of memory), different lines"""
import sys, struct, collections
D='@BO3@/build/wf1/spe_fx/sim/out/'; L=open(D+'log_%s_%s.bin'%(sys.argv[1],sys.argv[2]),'rb').read(); LIB={'portalled':(0x18990,0x1aa90),'remaining':(0x18258,0x1a358),'fx_update':(0x16b10,0x18c10)}[next(k for k in ('portalled','remaining','fx_update') if k in sys.argv[2])]; T={}
nm={0:'get',1:'put',2:'getllar',3:'putllc'}
for i in range(0,len(L),64):
    q=struct.unpack_from('<16I',L,i)
    if q[0]==4: continue
    k=[x-4 for x in q[6:14] if x]; c=[x for x in k if not LIB[0]<=x<LIB[1] and x<0x38b80][:2]
    T.setdefault((nm.get(q[0],q[0]),tuple('%x'%x for x in c)),[]).append((q[2],q[1]))
def kind(a): return '%x'%(a>>12)
for (n,c),l in sorted(T.items(),key=lambda x:-len(x[1]))[:int(sys.argv[-1]) if sys.argv[-1].isdigit() else 60]:
    ln={a>>7 for a,_ in l}; print('%-8s %-14s x%-5d bytes %s  %x..%x  lines %d'%(n,'<'.join(c),len(l),dict(collections.Counter(z for _,z in l).most_common(4)),min(a for a,_ in l),max(a for a,_ in l),len(ln)))
