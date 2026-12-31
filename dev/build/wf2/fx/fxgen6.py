"""fxgen6.py: the effect templates in the order for the passes of the chip (model build/wf2/post/cyc.py).  text(name) as in fxgen.py.
For the templates without emissive part (blood, most smoke): every pass that reads an input uses its second unit for the soft edge, so that the two pictures of an animation cost one pass more only.
One pass = interpolation or texture read in unit 0 + two instructions in unit 1 (xyz + w or xy + zw), at most two registers read (results of the same pass are free), two written, one inline number per unit."""
import sys; sys.path.insert(0,'@BO3@/build/wf2/fx')
import fxgen; from fxgen import asm,ROLE,FOG,SQ,GUARD
NK={'ee56714d','4ca6cd11','ba2b94b3'}; BASE=fxgen.text
def text(name,marks=True,guard=None):
    if name not in NK: return BASE(name,marks,guard)
    r=ROLE[name]; c={x:'c%d'%i for i,x in enumerate(r)}; o=[]; a=o.append; g=name in GUARD if guard is None else guard; d=c['d']; one='{1}.x'
    # ---- numbers of the draw.  R7 marks (x desaturation, z one picture, w one square root is enough); R6.xyz tint * scale * exposure * factor of the levels, w one colour; R5 levels: x low, y 1 / (high - low), z out low / out difference, w real levels
    a('MOV R7, %s'%d)
    if not marks: a('MOV R7.yz, {0}.x')
    if 't' in r: a('MOV R6, %s'%c['t']); a('DP3 CC -.w, R6, R6'); a('MOV R6.xyz, %s (EQ.wwww)'%one); a('MUL R6.xyz, R6, %s.x'%c['s'])
    else: a('MOV R6.xyz, %s.x'%c['s'])
    a('MOV R3, %s'%c['e']); a('MOV R5, %s'%c['l'])
    a('ADD R1, R5, {0, -1, 0, -1}'); a('DP4 R1.x, R1, R1'); a('ADD R1.y, R5.w, -R5.z')
    a('SEQ R6.w, R1.y, {0}.x'); a('SNE R5.w, R1.x, {0}.x'); a('ADD R5.w, R5, -R6')
    a('MUL R1.z, R6.w, R5.z'); a('ADD R1.w, R1.z, R1.y'); a('MUL R3.x, R3, R1.w'); a('MUL R3.x, R3, R1.w')
    a('ADD R1.y, R1, R6.w'); a('DIV R5.z, R5, R1.y'); a('ADD R5.y, R5, -R5.x'); a('MAX R5.y, R5, {0.0001}.x'); a('RCP R5.y, R5.y')
    if g: a('MOV R7.w, {0}.x')
    else: a('SEQ R7.w, R7.x, {0}.x'); a('MUL R7.w, R7, R7.z'); a('MUL R7.w, R7, R5')
    a('MUL R6.xyz, R6, R3.x')
    a('MOV R3, %s'%c['n']); a('ADD R1, R3, {-3.9375, -0.0015625, 0, 0}'); a('DP2 R3.z, R1, R1')                      # the near planes of the game are always these two numbers; for others the way with R3
    a('RCP R3.y, R3.y'); a('MUL R3.y, R3, R3.x'); a('MUL R3.w, R3.x, {0.25396825}.x')
    # ---- 1  own depth z, s of the soft edge, f of the animation:  R2 = f, 2520 * (z - 1), z, s * near
    a('MAD CC R2, f[TEX8].xzzw, {2520, 1, 3.9375, 0}.yxyz, -{2520, 1, 3.9375, 0}.wxww')
    a('MOV CC -.x, R3.z'); a('ADD R2.y, R2.z, {-1}.x (NE.xxxx)'); a('MUL R2.y, R2, R3.y (NE.xxxx)'); a('MUL R2.w, R2, R3.w (NE.xxxx)')
    # ---- 2  depth of the scene; a depth above 1 is nearer than 4 units and gets 2520 * (depth - 1)
    a('TXP R0.x, f[TEX6] tex1')
    a('MAX R2.z, R2, R2.y')
    a('MAD R2.y, R0.x, {2520, -2520}.x, {2520, -2520}.y')
    a('ADD R2.y, R0.x, {-1}.x (NE.xxxx)'); a('MUL R2.y, R2, R3.y (NE.xxxx)')
    # ---- 3  picture
    a('MOV CC -.y, R7.w'); a('SEQ CC -.x, R7.z, {0}.x')    # y: way with one square root, x: two pictures
    a('TEX H1, f[TEX0] tex0')
    a('MAX R0.x, R0, R2.y')
    a('MAD H1.w, -H1, R2.x, H1 (NE.xxxx)')
    a('MUL H1.xyz, H1, H1 (EQ.yyyy)')
    # ---- 4  fog; soft edge = s * near * (z - depth) / (z * depth)
    a('MOV R4, f[TEX4]')
    a('MAD R2.y, |R2.z|, R0.x, {1e-20}.x')
    a('ADD R2.z, R2, -R0.x')
    # ---- 5  second picture
    a('TEX H0, f[TEX0].zwzz tex0')
    a('MUL R2.z, R2, R2.w')
    a('MAD H1.w, H0, R2.x, H1 (NE.xxxx)')
    a('MAD H0.xyz, H0, H0, -H1'); a('MAD H1.xyz, H0, R2.x, H1 (NE.xxxx)')
    if g: a('MAX R3.w, H1.w, {0.0001}.x'); a('DIV_sat H1.xyz, H1, R3.w (EQ.yyyy)')
    else: a('DIV_sat H1.xyz, H1, H1.w (EQ.yyyy)')
    a('MOV CC -.z, R7.x'); a('DP3 R3.x, H1, {0.212646, 0.715332, 0.0722046, 0}'); a('ADD R3.xyz, R3.x, -H1'); a('MUL R3.xyz, R3, %s.x'%d); a('ADD H1.xyz, R3, H1 (NE.zzzz)')
    a('DIVSQ_sat H1.xyz, H1, H1.w (NE.yyyy)')
    a('ADD CC -.z, R5.w, -R7.w')
    for x in 'xyz': a('DIVSQ H1.%s, H1.%s, H1.%s (NE.zzzz)'%(x,x,x))
    a('MOV CC -.z, R5.w'); a('ADD H1.xyz, -R5.x, H1 (NE.zzzz)'); a('MUL_sat H1.xyz, R5.y, H1 (NE.zzzz)'); a('ADD H1.xyz, R5.z, H1 (NE.zzzz)'); a('MUL H1.xyz, H1, H1 (NE.zzzz)')
    # ---- 6  colour of the vertex
    a('MOV R1, f[COL0]')
    a('MUL R4.xyz, R4, %s.x'%c['e'])
    a('MUL R1.w, R1, H1.w')
    # ---- 7
    a('DIV_sat R2.x, R2.z, R2.y')
    a('MUL R1.w, R1, R2.x (GT.wwww)')
    a('MOV CC -.z, R6.w'); a('MUL R1.xyz, R1, H1 (EQ.zzzz)')
    # ---- 8
    a('MAD R1.xyz, R1, R6, -R4')
    a('MAD H0.xyz, R1, R4.w, R4')
    a('MOV H0.w, R1')
    return '\n'.join(o)
