"""cachetest.py snap [ov reload]...: whole picture of the main thread with the real figure jobs, old program against the one with the memory of lines (cache/): all main memory equal?  Every word out of the memory of lines is compared with main memory too"""
import sys, time, re, shutil; from pic import *
C_ = H + 'cur/'; EXT = 0xd84400
def one(s, ov, rel=1, log=0, ext=EXT, limit=10 ** 8):
    open(C_ + 'run.cfg', 'w', newline='\n').write('ov %d reload %d log %d\n' % (ov, rel, log)); open(H + 'fig.log', 'w').close()
    m = pic(s, nuge=0); m.post('L', ppcrun.lin(H + 'spu/nuge2.so').encode() + b'\0'); m.hook(0x59347c, c='nuge_job', log=False); m.hook(0xd20100, c='fig_job', log=False)
    m.write(ext, open(C_ + 'ext.bin', 'rb').read()); m.keep(); t = time.time(); r = go(m, limit); w = m.where(r)[:160]; return m, mem(m), w, open(H + 'fig.log').read(), time.time() - t
def table(t):
    J = []; add = []
    for l in t.splitlines():
        q = re.match(r'job (\d+) half (\w+) list (\w+) count (\d+): ([\d.]+) us, (\d+) instructions, (\d+) transfers, (\d+) bytes, (\d+) atomics', l)
        if q: J.append([int(q[1]), int(q[4]), float(q[5]), int(q[6]), int(q[7]), int(q[8]), int(q[9])] + [int(x) for x in re.search(r'hits (\d+) fills (\d+) stale (.*?) \|', l)[3].split()] + [int(re.search(r'fills (\d+)', l)[1]), int(re.search(r'to (\w+)$', l)[1], 16)])
        elif 'job of module' in l: add.append(l)
    SZ = {'dff1d0': 3, 'e0d000': 3, 'e0d030': 3, 'e0d060': 11}; add = [' '.join(x.split()[:x.split().index('args') + 1 + SZ[x.split()[6]]]) for x in add]          # only the words that belong to the data of the job, the rest is old stack
    return J, add
if __name__ == '__main__':
    s = sys.argv[1]; m0, A, w0, l0, t0 = one(s, 0); J0, a0 = table(l0); print(s, 'old', w0, '%.0f s' % t0, 'jobs', len(J0), 'us', round(sum(j[2] for j in J0)), 'transfers', sum(j[4] for j in J0), 'added jobs', len(a0), flush=True)
    for x in sys.argv[2:] or ['1', '0']:
        m1, B, w1, l1, t1 = one(s, 1, int(x)); J1, a1 = table(l1); print(s, 'new, program loaded for every job:', x, w1, '%.0f s' % t1, 'jobs', len(J1), 'us', round(sum(j[2] for j in J1)), 'transfers', sum(j[4] for j in J1), 'added jobs the same', a0 == a1, 'stale', [sum(j[7 + i] for j in J1) for i in range(6)], flush=True)
        print('   different bytes', diff(m0, A, m1, B)); print('   per job us old/new, transfers old/new', [(j[1], j[2], k[2], j[4], k[4]) for j, k in zip(J0, J1)][:30], 'local store free up to', hex(min(j[-1] for j in J0)), hex(min(j[-1] for j in J1))); m1.close()
    m0.close()
