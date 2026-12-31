"""feat.py old new: chains of the triangles in the lists of the shadow maps. For every map: draws, triangles, transforms (queue of 22), and L = corners that the triangle before does not have (3 = no chain, 1 = strip)
for the lists as they are, with corners of the same position merged (w), and in better orders: g = greedy for the cache (Forsyth, mem/vcache.py), s = simple chain: next triangle = the one that shares most corners with the last one"""
import sys, collections; NM_=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/shadow/world','@BO3@/build/wf2/mem']; from cmpcut import *; from vcache import fifo, greedy, tipsify
P='@BO3@/build/wf2/shadow/world/run/out/'
@nb.njit(cache=True)
def links(I):
    """sum over the triangles of the corners that the triangle before does not have"""
    s=0
    for t in range(0,len(I),3):
        for j in range(3):
            v=I[t+j]; s+= not (t and (v==I[t-3] or v==I[t-2] or v==I[t-1]))
    return s
@nb.njit(cache=True)
def chain(I,nv):
    """order: the next triangle is a neighbour of the last one (2 common corners, else 1, else among the triangles of the last 8 corners, else the first one that is left)"""
    nt=len(I)//3; cnt=np.zeros(nv+1,np.int64)
    for v in I: cnt[v+1]+=1
    off=np.cumsum(cnt); adj=np.zeros(len(I),np.int64); pos=off[:-1].copy()
    for t in range(nt):
        for j in range(3): v=I[3*t+j]; adj[pos[v]]=t; pos[v]+=1
    em=np.zeros(nt,np.bool_); O=np.zeros(nt,np.int64); live=(off[1:]-off[:-1]).copy(); q=np.full(24,-1,np.int64); nq=0; scan=0; last=-1
    for no in range(nt):
        bt=-1; bs=-1
        if last>=0:
            for j in range(3):
                v=I[3*last+j]
                for b in range(off[v],off[v+1]):
                    t=adj[b]
                    if em[t]: continue
                    c=0; fr=0
                    for k in range(3):
                        u=I[3*t+k]; c+= u==I[3*last] or u==I[3*last+1] or u==I[3*last+2]; fr+=live[u]
                    s=1000*c-fr
                    if s>bs or bt<0: bs=s; bt=t
            if bt<0:
                for j in range(min(nq,24)):
                    v=q[(nq-1-j)%24]
                    for b in range(off[v],off[v+1]):
                        if not em[adj[b]]: bt=adj[b]; break
                    if bt>=0: break
        if bt<0:
            while em[scan]: scan+=1
            bt=scan
        em[bt]=True; O[no]=bt; last=bt
        for j in range(3):
            v=I[3*bt+j]; live[v]-=1; h=False
            for k in range(min(nq,24)): h|= q[k]==v
            if not h: q[nq%24]=v; nq+=1
    return O
def pos(d,m):
    u=np.unique(d[3]); return u,np.frombuffer(m.rd(0x30000000+(d[4]&0x7fffffff)+8*(int(u.min())+d[8]),8*int(u.max()-u.min()+1)),'>u8')[u-u.min()]
if __name__=='__main__':
    for t0,ts in (('step 8',(23,24)),('step 9',(25,26,27,28))):
        for nm,ro in ((NM_[0],0),(NM_[1],109)):
            S=collections.Counter()
            for t in ts:
                m,D,nw,end=run(P+'%s_%d_%d.bin'%(nm,t,ro),t)
                for d in D:
                    I=d[3]; S['draws']+=1
                    if I is None or len(I)%3: S['other']+=1; continue
                    n=len(I)//3; S['tri']+=n; u,p=pos(d,m); c=np.searchsorted(u,I); _,first,inv=np.unique(p,return_index=True,return_inverse=True); w=first[inv][c]        # w: number of the first corner with the same position
                    for k,x in (('',c),('w',w)):
                        S['T'+k]+=fifo(x,22); S['L'+k]+=links(x); x3=x.reshape(-1,3); S['Tg'+k]+=fifo(x3[o:=greedy(x,len(u),20)].reshape(-1),22); S['Lg'+k]+=links(x3[o].reshape(-1)); S['Ts'+k]+=fifo(x3[o:=chain(x,len(u))].reshape(-1),22); S['Ls'+k]+=links(x3[o].reshape(-1))
            q=S['tri']; print('%s %-9s draws %4d (other %d) tri %6d'%(t0,nm,S['draws'],S['other'],q)); 
            for k in ('','w'): print('     %-7s as it is: transforms %6d L %6d (%.2f per triangle) | greedy: %6d L %6d (%.2f) | chain: %6d L %6d (%.2f)'%('merged' if k else 'corners',S['T'+k],S['L'+k],S['L'+k]/q,S['Tg'+k],S['Lg'+k],S['Lg'+k]/q,S['Ts'+k],S['Ls'+k],S['Ls'+k]/q))
