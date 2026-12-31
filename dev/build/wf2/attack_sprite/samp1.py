"""samp1.py: sampler, target and viewport state of the effect draws (step 36) of the recordings"""
import sys, collections, struct; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/shadow', '@BO3@/build/wf2/fx', '@BO3@/build/wf2/sim', '@BO3@/src']
import sm
f = lambda w: struct.unpack('>f', struct.pack('>I', w & 0xffffffff))[0]
for rec in ('frame1', 'frame2', 'frame3'):
    try: M = sm.M(rec)
    except Exception as e: print(rec, e); continue
    C = collections.Counter(); n = 0
    for d in sm.draws(M, [36]):
        G = d.G; g = lambda a: G.get(a, 0); n += 1
        C['target clip %08x %08x format %08x' % (g(0x200), g(0x204), g(0x208))] += 1
        C['viewport %08x %08x scale %.1f %.1f %.4f trans %.1f %.1f' % (g(0xa00), g(0xa04), f(g(0xa30)), f(g(0xa34)), f(g(0xa38)), f(g(0xa20)), f(g(0xa24)))] += 1
        for t in range(16):
            b = 0x1a00 + 32 * t
            if g(b + 12) >> 31: C['unit %d address %08x control0 %08x (min lod %.2f max %.2f aniso %d) filter %08x bias %.3f min %d mag %d remap %08x' % (t, g(b + 8), g(b + 12), (g(b + 12) >> 19 & 0xfff) / 256, (g(b + 12) >> 7 & 0xfff) / 256, g(b + 12) >> 4 & 7, g(b + 20), ((g(b + 20) & 0x1fff) ^ 0x1000) / 256 - 16, g(b + 20) >> 16 & 7, g(b + 20) >> 24 & 7, g(b + 16))] += 1
    print('==', rec, n, 'draws')
    for k, c in sorted(C.items(), key=lambda q: str(q[0])): print('%4d %s' % (c, k))
