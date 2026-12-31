"""fx3gen.py: fx2gen.py of attack_fx + one more value of the mark w: -1 = all states blend with the source alpha AND no corner of the draw asks for a soft edge (fade distance 0): the depth of the scene is not read
fx2gen.py: corrected own templates for the effect programs (effect_simple.hlsl), after fxgen.py of fx.  text(name) -> text for asm.py.
Changes against fxgen.py (every one has a counterexample, see c/eq.c and mk.py):
 1. The glowing part uses TEX7 again (the full vertex colour) and not COL0 (8 bits on the chip): with a scale of 128 to 12000 a colour that changes along a trail got steps.
 2. max(alpha, 1e-4) is back in all programs.  It goes away by the mark w only for materials that blend with the source alpha: there a pixel with alpha 0 changes nothing.
 3. The second near plane (own or scene depth above 1) follows the real near plane of the picture (3.9375 = normal; the vehicle camera has 2 units instead of 4): costs nothing at 3.9375, the shortener removes a multiplication with 1.
 4. |x| under the square root and no lower limit for the tint, so negative colours and a tint of 0 come out as in the game.
 (5. |own depth| in the soft edge: sprites that reach behind the camera; fx has it too since 22:23.)
 6. 16 bit rounding (.X) where the old programs keep a value in a half register (w alpha with the soft edge, s square of the one picture, a blend of the squares of two pictures): 40 percent fewer pixels differ by 1 of 255,
    and tiny picture values (1e-4) times a glow of 12000 no longer give 3 to 5 steps.  Costs nothing on the chip.  The game's own programs use .X with a full register too (2365 places).
Marks (material constant 'desaturation', whose parts y z w no program of the game reads): y = 1: the mask picture is pure white, z = 1: one picture of the animation is enough, w = 1: all states of the material blend with the source alpha."""
import sys; sys.path[:0]=['@BO3@/build/wf2/fx']
from asm import asm
ROLE={'84eaf22a':'deklstfn','f8527630':'deklstfn','df736c10':'deklsfn','ee56714d':'delstn','4ca6cd11':'delstn','bbc1ecdb':'dekstfn','b40d2c2a':'deklsfn','ba2b94b3':'delsn'}
FOG={'84eaf22a','ee56714d','4ca6cd11','df736c10','ba2b94b3'}; SQ={'bbc1ecdb'}; REGS={}; W=1
X={'bbc1ecdb':'aw'}                            # 16 bit rounding (6.), as far as the room of the old program allows (a .X instruction needs 16 bytes in the packed form instead of 4); all others: 'asw'
def text(name):
    r=ROLE[name]; c={x:'c%d'%i for i,x in enumerate(r)}; o=[]; a=o.append; K='k' in r; F=name in FOG; L='l' in r; one='{1}.x'; x=X.get(name,'asw')
    # ---- numbers of the draw (the shortener on the SPE works them out).  R7 marks: x desaturation, y white mask, z one picture, w blend with alpha; R6: xyz tint * scale (/ glow scale), w whole factor at the end;
    #      R5: y 1 = no glow, z glow scale or 1, w one colour, x one square root is enough; R4 levels: x low, y 1 / (high - low), z out low / out difference, w real levels; R3: yz 1, w near plane; R1.x correction of the second near plane
    a('MOV R7, %s'%c['d'])
    if 't' in r: a('MOV R6, %s'%c['t']); a('DP3 CC -.w, R6, R6'); a('MOV R6.xyz, %s (EQ.wwww)'%one); a('MUL R6.xyz, R6, %s.x'%c['s'])
    else: a('MOV R6.xyz, %s.x'%c['s'])
    a('MOV R6.w, %s.x'%c['e'])
    if K: a('MOV R5.z, %s.x'%c['k']); a('SEQ R5.y, R5.z, {0}.x'); a('ADD R5.z, R5, R5.y'); a('DIV R6.xyz, R6, R5.z'); a('MUL R6.w, R6, R5.z')
    if L:
        a('MOV R4, %s'%c['l']); a('ADD R1, R4, {0, -1, 0, -1}'); a('DP4 R1.x, R1, R1'); a('ADD R1.y, R4.w, -R4.z')
        a('SEQ R5.w, R1.y, {0}.x'); a('SNE R4.w, R1.x, {0}.x'); a('ADD R4.w, R4, -R5')
        a('MUL R1.z, R5.w, R4.z'); a('ADD R1.w, R1.z, R1.y'); a('MUL R6.w, R6, R1'); a('MUL R6.w, R6, R1')
        a('ADD R1.y, R1, R5.w'); a('DIV R4.z, R4, R1.y'); a('ADD R4.y, R4, -R4.x'); a('MAX R4.y, R4, {0.0001}.x'); a('RCP R4.y, R4.y')
        a('SEQ R5.x, R7.x, {0}.x'); a('MUL R5.x, R5, R7.z'); a('MUL R5.x, R5, R4.w')
    if not K: a('MUL R6.xyz, R6, R6.w')
    a('MOV R1, %s'%c['n']); a('SGE R3.w, R7, {-0.5}.x'); a('MUL R3.w, R3, R1.x');            # R7.w = -1: no soft edge asked for: factor 0 (0 and 1: factor 1)
    a('ADD R1.x, R1, {-3.9375}.x'); a('MAD R1.x, R1, {0.253968254, 1}.x, {0.253968254, 1}.y'); a('MOV R3.yz, %s'%one)
    #  ---- soft edge: s * (near / depth of the scene - near / own depth); a depth above 1 is nearer than the near plane: distance = 1/640 / (depth - 1)
    a('MUL R2.yzw, f[TEX8].xxzw, R3')
    a('TXP R2.x, f[TEX6] tex1')
    a('SLE CC R0.xyz, R2.xwzx, {1, 1e-06, 1, 0}')
    a('MAD R2.xz, R2, {2520, -2520}.x, {2520, -2520}.y (EQ.xyzw)')
    a('MUL R2.xz, R2, R1.x (EQ.xyzw)')
    a('MAD R0.w, |R2.z|, R2.x, {1e-20}.x')
    a('ADD R0.x, R2.z, -R2')
    a('DIV R0.x, R0, R0.w')
    a('MAD_sat R0.x, R0, R2.w, R0.y')
    #  ---- colour of the vertex: xyz with the tint, w with the soft edge
    a('MUL%s R1.w, f[COL0], R0.x'%('.X' if 'w' in x else ''))
    a('MUL R1.xyz, f[COL0], R6')
    a('SEQ CC -.x, R7.z, {0}.x')                            # x: two pictures
    if K:                                                   # glow: vertex colour * alpha * mask * (old scale: brightness of the vertex colour)
        a('MOV R0.x, %s.x'%c['f']); a('SGE R0.y, R0.x, {0.5}.x'); a('ADD R0.z, R0.y, R5.y'); a('SGT CC -.w, R7.y, R0.z')      # w: white mask, new scale, glow: nothing to multiply
        a('MAD R1.xyz, f[TEX7], R1.w, R1 (NE.wwww)')
        a('MOV CC -.z, R0.y')
        a('TEX R0.x, f[TEX0] tex2')
        a('TEX R3.x, f[TEX0].zwzz tex2'); a('ADD R3.x, R3, -R0'); a('MUL R3.x, R3, R2.y'); a('ADD R0.x, R3, R0 (NE.xxxx)')
        a('MOV CC -.x, R7.y'); a('MOV R0.x, %s (NE.xxxx)'%one); a('SEQ CC -.x, R7.z, {0}.x')      # white mask; then x: two pictures again
        a('DP3 R0.y, R1, {0.299, 0.587, 0.114, 0}'); a('MUL R0.y, R0, R5.z'); a('MAX R0.y, R0, {0.0001}.x'); a('MAX R0.y, R0, %s.w'%c['e']); a('MUL R0.y, f[TEX8].y, R0'); a('MUL R0.x, R0, R0.y (NE.zzzz)')
        a('MUL R0.x, R0, R1.w'); a('MOV CC -.z, R5.y'); a('MOV R0.x, {0}.x (NE.zzzz)'); a('MAD R1.xyz, f[TEX7], R0.x, R1 (EQ.wwww)')
    #  ---- the picture
    a('TEX R0, f[TEX0] tex0')
    q=' (EQ.wwww)' if L else ''
    if 's' in x:
        if L: a('ADD CC -.y, R5.x, -R7.z')                  # y: one picture and two square roots
        a('MUL.X R0.xyz, R0, R0 '+('(NE.yyyy)' if L else '(EQ.xxxx)')); a('MUL R0.xyz, R0, R0 (NE.xxxx)')
    else: assert not L; a('MUL R0.xyz, R0, R0')
    a('TEX R3, f[TEX0].zwzz tex0'); a('MUL R3.xyz, R3, R3'); a('ADD R3, R3, -R0'); a('MUL R3, R3, R2.y'); a('ADD%s R0, R3, R0 (NE.xxxx)'%('.X' if 'a' in x else ''))
    a('MOV CC -.w, R7.w'); a('MAX R0.w, R0, {0.0001}.x (EQ.wwww)')
    if L: a('MOV CC -.w, R5.x')                             # w: way with one square root (conditions on w are short in the packed form)
    a('DIV_sat R0.xyz, R0, R0.w'+q)
    a('MOV CC -.x, R7'); a('DP3 R3.x, R0, {0.212646, 0.715332, 0.0722046, 0}'); a('ADD R3.xyz, R3.x, -R0'); a('MUL R3.xyz, R3, R7.x'); a('ADD R0.xyz, R3, R0 (NE.xxxx)')
    if L:
        a('DIVSQ_sat R0.xyz, R0, R0.w (NE.wwww)')
        a('MOV CC -.x, R4.w'); a('MOV CC -.x, {0}.x (NE.wwww)')      # levels in the general way
        for x in 'xyz': a('DIVSQ R0.%s, |R0.%s|, R0.%s (NE.xxxx)'%(x,x,x))
        a('MOV CC -.x, R4.w')                               # real levels
        a('ADD_sat R0.xyz, -R4.x, R0 (NE.xxxx)'); a('MUL_sat R0.xyz, R4.y, R0 (NE.xxxx)'); a('ADD R0.xyz, R4.z, R0 (NE.xxxx)'); a('MUL R0.xyz, R0, R0 (NE.xxxx)')
        a('MOV CC -.w, R5')                                 # one colour
        a('MUL R1, R1, R0 (EQ.wwww)'); a('MUL R1.w, R1, R0 (NE.wwww)')
    else: a('MUL R1, R1, R0')
    if F:
        a('MOV R3.xyz, %s.x'%c['e']); a('MOV R3.w, %s'%one); a('MUL R4, f[TEX4], R3')
        a('MAD R1.xyz, R1, R6.w, -R4' if K else 'ADD R1.xyz, R1, -R4')
        a('MAD H0.xyz, R1, R4.w, R4')
        a('MOV H0.w, R1')
    elif name in SQ: a('MUL R0.w, R1, R1'); a('MUL R0.w, R0, R6'); a('MUL H0.xyz, R1, R0.w'); a('MOV H0.w, R1')
    else: a('MUL H0.xyz, R1, R6.w'); a('MOV H0.w, R1')
    return '\n'.join(o)
def assemble(name): return asm(text(name))
if __name__=='__main__':
    import fpdis
    LIM={'84eaf22a':131,'f8527630':128,'df736c10':115,'ee56714d':105,'4ca6cd11':105,'bbc1ecdb':97,'b40d2c2a':113,'ba2b94b3':94}
    for n in ROLE:
        p,c=asm(text(n)); O,K_,R=fpdis.dec(p,3000); print(n,len(O),'instructions',len(p)//16,'quads of',LIM[n],c,'regs',sorted(R))
