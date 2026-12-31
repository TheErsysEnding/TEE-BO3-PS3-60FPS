"""wrw.py snap from to addr [addr ...] : which instructions between two marks of the whole picture change the words at addr (runs in steps of 300 instructions, then one by one)"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_main')
def find(snap, lo, hi, words, who='main', step=300, one=True, mx=60):
    from tst import mach, go
    m = mach(snap, who); st = [None]; out = []
    def stop(m):
        st[0] = m.regs.copy(); return 'original'
    # handlers cannot stop the run: the segment is run inside of the handler with a nested go
    def h(m):
        old = m.regs.copy(); R = old.copy(); end = [False]
        m.hook(hi, stop=True, log=False); m.unhook(lo); w0 = [m.r32(x) for x in words]; n = 0
        while 1:
            t = m.go(R, step, False, False); R = t.regs.copy(); n += t.n; w1 = [m.r32(x) for x in words]
            for x, a, b in zip(words, w0, w1):
                if a != b: out.append((n, x, a, b, m.where(t), [hex(c) for c in list(m.chain(R))[:8]]))
            w0 = w1
            if t.stop != 'limit' or len(out) >= mx: break
        m.unhook(hi); m.regs = R; return None
    m.hook(lo, py=h, args=0, log=False)
    try: go(m, who, snap)
    except Exception as e: print('end', repr(e)[:200])
    m.close(); return out
if __name__ == '__main__':
    for x in find(sys.argv[1], int(sys.argv[2], 16), int(sys.argv[3], 16), [int(x, 16) for x in sys.argv[4:]]): print(x)
