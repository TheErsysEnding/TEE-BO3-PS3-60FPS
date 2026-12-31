"""dec.py walkfile: a finished list as commands: histogram of the methods and, with 'all', every command"""
import sys, collections
W = [tuple(int(x, 16) for x in l.split()) for l in open(sys.argv[1])]; i = 0; C = collections.OrderedDict(); out = []
while i < len(W):
    a, w = W[i]; i += 1
    if (w & 3) == 2: C.setdefault('call', []).append(w); out.append('%x call %x' % (a, 0x30000000 + (w & 0x1ffffffc))); continue
    if w == 0: C.setdefault('nop', []).append(0); continue
    n = w >> 18 & 0x7ff; m = w & 0xfffc; v = [x[1] for x in W[i:i + n]]; i += n; k = '%x%s x%d' % (m, 'n' if w >> 30 & 1 else '', n) if m != 0x1efc else '1efc c%d x%d' % (v[0], n); C.setdefault(k, []).append(v); out.append('%x %s: %s' % (a, k, ' '.join('%x' % x for x in v[:12])))
if len(sys.argv) > 2: print('\n'.join(out))
else:
    for k, v in C.items(): s = {tuple(x) if isinstance(x, list) else x for x in v}; print('%-16s %4d times, %3d different' % (k, len(v), len(s)), (' '.join('%x' % x for x in v[0][:10]) if isinstance(v[0], list) else ' '.join('%x' % (0x30000000 + (x & 0x1ffffffc)) for x in sorted(s)[:12]) if k == 'call' else ''))
