"""tall_rep.py [r20 fire] : part rep as it stands in the complete build (build/patch/zm_talls.elf, all other parts around it): the scene function of the game with rep's two words (a) as in the build, (b) set back to the game's own.
The stream of (a) without the commands of rep must be the stream of (b); fences at every place of the end of a piece; 60 pictures one behind the other"""
import os,sys,json; E=os.environ.setdefault('ELF','@BO3@/build/patch/zm_talls.elf'); sys.path.insert(0,'@BO3@/build/wf2/attack_rep/t'); ARG=sys.argv[1:]; sys.argv=sys.argv[:1]
import t_scene as X; from t_scene import *; import run_scene as RS; from run_scene import strip,nn; import t_fence as TF; import time
JA=json.load(open(E.replace('.elf','.parts.json'),encoding='utf8')); J=JA['parts']; DIR=[int(x,16) for x in JA['direct'].get('3e57f0',[])]; WK=sorted((int(v['work'],16),k) for k,v in J.items() if v['work']); LO,HI=WK[0][0],0x2c9f000; BAD=[a for a in ARG if a.startswith('bad')]
def part(s,which):
    m=s.m; m.reset()
    if not which: m.poke(0x3e57f0,bytes.fromhex('f821ff81')); m.poke(0x3ceb78,bytes.fromhex('48059f15')); [m.poke(x,struct.pack('>I',0x48000001|0x3e57f0-x&0x3fffffc)) for x in DIR]      # the build tool lets the callers of 3e57f0 jump into the part directly
X.T.part=part; T.part=part; TF.F.part=part
init=X.T.__init__
def start(s,sn):
    init(s,sn); m=s.m; print('  ','work memory of the parts %x..%x (%s first) set to zero as at the start of the game; words %08x %08x, rep at %s, %d parts'%(LO,HI,WK[0][1],m.r32(0x3e57f0),m.r32(0x3ceb78),J['rep_rep']['at'],len(J))); m.write(LO,bytes(HI-LO))
    if BAD: a=int(J['rep_rep']['at'],16); w=m.r32(a,0x84); k=[i for i,x in enumerate(w) if x==0x38800008]; assert len(k)==1; m.w32(a+4*k[0],0x38800000|int(BAD[0][3:])); print('   DELIBERATE MISTAKE: room for %s words only'%BAD[0][3:])
    if J['lamps_lamps']['work']=='': m.w32(0x3dc198,0x4bff1b9d); print('   the part lamps has no work memory in this build (writes into its own code): its word is set back to the game\'s')
    m.keep()
X.T.__init__=start
SN=[a for a in ARG if a in('r20','fire')] or ['r20','fire']; R0,R1=[int(a) for a in ARG if a.isdigit()] or (2,1400)
def main():
    for sn in SN:
        t=X.T(sn); m=t.m; base=m.r32(t.d+0xdac78); place=(base+0x4000)*16; t.latch=0; S0=nn(t.run(None)); n0=t.r.n; print(sn,'items',len(S0),'lists',sum(x[0]=='LIST' for x in S0),'instructions',n0)
        say(RS.ON not in S0 and RS.OFF not in S0,'without rep: no report object in this function')
        S=nn(t.run('final')); R,tb,err=strip(S); say(R==S0 and not err and len(tb)==1 and tb[0][1]==place,'with rep: the same stream plus its commands; instructions +%d, items %d'%(t.r.n-n0,len(S)),err[:3]); say(sum(x==RS.ON for x in S)==sum(x[0]=='LIST' for x in S0)==sum(x==RS.OFF for x in S),'as many object changes as lists')
        m.close(); t=TF.F(sn); m=t.m; t.stamps=0; g=lambda S:[x for x in nn(S) if not (x[0]==0x1800 and (x[1]&0xffffff)>>4<16)]; lost=[]; other=[]; n=k=0; t0=time.time(); ref=None
        for w in range(R0,R1):
            a,r=t.go('final',w); assert r.stop=='ret',(r.stop,r.msg); f=t.chip(a); n+=1; k+=len(f); R,tb,err=strip(g(t.S)); ref=ref or R
            if any(x[1]!=0xbad68000 for x in f): lost.append(w)
            if R!=ref or err or len(tb)!=1: other.append(w)
        say(not lost,'%d places of the end of a piece, %d fences, %d under the wrong object, %.0f s'%(n,k,len(lost),time.time()-t0),lost[:12]); say(not other and not t.stamps,'commands otherwise the same in all runs',other[:12])
        w=(lost or [40])[0]; t.part('final'); res='60 pictures without a stop'
        for i in range(60):
            a,r=t.go('final',w,again=True)
            if r.stop!='ret': res='THE GAME STANDS STILL in picture %d'%(i+1); break
            t.chip(a)
        say(r.stop=='ret','end of the piece at word %d in every picture: %s'%(w,res)); m.close()
    print('mistakes',X.bad)
if __name__=='__main__': main()
