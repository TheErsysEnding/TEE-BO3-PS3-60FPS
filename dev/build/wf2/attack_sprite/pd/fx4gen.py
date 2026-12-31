"""fx4gen.py: the programs of fx3gen.py in the order in which the chip needs the fewest passes (measured rules in fpbench.txt: a pass = one input or picture read in unit 0 and arithmetic in unit 1).
The same calculation as fx3gen.py, the same marks.  Only new in the numbers: levels in the way with one square root: (x - low) * inv = x * inv - low * inv with inv put in before the division; the first limit to 1 is left out there, which is right for
high <= 1 (the second limit does the same then); for high > 1 the general way is taken.
What the shortener can fold away is written with neutral numbers (* 1, + 0) instead of conditions: such instructions have 4 bytes in the packed form, conditional ones mostly 17.
text(name) -> text for asm.py"""
import sys; sys.path[:0]=['@BO3@/build/wf2/fx']
from asm import asm
ROLE={'84eaf22a':'deklstfn','f8527630':'deklstfn','df736c10':'deklsfn','ee56714d':'delstn','4ca6cd11':'delstn','bbc1ecdb':'dekstfn','b40d2c2a':'deklsfn','ba2b94b3':'delsn'}
FOG={'84eaf22a','ee56714d','4ca6cd11','df736c10','ba2b94b3'}; SQ={'bbc1ecdb'}; W=1; REGS={}
X={'bbc1ecdb':'aw'}
def text(name):
    r=ROLE[name]; c={x:'c%d'%i for i,x in enumerate(r)}; o=[]; a=o.append; K='k' in r; F=name in FOG; L='l' in r; one='{1}.x'; x=X.get(name,'asw')
    # ---- numbers of the draw (the shortener on the SPE works them out).  R7 marks: x desaturation, y white mask, z one picture, w blend with alpha (-1: and no soft edge); R6: xyz tint * scale * all factors, w factor of the glow;
    #      R5: y 1 = no glow, z scale that the brightness of the new glow needs, w one colour, x real levels.  Later, for the picture: R5.x one square root is enough, y low * inv, z inv = 1 / (high - low), R6.w out low / out difference, R7.y real levels
    a('MOV R7, %s'%c['d'])
    if 't' in r: a('MOV R6, %s'%c['t']); a('DP3 CC -.w, R6, R6'); a('MOV R6.xyz, %s (EQ.wwww)'%one); a('MUL R6.xyz, R6, %s.x'%c['s'])
    else: a('MOV R6.xyz, %s.x'%c['s'])
    a('MOV R6.w, %s.x'%c['e'])
    if K: a('MOV R5.z, %s.x'%c['k']); a('SEQ R5.y, R5.z, {0}.x'); a('ADD R5.z, R5, R5.y'); a('RCP R0.z, R5.z'); a('MUL R6.xyz, R6, R0.z'); a('MUL R6.w, R6, R5.z')
    if L:
        a('MOV R4, %s'%c['l']); a('ADD R1, R4, {0, -1, 0, -1}'); a('DP4 R1.x, R1, R1'); a('ADD R1.y, R4.w, -R4.z'); a('SEQ R5.w, R1.y, {0}.x'); a('SNE R5.x, R1.x, {0}.x'); a('ADD R5.x, R5, -R5.w')
        a('MUL R1.z, R5.w, R4.z'); a('ADD R1.w, R1.z, R1.y'); a('MUL R6.w, R6, R1'); a('MUL R6.w, R6, R1')
    def levels(l):                                          # R7.y, R5.x .. z, R6.w out of the levels in register l and R5.x, R5.w; changes R3, R0 (l may be R3)
        a('MOV R7.y, R5.x'); a('ADD R0.y, %s.w, -%s.z'%(l,l)); a('ADD R0.y, R0, R5.w'); a('DIV R6.w, %s.z, R0.y'%l); a('MUL R6.w, R6, R7.y')
        a('ADD R5.z, %s.y, -%s.x'%(l,l)); a('MAX R5.z, R5, {0.0001}.x'); a('RCP R5.z, R5.z'); a('MUL R5.y, %s.x, R5.z'%l)
        a('SEQ R0.y, R7.x, {0}.x'); a('MUL R5.x, R5, R0.y'); a('MUL R5.x, R5, R7.z'); a('SLE R0.y, %s.y, %s'%(l,one)); a('MUL R5.x, R5, R0.y')
    a('MUL R6.xyz, R6, R6.w')
    if L and not K: levels('R4')
    a('MOV R3, %s'%c['n']); a('MOV R3.w, R3.x'); a('ADD R1.x, R3, {-3.9375}.x'); a('MAD R1.x, R1, {0.253968254, 1}.x, {0.253968254, 1}.y')      # R3: y a small number (1/640), w near plane; R1.x correction for another near plane
    #  ---- fog
    if F: a('MOV R0.xyz, %s.x'%c['e']); a('MOV R0.w, %s'%one); a('MOV R4, f[TEX4]'); a('MUL R4, R4, R0')
    #  ---- soft edge: s * (near / depth of the scene - near / own depth); a depth above 1 is nearer than the near plane: distance = 1/640 / (depth - 1).  R3 stands in two instructions of one unit: the chip takes that only with the same four numbers
    a('MOV R0.x, R0.w' if F else 'MOV R0.x, %s'%one); a('SGT CC -.w, R7, {-0.5}.x')
    a('MOV R2.yzw, f[TEX8].xxzw'); a('SLE R0.y, R2.w, R3'); a('MUL R2.w, R2, R3')
    a('TXP R2.x, f[TEX6] tex1')
    a('SGT CC -.xz, R2, %s'%one); a('MAD R2.xz, R2, {2520, -2520}.x, {2520, -2520}.y (NE.xyzw)'); a('MUL R2.xz, R2, R1.x (NE.xyzw)')
    a('MAD R0.w, |R2.z|, R2.x, {1e-20}.x'); a('ADD R0.z, R2, -R2.x')
    a('DIV R0.z, R0, R0.w'); a('MAD_sat R0.x, R0.z, R2.w, R0.y (NE.wwww)')
    #  ---- colour of the vertex: xyz with the tint, w with the soft edge
    a('MOV R1, f[COL0]')
    if F and not K:
        if L: a('MOV CC -.w, R5'); a('MAD R1.xyz, R1, R6, -R4 (NE.wwww)'); a('MUL R1.xyz, R1, R6 (EQ.wwww)')
        else: a('MUL R1.xyz, R1, R6')
    else: a('MUL R1.xyz, R1, R6')
    a('MUL%s R1.w, R1, R0.x'%('.X' if 'w' in x else ''))
    if K:                                                   # glow: vertex colour * alpha * mask * (new scale: brightness of the tinted colour); R3.w = factor
        a('MOV R3.xyz, f[TEX7]'); a('MUL R3.w, R1, R6')
        a('TEX R0.x, f[TEX0] tex2'); a('TEX R2.x, f[TEX0].zwzz tex2'); a('ADD R2.x, R2, -R0'); a('SEQ CC -.x, R7.z, {0}.x'); a('MUL R2.x, R2, R2.y'); a('ADD R0.x, R2, R0 (NE.xxxx)')
        a('MOV CC -.w, R7.y'); a('MOV R0.x, %s (NE.wwww)'%one)      # white mask
        a('MOV R0.z, %s.x'%c['f']); a('SGE CC -.w, R0.z, {0.5}.x')
        a('DP3 R0.y, R1, {0.299, 0.587, 0.114, 0}')
        a('MAX R0.z, R6.w, {1e-20}.x'); a('DIV R5.z, R5, R0.z')     # R1 holds the factor of the glow already
        a('MUL R0.y, R0, R5.z'); a('MAX R0.y, R0, {0.0001}.x'); a('MAX R0.y, R0, %s.w'%c['e']); a('MUL R0.y, f[TEX8].y, R0'); a('MUL R0.x, R0, R0.y (NE.wwww)')
        a('MUL R3.w, R3, R0.x'); a('SEQ R0.y, R5.y, {0}.x'); a('MUL R3.w, R3, R0.y'); a('MAD R1.xyz, R3, R3.w, R1')
        if L: a('MOV R3, %s'%c['l']); levels('R3')
    #  ---- the picture
    a('TEX R0, f[TEX0] tex0')
    if L: a('MOV CC -.w, R5.x')                             # w: one square root: c / sqrt(a), 1 / (high - low) put in before
    a('SEQ CC -.x, R7.z, {0}.x')                            # x: two pictures
    if L: a('MUL R0.xyz, R0, R5.z (NE.wwww)')
    if 's' in x:
        if L: a('ADD CC -.z, R5.x, -R7.z')                  # z: one picture and two square roots
        a('MUL.X R0.xyz, R0, R0 '+('(NE.zzzz)' if L else '(EQ.xxxx)')); a('MUL R0.xyz, R0, R0 (NE.xxxx)')
    else: a('MUL R0.xyz, R0, R0')
    a('TEX R3, f[TEX0].zwzz tex0'); a('MUL R3.xyz, R3, R3'); a('ADD R3, R3, -R0'); a('MAD%s R0, R3, R2.y, R0 (NE.xxxx)'%('.X' if 'a' in x else ''))
    a('MOV CC -.y, R7.w'); a('MAX R0.w, R0, {0.0001}.x (EQ.yyyy)')
    a('DIV_sat R0.xyz, R0, R0.w'+(' (EQ.wwww)' if L else ''))
    a('DP3 R3.x, R0, {0.212646, 0.715332, 0.0722046, 0}'); a('ADD R3.xyz, R3.x, -R0'); a('MAD R0.xyz, R3, R7.x, R0')
    if L:
        a('DIVSQ R0.xyz, R0, R0.w (NE.wwww)')
        a('MOV CC -.x, R7.y'); a('MOV CC -.x, {0}.x (NE.wwww)')      # levels in the general way
        a('MOV R0.xyz, |R0| (NE.xxxx)')
        for y in 'xyz': a('DIVSQ R0.%s, R0.%s, R0.%s (NE.xxxx)'%(y,y,y))
        a('MUL R0.xyz, R0, R5.z (NE.xxxx)')
        a('MOV CC -.x, R7.y')                               # real levels
        a('ADD_sat R0.xyz, R0, -R5.y (NE.xxxx)'); a('ADD R0.xyz, R0, R6.w'); a('MUL R0.xyz, R0, R0 (NE.xxxx)')
        a('MOV CC -.w, R5')                                 # one colour: only the alpha of the picture counts
    if F and not K:
        a('MAD R1.xyz, R1, R0, -R4'+(' (EQ.wwww)' if L else '')); a('MAD H0.xyz, R1, R4.w, R4'); a('MUL H0.w, R1, R0')
    else:
        if L: a('MOV R0.xyz, %s (NE.wwww)'%one)
        if F: a('MUL R1, R1, R0'); a('ADD R1.xyz, R1, -R4'); a('MAD H0.xyz, R1, R4.w, R4'); a('MOV H0.w, R1')
        elif name in SQ: a('MUL R1, R1, R0'); a('MUL R0.w, R1, R1'); a('MUL H0.xyz, R1, R0.w'); a('MOV H0.w, R1')
        else: a('MUL H0, R1, R0')
    return '\n'.join(o)
def assemble(name): return asm(text(name))
if __name__=='__main__':
    import fpdis
    LIM={'84eaf22a':131,'f8527630':128,'df736c10':115,'ee56714d':105,'4ca6cd11':105,'bbc1ecdb':97,'b40d2c2a':113,'ba2b94b3':94}
    for n in ROLE:
        p,c=asm(text(n)); O,K_,R=fpdis.dec(p,3000); print(n,len(O),'instructions',len(p)//16,'quads of',LIM[n],c,'regs',sorted(R))
