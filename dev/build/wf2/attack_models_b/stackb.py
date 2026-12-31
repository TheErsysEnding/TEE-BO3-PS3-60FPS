"""stackb.py: upper bound of the stack of the three drawing jobs at any call, with indirect calls: the way of the main loop down to the function that draws the groups (seen in every run: 7408 + 2720 bytes and what lies above),
then any function whose address the program loads (ila), then again any such function out of an indirect call (twice). The three groups functions themselves (7408, 8544, 2720) are not taken as targets: they stand above, they do not call themselves"""
import sys; import stack as S; sys.setrecursionlimit(100000)
FILT=144+784+848+112+192+32+32          # go > walk > run > begin > grab > word2 > cmd (static frames of the filter)
# sp of the game directly after the frame of the groups function (2720) has been made, from the chains of the runs
for j,e,disp in (('t33_depth',0x19300,0xe9a8),('t33_sm',0x17700,0xe0b8),('t33_bsp',0x16400,0xcac0)):
    I,info,deep,ptr=S.analyse(j,e); big={f for f in info if -info[f][0]>=2700}
    top=0x3fffc&~15; up=80+368+{'t33_depth':96,'t33_sm':128,'t33_bsp':128}[j]+7408+2720; sp=top-up
    T=[f for f in ptr if f in info and f not in big]; memo={}
    def need(f,lv,path=()):             # deepest stack from the entry of f, lv = how many indirect calls may still follow
        k=(f,lv)
        if k in memo: return memo[k]
        if f in path or f not in info: return 0
        fr,calls,ind,tails=info[f][:4]; b=-fr
        for a,t,s in calls+tails:
            if t in big: continue
            b=max(b,-s+need(t,lv,path+(f,)))
        if lv:
            for a,o,s in ind: b=max(b,-s+max((need(t,lv-1,path+(f,)) for t in T if t!=f),default=0))
        memo[k]=b; return b
    d1=max(need(t,0) for t in T); d2=max(need(t,1) for t in T); d3=max(need(t,2) for t in T)
    direct=max((-s+need(t,1) for a,t,s in info[disp][1] if t not in big),default=0)+info[disp][0]
    for n,d in (('no further indirect call',max(d1,direct)),('one more',max(d2,direct)),('two more',max(d3,direct))): print('%s: groups function ends at %x; below it at most %d bytes (%s) -> %x; with the filter %x, border 3b000: %s'%(j,sp,d,n,sp-d,sp-d-FILT,'%d bytes left'%(sp-d-FILT-0x3b000) if sp-d-FILT>=0x3b000 else 'NOT ENOUGH by %d'%(0x3b000-sp+d+FILT)))
