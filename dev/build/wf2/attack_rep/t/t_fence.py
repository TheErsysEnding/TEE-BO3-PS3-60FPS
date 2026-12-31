"""t_fence.py [r20 fire] [from to] [rep.bin address elf-folder] : THE FENCE OF THE STREAM'S OWN PIECES, with the game's real 'piece is full' function 403f0c and its real pool of 16 pieces.
When a piece of the main stream (16 KB) is full, 403f0c takes the next one and its first command is a report 'the old piece is free again' (number < 8192, read in MAIN memory by 41fb0c).
If that happens while the report object is the chip's memory (between the two object commands of rep_list), the report goes to the wrong memory and the old piece is never free again.
(1) every position of the end of the piece: under which object does the chip meet the fence?
(2) pictures one behind the other with a small model of the chip that writes the reports: does the pool run dry (the game then sleeps for ever)?"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_rep/t'); ARG=sys.argv[1:]; sys.argv=sys.argv[:1]
import t_scene as X; from t_scene import *; from run_scene import strip,nn
POOL=0x1987580; HEX=[a for a in ARG if a.isdigit()]; W0,W1=[int(a) for a in HEX[:2]] or (2,1400); SN=[a for a in ARG if a in('r20','fire')] or ['r20','fire']; OWN=[a for a in ARG if a.endswith('.bin')]
class F(T):
    def __init__(s,sn):
        T.__init__(s,sn); m=s.m; m.unhook(0x403f0c); s.end=m.r32(s.ctx+4); s.beg=m.r32(s.ctx); m.hook(0x5d60e0,stop=True); m.hook(0x403f0c,trace=True,log=False); m.map(m.r32(0x19874e4)&~0xfff,0x1000); m.keep()
    def go(s,which,room,again=False,sw=1):
        m=s.m
        if not again: s.part(which)
        if which=='live': m.poke(0x2c9e580,struct.pack('>2I',sw,1))
        if room is not None: m.poke(s.ctx+8,struct.pack('>I',m.r32(s.ctx+4)-4*room))                      # the next words of the game stand directly in front of the end of the piece
        s.J.clear(); a=m.r32(s.ctx+8); r=s.r=m.call(0x3ce6d0,s.v,check=False,limit=4000000); return a,r
    def chip(s,a,obj=0xbad68000,S=None):
        """the chip goes through the stream: writes the reports into the memory of the object. -> list of (number, object) of the fences"""
        m=s.m; F=[]
        s.S=s.items(a,m.r32(s.ctx+8)) if S is None else S
        for x in s.S:
            if x[0]==0x1a8: obj=x[1]
            if x[0]==0x1800 and (x[1]&0xffffff)>>4<8192:
                n=(x[1]&0xffffff)>>4
                if n<16: F.append((n,obj))                               # the pieces of the stream have the numbers 0..15, everything else are time stamps
                elif obj!=0xbad68000: s.stamps+=1
                b=0x39d00000 if obj==0xbad68000 else 0xc0000000; m.poke(b+n*16,struct.pack('>4I',0x198e,1,0,0))
        return F
def main():
    for sn in SN:
        t=F(sn); m=t.m; t.stamps=0; t.over='over' in ARG; g=lambda S:[x for x in nn(S) if not (x[0]==0x1800 and (x[1]&0xffffff)>>4<16)]; S0=None; print(sn,'pool',' '.join('%x'%x for x in m.r32(POOL,8)),'mask %x'%m.r32(POOL+64)); forms=[a for a in ARG if a in('none','final','live')] or ['none','final','live']
        for which in forms:
            t0=time.time(); lost=[]; n=k=other=0; t.stamps=0
            for w in range(W0,W1):
                a,r=t.go(None if which=='none' else which,w); assert r.stop=='ret',(r.stop,r.msg); f=t.chip(a); n+=1; k+=len(f); R,tb,err=(g(t.S),[0],[]) if which=='none' else strip(g(t.S)); S0=S0 or R; other+=(R!=S0 or err!=[] or len(tb)!=1); bad=[x for x in f if x[1]!=0xbad68000]
                if bad: lost.append(w)
            say(not lost,'%-5s: %d positions of the end of the piece, %d fences, %d of them written into the chip\'s memory = piece lost, %.0f s'%(which,n,k,len(lost),time.time()-t0),'positions',lost[:60])
            say(not other and not t.stamps,'%-5s: commands without the ones of the part and without the fences = the game in %d of %d runs, time stamps under the wrong object %d'%(which,n-other,n,t.stamps))
            t.lost=lost if which=='final' else getattr(t,'lost',[])
        # pictures one behind the other: always the same bad position / a harmless one
        for which,w in (('none',(t.lost or [40])[0]),('final',(t.lost or [40])[0]),('final',(t.lost or [40])[0]+40)):
            t.part(None if which=='none' else which); res='%d pictures without a stop'%60
            for i in range(60):
                a,r=t.go(None if which=='none' else which,w,again=True)
                if r.stop!='ret': res='THE GAME STANDS STILL in picture %d: %s, it waits for a free piece (pool: %s)'%(i+1,r.stop+' at %x'%r.regs.pc,' '.join('%x'%x for x in m.r32(POOL,10))); break
                t.chip(a)
            say((r.stop=='ret'),'%-5s end of the piece at word %d of the scene in every picture: %s'%(which,w,res))
    print('mistakes',X.bad)
if __name__=='__main__':
    import time; main()
