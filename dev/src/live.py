# python live.py address...   - which integer registers are free (written before they are read on every way) at an address
import sys,re
sys.path.insert(0,'@BO3@/src')
import d
VOL=['r0']+['r%d'%i for i in range(3,13)]
def du(t):
    """defs, uses, control (None, 'b', 'cond', 'bl', 'ret')"""
    p=t.split(None,1); op=p[0]; a=p[1] if len(p)>1 else ''
    regs=re.findall(r'(?<![a-z0-9*])r(\d+)\b',a); regs=['r'+x for x in regs]
    if op in('b','ba'): return set(),set(),('b',int(a,16))
    if op in('bl','bla'): return set(VOL),set('r%d'%i for i in range(3,11)),('bl',None)
    if op.startswith('b') and op in('blr',): return set(),set('r%d'%i for i in range(3,5)),('ret',None)
    if op in('bctr',): return set(),set(VOL),('ret',None)
    if op in('bctrl',): return set(VOL),set('r%d'%i for i in range(3,11)),('bl',None)
    if re.match(r'b(eq|ne|lt|gt|le|ge|so|ns|un|nu|dnz|dz|c|t|f)',op):
        if op.endswith('lr'): return set(),set(['r3']),('cond',None)
        return set(),set(),('cond',int(a.split(',')[-1],16))
    if op=='nop' or op.startswith(('cr','dss','sync','isync','eieio','lwsync')): return set(),set(),(None,None)
    if op.startswith('st') or op.startswith('cmp') or op.startswith(('dcb','mt','tw','td')):
        de=set()
        if op.endswith(('u','ux')) and op.startswith('st') and regs: de={regs[-1] if not op.endswith('ux') else regs[1]}
        return de,set(regs),(None,None)
    if op.startswith(('lf','lv','f','v','stv')) :
        return set(),set(regs),(None,None)
    if not regs: return set(),set(),(None,None)
    if op in('rlwimi','rldimi','rlwimi.','rldimi.'): return {regs[0]},set(regs),(None,None)
    if op.startswith('mf'): return {regs[0]},set(),(None,None)
    u=set(regs[1:])
    return {regs[0]},u,(None,None)
def free(a,depth=260):
    out=[]
    for r in VOL:
        seen=set(); st=[(a,0)]; ok=True
        while st and ok:
            x,n=st.pop()
            if x in seen: continue
            seen.add(x)
            if n>depth: ok=False; break
            t=d.line(x) or ''
            if t.startswith('.long') or not t: ok=False; break
            de,us,(c,tg)=du(t)
            if r in us: ok=False; break
            if r in de: continue
            if c=='b': st.append((tg,n+1))
            elif c=='ret': continue
            elif c=='cond':
                if tg: st.append((tg,n+1))
                st.append((x+4,n+1))
            else: st.append((x+4,n+1))
        if ok: out.append(r)
    return out
def heads(fn,end):
    """targets of backward jumps"""
    H={}
    for x in range(fn,end,4):
        t=d.line(x) or ''
        m=re.match(r'b\S*\s+(?:cr\d,)?(?:0x)?([0-9a-f]+)$',t)
        if m and not t.startswith('bl '):
            g=int(m.group(1),16)
            if fn<=g<=x: H.setdefault(g,[]).append(x)
    return H
if __name__=='__main__':
    for s in sys.argv[1:]:
        a=int(s,16); print('%x  %-34s frei: %s'%(a,d.line(a),' '.join(free(a))))
