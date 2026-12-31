"""lst.py prog from to [cols]: part of a listing in columns; branch targets marked"""
import sys, re
n, a, b = sys.argv[1], int(sys.argv[2], 16), int(sys.argv[3], 16); c = int(sys.argv[4]) if len(sys.argv) > 4 else 3
L = []; T = set()
for l in open('@BO3@/build/wf1/spe_draw/spe/%s.s' % n):
    q = l.split(':', 1); x = int(q[0], 16); m = re.search(r'\bbr\w* .*?0x([0-9a-f]+)', q[1])
    if m: T.add(int(m[1], 16))
    if a <= x < b: L.append((x, q[1].strip()[10:]))
R = ['%s%5x %-30s' % ('>' if x in T else ' ', x, t[:30]) for x, t in L]; h = (len(R) + c - 1) // c
for i in range(h): print(' '.join(R[i + k * h] for k in range(c) if i + k * h < len(R)))
