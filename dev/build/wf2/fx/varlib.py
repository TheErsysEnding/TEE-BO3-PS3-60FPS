"""varlib.py: small programs in place of the effect templates, only for measuring where the time of the effects goes (fpx.py make var/NAME.py@effect_simple).
The picture is wrong with all of them except v5, v7* (same picture where the marks are right).  Blending, triangles and depth test stay as they are; colour and alpha are 0, so nothing changes on the screen."""
import sys, json, struct; sys.path.insert(0,'@BO3@/build/wf2/fx'); import fxgen, fxgen7, fxbet; from asm import asm
D='@BO3@/build/wf2/fx/'
P={'flat':'MOV H0, {0}.x',
 'tex':'TEX R0, f[TEX0] tex0\nMUL H0, R0, {0}.x',
 'tex2':'TEX R0, f[TEX0] tex0\nTEX R1, f[TEX0].zwzz tex0\nMUL H0, R0, {0}.x',
 'dep':'TXP R2.x, f[TEX6] tex1\nMUL H0, R2.x, {0}.x',
 'texdep':'TXP R2.x, f[TEX6] tex1\nTEX R0, f[TEX0] tex0\nMUL H0, R0, {0}.x'}
def name(t):
    H=json.load(open(D+'x/thash.json')); return H.get('%016x'%fxbet.fnv(t.prog))
def make(what):
    def better(t):
        n=name(t)
        if n is None: return None
        if what in P: p,c=asm(P[what])
        else:
            p,c=asm({'v5':fxgen.text,'v7':fxgen7.text}[what](n))
        u=len(p)//16; return p,[(k,0,c.get(k,[u])) for k,_,_ in t.con],fxbet.regs(p)
    return better
