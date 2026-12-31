"""glowp.py: own pixel programs for the glow in two 8 bit pictures.  SPLIT: the finished glow (half float, 160x90) -> high part (first target) and low part (second target, H4) of glow / 4 with 16 bits;
CCG: the colour correction that reads both parts (units 0 and 3); everything behind the sum as in forms13.CC8"""
import forms13
SPLIT = '''TEX H0.xyz, f[TEX0].zwzz tex0
MUL R0.xyz, H0, {63.75}.x
FLR R1.xyz, R0
ADD.X H4.xyz, R0, -R1
MUL.X H0.xyz, R1, {0.00392156862745098}.x'''
_t = forms13.CC8.split('\n'); assert _t[0] == 'TEX H0.xyz, f[TEX0] tex2' and _t[1] == 'TEX H1.xyz, f[TEX0] tex0' and _t[2] == 'MAD.X H0.xyz, H0, {4}.x, H1' and _t[3] == 'MUL.X H0.xyz, H0, {-1.2998046875}.x'
CCG = '\n'.join(['TEX H1.xyz, f[TEX0] tex0', 'TEX H2.xyz, f[TEX0] tex3', 'MAD.X H1.xyz, H2, {0.00392156862745098}.x, H1', 'TEX H0.xyz, f[TEX0] tex2', 'ADD.X H0.xyz, H0, H1', 'MUL.X H0.xyz, H0, {-5.19921875}.x'] + _t[4:])
if __name__ == '__main__':
    import sys; sys.path[:0] = ['@BO3@/src']; sys.argv = ['x']
    import cyc; from fx import asm, words, text
    for n, t, cube in (('SPLIT', SPLIT, ()), ('CC8', forms13.CC8, (1,)), ('CCG', CCG, (1,))): b = asm(t); print(n, len(b), 'bytes,', len(words(b)[0]), 'instructions, model:', cyc.report(b, cube).split('\n')[0]); print('\n'.join('    ' + x for x in text(b)) if n != 'CC8' else '')
