"""the author's exchange stub (copy in author/): what happens when the part is loaded a second time in the same session, and other wrong programs"""
import sys, struct, json; sys.argv = ['x']; D0 = '@BO3@/build/wf2/attack_post/'; sys.path[:0] = [D0]
import t_fix as F
J = json.load(open(D0 + 'author/part_fixp.json')); W = int(J['work'], 16); S = F.symbols(D0 + 'author/fixp.elf'); C = open(D0 + 'author/fixp.bin', 'rb').read(); print('work', hex(W), 'code', hex(S['fix_fz']), len(C), 'bytes', J['parts']['fixp']['defs'])
t = F.T(C, S); m = t.m; m.map(W & ~0xfff, 0x3000); m.write(W, bytes(2064)); P = F.P
[t.stub(n) for n in P]; print('first draw: game\'s program still there?', {n: t.place(n) == F.OLD[n] for n in P}, 'heads', {n: t.head(n)[:4].hex() for n in P})
v = {n: t.place(n) for n in P}
m.write(W, bytes(2064)); [t.stub(n) for n in P]; print('part loaded again (partlive clears the work memory), one draw: programs changed?', {n: t.place(n) != v[n] for n in P})
m.w32(W, 1); [t.stub(n) for n in P]
for n in P: b = t.place(n); print('switch 1 now: %s: head %s, program %s' % (n, t.head(n)[:4].hex(), 'the game\'s' if b == F.OLD[n] else 'ALL ZERO: no END, the chip runs on and on' if not any(b) else 'other'))
# two changes in the highest bits
m.close(); t = F.T(C, S); m = t.m; m.map(W & ~0xfff, 0x3000); m.write(W, bytes(2064)); b = bytearray(F.OLD['fx']); b[8 * 10] ^= 128; b[8 * 11] ^= 128; m.write(P['fx'][0], bytes(b)); t.stub('fx'); print('another program (highest bit of the 8 byte words 10 and 11 changed):', 'taken for the game\'s program and overwritten' if t.place('fx') != bytes(b) else 'left alone')
# another program with the head word of ours
m.close(); t = F.T(C, S); m = t.m; m.map(W & ~0xfff, 0x3000); m.write(W, bytes(2064)); b = F.OLD['fx']; new = m.r32(S['fix_tab'] + 32 * 3 + 8); m.w32(F.HEAD['fx'], new); t.stub('fx'); d = [i for i in range(0, 880, 4) if t.place('fx')[i:i + 4] != b[i:i + 4]]; print('any other program with the head word %08x: bytes written into it at' % new, d)
m.close()
