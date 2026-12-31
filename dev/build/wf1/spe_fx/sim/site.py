"""site.py snap job [depth]: transfers by kind, leaf function place and callers: number, bytes, distinct lines, address range"""
import sys, struct, collections, bisect
D='@BO3@/build/wf1/spe_fx/sim/out/'; sn, job = sys.argv[1:3]; dep=int(sys.argv[3]) if len(sys.argv)>3 else 2; L=open(D+'log_%s_%s.bin'%(sn,job),'rb').read(); K='get put aget aput start'.split(); C={}
for i in range(0,len(L),64):
    q=struct.unpack_from('<16I',L,i)
    if q[0]==4: continue
    k=(K[q[0]],q[3])+tuple(x-4 for x in q[6:6+dep]); c=C.setdefault(k,[0,0,set(),1<<32,0,collections.Counter()]); c[0]+=1; c[1]+=q[1]; c[2]|={a for a in range(q[2]>>7,(q[2]+max(q[1],1)-1>>7)+1)}; c[3]=min(c[3],q[2]); c[4]=max(c[4],q[2]+q[1]); c[5][q[1]]+=1
for k,c in sorted(C.items(),key=lambda x:-x[1][0])[:int(sys.argv[4]) if len(sys.argv)>4 else 80]: print('%-4s %5x <- %-22s x%-5d %7d bytes %5d lines  %08x..%08x  sizes %s'%(k[0],k[1],' '.join('%x'%x for x in k[2:]),c[0],c[1],len(c[2]),c[3],c[4],' '.join('%d:%d'%v for v in c[5].most_common(4))))
