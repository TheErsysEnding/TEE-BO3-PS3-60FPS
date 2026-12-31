"""hit.py snap job: hit rates of a line cache and of a cache for element definitions, per job"""
import sys, struct, collections
D='@BO3@/build/wf1/spe_fx/sim/out/'; sn, job = sys.argv[1:3]; L=open(D+'log_%s_%s.bin'%(sn,job),'rb').read()
J=[]; 
for i in range(0,len(L),64):
    q=struct.unpack_from('<16I',L,i)
    if q[0]==4: J.append([]); continue
    J[-1].append(q)
def lru(seq,n):
    c=collections.OrderedDict(); h=0
    for x in seq:
        if x in c: h+=1; c.move_to_end(x)
        else:
            c[x]=1
            if len(c)>n: c.popitem(last=False)
    return h
def dm(seq,sets,ways):
    c=[[] for _ in range(sets)]; h=0
    for x in seq:
        s=c[x%sets]
        if x in s: h+=1; s.remove(x)
        s.append(x)
        if len(s)>ways: s.pop(0)
    return h
defs=[[q[2] for q in j if q[0]==0 and q[3]==0x199c8 and q[6]-4==0x6be0] for j in J]
print('definitions', sum(map(len,defs)), {n: sum(lru(x,n) for x in defs) for n in (1,2,3,4,5,6,8,12)})
G={'planes':(0x14298,),'cells':(0x1416c,0x14184),'world':(0x14144,),'defflag':(0x1162c,),'def':(0x6c4c,),'vel':(0xf560,0xf588),'vis':(0xc424,0xc4a8)}
def lines(q): return range(q[2]>>7,(q[2]+max(q[1],1)-1>>7)+1)
for n,s in G.items():
    S=[[l for q in j if q[0]==0 and q[6]-4 in s for l in lines(q)] for j in J]; print(n, sum(map(len,S)), 'distinct per job', [len(set(x)) for x in S], 'lru', {k: sum(lru(x,k) for x in S) for k in (4,8,16,32,64)}, 'direct', {k: sum(dm(x,k,1) for x in S) for k in (16,32,64)})
allp=sum(G.values(),()); S=[[l for q in j if q[0]==0 and q[6]-4 in allp for l in lines(q)] for j in J]; print('all', sum(map(len,S)), 'distinct', [len(set(x)) for x in S], 'lru', {k: sum(lru(x,k) for x in S) for k in (8,16,24,32,48,64,96)}, 'direct', {k: sum(dm(x,k,1) for x in S) for k in (16,32,64)}, '2way', {k: sum(dm(x,k//2,2) for x in S) for k in (16,32,64)}, '4way', {k: sum(dm(x,k//4,4) for x in S) for k in (16,32,64)})
