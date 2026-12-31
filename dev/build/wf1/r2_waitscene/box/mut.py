"""mut.py: one instruction of the new code after the other is broken (left out, or a register changed): does test.py's kind of numbers find it?"""
import re; t = open('@BO3@/build/wf1/r2_waitscene/box/test.py', encoding='utf8').read(); i = t.index('bad = 0; t = time.time()'); exec(compile(t[:i].replace('A = sys.argv[1:]', 'A = []'), 'test', 'exec'))
import subprocess
X = [cases(k) for k in (0, 1, 2, 3, 4)]; old = [run(0x966828, x)[0] for x in X]; code = np.frombuffer(open(D + 'box.bin', 'rb').read(), '>u4')[:44].copy(); found = same = 0
def differs():
    for x, o in zip(X, old):
        try: b = run(sym['bx_v'], x)[0]
        except Exception as e: return True
        if (b != o).any(): return True
    return False
assert not differs()
for i, w in enumerate(code):
    w = int(w)
    for how, n in (('left out', 0x60000000), ('other source', w ^ 1 << 11 if w >> 26 == 4 else w ^ 1 << 16), ('other source 2', w ^ 1 << 16 if w >> 26 == 4 else w ^ 4)):
        if n == w: continue
        m.w32(0xd84d00 + 4 * i, n)
        if differs(): found += 1
        else: same += 1; print('not seen: word %x %08x %s' % (4 * i, w, how))
    m.w32(0xd84d00 + 4 * i, w)
print('mistakes found', found, 'not seen', same); assert not differs(); m.close()
