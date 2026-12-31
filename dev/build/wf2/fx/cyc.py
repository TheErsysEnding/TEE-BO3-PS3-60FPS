"""cyc.py: how many passes (cycles) the chip needs for a pixel program: simple model made from the measurements of bench4.py.
A pass has two calculating units one behind the other (A, B), each can do a part xyz and a part w (or xy and zw) for the SAME target register; A also is the place of texture reads, of interpolated inputs and of rcp rsq div nrm;
B also does ex2 lg2 frc flr sin; one pass reads at most two different full registers.  cost(list of dec() results) -> passes (3 registers in one instruction = 1.75)
cyc.py check = compares with all measured test programs"""
import sys; sys.path[:0]=['@BO3@/build/wf2/fpopt','@BO3@/src']
TOP={'rcp','rsq'}; FULL={'div','dsq','nrm'}; BOT={'ex2','lg2','sin','cos','frc','flr'}
def split(m1,m2): return not m1&m2 and any((m1&~a)==0 and (m2&~b)==0 for a,b in ((7,8),(8,7),(3,12),(12,3)))
def cost(L,show=None):
    t=0.; P=None; last=set()
    def new(): return dict(k=[0,0],regs=set(),a=[],b=[],tex=False,att=False,wa={},wb={},n=[])
    def close():
        nonlocal t,P,last
        if P and (P['a'] or P['b'] or P['tex'] or P['att']):
            r=len(P['regs']); c=1 if r<=2 or r==3 and P['regs']&last else 1.75 if r==3 else 2; t+=c; last=set(P['regs'])|set(P['wa'])|set(P['wb'])
            if show is not None: show.append((c,P['n'],r))
        P=new()
    P=new()
    for k,i in enumerate(L):
        if i.op in ('fenct','fencb','nop'): close(); continue
        w=0
        for j in range(4):
            if i.mask>>j&1: w|=(1<<((i.dst&1)*4+j)) if i.half else 3<<2*j
        for tr in (0,1):
            depA=any(r in P['wa'] and P['wa'][r]&c for r,c in i.regs.items()); depB=any(r in P['wb'] and P['wb'][r]&c for r,c in i.regs.items())
            rd={r for r,c in i.regs.items() if c&~P['wa'].get(r,0)}          # what the first unit has just calculated needs no register read
            nr=P['regs']|rd; ok=len(nr)<=2 or not P['n']; place=None
            key=(i.dst,i.half)
            def room(u,m): return not u or len(u)==1 and u[0][0]==key and split(u[0][1],m)
            if ok and not depB:
                if i.tex:
                    if not P['tex'] and not P['att'] and not P['b'] and not depA and (not P['a'] or len(P['a'])==1 and P['a'][0][1]==8): place='t'
                elif i.att is not None and i.op=='mov':
                    if not P['tex'] and P['att'] in (False,i.att) and not P['b'] and not depA and room(P['a'],i.mask): place='i'
                    elif not P['tex'] and P['att'] in (False,i.att) and room(P['b'],i.mask): place='ib'
                elif i.att is not None and i.op=='nrm':
                    if not P['tex'] and P['att'] is False and not P['a'] and not P['b']: place='in'
                elif i.att is not None:
                    if not P['tex'] and P['att'] in (False,i.att) and not P['a'] and room(P['b'],i.mask): place='ib'
                else:
                    onlyA=i.op in TOP or i.op in FULL; onlyB=i.op in BOT; m=15 if i.op in FULL or i.op[:2]=='dp' else i.mask; kA=not (i.num and P['k'][0]); kB=not (i.num and P['k'][1])
                    if kA and not onlyB and not P['b'] and not P['tex'] and P['att'] is False and not depA and room(P['a'],m): place='a'
                    elif kB and not onlyA and room(P['b'],m): place='b'
            if place: break
            assert not tr; close()
        if i.num: P['k'][0 if place=='a' else 1]+=1
        P['regs']=nr; P['n'].append(k)
        if place=='t': P['tex']=True
        elif place in ('i','in'): P['att']=i.att if i.att is not None else True; P['a'].append((key,15 if place=='in' else i.mask))
        elif place=='ib': P['att']=i.att; P['b'].append((key,i.mask))
        elif place=='a': P['a'].append((key,m))
        else: P['b'].append((key,m))
        d=P['wa'] if place in ('a',) else P['wa'] if place in ('t','i','in') else P['wb']; d[i.dreg]=d.get(i.dreg,0)|w
    close(); return t
def words(p):
    """program bytes as in the chip -> words in normal order per instruction"""
    import struct; from simtool import N3,N2,N0
    o=0; R=[]
    while o+16<=len(p):
        w=[x>>16|(x&0xffff)<<16 for x in struct.unpack_from('>4I',p,o)]; o+=16; op=w[0]>>24&63; n=3 if op in N3 else 2 if op in N2 else 0 if op in N0 else 1
        if not w[2]>>31 and any(v&3==2 for v in w[1:1+n]): o+=16
        R.append(w)
        if w[0]&1: break
    return R
def cycles(p,show=None):
    sys.path.insert(0,'@BO3@/build/wf2/sim'); from fitlib import dec
    return cost([dec(w) for w in words(p)],show)
if __name__=='__main__':
    from fitlib import *
    M=measured(); P=programs(); bad=0; n=0
    for k in M:
        if k not in P: continue
        m=sum(M[k])/len(M[k]); c=cost(P[k][1]); n+=1
        if abs(c-m)>max(1.6,.08*m): bad+=1; print('%-95s measured %5.1f model %5.1f'%(k,m,c))
    print(bad,'of',n,'wrong')
