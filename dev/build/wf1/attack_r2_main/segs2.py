"""what does the moved work read outside of the stack, by region; what does the window write"""
import pickle, collections
SEG,sp=pickle.load(open('@BO3@/build/wf1/r2_waitdraw/sim/out/seg_fire_41e8c0.pkl','rb'))
def merge(L,gap=0):
    L=sorted(L); o=[]
    for a,b in L:
        if o and a<=o[-1][1]+gap: o[-1][1]=max(o[-1][1],b)
        else: o.append([a,b])
    return o
def sub(L,M):
    "L minus M"
    o=[]; M=merge(M); 
    for a,b in merge(L):
        for x,y in M:
            if y<=a or x>=b: continue
            if x>a: o.append([a,x])
            a=max(a,y)
            if a>=b: break
        if a<b: o.append([a,b])
    return o
wr0=[x for p,n,r,w in SEG if p==0 for x in w]; rd0=[x for p,n,r,w in SEG if p==0 for x in r]
rd1=[x for p,n,r,w in SEG if p>0 for x in r]; wr1=[x for p,n,r,w in SEG if p>0 for x in w]
own=lambda a: 0xd0000000<=a<0xd1000000 or 0x41000000<=a<0x41140000 or 0x38f38000<=a<0x38f80000 or 0xe46400<=a<0xe46a00 or a<0xdd0000
# reads that the moved work did not write itself before (rough: minus all its writes)
ext=[x for x in sub(rd1,[]) if not own(x[0])]
print('moved work reads (regions, gap 4096):')
for a,b in merge(ext,4096):
    inn=[x for x in ext if a<=x[0]<b]; n=sum(y-x for x,y in inn); wn=[x for x in merge(wr1) if a<=x[0]<b]
    if a>=0xdd0000: print('  %8x..%8x read %7d bytes in %5d pieces; written by the moved work %7d'%(a,b,n,len(inn),sum(y-x for x,y in wn)))
print('window writes (regions):')
for a,b in merge([x for x in wr0 if not own(x[0])],256): print('  %8x..%8x'%(a,b), end='')
print()
