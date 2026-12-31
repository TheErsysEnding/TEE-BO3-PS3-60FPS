"""rigid.py snap: rigid instances in the lists of the lit step (2) and of the weapon (13): how many belong to a figure that also has surfaces with bones (same number in the high half of word 4)?"""
import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); import snap
for name in sys.argv[1:]:
    m=snap.S(name); cur=m.u(0xe0be58); fd={0x1a8ac80:0x1997400,0x1997400:0x1a8ac80}[cur]; view=m.u(fd+0xda2cc)
    for st in (2,13):
        L=m.u(view+1904)+48*st; a=m.u(L); n=m.u(L+4); X=[]
        for i in range(n):
            l=m.u(a+8*i+4); e=fd+4*(l&0xffff); w0=m.u(e); s0=w0-(1<<32) if w0>>31 else w0; s=m.u(e+4); w=m.u(s+24); X.append((l>>24,s0,m.u(e+16)>>16,w>>16,w&0xffff,l,s))
        S={x[2] for x in X if x[1]>=0}; T=collections.defaultdict(collections.Counter)
        for x in X: k=('bones' if x[1]>=0 else 'rigid of a figure' if x[2] in S else 'rigid alone','%02x'%x[0]); T[k]['surfaces']+=1; T[k]['instances']+=-16-x[1] if x[1]<0 else 1; T[k]['corners']+=x[3]; T[k]['tri']+=x[4]
        print(name,'stage',st); [print('   ',k,dict(v)) for k,v in sorted(T.items())]
