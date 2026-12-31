"""t_stepz.py: stepz.py with a made-up console: every step k lasts k microseconds more in the second variant"""
import sys, re, struct
sys.argv = ['x', 'list']; src = open('@BO3@/build/wf2/post/stepz.py', encoding='utf8').read().replace("exec(compile(s, P, 'exec'))", "exec(compile(s.replace(\"if __name__ == '__main__':\", 'if 0:'), P, 'exec'))"); G = {}; exec(src, G)
REP = 0x39d00000; BASE = 7808; var = [0]; big = [0]
def send(f, t, *a):
    o = []; v = 0
    for c in t.split('; '):
        w = c.split()
        if w[0] == 'gpu': o.append('gpu on 48 steps, base %d reports %x calls 0' % (BASE, REP))
        elif w[0] == 'mark': o.append('mark v')
        elif w[0] == 'code': v = int(w[2], 16)
        elif w[0] == 'r32':
            a = int(w[1], 16); n = int(w[2], 16) if len(w) > 2 else 1
            R = []
            for i in range(0, n, 4):
                r = (a + 4 * i - REP) // 16 - BASE; L = []
                if r >= 0: s, r = divmod(r, 96); k = r // 2; t0 = 10 ** 9 + s * 20 * 10 ** 6 + k * 300000; x = t0 + (r % 2) * (100000 + 1000 * k * v); L = [x >> 32, x & 0xffffffff, 0, 0]
                R += L or [0] * 4
            o.append('%08x: %s' % (a, ' '.join('%08x' % z for z in R[:n])))
    r = '\n'.join(o) + '\n'; big[0] = max(big[0], len(r)); return r
G['run'](send, None, 0, 2, G['variants'](['alt=code d58000 0', 'neu=code d58000 1']), True, True); print('longest answer', big[0], 'bytes')
