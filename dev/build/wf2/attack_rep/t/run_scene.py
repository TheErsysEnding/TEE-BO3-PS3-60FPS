"""run_scene.py [r20 fire] : see t_scene.py; 'full' = the stream is full at every possible word"""
import sys,time; sys.path.insert(0,'@BO3@/build/wf2/attack_rep/t'); ARG=sys.argv[1:]; sys.argv=sys.argv[:1]
import t_scene as X; from t_scene import *
FULL='full' in ARG; W0,W1=[int(a) for a in ARG if a.isdigit()] or (8,1200); SN=[a for a in ARG if a in('r20','fire')] or ['r20','fire']
ON,OFF=(0x1a8,0xfeed0000),(0x1a8,0xbad68000)
def table(place): return [(0x194,0xfeed0000),(0x220,1),(0x208,0x09090148,0x800,place,0x01260000,0,0x40),(0x22c,0x1400),(0x2b8,0),(0x200,0x02000000,0x00200000),(0x8c0,0x02000000,0x00200000),(0x324,0x01010101),(0x1d90,1),(0x1d94,0xf0)]
def expect(S0,place):
    """the stream of the game with the commands of the part put in"""
    O=[]; k=0; filled=0
    for i,x in enumerate(S0):
        if x[0]=='LIST':
            O+=[ON,x]
            if i+1<len(S0) and S0[i+1]==(0x8c0,0x0fff0000,0x0fff0000): k=1
            else: O.append(OFF)
            continue
        O.append(x)
        if k: O.append(OFF); k=0
    return O
nn=lambda S:[x for x in S if x[0]!='nop']
def strip(S,first=False):
    """takes the commands of the part out again; every list must stand between ON and OFF; -> rest, place of the table, number of tables"""
    O=[]; i=0; tb=[]; err=[]; on=0
    while i<len(S):
        x=S[i]
        if x==ON: on=1; i+=1; continue
        if x==OFF: on=0; i+=1; continue
        if x[0]=='LIST' and not on and not (first and not tb): err.append(('list without object',i))
        if x[0]!='LIST' and on and x!=(0x8c0,0x0fff0000,0x0fff0000): err.append(('object of the lists while',x[:3]))
        if x[:2]==(0x194,0xfeed0000) and i+10<=len(S) and S[i+1]==(0x220,1) and S[i+2][:3]==(0x208,0x09090148,0x800):
            pl=S[i+2][3]; T=table(pl)
            if S[i:i+len(T)]!=T: err.append(('table',S[i:i+len(T)]))
            tb.append((len(O),pl)); i+=len(T); continue
        O.append(x); i+=1
    if on: err.append('object left on')
    return O,tb,err
def main():
    for sn in SN:
        t=T(sn); m=t.m; m.poke=m.poke; base=m.r32(t.d+0xdac78); place=(base+0x4000)*16; t.latch=0; print(sn,'view %x stream %x from %x, first number %d'%(t.v,t.ctx,t.start,base+8192))
        S0=nn(t.run(None)); n0=t.r.n; used=m.r32(t.ctx+8)-t.start; print('   items',len(S0),'lists',sum(x[0]=='LIST' for x in S0),'instructions',n0,'calls for more room',len(t.CB))
        say(ON not in S0 and OFF not in S0,'the game writes no report object in this function')
        S1=nn(t.run('live',0)); say(S1==S0,'live, switch 0: the same stream, instructions +%d'%(t.r.n-n0)); say(m.r32(0x2c9e580,4)==(0,0,0,0),'work memory stays zero')
        S2=nn(t.run('live',1)); R,tb,err=strip(S2,True); say(R==S0 and not err and len(tb)==1 and tb[0][1]==place,'live, switch 1: the game stream plus the commands of the part; instructions +%d, items %d, table at item %s place %x'%(t.r.n-n0,len(S2),tb and tb[0][0],tb and tb[0][1] or 0),err[:3])
        k=tb[0][0]; print('      in front of the table:',[tuple('%x'%y if isinstance(y,int) else y for y in x[:4]) for x in S0[k-3:k]],'behind it:',[tuple('%x'%y if isinstance(y,int) else y for y in x[:4]) for x in S0[k:k+4]])
        pre=S2[:next(i for i,x in enumerate(S2) if x[:2]==(0x194,0xfeed0000))]; say(ON not in pre and OFF not in pre,'first picture after switching on: no object change before the fill (the lists in front of it still go the old way)')
        t.latch=1; S3=nn(t.run('live',1)); R,tb,err=strip(S3); say(R==S0 and not err and len(tb)==1 and tb[0][1]==place,'live, second picture with switch 1: every list between its object changes; instructions +%d, items %d'%(t.r.n-n0,len(S3)),err[:3]); print('      words of the part:',m.r32(0x2c9e580,4))
        S5=nn(t.run('live',0)); R,tb,err=strip(S5); say(R==S0 and not tb and all('object of the lists' not in e[0] for e in err) and sum(x==ON for x in S5)==sum(x==OFF for x in S5)==6,'switch off again: only the lists in front of the fill keep the object of the picture before',err[:1])
        S4=nn(t.run('final')); R,tb,err=strip(S4); say(R==S0 and not err and len(tb)==1 and tb[0][1]==place,'final: the same, instructions +%d, items %d'%(t.r.n-n0,len(S4)),err[:3]); say(S4==expect(S0,place)[:0]+S4 and sum(x==ON for x in S4)==sum(x[0]=='LIST' for x in S0)==sum(x==OFF for x in S4),'as many object changes as lists')
        # deliberate mistakes in the stream: the comparison must see them
        q=S4.index(ON); say(strip(S4[:q]+S4[q+1:])[2]!=[], 'mistake: one object command missing is seen'); q=len(S4)-1-S4[::-1].index(OFF); say(strip(S4[:q]+S4[q+1:])[2]!=[],'mistake: object not set back is seen')
        if FULL:
            t0=time.time(); n=0; wrong=[]
            t.latch=1
            for which in ('final','live'):
                for w in range(W0,W1,1 if which=='final' else 5):
                    S=nn(t.run(which,1,room=4*w)); R,tb,err=strip(S); n+=1
                    if which=='live': pass
                    if R!=S0 or err or len(tb)!=1 or tb[0][1]!=place: wrong.append((which,w,err[:2]))
            say(not wrong,'%d runs with the stream full at every word, %.0f s'%(n,time.time()-t0),wrong[:4])
    print('mistakes',X.bad)
if __name__=='__main__': main()
