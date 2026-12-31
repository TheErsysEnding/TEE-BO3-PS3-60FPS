"""test of part/cube.S: the whole post-processing function of the game (3d5ae0) runs in the interpreter on the snapshot, before/after; the command lists are compared"""
import sys, struct; sys.path[:0] = ['@BO3@/src/ppc', '@BO3@/build/wf2/post', '@BO3@/src']; sys.argv = ['x']
import ppcrun
import os
P = os.environ.get('PARTDIR', '@BO3@/build/wf2/attack_rep/post2/'); W = 0x2c9d000; AT = 0xd38000
m = ppcrun.Machine(os.environ.get('ELF', '@BO3@/build/bo3zmt35s.elf'), snap='@BO3@/logs/snap/' + os.environ.get('SN', 'r20c')); m.map(0x40100000, 0x100000); m.keep(); g = m.r32(0x1947d00); n = m.r32(g + 0xda2cc - 8); vp = m.r32(g + 0xda2cc) + 2608 * m.r32(g + 0xda2c4)
print('views %x entry %d vp %x params %x size %s' % (g, m.r32(g + 0xda2c4), vp, m.r32(vp + 1884), m.r32(vp + 1908, 4)), 'word 3d488c', '%08x' % m.r32(0x3d488c))
ctx = m.r32(0xa79bd4); c = m.r32(ctx + 160); m.w32(c + 8, 0x30100000); m.w32(c + 4, 0x30180000); m.hook(0xa3b684, ret=0); m.keep()
def run(tag):
    p0 = m.r32(c + 8); r = m.call(0x3d5ae0, vp); p1 = m.r32(c + 8); print(tag, r, 'abi', r.abi, 'commands %x..%x' % (p0, p1), 'counters', m.r32(0x1959528, 2), 'work', m.r32(W, 4) if m.mapped(W) else ''); return m.read(p0, p1 - p0) if p1 > p0 else b''
def cmds(b):
    i = 0; L = []; w = struct.unpack('>%dI' % (len(b) // 4), b)
    while i < len(w):
        h = w[i]
        if h & 0xe0000003 == 0x20000000 or h & 3: L.append((h, ())); i += 1; continue
        k = h >> 18 & 2047; L.append((h, w[i + 1:i + 1 + k])); i += 1 + k
    return L
if __name__ == '__main__':
    a1 = run('first'); a2 = run('second (original)'); m.reset()
    m.map(W, 0x1000); m.write(W, bytes(0x1000)); m.write(AT, open(P + 'cube.bin', 'rb').read()); m.w32(0x3d488c, 0x48000001 | (AT - 0x3d488c) & 0x3fffffc)
    b1 = run('first, patched'); b2 = run('second, patched'); A, B = cmds(a2), cmds(b2); print('same first list', a1 == b1, 'commands', len(A), len(B))
    import difflib
    s = difflib.SequenceMatcher(None, [str(x) for x in A], [str(x) for x in B], autojunk=False)
    for t, i, j, k, l in s.get_opcodes():
        if t != 'equal': print(t, i, j, k, l, [('%x' % x[0], ['%x' % y for y in x[1][:6]]) for x in A[i:j]][:60], '->', [('%x' % x[0], ['%x' % y for y in x[1][:6]]) for x in B[k:l]][:20])
    for q in range(30): run('picture %d' % q) if q % 5 == 0 else m.call(0x3d5ae0, vp)
    print('left out', m.r32(W + 8), 'drawn', m.r32(W + 12)); m.close()
