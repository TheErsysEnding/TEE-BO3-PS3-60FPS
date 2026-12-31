"""dead.py depth|lit: functions of an SPE program that nothing refers to (no branch, no address constant, no data word): possible room"""
import re, sys, struct
NAME = {'depth': 'r_draw_depth', 'lit': 'r_draw_lit'}
p = sys.argv[1]; T = {}; 
for l in open('@BO3@/build/spe/%s.txt' % NAME[p], encoding='utf8', errors='replace'):
    m = re.match(r'\s*([0-9a-f]+):\t(?:[0-9a-f]{2} ){4}\t(\S+)\s*(.*?)\s*(?:#.*)?$', l)
    if m: T[int(m[1], 16)] = (m[2], m[3])
d = open('@BO3@/build/spe/%s.bin' % NAME[p], 'rb').read(); A = sorted(T); ref = {}
def add(t, a): ref.setdefault(t, []).append(a)
for a in A:
    o, x = T[a]
    for v in re.findall(r'0x[0-9a-f]+|(?<![\w$])-?\d{3,}\b', x):
        v = int(v, 0); add(v, a); add(v - 0x4000, a)
for i in range(0, len(d) - 3, 4):
    v = struct.unpack_from('>I', d, i)[0]
    if v < 0x4000 + len(d): add(v, -i - 1); add(v - 0x4000, -i - 1)
# reachable code: from every referenced start; a function = from a start to the next unconditional end
end = lambda o, x: o in ('bi', 'br', 'bra', 'iret', 'stop')
starts = [A[0]] + [b for a, b in zip(A, A[1:]) if end(*T[a])]
# straight blocks that begin behind an unconditional end and are never the target of anything from outside of the block
blk = []
for i, s in enumerate(starts):
    e = starts[i + 1] if i + 1 < len(starts) else A[-1] + 4
    blk.append((s, e))
live = lambda s, e: any(any(not (s <= abs(q) < e) or q < 0 for q in ref.get(t, [])) for t in range(s, e, 4))
out = []
for s, e in blk:
    k = [x for x in range(s, e, 4) if T.get(x, ('nop',))[0] not in ('nop', 'lnop')]
    if k and not live(s, e): out.append((s, e))
# join neighbours
J = []
for s, e in out:
    if J and J[-1][1] == s: J[-1][1] = e
    else: J.append([s, e])
print(p, 'blocks without any reference from outside:', len(J)); 
for s, e in sorted(J, key=lambda t: t[0] - t[1])[:20]: print('  %x..%x %d words' % (s, e, (e - s) // 4), T[s])
