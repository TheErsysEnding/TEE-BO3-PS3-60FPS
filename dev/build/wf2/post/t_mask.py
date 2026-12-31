"""test of part/mask.S: the game's own function of the 2D part (3cfb80) runs in the interpreter on command lists of the running game; the command lists for the chip are compared"""
import sys, struct, json, subprocess, difflib; ARG = sys.argv[1:]; sys.argv = ['x']; sys.path[:0] = ['@BO3@/src/ppc', '@BO3@/build/wf2/post']
import ppcrun
P = '@BO3@/build/wf2/post/part/'; J = json.load(open(P + 'part_mask.json')); AT, W = int(J['at'], 16), int(J['work'], 16); code = open(P + 'mask.bin', 'rb').read(); sym = {}
for l in subprocess.run(['@SDK@/cell/host-win32/ppu/bin/ppu-lv2-nm.exe', P + 'mask.elf'], capture_output=True, text=True).stdout.splitlines():
    x = l.split()
    if len(x) == 3: sym[x[2]] = int(x[0], 16)
def cmds(b):
    i = 0; L = []; w = struct.unpack('>%dI' % (len(b) // 4), b)
    while i < len(w):
        h = w[i]
        if h & 0xe0000003 == 0x20000000 or h & 3: L.append((h, ())); i += 1; continue
        k = h >> 18 & 2047; L.append((h, w[i + 1:i + 1 + k])); i += 1 + k
    return L
def machine(sn):
    m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/' + sn); m.map(0x40100000, 0x100000)
    try: m.map(W & ~0xfff, 0x1000)
    except Exception as e: pass
    ctx = m.r32(0xa79bd4); c = m.r32(ctx + 160); m.w32(c + 8, 0x30100000); m.w32(c + 4, 0x30180000); m.hook(0xa3b684, ret=0); m.write(W, bytes(32)); m.keep(); return m, c
def patch(m, on=True):
    m.write(AT, code)
    for x, o, n in J['parts']['mask']['places']:
        x = int(x, 16); assert m.r32(x) in (int(o, 16), 0x48000001 | (sym[n.split()[1]] - x) & 0x3fffffc), (hex(x), hex(m.r32(x))); m.w32(x, 0x48000001 | (sym[n.split()[1]] - x) & 0x3fffffc if on else int(o, 16))
def run(m, c, fn, *a, tag=''):
    p0 = m.r32(c + 8); r = m.call(fn, *a); p1 = m.r32(c + 8); print('  %-26s' % tag, r, 'abi', r.abi, 'words', (p1 - p0) // 4, 'work', m.r32(W, 5)); return m.read(p0, p1 - p0) if p1 > p0 else b'', r
def diff(A, B, show=1):
    A, B = cmds(A), cmds(B); s = difflib.SequenceMatcher(None, [str(x) for x in A], [str(x) for x in B], autojunk=False); n = 0
    for t, i, j, k, l in s.get_opcodes():
        if t != 'equal':
            n += 1
            if show: print('   ', t, i, j, k, l, ' '.join('%x:%s' % (x[0] & 0xfffc, ','.join('%x' % y for y in x[1][:4])) for x in A[i:j])[:1500], '->', ' '.join('%x:%s' % (x[0] & 0xfffc, ','.join('%x' % y for y in x[1][:4])) for x in B[k:l])[:600])
    return n, len(A), len(B)
if __name__ == '__main__':
    import drawcmp
    for sn in ARG or ('fire',):
        m, c = machine(sn); g = m.r32(0x1947d00); base = m.r32(g + 0xda2cc); print(sn, 'views at %x' % base)
        for i in range(4):
            vp = base + 2608 * i; lst = m.r32(vp + 1888)
            if not lst: print(' view', i, 'no list'); continue
            S = {}
            for name, on in (('original', False), ('patched', True)):
                m.reset(); patch(m, on); m.write(W, bytes(32)); G = C0 = None; S[name] = []
                for k in range(2):
                    b, r = run(m, c, 0x3cfb80, vp, tag='view %d %s %d' % (i, name, k + 1)); R, G, C0 = drawcmp.draws(m, b, G or {int(k, 16): v for k, v in json.load(open('@BO3@/build/wf2/post/res/state2d.json')).items()}); S[name].append(R); assert not r.abi and r.stop == 'ret', (r.stop, r.abi)
            for k in range(2): print('   picture', k + 1, *drawcmp.compare(S['original'][k], S['patched'][k]))
        m.close()
