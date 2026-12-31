"""vshpeek.py strip | row y x0 x1: looks at the visible picture of vsh over webMAN's memory page, few slow requests, read only"""
import sys, struct, time; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']; sys.stdout.reconfigure(encoding='utf8', errors='replace')
import playtest as PT, numpy as np
a = PT.Api(); P = 0x01000300; o = struct.unpack('>I', a.get(P, 0x60201104, 16)[:4])[0]; lum = lambda b: np.frombuffer(b, np.uint8).reshape(-1, 4)[:, 1:4].mean(axis=1)
def big(ad, n):
    for k in (n, 256):
        try: return a.get(P, ad, k)
        except Exception as e: print('  Laenge', k, type(e).__name__, str(e)[:60])
print('Bildanfang %x' % o)
b = big(0xC0000000 + o + 7680 * 540 + 4 * 704, 2048); print('gelesen', len(b or b''))
if b: print(' '.join('%d' % x for x in lum(b)[::8]))
if A and A[0] == 'strip':
    for y in range(int(A[1]), int(A[2]), int(A[3])):
        try: l = lum(a.get(P, 0xC0000000 + o + 7680 * y + 4 * int(A[4]), 256)); print(y, ' '.join('%3d' % x for x in l[::4]))
        except Exception as e: print(y, type(e).__name__)
