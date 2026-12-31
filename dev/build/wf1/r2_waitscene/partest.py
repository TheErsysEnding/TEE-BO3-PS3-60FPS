"""partest.py snap n seeds [ov=1] [break=0] [yd=8]: the figure jobs on n simulated SPEs that change at random transfers while the main thread goes on; every word out of the memory of lines is compared with main memory (stale = differences)"""
import sys, collections; from cachetest import *
TICK = (0x62968c, 0xe3484, 0xe2630, 0x8ef80, 0xe19b8, 0x84dfc, 0xdea60, 0xb8520, 0xb6198, 0xe35e4, 0xe431c, 0xe42f0, 0x7b95d8, 0xe2f80)
def par(s, n, seed, ov=1, brk=0, yd=8, rel=0, ext=EXT):
    open(C_ + 'run.cfg', 'w', newline='\n').write('ov %d reload %d log 0 par %d seed %d yd %d break %d\n' % (ov, rel, n, seed, yd, brk)); open(H + 'fig.log', 'w').close()
    m = pic(s, nuge=0); m.post('L', ppcrun.lin(H + 'spu/nuge2.so').encode() + b'\0'); m.hook(0x59347c, c='nuge_job', log=False); m.hook(0xd20100, c='fig_job', log=False); m.hook(0x61e640, c='fig_wait', log=False); m.hook(0x192ec, c='fig_wait', log=False)
    for a in TICK: m.hook(a, c='fig_tick', log=False)
    m.write(ext, open(C_ + 'ext.bin', 'rb').read()); m.keep(); t = time.time(); r = go(m); w = m.where(r)[:160]; return m, w, open(H + 'fig.log').read(), time.time() - t
if __name__ == '__main__':
    A = [x for x in sys.argv[1:] if '=' not in x]; O = dict(x.split('=') for x in sys.argv[1:] if '=' in x); s = A[0]; n = int(A[1]); tot = collections.Counter()
    for seed in range(1, int(A[2]) + 1):
        m, w, l, t = par(s, n, seed, int(O.get('ov', 1)), int(O.get('break', 0)), int(O.get('yd', 8))); J, a = table(l); st = [sum(j[7 + i] for j in J) for i in range(6)]
        x = re.findall(r'wait at (\w+): all done, (\d+) changes of the SPE, (\d+) lost', l); print(s, 'seed', seed, 'jobs', len(J), 'added', len(a), 'transfers', sum(j[4] for j in J), 'stale', st, 'waits', x[-1:] , w[:40], '%.0f s' % t, flush=True); tot['stale'] += sum(st); m.close()
    print('all together stale', tot['stale'])
