"""verify.py old.elf new.elf map.json [-v] [--steps N] [--allow ADDR,...]      -v: also numbers about the old program   --steps: length of the trial walk (default 20 million instructions)
                     --allow: accept a copy of a known function that uses its return address as data, 953364 = setjmp (harmless, see LRKNOWN)
verify.py old.elf new.elf map.json --where ADDR ...       where is the instruction ADDR now? (for tools that switch words in the running game)
Proves that a rearranged program (hot code copied densely into the old place of some SPE programs) does the same as the program it was made from.
Prints "ok" and numbers, or every violation (exit code 1).  It shares no code with the program that makes the layout and does not believe the map:
the map only says which old instruction a new place claims to be, everything else is read from the two files.

What is proved
 1 files     only claimed bytes differ; the moved SPE programs are identical at the new place, exactly the lis words that build their addresses are changed (these words are found by an own search), third program header correct
 2 copies    every copied instruction is the same word, or a branch with equivalent successors (also inverted, hint turned as well), and what follows it is equivalent; calls return to an equivalent place; added words are dcbt/dcbtst.
             "equivalent": from both places plain jumps and added prefetches are followed until the first instruction that does something; in the new program this must be a copy of the one in the old program, or that one itself
 3 entries   changed original words are "b" to a copy of exactly this place, descriptors lead to a copy of the old entry
 4 reach     nothing else leads into the room, everything unused there is a trap word, no word, address pair or switch table refers to the old SPE program addresses
 5 own address  the return address is followed through registers, stack and calls of the whole program: it is used as data only at the places in LRKNOWN; no call of the next instruction
 6 read code changed words are really instructions, nobody reads them as data: all constant addresses are followed. Vector loads often catch the word behind a constant: then the use of the loaded elements is followed.
             The entry word of descriptor de4df0 (function 10200) is used by the game as "start of the program code" (58f65c, 58f684) and must stay
 7 trial     both programs are walked side by side along random ways, instruction by instruction, without using the map
What is not proved
 - time: jumps, cache and prefetches only cost or save time, nothing here says how much
 - 5 and 6 are a search over the known program: functions keep r14-r31 and the stack as the ABI says, and no address inside the code is made from numbers in the data segment (looked at once by hand: there are only descriptors, the import table and 49 switch tables)
 - the game can compute a hash over parts of its own code when an online server asks for it (4aaa3c, jobs of 4aa458) and tells the online lobby the size of its code (4ecf94). Offline this never runs; every patched program differs there
 - words that our test tools switch in the running game (TOOLS): a copy does not follow, a note is printed
self test: build/wf1/verify/selftest.py
as module: O = Old(bytes, room); V = check(O, new bytes, map) -> (violations, numbers, notes)"""
import sys, os, json, struct, time, bisect, collections
os.environ.setdefault('NUMBA_CACHE_DIR', '@BO3@/build/wf1/verify/cache')
import numpy as np, numba as nb
B, TRAP, NOP = 0x10000, 0x7fe00008, 0x60000000
OPD, OPDN = 0xdd40d0, 0x15d90                                   # function descriptors {entry, toc}
TEXT = ((0x10200, 0xa3c114), (0xdc3680, 0xdc36cc))              # executable sections of the game: program with constants and import stubs, start code
OWN = 0xdc3700                                                  # from here to the end of segment 0: our own code
STUBS = (0xa39ad4, 0xa3c114)                                    # import stubs, 32 bytes each
MAXROOM = (0xb0a100, 0xdc3600)                                  # the SPE programs of the game
# Return address used as data: known places. None of these functions may be copied.
LRKNOWN = {0x962834: 'unwinder of the C++ runtime (the game has no unwind tables, it can never find a frame)', 0x9628b8: 'unwinder, return address of its caller', 0x962f10: 'unwinder, looks at the word at a return address', 0x963344: 'unwinder, looks at the word at a return address',
           0x953364: 'setjmp keeps the return address, longjmp (953428) does nothing else with it than to return there: harmless, accept it with --allow 953364 or leave the function out'}
# Single instructions that our test tools switch in the running game ("code address word"): in a copied range the original word is no longer the one that runs.
TOOLS = (0x18528, 0x1875c, 0x19430, 0x118e54, 0x119334, 0x16e030, 0x284b18, 0x28b3d0, 0x3d3414, 0x3ebd38, 0x3ebea8, 0x431990, 0x4324d8, 0x433650, 0x433828, 0x4336b8, 0x4ace7c, 0x58c8f4, 0x5ee854, 0x5f4288, 0x6296b8, 0x795ca8, 0x796f7c, 0x797018, 0x985580, 0x985658)
# Words in constant tables that look like addresses of SPE programs (first, end, what it is). They were there before and nobody uses them as an address.
TABLES = ((0xab7900, 0xab8880, 'inflate code tables {operation, bits, value}'), (0xaf4914, 0xaf4c78, 'case tables of the character set'), (0xaf97b8, 0xaf99d0, 'case tables of the character set, two numbers of 16 bits'))
sx16 = lambda x: ((x & 0xffff) ^ 0x8000) - 0x8000
sx26 = lambda x: ((x & 0x3fffffc) ^ 0x2000000) - 0x2000000
sx14 = lambda x: ((x & 0xfffc) ^ 0x8000) - 0x8000

# ---------------------------------------------------------------- registers of an instruction
# op 31: 1 rd<-ra,rb  2 rd<-ra  3 ra<-rs,rb  4 ra<-rs  5 load rd<-ra|0,rb  6 load with update  7 store rs,ra|0,rb  8 store with update  9 ra|0,rb only (vector, fp, cache)  10 the same with update of ra
#        11 rd<-  12 reads rs  13 reads ra,rb  14 nothing  0 unknown
T31 = np.zeros(1024, np.int64)
for _k, _x in ((1, (8, 10, 40, 136, 138, 266, 9, 11, 73, 75, 233, 235, 457, 459, 489, 491, 520, 522, 552, 648, 650, 778, 745, 747, 969, 971, 1001, 1003)), (2, (104, 200, 202, 232, 234, 616, 712, 714, 744, 746)),
               (3, (24, 27, 28, 60, 124, 284, 316, 412, 444, 476, 536, 539, 792, 794)), (4, (26, 58, 824, 826, 827, 922, 954, 986)), (5, (20, 21, 23, 84, 87, 279, 341, 343, 534, 790)), (6, (53, 55, 119, 311, 373, 375)),
               (7, (149, 150, 151, 214, 215, 407, 662, 918)), (8, (181, 183, 247, 439)), (9, (6, 7, 38, 39, 71, 103, 359, 519, 551, 775, 807, 135, 167, 199, 231, 487, 647, 679, 903, 935, 535, 599, 663, 727, 983, 54, 86, 246, 278, 470, 982, 1014, 342, 374)),
               (10, (567, 631, 695, 759)), (11, (19, 339, 371)), (12, (144, 467)), (13, (0, 32, 4, 68)), (14, (598, 854, 822))): T31[list(_x)] = _k
@nb.njit(cache=True)
def regs(x, T):
    """general registers read, written (bit masks), 1 = known instruction"""
    op = x >> 26; d = (x >> 21) & 31; a = (x >> 16) & 31; one = np.int64(1); D = one << d; A = one << a; R2 = one << ((x >> 11) & 31); N = np.int64(0); Z = A if a else N
    if op == 14 or op == 15: return Z, D, 1
    if op == 7 or op == 8 or op == 12 or op == 13: return A, D, 1
    if op == 10 or op == 11 or op == 2 or op == 3: return A, N, 1
    if op == 20: return D | A, A, 1
    if op == 21 or (24 <= op <= 29): return D, A, 1
    if op == 23: return D | R2, A, 1
    if op == 30:
        k = (x >> 2) & 7
        return (D | A if k == 3 else D | R2 if k == 4 else D), A, (1 if k < 5 else 0)
    if op == 32 or op == 34 or op == 40 or op == 42: return Z, D, 1
    if op == 33 or op == 35 or op == 41 or op == 43: return A, D | A, 1
    if op == 36 or op == 38 or op == 44: return Z | D, N, 1
    if op == 37 or op == 39 or op == 45: return A | D, A, 1
    if op == 46 or op == 47:
        m = N
        for i in range(d, 32): m |= one << i
        return (Z, m, 1) if op == 46 else (Z | m, N, 1)
    if op == 48 or op == 50 or op == 52 or op == 54: return Z, N, 1
    if op == 49 or op == 51 or op == 53 or op == 55: return A, A, 1
    if op == 58: return (A, D | A, 1) if x & 3 == 1 else (Z, D, 1 if x & 3 != 3 else 0)
    if op == 62: return (A | D, A, 1) if x & 3 == 1 else (Z | D, N, 1 if x & 3 == 0 else 0)
    if op == 4 or op == 16 or op == 17 or op == 18 or op == 19 or op == 59 or op == 63: return N, N, 1
    if op == 31:
        k = T[(x >> 1) & 1023]
        if k == 1: return A | R2, D, 1
        if k == 2: return A, D, 1
        if k == 3: return D | R2, A, 1
        if k == 4: return D, A, 1
        if k == 5: return Z | R2, D, 1
        if k == 6: return A | R2, D | A, 1
        if k == 7: return D | Z | R2, N, 1
        if k == 8: return D | A | R2, A, 1
        if k == 9: return Z | R2, N, 1
        if k == 10: return A | R2, A, 1
        if k == 11: return N, D, 1
        if k == 12: return D, N, 1
        if k == 13: return A | R2, N, 1
        if k == 14: return N, N, 1
    return N, N, 0
@nb.njit(cache=True)
def succ(x, i, BW):
    """where an instruction can go besides a call: (falls through, index of the branch target or -1); BW = B / 4"""
    op = x >> 26; bo = (x >> 21) & 31; link = x & 1
    if op == 18:
        if link: return True, np.int64(-1)
        t = ((x & 0x3fffffc) ^ 0x2000000) - 0x2000000
        return False, (t >> 2) - BW if x & 2 else i + (t >> 2)
    if op == 16:
        if link: return True, np.int64(-1)
        t = ((x & 0xfffc) ^ 0x8000) - 0x8000
        return (bo & 0x14) != 0x14, (t >> 2) - BW if x & 2 else i + (t >> 2)
    if op == 19 and ((x >> 1) & 1023 in (16, 528)) and (bo & 0x14) == 0x14 and not link: return False, np.int64(-1)
    if x == 0x7fe00008: return False, np.int64(-1)
    return True, np.int64(-1)

@nb.njit(cache=True)
def mark(W, R, st, p, BW, bad):
    """marks in R everything that can be executed from the p places on the stack st on; every call returns. bad: places outside of the program, their number is returned"""
    n = len(W); nb_ = 0
    while p > 0:
        p -= 1; i = st[p]
        while True:
            if i < 0 or i >= n:
                if nb_ < len(bad): bad[nb_] = i; nb_ += 1
                break
            if R[i]: break
            R[i] = 1; x = W[i]; op = x >> 26; fall, t = succ(x, i, BW)
            if x & 1 and op == 18: t = ((x & 0x3fffffc) ^ 0x2000000) - 0x2000000; t = (t >> 2) - BW if x & 2 else i + (t >> 2); st[p] = t; p += 1
            elif x & 1 and op == 16: t = ((x & 0xfffc) ^ 0x8000) - 0x8000; t = (t >> 2) - BW if x & 2 else i + (t >> 2); st[p] = t; p += 1
            elif t != -1 or op == 18: st[p] = t; p += 1
            if not fall: break
            i += 1
    return nb_

# ---------------------------------------------------------------- 5: where does the return address go?
@nb.njit(cache=True)
def flow_lr(W, T, seeds, ENT, SW, TP, TT, ev, BW):
    """follows every value of the link register that is a code address through registers and stack of all functions.
    marks: bit 0..31 general register, 32 LR, 33 CTR, 34 the place entry stack pointer + 16, 35.. other stack places (hashed). returns events (place, kind, registers), number of visited instructions
    kinds 1 used by an instruction that is no copy  2 stored at an unknown stack place  3 stored outside the stack  4 moved to CTR  5 argument of an unknown function  6 the return address of a called function is read  7 walk to the caller's stack frame  8 result of a function"""
    n = len(W); one = np.int64(1); LR = one << 32; CT = one << 33; SV = one << 34; UNK = np.int64(1 << 40); NEV = np.int64(-(1 << 60)); vol = np.int64(0x1ff9)
    M = np.zeros(n, np.int64); C = np.zeros(n, np.int64); S = np.full(n, NEV); F = np.full(n, np.int64(-1)); inq = np.zeros(n, np.uint8); st = np.zeros(2 * n + len(seeds) + 64, np.int64); p = 0; ne = 0; done = np.zeros(n, np.uint8)
    for i in seeds:
        if S[i] == NEV: S[i] = 0; C[i] = 0
        M[i] |= LR
        if not inq[i]: inq[i] = 1; st[p] = i; p += 1
    out = np.zeros(4096, np.int64)
    while p > 0:
        p -= 1; i = st[p]; inq[i] = 0; x = W[i]; m = M[i]; c = C[i]; sp = S[i]; fr = F[i]
        op = x >> 26; u, dd, kn = regs(x, T); xo = (x >> 1) & 1023; rd = (x >> 21) & 31; ra = (x >> 16) & 31; rb = (x >> 11) & 31; di = ((x & 0xffff) ^ 0x8000) - 0x8000; spr = ((x >> 16) & 31) | ((x >> 6) & 0x3e0)
        if op == 58 or op == 62: di &= ~np.int64(3)
        load = (op in (32, 33, 34, 35, 40, 41, 42, 43, 58)); store = (op in (36, 37, 38, 39, 44, 45, 62)); hit = m & u if x != 0x60000000 else np.int64(0); kind = 0; g = np.int64(0); gc = np.int64(0); nm = m & ~dd if x != 0x60000000 else m; nc = c & ~dd; nsp = sp
        # base of a memory access relative to the stack pointer at the function entry
        known = False; o = np.int64(0)
        if ra == 1 and sp != UNK: known = True; o = sp + di
        elif ra != 0 and (c >> ra) & 1: known = True; o = di
        elif ra != 0 and fr >= 0 and (fr & 31) == ra: known = True; o = di - (fr >> 5)
        if hit:
            if store and (m >> rd) & 1 and not (ra != 0 and (m >> ra) & 1):
                if known: g |= SV if 16 <= o < 24 else one << (35 + (o >> 3) % 29)
                else: kind = 2 if ra == 1 else 3
            elif op == 31 and xo == 444 and rd == rb: g |= dd
            elif op == 30 and ((x >> 2) & 7) == 0 and rb == 0 and (x & 2) == 0: g |= dd
            elif op == 31 and xo == 467 and spr == 8: g |= LR
            elif op == 31 and xo == 467 and spr == 9: g |= CT; kind = 4
            else: kind = 1
        elif op == 31 and xo == 467:
            if spr == 8: nm &= ~LR
            elif spr == 9: nm &= ~CT
        if op == 31 and xo == 339 and ((spr == 8 and m & LR) or (spr == 9 and m & CT)): g |= dd
        if load and known:
            if 16 <= o < 24:
                if m & SV: g |= dd
            elif m & (one << (35 + (o >> 3) % 29)): g |= dd
            if ra == 1 and 16 <= di < 24 and sp < 0: kind = 6
            if (ra != 1 and (c >> ra) & 1 and op == 58 and di == 0 and rd != 1): kind = 7
        if store and not hit and known and o == 16: nm &= ~SV
        # stack pointer, registers that hold its value at the entry (back chain), one frame pointer
        if op == 62 and (x & 3) == 1 and rd == 1 and ra == 1: nsp = sp + di if sp != UNK else UNK
        elif op == 14 and rd == 1 and ra == 1: nsp = sp + di if sp != UNK else UNK
        elif op == 58 and rd == 1 and ra == 1 and di == 0: nsp = np.int64(0)
        elif dd & 2: nsp = np.int64(0) if op == 31 and xo == 444 and (c >> rd) & 1 else UNK
        if op == 58 and ra == 1 and di == 0 and rd != 1: gc |= dd
        elif op == 31 and xo == 444 and rd == rb and (((c >> rd) & 1) or (rd == 1 and sp == 0)): gc |= dd
        elif op in (12, 14) and ra == 1 and rd != 1 and sp != UNK and sp + di == 0: gc |= dd
        nf = fr
        if op == 31 and xo == 444 and rd == 1 and rb == 1 and ra != 1 and sp != UNK and sp <= 0: nf = ((-sp) << 5) | ra
        elif fr >= 0 and (dd >> (fr & 31)) & 1: nf = np.int64(-1)
        call = (x & 1) and (op == 18 or op == 16 or (op == 19 and (xo == 16 or xo == 528)))
        no = 0
        if call or op == 17:
            v = nm & vol
            if call and op == 18:
                t = ((x & 0x3fffffc) ^ 0x2000000) - 0x2000000; t = (t >> 2) - BW if x & 2 else i + (t >> 2)
                if 0 <= t < n and (M[t] | LR | v) != M[t] or S[t] == NEV:
                    M[t] |= LR | v; C[t] = 0
                    if S[t] == NEV: S[t] = 0
                    if not inq[t]: inq[t] = 1; st[p] = t; p += 1
            elif v & 0x7f8: kind = 5; hit = v
            nm &= ~vol; nc &= ~vol
            if call: nm = (nm | LR) & ~CT
        if op == 19 and xo == 16 and not x & 1 and m & 0x18: kind = 8; hit = m & 0x18
        nm |= g; nc |= gc
        if kind and not done[i]: done[i] = 1; ev[ne, 0] = i; ev[ne, 1] = kind; ev[ne, 2] = hit; ne += 1
        fall, t1 = succ(x, i, BW)
        if fall: out[no] = i + 1; no += 1
        if t1 >= 0: out[no] = t1; no += 1
        if SW[i] >= 0:
            for k in range(TP[SW[i]], TP[SW[i] + 1]): out[no] = TT[k]; no += 1
        for k in range(no):
            t = out[k]
            if t < 0 or t >= n: continue
            new = S[t] == NEV; M2 = M[t] | nm; C2 = nc if new else C[t] & nc; S2 = nsp if new or S[t] == nsp else UNK; F2 = nf if new or F[t] == nf else np.int64(-1)
            if ENT[t]: S2 = np.int64(0); C2 = np.int64(0); F2 = np.int64(-1)
            if new or M2 != M[t] or C2 != C[t] or S2 != S[t] or F2 != F[t]:
                M[t] = M2; C[t] = C2; S[t] = S2; F[t] = F2
                if not inq[t]: inq[t] = 1; st[p] = t; p += 1
    v = 0
    for i in range(n): v += S[i] != NEV
    return ne, v

# ---------------------------------------------------------------- 4, 6: where do address constants go?
@nb.njit(cache=True)
def walk(W, T, src, ev, H, HA, HV, SW, TP, TT, BW, limit, DATA):
    """follows constants from the place where they arise through registers and stack along all ways. src: index of the next instruction, register, value. DATA: 1 = constant inside the text, addresses of these are also followed into called functions
    events: number of the source, index, kind, value: 1 address built  2 read there  3 written there  4 read with a further register (value = known part)  5 written with a further register  6 added to something unknown
    7 moved to CTR or LR  8 value kept in memory  9 in an argument register at a call  10 compared  11 other use  12 too many steps  13 address that is counted up in a loop (two rounds are followed)"""
    n = len(W); one = np.int64(1); ne = 0; mask = len(H) - 1; cap = 1 << 18; st = np.zeros((cap, 3), np.int64); vol = np.int64(0x1ff9); steps = 0
    for q in range(len(src)):
        st[0, 0] = src[q, 0]; st[0, 1] = src[q, 1]; st[0, 2] = src[q, 2]; p = 1; cnt = 0
        while p > 0:
            p -= 1; i = st[p, 0]; loc = st[p, 1]; v = st[p, 2]
            if i < 0 or i >= n: continue
            key = (i << 16) | loc; h = ((key * np.int64(0x1E3779B97F4A7C15)) ^ (v * np.int64(0x2545F4914F6CDD1D))) >> 30 & mask; dup = False
            while H[h] == q + 1:
                if HA[h] == key and HV[h] == v: dup = True; break
                h = (h + 1) & mask
            if dup: continue
            H[h] = q + 1; HA[h] = key; HV[h] = v; cnt += 1
            if cnt > limit or p > cap - 600 or ne >= len(ev) - 4:
                if ne < len(ev): ev[ne, 0] = q; ev[ne, 1] = i; ev[ne, 2] = 12; ev[ne, 3] = v; ne += 1
                break
            x = W[i]; op = x >> 26; u, dd, kn = regs(x, T); xo = (x >> 1) & 1023; rd = (x >> 21) & 31; ra = (x >> 16) & 31; rb = (x >> 11) & 31; di = ((x & 0xffff) ^ 0x8000) - 0x8000; ui = x & 0xffff
            if op == 58 or op == 62: di &= ~np.int64(3)
            alive = True; nk = 0; nv = np.int64(0); nr = -1
            if loc < 32:
                L = one << loc
                if u & L and x != 0x60000000:
                    if op in (12, 13, 14): nk = 1; nv = v + di; nr = rd
                    elif op == 15: nk = 1; nv = v + (di << 16); nr = rd
                    elif op == 24: nk = 1; nv = v | ui; nr = ra
                    elif op == 25: nk = 1; nv = v | (ui << 16); nr = ra
                    elif op == 26: nk = 1; nv = v ^ ui; nr = ra
                    elif op == 27: nk = 1; nv = v ^ (ui << 16); nr = ra
                    elif op == 31 and xo == 444 and rd == rb: nv = v; nr = ra
                    elif op == 31 and xo == 986: nv = ((v & 0xffffffff) ^ 0x80000000) - 0x80000000; nr = ra
                    elif op == 30 and ((x >> 2) & 7) == 0 and rb == 0 and (x & 2) == 0:
                        k = ((x >> 6) & 31) | (x & 32); nv = v & ((one << (64 - k)) - 1) if k else v; nr = ra
                    elif 32 <= op <= 55 or op == 58 or op == 62:
                        store = op in (36, 37, 38, 39, 44, 45, 47, 52, 53, 54, 55, 62)
                        if store and rd == loc and op < 52 or op == 62 and rd == loc:
                            ev[ne, 0] = q; ev[ne, 1] = i; ev[ne, 2] = 8; ev[ne, 3] = v; ne += 1
                            if ra == 1: st[p, 0] = i + 1; st[p, 1] = 64 + ((di + 0x8000) >> 2) + (1 if op == 62 else 0); st[p, 2] = v; p += 1
                        if ra == loc and ra != 0:
                            nk = 3 if store else 2; nv = v + di
                            if dd & L and not (rd == loc and not store) and (32 <= op <= 55 and op & 1 or x & 3 == 1 and op >= 58): nr = ra          # with update
                    elif op == 31:
                        k = T[xo]; nv = v
                        if xo == 467: nk = 7
                        elif 5 <= k <= 10:
                            store = k in (7, 8) or xo in (135, 167, 199, 231, 487, 647, 679, 663, 727, 903, 935, 983, 695, 759, 1014)
                            if (ra == loc and ra != 0) or rb == loc: nk = (3 if store else 2) if ra == 0 else (5 if store else 4)
                            else: nk = 8
                        elif k == 1 and xo in (266, 10, 8, 40): nk = 6
                        elif k == 13: nk = 10
                        else: nk = 11
                    elif op in (10, 11, 2, 3): nk = 10; nv = v
                    else: nk = 11; nv = v
                    if nk: ev[ne, 0] = q; ev[ne, 1] = i; ev[ne, 2] = nk; ev[ne, 3] = nv; ne += 1
                    if nr >= 0 and nr != loc: st[p, 0] = i + 1; st[p, 1] = nr; st[p, 2] = nv; p += 1
                    if nr == loc:
                        if nv != v:                                          # counted up in place: a second visit with another value is a loop
                            key = (i << 16) | 0xffff; h = ((key * np.int64(0x1E3779B97F4A7C15)) ^ loc) >> 30 & mask; k = 0
                            while H[h] == q + 1:
                                if HA[h] == key and HV[h] == loc: k = 1; break
                                h = (h + 1) & mask
                            if k: alive = False; ev[ne, 0] = q; ev[ne, 1] = i; ev[ne, 2] = 13; ev[ne, 3] = nv; ne += 1
                            else: H[h] = q + 1; HA[h] = key; HV[h] = loc
                        v = nv
                    elif dd & L: alive = False
                elif dd & L: alive = False
            elif ra == 1:                                                   # stack place, number = displacement of the word
                w = 64 + ((di + 0x8000) >> 2)
                if op in (32, 33, 34, 35, 40, 41, 42, 43) and w == loc or op == 58 and w + 1 == loc: st[p, 0] = i + 1; st[p, 1] = rd; st[p, 2] = v; p += 1
                elif op == 36 and w == loc or op == 62 and x & 3 == 0 and (w == loc or w + 1 == loc): alive = False
                elif dd & 2: alive = False
            elif dd & 2: alive = False
            if not alive: continue
            call = (x & 1) and (op == 18 or op == 16 or (op == 19 and (xo == 16 or xo == 528)))
            if (call or op == 17) and loc < 32 and (vol >> loc) & 1:
                if 3 <= loc <= 10:
                    ev[ne, 0] = q; ev[ne, 1] = i; ev[ne, 2] = 9; ev[ne, 3] = v; ne += 1
                    if op == 18 and 0 <= (v >> 2) - BW < len(DATA) and DATA[(v >> 2) - BW]:
                        t = ((x & 0x3fffffc) ^ 0x2000000) - 0x2000000; st[p, 0] = (t >> 2) - BW if x & 2 else i + (t >> 2); st[p, 1] = loc; st[p, 2] = v; p += 1
                continue
            fall, t1 = succ(x, i, BW)
            if fall: st[p, 0] = i + 1; st[p, 1] = loc; st[p, 2] = v; p += 1
            if t1 >= 0: st[p, 0] = t1; st[p, 1] = loc; st[p, 2] = v; p += 1
            if SW[i] >= 0:
                for k in range(TP[SW[i]], TP[SW[i] + 1]): st[p, 0] = TT[k]; st[p, 1] = loc; st[p, 2] = v; p += 1
        steps += cnt
    return ne, steps

# ---------------------------------------------------------------- 7: both programs side by side
@nb.njit(cache=True)
def trial(Wo, Wn, starts, steps, seed, BW, ent, res, seen, SW, TP, TT):
    """walks old and new program along the same random ways. No map: the instruction words themselves have to agree, branches are worked out in both programs with the same random condition bit and counter state.
    starts: pairs (old index, new index); ent: pairs of descriptor entries for calls over a pointer. seen: marks the visited instructions of the new program. returns (0, steps) or (1 .., old index, new index)"""
    np.random.seed(seed); n = len(Wo); so = np.zeros(64, np.int64); sn = np.zeros(64, np.int64); total = 0; nw = 0; a = np.int64(0); b = np.int64(0); d = 0; left = 0
    while total < steps:
        if left <= 0: q = np.random.randint(len(starts)); a = starts[q, 0]; b = starts[q, 1]; d = 0; left = 3000; nw += 1
        left -= 1; k = 0
        while 0 <= a < n and Wo[a] >> 26 == 18 and not Wo[a] & 1 and k < 64:                     # plain jumps do nothing else
            t = ((Wo[a] & 0x3fffffc) ^ 0x2000000) - 0x2000000; a = (t >> 2) - BW if Wo[a] & 2 else a + (t >> 2); k += 1
        k2 = 0
        while 0 <= b < n and k2 < 200:
            y = Wn[b]
            if y >> 26 == 18 and not y & 1: t = ((y & 0x3fffffc) ^ 0x2000000) - 0x2000000; b = (t >> 2) - BW if y & 2 else b + (t >> 2); k2 += 1
            elif ((y & 0xfc0007ff) == 0x7c00022c or (y & 0xfc0007ff) == 0x7c0001ec) and 0 <= a < n and Wo[a] != y: b += 1; k2 += 1          # added prefetch
            else: break
        if k >= 64 or k2 >= 200:
            if (k >= 64) != (k2 >= 200): res[0] = a; res[1] = b; return 1, total, nw                # only one of them hangs in an endless loop
            left = 0; continue
        total += 1
        if not (0 <= a < n and 0 <= b < n): res[0] = a; res[1] = b; return 2, total, nw
        x = Wo[a]; y = Wn[b]; op = x >> 26; bo = (x >> 21) & 31; xo = (x >> 1) & 1023; seen[b] = 1
        if op == 16:
            if y >> 26 != 16 or (x >> 16 & 31) != (y >> 16 & 31) or (x & 1) != (y & 1): res[0] = a; res[1] = b; return 3, total, nw
            bit = np.random.randint(2); zero = np.random.randint(4) == 0; r0 = a + 1; r1 = b + 1
            for w in range(2):
                z = x if w == 0 else y; o = (z >> 21) & 31; ok = True
                if not o & 4: ok = zero if o & 2 else not zero
                if not o & 16: ok = ok and bit == (o >> 3 & 1)
                if ok:
                    t = ((z & 0xfffc) ^ 0x8000) - 0x8000; c = a if w == 0 else b; t = (t >> 2) - BW if z & 2 else c + (t >> 2)
                    if w == 0: r0 = t
                    else: r1 = t
            if ((x >> 23) & 1) != ((y >> 23) & 1): res[0] = a; res[1] = b; return 4, total, nw         # one of them counts CTR down, the other does not
            if x & 1: left = 0; continue
            a = r0; b = r1; continue
        if op == 18:                                                         # call
            if y >> 26 != 18 or not y & 1: res[0] = a; res[1] = b; return 3, total, nw
            t = ((x & 0x3fffffc) ^ 0x2000000) - 0x2000000; t = (t >> 2) - BW if x & 2 else a + (t >> 2); s = ((y & 0x3fffffc) ^ 0x2000000) - 0x2000000; s = (s >> 2) - BW if y & 2 else b + (s >> 2)
            if d < 64 and np.random.randint(8): so[d] = a + 1; sn[d] = b + 1; d += 1; a = t; b = s
            else: a += 1; b += 1
            continue
        if x != y: res[0] = a; res[1] = b; return 5, total, nw
        if x == 0x7fe00008: left = 0; continue
        if op == 19 and (xo == 16 or xo == 528):
            if x & 1:                                                         # call over a pointer
                if d < 64 and len(ent) and np.random.randint(4) == 0: q = np.random.randint(len(ent)); so[d] = a + 1; sn[d] = b + 1; d += 1; a = ent[q, 0]; b = ent[q, 1]
                else: a += 1; b += 1
                continue
            if (bo & 0x14) != 0x14 and np.random.randint(2): a += 1; b += 1; continue
            if xo == 528 and SW[a] >= 0: a = TT[np.random.randint(TP[SW[a]], TP[SW[a] + 1])]; b = a; continue      # switch: the table is the old one, so both go on at an original address
            if xo == 16 and d > 0: d -= 1; a = so[d]; b = sn[d]; continue
            left = 0; continue
        a += 1; b += 1
    return 0, total, nw

# ================================================================ the old program
class Bad(Exception): pass
def elf(f):
    """program headers [type, flags, offset, address, physical, file size, memory size, alignment] and their place in the file"""
    if len(f) < 0x200 or bytes(f[:7]) != b'\x7fELF\x02\x02\x01': raise Bad('not a 64 bit big endian ELF file')
    ph, = struct.unpack_from('>Q', f, 32); n, = struct.unpack_from('>H', f, 56); return ph, [list(struct.unpack_from('>IIQQQQQQ', f, ph + 56 * i)) for i in range(n)]
def words(f, off, size): return np.frombuffer(f, '>u4', size // 4, off).astype(np.int64)
def branches(W):
    """target address of every direct branch or -1, True where the straight way ends"""
    op = W >> 26; A = np.arange(len(W), dtype=np.int64) * 4 + B; tg = np.full(len(W), -1, np.int64); k = np.flatnonzero(op == 18); x = W[k]; tg[k] = sx26(x) + np.where(x & 2, 0, A[k]); k = np.flatnonzero(op == 16); x = W[k]; tg[k] = sx14(x) + np.where(x & 2, 0, A[k])
    xo = (W >> 1) & 1023; al = ((W >> 21) & 0x14) == 0x14; nl = (W & 1) == 0; return tg, nl & ((op == 18) | (al & ((op == 16) | ((op == 19) & ((xo == 16) | (xo == 528)))))) | (W == TRAP)
class Reach:
    """marks everything that can be executed from the given addresses on"""
    def __init__(s, W): s.W = W; s.m = np.zeros(len(W), np.uint8); s.R = s.m.view(bool); s.st = np.zeros(2 * len(W) + 100000, np.int64); s.out = []
    def add(s, seeds):
        q = np.unique(np.array(list(seeds), np.int64)); s.out += [int(x) for x in q[q & 3 != 0]]; q = (q - B) // 4; s.st[:len(q)] = q; bad = np.zeros(64, np.int64); s.out += [B + 4 * int(x) for x in bad[:mark(s.W, s.m, s.st, len(q), B // 4, bad)]]; return s

class Old:
    """everything that has to be known about the program before the change. room = (first, end) address of the SPE programs that were moved away"""
    def __init__(s, f, room):
        s.f = f; s.lo, s.hi = room; s.phoff, s.ph = elf(f); p0, p1 = s.ph[:2]; s.notes = []; s.bad = []
        if p0[0] != 1 or p0[2] or p0[3] != B or p1[0] != 1 or p1[3] != 0xdd0000 or not any(x[0] == 1 and not x[5] and not x[6] for x in s.ph[2:3]): raise Bad('old file: unexpected program headers')
        if not (MAXROOM[0] <= s.lo < s.hi <= MAXROOM[1] and not (s.lo | s.hi) & 0x7f): raise Bad('room %x..%x is not inside the SPE programs' % (s.lo, s.hi))
        s.W = words(f, 0, p0[5]); s.n = len(s.W); s.end = B + 4 * s.n; s.D = words(f, p1[2], p1[5]); s.DB = p1[3]; o = (OPD - s.DB) // 4; s.opd = s.D[o:o + OPDN // 4].reshape(-1, 2); s.toc = int(s.opd[0, 1])
        if (s.opd[:, 1] != s.toc).any(): raise Bad('descriptors with different TOC values')
        s.shape(); s.code(); s.refs(); s.lr(); s.read(); s.desc()
    def w(s, a): return int(s.W[(a - B) // 4])
    def shape(s):
        """the code sections as the section headers of the file say"""
        sh, = struct.unpack_from('>Q', s.f, 40); n, = struct.unpack_from('>H', s.f, 60); H = [struct.unpack_from('>IIQQQQ', s.f, sh + 64 * i) for i in range(n)]; X = sorted((h[3], h[3] + h[5]) for h in H if h[1] == 1 and h[2] & 4); M = []
        for a, b in X:
            if M and a - M[-1][1] < 0x40: M[-1][1] = b
            else: M.append([a, b])
        if tuple(tuple(m) for m in M) != TEXT: raise Bad('code sections are not where they are expected: ' + ' '.join('%x..%x' % tuple(m) for m in M))
        if not any(h[3] == OPD and h[5] == OPDN for h in H): raise Bad('no descriptor section at %x' % OPD)
        A = np.arange(s.n, dtype=np.int64) * 4 + B; s.A = A; s.area = np.zeros(s.n, bool)
        for a, b in TEXT + ((OWN, s.end),): s.area |= (A >= a) & (A < b)
    def code(s):
        """what is program and what is constant inside the text: follow everything from the descriptors on, including the switch tables behind bctr"""
        r = Reach(s.W); r.add([int(x) for x in s.opd[:, 0] if x] + [TEXT[1][0]]); D = s.D.copy(); o = (OPD - s.DB) // 4; D[o:o + OPDN // 4] = 0; ptr = set(int(x) for x in D[(D >= TEXT[0][0]) & (D < STUBS[0])]); s.tab = {}
        s.sw = np.full(s.n, -1, np.int64); s.tp = s.tt = np.zeros(1, np.int64)
        while True:
            k = np.flatnonzero(r.R & (s.A >= OWN)); k = k[(s.W[k] >> 26 == 15) & (s.W[k] >> 16 & 31 == 0)]; E = s.follow(s.W, np.stack([k + 1, s.W[k] >> 21 & 31, sx16(s.W[k]) << 16], 1)); own = E[(E[:, 2] == 7) & ((E[:, 3] >= TEXT[0][0]) & (E[:, 3] < STUBS[0]) | (E[:, 3] >= OWN) & (E[:, 3] < s.end)), 3]       # our own code may call functions over their address (hooks of the measuring tool)
            new = [int(a) for a in s.A[r.R & (s.W == 0x4e800420)] if int(a) + 4 in ptr and int(a) not in s.tab]; go = [int(x) for x in np.unique(own) if x & 3 == 0 and not r.R[(x - B) // 4]]
            for a in new:                                                 # words behind bctr: distance of every case from the table
                t0 = a + 4; T = []; t = t0
                while not r.R[(t - B) // 4] and (not T or t < min([y for y in T if y > a] or [1 << 40])):
                    v = s.w(t); v = (v ^ 0x80000000) - 0x80000000; y = t0 + v
                    if v & 3 or not TEXT[0][0] <= y < STUBS[0] or abs(v) > 0x20000: break
                    T.append(y); t += 4
                s.tab[a] = (t0, T); go += T
                if not T: raise Bad('switch at %x without a table' % a)
            if not go: break
            r.add(go)
        s.R = r.R & s.area; s.own = [int(x) for x in np.unique(own)]
        if r.out or (r.R & ~s.area).any(): s.bad.append(('old', int((s.A[r.R & ~s.area].tolist() + r.out)[0]), 'the old program runs out of its code sections here'))
        op = s.W >> 26; un = np.isin(op, (0, 1, 5, 6, 9, 22, 56, 57, 60, 61)) & s.R; un[(0x90b204 - B) // 4] = False                     # 90b204: a deliberate invalid instruction of a library
        for a in s.A[un][:5]: s.bad.append(('old', int(a), 'no instruction, but it can be reached'))
        P = [0]; T = []
        for k, (a, (t0, L)) in enumerate(sorted(s.tab.items())): s.sw[(a - B) // 4] = k; T += [(y - B) // 4 for y in L]; P.append(len(T))
        s.tp = np.array(P, np.int64); s.tt = np.array(T or [0], np.int64); s.tg, s.fin = branches(s.W)
        c = s.R & (op == 18) & (s.W & 1 == 1); s.fn = np.unique(np.concatenate([s.opd[:, 0][s.opd[:, 0] > 0], s.tg[c], [TEXT[1][0]], own])); s.fn = s.fn[(s.fn >= B) & (s.fn < s.end)]
    def follow(s, W, src, data=None, limit=300000):
        ev = np.zeros((max(200000, 40 * len(src)), 4), np.int64); H = np.zeros(1 << 20, np.int64); ne, st = walk(W, T31, src, ev, H, np.zeros_like(H), np.zeros_like(H), s.sw, s.tp, s.tt, B // 4, limit, np.zeros(1, np.uint8) if data is None else data); E = ev[:ne]
        if (E[:, 2] == 12).any(): s.bad.append(('old', B + 4 * int(E[E[:, 2] == 12][0, 1]), 'following a constant took too many steps'))
        return E
    def lis(s, W, lo, hi, where):
        """places that load the upper half of an address in lo..hi (the lower half has a sign)"""
        h = sx16(W) << 16; return np.flatnonzero(where & (W >> 26 == 15) & (W >> 16 & 31 == 0) & (h > lo - 0x8000 - 0x10000) & (h < hi + 0x8000))
    def refs(s):
        """who builds an address inside the room? -> s.ref: {address of lis: [(address of the second half, value)]}"""
        s.ref = {}; k = s.lis(s.W, s.lo, s.hi, s.area); E = s.follow(s.W, np.stack([k + 1, s.W[k] >> 21 & 31, sx16(s.W[k]) << 16], 1)); In = (E[:, 3] >= s.lo) & (E[:, 3] < s.hi); full = np.isin(E[:, 2], (1, 2, 3))
        for q in np.unique(E[In & full, 0]): s.ref[B + 4 * int(k[q])] = sorted(set((B + 4 * int(e[1]), int(e[3])) for e in E[(E[:, 0] == q) & full]))
        for a, L in s.ref.items():
            for b, v in L:
                if not s.lo <= v < s.hi: s.bad.append(('ref', a, 'this lis is used for %x in the room and for %x outside' % ([y for _, y in L if s.lo <= y < s.hi][0], v)))
        for e in E[~full]:                                                   # the upper half alone used in another way
            a = B + 4 * int(k[e[0]]); w = s.lo <= e[3] < s.hi
            if w and a not in s.ref: s.bad.append(('ref', a, 'value %x may be an address in the room (used at %x)' % (e[3], B + 4 * int(e[1]))))
            if not w and a in s.ref: s.bad.append(('ref', a, 'the upper half of the SPE address is also used at %x (value %x)' % (B + 4 * int(e[1]), e[3])))
        o = np.flatnonzero(s.area & (s.W >> 26 == 25) & (s.W & 0xffff >= s.lo >> 16) & (s.W & 0xffff <= s.hi >> 16) & s.R)
        for i in o:
            if (int(s.W[i]) & 0xffff) << 16 | 0xffff >= s.lo: s.bad.append(('ref', B + 4 * int(i), 'oris builds an address that may be in the room'))
        o = np.flatnonzero(s.R & (s.W >> 26 == 15) & (s.W >> 16 & 31 == 2)); o = o[(s.toc + (sx16(s.W[o]) << 16) + 0x8000 > s.lo) & (s.toc + (sx16(s.W[o]) << 16) - 0x8000 < s.hi)]
        for i in o: s.bad.append(('ref', B + 4 * int(i), 'address in the room built from the TOC'))
        s.dref = s.datawords(s.f, s.ph)
        for a, v in s.dref:
            if not any(x <= a < y for x, y, _ in TABLES): s.bad.append(('ref', a, 'data word %08x may be an address in the room' % v))
    def datawords(s, f, ph):
        """all words of the file that have a value inside the room, without headers"""
        L = []
        for p in ph:
            if p[0] != 1 or not p[5]: continue
            X = words(f, p[2], p[5] & ~3); k = np.flatnonzero((X >= s.lo) & (X < s.hi)); L += [(p[3] + 4 * int(i), int(X[i])) for i in k if p[3] + 4 * int(i) >= TEXT[0][0]]
        return L
    def lr(s):
        """5: return address as data. s.lrbad = [(address, text)]"""
        ENT = np.zeros(s.n, np.uint8); ENT[(s.fn - B) // 4] = 1; ev = np.zeros((s.n, 3), np.int64); ne, s.lrseen = flow_lr(s.W, T31, (s.fn - B) // 4, ENT, s.sw, s.tp, s.tt, ev, B // 4); txt = ('', 'is used by an instruction', 'is stored at an unknown stack place', 'is stored outside the stack', 'is moved to CTR', 'is handed to a function', '(that of a called function) is read', ': walk through the stack frames', 'is the result of a function')
        s.lrbad = [(B + 4 * int(i), 'return address %s (%s)' % (txt[k], ' '.join('r%d' % r for r in range(32) if h >> r & 1))) for i, k, h in ev[:ne].tolist()]
        k = np.flatnonzero(s.R & (s.tg == s.A + 4) & (s.W & 1 == 1)); s.lrbad += [(B + 4 * int(i), 'call of the next instruction: code asks for its own address') for i in k]
        s.mflr = int((s.R & (s.W & 0xfc1fffff == 0x7c0802a6)).sum())
    def func(s, a):
        """extent of the function around an address: from the last known function start to the next one"""
        i = bisect.bisect_right(s.fn, a) - 1; return int(s.fn[i]), int(s.fn[i + 1]) if i + 1 < len(s.fn) else s.end
    def desc(s):
        """s.dread = {address of a descriptor: place} for descriptors whose entry word is not only loaded for a call (the game uses one of them as "start of the program code")"""
        lo, hi = OPD, OPD + OPDN; k = s.lis(s.W, lo, hi, s.R); t = np.flatnonzero(s.R & (s.W >> 26 == 32) & (s.W >> 16 & 31 == 2)); ea = s.toc + sx16(s.W[t]); ok = (ea >= s.DB) & (ea < s.DB + 4 * len(s.D)); t, ea = t[ok], ea[ok]; v = s.D[(ea - s.DB) // 4]; ok = (v >= lo) & (v < hi)
        E = s.follow(s.W, np.concatenate([np.stack([k + 1, s.W[k] >> 21 & 31, sx16(s.W[k]) << 16], 1), np.stack([t[ok] + 1, s.W[t[ok]] >> 21 & 31, v[ok]], 1)])); E = E[(E[:, 3] >= lo) & (E[:, 3] < hi)]; s.dread = {}; L = collections.defaultdict(set)
        for e in E[np.isin(E[:, 2], (2, 3, 4, 5))]:
            i, kind, v = int(e[1]), int(e[2]), int(e[3])
            if kind == 2 and int(s.W[i]) >> 26 == 32:
                if v - lo & 7 == 0: L[i].add(v)
            else: s.dread[v - (v - lo & 7)] = B + 4 * i                           # written, or read in a strange way
        if L:
            i = np.array(sorted(L)); F = s.follow(s.W, np.stack([i + 1, s.W[i] >> 21 & 31, np.full(len(i), 0x5a5a5a5a)], 1))
            for e in F:
                if e[2] not in (7, 9): s.dread.update({v: B + 4 * int(e[1]) for v in L[int(i[e[0]])]})
    # ------------------------------------------------ 6: text that is read as data
    def before(s, a):
        if not hasattr(s, 'pre'): k = np.flatnonzero(s.R & (s.tg > 0) & ((s.W & 1 == 0))); o = np.argsort(s.tg[k], kind='stable'); s.pre = k[o], s.tg[k[o]]; s.tabt = collections.defaultdict(list); [s.tabt[y].append(b) for b, (t0, L) in s.tab.items() for y in set(L)]
        i = (a - B) // 4; P = [a - 4] if s.R[i - 1] and not s.fin[i - 1] else []; ks, ts = s.pre; x = np.searchsorted(ts, a)
        while x < len(ts) and ts[x] == a: P.append(B + 4 * int(ks[x])); x += 1
        return P + s.tabt.get(a, [])
    def value(s, a, r, depth=0):
        """all constants register r can hold in front of address a, None = not (only) constants"""
        seen = set(); st = s.before(a); V = set()
        if not st: return None
        while st:
            b = st.pop()
            if b in seen: continue
            seen.add(b); x = s.w(b); u, d, k = regs(np.int64(x), T31); op = x >> 26
            if x & 1 and (op == 18 or op == 19 and x >> 1 & 1023 in (16, 528)): d = 0x1ff9
            if len(seen) > 20000: return None
            if d >> r & 1:
                if op == 14 and not x >> 16 & 31: V.add(sx16(x)); continue
                if op in (12, 14) and depth < 6:
                    q = s.value(b, x >> 16 & 31, depth + 1)
                    if q is None: return None
                    V |= {v + sx16(x) for v in q}; continue
                return None
            P = s.before(b)
            if not P: return None
            st += P
        return V
    def lanes(s, a, vr):
        """which of the four words of vector register vr are used behind address a (followed to its next writing)"""
        seen = set(); st = [(a - B) // 4 + 1]; U = set()
        while st:
            i = st.pop()
            if i in seen or not 0 <= i < s.n: continue
            seen.add(i); x = int(s.W[i]); op = x >> 26; end = 0
            if len(seen) > 20000: return {0, 1, 2, 3}
            if op == 4:
                lo = x & 0x7ff; va, vb, vc = x >> 16 & 31, x >> 11 & 31, x >> 6 & 31
                if lo in (652, 588, 524):                                   # vspltw, vsplth, vspltb: one element
                    if vb == vr: U.add(va >> {652: 0, 588: 1, 524: 2}[lo] & 3)
                elif lo in (780, 844, 908) or lo == 1220 and va == vb: pass   # vspltis, vxor of a register with itself: no source
                elif lo in (266, 330, 394, 458, 522, 586, 650, 714, 526, 590, 654, 718, 846, 974, 778, 842, 906, 970): U |= {0, 1, 2, 3} if vb == vr else set()          # one source
                elif vr in (va, vb) or x & 63 >= 32 and x & 63 != 44 and vr == vc: U |= {0, 1, 2, 3}      # 44 = vsldoi, a number instead of the third register
                end = x >> 21 & 31 == vr and lo != 1604                      # 1604 = mtvscr writes no register
            elif op == 31 and x >> 21 & 31 == vr:
                xo = x >> 1 & 1023
                if xo in (135, 167, 199, 231, 487, 647, 679, 903, 935): U |= {0, 1, 2, 3}
                elif xo in (6, 7, 38, 39, 71, 103, 359, 519, 551, 775, 807): end = 1
            elif op in (16, 18) and x & 1:                                   # call: the called function may use it as an argument, afterwards v0..v19 are lost
                if 2 <= vr <= 13: st.append((int(s.tg[i]) - B) // 4)
                if vr < 20: end = 1
            elif op == 19 and x >> 1 & 1023 in (16, 528) and s.sw[i] < 0:      # unknown function: arguments v2..v13; return: result v2
                if 2 <= vr <= (13 if x & 1 or x >> 1 & 1023 == 528 else 2): U |= {0, 1, 2, 3}
                if vr < 20 and x & 1: end = 1
            if end or U == {0, 1, 2, 3}: continue
            f, t = succ(np.int64(x), np.int64(i), B // 4)
            if f: st.append(i + 1)
            if t >= 0: st.append(int(t))
            if s.sw[i] >= 0: st += [int(y) for y in s.tt[s.tp[s.sw[i]]:s.tp[s.sw[i] + 1]]]
        return U
    def read(s):
        """s.rd = {address of an instruction word that is read as data and matters: text}, s.const = words that are read as data"""
        lo, hi = TEXT[0]; k = s.lis(s.W, lo, hi, s.R); src = np.stack([k + 1, s.W[k] >> 21 & 31, sx16(s.W[k]) << 16], 1); t = np.flatnonzero(s.R & (s.W >> 26 == 32) & (s.W >> 16 & 31 == 2)); ea = s.toc + sx16(s.W[t]); ok = (ea >= s.DB) & (ea < s.DB + 4 * len(s.D)); t, ea = t[ok], ea[ok]; v = s.D[(ea - s.DB) // 4]; ok = (v >= lo) & (v < hi)
        E = s.follow(s.W, np.concatenate([src, np.stack([t[ok] + 1, s.W[t[ok]] >> 21 & 31, v[ok]], 1)]), (s.area & ~s.R & (s.A < hi)).astype(np.uint8)); E = E[(E[:, 3] >= lo - 16) & (E[:, 3] < hi)]; s.rd = {}; s.const = np.zeros(s.n + 8, bool); s.loads = 0; s.part = {}
        size = {33: 4, 34: 1, 35: 1, 40: 2, 41: 2, 42: 2, 43: 2, 38: 1, 39: 1, 44: 2, 45: 2, 50: 8, 51: 8, 54: 8, 55: 8, 62: 8}; sx = {87: 1, 119: 1, 279: 2, 311: 2, 343: 2, 375: 2, 215: 1, 247: 1, 407: 2, 439: 2, 790: 2, 918: 2, 21: 8, 53: 8, 599: 8, 631: 8, 84: 8, 149: 8, 181: 8, 214: 8, 727: 8, 759: 8}
        full, left, right, small, hint = (103, 359, 231, 487), (519, 775, 647, 903), (551, 807, 679, 935), (71, 39, 7, 199, 167, 135), (6, 38, 246, 278, 342, 374, 54, 86, 470)
        for i, kind, v in sorted(set((int(e[1]), int(e[2]), int(e[3])) for e in E if e[2] in (2, 3, 4, 5))):
            a = B + 4 * i; x = int(s.W[i]); op, xo = x >> 26, x >> 1 & 1023
            if op == 31 and xo in hint: continue
            if kind < 4: P = [v]                                            # the address is known completely
            else:
                if not lo <= v < hi: continue
                q = [y for y in (s.value(a, x >> 16 & 31), s.value(a, x >> 11 & 31)) if y is not None and all(abs(z) < 0x10000 for z in y)]
                if q: P = [v + y for y in q[0]]
                elif s.R[(v - B) // 4]: continue                             # an offset or the size of something, no address of a constant
                else:                                                       # a table: it ends where the program goes on
                    e = (v - B) // 4
                    while not s.R[e]: s.const[e] = True; e += 1
                    P = [(B + 4 * e) & ~15] if xo in full + left + right and B + 4 * e & 15 else []
            for ea in P:
                b0, b1 = (ea, ea + (size.get(op, 4) if op != 58 or x & 3 == 2 else 8)) if op != 31 else (ea & ~15, (ea & ~15) + 16) if xo in full else (ea, (ea & ~15) + 16) if xo in left else (ea & ~15, ea) if xo in right else (ea & ~3, (ea & ~3) + 4) if xo in small else (ea & ~127, (ea & ~127) + 128) if xo in (982, 1014) else (ea, ea + sx.get(xo, 4))
                if b1 <= b0: continue
                j0, j1 = max((b0 - B) // 4, 0), min((b1 - 1 - B) // 4 + 1, s.n); s.const[j0:j1] = True; s.loads += 1; C = [B + 4 * j for j in range(j0, j1) if s.R[j]]
                if C and op == 31 and xo in full[:2] + left[:2]:            # vector load that also catches program words: are these elements used?
                    U = s.lanes(a, x >> 21 & 31); [s.part.setdefault(c, []).append(a) for c in C]; C = [c for c in C if (c - (b0 & ~3)) // 4 in U]
                for c in C: s.rd[c] = ('is read as data at %x' if kind in (2, 4) else 'may be written at %x') % a

# ================================================================ the comparison
def cond(bo):
    """(tests condition, wanted bit, counts CTR, wants zero, hint)"""
    c, k = not bo & 16, not bo & 4; h = bo & 3 if c and not k else (bo >> 2 & 2 | bo & 1) if k and not c else 0; return c, bo >> 3 & 1 if c else 0, k, bo >> 1 & 1 if k else 0, h
def inverted(bo):
    """the same test the other way round with the hint turned as well; None if one instruction cannot say it"""
    c, _, k, _, h = cond(bo)
    if c == k or h == 1: return None                                         # always, or condition and counter together; hint 01 is reserved
    return (bo ^ (8 if c else 2)) ^ (1 if h & 2 else 0)
def check(O, new, M, steps=3000000, seed=1, always=False, allow=()):
    """O = Old(...), new = bytes of the new file, M = map. steps: length of the trial walk, it is only done if everything else is right (or always). allow: addresses out of LRKNOWN whose function may be copied. returns violations [(kind, address, text)], numbers, notes"""
    V = []; N = collections.OrderedDict(); notes = list(O.notes); lo, hi = O.lo, O.hi; V += O.bad
    bad = lambda kind, a, t: V.append((kind, a, t))
    hx = lambda x: int(x, 16) if isinstance(x, str) else int(x)
    # ---- the claims of the map
    try:
        room = [hx(x) for x in M['room']]; Run = [tuple(hx(x) for x in q) for q in M['map']]; Glue = [(hx(q[0]), q[1]) for q in M['glue']]; Ins = [hx(x) for x in M['insert']]; Chg = {hx(k): (hx(v[0]), hx(v[1])) for k, v in M['old_changed'].items()}; Dsc = {hx(k): (hx(v[0]), hx(v[1])) for k, v in M['opd'].items()}
        if any(len(q) != 3 for q in Run): raise ValueError('a run needs three addresses')
    except (KeyError, ValueError, TypeError, IndexError, AttributeError) as e: return [('map', 0, 'cannot be read: %r' % e)], N, notes
    if room != [lo, hi]: bad('map', room[0], 'another room than %x..%x' % (lo, hi))
    r0, r1 = (lo - B) // 4, (hi - B) // 4; cls = np.zeros(O.n, np.uint8); eq = np.zeros(O.n, np.int64)
    for a, b, o in Run:
        if a & 3 or b & 3 or o & 3 or not lo <= a < b <= hi: bad('map', a, 'run %x..%x is not inside the room' % (a, b)); continue
        i, j = (a - B) // 4, (b - B) // 4; o1 = o + b - a
        if not (B <= o and o1 <= O.end) or o < hi and o1 > lo: bad('map', a, 'claims to be a copy of %x..%x, there is no code' % (o, o1)); continue
        if cls[i:j].any(): bad('map', a, 'two claims for the same place'); continue
        cls[i:j] = 1; eq[i:j] = o + 4 * np.arange(j - i)
    for L, c, nm in (([a for a, _ in Glue], 2, 'glue'), (Ins, 3, 'insert')):
        for a in L:
            if a & 3 or not lo <= a < hi: bad('map', a, nm + ' outside the room')
            elif cls[(a - B) // 4]: bad('map', a, 'two claims for the same place')
            else: cls[(a - B) // 4] = c
    # ---- 1: the files
    try: phoff, ph = elf(new)
    except (Bad, struct.error) as e: return V + [('file', 0, str(e))], N, notes
    if phoff != O.phoff or len(ph) != len(O.ph) or any(ph[k] != O.ph[k] for k in range(len(ph)) if k != 2): return V + [('file', 0, 'program headers changed (only the third one may change)')], N, notes
    L0 = len(O.f)
    if len(new) < L0: return V + [('file', 0, 'new file is shorter')], N, notes
    a0 = np.frombuffer(O.f, np.uint8); a1 = np.frombuffer(new, np.uint8); d = a0 != a1[:L0]; q = ph[2]; lead = lo & 0xffff; size = (lead + hi - lo + 15) & ~15; va = q[3]; delta = va - (lo & ~0xffff); used = [(p[3], p[3] + p[6]) for k, p in enumerate(O.ph) if p[0] == 1 and p[6] and k != 2]
    want = [1, 0x00400005, (L0 + 0xffff) & ~0xffff, va, va, size, size, 0x10000]; moved = q == want and not va & 0xffff and va >= (max(b for _, b in used) + 0xffff & ~0xffff) and va + size <= 0x10000000
    if not moved: bad('segment', va, 'third program header is %s' % ' '.join('%x' % x for x in q))
    d[O.phoff + 112:O.phoff + 168] = False
    if moved:
        o = want[2]
        if len(new) != o + size: bad('file', 0, 'file length %x instead of %x' % (len(new), o + size))
        if a1[L0:o].any(): bad('file', L0, 'filling in front of the third segment is not zero')
        if a1[o:o + lead].any(): bad('move', va, 'filling in front of the moved SPE programs is not zero')
        k = np.flatnonzero(a1[o + lead:o + lead + hi - lo] != a0[lo - B:hi - B]) if len(new) >= o + size else [0]
        if len(k): bad('move', va + lead + int(k[0]), 'moved SPE program differs in %d bytes, first the one from %x' % (len(k), lo + int(k[0])))
        if a1[o + lead + hi - lo:o + size].any(): bad('move', va + size, 'filling behind the moved SPE programs is not zero')
    W = words(new, 0, O.ph[0][5])
    ref = O.W.copy(); lis = {}
    for a in O.ref:                                                          # the lis words that belong to the moved programs
        i = (a - B) // 4; x = int(ref[i]); h = (x & 0xffff) + (delta >> 16)
        if not 0 < h < 0x8000: bad('lis', a, 'the new upper half does not fit')
        ref[i] = x & 0xffff0000 | h & 0xffff; lis[a] = int(ref[i])
    d[lo - B:hi - B] = False; dt = np.flatnonzero(d[:O.n * 4]); dw = set((B + 4 * np.unique(dt // 4)).tolist()); changed = {}
    for a in sorted(dw | set(Chg)):
        i = (a - B) // 4
        if a & 3 or not B <= a < O.end or lo <= a < hi: bad('entry', a, 'claimed change is not in the original program'); continue
        x, y = int(O.W[i]), int(W[i])
        if a in lis and y == lis[a]:
            if a in Chg and Chg[a] != (x, y): bad('map', a, 'other words than claimed')
            continue
        if a not in Chg: bad('entry', a, 'word changed from %08x to %08x and the map does not say so' % (x, y)); continue
        if Chg[a][0] not in (x, int(ref[i])) or Chg[a][1] != y: bad('map', a, 'other words than claimed')
        if x == y: bad('entry', a, 'claimed as changed, but it is not'); continue
        if y >> 26 != 18 or y & 3: bad('entry', a, 'changed to %08x, only a plain jump is allowed' % y); continue
        changed[a] = a + sx26(y)
    for a, x in lis.items():
        if int(W[(a - B) // 4]) != x and a not in changed: bad('lis', a, 'still builds the old address of an SPE program (%08x instead of %08x)' % (int(W[(a - B) // 4]), x))
    dt = np.flatnonzero(d[O.n * 4:]) + O.n * 4; p1 = O.ph[1]; da = np.unique(dt // 4) * 4; dopd = {}
    for o in da.tolist():
        a = o - p1[2] + p1[3]; x, y = struct.unpack_from('>I', O.f, o)[0], struct.unpack_from('>I', new, o)[0] if o + 4 <= L0 else 0
        if not (p1[2] <= o < p1[2] + p1[5]) or not OPD <= a < OPD + OPDN: bad('file', a if o >= p1[2] else o, 'byte outside of code, room and descriptors changed (file offset %x)' % o); continue
        if a - OPD & 7: bad('opd', a, 'TOC word of a descriptor changed'); continue
        dopd[a] = (x, y)
        if a not in Dsc: bad('opd', a, 'descriptor changed from %x to %x and the map does not say so' % (x, y))
        elif Dsc[a] != (x, y): bad('map', a, 'other descriptor words than claimed')
    for a in Dsc:
        if a not in dopd: bad('opd', a, 'claimed as changed, but it is not (or no descriptor)')
    if (cls[r0:r1] == 0).any():
        k = np.flatnonzero((cls[r0:r1] == 0) & (W[r0:r1] != TRAP)) + r0
        for i in k: bad('room', B + 4 * int(i), 'neither copied nor added nor a trap word: %08x' % int(W[i]))
    # ---- 2: where does an address lead? Plain jumps and added prefetches do nothing, the first real instruction counts (as an address in the old program)
    mo, mn = {}, {}; Wo, Wn = ref, W; rng = lambda a: B <= a < O.end and not a & 3; LOOP = 1 << 40
    def old(a):
        """address of the first instruction that does something in the old program; endless loop of jumps: its smallest address + LOOP; None: no code"""
        if a in mo: return mo[a]
        way = []; x = a
        while True:
            if not rng(x) or lo <= x < hi: r = None; break
            w = int(Wo[(x - B) >> 2])
            if w >> 26 != 18 or w & 1: r = x; break
            if x in way: r = min(way[way.index(x):]) + LOOP; break
            way.append(x); x = sx26(w) + (0 if w & 2 else x)
        mo[a] = r; return r
    def neu(a):
        """the same for the new program, given as the address in the old one"""
        if a in mn: return mn[a]
        way = []; x = a
        while True:
            if not rng(x): r = None; break
            i = (x - B) >> 2; w = int(Wn[i]); c = cls[i]; inside = lo <= x < hi
            if x in way:                                                     # endless: allowed only if the old program hangs at the same place
                L = [int(eq[(y - B) >> 2]) if lo <= y < hi else y for y in way[way.index(x):] if not lo <= y < hi or cls[(y - B) >> 2] == 1]; r = old(L[0]) if L else None; r = r if r and r >= LOOP else None; break
            if inside and not c: r = None; break
            if c == 3: way.append(x); x += 4; continue
            if w >> 26 == 18 and not w & 1: way.append(x); x = sx26(w) + (0 if w & 2 else x); continue
            r = old(int(eq[i])) if inside else (x if O.area[i] else None); break
        mn[a] = r; return r
    same = lambda n, o: (lambda p, q: p is not None and p == q)(neu(n), old(o))
    sh = lambda r: 'nowhere' if r is None else 'an endless loop' if r >= LOOP else '%x' % r
    cp = np.flatnonzero(cls == 1); oi = (eq[cp] - B) // 4; x, y = ref[oi], W[cp]; op = x >> 26; isb = (op == 16) | (op == 18); N['copied instructions'] = len(cp); N['runs'] = len(Run)
    for i in cp[~O.area[oi]]: bad('copy', B + 4 * int(i), 'copy of %x, which is no program' % eq[i])
    dead = ~O.R[oi]
    if dead.any(): notes.append('%d copied words are constants or never reached code, first %x' % (int(dead.sum()), int(eq[cp[dead][0]])))
    k = np.flatnonzero(~isb & (x != y))
    for j in k: bad('copy', B + 4 * int(cp[j]), 'is %08x, the original at %x is %08x' % (y[j], eq[cp[j]], x[j]))
    # what follows: the next word is the copy of the next original, everything else is looked at one by one
    xo = (x >> 1) & 1023; ends = ((op == 19) & ((xo == 16) | (xo == 528)) & ((x >> 21 & 0x14) == 0x14) & (x & 1 == 0)) | (x == TRAP) | ((op == 18) & (x & 1 == 0)); nx = cp + 1; easy = np.zeros(len(cp), bool); w = nx < r1; easy[w] = (cls[nx[w]] == 1) & (eq[nx[w]] == eq[cp[w]] + 4); inv = drop = pool = 0
    for j in np.flatnonzero(~isb & ~ends & ~easy):
        a, o = B + 4 * int(cp[j]), int(eq[cp[j]])
        if not same(a + 4, o + 4): bad('fall', a, 'copy of %x: the next instruction is equivalent to %s, it has to be %s' % (o, sh(neu(a + 4)), sh(old(o + 4))))
    for j in np.flatnonzero(isb):
        a, o, p, q = B + 4 * int(cp[j]), int(eq[cp[j]]), int(x[j]), int(y[j])
        if p >> 26 != q >> 26 or (p ^ q) & 1: bad('copy', a, 'is %08x, the original at %x is %08x' % (q, o, p)); continue
        if p >> 26 == 18:
            to, tn = sx26(p) + (0 if p & 2 else o), sx26(q) + (0 if q & 2 else a)
            if p & 1:
                if not same(tn, to): bad('target', a, 'copy of %x calls %x = %s instead of %s' % (o, tn, sh(neu(tn)), sh(old(to))))
                if not easy[j] and not same(a + 4, o + 4): bad('fall', a, 'copy of the call at %x returns to %s instead of %s' % (o, sh(neu(a + 4)), sh(old(o + 4))))
            elif not same(a, o): bad('target', a, 'copy of the jump at %x leads to %s instead of %s' % (o, sh(neu(a)), sh(old(o))))
            continue
        to, tn = sx14(p) + (0 if p & 2 else o), sx14(q) + (0 if q & 2 else a); bp, bq = p >> 21 & 31, q >> 21 & 31; T, F = old(to), old(o + 4); t, f = neu(tn), neu(a + 4); stay = (bp & 0x14) == 0x14
        if p >> 16 & 31 != q >> 16 & 31: bad('copy', a, 'copy of %x tests condition bit %d instead of %d' % (o, q >> 16 & 31, p >> 16 & 31)); continue
        turn = inverted(bp) if not p & 1 else None; good = lambda u, v: u is not None and u == v
        if bq == bp and good(t, T) and (stay and not p & 1 or good(f, F)): continue
        if turn is not None and bq == turn and good(t, F) and good(f, T): inv += 1; continue
        cp_, cq_ = cond(bp), cond(bq)
        if turn is not None and bq == turn: bad('target', a, 'inverted copy of %x: jumps to %s and falls to %s instead of %s and %s' % (o, sh(t), sh(f), sh(F), sh(T)))
        elif bq == bp and not good(t, T): bad('target', a, 'copy of %x jumps to %s instead of %s' % (o, sh(t), sh(T)))
        elif bq == bp: bad('fall', a, 'copy of %x: falls to %s instead of %s' % (o, sh(f), sh(F)))
        elif cp_[:4] == cq_[:4] and good(t, T) and good(f, F) or turn is not None and cq_[:4] == cond(turn)[:4] and good(t, F) and good(f, T): bad('hint', a, 'copy of %x: wrong prediction hint (BO %s, original %s)' % (o, format(bq, '05b'), format(bp, '05b')))
        else: bad('copy', a, 'copy of %x: BO %s does not fit to %s' % (o, format(bq, '05b'), format(bp, '05b')))
    for a, kind in Glue:
        if not lo <= a < hi or cls[(a - B) // 4] != 2: continue
        q = int(W[(a - B) // 4])
        if q >> 26 != 18 or q & 3: bad('glue', a, 'added word %08x is no plain jump' % q)
        elif neu(a) is None: bad('glue', a, 'added jump leads nowhere (%x)' % (a + sx26(q)))
        pool += kind == 'pool'
    stream = 0
    for a in Ins:
        if not lo <= a < hi or cls[(a - B) // 4] != 3: continue
        q = int(W[(a - B) // 4])
        if q & 0xfc0007ff not in (0x7c00022c, 0x7c0001ec): bad('insert', a, 'added word %08x is no dcbt or dcbtst' % q)
        elif neu(a) is None: bad('insert', a, 'behind the added prefetch comes nothing')
        stream += q >> 21 & 31 != 0
    if stream: notes.append('%d added prefetches use the TH field (stream control)' % stream)
    # ---- 3: changed words and descriptors
    for a, t in changed.items():
        if not lo <= t < hi: bad('entry', a, 'the jump leads to %x, not into the room' % t)
        elif neu(a) is None or neu(a) != old(a): bad('entry', a, 'leads to a copy of %s instead of %s' % (sh(neu(a)), sh(old(a))))
        if not O.R[(a - B) // 4]: bad('read', a, 'changed word is not known as program code (constant, table or never reached)')
        elif a in O.rd: bad('read', a, 'changed word ' + O.rd[a])
    for a, (x, y) in dopd.items():
        if not x or neu(y) is None or neu(y) != old(x): bad('opd', a, 'new entry %x is equivalent to %s, the old one was %x' % (y, sh(neu(y)), x))
        elif not lo <= y < hi: bad('opd', a, 'new entry %x is not in the room' % y)
        if a in O.dread: bad('opd', a, 'this entry word is used as data at %x and must stay' % O.dread[a])
    # ---- 4: nothing else leads into the room
    tg, _ = branches(W); out = np.ones(O.n, bool); out[r0:r1] = False; k = np.flatnonzero(out & O.area & (tg >= lo) & (tg < hi))
    data = 0
    for i in k:
        if B + 4 * int(i) in changed: continue
        if W[i] == O.W[i] and not O.R[i]: data += 1                           # the same word led into an SPE program before: it cannot be a branch of the program
        else: bad('into', B + 4 * int(i), 'branch into the room (%x) that is not a changed word' % tg[i])
    if data: notes.append('%d data words outside look like branches into the room, they looked like branches into the SPE programs before' % data)
    no = p1[2] + OPD - p1[3]; nopd = words(new, no, OPDN)[::2]; r = Reach(W); r.add([int(v) for v in nopd if v] + [TEXT[1][0]] + O.own + [y for t0, L in O.tab.values() for y in L]); k = np.flatnonzero(r.R[r0:r1] & (cls[r0:r1] == 0)) + r0
    for i in k: bad('reach', B + 4 * int(i), 'can be reached, but nothing is there')
    k = np.flatnonzero(r.R & out & ~O.R & ~((W == TRAP) & O.area))
    for i in k: bad('reach', B + 4 * int(i), 'original word that could not be reached before')
    if r.out: bad('reach', r.out[0], 'a branch leads out of the program')
    N['reached instructions in the room'] = int(r.R[r0:r1].sum()); dead = int(((cls[r0:r1] != 0) & ~r.R[r0:r1]).sum())
    if dead: notes.append('%d words in the room can never be reached, first %x' % (dead, B + 4 * (r0 + int(np.flatnonzero((cls[r0:r1] != 0) & ~r.R[r0:r1])[0]))))
    # addresses of the old and the new place of the SPE programs, looked for in the new program
    area = O.area.copy(); area[r0:r1] = cls[r0:r1] != 0
    if moved and len(new) >= want[2] + size:
        for a, v in O.datawords(new, ph):
            if a in dopd: continue                                           # new entries of descriptors, looked at above
            if not (any(p <= a < e for p, e, _ in TABLES) and (a, v) in O.dref): bad('ref', a, 'word %08x may still be an address of a moved SPE program' % v)
        k = np.concatenate([O.lis(W, lo, hi, area), O.lis(W, lo + delta, hi + delta, area)]); sw = np.where(cls == 1, O.sw[np.clip((eq - B) // 4, 0, O.n - 1)], O.sw); sv, O.sw, nb_ = O.sw, sw, len(O.bad); E = O.follow(W, np.stack([k + 1, W[k] >> 21 & 31, sx16(W[k]) << 16], 1)) if len(k) else np.zeros((0, 4), np.int64); O.sw = sv
        if len(O.bad) > nb_: bad('ref', O.bad[nb_][1], O.bad[nb_][2]); del O.bad[nb_:]
        full = np.isin(E[:, 2], (1, 2, 3)); good = {(a, b): v + delta for a, L in O.ref.items() for b, v in L}; seen = set(); org = lambda a: int(eq[(a - B) // 4]) if lo <= a < hi else a
        for e in E[(E[:, 3] >= lo) & (E[:, 3] < hi)]:
            a = B + 4 * int(k[e[0]]); bad('ref', a, 'still builds %x, an old address of an SPE program (at %x)' % (e[3], B + 4 * int(e[1])))
        for e in E[(E[:, 3] >= lo + delta) & (E[:, 3] < hi + delta) & full]:
            a, b = B + 4 * int(k[e[0]]), B + 4 * int(e[1]); w = (org(a), org(b))
            if good.get(w) != int(e[3]): bad('ref', a, 'builds %x in the moved SPE programs (at %x), the old program did not' % (e[3], b))
            seen.add(w)
        for w in good:
            if w not in seen and w[0] not in changed and w[1] not in changed and not any(w[0] < c <= w[1] for c in changed): bad('ref', w[0], 'the new address %x is not built any more' % good[w])
    # ---- 5: own address as data
    cpy = np.zeros(O.n, bool); cpy[oi] = True
    for a, t in O.lrbad:
        f0, f1 = O.func(a)
        if a >= OWN: notes.append('own code at %x: %s' % (a, t))
        elif a not in LRKNOWN: bad('lr', a, t + ' in the function %x' % f0)
        if cpy[(f0 - B) // 4:(f1 - B) // 4].any():
            x = 'copied function %x..%x: %s (%s)' % (f0, f1, t, LRKNOWN.get(a, 'unknown use'))
            if a in allow and a in LRKNOWN: notes.append('%x allowed: %s' % (a, x))
            else: bad('lr', a, x)
    # ---- 7: walk both
    if steps and (always or not V):
        i4 = lambda x: (int(x) - B) // 4; ent = [(i4(x), i4(y)) for x, y in zip(O.opd[:, 0], nopd) if x]; S = [(i4(a), i4(a)) for a in changed]; S = (S * (len(ent) // max(len(S), 1) + 1) + ent)      # starts: the changed places and all descriptors, half of each
        res = np.zeros(2, np.int64); seen = np.zeros(O.n, np.uint8); c, st, nw = trial(ref, W, np.array(S, np.int64), steps, seed, B // 4, np.array(ent, np.int64), res, seen, O.sw, O.tp, O.tt); N['side by side'] = '%d instructions on %d ways, %d of %d copied instructions seen' % (st, nw, int(seen[cp].sum()), len(cp))
        if c: bad('trial', B + 4 * int(res[1]), 'walking both programs side by side: old %x and new %x differ (%d)' % (B + 4 * int(res[0]), B + 4 * int(res[1]), c))
    N['inverted branches'] = inv; N['added jumps'] = len(Glue) - pool; N['pool entries'] = pool; N['added prefetches'] = len(Ins); N['changed original words'] = len(changed); N['changed descriptors'] = len(dopd); N['changed lis words'] = len([a for a in lis if a not in changed]); N['room used'] = '%d of %d bytes' % (4 * int((cls != 0).sum()), hi - lo)
    t = [a for a in TOOLS if cpy[(a - B) // 4]]
    if t: notes.append('test tools switch the original word at %s, the copy does not follow (see --where)' % ' '.join('%x' % a for a in t))
    t = [a for a in changed if a in O.part]
    if t: notes.append('%d changed words are also caught by vector loads of a constant in front of them, the caught elements are never used (first %x)' % (len(t), t[0]))
    return V, N, notes

def where(O, M, L):
    """places of original instructions in the new program (for tools that switch words at run time)"""
    for a in L:
        n = [int(x, 16) + a - int(o, 16) for x, y, o in M['map'] if int(o, 16) <= a < int(o, 16) + int(y, 16) - int(x, 16)]; print('%x: %s%s' % (a, 'also at ' + ' '.join('%x' % x for x in n) if n else 'only there', ', the original word is a jump to the copy now' if '%x' % a in M['old_changed'] else ''))
def main(A):
    t = time.time(); opt = lambda k, n=1: (lambda i: [A.pop(i) for _ in range(n + 1)][1:] if i >= 0 else None)(A.index(k) if k in A else -1); st = opt('--steps'); al = opt('--allow'); wh = None
    if '--where' in A: i = A.index('--where'); wh = [int(x, 16) for x in A[i + 1:]]; del A[i:]
    verb = opt('-v', 0) is not None
    if len(A) != 3: print(__doc__); return 2
    try: f, g = open(A[0], 'rb').read(), open(A[1], 'rb').read(); M = json.load(open(A[2])); room = [int(x, 16) for x in M['room']]
    except (OSError, ValueError, KeyError) as e: print('cannot read: %s' % e); return 2
    if wh is not None: where(None, M, wh); return 0
    try: O = Old(f, room)
    except Bad as e: print('VIOLATION old: %s' % e); return 1
    t1 = time.time(); V, N, notes = check(O, g, M, int(st[0]) if st else 20000000, allow=[int(x, 16) for x in al[0].split(',')] if al else ())
    if verb:
        print('old program: %d instructions reached, %d functions, %d switch tables, %d reads of LR followed, %d reads of constants in the text, %d places that build an address in the room' % (O.R.sum(), len(O.fn), len(O.tab), O.mflr, O.loads, len(O.ref))); print('return address as data (known): ' + ' '.join('%x' % a for a, _ in O.lrbad if a in LRKNOWN)); print('descriptors that are read as data: ' + ' '.join('%x (entry %x, at %x)' % (a, int(O.opd[(a - OPD) // 8, 0]), b) for a, b in O.dread.items()))
    C = collections.Counter(k for k, _, _ in V)
    for k, a, x in V[:400]: print('VIOLATION %-7s %x: %s' % (k, a, x))
    if len(V) > 400: print('... %d more' % (len(V) - 400))
    for x in notes: print('note: ' + x)
    print(', '.join('%s %s' % (k, v) for k, v in N.items())); print(('ok' if not V else 'NOT OK, %d violations: %s' % (len(V), ', '.join('%s %d' % x for x in C.most_common()))) + '  (%.1f s, of these %.1f s for the old program)' % (time.time() - t, t1 - t)); return 1 if V else 0
if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf8', errors='replace'); sys.exit(main(sys.argv[1:]))
