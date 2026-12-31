"""checktab.py TABLE.bin [long]: all PC tests for a new table (order of the instructions) of the converter ship/vpregen.c, about 1 minute (long: about 6).  Last line: ALL RIGHT or what is wrong.
Example: python @BO3@/build/wf2/attack_vp/checktab.py @BO3@/build/wf2/vp/exact/tab_exact6.bin"""
import sys, os, subprocess, shutil, struct, re
D = '@BO3@/build/wf2/attack_vp/'; T = sys.argv[1]; LONG = 'long' in sys.argv; C = D + 'check/'; shutil.copyfile(T, C + 'tab.bin'); bad = []
def sh(t):
    r = subprocess.run(['wsl', '-e', 'sh', '-c', 'cd @BO3_WSL@/build/wf2/attack_vp && export ASAN_OPTIONS=detect_leaks=0; ' + t], capture_output=True, text=True, stdin=subprocess.DEVNULL, env=dict(os.environ, MSYS_NO_PATHCONV='1')); return r.stdout + r.stderr
def want(name, text, ok):
    print('%-66s %s' % (name, 'right' if ok else 'WRONG'), flush=True); print('\n'.join('      ' + l[:230] for l in text.strip().split('\n')[-6:]))
    if not ok: bad.append(name)
def rd(p):
    b = open(p, 'rb').read(); n, = struct.unpack_from('<I', b); return n, b[4:]
# the test programs are built from the sources each time, so they are never older than the converter
o = sh('sh t2build.sh 2>&1'); want('test programs built from ship/vpregen.c', o or 'yes', not o.strip())
o = sh('./conv2s v19.bin check/tab.bin check/out.bin /dev/null ship/out.bin'); want('all 316 programs converted', o, 'changed by a second run 0' in o and 'models/walls 145, figures 42, rain 4' in o)
o = sh('./chk v19.bin check/out.bin 300 5 > check/chk.txt; grep "BAD\\|FORMULA DIFFERS" check/chk.txt; tail -n 2 check/chk.txt | cut -c1-200'); want('old against new: formula in 128 bit, rounding, special values, chip rules', o, 'BAD' not in o and 'FORMULA' not in o and len(o) > 20)
a, b = rd(D + 'v19.bin'), rd(C + 'out.bin'); open(C + 'j.bin', 'wb').write(struct.pack('<I', a[0] + b[0]) + a[1] + b[1])
o = sh('UNIT=1 ./pos check/j.bin'); want('figures: steps of the position are the ones of the game, both ways', '\n'.join(l[:140] for l in o.split('\n') if 'groups' in l), len(re.findall(r'figure programs in 3 groups of the same position steps: 108\(\w+\) 6\(\w+\) 8\(', o)) == 2)
o = sh('for p in posb_0 posb_w posb_f posb_wf; do ./$p v19.bin check/out.bin 300; done'); want('position of the figures bit for bit in four models of the arithmetic', '\n'.join(l for l in o.split('\n') if 'position' in l), o.count('position of the figures: the same in every bit') == 4 and 'figure HPOS' not in o and '(texture) HPOS' not in o)
o = sh('./combo2s v19.bin check/tab.bin %d 31' % (6000 if LONG else 1500)); want('programs of other maps: random combinations of all outputs', o, 'no difference' in o and 'BAD' not in o)
o = sh('./fuzz2s v19.bin check/tab.bin %d 32' % (120000 if LONG else 15000)); want('changed programs: nothing wrong is accepted', '\n'.join(o.strip().split('\n')[:1] + o.strip().split('\n')[-1:]), 'no difference' in o and 'BAD' not in o and 'ERROR' not in o)
o = sh('./fuzz2s v19.bin check/tab.bin %d 33 table' % (6000 if LONG else 600)); want('mistakes in the table: the proof while loading finds them', o, 'no difference' in o and all(x == '0' for x in re.findall(r'WRONG (\d+)', o)) and 'WRONG' in o)
o = sh('./dmg v19.bin check/tab.bin %d 34' % (60000 if LONG else 15000)); want('damaged blocks: nothing read or written outside, no endless loop', o, 'no access outside' in o)
r = subprocess.run([sys.executable, D + 'forms.py', 'check/out.bin', 'progs.bin', 'v19.bin', 'new/out_dual5.bin'], capture_output=True, text=True, env=dict(os.environ, PYTHONIOENCODING='utf8')).stdout; l = [x for x in r.split('\n') if 'forms,' in x]; want('instruction forms: only ones that ran on the chip before', '\n'.join(l), len(l) == 3 and all(re.search(r', 0 not in', x) for x in l[:2]))
for rec, most in (('frame1', 0), ('frame2', 0), ('frame3', 20)):
    os.makedirs(D + 'ship/sim', exist_ok=True); r = subprocess.run([sys.executable, D + 'texway.py', rec, 'check'], capture_output=True, text=True, env=dict(os.environ, PYTHONIOENCODING='utf8')); o = r.stdout + r.stderr; n = 0 if 'all picture memories are the same' in o else int((re.findall(r'RESULT: (\d+) pixels differ', o) or [10 ** 9])[0]); big = max([int(x) for x in re.findall(r'largest (\d+), sum', o)] or [0])
    want('whole picture %s calculated with the new programs' % rec, 'pixels that differ in all picture memories after every step: %d, largest %d of 255' % (n, big), n <= most and big <= 1)
i = lambda p: [struct.unpack_from('>I', open(p, 'rb').read(), 4 * k)[0] for k in range(6)]
print('ALL RIGHT' if not bad else 'WRONG: ' + ', '.join(bad))
