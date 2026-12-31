"""dz5gen.py: as dz4gen.py with another order (one pass per pixel less).  The effect programs of fx4gen.py (agent fx) with the soft edge out of the DEPTH BUFFER itself (1260000, read as an 8 bit picture) instead of the float copy ca0000 that step 23 makes (0.42 ms in every picture).
The same calculation, the same marks and one new value: w of constant 0 = 2: blended with alpha AND not in the depth range of the hand weapon (1: may be, -1: no soft edge).  KIND[0]: exact = the chip hands out k / 255 (nearly) exactly; flr = bytes rounded as the game does."""
import sys; sys.path[:0]=['@BO3@/build/wf2/post/dz','@BO3@/build/wf2/fx']
from asm import asm
KIND=['exact']; A_=255*256/65535; B_=255/65535; E8=0.125
C1='{%r, -255, %r, 127}'%(B_*E8,E8); C2='{%r}'%(A_*E8); D1='{%r, -1, %r, 127}'%(E8/65535,E8); D2='{%r}'%(256*E8/65535)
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
    a('MOV R3, %s'%c['n']); a('MOV R9.x, R3.x'); a('ADD R8.z, R3.x, {-3.9375}.x'); a('MAD R8.z, R8, {0.253968254, 1}.x, {0.253968254, 1}.y'); a('DIV R9.w, {1.5625e16}.x, R3.x')      # R9.x near plane, R9.w own near plane of the weapon / near plane; R8.z scale of the distance
    #  ---- soft edge: s * (near / depth of the scene - near / own depth).  The DEPTH BUFFER itself is read as an 8 bit picture: alpha = exponent e, red and green = fraction m (16 bits): depth = 2^(e - 127) * (1 + m / 65535), as the game's copy calculates it.
    #       The bytes come as half floats, so first 255 * x + 0.5 and FLR.  R3.x = (1 + m / 65535) / 8, R3.w = 2^(127 - e) / 8: 1 / depth = R3.w / R3.x (divided by 8 so that everything stays finite for an empty sky, e = 0).
    #       Above 1 lies only the hand weapon (depth about 2^55): distance = 1/640 / (depth - 1) for both depths, only when the draw may lie there (w of the mark not 2)
    #       Order for the PASSES of the chip (7 for blood): picture | MAD ; fog + FLR ; MAD zw + own depth xy | MAD x, EX2 w ; two products | s * near, s == 0 ; DIV w + fog scale xyz | MAD ; ...; all numbers of the soft edge lie in R0
    if F: a('MOV R0.xyz, %s.x'%c['e']); a('MOV R0.w, %s'%one); a('MOV R8.xw, R0')      # scale of the fog colour
    a('MOV R0.x, %s'%one); a('SGT CC -.x, R7.w, {-0.5}.x'); a('SLT CC -.y, R7.w, {1.5}.x'); a('MOV CC -.zw, {0}.x')
    a('TXP R3.xyw, f[TEX6] tex1'); a('MAD R3.xyw, R3, {255, 0.5}.x, {255, 0.5}.y'); c1,c2=D1,D2
    if F: a('MOV R4, f[TEX4]')
    a('FLR R3.xyw, R3')
    a('MAD R3.zw, R3.xxyw, %s.xxxy, %s.zzzw'%(c1,c1)); a('MOV R2.xy, f[TEX8].zwzw')
    a('MOV CC -.w, R3 (NE.yyyy)'); a('SGT CC -.z, R2.x, %s (NE.yyyy)'%one)
    a('MAD R3.x, R3, %s.x, R3.z'%c2); a('EX2_d8 R3.w, R3.w')
    a('MAD R2.x, R2, {2520, -2520}.x, {2520, -2520}.y (NE.zzzz)'); a('MUL R2.x, R2, R8.z (NE.zzzz)'); a('MUL R3.w, R3, R9 (LT.wwww)')
    a('MAD R0.z, R3.w, R2.x, -R3.x'); a('MUL R0.w, |R2.x|, R3.x')
    a('MUL R0.x, R2.y, R9.x (NE.xxxx)'); a('SLE H0.w, R2.y, -R2.y')
    a('DIV R0.w, R0.z, R0.w')
    if F: a('MUL R4.xyz, R4, R8.x')
    a('MAD_sat R0.x, R0.w, R0.x, H0.w (NE.xxxx)')
    #  ---- colour of the vertex: xyz with the tint, w with the soft edge
    a('MOV R1, f[COL0]')
    if F and not K:
        if L: a('MOV CC -.w, R5'); a('MAD R1.xyz, R1, R6, -R4 (NE.wwww)'); a('MUL R1.xyz, R1, R6 (EQ.wwww)')
        else: a('MUL R1.xyz, R1, R6')
    else: a('MUL R1.xyz, R1, R6')
    a('MUL%s R1.w, R1, R0.x'%('.X' if 'w' in x else ''))
    if K:                                                   # glow: vertex colour * alpha * mask * (new scale: brightness of the tinted colour); R3.w = factor
        a('MOV R3.xyz, f[TEX7]'); a('MUL R3.w, R1, R6')
        a('TEX R0.x, f[TEX0] tex2'); a('TEX R2.x, f[TEX0].zwzz tex2'); a('ADD R2.x, R2, -R0'); a('SEQ CC -.x, R7.z, {0}.x'); a('MUL R2.x, R2, f[TEX8].x'); a('ADD R0.x, R2, R0 (NE.xxxx)')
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
    a('TEX R3, f[TEX0].zwzz tex0'); a('MUL R3.xyz, R3, R3'); a('ADD R3, R3, -R0'); a('MAD%s R0, R3, f[TEX8].x, R0 (NE.xxxx)'%('.X' if 'a' in x else ''))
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
        if L: a('MUL R1, R1, R0 (EQ.wwww)'); a('ADD R1.xyz, R1, -R4 (EQ.wwww)'); a('MAD H0.xyz, R1, R4.w, R4'); a('MUL H0.w, R1, R0 (NE.wwww)'); a('MOV H0.w, R1 (EQ.wwww)')
        else: a('MUL R1, R1, R0'); a('ADD R1.xyz, R1, -R4'); a('MAD H0.xyz, R1, R4.w, R4'); a('MOV H0.w, R1')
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
