"""dead.py: functions of every fx program, which can be reached from the entry, which not (room for new code); image size, zero data, constants used as addresses"""
import re, sys, struct, bisect
R = {}
def load(p):
    L = {}
    for l in open('@BO3@/build/wf1/spe_fx/spe/%s.s' % p):
        a, t = l.rstrip('\n').split(': ', 1); L[int(a, 16)] = t
    return L
def analyse(p, show=False):
    b = open('@BO3@/build/wf1/spe_fx/spe/%s.bin' % p, 'rb').read(); L = load(p); end = 0x4000 + len(b); T = {}; J = {}; I = {}; lastcode = 0
    W = struct.unpack('>%dI' % (len(b) // 4), b[:len(b) // 4 * 4])
    for a, t in L.items():
        m = re.match(r'(\S+)\s+(.*?)(?: #.*)?$', t)
        if not m: continue
        op, r = m[1], m[2]; q = re.search(r'0x([0-9a-f]+)$', r.strip())
        if op == 'brsl' and q: T.setdefault(int(q[1], 16), []).append(a)
        elif op.startswith('br') and q: J[a] = (op, int(q[1], 16))
        elif op == 'ila': v = re.search(r',(\d+)', r); I[a] = int(v[1])
        if op == 'bi' and r.strip() == '$0': lastcode = a
    return b, L, T, J, I, W, end
if __name__ == '__main__':
    for p in sys.argv[1:] or ['fx_update_portalled']:
        b, L, T, J, I, W, end = analyse(p); ent = set(T)
        # function starts: behind every "bi $0" / "br" out of the function: use call targets, constants that point to code, words in data that point to code
        rets = sorted(a for a, t in L.items() if t.split()[0] == 'bi' and t.split()[1] == '$0'); codeend = max(a for a in T) 
        cst = {v for v in I.values() if 0x4000 <= v < end and v % 4 == 0 and L.get(v)}; dat = {w for w in W if 0x4000 <= w < end and w % 4 == 0}
        starts = sorted(ent | {0x4000} | {v for v in cst | dat if v in L}); print('==', p, 'image %x' % end, 'functions called', len(ent), 'constants into the image', len(cst), 'data words into the image', len(dat), 'last call target %x' % codeend)
