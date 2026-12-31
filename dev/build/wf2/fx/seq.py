"""seq.py record from_step to_step [max draws printed per step]: raw commands of a recorded picture between two steps, readable; state words only (textures, constants and program words are left out)"""
import sys; A = sys.argv[1:]; sys.argv = ['x']; sys.path[:0] = ['@BO3@/src', '@BO3@/build/wf2/mem']
import frame as F, cmdseq as Q
sys.stdout.reconfigure(encoding='utf8', errors='replace')
SKIP = lambda x: 0x1f00 <= x < 0x2000 and x not in (0x1fc0, 0x1fd8, 0x1fec, 0x1ff0, 0x1ff4) or 0xb80 <= x < 0xc00 or 0x1a00 <= x < 0x1c00 or 0x1840 <= x < 0x1880 or 0x1680 <= x < 0x1780 or x in (0x1efc, 0x1824, 0x181c, 0x1820, 0x1e9c, 0x8e4, 0xb40, 0x1814) or 0xb40 <= x < 0xb80
def run(rec, s0, s1, nd):
    m = F.Mem(rec); H = F.starts(m); base, slot, ng = m.h[14], m.h[15], len(F.NAMES); best = None
    for st in H:
        n = sum(1 for _ in zip(range(20000), F.walk(m, st)))
        if n > 15000: best = st
    st = []; d = 0; on = False
    for a, me, V in F.walk(m, best):
        if isinstance(me, str): print(a, me); break
        if me >= 0x20000: continue
        non = me >> 16; me &= 0xffff
        if me == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - base - slot * 2 * ng
            if 0 <= k < 2 * ng:
                if k & 1:
                    if st and st[-1] == k >> 1:
                        if on: print('%08x === end of step %d %s, %d draws' % (a, st[-1], F.NAMES[st[-1]], d))
                        if st[-1] == s1: return
                        st.pop()
                    if k == 3 or k == 1: break
                else:
                    st.append(k >> 1); d = 0
                    if k >> 1 == s0: on = True
                    if on: print('%08x === step %d %s' % (a, st[-1], F.NAMES[st[-1]]))
                continue
        if on and d < nd:
            o = []
            for i, v in enumerate(V):
                x = me if non else me + 4 * i
                if x < 0x2000 and not SKIP(x): o.append('%s=%x' % (Q.nm(x), v))
            if o: print('%08x ' % a + ' '.join(o)[:600])
        if me == 0x1808 and V[-1] == 0: d += 1
if __name__ == '__main__': run(A[0], int(A[1]), int(A[2]), int(A[3]) if len(A) > 3 else 3)
