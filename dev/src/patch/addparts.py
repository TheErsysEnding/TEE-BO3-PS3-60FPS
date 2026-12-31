"""addparts.py in.elf out.elf config.json[:part,part] ... [at=hex] [direct]     Second step of the patcher (behind mkpatch.py): adds finished parts for good.
The configs are the ones partlive.py loads into the running game: {"parts": {name: {"files", "defs", "zero", "places", "final": {"SWITCH": value}}}}.
Code goes behind the program (or to at=, e.g. the room of the moved SPE programs), work memory (zero at the start) behind the data. A switch named in "final" becomes a constant in front of the code of its part:
the plugin can still change it with "code address value". Every place is compared with its old word first."""
import sys, os, struct, json; import numpy as np; sys.stdout.reconfigure(encoding='utf8', errors='replace'); A = sys.argv[1:]; sys.path[:0] = ['@BO3@/src', '@BO3@/src/layout']
def direct(f, *R):
    """Calls and jumps to a place that only holds "b new code" (new code in one of the ranges R = (lo, hi), ...) go straight to the new code: saves one jump and the cold line at the old place. Function descriptors as well. Changes nothing else."""
    from cfg import CFG, ORIG; G = CFG(ORIG); f = bytearray(f); W = np.frombuffer(bytes(f[:G.lim - 0x10000]), '>u4').astype(np.int64); sx = lambda x: ((x & 0x3fffffc) ^ 0x2000000) - 0x2000000; a = np.arange(len(W)) * 4 + 0x10000
    J = (W >> 26 == 18) & (W & 2 == 0); t = a + sx(W); I = sum((t >= lo) & (t < hi) for lo, hi in R) > 0; go = {int(x): int(y) for x, y in zip(a[J & (W & 1 == 0) & I], t[J & (W & 1 == 0) & I])}; n = {}
    for x, y in zip(a[J & (G.cls[:len(W)] == 1)].tolist(), t[J & (G.cls[:len(W)] == 1)].tolist()):
        if y in go and x not in go: v = int(W[(x - 0x10000) >> 2]) & 0xfc000003 | (go[y] - x) & 0x3fffffc; assert x + sx(v) == go[y]; struct.pack_into('>I', f, x - 0x10000, v); n.setdefault(y, []).append(x)
    p1 = struct.unpack_from('>IIQQQQQQ', f, struct.unpack_from('>Q', f, 32)[0] + 56); d = 0
    for q in range(0xdd40d0, 0xdd40d0 + 0x15d90, 8):
        o = q - p1[3] + p1[2]; v = struct.unpack_from('>I', f, o)[0]
        if v in go: struct.pack_into('>I', f, o, go[v]); d += 1
    print('%d calls of %d replaced places lead straight into the new code, %d function descriptors' % (sum(map(len, n.values())), len(n), d)); return bytes(f), n
def add(f, configs, at=None, moved=None):
    """moved = (lo, hi, delta): the SPE programs of lo..hi lie at + delta now, places inside them follow"""
    os.environ.setdefault('BUILD', 'bo3zm19s'); sys.argv = ['x', '@BO3@/build/patch/x']; import partlive as PL; f = bytearray(f); phoff, = struct.unpack_from('>Q', f, 32); p0, p1 = [list(struct.unpack_from('>IIQQQQQQ', f, phoff + 56 * i)) for i in range(2)]
    assert p0[3] == 0x10000 and p1[3] == 0xdd0000, 'another program'; o = lambda a: a - p0[3] + p0[2]; from seg import off as anywhere; behind = at is None; at = at or (p0[3] + p0[5] + 127 & ~127); wk = p1[3] + p1[6] + 127 & ~127; first, w0 = at, wk; seen = {}; J = {}
    for name in configs:
        path, _, only = name.partition(':') if name[1:2] != ':' else (name[:2] + name[2:].partition(':')[0], '', name[2:].partition(':')[2]); C = json.load(open(path))
        for n, p in C['parts'].items():
            if only and n not in only.split(','): continue
            fin = p.get('final', {}); at = at + 127 & ~127; K = at; code = b''.join(struct.pack('>I', int(str(v), 0)) for v in fin.values()); defs = {k: K + 4 * i for i, k in enumerate(fin)}; sym = {}; work = None
            for k, v in p.get('defs', {}).items():
                if k in defs: continue
                if isinstance(v, str) and v.startswith('work'): work = wk; defs[k] = wk + int(v.split('+')[1], 0)
                else: defs[k] = int(v, 0) if isinstance(v, str) else v
            assert work or p.get('zero', 0) <= 32 or not fin, '%s: %d bytes of work memory, but its name %s became a constant in the program (the part would write over its own code)' % (n, p.get('zero', 0), list(fin))
            if work: wk = wk + p['zero'] + 127 & ~127
            if p['files']:
                if code: code += bytes(-len(code) % 128)
                b, sym = PL.build(n, p['files'], defs, at + len(code)); code += b
            assert not any(f[o(at):o(at) + len(code)]) or not behind, 'no free room at %x' % at; f[o(at):o(at) + len(code)] = code
            for a, old, new in p['places']:
                a = int(a, 16); a += moved[2] if moved and moved[0] <= a < moved[1] else 0; at_f = anywhere(f, a); assert at_f is not None, '%s: %x is not in the file' % (n, a); x = struct.unpack_from('>I', f, at_f)[0]; assert a not in seen, '%x is changed by %s and %s' % (a, seen[a], n); assert x == int(old, 16), '%s: at %x stands %08x instead of %s' % (n, a, x, old)
                seen[a] = n; struct.pack_into('>I', f, at_f, PL.word(a, new, sym))
            J[n] = dict(at='%x' % at, size=len(code), switch={k: '%x' % (K + 4 * i) for i, k in enumerate(fin)}, work='%x' % work if work else '', places=len(p['places']), sym={k: '%x' % v for k, v in sym.items() if at <= v < at + len(code)})
            print('%-10s %5d bytes at %x, %2d places %s%s' % (n, len(code), at, len(p['places']), J[n]['switch'], ', work memory %x' % work if work else '')); at += len(code)
    if behind:
        assert at <= p1[3] and p0[2] + (at - p0[3]) <= p1[2], 'too much code: %d bytes over' % (at - p1[3]); struct.pack_into('>QQ', f, phoff + 32, at - p0[3], at - p0[3])
    if wk > w0: struct.pack_into('>Q', f, phoff + 56 + 40, wk - p1[3])
    print('together %d bytes at %x..%x, work memory %x..%x, %d words changed' % (at - first, first, at, w0, wk, len(seen))); return bytes(f), J
if __name__ == '__main__':
    pos = [x for x in A[2:] if x.startswith('at=')]; f, J = add(open(A[0], 'rb').read(), [x for x in A[2:] if not x.startswith('at=') and x != 'direct'], int(pos[0][3:], 16) if pos else None)
    if 'direct' in A: f, _ = direct(f, (0xdc3700, 0xdd0000))
    open(A[1], 'wb').write(f); json.dump(J, open(os.path.splitext(A[1])[0] + '.parts.json', 'w', newline='\n'), indent=1)
