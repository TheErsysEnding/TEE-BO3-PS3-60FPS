"""testfinal.py part.json elf at main size out: puts the part into a copy of the program in memory with the second step of the patcher itself and takes the SPE image and the block out again"""
import sys, os, json, struct; part, elf, at, main, size, out = sys.argv[1:7]; os.environ['BUILD'] = 'bo3zmt36s'
sys.path[:0] = ['@BO3@/src/patch', '@BO3@/src', '@BO3@/src/layout']; sys.argv = ['x', 'y']
import addparts as AP; from seg import off
f = open(elf, 'rb').read(); g, J = AP.add(f, [part], int(at, 16)); m = int(main, 16); n = int(size); o = off(g, m); open(out + '_img.bin', 'wb').write(g[o:o + n]); q = list(J.values())[0]; a = int(q['at'], 16); o2 = off(g, a); open(out + '_blk.bin', 'wb').write(g[o2:o2 + q['size']]); print('block at %x, %d bytes' % (a, q['size']))
d = [k for k in range(0, len(f), 4) if f[k:k + 4] != g[k:k + 4]] if len(f) == len(g) else None; print('words changed in the whole file', len(d) if d is not None else 'length differs')
