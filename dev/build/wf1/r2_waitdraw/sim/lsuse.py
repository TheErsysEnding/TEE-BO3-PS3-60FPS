import re, sys, os, collections
D = '@BO3@/build/wf1/r2_waitdraw/spe/'
for n in sys.argv[1:]:
    size = os.path.getsize(D + n + '.bin'); end = 0x4000 + size; C = collections.Counter(); raw = open(D + n + '.bin', 'rb').read()
    for l in open(D + n + '.s'):
        a, t = l.split(': ', 1); a = int(a, 16)
        w = int.from_bytes(raw[a - 0x4000:a - 0x3ffc], 'big')
        if w >> 25 == 0x21: v = w >> 7 & 0x3ffff                                       # ila
        elif w >> 23 in (0x61, 0x41): v = (w >> 7 & 0xffff) << 2                       # lqa stqa
        elif w >> 23 in (0x67, 0x47): v = (a + 4 * ((w >> 7 & 0xffff) - (0x10000 if w >> 22 & 1 else 0))) & 0x3fff0      # lqr stqr
        else: continue
        if v >= 0x4000: C[v] += 1
    tail = len(raw) - len(raw.rstrip(b'\0')); print(n, 'image 4000..%x' % end, 'zero bytes at the end', tail)
    hi = sorted(v for v in C if v >= end - 0x400); print('   used at the end and behind:', ' '.join('%x*%d' % (v, C[v]) for v in hi)[:1500])
