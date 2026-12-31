import sys, subprocess, os
ONE = r'''
import sys, os; T = sys.argv[1]; sys.argv = ['x']; sys.path[:0] = [T, T + '/lit']; import jobrun as J, litrun as L, struct
J.H = T + '/'; m = J.Mem('fire'); fd = m.u(0xe0be58); X = L.job(m, 2, 'n', fd=fd); ls = X[4]
for n in ('S_dead', 'S_ok', 'S_prog', 'S_valid', 'S_full', 'S_nd', 'S_nm', 'S_npg', 'S_pos', 'S_got', 'S_cap', 'S_oe', 'S_o', 'S_chk', 'S_dirty', 'S_camd', 'S_swp'): print('%s=%x' % (n, struct.unpack('>I', ls[J.SYM[n]:J.SYM[n] + 4])[0]), end=' ')
print(); r = J.SYM['regs']; print(ls[r:r + 256].hex(' ', 4)); print(struct.unpack('>16I', ls[J.SYM['st']:J.SYM['st'] + 64]))
'''
for t in ('@BO3@/build/wf2/models', '@BO3@/build/wf2/models/v2'): r = subprocess.run([sys.executable, '-c', ONE, t], capture_output=True, text=True, env=dict(os.environ, PYTHONIOENCODING='utf8')); print(r.stdout, r.stderr[-500:])
