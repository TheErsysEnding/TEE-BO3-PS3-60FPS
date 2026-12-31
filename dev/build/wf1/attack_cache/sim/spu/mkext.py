"""mkext.py cache|cache2 [address]: extension of that folder -> cur/ (table, extension) and translated for the simulator"""
import sys, subprocess, os, shutil, importlib
H = '@BO3@/build/wf1/attack_cache/sim/'; d = sys.argv[1]; sys.path[:0] = [H, H + d]
patch = importlib.import_module('patch2' if d == 'cache2' else 'patch')
B = patch.build('v2', int(sys.argv[2], 16) if len(sys.argv) > 2 else 0xd84400); bad = patch.check(B); S = B['S']
subprocess.run([sys.executable, H + 'spu/tr2.py', H + 'spu/exp.c', H + d + '/ext.bin@26080', H + d + '/boot.bin@1f640'], check=True)
K = [('m8', 0, 1), ('m16', 1, 2), ('m32', 2, 4), ('p8', 3, 1), ('p16', 3, 2), ('p32', 4, 4), ('c8', 3, 1), ('c16', 3, 2), ('c32', 4, 4), ('mblk', 5, 0), ('pblk', 5, 0)]
open(H + 'spu/extsym.h', 'w', newline='\n').write('#define EXT_LIST ' + ', '.join('{ %#x, %d, %d }' % (S[n], k, s) for n, k, s in K if n in S) + '\n')
for f in ('ov.bin', 'ext.bin'): shutil.copy(H + d + '/' + f, H + 'cur/' + f)
r = subprocess.run(['wsl', '-e', 'sh', '@BO3_WSL@/build/wf1/attack_cache/sim/spu/mk2.sh'], capture_output=True, text=True, stdin=subprocess.DEVNULL, env=dict(os.environ, MSYS_NO_PATHCONV='1')); print(r.stdout[-300:], r.stderr[-2000:])
