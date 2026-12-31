"""est.py [least gain in us]: what two passes would bring for every blended draw of the steps 14..36: pass 1 = only the instructions that alpha needs (stencil mark where alpha > 0), pass 2 = whole program where marked.
Model: 0.8 cycles per instruction and pixel, 24 pixels at once, 2x2 blocks. Three columns: the chip refuses unmarked blocks of 2x2 / 4x4 / 8x8 pixels before the pixel program. Price per draw: 350 cycles + the corners a second time"""
import sys,os,collections; sys.path[:0]=['@BO3@/build/wf2/fpload']; sys.argv,A=['x'],sys.argv[1:]
import fpir
P='@BO3@/build/wf2/'; C={}
def look(h,full):
    if (h,full) in C: return C[h,full]
    for d in ('fp2','fp3','fp1'):
        f=P+'fpopt/%s/%s.fp'%(d,h)
        if os.path.exists(f): break
    else: C[h,full]=None; return None
    b=open(f,'rb').read(); L=fpir.dec(b); M=fpir.live(L,fpir.bits(0,0 if full else 1,3)); cnt=lambda M:sum(1 for i,m in zip(L,M) if m and i.op not in ('NOP','FENCT','FENCB'))
    M0=[1]*len(L); C[h,full]=(cnt(M0),cnt(M),sum(1 for i,m in zip(L,M) if m and i.op.startswith('T')),any(i.op=='KIL' for i in L)); return C[h,full]
for r in ('frame2','frame3'):
    H=None; D={}
    for l in open('a_%s_draws.txt'%r):
        q=l.split()
        if H is None: H={k:i for i,k in enumerate(q)}; continue
        D[int(q[H['step']]),int(q[H['draw']])]=q
    T=collections.defaultdict(lambda:[0.]*8); rows=[]; miss=0
    for l in open('a_%s.log'%r):
        if not l.startswith('AL '): continue
        q=l.split(); st,d,ben,n1,n2,n3,t2,a2,t4,a4,t8,a8=map(int,q[1:13]); ct=int(q[14],16); dq=int(q[18]); qd=int(q[20]); x=D.get((st,d)) or D.get((st,d-1))
        if not ben: continue
        g=look(x[H['fp']],ct>>6&1)
        if not g: miss+=1; continue
        full,sl,tx,kil=g; now=int(x[H['quads' if 0 else 'shadedq']])*4*max(.8*full,1)/24; vis=t2*4; p1=int(x[H['shadedq']])*4*max(.8*sl,1)/24; over=350+int(x[H['vp24']])*max(int(x[H['vpinst']])/max(int(x[H['vp24']]),1),4)/8
        c=[now]
        for t,a,s in ((t2,a2,4),(t4,a4,16),(t8,a8,64)):
            # pass 2 shades the marked blocks: share of the touched blocks x the shaded pixels
            two=p1+now*a/max(t,1)+over; c.append(min(now,two))
        Z=T[st]; Z[0]+=now; Z[1]+=c[1]; Z[2]+=c[2]; Z[3]+=c[3]; Z[4]+=1; Z[5]+=min(now,p1+now*(n2/max(n1+n2,1))+over); Z[6]+=c[2]<now; Z[7]+=qd*4*max(.8*full,1)/24
        rows.append((now-c[1],st,d,full,sl,tx,now,c[1],c[2],c[3],n1,n2,x[H['fp']],kil))
    print(r,'programs not found:',miss); K=lambda v:v/5e5
    for st in sorted(T): Z=T[st]; print('  step %d: blended draws %3d, pixel work %.3f ms -> two passes where it pays: 2x2 %.3f  4x4 %.3f  8x8 %.3f   (single pixels %.3f)  draws that gain with 4x4: %d; pairs of triangles that change nothing at all: %.3f ms'%(st,Z[4],K(Z[0]),K(Z[1]),K(Z[2]),K(Z[3]),K(Z[5]),Z[6],K(Z[7])))
    rows.sort(reverse=True)
    for g,st,d,full,sl,tx,now,c1,c2,c3,n1,n2,h,kil in rows[:12]: print('    step %d draw %3d program %s %3d instructions, alpha needs %2d (%d textures)%s: pixels with alpha 0 %6d, others %6d; now %.3f ms -> %.3f / %.3f / %.3f'%(st,d,h,full,sl,tx,' KIL' if kil else '',n1,n2,K(now),K(c1),K(c2),K(c3)))
