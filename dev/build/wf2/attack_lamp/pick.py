"""pick.py snap list [n]: the words for the dependency test of a long list: everything out of the picture block, and of every kind of structure (place in the job, size) the first n different ones"""
import sys, re, collections
sn, t = sys.argv[1], int(sys.argv[2]); N = int(sys.argv[3]) if len(sys.argv) > 3 else 8; FB = {'r20': 0x1997400, 'fire': 0x1a8ac80}[sn]; C = collections.Counter(); W = []; S = set(); done = set()
for l in open('@BO3@/build/wf2/sim/lamp/out/%s_%d.txt' % (sn, t)):
    q = re.match(r'(0x[0-9a-f]+): MFC ([0-9a-f]+) ls ([0-9a-f]+) ea ([0-9a-f]+) n ([0-9a-f]+)', l)
    if not q: continue
    pc, c, ls, ea, n = (int(x, 16) for x in q.groups())
    if c & 0xf0 != 0x40 or not n or (ea, n) in done: continue
    done.add((ea, n)); pic = FB <= ea < FB + 0xf3880
    if not pic:
        if ea < 0x3000000 and n >= 512: continue       # tables of the program: known from list 28
        C[pc, n] += 1
        if C[pc, n] > N: continue
    for a in range(ea & ~3, ea + n, 4):
        if a not in S: S.add(a); W.append(a)
open('dep/only_%s_%d.txt' % (sn, t), 'w', newline='\n').write('\n'.join('%x' % a for a in W) + '\n'); print(sn, t, len(W), 'words')
