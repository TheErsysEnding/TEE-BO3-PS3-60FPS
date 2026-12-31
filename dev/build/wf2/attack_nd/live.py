"""live.py: which registers 2..79 (free for a called function) and 0 hold a value that is still needed at an address of the job program r_draw_lit?  live.py addr[:defs] ..  (listing addresses)
A call of a function: takes 3..12 as possible arguments (listed apart), destroys 0, 2..79."""
import re, sys
I={}
for l in open('@BO3@/build/spe/r_draw_lit.txt',encoding='latin1'):
    m=re.match(r'\s*([0-9a-f]+):\s+((?:[0-9a-f]{2} ){4})\s*(\S+)\s*(.*)',l)
    if m: I[int(m[1],16)]=(m[3],m[4].split('#')[0].strip(),l.strip())
R=lambda s:[int(x) for x in re.findall(r'\$(\d+)',re.sub(r'\$ch\d+|\$sp\d+','',s))]
def du(op,o):
    """(defs, uses, successors kind)"""
    r=R(o)
    if op in('nop','lnop','sync','syncc','dsync','stop','stopd','hbra','hbrr','hbrp','iohl') and op!='iohl': return [],[],'n'
    if op=='hbr' or op=='hbrl': return [],[],'n'          # only a hint
    if op in('stqd','stqx','stqa','stqr'): return [],r,'n'
    if op in('wrch',): return [],r,'n'
    if op in('rdch','rchcnt'): return r[:1],[],'n'
    if op in('br','bra'): return [],[],'j'
    if op in('brsl','brasl'): return [],[],'c'
    if op=='bisl': return [],r[1:],'c'
    if op=='bi': return [],r,'r'
    if op in('brz','brnz','brhz','brhnz'): return [],r[:1],'b'
    if op in('biz','binz','bihz','bihnz'): return [],r,'i'
    if op in('mpyhha','mpyhhau','addx','sfx','cgx','bgx','iohl','dfma','dfms','dfnma','dfnms'): return r[:1],r,'n'
    return r[:1],r[1:],'n'
def tgt(o): return int(re.findall(r'0x([0-9a-f]+)|\b([0-9a-f]+)$',o.split(',')[-1].strip())[0][0] or o.split(',')[-1],16)
def flow(a):
    op,o,_=I[a]; d,u,k=du(op,o)
    if k in 'nc' : s=[a+4]
    elif k=='j': s=[tgt(o)]
    elif k=='b': s=[a+4,tgt(o)]
    elif k=='i': s=[a+4]
    else: s=[]
    return d,u,k,s
def live(a0,skip=()):
    """registers live at a0 -> the first instruction that reads them"""
    need={}; seen={}
    W=[(a0,frozenset(range(0,128)))]                # set of registers that still hold the old value
    while W:
        a,old=W.pop()
        if a not in I: continue
        if a in seen and old<=seen[a]: continue
        old=old|seen.get(a,frozenset()); seen[a]=old; d,u,k,s=flow(a)
        for r in u:
            if r in old: need.setdefault(r,a)
        if k=='c':
            for r in range(3,13):
                if r in old: need.setdefault(('arg',r),a)
            old=old-{0}-set(range(2,80))
        elif k in 'ri' and I[a][0].startswith('bi'):
            for r in (3,): 
                if r in old: need.setdefault(('result',r),a)
        old=old-set(d)
        for t in s: W.append((t,frozenset(old)))
    return need
if __name__=='__main__':
    for x in sys.argv[1:]:
        a=int(x,16); n=live(a); v={k:hex(w) for k,w in n.items() if not isinstance(k,tuple) and (k==0 or 2<=k<80)}; g={k:hex(w) for k,w in n.items() if isinstance(k,tuple)}
        print('%x %s | needs from 0, 2..79: %s | possible arguments / results: %s'%(a,I[a][2][18:60],v,g))
