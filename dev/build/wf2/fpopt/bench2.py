"""bench2.py set[,set] [rounds] [scene]: more test programs for src/fpbench.py (same runner, same scene, same output), to find out how the chip packs pixel instructions into passes.
bench2.py list [set ...] = print only (offline).  Sets: pass, ein, reg, skalar, zahl, breit, leer, echt"""
import sys
src = open('@BO3@/src/fpbench.py', encoding='utf8').read()
cut = src.index('def variants(names):')
more = r'''
m32 = lambda r, a, b: one('MAD', r, r.split('.')[0], a, b)
m16 = lambda r, a, b: one('MAD', r, r.split('.')[0], a, b, p=1)
tx = lambda r='H4', a='TEX0': one('TEX', r, a)
# order inside a pass: which of (first unit, texture, second unit) run together
S['pass'] = {
 'mad,tex,mad x12': rep(36, m32('R2', 'R3', 'R4'), tx('H10'), m32('R2', 'R3', 'R4')),
 'tex,mad x16': rep(32, tx('H10'), m32('R2', 'R3', 'R4')),
 'tex,mad,mad x12': rep(36, tx('H10'), m32('R2', 'R3', 'R4'), m32('R2', 'R3', 'R4')),
 'mad.w,tex,mad.xyz x12': rep(36, m32('R2.w', 'R3', 'R4'), tx('H10'), m32('R2.xyz', 'R3', 'R4')),
 'tex reg,mad x16': rep(32, tx('H10', 'R3'), m32('R2', 'R3', 'R4')),
 'mad,tex reg,mad x12': rep(36, m32('R2', 'R3', 'R4'), tx('H10', 'R3'), m32('R2', 'R3', 'R4')),
 'tex x16': rep(16, tx('H10')),
 'mad,nrm16,mad x12': rep(36, m32('R2', 'R3', 'R4'), one('NRM', 'H10.xyz', 'H10', p=1), m32('R2', 'R3', 'R4')),
 'nrm16,mad,mad x12': rep(36, one('NRM', 'H10.xyz', 'H10', p=1), m32('R2', 'R3', 'R4'), m32('R2', 'R3', 'R4')),
 'tex,nrm16 x12': rep(24, tx('H10'), one('NRM', 'H8.xyz', 'H8', p=1)),
 'mul,nrm16 Kette x16': rep(32, one('MUL', 'H4.xyz', 'H4', 'H6', p=1), one('NRM', 'H4.xyz', 'H4', p=1)),
 'nrm16 von R x16': rep(16, one('NRM', 'H4.xyz', 'R3', p=1)),
 'nrm16 Eingang x16': rep(16, one('NRM', 'H4.xyz', 'TEX1', p=1))}
# interpolated inputs
S['ein'] = {
 'mul T0,mul T1 x20': rep(40, one('MUL', 'R2', 'R2', 'TEX0'), one('MUL', 'R3', 'R3', 'TEX1')), 'mul T0,mul T0 x20': rep(40, one('MUL', 'R2', 'R2', 'TEX0'), one('MUL', 'R3', 'R3', 'TEX0')),
 'mul T0,mul R x20': rep(40, one('MUL', 'R2', 'R2', 'TEX0'), one('MUL', 'R3', 'R3', 'R4')), 'mul R,mul T0 x20': rep(40, one('MUL', 'R3', 'R3', 'R4'), one('MUL', 'R2', 'R2', 'TEX0')),
 'mov xyz T0,w T1 x20': rep(40, one('MOV', 'R2.xyz', 'TEX0'), one('MOV', 'R2.w', 'TEX1')), 'mov xyz T0,w T0 x20': rep(40, one('MOV', 'R2.xyz', 'TEX0'), one('MOV', 'R2.w', 'TEX0')),
 'mov T0 x40': rep(40, one('MOV', 'R2', 'TEX0')), 'mov16 T0,T1 x20': rep(40, one('MOV', 'H4', 'TEX0', p=1), one('MOV', 'H6', 'TEX1', p=1)), 'mov.x T0..T3 x40': rep(40, *[one('MOV', 'R2.' + 'xyzw'[j], 'TEX%d' % j) for j in range(4)]),
 'mad16 T0,T1 x20': rep(40, one('MAD', 'H4.xyz', 'H6.x', 'TEX0', 'H4', p=1), one('MAD', 'H4.xyz', 'H6.y', 'TEX1', 'H4', p=1)), 'dp3 T1 T1 x20': rep(20, one('DP3', 'R2.w', 'TEX1', 'TEX1')),
 'dp3 T1,divsq T1 x16': rep(32, one('DP3', 'R2.w', 'TEX1', 'TEX1'), one('DIVSQ', 'H6.xyz', 'TEX1', 'R2.w')), 'tex T0,mul T1 x16': rep(32, tx('H10'), one('MUL', 'R2', 'R2', 'TEX1')), 'tex T0,mul T0 x16': rep(32, tx('H10'), one('MUL', 'R2', 'R2', 'TEX0'))}
# how many registers can be read per pass
S['reg'] = {
 'mad32 6 Reg': rep(40, one('MAD', 'R2', 'R2', 'R3', 'R4'), one('MAD', 'R5', 'R5', 'R6', 'R1')), 'mad32 4 Reg': rep(40, one('MAD', 'R2', 'R2', 'R3', 'R4'), one('MAD', 'R5', 'R5', 'R3', 'R4')), 'mad32 3 Reg': rep(40, one('MAD', 'R2', 'R3', 'R4', 'R5'), one('MAD', 'R6', 'R3', 'R4', 'R5')),
 'mad16 6 Reg': rep(40, m16('H4', 'H6', 'H8'), m16('H10', 'H12', 'H2')), 'mad16 12 halbe': rep(40, m16('H4.xyz', 'H6', 'H8'), m16('H5.xyz', 'H7', 'H9')), 'mul32 4 Reg': rep(40, one('MUL', 'R2', 'R2', 'R3'), one('MUL', 'R4', 'R4', 'R5')),
 'mul32 2 Reg': rep(40, one('MUL', 'R2', 'R2', 'R3'), one('MUL', 'R4', 'R4', 'R3')), 'mad R=H*H+H': rep(40, one('MAD', 'R2.xyz', 'H6', 'H8', 'H10')), 'mad H=R*R+R': rep(40, one('MAD', 'H4.xyz', 'R3', 'R4', 'R5')),
 'H schreiben R lesen': rep(40, one('MOV', 'H4', 'H6', p=1), one('MUL', 'R3', 'R2', 'R5')), 'R schreiben H lesen': rep(40, one('MUL', 'R2', 'R3', 'R5'), one('MUL', 'H6', 'H4', 'H12', p=1)),
 'abhaengig R': rep(40, one('MUL', 'R2', 'R3', 'R5'), one('MUL', 'R3', 'R2', 'R5')), 'unabhaengig R': rep(40, one('MUL', 'R2', 'R3', 'R5'), one('MUL', 'R4', 'R3', 'R5'))}
# vector + scalar in one unit, special functions
S['skalar'] = {
 'rcp.w+mad.xyz': rep(40, one('RCP', 'R2.w', 'R2.w'), m32('R2.xyz', 'R3', 'R4')), 'mad.xyz+rcp.w': rep(40, m32('R2.xyz', 'R3', 'R4'), one('RCP', 'R2.w', 'R2.w')), 'ex2.w+mad.xyz': rep(40, one('EX2', 'R2.w', 'R2.w'), m32('R2.xyz', 'R3', 'R4')),
 'rcp,mad,ex2,mad': rep(40, one('RCP', 'R2.w', 'R2.w'), m32('R2.xyz', 'R3', 'R4'), one('EX2', 'R2.w', 'R2.w'), m32('R2.xyz', 'R3', 'R4')), 'div.xyz+mad.w': rep(40, one('DIV', 'R2.xyz', 'R2', 'R3.x'), m32('R2.w', 'R3', 'R4')), 'div,mad': rep(40, one('DIV', 'R2.xyz', 'R2', 'R3.x'), m32('R5', 'R3', 'R4')),
 'divsq,mad': rep(40, one('DIVSQ', 'R2.xyz', 'R2', 'R3.x'), m32('R5', 'R3', 'R4')), 'dp3,divsq': rep(40, one('DP3', 'R2.w', 'R2', 'R2'), one('DIVSQ', 'R2.xyz', 'R2', 'R2.w')), 'rcp,ex2': rep(40, one('RCP', 'R2.x', 'R2.x'), one('EX2', 'R2.x', 'R2.x')), 'ex2,rcp': rep(40, one('EX2', 'R2.x', 'R2.x'), one('RCP', 'R2.x', 'R2.x')),
 'ex2.x Kette,mad.y': rep(40, one('EX2', 'R2.x', 'R2.x'), m32('R3.y', 'R4', 'R5')), 'mad.x R2,mad.y R3': rep(40, m32('R2.x', 'R4', 'R5'), m32('R3.y', 'R4', 'R5')), 'mad.xy,mad.xy': rep(40, m32('R2.xy', 'R4', 'R5'), m32('R3.xy', 'R4', 'R5')), 'mad.xyz,.w,.xyz,.w': rep(40, m32('R2.xyz', 'R4', 'R5'), m32('R3.w', 'R4', 'R5'), m32('R3.xyz', 'R4', 'R5'), m32('R2.w', 'R4', 'R5')),
 'dp3.x,dp3.y': rep(40, one('DP3', 'R2.x', 'R3', 'R4'), one('DP3', 'R2.y', 'R3', 'R5')), 'dp3.w+dp3.w': rep(40, one('DP3', 'R2.w', 'R3', 'R4'), one('DP3', 'R5.w', 'R3', 'R4')), 'min,max': rep(40, one('MIN', 'R2', 'R2', 'R3'), one('MAX', 'R2', 'R2', 'R4')), 'sat Kette': rep(40, one('MAD', 'H4', 'H4', 'H6', 'H8', p=1, sat=1)), 'x2 Kette': rep(40, one('MUL', 'H4', 'H4', 'H6', p=1, sc=1))}
# built-in numbers
S['zahl'] = {
 'mad c,mad': rep(30, one('MAD', 'R2', 'R2', (1.5, .5, .25, 2), 'R4'), one('MAD', 'R2', 'R2', 'R3', 'R4')), 'mad c,mad d': rep(20, one('MAD', 'R2', 'R2', (1.5, .5, .25, 2), 'R4'), one('MAD', 'R2', 'R2', (.5, .5, .75, 3), 'R4')), 'xyz c+w d': rep(20, one('MAD', 'R2.xyz', 'R2', (1.5, .5, .25, 2), 'R4'), one('MAD', 'R2.w', 'R2', ('.xxxx', (.7, 0, 0, 0)), 'R4')),
 'xyz c+w c': rep(20, one('MAD', 'R2.xyz', 'R2', (1.5, .5, .25, 2), 'R4'), one('MAD', 'R2.w', 'R2', (1.5, .5, .25, 2), 'R4')), 'mad c*r+c': rep(20, one('MAD', 'R2', 'R2', ('.xxxx', (1.5, .5, 0, 0)), ('.yyyy', (1.5, .5, 0, 0)))), 'mov c': rep(20, one('MOV', 'R2', (1.5, .5, .25, 2))),
 'mov c,mad': rep(30, one('MOV', 'R3', (1.5, .5, .25, 2)), one('MAD', 'R2', 'R2', 'R3', 'R4')), 'mad16 c': rep(20, one('MAD', 'H4', 'H4', (1.5, .5, .25, 2), 'H8', p=1))}
# partly filled units
S['breit'] = {
 'mad.x Kette 32': rep(32, m32('R2.x', 'R3', 'R4')), 'mad.x,y,z,w Kette': rep(40, *[one('MAD', 'R2.' + 'xyzw'[j], 'R2.' + 'wxyz'[j], 'R3', 'R4') for j in range(4)]), 'mad.xy,zw,xy,zw': rep(40, m32('R2.xy', 'R3', 'R4'), m32('R2.zw', 'R3', 'R4')), 'mad.xz+yw': rep(40, m32('R2.xz', 'R3', 'R4'), m32('R2.yw', 'R3', 'R4')),
 'mad.x+yzw': rep(40, m32('R2.x', 'R3', 'R4'), m32('R2.yzw', 'R3', 'R4')), 'mad.xyw+z': rep(40, m32('R2.xyw', 'R3', 'R4'), m32('R2.z', 'R3', 'R4')), 'mad.x R2+yzw R5': rep(40, m32('R2.x', 'R3', 'R4'), m32('R5.yzw', 'R3', 'R4')), 'mad.xyz R2+x R5': rep(40, m32('R2.xyz', 'R3', 'R4'), m32('R5.x', 'R3', 'R4')),
 'mad.x H4+x H6': rep(40, m16('H4.x', 'H8', 'H10'), m16('H6.x', 'H8', 'H10')), 'mad.xyz H4+x H6': rep(40, m16('H4.xyz', 'H8', 'H10'), m16('H6.x', 'H8', 'H10'))}
# instructions without effect
S['leer'] = {
 'mov R5,R5': rep(40, one('MOV', 'R5.xy', 'R5')), 'mad3,mov leer': rep(40, m32('R2.xyz', 'R3', 'R4'), one('MOV', 'R5.xy', 'R5')), 'fencb x20,mad x20': rep(40, one('FENCB', 'R0', no=1), m32('R2', 'R3', 'R4')), 'fenct x20,mad x20': rep(40, one('FENCT', 'R0', no=1), m32('R2', 'R3', 'R4')), 'fenct x20': rep(20, one('FENCT', 'R0', no=1)),
 'mad,mad,fenct': rep(39, m32('R2', 'R3', 'R4'), m32('R2', 'R3', 'R4'), one('FENCT', 'R0', no=1)), 'nop x20': rep(20, one('NOP', 'R0', no=1)), 'cc schreiben': rep(20, one('MAD', 'R2', 'R2', 'R3', 'R4', cc=1)), 'bedingt': rep(20, one('MOV', 'R2', 'R3', cond=('NE', 'xxxx')))}
# pieces like in the game's own programs: normal map, tangent space, view vector, reflection, brdf numbers, fog; written like the makers' compiler does it, and like I would do it
E1 = [ins('TEX', 'H10.xy', 'TEX0'), ins('ADD', 'R5.xy', 'H10', ('.xxxx', (-.5, 0, 0, 0))), ins('MOV', 'R3.z', ('.yyyy', (0, 1, 0, 0))), ins('MOV', 'R3.w', ('.xxxx', (.5, 0, 0, 0))), ins('MAD', 'H8.zw', 'R5.xxxy', 'R3.w', ('.xxxx', (.5, 0, 0, 0))), ins('MAD', 'R3.xy', 'H8.zwzz', ('.xxxx', (4.01562, -2.01562, 0, 0)), ('.yyyy', (4.01562, -2.01562, 0, 0)), p=1), ins('DP3', 'R3.w', 'R3', 'R3'), ins('DIVSQ', 'H10.xyz', 'R3', 'R3.w'),
 ins('MUL', 'H8.xyz', 'H10.y', 'TEX2', p=1), ins('MAD', 'H8.xyz', 'H10.x', 'TEX3', 'H8', p=1), ins('MAD', 'H8.xyz', 'H10.z', 'TEX1', 'H8', p=1), ins('SGT', 'H4.w', 'TEX1.x', ('.xxxx', (0, 0, 0, 0))), ins('SLT', 'H12.w', 'TEX1.x', ('.xxxx', (0, 0, 0, 0))), ins('ADD', 'R3.z', 'H4.w', '-H12.w'), ins('MUL', 'H6.xyz', 'H8', 'R3.z'), ins('DP3', 'R4.w', 'TEX1', 'TEX1'), ins('DIVSQ', 'H4.xyz', 'TEX1', 'R4.w'), ins('DP3', 'H4.w', 'H6', '-H4', p=1, sat=1), ins('MUL', 'H0', 'H6', 'H4.w', p=1)]
E2 = [ins('TEX', 'H10.xy', 'TEX0'), ins('MAD', 'H8.xyz', 'H10', ('.xxyy', (2.00781, 0, -1.00781, 1)), ('.zzww', (2.00781, 0, -1.00781, 1)), p=1), ins('NRM', 'H8.xyz', 'H8', p=1), ins('MUL', 'H10.xyz', 'H8.y', 'TEX2', p=1), ins('MAD', 'H10.xyz', 'H8.x', 'TEX3', 'H10', p=1), ins('MAD', 'H6.xyz', 'H8.z', 'TEX1', 'H10', p=1), ins('NRM', 'H4.xyz', 'TEX1', p=1), ins('DP3', 'H4.w', 'H6', '-H4', p=1, sat=1), ins('MUL', 'H0', 'H6', 'H4.w', p=1)]
S['echt'] = {'normale alt x1': E1, 'normale neu x1': E2, 'normale neu x4': E2 * 4}
'''
argv = sys.argv; sys.argv = ['fpbench.py'] + argv[1:]
exec(compile(src[:cut] + more + src[cut:], 'fpbench.py', 'exec'), {'__name__': '__main__'})
