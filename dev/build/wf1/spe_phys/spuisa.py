"""spuisa.py: the instruction set of the SPE: decode, encode with other registers, text, pipe and latency.
D = dec(word) -> Ins: op, fmt, rt, ra, rb, rc (register numbers or None), imm (signed or plain value), src (registers read), dst (register written or None), pipe (0 even, 1 odd), lat"""
import struct
RRR = {0b1000: 'selb', 0b1011: 'shufb', 0b1100: 'mpya', 0b1101: 'fnms', 0b1110: 'fma', 0b1111: 'fms'}
RI18 = {0b0100001: 'ila', 0b0001000: 'hbra', 0b0001001: 'hbrr'}
RI10 = {0b00100100: 'stqd', 0b00110100: 'lqd', 0b00011101: 'ahi', 0b00011100: 'ai', 0b00001101: 'sfhi', 0b00001100: 'sfi', 0b00010110: 'andbi', 0b00010101: 'andhi', 0b00010100: 'andi', 0b00000110: 'orbi', 0b00000101: 'orhi', 0b00000100: 'ori', 0b01000110: 'xorbi', 0b01000101: 'xorhi', 0b01000100: 'xori',
    0b01110100: 'mpyi', 0b01110101: 'mpyui', 0b01111111: 'heqi', 0b01001111: 'hgti', 0b01011111: 'hlgti', 0b01111110: 'ceqbi', 0b01111101: 'ceqhi', 0b01111100: 'ceqi', 0b01001110: 'cgtbi', 0b01001101: 'cgthi', 0b01001100: 'cgti', 0b01011110: 'clgtbi', 0b01011101: 'clgthi', 0b01011100: 'clgti'}
RI16 = {0b001100001: 'lqa', 0b001100111: 'lqr', 0b001000001: 'stqa', 0b001000111: 'stqr', 0b010000010: 'ilhu', 0b010000011: 'ilh', 0b010000001: 'il', 0b011000001: 'iohl', 0b001100101: 'fsmbi', 0b001100100: 'br', 0b001100000: 'bra', 0b001100110: 'brsl', 0b001100010: 'brasl',
    0b001000010: 'brnz', 0b001000000: 'brz', 0b001000110: 'brhnz', 0b001000100: 'brhz'}
RI8 = {0b0111011000: 'cflts', 0b0111011001: 'cfltu', 0b0111011010: 'csflt', 0b0111011011: 'cuflt'}
RI7 = {0b00111110100: 'cbd', 0b00111110101: 'chd', 0b00111110110: 'cwd', 0b00111110111: 'cdd', 0b00001111111: 'shlhi', 0b00001111011: 'shli', 0b00111111011: 'shlqbii', 0b00111111111: 'shlqbyi', 0b00001111100: 'rothi', 0b00001111000: 'roti', 0b00111111100: 'rotqbyi', 0b00111111000: 'rotqbii', 0b00001111101: 'rothmi', 0b00001111001: 'rotmi',
    0b00111111101: 'rotqmbyi', 0b00111111001: 'rotqmbii', 0b00001111110: 'rotmahi', 0b00001111010: 'rotmai'}
RR = {0b00111000100: 'lqx', 0b00101000100: 'stqx', 0b00111010100: 'cbx', 0b00111010101: 'chx', 0b00111010110: 'cwx', 0b00111010111: 'cdx', 0b00011001000: 'ah', 0b00011000000: 'a', 0b00001001000: 'sfh', 0b00001000000: 'sf', 0b01101000000: 'addx', 0b00011000010: 'cg', 0b01101000010: 'cgx', 0b01101000001: 'sfx', 0b00001000010: 'bg', 0b01101000011: 'bgx',
    0b01111000100: 'mpy', 0b01111001100: 'mpyu', 0b01111000101: 'mpyh', 0b01111000111: 'mpys', 0b01111000110: 'mpyhh', 0b01111001110: 'mpyhhu', 0b01101000110: 'mpyhha', 0b01101001110: 'mpyhhau', 0b00011010011: 'avgb', 0b00001010011: 'absdb', 0b01001010011: 'sumb', 0b00011000001: 'and', 0b01011000001: 'andc', 0b00001000001: 'or', 0b01011001001: 'orc', 0b01001000001: 'xor', 0b00011001001: 'nand', 0b00001001001: 'nor', 0b01001001001: 'eqv',
    0b00001011111: 'shlh', 0b00001011011: 'shl', 0b00111011011: 'shlqbi', 0b00111011111: 'shlqby', 0b00111001111: 'shlqbybi', 0b00001011100: 'roth', 0b00001011000: 'rot', 0b00111011100: 'rotqby', 0b00111001100: 'rotqbybi', 0b00111011000: 'rotqbi', 0b00001011101: 'rothm', 0b00001011001: 'rotm', 0b00111011101: 'rotqmby', 0b00111001101: 'rotqmbybi', 0b00111011001: 'rotqmbi', 0b00001011110: 'rotmah', 0b00001011010: 'rotma',
    0b01111011000: 'heq', 0b01001011000: 'hgt', 0b01011011000: 'hlgt', 0b01111010000: 'ceqb', 0b01111001000: 'ceqh', 0b01111000000: 'ceq', 0b01001010000: 'cgtb', 0b01001001000: 'cgth', 0b01001000000: 'cgt', 0b01011010000: 'clgtb', 0b01011001000: 'clgth', 0b01011000000: 'clgt',
    0b01011000100: 'fa', 0b01011001100: 'dfa', 0b01011000101: 'fs', 0b01011001101: 'dfs', 0b01011000110: 'fm', 0b01011001110: 'dfm', 0b01101011100: 'dfma', 0b01101011110: 'dfnms', 0b01101011101: 'dfms', 0b01101011111: 'dfnma', 0b01111010100: 'fi', 0b01111000010: 'fceq', 0b01111001010: 'fcmeq', 0b01011000010: 'fcgt', 0b01011001010: 'fcmgt'}
R1 = {0b01010100101: 'clz', 0b01010110100: 'cntb', 0b00110110110: 'fsmb', 0b00110110101: 'fsmh', 0b00110110100: 'fsm', 0b00110110010: 'gbb', 0b00110110001: 'gbh', 0b00110110000: 'gb', 0b01010110110: 'xsbh', 0b01010101110: 'xshw', 0b01010100110: 'xswd', 0b00111110000: 'orx', 0b00110111000: 'frest', 0b00110111001: 'frsqest', 0b01110111001: 'frds', 0b01110111000: 'fesd'}
SP = {0b00110101000: 'bi', 0b00110101010: 'iret', 0b00110101011: 'bisled', 0b00110101001: 'bisl', 0b00100101000: 'biz', 0b00100101001: 'binz', 0b00100101010: 'bihz', 0b00100101011: 'bihnz', 0b00110101100: 'hbr', 0b01110111010: 'fscrwr', 0b01110011000: 'fscrrd', 0b00000000000: 'stop', 0b00101000000: 'stopd', 0b00000000001: 'lnop', 0b01000000001: 'nop', 0b00000000010: 'sync', 0b00000000011: 'dsync',
    0b00000001100: 'mfspr', 0b00100001100: 'mtspr', 0b00000001101: 'rdch', 0b00000001111: 'rchcnt', 0b00100001101: 'wrch'}
OPC = {}
for t, sh, f in ((RRR, 28, 'RRR'), (RI18, 25, 'RI18'), (RI10, 24, 'RI10'), (RI16, 23, 'RI16'), (RI8, 22, 'RI8'), (RI7, 21, 'RI7'), (RR, 21, 'RR'), (R1, 21, 'R1'), (SP, 21, 'SP')):
    for k, v in t.items(): OPC[v] = (k << sh, f)
FP6 = set('fa fs fm fma fnms fms'.split()); FP7 = set('mpy mpyu mpyi mpyui mpyh mpys mpyhh mpyhhu mpya mpyhha mpyhhau cflts cfltu csflt cuflt fi'.split()); WS = set('shlh shlhi shl shli roth rothi rot roti rothm rothmi rotm rotmi rotmah rotmahi rotma rotmai avgb absdb sumb cntb'.split())
FPD = set('dfa dfs dfm dfma dfnms dfms dfnma fesd frds fscrwr fscrrd'.split())
SHUF = set('shufb rotqby rotqbyi rotqbybi rotqbi rotqbii rotqmby rotqmbyi rotqmbybi rotqmbi rotqmbii shlqby shlqbyi shlqbybi shlqbi shlqbii fsm fsmb fsmh fsmbi gb gbh gbb cbd cbx chd chx cwd cwx cdd cdx orx frest frsqest'.split())
LS = set('lqd lqx lqa lqr stqd stqx stqa stqr'.split()); BR = set('br bra brsl brasl brnz brz brhnz brhz bi bisl biz binz bihz bihnz iret bisled'.split()); CH = set('rdch wrch rchcnt mfspr mtspr'.split()); HB = set('hbr hbra hbrr'.split())
LOAD = {'lqd', 'lqx', 'lqa', 'lqr'}; STORE = {'stqd', 'stqx', 'stqa', 'stqr'}; CONDBR = set('brnz brz brhnz brhz biz binz bihz bihnz'.split())
def pipelat(op):
    if op in FP6: return 0, 6
    if op in FP7: return 0, 7
    if op in WS: return 0, 4
    if op in FPD: return 0, 13
    if op in SHUF: return 1, 4
    if op in LS: return 1, 6
    if op in BR: return 1, 4
    if op in CH: return 1, 6
    if op in HB or op in ('lnop', 'dsync', 'sync', 'stop', 'stopd'): return 1, 1
    if op == 'nop': return 0, 1
    return 0, 2
PL = {o: pipelat(o) for o in OPC}
sx = lambda v, n: v - (1 << n) if v >> (n - 1) & 1 else v
class Ins:
    __slots__ = ('w', 'op', 'fmt', 'rt', 'ra', 'rb', 'rc', 'imm', 'src', 'dst', 'pipe', 'lat')
    def __repr__(s): return text(s)
CACHE = {}
def dec(w):
    if w in CACHE: return CACHE[w]
    i = Ins(); i.w = w; i.rt = i.ra = i.rb = i.rc = i.imm = i.dst = None; i.src = (); a, b, c = w & 127, w >> 7 & 127, w >> 14 & 127
    if w >> 28 in RRR: i.op = RRR[w >> 28]; i.fmt = 'RRR'; i.rt = w >> 21 & 127; i.ra, i.rb, i.rc = b, c, a; i.src = (b, c, a); i.dst = i.rt
    elif w >> 25 in RI18:
        i.op = RI18[w >> 25]; i.fmt = 'RI18'
        if i.op == 'ila': i.rt = i.dst = a; i.imm = w >> 7 & 0x3ffff
        else: i.imm = sx(w >> 7 & 0xffff, 16); i.rc = sx((w >> 23 & 3) << 7 | a, 9)                      # rc = distance to the branch in words
    elif w >> 24 in RI10:
        i.op = RI10[w >> 24]; i.fmt = 'RI10'; i.rt, i.ra = a, b; i.imm = sx(w >> 14 & 1023, 10)
        if i.op == 'stqd': i.src = (b, a)
        elif i.op in ('heqi', 'hgti', 'hlgti'): i.src = (b,)
        else: i.src = (b,); i.dst = a
    elif w >> 23 in RI16:
        i.op = RI16[w >> 23]; i.fmt = 'RI16'; i.rt = a; i.imm = w >> 7 & 0xffff
        if i.op in ('br', 'bra'): i.rt = None
        elif i.op in ('stqa', 'stqr', 'brnz', 'brz', 'brhnz', 'brhz'): i.src = (a,)
        elif i.op == 'iohl': i.src = (a,); i.dst = a
        else: i.dst = a
        if i.op in ('il', 'br', 'bra', 'brsl', 'brasl', 'brnz', 'brz', 'brhnz', 'brhz', 'lqa', 'lqr', 'stqa', 'stqr'): i.imm = sx(i.imm, 16)
    elif w >> 22 in RI8: i.op = RI8[w >> 22]; i.fmt = 'RI8'; i.rt, i.ra = a, b; i.imm = w >> 14 & 255; i.src = (b,); i.dst = a
    elif w >> 21 in RI7: i.op = RI7[w >> 21]; i.fmt = 'RI7'; i.rt, i.ra = a, b; i.imm = sx(c, 7); i.src = (b,); i.dst = a
    elif w >> 21 in RR:
        i.op = RR[w >> 21]; i.fmt = 'RR'; i.rt, i.ra, i.rb = a, b, c; i.src = (b, c); i.dst = a
        if i.op == 'stqx': i.src = (b, c, a); i.dst = None
        elif i.op in ('addx', 'sfx', 'cgx', 'bgx', 'mpyhha', 'mpyhhau', 'dfma', 'dfnms', 'dfms', 'dfnma'): i.src = (b, c, a)
        elif i.op in ('heq', 'hgt', 'hlgt'): i.dst = None
    elif w >> 21 in R1: i.op = R1[w >> 21]; i.fmt = 'R1'; i.rt, i.ra = a, b; i.src = (b,); i.dst = a
    elif w >> 21 in SP:
        i.op = SP[w >> 21]; i.fmt = 'SP'
        if i.op in ('bi', 'iret'): i.ra = b; i.src = (b,)
        elif i.op in ('bisl', 'bisled'): i.ra = b; i.rt = i.dst = a; i.src = (b,)
        elif i.op in ('biz', 'binz', 'bihz', 'bihnz'): i.ra = b; i.rt = a; i.src = (a, b)
        elif i.op == 'hbr': i.ra = b; i.src = (b,); i.rc = sx((w >> 14 & 3) << 7 | a, 9); i.imm = w >> 20 & 1
        elif i.op in ('rdch', 'rchcnt', 'mfspr', 'fscrrd'): i.rt = i.dst = a; i.imm = b
        elif i.op in ('wrch', 'mtspr'): i.rt = a; i.src = (a,); i.imm = b
        elif i.op == 'fscrwr': i.ra = b; i.src = (b,)
    else: i.op = 'bad'; i.fmt = 'BAD'; i.pipe, i.lat = 0, 1; CACHE[w] = i; return i
    i.pipe, i.lat = PL[i.op]; CACHE[w] = i; return i
def enc(op, rt=0, ra=0, rb=0, rc=0, imm=0):
    o, f = OPC[op]; rt, ra, rb, rc = rt or 0, ra or 0, rb or 0, rc or 0
    if f == 'RRR': return o | rt << 21 | rb << 14 | ra << 7 | rc
    if f == 'RI18':
        if op == 'ila': assert 0 <= imm < 1 << 18; return o | imm << 7 | rt
        assert -256 <= rc < 256; return o | (rc >> 7 & 3) << 23 | (imm & 0xffff) << 7 | rc & 127
    if f == 'RI10': assert -512 <= imm < 512, (op, imm); return o | (imm & 1023) << 14 | ra << 7 | rt
    if f == 'RI16': assert -32768 <= imm < 65536; return o | (imm & 0xffff) << 7 | rt
    if f == 'RI8': return o | (imm & 255) << 14 | ra << 7 | rt
    if f == 'RI7': return o | (imm & 127) << 14 | ra << 7 | rt
    if f == 'RR': return o | rb << 14 | ra << 7 | rt
    if f == 'R1': return o | ra << 7 | rt
    if op == 'hbr': assert -256 <= rc < 256; return o | (imm & 1) << 20 | (rc >> 7 & 3) << 14 | ra << 7 | rc & 127
    if op in ('rdch', 'rchcnt', 'wrch', 'mfspr', 'mtspr'): return o | imm << 7 | rt
    return o | ra << 7 | rt
def ren(i, m):
    """the same instruction with other registers: m = function old register -> new, m(reg, is_destination)"""
    g = lambda r, d=0: None if r is None else m(r, d)
    f = i.fmt; op = i.op
    if f == 'RRR': return enc(op, g(i.rt, 1), g(i.ra), g(i.rb), g(i.rc))
    d = i.dst is not None
    if f == 'RI18': return enc(op, g(i.rt, 1), imm=i.imm) if op == 'ila' else i.w
    if f == 'RI10': return enc(op, g(i.rt, d) if op not in ('heqi', 'hgti', 'hlgti') else i.rt, g(i.ra), imm=i.imm)
    if f == 'RI16': return enc(op, g(i.rt, d) if i.rt is not None else 0, imm=i.imm)
    if f in ('RI8', 'RI7', 'R1'): return enc(op, g(i.rt, 1), g(i.ra), imm=i.imm or 0)
    if f == 'RR': return enc(op, g(i.rt, d) if op not in ('heq', 'hgt', 'hlgt') else i.rt, g(i.ra), g(i.rb))
    if op == 'hbr': return enc(op, ra=g(i.ra), rc=i.rc, imm=i.imm)
    if op in ('rdch', 'rchcnt', 'mfspr', 'wrch', 'mtspr'): return enc(op, g(i.rt, d), imm=i.imm)
    if op in ('stop', 'stopd', 'lnop', 'nop', 'sync', 'dsync'): return i.w
    return enc(op, g(i.rt, d) if i.rt is not None else 0, g(i.ra) if i.ra is not None else 0)
def target(i, a):
    """address a branch leads to (None for bi)"""
    if i.op in ('br', 'brsl', 'brz', 'brnz', 'brhz', 'brhnz', 'hbrr'): return (a + 4 * i.imm) & 0x3fffc
    if i.op in ('bra', 'brasl', 'hbra'): return 4 * i.imm & 0x3fffc
def lsaddr(i, a):
    if i.op in ('lqr', 'stqr'): return (a + 4 * i.imm) & 0x3fff0
    if i.op in ('lqa', 'stqa'): return 4 * i.imm & 0x3fff0
def text(i, a=None):
    o = i.op; r = lambda x: 'r%d' % x
    if o in ('lnop', 'nop', 'sync', 'dsync', 'stop', 'stopd'): return o
    if o in ('br', 'bra'): return '%s %s' % (o, '%x' % target(i, a) if a is not None else '.%+d' % (4 * i.imm))
    if o in ('brsl', 'brasl', 'brz', 'brnz', 'brhz', 'brhnz'): return '%s %s,%s' % (o, r(i.rt), '%x' % target(i, a) if a is not None else '.%+d' % (4 * i.imm))
    if o in ('hbrr', 'hbra'): return '%s %s,%s' % (o, '%x' % (a + 4 * i.rc) if a is not None else i.rc, '%x' % target(i, a) if a is not None else i.imm)
    if o == 'hbr': return 'hbr %s,%s' % ('%x' % (a + 4 * i.rc) if a is not None else i.rc, r(i.ra)) if not i.imm else 'hbrp'
    if o in ('lqr', 'stqr', 'lqa', 'stqa'): return '%s %s,%s' % (o, r(i.rt), '%x' % lsaddr(i, a) if a is not None else i.imm)
    if o in ('lqd', 'stqd'): return '%s %s,%d(%s)' % (o, r(i.rt), 16 * i.imm, r(i.ra))
    if o in ('cbd', 'chd', 'cwd', 'cdd'): return '%s %s,%d(%s)' % (o, r(i.rt), i.imm, r(i.ra))
    if i.fmt == 'RRR': return '%s %s,%s,%s,%s' % (o, r(i.rt), r(i.ra), r(i.rb), r(i.rc))
    if i.fmt == 'RR': return '%s %s,%s,%s' % (o, r(i.rt), r(i.ra), r(i.rb))
    if i.fmt in ('RI10', 'RI7', 'RI8'): return '%s %s,%s,%d' % (o, r(i.rt), r(i.ra), i.imm)
    if i.fmt == 'R1': return '%s %s,%s' % (o, r(i.rt), r(i.ra))
    if o in ('il', 'ilh', 'ilhu', 'iohl', 'ila', 'fsmbi'): return '%s %s,%x' % (o, r(i.rt), i.imm) if i.imm >= 0 else '%s %s,-%x' % (o, r(i.rt), -i.imm)
    if o in ('bi',): return 'bi %s' % r(i.ra)
    if o in ('rdch', 'rchcnt', 'wrch'): return '%s ch%d,%s' % (o, i.imm, r(i.rt))
    if o in ('bisl', 'biz', 'binz', 'bihz', 'bihnz'): return '%s %s,%s' % (o, r(i.rt), r(i.ra))
    return '%s ?%08x' % (o, i.w)
def words(b): return list(struct.unpack('>%dI' % (len(b) // 4), b[:len(b) & ~3]))
if __name__ == '__main__':                        # check against objdump listings: spuisa.py listing.txt ...
    import sys, re, random
    n = bad = 0; seen = set()
    for f in sys.argv[1:]:
        for l in open(f):
            m = re.match(r'\s*([0-9a-f]+): ((?:[0-9a-f]{2} ){4}) *(\S+)\s*([^#]*)', l)
            if not m: continue
            w = int(m[2].replace(' ', ''), 16); i = dec(w); mn = m[3]; n += 1
            if i.op == 'bad':
                if not mn.startswith('.'): bad += 1; print('not decoded', l.rstrip()[:90])
                continue
            seen.add(i.op)
            if mn == 'hbrp' : mn = 'hbr'
            if i.op != mn and not mn.startswith('.'): bad += 1; print('other name', i.op, l.rstrip()[:90]) if bad < 40 else 0
            rr = [int(x) for x in re.findall(r'\$(\d+)', m[4])]; q = sorted(x for x in (([i.dst] if i.dst is not None else []) + list(i.src)))
            if i.op in ('heqi',): q = q
            if set(rr) != set(q) and not mn.startswith('.') and i.op not in ('rdch', 'wrch', 'rchcnt', 'heqi', 'stopd'): bad += 1; print('registers', q, rr, l.rstrip()[:90]) if bad < 40 else 0
            e = ren(i, lambda r, d: r)
            if e != w and i.op not in ('stop', 'nop', 'lnop'): bad += 1; print('encode %08x' % e, l.rstrip()[:90]) if bad < 40 else 0
    print(n, 'instructions', len(seen), 'kinds', bad, 'bad')
