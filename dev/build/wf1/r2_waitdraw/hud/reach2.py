import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/hud'); from reach import *
T = [(0x41d668, 0x41e880, None), (0x41f148, 0x41f43c, None), (0x1ca168, 0x1ca178, None), (0xd1e70, 0xd26cc, None), (0x16dee0, 0x16f42c, None), (0x1e3cf4, 0x1e3d98, 0x1e3e94)]
print('LUI users:', len(L))
import collections
for f, a, b in T:
    w = tail(f, a, b); c = closure(w); hit = [x for x in L if x in c]; ERR = {0x5b0068, 0x512db8}
    print('--- %x after %x: %d calls: %s' % (own(f), a, len(w), ' '.join('%x' % x for x in w)))
    # paths that do not go through the error function 5b0068
    keep = {k: callee.pop(k) for k in list(ERR) if k in callee}; c2 = closure(w); hit2 = [x for x in L if x in c2]; callee.update(keep)
    print('    reachable %d functions, LUI with errors %d, without the error function %d: %s' % (len(c), len(hit), len(hit2), '\n        '.join([path(c2, x) for x in hit2][:14])))
