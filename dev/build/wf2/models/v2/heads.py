"""heads.py: command headers in the output of list 29 (run/old29.bin, snapshot r20): how the flushes are cut, how many headers per draw"""
import struct, collections, sys
b=open('run/old29.bin','rb').read(); o=0; L=[]
while o<len(b):
    ea,n=struct.unpack_from('>II',b,o); L.append((ea,b[o+8:o+8+n])); o+=8+n
print(len(L),'records', collections.Counter(len(d) for a,d in L).most_common(12))
big=[(a,d) for a,d in L if len(d)>=1024]; print(len(big),'big ones'); 
H=collections.Counter(); W=collections.Counter(); nd=0; tail=collections.Counter(); headc=collections.Counter()
for a,d in big:
    w=struct.unpack('>%dI'%(len(d)//4),d); i=0; hs=[]
    while i<len(w):
        x=w[i]
        if x==0: H['zero']+=1; i+=1; continue
        if x&3==2: H['call']+=1; hs.append('call'); i+=1; continue
        if x&0xe0000000==0x20000000 : H['jump']+=1; hs.append('jump'); i+=1; continue
        n=x>>18&0x7ff; m=x&0x1ffc; k='%04x x %d%s'%(m,n,' ni' if x>>30&1 else ''); H[k if m!=0x1824 else '1824']+=1; W[m]+=n+1; hs.append(k); i+=1+n
        if m==0x1824: nd+=1
    if i!=len(w): print('cut inside a command',hex(a),i,len(w))
    headc[' | '.join(hs[:3])]+=1; tail[' | '.join(hs[-3:])]+=1
print(nd,'draws, headers per draw %.1f'%(sum(v for k,v in H.items() if k!='zero')/nd))
for k,v in H.most_common(60): print(v,k)
print('starts:'); [print(v,k) for k,v in headc.most_common(12)]; print('ends:'); [print(v,k) for k,v in tail.most_common(12)]
