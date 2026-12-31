"""reach.py: can the code that the main thread runs between 41e880 (HUD job is given to the helper) and 1e3e94 (HUD must be finished) call into the HUD (LUI)?  static call graph"""
import sys, bisect, collections; sys.path.insert(0, '@BO3@/src'); sys.argv = ['x']; from strref import *
S = e.starts; W = e.W; B = e.B; callee = collections.defaultdict(set); site = collections.defaultdict(list)
for i, w in enumerate(W):
    if w >> 26 == 18:
        a = B + 4 * i; d = ((w & 0x3fffffc) ^ 0x2000000) - 0x2000000; t = d if w & 2 else a + d
        if B <= t < B + 4 * len(W):
            f = own(a); g = own(t)
            if (w & 1) or g != f: callee[f].add(g); site[f].append((a, g))
print('functions with calls', len(callee))
def closure(F):
    seen = {}; q = collections.deque((f, None) for f in F)
    while q:
        f, p = q.popleft()
        if f in seen: continue
        seen[f] = p
        for g in callee.get(f, ()):
            if g not in seen: q.append((g, f))
    return seen
def path(seen, f):
    o = [f]
    while seen[f] is not None: f = seen[f]; o.append(f)
    return ' < '.join('%x' % x for x in o)
# LUI: who uses the pointer to the menu system e3e160
L = sorted({own(a) for a in refs(0xe3e160)}); print('functions that use e3e160 (%d):' % len(L), ' '.join('%x' % f for f in L))
hud = closure([0x53e8f8, 0x53deb4, 0x53d948])
# code of the window: calls behind a given address in the functions on the stack
def tail(f, a, b=None):
    f = own(f); return [g for x, g in site[f] if x > a and (b is None or x < b)]
stackf = [(0x41e880, None), (0x1e3cf4, 0x1e3e94)]
if __name__ == '__main__':
    win = tail(0x41d668, 0x41e880); print('41d668 rest:', len(set(win)))
    c = closure(win); hit = [f for f in L if f in c]; print('from the rest of 41d668: %d functions reachable, of these LUI: %s' % (len(c), [path(c, f) for f in hit][:20]))
    print('callers of 41d668:', ['%x in %x' % (x, own(x)) for x in e.calls.get(0x41d668, [])])
