"""live_after.py target clobber-list: for every call place of a function: which of the given registers does the caller read behind the call before it writes them? follows both ways of every branch, stops at blr and at the next bl (volatile again)"""
import sys, struct; sys.path.insert(0, '@BO3@/build/wf1/attack_fig'); from same_elf import Elf
E = Elf('@BO3@/build/patch/zm_all10.elf'); T = int(sys.argv[1], 16)
code = E.read(0x10200, 0xa40000 - 0x10200); W = struct.unpack('>%dI' % (len(code) // 4), code); w_ = lambda a: W[(a - 0x10200) // 4]
def rw(w):
    """reads, writes of vector registers v.., general registers r.. (only what is needed), cr fields c.."""
    op = w >> 26; R = set(); X = set(); d = w >> 21 & 31; a = w >> 16 & 31; b = w >> 11 & 31; c = w >> 6 & 31; x = w >> 1 & 1023
    if op == 4:                                                   # vmx
        lo = w & 63
        if lo in (32, 33, 34, 36, 37, 38, 39, 40, 41, 42, 43, 46, 47): R |= {'v%d' % a, 'v%d' % b, 'v%d' % c}; X |= {'v%d' % d}
        elif lo == 44: R |= {'v%d' % a, 'v%d' % b}; X |= {'v%d' % d}
        elif lo == 6 or lo == 7 and 0: R |= {'v%d' % a, 'v%d' % b}; X |= {'v%d' % d} | ({'c6'} if w >> 10 & 1 else set())
        else:
            xo = w & 2047
            if xo in (780, 844, 908): X |= {'v%d' % d}            # vspltis
            elif xo == 1604: R |= {'v%d' % b}
            elif xo == 1540: X |= {'v%d' % d}
            elif xo in (266, 330, 394, 458, 522, 586, 650, 714, 778, 842, 906, 970, 524, 588, 652, 526, 590, 654, 718, 846, 974, 782): R |= {'v%d' % b}; X |= {'v%d' % d}
            else: R |= {'v%d' % a, 'v%d' % b}; X |= {'v%d' % d}
        return R, X
    if op == 31:
        if x in (103, 359, 7, 39, 71, 519, 775, 807, 775, 6, 38): X |= {'v%d' % d}; R |= {'r%d' % b} | ({'r%d' % a} if a else set())
        elif x in (231, 487, 135, 167, 199, 647, 903, 679, 935): R |= {'v%d' % d, 'r%d' % b} | ({'r%d' % a} if a else set())
        elif x in (0, 32): R |= {'r%d' % a, 'r%d' % b}; X |= {'c%d' % (d >> 2)}
        elif x in (23, 21, 87, 279, 341, 535, 599, 20, 84, 343, 55, 53, 119, 311, 339): R |= {'r%d' % b} | ({'r%d' % a} if a else set()); X |= {'r%d' % d}
        elif x in (28, 444, 316, 124, 476, 60, 284, 24, 27, 536, 539, 792, 794, 26, 58, 824, 826, 827, 922, 954, 986): R |= {'r%d' % d, 'r%d' % b} if x not in (26, 58, 824, 826, 827, 922, 954, 986) else {'r%d' % d}; X |= {'r%d' % a}
        elif x in (151, 149, 215, 407, 663, 727, 150, 214, 183, 181, 247, 439): R |= {'r%d' % d, 'r%d' % b, 'r%d' % a}
        else: R |= {'r%d' % a, 'r%d' % b}; X |= {'r%d' % d}
        return R, X
    if op in (14, 15): R |= {'r%d' % a} if a else set(); X |= {'r%d' % d}
    elif op in (12, 13, 8, 7): R |= {'r%d' % a}; X |= {'r%d' % d}
    elif op in (32, 34, 40, 42, 33, 35, 41, 43, 58): R |= {'r%d' % a} if a else set(); X |= {'r%d' % d}
    elif op in (36, 38, 44, 37, 39, 45, 62): R |= {'r%d' % d} | ({'r%d' % a} if a else set())
    elif op in (48, 49, 50, 51): R |= {'r%d' % a} if a else set(); X |= {'f%d' % d}
    elif op in (52, 53, 54, 55): R |= {'f%d' % d} | ({'r%d' % a} if a else set())
    elif op in (24, 25, 26, 27, 28, 29, 21, 20, 30): R |= {'r%d' % d}; X |= {'r%d' % a}
    elif op in (10, 11): R |= {'r%d' % a}; X |= {'c%d' % (d >> 2)}
    elif op in (59, 63):
        if op == 63 and x in (0, 32): R |= {'f%d' % a, 'f%d' % b}; X |= {'c%d' % (d >> 2)}
        else: R |= {'f%d' % a, 'f%d' % b, 'f%d' % c}; X |= {'f%d' % d}
    elif op == 16: R |= {'c%d' % (a >> 2)} if not d & 16 else set()
    elif op == 19 and x != 16 and x != 528: R |= {'c%d' % (a >> 2), 'c%d' % (b >> 2)}
    return R, X
CL = set(sys.argv[2].split(','))
for i, w in enumerate(W):
    if w >> 26 != 18 or w & 3 != 1: continue
    d = w & 0x3fffffc; d -= (d & 0x2000000) << 1; pc = 0x10200 + 4 * i
    if pc + d != T: continue
    todo = [(pc + 4, frozenset(CL))]; seen = {}; found = set(); n = 0
    while todo:
        a, L = todo.pop()
        while L and n < 200000:
            if a in seen and L <= seen[a]: break
            seen[a] = seen.get(a, frozenset()) | L; n += 1; w2 = w_(a); op = w2 >> 26; R, X = rw(w2)
            for r in R & L: found.add((r, '%x' % a))
            L = L - X
            if op == 18:
                if w2 & 1: break                                    # next call: everything volatile is gone (arguments r3.. are not in the list)
                e = w2 & 0x3fffffc; e -= (e & 0x2000000) << 1; a = a + e; continue
            if op == 16:
                e = w2 & 0xfffc; e -= (e & 0x8000) << 1
                if not w2 & 1: todo.append((a + e, L))
            if op == 19 and (w2 >> 1 & 1023) == 16 and (w2 >> 21 & 20) == 20: break
            if op == 19 and (w2 >> 1 & 1023) == 528: break
            a += 4
    print('%x: %d instructions looked at, read before written: %s' % (pc, len(seen), sorted(found) or 'nothing'))
