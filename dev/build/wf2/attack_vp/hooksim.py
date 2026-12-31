"""runs the finished hook (machine code out of new/vpregen.bin, built by partlive) in the memory of the running game: all original vertex programs are put back in place, then the loader's place 1f34c0 is run for every entry of the pool in its order.
hooksim.py FORM [fast]: 1. all known: every block word for word as on the PC (new/out_FORM.bin). 2. a second pass changes nothing and counts nothing. 3. one figure program with a bone part version 19 does not know in the middle of the loading: all figures end in the old order (new/old_FORM.bin).
4. a figure program whose position cannot be found: the same. 5. a map with other programs after that. Nothing but blocks, work memory, counters, limits and stack may be written."""
import sys, struct, json, time; sys.path.insert(0, '@BO3@/src/ppc'); sys.stdout.reconfigure(encoding='utf8', errors='replace'); import ppcrun
D = '@BO3@/build/wf2/attack_vp/'; F = sys.argv[1]; FAST = 'fast' in sys.argv
def progs(f):
    d = open(D + f, 'rb').read(); n, = struct.unpack_from('<I', d); k = 4; r = {}
    for _ in range(n): a, nw = struct.unpack_from('<2I', d, k); r[a] = struct.unpack_from('<%dI' % nw, d, k + 8); k += 8 + 4 * nw
    return r
O, V, N, L = progs('progs.bin'), progs('v19.bin'), progs('new/out_%s.bin' % F), progs('new/old_%s.bin' % F); be = lambda w: struct.pack('>%dI' % len(w), *w)
m = ppcrun.Machine('@BO3@/build/bo3zm19s.elf', snap='@BO3@/logs/snap/r20c'); part = open(D + 'new/vpregen.bin', 'rb').read(); AT, WK, ST, POOL = 0xd51000, 0x2c98800, 0x2c90e40, 0x14f2840
import subprocess
nm = {l.split()[2]: int(l.split()[0], 16) for l in subprocess.run(['@SDK@/cell/host-win32/ppu/bin/ppu-lv2-nm.exe', D + 'new/vpregen.elf'], capture_output=True, text=True).stdout.splitlines() if len(l.split()) == 3}; hook = nm['vp_hook2']
assert m.r32(0x1f34c0) == 0x48bd0241; m.write(AT, part); m.w32(0x1f34c0, 0x48000001 | (hook - 0x1f34c0) & 0x3fffffc); m.hook(0x4094f0, ret=0, args=2, name='4094f0')
e = m.r32(POOL, 6); free = set(); f = e[5]
while f: free.add(f); f = m.r32(f)
recs = [e[0] + 16 * i for i in range(e[2]) if e[0] + 16 * i not in free]; blk = {x: m.r32(x + 4) + 16 for x in recs}; print('pool', ['%x' % x for x in e], len(recs), 'entries')
assert all(b in O for b in blk.values())
def reset(over={}):
    for a, w in O.items(): m.write(a, be(over.get(a, w)))
    m.w32(WK, *[0] * 8); m.w32(ST, 0, 0, 0, 0); m.w32(0x1b7e508, 0x379b00); m.w32(0x2552460, 0x379b00); m.flush()
stack = m.stack; maxn = 0; total = 0; deep = 1 << 40; tm = 0
def load(x, what=''):
    """the place in the loader: r3 = record + 8, r4 = record"""
    global maxn, total, deep
    r = m.call(hook, x + 8, x, limit=20000000); assert r.stop == 'ret', (r, '%x' % x); assert not r.abi, r.abi; maxn = max(maxn, r.n); total += r.n; n4 = [q for q in r.ext if '4094f0' in str(q)]
    return r
def writes(ok):
    for a, b in m.changed() if hasattr(m, 'changed') else []:
        pass
def check(want, text, skip=()):
    bad = [a for x, a in blk.items() if a not in skip and m.read(a, 4 * len(O[a])) != be(want(a))]; print('  %-70s %s' % (text, 'every word as on the PC' if not bad else 'DIFFERENT: %d %s' % (len(bad), ['%x' % a for a in bad[:4]]))); return not bad
# ---- which memory does one call write?
reset(); r = load(recs[0]); ch = m.changed(); print('changed areas of one call:', [(hex(a) if isinstance(a, int) else a) for a in (ch if isinstance(ch, dict) else [c[0] if isinstance(c, (tuple, list)) else c for c in ch])][:12])
# 1
reset(); maxn = total = 0; t0 = time.time(); cost = {}
for x in recs: q = load(x); cost[blk[x]] = q.n
print('1. all programs known: %d calls, instructions: longest %d, all %d (%.1f s here); counters %s, version 19 %s, limits %x %x' % (len(recs), maxn, total, time.time() - t0, m.r32(WK, 8), m.r32(ST, 4), m.r32(0x1b7e508), m.r32(0x2552460))); ok = check(lambda a: N[a], 'new programs')
# 2
c0 = m.r32(WK, 8), m.r32(ST, 4)
for x in recs: load(x)
print('2. second pass over the same blocks: counters %s, version 19 %s' % (m.r32(WK, 8), m.r32(ST, 4))); ok &= check(lambda a: N[a], 'still the same')
# 3: v19 does not know the bone part of one program (one constant number changed)
figs = [x for x in recs if V[blk[x]][5] >> 27 == 17 and N[blk[x]] != V[blk[x]]]; print('   figure programs with a switch in the pool:', len(figs)); bad = blk[figs[len(figs) // 2]]; w = list(O[bad]); w[4 + 4 * 20 + 2 + 1] ^= 1 << 13; reset({bad: tuple(w)})
for x in recs: load(x)
print('3. one unknown bone part (%x): counters %s, version 19 %s, limits %x %x' % (bad, m.r32(WK, 8), m.r32(ST, 4), m.r32(0x1b7e508), m.r32(0x2552460))); ok &= check(lambda a: L[a], 'all figures in the old order', {bad}); print('   the unknown one itself unchanged:', m.read(bad, 4 * len(w)) == be(w))
def places(w):
    i = 3; P = []
    while w[i] & 0x3ffff == 0xb80: P += [i + 1 + 4 * j for j in range((w[i] >> 18) // 4)]; i += 1 + (w[i] >> 18)
    return P
def change(a, how):
    w = list(O[a])
    for p in places(w)[99:-1]:
        if w[p + 1] >> 22 & 31 == 3 and (w[p + 3] >> 13 & 15) == 14 and not w[p + 1] >> 27 and w[p] >> 15 & 63 < 32:
            if how == 'sat': w[p] |= 1 << 26                                   # the last ADD of the old position gets "saturate": another formula
            else: w[p + 1] |= 13 << 27; w[p + 3] = (w[p + 3] & ~(63 << 7 | 15 << 17)) | 9 << 7 | 8 << 17      # a second calculation (LG2) in the same instruction: a form nobody knows
            return tuple(w)
def run(over, what, want, skip, st=(0, 0, 0, 0), order=None):
    global maxn, total
    reset(over); m.w32(ST, *st); m.flush(); maxn = total = 0
    for x in order or recs: load(x)
    print('%s: counters %s, version 19 %s, limits %x' % (what, m.r32(WK, 8), m.r32(ST, 4), m.r32(0x1b7e508))); return check(want, '', skip)
a4 = next(blk[x] for x in figs[5:] if change(blk[x], 'sat'))
ok &= run({a4: change(a4, 'sat')}, '4. one figure program with another position (%x): stays as it is, does not concern the others' % a4, lambda a: N[a], {a4}); print('   itself as version 19 left it:', sum(x != y for x, y in zip(struct.unpack('>%dI' % len(O[a4]), m.read(a4, 4 * len(O[a4]))), V[a4])), 'word different (the changed one)')
ok &= run({a4: change(a4, 'dual')}, '5. the same program with an unknown instruction: nobody can say, all figures old', lambda a: L[a], {a4})
last = [x for x in recs if blk[x] != a4] + [x for x in recs if blk[x] == a4]; first = last[-1:] + last[:-1]
ok &= run({a4: change(a4, 'dual')}, '6. the unknown one comes last', lambda a: L[a], {a4}, order=last)
ok &= run({a4: change(a4, 'dual')}, '7. the unknown one comes first', lambda a: L[a], {a4}, order=first)
ok &= run({}, '8. version 19 had an unknown bone part before (an earlier map)', lambda a: L[a], set(), st=(0, 0, 1, 0))
# which memory is written in all these runs: the case with most work (all programs, then the switch), changes counted from the start state
reset({a4: change(a4, 'dual')}); m.write(stack[0], b'\xfb' * (stack[1] - stack[0])); m.flush()
for x in last: load(x)
R = sorted((a, a + 4 * len(w)) for a, w in O.items()) + [(WK, WK + 32), (ST, ST + 16), (0x1b7e508, 0x1b7e50c), (0x2552460, 0x2552464)]; ch = m.changed(); out = []; cnt = 0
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
