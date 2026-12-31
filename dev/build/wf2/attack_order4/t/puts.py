import sys,re,collections; sys.path.insert(0,'@BO3@/build/wf2/attack_order4'); from h4 import *
name,st=sys.argv[1],int(sys.argv[2]); sc=Scene(name); m=sc.m; r19=sc.cmd(st)[3]; print('fd %x pool %x used %x pic %d cmd'%(sc.fd,sc.pool,sc.used,sc.pic),[hex(x) for x in sc.cmd(st)],'list',['%x'%m.u(r19+4*i) for i in range(12)])
q=Script(); q.seed(1,0); q.img('lit0',points=PT); q.A(0); q.L(0,bytes(0x40000)); sc.lit(q,'lit0',st); q.run(0); q.D(r19,48); q.D(sc.fd+0xda260,16); q.log(); O,t,rc=go(q,sc.regs,'puts',dict(LOG=0)); print('list after',['%x'%x for x in struct.unpack('>12I',O[0])]); P=[]
for l in t.split('\n'):
    x=re.match(r'\d+ dma (\w+) ls (\w+) ea (\w+) n (\w+) tag (\d+) \((\w+)\)',l)
    if x:
        c,ls,ea,n,tag,pc=[int(v,16) for v in x.groups()]
        if (c&0xf8)==0x20 or c in (0xb4,0xb0): P.append((c,ea,n,tag,pc))
print(len(P),'writes'); last=None
for c,ea,n,tag,pc in P:
    if last and last[1]==ea and last[2]==c: last[1]=ea+n; last[3]+=1; continue
    if last: print('  %02x %x..%x (%d)'%(last[2],last[0],last[1],last[3]))
    last=[ea,ea+n,c,1]
print('  %02x %x..%x (%d)'%(last[2],last[0],last[1],last[3]))
