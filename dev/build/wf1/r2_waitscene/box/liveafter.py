"""liveafter.py: does the code behind a call of 966828 use a register that a called function may change (r0 r4-r12, f0-f13, v0-v19, ctr, cr0 cr1 cr5-cr7) without setting it first?"""
import sys, re; sys.argv = ['x']; sys.path.insert(0, '@BO3@/src'); import d as dis; from elfppc import Elf
E = Elf('@BO3@/input/EBOOT.elf')
VOL = {'r%d' % i for i in [0] + list(range(4, 13))} | {'f%d' % i for i in range(14)} | {'v%d' % i for i in range(20)} | {'ctr'} | {'cr%d' % i for i in (0, 1, 5, 6, 7)}
def rw(t):
    op, _, a = t.partition(' '); a = a.replace('(', ',').replace(')', ''); p = [x.strip() for x in a.split(',') if x.strip()]; regs = [x for x in p if re.fullmatch(r'[rfv]\d+|cr\d', x)]; R, W = set(), set()
    if op.startswith('st') or op.startswith('dcb') or op in ('sync', 'lwsync', 'eieio', 'isync', 'nop'): R |= set(regs); return R, W
    if op.startswith('cmp') or op.startswith('fcmp'):
        c = 'cr0'; s = regs
        if regs and regs[0].startswith('cr'): c = regs[0]; s = regs[1:]
        W.add(c); R |= set(s); return R, W
    if op.startswith('cr'): return R, W                       # condition bits: treated below
    if op.startswith('mtctr'): W.add('ctr'); R |= set(regs); return R, W
    if op.startswith('b'):
        m = re.search(r'cr(\d)', t); 
        if op.startswith('bcctr') or op == 'bctr': R.add('ctr'); return R, W
        if op not in ('b', 'bl', 'blr'): R.add('cr%s' % (m[1] if m else '0'))
        return R, W
    if regs: W.add(regs[0]); R |= set(regs[1:])
    if op in ('rlwimi', 'rldimi'): R.add(regs[0])
    if op.endswith('.') and op.startswith('v'): W.add('cr6')
    elif op.endswith('.'): W.add('cr0')
    return R, W
def scan(a):
    bad = []; seen = set(); st = [(a, frozenset())]
    while st:
        pc, de = st.pop()
        while True:
            if (pc, de) in seen or len(seen) > 20000: break
            seen.add((pc, de)); t = dis.line(pc).strip(); R, W = rw(t); op = t.split()[0]
            m = re.search(r'0x([0-9a-f]+)$', t); T = int(m[1], 16) if m and op.startswith('b') else None
            if op == 'cror' or op.startswith('cr'):
                q = re.findall(r'cr(\d)', t); de = de | {'cr%s' % x for x in q[:1]}; pc += 4; continue
            for x in R & VOL - de:
                bad.append((hex(pc), t, x))
            de = frozenset(de | W)
            if op in ('blr', 'bctr') or op.startswith('bcctr') and 'l' not in op[5:6]: break
            if op == 'bl' or op.startswith('bcctrl'): break         # after another call the same rule holds there
            if op == 'b': pc = T; continue
            if T: st.append((T, de))
            pc += 4
    return bad
for a in (0x1cf14, 0x1d58c, 0x1d854, 0x1d8fc, 0x1d9e0, 0x1e828, 0x966eec, 0x9670d4, 0x967128, 0x9672ac, 0x967300): print('%x' % a, scan(a)[:6])
