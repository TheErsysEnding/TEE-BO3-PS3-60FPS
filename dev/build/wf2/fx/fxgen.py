"""fxgen.py: own, shorter templates for the effect programs (effect_simple.hlsl), written from the meaning of the old ones.
text(name) -> text for asm.py.  All parts that depend only on the numbers of the draw are written with conditions, so the shortener of version 19 on the SPE
removes them; without it the program is still right (only longer).  The order is made for the passes of the chip (cyc.py): texture or input first, then the calculation that uses it, at most two registers per pass.
Short codes of the packed form (4 instead of 17 bytes): conditions only NE GT .xxxx and NE EQ GT .wwww, the second operand of a conditional instruction is R0, the third operand of MAD is R0 (others 2 bytes more).
Marks (set by our code in the material, unused parts of the constant 'desaturation'): d.y = 1: the mask picture is pure white, d.z = 1: the two pictures of the animation are always the same"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/fx')
from asm import asm
# what the numbers of the game's templates are (order of the table): d desaturation, e exposure, k emissive scale, l levels, s scale, t tint, f old scale switch, n near planes
ROLE={'84eaf22a':'deklstfn','f8527630':'deklstfn','df736c10':'deklsfn','ee56714d':'delstn','4ca6cd11':'delstn','bbc1ecdb':'dekstfn','b40d2c2a':'deklsfn','ba2b94b3':'delsn'}
FOG={'84eaf22a','ee56714d','4ca6cd11','df736c10','ba2b94b3'}
SQ={'bbc1ecdb'}                                             # colour times alpha twice, drawn with ONE, ONE
GUARD={'bbc1ecdb','4ca6cd11'}                              # drawn with ONE, ONE: the pixels with alpha 0 are not harmless, keep the original's max(alpha, 1e-4)
def text(name,marks=True,guard=None,desat=True):
    r=ROLE[name]; c={x:'c%d'%i for i,x in enumerate(r)}; o=[]; a=o.append; g=name in GUARD if guard is None else guard; K='k' in r; F=name in FOG; L='l' in r; d=c['d']; one='{1}.x'
    # ---- numbers of the draw.  R7 marks (x desaturation, y white mask, z one picture, w one square root is enough); R6.xyz tint * scale * exposure * factor of the levels; R5.xyz emissive scale / (tint * scale), w one colour;
    #      R4 levels in the short form: x low, y 1 / (high - low), z out low / out difference, w real levels; R3 (1, 1, 1, near)
    a('MOV R7, %s'%d)
    if not marks: a('MOV R7.yz, {0}.x')
    P='t' not in r and K                                     # these two old templates are short: save units (16 bytes each; an inline number costs one), bytes there are enough
    if 't' in r: a('MOV R6, %s'%c['t']); a('DP3 CC -.w, R6, R6'); a('MOV R6.xyz, %s (EQ.wwww)'%one); a('MUL R6.xyz, R6, %s.x'%c['s'])
    else: a('MOV R6.xyz, %s.x'%c['s'])
    a('MAX R6.xyz, R6, {1e-06}.x')
    if P: a('DIV R5.xyz, %s.x, R6.x'%c['k']); a('MOV R8, %s'%c['e']); a('MOV R3.x, R8')
    else:
        if K: a('MOV R5, %s'%c['k']); a('RCP R3.x, R6.x'); a('RCP R3.y, R6.y'); a('RCP R3.z, R6.z'); a('MUL R5.xyz, R3, R5.x')
        a('MOV R3, %s'%c['e'])                               # R3.x = exposure * factor of the levels
    if L:
        a('MOV R4, %s'%c['l'])
        a('ADD R1, R4, {0, -1, 0, -1}'); a('DP4 R1.x, R1, R1')            # R1.x > 0: levels in use
        a('ADD R1.y, R4.w, -R4.z')                          # difference of the output
        if P: a('MOV R1.z, R7.x'); a('SNE R9.xyz, R1, {0}.x'); a('MUL R4.w, R9.x, R9.y'); a('ADD R5.w, R9.x, -R4')       # the same three questions with one comparison
        else:
            a('SEQ R5.w, R1.y, {0}.x')                      # 1: no difference: every colour becomes one number
            a('SNE R4.w, R1.x, {0}.x'); a('ADD R4.w, R4, -R5')   # real levels
        a('MAD R1.w, R5, R4.z, R1.y') if P else (a('MUL R1.z, R5.w, R4.z'), a('ADD R1.w, R1.z, R1.y')) # the one number or the difference (1 when the levels are not in use)
        a('MUL R3.x, R3, R1.w'); a('MUL R3.x, R3, R1.w')
        a('ADD R1.y, R1, R5.w'); a('DIV R4.z, R4, R1.y')
        a('ADD R4.y, R4, -R4.x'); a('MAX R4.y, R4, {0.0001}.x'); a('RCP R4.y, R4.y')
        if g: a('MOV R7.w, {0}.x')
        elif P: a('ADD_sat R7.w, R7.z, -R9.z'); a('MUL R7.w, R7, R4')
        else: a('SEQ R7.w, R7.x, {0}.x'); a('MUL R7.w, R7, R7.z'); a('MUL R7.w, R7, R4')     # levels, one picture, no desaturation: one square root is enough
    a('MUL R6.xyz, R6, R3.x')
    if K: a('MAX R6.w, R3.x, {1e-12}.x'); a('RCP R6.w, R6.w')
    if P: a('MOV R3.xyz, %s'%one); a('MOV R3.w, %s.x'%c['n'])
    else: a('MOV R3, %s'%one); a('MOV R1, %s'%c['n']); a('MOV R3.w, R1.x')
    #  ---- soft edge: s * (k / depth of the scene - k / own depth); a depth above 1 is nearer than 4 units: distance = near.y / (depth - 1), and near.x / near.y = 2520
    a('MUL R2.yzw, f[TEX8].xxzw, R3')                       # y part of the second picture, z own depth, w s * near
    a('TXP R2.x, f[TEX6] tex1')
    a('SLE CC R0.xyz, R2.xwzx, {1, 1e-06, 1, 0}')
    a('MAD R2.xz, R2, {2520, -2520}.x, {2520, -2520}.y (EQ.xyzw)')
    a('MAD R0.w, |R2.z|, R2.x, {1e-20}.x')                   # own depth below 0 (a sprite that passes through the camera): the old program cuts it to 1e-8, nothing is drawn there; the absolute value keeps the quotient negative
    a('ADD R0.x, R2.z, -R2')
    a('DIV R0.x, R0, R0.w')
    a('MAD_sat R0.x, R0, R2.w, R0.y')
    #  ---- colour of the vertex: xyz with the tint, w with the soft edge
    a('MUL R1.w, f[COL0], R0.x')
    a('MUL R1.xyz, f[COL0], R6')
    a('MOV CC -.x, R7.z' if P else 'SEQ CC -.x, R7.z, {0}.x')     # two pictures: x is 0 (P) or 1
    two='(EQ.xxxx)' if P else '(NE.xxxx)'
    if K:
        a('MOV CC -.w, R7.y')                               # white mask
        a('TEX R0.x, f[TEX0] tex2')
        a('TEX R3.x, f[TEX0].zwzz tex2'); a('ADD R3.x, R3, -R0'); a('MUL R3.x, R3, R2.y'); a('ADD R0.x, R3, R0 '+two)
        a('MOV R0.x, %s (NE.wwww)'%one)
        a('MUL R5.xyz, R5, R0.x')
        a('MOV R3, %s'%c['f']); a('SGE CC -.w, R3.x, {0.5}.x')      # old scale
        a('DP3 R0.x, R1, {0.299, 0.587, 0.114, 0}'); a('MUL R0.x, R0, R6.w'); a('MAX R0.x, R0, {0.0001}.x'); a('MAX R0.x, R0, R8.w' if P else 'MAX R0.x, R0, %s.w'%c['e'])
        a('MUL R0.x, f[TEX8].y, R0'); a('MOV R0.x, %s (EQ.wwww)'%one); a('MUL R5.xyz, R5, R0.x')
        a('MUL R3.xyz, R1.w, R5')
        a('MAD R1.xyz, R1, R3, R1')
    #  ---- the picture
    if L: a('MOV CC -.w, R7')                               # w way with one square root
    a('TEX R0, f[TEX0] tex0')
    q=' (EQ.wwww)' if L else ''
    a('MUL R0.xyz, R0, R0'+q)
    a('TEX R3, f[TEX0].zwzz tex0')
    a('MUL R3.xyz, R3, R3')
    a('ADD R3, R3, -R0')
    a('MUL R3, R3, R2.y')
    a('ADD R0, R3, R0 '+two)
    if g: a('MAX R3.w, R0, {0.0001}.x'); a('DIV_sat R0.xyz, R0, R3.w'+q)
    else: a('DIV_sat R0.xyz, R0, R0.w'+q)
    if desat:
        a('MOV CC -.x, R7')
        a('DP3 R3.x, R0, {0.212646, 0.715332, 0.0722046, 0}')
        a('ADD R3.xyz, R3.x, -R0')
        a('MUL R3.xyz, R3, %s.x'%d)
        a('ADD R0.xyz, R3, R0 (NE.xxxx)')
    if L:
        a('DIVSQ_sat R0.xyz, R0, R0.w (NE.wwww)')
        a('ADD CC -.x, R4.w, -R7.w')                        # levels in the general way
        for x in 'xyz': a('DIVSQ R0.%s, R0.%s, R0.%s (NE.xxxx)'%(x,x,x))
        a('MOV CC -.x, R4.w')                               # real levels
        a('ADD R0.xyz, -R4.x, R0 (NE.xxxx)')
        a('MUL_sat R0.xyz, R4.y, R0 (NE.xxxx)')
        a('ADD R0.xyz, R4.z, R0 (NE.xxxx)')
        a('MUL R0.xyz, R0, R0 (NE.xxxx)')
        a('MOV CC -.w, R5')                                 # one colour
        if F: a('MUL R1, R1, R0 (EQ.wwww)'); a('MUL R1.w, R1, R0 (NE.wwww)')
        else: a('MUL H0, R1, R0 (EQ.wwww)'); a('MUL R1.w, R1, R0 (NE.wwww)'); a('MOV H0, R1 (NE.wwww)')
    else: a('MUL R1, R1, R0')
    if F:
        a('MOV R8.w, %s'%one if P else 'MOV R3.xyz, %s.x'%c['e']); P or a('MOV R3.w, %s'%one)
        a('MUL R4, f[TEX4], R8.xxxw' if P else 'MUL R4, f[TEX4], R3')
        a('ADD R1.xyz, R1, -R4')
        a('MAD H0.xyz, R1, R4.w, R4')
        a('MOV H0.w, R1')
    elif name in SQ: a('MUL R0.w, R1, R1'); a('MUL H0.xyz, R1, R0.w'); a('MOV H0.w, R1')
    return '\n'.join(o)
if __name__=='__main__':
    import fpdis
    for n in ROLE:
        p,c=asm(text(n)); O,K,R=fpdis.dec(p,3000); print(n,len(O),'instructions',len(p)//16,'quads',c,'regs',sorted(R))
