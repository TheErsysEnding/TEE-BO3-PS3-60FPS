"""like hooksim.py, for the version to ship (ship/): the finished hook (machine code out of ship/vpregen.bin, built by partlive) in the memory image of the running game: all original vertex programs are put back in place, then the loader's place 1f34c0 is run for every entry of the pool in its order.
1. all known: every block word for word as on the PC (ship/out.bin). 2. a second pass changes nothing and counts nothing. 3. one figure program with a bone part version 19 does not know: it stays, version 19 sends all figures over the texture, all others are new. 4./5. a figure program with another position / an unknown instruction: stays as version 19 left it, the others new.
6. program blocks that are no blocks (length 0, wrong head, no block at all). Nothing but blocks, work memory, counters, limits and stack may be written. hooksim2.py [fast]      hooksim2.py full = the same out of the complete version 20 (build/patch/zm_t27.elf with 79 parts), the part put into its place there (ship/full/part.json)      hooksim2.py elf=NAME = out of the finished program build/patch/NAME.elf as it is (NAME.parts.json tells the places); tab=FILE out=FILE = other table and the programs it makes (conv2s), figpos=36fb00 = with order's check of the position of every figure program and this normal limit of the command memory"""
import sys, struct, json, time, subprocess; sys.path.insert(0, '@BO3@/src/ppc'); sys.stdout.reconfigure(encoding='utf8', errors='replace'); import ppcrun
D = '@BO3@/build/wf2/attack_vp/'; FAST = 'fast' in sys.argv; FULL = 'full' in sys.argv; opt = lambda k, d=None: next((x[len(k) + 1:] for x in sys.argv if x.startswith(k + '=')), d); ELF = opt('elf'); FP = opt('figpos'); LIM = int(FP or '379b00', 16); LOW = LIM - 0x80
def progs(f):
    d = open(D + f, 'rb').read(); n, = struct.unpack_from('<I', d); k = 4; r = {}
    for _ in range(n): a, nw = struct.unpack_from('<2I', d, k); r[a] = struct.unpack_from('<%dI' % nw, d, k + 8); k += 8 + 4 * nw
    return r
O, V, N = progs('progs.bin'), progs('v19.bin'), progs(opt('out', 'ship/out.bin')); be = lambda w: struct.pack('>%dI' % len(w), *w)
ST, POOL = 0x2c90e40, 0x14f2840
if ELF:
    P = json.load(open('@BO3@/build/patch/%s.parts.json' % ELF))['parts']['vpregen_vpregen']; AT, WK, hook = int(P['at'], 16), int(P['work'], 16), int(P['sym']['vp_hook2'], 16); m = ppcrun.Machine('@BO3@/build/patch/%s.elf' % ELF, snap='@BO3@/logs/snap/r20c'); w0 = m.r32(0x1f34c0); to = 0x1f34c0 + (((w0 & 0x3fffffc) ^ 0x2000000) - 0x2000000)
    part = open(D + 'ship/vpregen.bin', 'rb').read(); T = open(opt('tab', D + 'ship/tab_exact5.bin'), 'rb').read(); tb = int(P['sym']['vp_table'], 16); print('%s: 1f34c0 = %08x -> %x (hook %x), part %x..%x, work memory %x, table = the tested one: %s, size = the tested one: %s' % (ELF, w0, to, hook, AT, AT + P['size'], WK, m.read(tb, len(T)) == T, P['size'] == len(part))); assert to == hook and w0 & 3 == 1 and not any(m.r32(WK, 4)); 
else:
    B = D + ('ship/full/' if FULL else 'ship/'); J = json.load(open(B + ('part.json' if FULL else 'part_vpregen.json'))); part = open(B + 'vpregen.bin', 'rb').read(); AT, WK = int(J['at'], 16), int(J['work'], 16); m = ppcrun.Machine('@BO3@/build/patch/zm_t27.elf' if FULL else '@BO3@/build/bo3zm19s.elf', snap='@BO3@/logs/snap/r20c')
    nm = {l.split()[2]: int(l.split()[0], 16) for l in subprocess.run(['@SDK@/cell/host-win32/ppu/bin/ppu-lv2-nm.exe', B + 'vpregen.elf'], capture_output=True, text=True).stdout.splitlines() if len(l.split()) == 3}; hook = nm['vp_hook2']
    w0 = m.r32(0x1f34c0); print('1f34c0 before: %08x -> %x; hook now %x, part %x..%x, work memory %x (%s before)' % (w0, 0x1f34c0 + (((w0 & 0x3fffffc) ^ 0x2000000) - 0x2000000), hook, AT, AT + len(part), WK, 'zero' if not any(m.r32(WK, 4)) else 'NOT ZERO')); assert FULL or w0 == 0x48bd0241
    if FULL: P = json.load(open('@BO3@/build/patch/zm_t27.parts.json'))['parts']['vpregen_vpregen']; assert int(P['at'], 16) == AT and int(P['work'], 16) == WK and P['size'] >= len(part)
    assert not any(m.r32(WK, 4)); m.write(AT, part); m.w32(0x1f34c0, 0x48000001 | (hook - 0x1f34c0) & 0x3fffffc)
m.hook(0x4094f0, ret=0, args=2, name='4094f0')
e = m.r32(POOL, 6); free = set(); f = e[5]
while f: free.add(f); f = m.r32(f)
recs = [e[0] + 16 * i for i in range(e[2]) if e[0] + 16 * i not in free]; blk = {x: m.r32(x + 4) + 16 for x in recs}; print('pool', ['%x' % x for x in e], len(recs), 'entries')
assert all(b in O for b in blk.values())
def reset(over={}, st=(0, 0, 0, 0)):
    for a, w in O.items(): m.write(a, be(over.get(a, w)))
    m.w32(WK, *[0] * 4); m.w32(ST, *st); m.w32(0x1b7e508, LIM); m.w32(0x2552460, LIM); m.flush()
stack = m.stack; maxn = total = 0
def load(x):
    global maxn, total
    r = m.call(hook, x + 8, x, limit=20000000); assert r.stop == 'ret', (r, '%x' % x); assert not r.abi, r.abi; maxn = max(maxn, r.n); total += r.n; assert [tuple(q) for q in r.ext] == [(0x4094f0, (x + 8, x))], r.ext; return r
def check(want, text, skip=()):
    bad = [a for x, a in blk.items() if a not in skip and m.read(a, 4 * len(O[a])) != be(want(a))]; print('  %-70s %s' % (text, 'every word as on the PC' if not bad else 'DIFFERENT: %d %s' % (len(bad), ['%x' % a for a in bad[:4]]))); return not bad
state = lambda: 'counters %s, version 19 %s, limits %x %x' % (m.r32(WK, 4), m.r32(ST, 4), m.r32(0x1b7e508), m.r32(0x2552460))
reset(); maxn = total = 0
for x in recs: load(x)
assert m.r32(0x1b7e508) == LIM == m.r32(0x2552460), 'the limit was lowered although all programs are known'
print('1. all programs known: %d calls, instructions: longest %d, all %d; %s' % (len(recs), maxn, total, state())); ok = check(lambda a: N[a], 'new programs')
for x in recs: load(x)
print('2. second pass over the same blocks: %s' % state()); ok &= check(lambda a: N[a], 'still the same')
figs = [x for x in recs if V[blk[x]][5] >> 27 == 17 and N[blk[x]] != V[blk[x]]]; print('   new figure programs in the pool:', len(figs)); bad = blk[figs[len(figs) // 2]]; w = list(O[bad]); w[4 + 4 * 20 + 2 + 1] ^= 1 << 13; reset({bad: tuple(w)})
for x in recs: load(x)
print('3. one unknown bone part (%x): %s' % (bad, state())); ok &= check(lambda a: N[a], 'all others new', {bad}); s3 = m.read(bad, 4 * len(w)) == be(w); print('   the unknown one itself unchanged:', s3); ok &= s3 and m.r32(0x1b7e508) == LOW and m.r32(0x2552460) == LOW
def places(w):
    i = 3; P = []
    while w[i] & 0x3ffff == 0xb80: P += [i + 1 + 4 * j for j in range((w[i] >> 18) // 4)]; i += 1 + (w[i] >> 18)
    return P
def change(a, how):
    w = list(O[a])
    if how == 'tex':                                                           # another formula of one output, the position stays: the last instruction that writes an output other than the position (31 = none, 0 = position) gets "saturate"
        for p in reversed(places(w)):
            if w[p + 3] >> 2 & 31 not in (0, 31) and w[p] >> 30 & 1 and not w[p] >> 26 & 1 and not w[p + 1] >> 27: w[p] |= 1 << 26; return tuple(w)
        return None
    for p in places(w)[99:-1]:
        if w[p + 1] >> 22 & 31 == 3 and (w[p + 3] >> 13 & 15) == 14 and not w[p + 1] >> 27 and w[p] >> 15 & 63 < 32:
            if how == 'sat': w[p] |= 1 << 26                                   # the last ADD of the old position gets "saturate": another formula
            else: w[p + 1] |= 13 << 27; w[p + 3] = (w[p + 3] & ~(63 << 7 | 15 << 17)) | 9 << 7 | 8 << 17      # a second calculation (LG2) in the same instruction: a form nobody knows
            return tuple(w)
a4 = next(blk[x] for x in figs[5:] if change(blk[x], 'sat')); x4 = next(x for x in recs if blk[x] == a4)
for how, txt in (('sat', '4. one figure program with another position (%x)' % a4), ('dual', '5. the same program with an unknown instruction'), ('tex', '5b. the same program with another texture coordinate, position as always')):
    o = change(a4, how); reset({a4: o}); r = m.call(0xdc3700, x4 + 8, x4, limit=20000000); assert r.stop == 'ret'; v = m.read(a4, 4 * len(o)); assert v != be(o); reset({a4: o})      # v = what version 19 alone makes of it
    for x in recs: load(x)
    print('%s: %s' % (txt, state())); ok &= check(lambda a: N[a], 'all others new', {a4})
    s = m.read(a4, 4 * len(o)) == v; l = m.r32(0x1b7e508), m.r32(0x2552460); lw = LOW if FP and how != 'tex' else LIM; print('   itself exactly as version 19 left it: %s; limit %x %x, wanted %x' % (s, *l, lw)); ok &= s and l == (lw, lw)
# broken blocks: nothing may be written, no endless loop
reset(); x = recs[7]; a = blk[x]; h = m.read(a - 16, 16); w0 = O[a]; cases = {'length 0': (h[:10] + b'\0\0' + h[12:], w0), 'length 65535': (h[:10] + b'\xff\xff' + h[12:], w0), 'head byte 0': (b'\0' + h[1:], w0), 'all words 0': (h, [0] * len(w0)), 'all words ffffffff': (h, [0xffffffff] * len(w0)), 'length 13': (h[:10] + b'\0\x0d' + h[12:], w0), 'words behind the head missing (first group longer than the block)': (h, [w0[0], 0, 0, 0x7fc << 18 | 0xb80] + list(w0[4:]))}
for t, (hh, w) in cases.items():
    reset(); m.write(a - 16, hh); m.write(a, be(w)); m.flush(); s0 = m.r32(WK, 4); n0 = 0
    r = load(x); same = m.read(a, 4 * len(w)) == be(w) and m.read(a - 16, 16) == hh; print('6. %-66s %6d instructions, block unchanged: %s, counters %s, version 19 %s' % (t, r.n, same, m.r32(WK, 4), m.r32(ST, 4))); ok &= same
m.write(a - 16, h); p0 = m.r32(x + 4); reset(); m.w32(x + 4, 0); m.flush(); r = load(x); print('6. %-66s %6d instructions' % ('program pointer 0', r.n)); m.w32(x + 4, p0)
# which memory is written, how deep is the stack
reset(); m.write(stack[0], b'\xfb' * (stack[1] - stack[0])); m.flush()
for x in recs: load(x)
R = sorted((a, a + 4 * len(w)) for a, w in O.items()) + [(WK, WK + 16), (ST, ST + 16), (0x1b7e508, 0x1b7e50c), (0x2552460, 0x2552464)]; ch = m.changed(); out = []; cnt = 0
for c in ch:
    a, n = (c, 1) if isinstance(c, int) else (c[0], len(c[1]) if isinstance(c[1], bytes) else c[1] if isinstance(c[1], int) and c[1] < 1 << 20 else 1); cnt += 1
    if not any(x <= a and a + n <= y for x, y in R): out.append('%x+%x' % (a, n))
g = m.read(stack[0], stack[1] - stack[0]); before = len(g) - len(g.lstrip(b'\xfb'))
print('changed places %d, first %s; outside of blocks, work memory, counters, limits: %s' % (cnt, str(ch[0])[:60], out[:10] or 'nothing')); ok &= not out and cnt > 60; print('stack: %d bytes below the place in the loader' % (stack[1] - stack[0] - before))
if not FAST:
    for model in ('alone', 'game'):
        reset(); m.flush(); m.option('mode', 2)
        try: m.costmodel(model)
        except Exception as x: pass
        m.option('coldcache'); cy = one = 0
        for x in recs: r = m.call(hook, x + 8, x, limit=20000000); cy += r.cyc; one = max(one, r.cyc)
        print('time (cost model of the PPU "%s", 3.2 GHz): all programs %.1f ms, longest %.2f ms' % (model, cy / 3.2e6, one / 3.2e6)); m.option('mode', 0)
print('ALL RIGHT' if ok else 'SOMETHING IS DIFFERENT'); m.close()
