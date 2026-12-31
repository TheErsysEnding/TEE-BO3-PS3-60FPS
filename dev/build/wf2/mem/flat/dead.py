"""dead.py rec out.bin: which words of the new lists have no use?  constants that no vertex program reads before they are written again (or before the list ends), vertex attributes (1680/1740) that the program does not read, program words that are loaded again although they are elsewhere in the 512 places.
Prints per step: words, constants written, constants never read (dead), with relative addressing taken as 'reads everything from its base on'"""
import sys, collections, struct; sys.path.insert(0,'@BO3@/build/wf2/mem')
from frame import *
rec,out=sys.argv[1:3]; m=Mem(rec); new=open(out,'rb').read(); POOL=0x384d6500
def u(a): return struct.unpack_from('>I',new,a-POOL)[0] if POOL<=a and a+4<=POOL+len(new) else m.u(a)
def b(a,n): return new[a-POOL:a-POOL+n] if POOL<=a and a+n<=POOL+len(new) else m.b(a,n)
H=starts(m)[0]; vp=[(0,0,0,0)]*512; info={}
def prog(st):
    """constants and inputs that the program at st reads"""
    C=set(); R=[]; I=set(); i=st
    while i<512:
        w=vp[i]; s0=(w[1]&0xff)<<9|w[2]>>23; s1=w[2]>>6&0x1ffff; s2=(w[2]&0x3f)<<11|w[3]>>21; ty={s0&3,s1&3,s2&3}
        if 3 in ty:
            c=w[1]>>12&0x1ff
            if w[3]&2: R.append(c)
            else: C.add(c)
        if 2 in ty: I.add(w[1]>>8&15)
        if w[3]&1: break
        i+=1
    return C,R,I,i-st+1
STEP=[8,8,9,9,9,9,11,12,14,15,16,17,18,19,20,0,31,36,0]
heads=set(); a=H; ret=None; pp=0; start=0; lst=-1; pend={}; S=collections.defaultdict(collections.Counter); key=None; ver=0; at={}; dirty=True; rel=[]; C=set(); n=0; apend={}
def end():
    for i in pend: S[key]['at the end']+=1
    pend.clear()
while True:
    n+=1; w=u(a)
    if w is None or n>6000000: break
    if w&0xe0000003==0x20000000 or w&3==1:
        t=m.base+(w&0x1ffffffc if w&3==0 else w&0xfffffffc)
        if t==a: break
        if (t-POOL)&0x3fff==0 and POOL<=t<POOL+0x400000 and (u(t+16)&3)==2 and u(t+8) in (0x1997400,0x1a8ac80): end(); lst+=1; key=STEP[lst] if lst<len(STEP) else 99; cur=t; dirty=True
        elif lst>=0 and key is not None and t==cur+0x14: end(); key=None
        a=t; continue
    if w&3==2: ret=a+4; a=m.base+(w&0x1ffffffc); continue
    if w==0x20000: a=ret; continue
    k=w>>18&0x7ff
    if not k: a+=4; S[key]['words']+=1; continue
    V=struct.unpack('>%dI'%k,b(a+4,4*k)); me=w&0xfffc; ni=w>>30&1; a+=4+4*k; S[key]['words']+=1+k; c=S[key]
    if me==0x1efc and not ni:
        c['constants']+=(k-1)//4; c['constant words']+=1+k; c['loads of %d'%((k-1)//4)]+=1
        for i in range((k-1)//4):
            j=V[0]+i
            if j in pend: c['dead']+=1; c['dead in loads of %d'%((k-1)//4)]+=1
            pend[j]=1
    elif me==0x1e9c:
        pp=V[0]
        if k>1: start=V[1]; dirty=True
    elif me==0x1ea0: start=V[0]; dirty=True
    elif 0xb80<=me<0xc00:
        c['program words']+=k
        for i in range(k//4): vp[pp+i]=V[4*i:4*i+4]
        pp+=k//4; dirty=True
    elif me==0x1808 and V[0]:
        c['draws']+=1
        if dirty:
            q=tuple(vp[start:]); C,rel,I,ln=prog(start); dirty=False; c['programs']+=1
        for i in C: pend.pop(i,None)
        if rel:
            lo=min(rel); [pend.pop(i) for i in list(pend) if i>=lo]
T=collections.Counter()
print(rec,out)
for k in S:
    c=S[k]; T+=c; print('step %-4s words %6d  draws %5d  constants %6d (%d words) dead %5d, not read until the end of the list %4d, program words %6d   '%(k,c['words'],c['draws'],c['constants'],c['constant words'],c['dead'],c['at the end'],c['program words']),{x:(c[x],c['dead in '+x]) for x in sorted(c) if x.startswith('loads of') and c['dead in '+x]})
print('all: words',T['words'],'constants',T['constants'],'dead',T['dead'],'= words',4*T['dead'],'program words',T['program words'])
