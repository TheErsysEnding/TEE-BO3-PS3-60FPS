"""glosslive.py on | off | test SNAP : ONLY A MEASUREMENT (nothing of it stays): what do programs cost that know their material?
742 of 1611 materials with a gloss picture have the built-in white one ($white_gloss, others $gray, $black_gloss): the program reads it in every pixel only to calculate  glossRange.x + 1 * (glossRange.y - glossRange.x) = glossRange.y .
'on' writes glossRange.x := glossRange.y := that very number into the materials of the RUNNING game (same picture, at most the last bit of a 32 bit number differs); so the shortener of version 19, when it is told to take every program (code dc8404 5), folds
the picture read and about 11 instructions behind it away.  'off' puts the old numbers back (x/gloss_old.pkl).  About 740 numbers of 8 bytes."""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys,struct,pickle,collections; A=sys.argv[1:]; sys.argv=['x']; H='@BO3@/build/wf2/fx/flat/'; sys.stdout.reconfigure(encoding='utf8',errors='replace',line_buffering=True)
POOL,N=0x137da40,5120; IMG=0x1659fc0; GLOSS,RANGE=0x6d0a6c98,0xda230abb; VAL={'$white_gloss':1.,'$white':1.,'$gray':128/255.,'$black_gloss':0.,'$black':0.}
W=lambda b,o=0,n=1: struct.unpack_from('>%dI'%n,b,o)
def merge(R,most):
    """few big blocks instead of many small ones: the smallest gaps are read too"""
    R=sorted(set(R)); G=[]
    for a,n in R:
        if G and a<=G[-1][1]+64: G[-1][1]=max(G[-1][1],a+n)
        else: G.append([a,a+n])
    while len(G)>most:
        i=min(range(len(G)-1),key=lambda k:G[k+1][0]-G[k][1]); G[i][1]=G[i+1][1]; del G[i+1]
    return [(a&~3,(e-(a&~3)+3)&~3) for a,e in G]
class View:
    def __init__(s,read,R,most=40): s.G=merge(R,most); s.D=read(s.G); print('read %d blocks, %d KB'%(len(s.G),sum(n for _,n in s.G)>>10))
    def __call__(s,a,n):
        for (b,l),d in zip(s.G,s.D):
            if b<=a and a+n<=b+l: return d[a-b:a-b+n]
        raise KeyError('%x'%a)
def places(read):
    """[(address of glossRange of a material, old 8 bytes, new 8 bytes)]"""
    b=read([(POOL,N*0x28)])[0]; M=[]
    for i in range(N):
        w=W(b,i*0x28,10); nc=w[5]>>4&63; nt=w[5]&15
        if all(0x30000000<=x<0x3a000000 for x in (w[0],w[7],w[8])) and 0x13bc0a0<=w[6]<0x13d1860 and nc and nt: M.append((POOL+i*0x28,w[7],w[8],nc,nt))
    print(len(M),'materials with pictures and numbers'); v=View(read,[(t,24*k) for _,t,c,n,k in M]+[(c,32*n) for _,t,c,n,k in M]); I=collections.Counter(); L=[]
    for m,t,c,n,nt in M:
        for k in range(nt):
            e=W(v(t+24*k,24),0,4)
            if e[0]==GLOSS: L.append((m,c,n,e[3])); I[e[3]]+=1
    q=[a for a,_ in I.most_common(12)]; im=dict(zip(q,read([(a,56) for a in q]))); s=[W(im[a])[0] for a in q]; nm=[x.split(b'\0')[0].decode('latin1') for x in read([(a&~3,64) for a in s])]; nm=[(x[a&3:] if a&3 else x) for a,x in zip(s,nm)]; NM=dict(zip(q,nm)); print('gloss pictures used most:',[(NM[a],I[a]) for a in q]); O=[]
    for m,c,n,g in L:
        if NM.get(g) not in VAL: continue
        for k in range(n):
            b=v(c+32*k,32)
            if W(b)[0]==RANGE:
                x,y=struct.unpack_from('>2f',b,16); z=x+VAL[NM[g]]*(y-x); z=struct.unpack('>f',struct.pack('>f',z))[0]
                if x!=y: O.append((c+32*k+16,b[16:24],struct.pack('>2f',z,z)))
    O=sorted(set(O)); print(len(O),'numbers glossRange to change'); return O
if __name__=='__main__':
    c=A[0]
    if c=='test':
        sys.path[:0]=['@BO3@/build/wf2/fpload']; from snapmem import Snap; S=Snap(A[1]); O=places(lambda Q:[S.rd(a,n) for a,n in Q]); print([('%x'%a,struct.unpack('>2f',o),struct.unpack('>2f',n)) for a,o,n in O[:4]])
    else:
        assert c in ('on','off'); sys.path[:0]=['@BO3@/src']; from ps3 import ftp,get,T as TT; import ldfile; from remote import send; f=ftp()
        def read(Q):
            o=[]
            for i in range(0,len(Q),40):
                P=Q[i:i+40]; tot=sum(n for _,n in P); a=send(f,'snap '+' '.join('%x %x'%r for r in P),90,1.5,tot/4e6); assert 'snap ok' in a,a[-300:]; d=get(f,TT+'tee_dump.bin'); j=64
                for x,n in P: assert struct.unpack_from('>II',d,j)==(x,n),'another order'; o.append(d[j+8:j+8+n]); j+=8+n
            return o
        try:
            if c=='on': O=places(read); assert 300<len(O)<2000,len(O); pickle.dump(O,open(H+'gloss_old.pkl','wb')); print(ldfile.load(f,[(a,n) for a,o,n in O]).strip()[-90:])
            else: O=pickle.load(open(H+'gloss_old.pkl','rb')); print(ldfile.load(f,[(a,o) for a,o,n in O]).strip()[-90:])
            print(c,len(O),'materials')
        finally: f.quit()
