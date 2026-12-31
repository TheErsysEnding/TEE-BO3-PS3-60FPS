"""surf.py frame..: from the solid geometry to step 36: draws, writes to the depth buffer, surface changes, waits and texture cache commands, in their order"""
import sys; sys.path[:0]=['@BO3@/build/wf2/post']; A=[a for a in sys.argv[1:] if a[:5]=='frame']; ARGS=[a for a in sys.argv[1:] if a[:5]!='frame']; sys.argv=['x']; import pm, collections
W={0x208:'format',0x20c:'pitchA',0x210:'colour offset',0x214:'depth offset',0x22c:'depth pitch',0x194:'dma A',0x198:'dma Z',0x220:'target',0x110:'WAIT IDLE',0x1fd8:'texture cache',0x1fd4:'zcull?',0x1d6c:'sem offset',0x1d70:'sem release',0x1d74:'sem write',0xa74:'depth test',0xa70:'depth write',0x1ff0:'?1ff0',0x1fec:'?1fec',0x1d7c:'zcull inv',0xe40:'?e40'}
for rec in A:
    m=pm.M(rec,None); L=pm.NAMES; ng=len(L); st=[]; base,slot=m.h[14],m.h[15]; G={}; out=[]; nd=0; zw=0
    def flush():
        global nd,zw
        if nd: out.append('%d draws%s'%(nd,' (%d write depth)'%zw if zw else '')); nd=zw=0
    for a,me,V in pm.walk(m,pm.best(m)):
        if isinstance(me,str): break
        if me>=0x20000: continue
        me&=0xffff
        if me==0x1800:
            k=(V[0]>>4&0xfffff)-base-slot*2*ng
            if 0<=k<2*ng: 
                flush()
                if k&1: out.append('END %d'%(k>>1))
                else: out.append('STEP %d'%(k>>1)); 
            continue
        for i,v in enumerate(V):
            r=me+4*i
            if r==0x1808:
                if v: nd+=1; zw+=bool(G.get(0xa70)) and bool(G.get(0xa74))
            elif r in W:
                if r in (0xa70,0xa74): pass
                else: flush(); out.append('%s=%x'%(W[r],v))
            G[r]=v
    flush(); s=' | '.join(out); a,b=(ARGS+['STEP 22','END 36'])[:2]; i=s.find(a); j=s.find(b); print(rec); print(s[i:j][:6000]); print()
