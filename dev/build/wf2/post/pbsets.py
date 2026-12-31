"""pbsets.py: the variants for pb.py.  SETS[name]() -> [(name, [(address, bytes), ...])]; orig(address, n) = what stands there in the untouched game (from the recorded picture frame1)"""
import sys, struct, re; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']
from fx import asm, words, text
FZ, CC, FX = 0xc31fcf40, 0xc31dc980, 0xc31c7840; LEN = {FZ: 320, CC: 448, FX: 880}; HEAD = {FZ: 0x30643ac0, CC: 0x30642630, FX: 0x3062e300}
_m = [None]
def orig(a, n):
    if _m[0] is None: import pm; _m[0] = pm.M('frame1', None)
    return _m[0].rd(a, n)
f32 = lambda x: struct.unpack('>f', struct.pack('>f', x))[0]
RX, RY = f32(1 / 960), f32(1 / 720); A_, B_ = f32(f32(.33) * RX), f32(f32(.33) * RY); C_, D_ = f32(2 * RX), f32(2 * RY)     # what the vertex program puts into TEX2.zw and TEX3.zw at 960x720
def P(a, t):
    """program for the place a, filled up to the length of the place"""
    b = asm(t) if isinstance(t, str) else bytes(t); assert words(b)[1] == len(b) <= LEN[a], (hex(a), len(b)); return a, b.ljust(LEN[a], b'\0')
def head(a, regs): h = bytearray(orig(HEAD[a], 4)); h[2] = regs; return HEAD[a], bytes(h)
# ---- depth copy: D = 2^(e-127) * (1 + m / 65535); values above 1 (weapon in the hand) become 1 + 1e-19 D
CX, CY = 65280 / 65535, 255 / 65535
FZT = {
 'fz1 no floor': 'TEX R0.xyw, f[TEX0] tex0\nMAD R0.w, R0, {255, -127}.x, {255, -127}.y\nDP2A R0.x, R0, {%r, %r, 1}, {%r, %r, 1}.z\nEX2 R0.w, R0.w\nMUL R1.x, R0.x, R0.w\nMUL_sat R1.y, R0.x, R0.w\nMAD R0, R1.x, {1e-19}.x, R1.y' % (CX, CY, CX, CY),
 'fz2 floor of the exponent': 'TEX R0.xyw, f[TEX0] tex0\nMAD R0.w, R0, {255, -126.5}.x, {255, -126.5}.y\nDP2A R0.x, R0, {%r, %r, 1}, {%r, %r, 1}.z\nFLR R0.w, R0.w\nEX2 R0.w, R0.w\nMUL R1.x, R0.x, R0.w\nMUL_sat R1.y, R0.x, R0.w\nMAD R0, R1.x, {1e-19}.x, R1.y' % (CX, CY, CX, CY),
 'fz3 order': 'TEX R0.xyw, f[TEX0] tex0\nDP2A R0.x, R0, {%r, %r, 1}, {%r, %r, 1}.z\nMAD R0.w, R0, {255, -126.5}.x, {255, -126.5}.y\nFLR R0.w, R0.w\nEX2 R0.w, R0.w\nMUL R0.y, R0.x, R0.w\nMUL_sat R0.x, R0.x, R0.w\nMAD R0, R0.y, {1e-19}.x, R0.x' % (CX, CY, CX, CY),
 'fz4 only the exponent rounded with ADD': 'TEX R0.xyw, f[TEX0] tex0\nDP2A R0.x, R0, {%r, %r, 1}, {%r, %r, 1}.z\nMAD R0.w, R0, {255, 8388608}.x, {255, 8388608}.y\nADD R0.w, R0, {-8388735}.x\nEX2 R0.w, R0.w\nMUL R0.y, R0.x, R0.w\nMUL_sat R0.x, R0.x, R0.w\nMAD R0, R0.y, {1e-19}.x, R0.x' % (CX, CY, CX, CY),
 'fz5 MIN': 'TEX R0.xyw, f[TEX0] tex0\nDP2A R0.x, R0, {%r, %r, 1}, {%r, %r, 1}.z\nMAD R0.w, R0, {255, -126.5}.x, {255, -126.5}.y\nFLR R0.w, R0.w\nEX2 R0.w, R0.w\nMUL R0.y, R0.x, R0.w\nMOV_sat R0.x, R0.y\nMAD R0, R0.y, {1e-19}.x, R0.x' % (CX, CY, CX, CY),
 'fz0 lower limit: 1 TEX': 'TEX R0, f[TEX0] tex0'}
# ---- colour correction: same operations on the same numbers, the three scalar MUL and ADD as vectors, no MOV at the end
K = -1.2998046875; L3 = '{0.29899999499320984, 0.5870000123977661, 0.11400000005960464}'
C_TAIL = '\nMAD.X H0.xyz, H0, {0.96875, 0.015625}.x, {0.96875, 0.015625}.y\nTEX H0.xyz, H0 tex1\nDP3 H0.w, H0, ' + L3
CCT = {
 'cc1 vectors': 'TEX H0.xyz, f[TEX0] tex2\nTEX H1.xyz, f[TEX0] tex0\nMAD.X H0.xyz, H0, {4}.x, H1\nMUL.X H0.xyz, H0, {%r}.x\nEX2.X H1.x, H0.x\nEX2.X H1.y, H0.y\nEX2.X H1.z, H0.z\nADD_sat.X H0.xyz, -H1, {1}.x\nDIVSQ.X H0.x, |H0.x|, H0.x\nDIVSQ.X H0.y, |H0.y|, H0.y\nDIVSQ.X H0.z, |H0.z|, H0.z' % K + C_TAIL,
 'cc2 glow first': 'TEX H1.xyz, f[TEX0] tex0\nTEX H0.xyz, f[TEX0] tex2\nMAD.X H0.xyz, H0, {4}.x, H1\nMUL.X H0.xyz, H0, {%r}.x\nEX2.X H1.x, H0.x\nEX2.X H1.y, H0.y\nEX2.X H1.z, H0.z\nADD_sat.X H0.xyz, -H1, {1}.x\nDIVSQ.X H0.x, |H0.x|, H0.x\nDIVSQ.X H0.y, |H0.y|, H0.y\nDIVSQ.X H0.z, |H0.z|, H0.z' % K + C_TAIL,
 'cc3 EX2 beside DIVSQ': 'TEX H0.xyz, f[TEX0] tex2\nTEX H1.xyz, f[TEX0] tex0\nMAD.X H0.xyz, H0, {4}.x, H1\nMUL.X H0.xyz, H0, {%r}.x\nEX2.X H1.x, H0.x\nEX2.X H1.y, H0.y\nADD_sat.X H0.xy, -H1, {1}.x\nDIVSQ.X H0.x, |H0.x|, H0.x\nEX2.X H1.z, H0.z\nDIVSQ.X H0.y, |H0.y|, H0.y\nADD_sat.X H0.z, -H1, {1}.x\nDIVSQ.X H0.z, |H0.z|, H0.z' % K + C_TAIL,
 'cc4 two registers': 'TEX H0.xyz, f[TEX0] tex2\nTEX H1.xyz, f[TEX0] tex0\nMAD.X H2.xyz, H0, {4}.x, H1\nMUL.X H2.xyz, H2, {%r}.x\nEX2.X H0.x, H2.x\nEX2.X H0.y, H2.y\nEX2.X H0.z, H2.z\nADD_sat.X H2.xyz, -H0, {1}.x\nDIVSQ.X H0.x, |H2.x|, H2.x\nDIVSQ.X H0.y, |H2.y|, H2.y\nDIVSQ.X H0.z, |H2.z|, H2.z' % K + C_TAIL,
 'cc5 MUL with EX2': 'TEX H0.xyz, f[TEX0] tex2\nTEX H1.xyz, f[TEX0] tex0\nMAD.X H0.xyz, H0, {4}.x, H1\nMUL.X H1.x, H0.x, {%r}.x\nEX2.X H0.x, H1.x\nMUL.X H1.x, H0.y, {%r}.x\nEX2.X H0.y, H1.x\nMUL.X H1.x, H0.z, {%r}.x\nEX2.X H0.z, H1.x\nADD_sat.X H0.xyz, -H0, {1}.x\nDIVSQ.X H0.x, |H0.x|, H0.x\nDIVSQ.X H0.y, |H0.y|, H0.y\nDIVSQ.X H0.z, |H0.z|, H0.z' % (K, K, K) + C_TAIL,
 'cc6 MOV kept': 'TEX H0.xyz, f[TEX0] tex2\nTEX H1.xyz, f[TEX0] tex0\nMAD.X H0.xyz, H0, {4}.x, H1\nMUL.X H0.xyz, H0, {%r}.x\nEX2.X H1.x, H0.x\nEX2.X H1.y, H0.y\nEX2.X H1.z, H0.z\nADD_sat.X H0.xyz, -H1, {1}.x\nDIVSQ.X H0.x, |H0.x|, H0.x\nDIVSQ.X H0.y, |H0.y|, H0.y\nDIVSQ.X H0.z, |H0.z|, H0.z\nMAD.X H0.xyz, H0, {0.96875, 0.015625}.x, {0.96875, 0.015625}.y\nTEX H1.xyz, H0 tex1\nMOV.X H0.xyz, H1\nDP3 H0.w, H1, ' % K + L3,
 'cc0 limit: only the 3 TEX': 'TEX H0.xyz, f[TEX0] tex2\nTEX H1.xyz, f[TEX0] tex0\nMAD.X H0.xyz, H0, {4}.x, H1\nTEX H0, H0 tex1',
 'cc0b limit: 1 TEX': 'TEX H0, f[TEX0] tex2'}
# ---- edge smoothing: same numbers; the offsets built in, both directions in one MAD, minimum as -max(-a, -b), conditions straight from the differences
Z = '{0}.x'
FXA = '''TXL H2.w, f[TEX0].zyxx, {0}.x tex0 @n
ADD.X H2.z, H2.w, {0.001953125}.x
TXL H1.w, f[TEX0].xwxx, {0}.x tex0 @n
ADD.X H1.x, H1.w, -H2.z
TXL H0.w, f[TEX0], {0}.x tex0 @n
MAD.X H4.xy, H0.w, {-1, 1}, H1.x
TXL H3.w, f[TEX0].zwzz, {0}.x tex0 @n
MAD.X H4.zw, H3.w, {1, -1}.xxxy, H4.xxxy
MAX.X H0.x, H0.w, H1.w
MAX.X H0.y, -H0.w, -H1.w
MAX.X H2.x, H2.z, H3.w
MAX.X H2.y, -H2.z, -H3.w
TXL H1, f[TEX1], {0}.x tex0 @n
DP2.X H2.z, H4.zwzz, H4.zwzz
MAX.X H0.xy, H0, H2
DIVSQ.X H4.xy, H4.zwzz, H2.z
MAX.X H0.z, H0.x, H1.w
MAX.X H0.w, H0.y, -H1.w
MIN_x8.X H2.z, |H4.x|, |H4.y|
MOV R4.xy, f[TEX1] @n
DIV.H H4.zw, H4.xxxy, H2.z @m2d
MAD R3, H4.xyxy, {%r, %r, %r, %r}, R4.xyxy
MAD R2, H4.zwzw, {%r, %r, %r, %r}, R4.xyxy
DP3 CC -.z, H0.zwxx, {4, 4, -1}
TXL H6, R3, {0}.x tex0
TXL H7, R3.zwzz, {0}.x tex0
ADD_d2.X H2, H6, H7
TXL H4, R2, {0}.x tex0
TXL H5, R2.zwzz, {0}.x tex0
ADD_d2.X H6, H4, H5
ADD_d2.X H6, H6, H2
MAD CC -.xy, H6.w, {-1, 1}, H0
MOV.X H0, H6
MOV.X H0, H2 (LT.xxxx)
MOV.X H0, H2 (LT.yyyy)
MOV.X H0, H1 (LT.zzzz)''' % (A_, B_, -A_, -B_, C_, D_, -C_, -D_)
# the skip test exactly as the original does it (sum rounded to 16 bit, times 4, then compared with the largest corner)
FXB = FXA.replace('DP3 CC -.z, H0.zwxx, {4, 4, -1}', 'ADD_x4.X H0.w, H0.w, H0.z\nSLT.X CC -.z, H0.w, H0.x').replace('MOV.X H0, H1 (LT.zzzz)', 'MOV.X H0, H1 (NE.zzzz)')
# without built in numbers for the picture size: the interpolated values TEX2.zw and TEX3.zw as in the original
FXC = FXB.replace('MAD R3, H4.xyxy, {%r, %r, %r, %r}, R4.xyxy' % (A_, B_, -A_, -B_), 'MOV R3.zw, f[TEX2] @n\nMAD R3.xy, H4.xyxx, R3.zwzz, R4\nMAD R3.zw, -H4.xxxy, R3, R4.xxxy').replace('MAD R2, H4.zwzw, {%r, %r, %r, %r}, R4.xyxy' % (C_, D_, -C_, -D_), 'MOV R5.zw, f[TEX3] @n\nMAD R5.xy, H4.zwzz, R5.zwzz, R4\nMAD R5.zw, -H4.zwzw, R5, R4.xyxy').replace('TXL H4, R2, {0}.x tex0\nTXL H5, R2.zwzz, {0}.x tex0', 'TXL H4, R5, {0}.x tex0\nTXL H5, R5.zwzz, {0}.x tex0')
notxl = lambda t: re.sub(r'TXL (.*), \{0\}\.x tex0', r'TEX \1 tex0', t)       # the picture has one mip level and no anisotropy: TEX reads the same
FXO = lambda: '\n'.join(text(orig(FX, 880)[:880]))
notxlo = lambda t: re.sub(r'TXL (.*), \{0\.0, 0\.0, 0\.0, 0\.0\}\.x tex0', r'TEX \1 tex0', t)
def new(n):
    """the forms made for the passes of the chip (forms13.py) and other orders of them with the same number of passes (walk.py -> res/var_*.pkl), {name: text or bytes}"""
    import forms13, pickle, os; f = '@BO3@/build/wf2/post/res/var_%s.pkl' % n; V = pickle.load(open(f, 'rb')) if os.path.exists(f) else []; t = getattr(forms13, n); b = asm(t)
    return {n + ' new': t, **{'%s order %d' % (n, i): v for i, (c, v) in enumerate(V) if v != b}}
def FXS(): return {**new('FX13'), 'fxo original': FXO(), 'fxo original, TEX': notxlo(FXO()), 'fxa numbers, short test, TEX': notxl(FXA), 'fxb numbers, exact test': FXB, 'fxb numbers, exact test, TEX': notxl(FXB), 'fxc inputs, exact test, TEX': notxl(FXC)}
def CCS():
    d = {**new('CC8'), **{k: v for k, v in CCT.items() if k[:3] not in ('cc0',)}}; d['cco original'] = '\n'.join(text(orig(CC, 448))); return d
def FZS():
    d = {**new('FZ4'), **{k: v for k, v in FZT.items() if k[:3] != 'fz0'}}; d['fzo original'] = '\n'.join(text(orig(FZ, 320))); return d
FXT = {'fx1 new form': FXA}
def _s(T, a): return [(k, [P(a, t)]) for k, t in T.items()]
def _all():
    """the three places are independent: one variant tests one program in each of them at the same time"""
    L = [_s(FZT, FZ), _s(CCT, CC), _s(FXT, FX)]; n = max(len(x) for x in L); return [(' | '.join(x[i][0] for x in L if i < len(x)), [w for x in L if i < len(x) for w in x[i][1]]) for i in range(n)]
def _forms():
    """first the new forms alone with other numbers of registers, then all forms (one of each place at the same time)"""
    N = [P(FX, new('FX13')['FX13 new']), P(CC, new('CC8')['CC8 new']), P(FZ, new('FZ4')['FZ4 new'])]; o = [('new forms, registers %d %d' % (x, y), N + [head(FX, x), head(CC, y), head(FZ, y)]) for x, y in ((4, 2), (4, 3), (5, 4), (6, 5), (8, 8))]
    L = [_s(FXS(), FX), _s(CCS(), CC), _s(FZS(), FZ)]; n = max(len(x) for x in L); return o + [(' | '.join(x[i][0] for x in L if i < len(x)), [w for x in L if i < len(x) for w in x[i][1]]) for i in range(n)]
def _new(): return [('new', [P(FX, new('FX13')['FX13 new']), P(CC, new('CC8')['CC8 new']), P(FZ, new('FZ4')['FZ4 new']), head(FX, 4), head(CC, 3), head(FZ, 3)])]
SETS = {'forms': _forms, 'new': _new, 'regs': lambda: [('registers %d' % n, ([head(FX, n)] if n > 3 else []) + [head(CC, n), head(FZ, n)]) for n in (3, 4, 5, 6, 8, 10, 14)], 'all1': _all}
