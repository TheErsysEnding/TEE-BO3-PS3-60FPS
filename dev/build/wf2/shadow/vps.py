"""vertex programs used in steps 8 and 9 (list address -> draws, indices), text of each one, read from the snapshot"""
import sys, collections, struct, mmap, json; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from cmddraw import *; import vpdis
S='@BO3@/logs/snap/'; J=json.load(open(S+'r20/snap.json'))['regions']; f=open(S+'r20/mem.bin','rb'); mm=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
def rd(a,n):
    for r in J:
        b=int(r[0],16)
        if b<=a and a+n<=b+r[1]: return mm[r[3]+a-b:r[3]+a-b+n]
    raise KeyError(hex(a))
def lst(a):
    O=[]
    while 1:
        w=struct.unpack('>I',rd(a,4))[0]
        if w==0x20000: return O
        c=w>>18&0x7ff; me=w&0xfffc
        if not c: a+=4; continue
        O.append((me|(0x10000 if w&0x40000000 else 0),struct.unpack('>%dI'%c,rd(a+4,4*c)))); a+=4+4*c
m=Mem(A[0])
for st in (8,9):
    C=collections.Counter(); D=collections.Counter(); cur=0; F={}
    for d in draws(m,st):
        if d['ext']: cur=d['ext'][-1]
        C[cur]+=d['n']; D[cur]+=1; F.setdefault(cur,collections.Counter())[(d['G'].get(0x8e4),d['G'].get(0x1ff0),d['G'].get(0x1ff4))]+=1
    print('Schritt',st)
    for k,n in C.most_common():
        L=lst(k); code=[]; con=[]
        for me,V in L:
            x=me&0xffff
            if x==0x1efc: con.append((V[0],['%08x'%v for v in V[1:]]))
            for i in range(len(V)):
                y=x if me>>16 else x+4*i
                if 0xb80<=y<0xc00: code.append(V[i])
        P=[tuple(code[i:i+4]) for i in range(0,len(code),4)]
        print('== %x: %d Aufrufe, %d Indizes, %d Befehle, fp/in/out %s'%(k,D[k],n,len(P),[(hex(a or 0),hex(b or 0),hex(c or 0),q) for (a,b,c),q in F[k].items()][:4]))
        print('   andere Kommandos:',[(hex(me),['%x'%v for v in V][:4]) for me,V in L if not 0xb80<=(me&0xffff)<0xc00 and me&0xffff!=0x1efc]); 
        if con: print('   Konstanten',con[:6])
        if len(P)<60 or n>5000:
            for i,w in enumerate(P[:140 if len(A)>1 else 60]): t,en=vpdis.dec(w); print('     %3d %s%s'%(i,t,'   ENDE' if en else ''))
