"""Hints in front of single instructions WITHOUT copying the functions: the instruction at the place becomes a jump to a stub (hint words, the instruction itself, jump back).
hintstub.py plan.json out [address of the stubs] : plan.json = {"insert": [["addr", ["word", ...], "why"], ...]}  ->  build/hs_<out>.json {"stubs": [address, hex], "off": [[a, w]...], "on": [[a, w]...]}
Places whose instruction is a call cannot be done this way (return address), they are moved one instruction up when that is safe, otherwise reported."""
import sys, struct, json; sys.path.insert(0, '@BO3@/src'); sys.path.insert(0, '@BO3@/src/layout')
from seg import off, b as jump
BASE = '@BO3@/build/patch/zm_all10.elf'; s16 = lambda v: (v & 0xfffc ^ 0x8000) - 0x8000; s26 = lambda v: ((v & 0x3fffffc) ^ 0x2000000) - 0x2000000
def build(ins, at, elf=BASE, G=None):
    f = open(elf, 'rb').read(); W = lambda a: struct.unpack_from('>I', f, off(f, a))[0]; D = {}; bad = []; targets = set(int(x) for x in G.jump if x > 1) | set(int(x) for x in G.entry) if G is not None else None
    for a, words in ins:
        w = W(a)
        if w >> 26 == 18 and w & 1 or w >> 26 in (16, 19) and w & 1 or w >> 26 == 17:      # call: one instruction further up, if nobody jumps here and that instruction does not make a register of the hint
            u = W(a - 4); need = {x for h in words for x in (h >> 16 & 31, h >> 11 & 31)}; 
            if targets is None or a in targets or u >> 26 in (16, 17, 18, 19) or {u >> 21 & 31, u >> 16 & 31} & need: bad.append((a, 'call')); continue
            a -= 4
        D.setdefault(a, []); D[a] += [h for h in words if h not in D[a]]
    out = []; offw = []; on = []
    for a in sorted(D):
        w = W(a); s = at + 4 * len(out); out += D[a]; op = w >> 26
        if op == 18 and not w & 2: out.append(jump(at + 4 * len(out), a + s26(w)))
        elif op == 16 and not w & 2: out += [w & 0xffff0003 | 8]; out.append(jump(at + 4 * len(out), a + 4)); out.append(jump(at + 4 * len(out), a + s16(w)))
        elif op == 19 and w >> 1 & 0x3ff in (16, 528) and (w >> 21 & 20) == 20: out.append(w)      # blr / bctr
        else: out.append(w); out.append(jump(at + 4 * len(out), a + 4))
        offw.append((a, w)); on.append((a, jump(a, s)))
    return out, offw, on, bad
def pairs(P): return b''.join(struct.pack('>2I', *p) for p in P)
if __name__ == '__main__':
    A = sys.argv; J = json.load(open(A[1])); ins = [(int(x[0], 16), [int(w, 16) for w in x[1]]) for x in J['insert']]; at = int(A[3], 16) if len(A) > 3 else 0xd16000        # d15600 and d65600 of the build zm19s hold two stubs of the first test, they must stay (hang on 2026-12-30)
    from cfg import CFG
    out, offw, on, bad = build(ins, at, G=CFG()); json.dump(dict(stubs=['%x' % at, b''.join(struct.pack('>I', w) for w in out).hex()], off=[['%x' % a, '%08x' % w] for a, w in offw], on=[['%x' % a, '%08x' % w] for a, w in on], bad=[['%x' % a, y] for a, y in bad]), open('@BO3@/build/hs_%s.json' % A[2], 'w', newline='\n'))
    assert at >= 0xd15680 and at + 4 * len(out) <= 0xd65600
    print(len(ins), 'Hinweise,', len(on), 'Stellen,', 4 * len(out), 'Byte, nicht machbar:', [('%x' % a, y) for a, y in bad])
