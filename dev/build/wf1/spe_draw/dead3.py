"""dead3.py: code of a drawing program that is not reachable in the ORIGINAL image and not in the image of our build either, with every overlay (code that our own parts load behind it) as a caller.
dead3(prog) -> [(from, to)], T of the build"""
import sys, re, struct, subprocess, json, os; sys.path[:0] = ['@BO3@/build/wf1/spe_draw/sim', '@BO3@/build/wf1/spe_draw']
from dead2 import *; import dead2 as _d2
B_ = '@SDK@/cell/host-win32/spu/bin/spu-lv2-'
def run_(*a):
    r = subprocess.run(a, capture_output=True, text=True, cwd=D); assert r.returncode == 0, r.stderr[-1500:]; return r.stdout
def disasm(b, base, tag):
    """{address: text} in the same form as load(): branches with 0x, registers r0.."""
    f = D + 't/dis_%s' % tag
    if not (os.path.exists(f + '.json') and open(f + '.bin', 'rb').read() == b):
        open(f + '.bin', 'wb').write(b); open(f + '.s', 'w', newline='\n').write('.text\n.globl _start\n_start:\n' + ''.join('.long 0x%08x\n' % w for w in struct.unpack('>%dI' % (len(b) // 4), b[:len(b) & ~3])))
        run_(B_ + 'as.exe', '-o', f + '.o', f + '.s'); run_(B_ + 'ld.exe', '-Ttext', '%#x' % (base - 16), '-o', f + '.elf', f + '.o'); T = {}
        for l in run_(B_ + 'objdump.exe', '-d', f + '.elf').splitlines():
            m = re.match(r'\s*([0-9a-f]+):\s+(?:[0-9a-f]{2} ){4}\s*(.*)$', l)
            if not m: continue
            t = re.sub(r'<.*>', '', m[2]).split('#')[0].strip().replace('\t', ' '); t = re.sub(r'\$sp\b', 'r1', re.sub(r'\$lr\b', 'r0', t)); t = re.sub(r'\$ch(\d+)', r'rch\1', t); t = re.sub(r'\$(\d+)', r'r\1', t)
            g = re.match(r'(br\w*|hbrr|hbra|lqa|stqa|lqr|stqr)\s+(.*)$', t)
            if g: q = [x.strip() for x in g[2].split(',')]; q = [x if re.match(r'r\d+$', x) else '0x' + x for x in q]; t = g[1] + ' ' + ','.join(q)
            if int(m[1], 16) >= base: T[int(m[1], 16)] = t                       # this linker puts 16 bytes of identification in front
        json.dump({'%x' % a: t for a, t in T.items()}, open(f + '.json', 'w', newline='\n'), indent=0)
    return {int(a, 16): t for a, t in json.load(open(f + '.json')).items()}
def mem(elf, a, n):
    from sim import segm
    for v, (f, ms) in segm(elf).items():
        if v <= a < v + ms: return (f + bytes(max(0, ms - len(f))))[a - v:a - v + n]
PB = '@BO3@/build/patch/zm_t%ss.elf'                                                 # overlays of the builds: (elf, main memory, size, local store)
OVER = {'r_draw_depth': [(PB % 35, 0xd3ba80, 0x3200, 0x27000), (PB % 36, 0xd3bb00, 0x3400, 0x27000)], 'r_shaderpatch_ps3': [(PB % 35, 0xdc8400, 0x2220, None)]}
def roots(T, lo, hi, skip=()):
    R = set()
    for a, t in T.items():
        if any(x <= a < y for x, y in skip): continue
        m = re.match(r'(?:br\w*|hbrr|hbra)\s+(?:r\d+,)?(.*)$', t)
        if m:
            for x in re.findall(r'0x([0-9a-f]+)', m[1]):
                if lo <= int(x, 16) & 0x3ffff < hi: R.add(int(x, 16) & 0x3fffc)
        m = re.match(r'(?:ila|il)\s+r\d+,(-?\d+|0x[0-9a-f]+)$', t)
        if m and lo <= int(m[1], 0) < hi and int(m[1], 0) % 4 == 0: R.add(int(m[1], 0))
    return R
def reach(T, b, ce, more=(), skip=()):
    W = [0x4000] + list(more); seen = set()
    for a, t in T.items():
        m = re.match(r'ila\s+r\d+,(0x[0-9a-f]+|\d+)', t)
        if m and not any(x <= a < y for x, y in skip):
            v = int(m[1], 0)
            if 0x4000 <= v < ce and v % 4 == 0: W.append(v)
    for i in range(0, len(b) & ~3, 4):
        v = struct.unpack_from('>I', b, i)[0]
        if 0x4000 <= v < ce and v % 4 == 0: W.append(v)
    while W:
        a = W.pop()
        while a in T and a not in seen:
            seen.add(a); t = T[a]; m = re.match(r'(br\w*|bi\w*)\s+(?:r\d+,)?(?:0x([0-9a-f]+))?', t)
            if m:
                if m[2]: W.append(int(m[2], 16) & 0x3ffff)
                if m[1] in ('br', 'bi', 'bra'): break
            a += 4
    return seen
def dead3(p, tables=True, extra=()):
    b1 = open(D + 'spe/%s.bin' % p, 'rb').read(); b0 = open(D + 'spe/%s.orig.bin' % p, 'rb').read(); b1, b0 = b1[:len(b1) & ~3], b0[:len(b0) & ~3]; T1, T0 = disasm(b1, 0x4000, p), disasm(b0, 0x4000, p + '_o'); ce = max(a for a, t in T0.items() if t.startswith('bi') and not t.startswith('bis')) + 8
    skip = [table(p)] if tables and p in CT else []; more = set(extra)
    for elf, ea, n, at in OVER.get(p, []): V = disasm(mem(elf, ea, n), at or 0x20000, p + '_ov%x' % ea); more |= roots(V, 0x4000, 0x4000 + len(b1)) if at else {v for v in roots(V, 0x4000, 0x4000 + len(b1))}
    seen = reach(T1, b1, ce, more, skip) | reach(T0, b0, ce, (), skip); R = []; s = None
    for a in range(0x4000, ce, 4):
        if a not in seen:
            if T1.get(a, '').split()[:1] in (['nop'], ['lnop']): continue
            if s is None: s = a
            e = a
        elif s is not None: R.append((s, e + 4)); s = None
    if s is not None: R.append((s, e + 4))
    return R, T1, more
if __name__ == '__main__':
    F = json.load(open(D + 't/forb.json'))
    for p in ('r_draw_depth', 'r_draw_lit', 'r_draw_lit_bsp', 'r_draw_lit_static_model', 'r_shaderpatch_ps3'):
        R, T, more = dead3(p); f = {int(x) for x in F.get(p, [])}; old = dead2(p)[0] if p in CT else None
        print(p, 'dead %d bytes%s; called by overlays: %s' % (sum(y - x for x, y in R), '' if old is None else ' (before %d)' % sum(y - x for x, y in old), ' '.join('%x' % x for x in sorted(more)))); print('   ', ' '.join('%x..%x(%d)%s' % (x, y, y - x, '!' if any(x <= q < y for q in f) else '') for x, y in R if y - x >= 48))
