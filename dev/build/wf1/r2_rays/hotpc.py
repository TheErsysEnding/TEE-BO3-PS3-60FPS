"""hotpc.py name threads lo hi [bucket] [n]: recorded samples whose program counter lies in lo..hi, by address bucket, ms per picture"""
import sys, os, collections; os.environ.setdefault('BUILD', 'bo3zmt34m'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); sys.path.insert(0, '@BO3@/src'); a = sys.argv[1:]; sys.argv = ['x']
import prof, json, numpy as np
name = a[0]; lo, hi = int(a[2], 16), int(a[3], 16); bk = int(a[4]) if len(a) > 4 else 16; top = int(a[5]) if len(a) > 5 else 40
J = json.load(open(prof.D + name + '.prj')); nt = len(J['threads']); pw = J.get('words', 14); R = prof.load(name, nt, pw)
for tn in a[1].split(','):
    th = J['threads'].index(tn); T = R[:, 4 + pw * th].astype(np.int64) & 0x7fffffff; k = J['frame_ms'] / len(T); C = collections.Counter(int(x) & ~(bk - 1) for x in T if lo <= x < hi)
    print(tn, 'total %.3f ms' % (sum(C.values()) * k)); 
    for x, c in sorted(C.most_common(top)): print('   %x %.4f %s' % (x, c * k, '#' * int(c * k * 1000 / 4)))
