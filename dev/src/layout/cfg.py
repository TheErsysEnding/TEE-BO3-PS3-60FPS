"""Control flow graph of the PPE code: basic blocks, how each block ends and where it goes, jump tables, functions that never return, words in the text that are no code.

as module:   from cfg import CFG; G = CFG()            # base program build/patch/zm_all10.elf, result is cached in build/wf1/heat
             i = G.block(0xd1e70); G.start[i], G.end[i], G.kind[i], G.next[i], G.jump[i], G.succ(i), G.owner[i]
as program:  cfg.py [elf]          builds the graph and prints numbers
             cfg.py [elf] check    also compares it with every recorded sample in logs/zm6 (program counters, return addresses)
             cfg.py [elf] at ADDR  shows the blocks of the function around ADDR

How it is built: only code that can be reached is a block. Start points are the function descriptors (.opd), .init/.fini and every place our own code
jumps back to. From there all branches are followed. A call goes on behind itself only when the called function can return, so data behind a
call that never returns is not taken for code. The compiler of the game (SNC) puts float constants in front of functions; the libraries (GCC) put jump
tables behind "bctr". Both are never reached by the walk and so never become part of a block.

Fields (numpy arrays, one entry per block, sorted by address):
  start, end    address of the first instruction and behind the last one
  kind          how the block ends, see KIND
  next          block that follows without a jump (fall through, return point of a call), -1 = none
  jump          block a direct branch leads to inside the function (for TAIL/CTAIL the first block of the other function), -1 = none
  call          called address for CALL/STOP (0 = none, 1 = through a pointer)
  owner         index into entry: the function the block belongs to (nearest entry in front of it out of those that reach it)
  hint          static hint of a conditional branch: 0 none, 2 = not taken, 3 = taken (the "at" bits)
Further: entry (sorted function starts), noret (functions that never return), tables (list of dicts), cls (class of every word of the text, see CLS)
"""
import os, sys, struct, pickle, collections, hashlib
import numpy as np
HERE = '@BO3@/'
BASE = os.environ.get('LAYOUT_BASE') or HERE + 'build/patch/zm_all10.elf'      # another program: environment LAYOUT_BASE=path
ORIG = HERE + 'input/EBOOT.elf'               # the program without our changes: tells which addresses were function starts before calls were turned over to our own code
CACHE = HERE + 'build/wf1/heat/'
B = 0x10000                                   # load address of the first segment (file offset 0)
TEXT = (0x10200, 0xa39a34)                    # program code: .init, .text (behind it only .fini and import stubs)
FINI = (0xa39a34, 0xa39a58)
STUBS = (0xa39ad4, 0xa3c114)                  # import stubs (li r12 / oris / lwz / std r2 / lwz / lwz r2 / mtctr / bctr)
OWN = 0xdc3700                                # our own code begins here
OPD, OPDSIZE, TOC = 0xdd40d0, 0x15d90, 0xdf1e60
FALL, COND, JUMP, TAIL, CALL, ICALL, RET, CRET, SWITCH, IJUMP, STOP, CTAIL = range(12)
KIND = ['falls into the next block', 'conditional branch', 'jump', 'jump to another function', 'call', 'call through a pointer', 'return', 'conditional return',
        'jump table', 'jump through a pointer', 'never goes on (call that never returns, trap)', 'conditional branch to another function']
CLS = ['not reached', 'code', 'jump table', 'padding']
# imports that never come back (number of the function in the system library)
NORETURN_FNID = {0xaff080a4: 'sys_ppu_thread_exit', 0xe6f2c1e7: 'sys_process_exit', 0x2c847572: '_sys_process_atexitspawn', 0x96328741: '_sys_process_at_Exitspawn', 0xda0eb71a: 'sys_lwcond_...'}
NORETURN_FNID = {k: NORETURN_FNID[k] for k in (0xaff080a4, 0xe6f2c1e7)}

XO31 = {int(x) for x in """0 4 6 7 8 9 10 11 19 20 21 23 24 26 27 28 29 32 38 39 40 53 54 55 58 60 68 71 73 75 84 86 87 103 104 119 122 124 135 136 138 144 149 150 151 167 181 183 199 200 202 210 214 215
    231 232 233 234 235 242 246 247 266 274 278 279 284 306 310 311 316 339 341 342 343 359 371 373 374 375 407 412 434 438 439 444 457 459 467 476 487 489 491 498 519 520 521 522 523 532 533 534 535 536 539 551 552
    553 554 555 566 567 595 597 598 599 616 617 631 647 648 650 660 661 662 663 679 695 712 713 714 715 725 727 744 745 746 747 759 775 778 790 792 794 807 822 824 826 827 854 903 918 922 935 954 971 982 983 986 1001 1003 1014""".split()}
XO19 = {0, 16, 18, 33, 129, 150, 193, 225, 257, 289, 417, 449, 528}
XO63 = {0, 12, 14, 15, 32, 38, 40, 64, 70, 72, 134, 136, 264, 583, 711, 814, 815, 846}
XO59 = {18, 20, 21, 22, 24, 25, 28, 29, 30, 31}
VX = {int(x) for x in """0 64 128 384 512 576 640 768 832 896 1024 1088 1152 1408 1536 1600 1664 1792 1856 1920 2 66 130 258 322 386 514 578 642 770 834 898 1026 1090 1154 1282 1346 1410 4 68 132 260 324 388 452 516 580 644 708
    772 836 900 1028 1092 1156 1220 1284 1540 1604 1036 1100 8 72 264 328 520 584 776 840 1544 1608 1672 1800 1928 10 74 266 330 394 458 522 586 650 714 778 842 906 970 1034 1098 12 76 140 268 332 396 524 588 652 780 844 908
    14 78 142 206 270 334 398 462 526 590 654 718 782 846 974""".split()}
VXR = {6, 70, 134, 198, 454, 518, 582, 646, 710, 774, 838, 902, 966}
VA = {32, 33, 34, 36, 37, 38, 39, 40, 41, 42, 43, 44, 46, 47}


def valid(w):
    """is this word an instruction that the processor of the console knows? (looks only at the numbers of the instruction and the reserved forms of branches)"""
    o = w >> 26
    if o in (2, 3, 7, 8, 10, 11, 12, 13, 14, 15, 18, 20, 21, 23, 24, 25, 26, 27, 28, 29) or 32 <= o <= 55: return True
    if o == 16:
        bo = w >> 21 & 31
        if not bo & 16: return bool(bo & 4) or not bo & 1                      # 0000z 0001z 001at 0100z 0101z 011at
        return bo in (16, 17, 18, 19, 24, 25, 26, 27, 20)
    if o == 17: return w == 0x44000002
    if o == 31: return (w >> 1 & 0x3ff) in XO31 or (w >> 2 & 0x1ff) == 413 or w >> 10 & 1 and (w >> 1 & 0x1ff) in (8, 10, 40, 104, 136, 138, 200, 202, 232, 234, 235, 266, 233, 457, 459, 489, 491)
    if o == 19: return (w >> 1 & 0x3ff) in XO19
    if o == 30: return (w >> 2 & 7) in (0, 1, 2, 3) or (w >> 1 & 15) in (8, 9)
    if o == 58: return (w & 3) in (0, 1, 2)
    if o == 62: return (w & 3) in (0, 1)
    if o == 59: return (w >> 1 & 31) in XO59
    if o == 63: return (w >> 1 & 0x3ff) in XO63 or (w >> 1 & 31) in (18, 20, 21, 22, 23, 24, 25, 26, 28, 29, 30, 31)
    if o == 4: return (w & 0x7ff) in VX or (w & 0x3ff) in VXR or (w & 0x3f) in VA
    return False


def target(a, w):
    """target of a direct branch at address a (relative form only)"""
    if w >> 26 == 18: return a + ((w & 0x3fffffc) ^ 0x2000000) - 0x2000000
    return a + ((w & 0xfffc) ^ 0x8000) - 0x8000


class CFG:
    def __init__(s, path=BASE, cache=True, verbose=False):
        s.path = path; s.f = open(path, 'rb').read(); s.verbose = verbose
        ph = struct.unpack_from('>Q', s.f, 32)[0]
        s.seg = [struct.unpack_from('>IIQQQQQQ', s.f, ph + 56 * i) for i in range(2)]
        assert s.seg[0][3] == B and s.seg[0][2] == 0
        s.lim = B + s.seg[0][5]                                                # end of the first segment (behind our own code)
        s.W = np.frombuffer(s.f, '>u4', (s.lim - B) // 4).astype(np.int64)
        src = open(os.path.abspath(__file__), 'rb').read()
        name = CACHE + 'cfg_%s_%s.pkl' % (os.path.splitext(os.path.basename(path))[0], hashlib.sha1(src + s.f[:s.lim - B] + s.f[OPD - 0x10000:OPD - 0x10000 + OPDSIZE]).hexdigest()[:12])
        if cache and os.path.exists(name):
            s.__dict__.update(pickle.load(open(name, 'rb')))
        else:
            s.build()
            if cache:
                os.makedirs(CACHE, exist_ok=True)
                for old in os.listdir(CACHE):
                    if old.startswith('cfg_%s_' % os.path.splitext(os.path.basename(path))[0]): os.remove(CACHE + old)
                pickle.dump({k: getattr(s, k) for k in s.FIELDS}, open(name, 'wb'), 4)
    FIELDS = 'start end kind next jump call owner hint entry noret tables cls shared opdcount imports foreign illegal'.split()

    # ---- small helpers -------------------------------------------------------------------------------------------------------------------
    def u(s, a):
        """word at an address of the two loaded segments"""
        for t, fl, o, v, p, fs, ms, al in s.seg:
            if v <= a < v + fs: return struct.unpack_from('>I', s.f, o + a - v)[0]
        raise ValueError('no file data at %x' % a)

    def w(s, a): return int(s.W[(a - B) >> 2])

    def block(s, a):
        """index of the block that contains address a, -1 = none"""
        i = int(np.searchsorted(s.start, a, 'right')) - 1
        return i if i >= 0 and a < s.end[i] else -1

    def blocks(s, a):
        """vectorized block(): array of addresses -> array of block indices"""
        a = np.asarray(a, np.int64); i = np.searchsorted(s.start, a, 'right') - 1; ok = i >= 0; ok &= a < s.end[np.maximum(i, 0)]
        return np.where(ok, i, -1)

    def func(s, a):
        """start of the function around address a (nearest function start in front of it)"""
        i = int(np.searchsorted(s.entry, a, 'right')) - 1
        return int(s.entry[i]) if i >= 0 else 0

    def succ(s, i):
        """all successors of a block inside the function (block indices)"""
        k = s.kind[i]
        if k == SWITCH: return s._sw[int(s.end[i]) - 4]
        r = []
        if s.next[i] >= 0: r.append(int(s.next[i]))
        if s.jump[i] >= 0 and k in (COND, JUMP): r.append(int(s.jump[i]))
        return r

    @property
    def _sw(s):
        if '_swd' not in s.__dict__: s._swd = {t['bctr']: sorted({s.block(x) for x in t['targets']}) for t in s.tables}
        return s._swd

    # ---- building ------------------------------------------------------------------------------------------------------------------------
    def imports_table(s):
        """import stub address -> (library, number of the function)"""
        T = {}
        for i in range(struct.unpack_from('>H', s.f, 56)[0]):
            p = struct.unpack_from('>IIQQQQQQ', s.f, struct.unpack_from('>Q', s.f, 32)[0] + 56 * i)
            if p[0] == 0x60000002: d = struct.unpack_from('>8I', s.f, p[2])
        a = d[6]
        while a < d[7]:
            n = struct.unpack_from('>H', s.f, a - B + 6)[0]; o = s.u(a + 16) - B; lib = s.f[o:s.f.index(b'\0', o)].decode('latin1')
            for k in range(n): T[s.u(s.u(a + 24) + 4 * k)] = (lib, s.u(s.u(a + 20) + 4 * k))
            a += s.f[a - B]
        return T

    def find_table(s, a):
        """jump table used by the bctr at address a, None = no table (jump through a pointer)
        form of GCC:  lwz rT,x(r2) ; rlwinm/rldic rI,rN,2 ; lwzx r0,rI,rT ; extsw ; add r0,r0,rT ; mtctr r0 ; bctr ; table of 32 bit distances from the table itself"""
        L = [s.w(a - 4 * k) for k in range(0, 9)]                              # L[0] = bctr, L[1] = the instruction in front of it ...
        if L[1] >> 26 != 31 or (L[1] >> 1 & 0x3ff) != 467: return None
        rs = L[1] >> 21 & 31
        if L[2] >> 26 != 31 or (L[2] >> 1 & 0x3ff) != 266 or (L[2] >> 21 & 31) != rs: return None
        if L[3] >> 26 != 31 or (L[3] >> 1 & 0x3ff) != 986: return None
        if L[4] >> 26 != 31 or (L[4] >> 1 & 0x3ff) != 23: return None
        ra, rb = L[4] >> 16 & 31, L[4] >> 11 & 31; base = None; idx = None
        for k in (5, 6):
            x = L[k]; o = x >> 26
            if o == 32 and (x >> 16 & 31) == 2 and (x >> 21 & 31) in (ra, rb): base = s.u(TOC + ((x & 0xffff) ^ 0x8000) - 0x8000)
            elif o in (21, 30) and (x >> 16 & 31) in (ra, rb): idx = x >> 21 & 31; assert (x >> 11 & 31) == 2, 'index is not times 4 at %x' % a
        assert base and idx is not None and base == a + 4, 'jump table at %x not understood' % a
        # the number of entries: the table ends where the first target behind it begins; the bound check in front of the table must say the same (compared below)
        n = 0; low = 1 << 40; T = []
        while base + 4 * n < low:
            d = (s.w(base + 4 * n) ^ 0x80000000) - 0x80000000; t = base + d
            if abs(d) > 0x10000 or t & 3: break                                # no distance any more: all targets lie in front of the table
            T.append(t); n += 1
            if t > base: low = min(low, t)
        return {'bctr': a, 'table': base, 'n': n, 'format': 'rel32', 'reg': idx, 'targets': T}

    def bound(s, t, pred):
        """number of entries out of the bound check (cmplwi rN,max ; bgt/ble) in the block of the table or one of its predecessors"""
        def scan(e, lo):
            for a in range(e - 4, lo - 4, -4):
                x = s.w(a)
                if x >> 26 == 10 and not x >> 21 & 1: return (x & 0xffff) + 1, x >> 16 & 31
            return None
        i = s.block(t['bctr']); r = scan(int(s.end[i]), int(s.start[i]))
        if r: return r[0]
        q = [i]; seen = {i}
        for step in range(3):
            n = []
            for j in q:
                for p in pred.get(j, ()):
                    if p in seen: continue
                    seen.add(p); r = scan(int(s.end[p]), int(s.start[p]))
                    if r: return r[0]
                    n.append(p)
            q = n
        return None

    def build(s):
        W = s.W; n = len(W); op = W >> 26; xo = W >> 1 & 0x3ff
        addr = np.arange(n, dtype=np.int64) * 4 + B
        ctl = (op == 18) | (op == 16) | (op == 19) & ((xo == 16) | (xo == 528)) | (W == 0x7fe00008)
        nx = np.where(ctl, np.arange(n), n); nx = np.minimum.accumulate(nx[::-1])[::-1]          # index of the next instruction that ends a block
        ok = np.fromiter((valid(int(x)) for x in np.unique(W)), bool, -1); bad = ~ok[np.searchsorted(np.unique(W), W)]
        nb = np.where(bad, np.arange(n), n); nb = np.minimum.accumulate(nb[::-1])[::-1]            # next word that is no instruction
        Wl = W.tolist(); nx = nx.tolist(); nb = nb.tolist()
        s.imports = s.imports_table()
        noret_imp = {a for a, (l, i) in s.imports.items() if i in NORETURN_FNID}
        O = np.frombuffer(s.f, '>u4', OPDSIZE // 4, OPD - s.seg[1][3] + s.seg[1][2]).reshape(-1, 2); s.opdcount = len(O)
        roots = sorted({int(a) for a in O[:, 0] if a} | {TEXT[0], FINI[0]})
        known = set() if os.path.abspath(s.path) == os.path.abspath(ORIG) else set(CFG(ORIG).entry.tolist())
        inside = lambda a: TEXT[0] <= a < FINI[1] or OWN <= a < s.lim
        tabs = {}
        def table(a):
            if a not in tabs: tabs[a] = s.find_table(a) if TEXT[0] <= a < TEXT[1] else None
            return tabs[a]
        ent = set(roots); rounds = 0; import bisect
        while 1:                                                               # until no new function start turns up: a jump to a function start is a tail call
            rounds += 1; before = len(ent); order = sorted(ent); returns = set(); wait = collections.defaultdict(list); seen = {}; todo = [(e, e) for e in sorted(ent, reverse=True)]; new = set(); illegal = {}
            def back(e):                                                       # function e can return: go on behind its calls
                if e in returns: return
                st = [e]
                while st:
                    q = st.pop()
                    if q in returns: continue
                    returns.add(q)
                    for g, a in wait.pop(q, ()):
                        if a: todo.append((g, a))
                        else: st.append(g)
            while todo:
                e, a = todo.pop(); v = seen.setdefault(e, set())
                if a in v: continue
                if not inside(a): illegal[a] = e; continue
                v.add(a); i = (a - B) >> 2; c = nx[i]
                if nb[i] < c or c >= n: illegal[a] = e; continue
                x = Wl[c]; o = x >> 26; ca = B + 4 * c; nxt = ca + 4
                def goto(t, sure):
                    if t != e and t not in ent and TEXT[0] <= t < TEXT[1]:     # a function start nobody calls: known from the original, or a jump over the start of another function
                        if t in known: new.add(t)
                        elif sure and TEXT[0] <= ca < TEXT[1] and TEXT[0] <= e < TEXT[1] and (t < e or bisect.bisect_right(order, t) != bisect.bisect_right(order, e)): new.add(t)
                    if t != e and t in ent:                                    # tail call
                        if t in returns: back(e)
                        else: wait[t].append((e, 0))
                    elif not inside(t):
                        if t in s.imports and t not in noret_imp: back(e)      # jump to an import stub
                    else: todo.append((e, t))
                if o == 18 or o == 16 and (x >> 21 & 20) == 20 or o == 16 and x & 1:
                    t = target(ca, x)
                    if x & 2: illegal[a] = e; continue                         # absolute form is never used
                    if x & 1:
                        if t == nxt: todo.append((e, nxt)); continue           # bcl 20,31,+4: reads its own address
                        if inside(t):
                            if t not in ent: new.add(t)
                            if t not in seen: todo.append((t, t))
                            if t in returns: todo.append((e, nxt))
                            else: wait[t].append((e, nxt))
                        elif t in noret_imp: pass
                        else: todo.append((e, nxt))
                    else: goto(t, 1)
                elif o == 16: todo.append((e, nxt)); goto(target(ca, x), 0)
                elif x == 0x7fe00008: pass                                     # trap: nobody goes on behind it
                else:
                    always = (x >> 21 & 20) == 20; lk = x & 1; ret = (x >> 1 & 0x3ff) == 16
                    if lk: todo.append((e, nxt))                               # call through a pointer: is expected to return
                    else:
                        if not always: todo.append((e, nxt))
                        if ret: back(e)
                        else:
                            t = table(ca)
                            if t:
                                for y in t['targets']: todo.append((e, y))
                            else: back(e)                                      # jump through a pointer = tail call
            if not new - ent: break
            ent |= new
            if s.verbose: print('round %d: %d function starts, %d new' % (rounds, before, len(new)))
        s.illegal = illegal
        # ---- blocks: every reached start point; a run is cut where another start point lies inside it
        lead = np.array(sorted({a for v in seen.values() for a in v if a not in illegal}), np.int64)
        li = (lead - B) >> 2; ce = B + 4 * np.array([nx[i] for i in li], np.int64) + 4
        nextlead = np.append(lead[1:], 1 << 40); end = np.minimum(ce, nextlead); m = len(lead)
        s.start, s.end = lead, end; kind = np.zeros(m, np.uint8); nxb = np.full(m, -1, np.int64); jmp = np.full(m, -1, np.int64); call = np.zeros(m, np.int64); hint = np.zeros(m, np.uint8)
        pos = {int(a): i for i, a in enumerate(lead)}; E = np.array(sorted(ent), np.int64); s.entry = E
        s.noret = {int(e) for e in E if int(e) not in returns}
        for i in range(m):
            a, e = int(lead[i]), int(end[i])
            if end[i] < ce[i]: kind[i] = FALL; nxb[i] = pos[e]; continue
            c = e - 4; x = Wl[(c - B) >> 2]; o = x >> 26; nn = pos.get(e, -1)
            if o == 18 or o == 16 and (x >> 21 & 20) == 20 or o == 16 and x & 1:
                t = target(c, x)
                if x & 1:
                    call[i] = t; dead = t in noret_imp or inside(t) and t not in returns and t != e
                    kind[i] = STOP if dead else CALL; nxb[i] = -1 if dead else nn
                    assert dead or nn >= 0, hex(c)
                else:
                    kind[i] = TAIL if t in ent or not inside(t) else JUMP; jmp[i] = pos.get(t, -1)
                    if not inside(t): call[i] = t
            elif o == 16:
                t = target(c, x); kind[i] = CTAIL if t in ent else COND; nxb[i] = nn; jmp[i] = pos[t]; bo = x >> 21 & 31
                hint[i] = bo & 3 if bo & 20 == 4 or bo & 20 == 12 else (bo >> 3 & 1) << 1 | bo & 1 if bo & 4 == 0 else 0
            elif x == 0x7fe00008: kind[i] = STOP
            else:
                always = (x >> 21 & 20) == 20; ret = (x >> 1 & 0x3ff) == 16
                if x & 1: kind[i] = ICALL; call[i] = 1; nxb[i] = nn
                elif ret: kind[i] = RET if always else CRET; nxb[i] = -1 if always else nn
                elif tabs.get(c): kind[i] = SWITCH
                else: kind[i] = IJUMP
        s.kind, s.next, s.jump, s.call, s.hint = kind, nxb, jmp, call, hint
        # ---- owner: nearest function start in front of the block that reaches it, otherwise any that reaches it
        own = {}; cnt = collections.Counter()
        for e, v in seen.items():
            for a in v: own.setdefault(a, []).append(e); cnt[a] += 1
        ei = {int(e): i for i, e in enumerate(E)}; owner = np.full(m, -1, np.int64); s.shared = {}
        for i in range(m):
            a = int(lead[i]); L = own[a]
            if len(L) > 1: s.shared[a] = sorted(L)
            q = [e for e in L if e <= a]; owner[i] = ei[max(q) if q else min(L)]
        s.owner = owner
        s.foreign = [int(lead[i]) for i in range(m) if s.func(int(lead[i])) != int(E[owner[i]])]       # blocks behind the start of another function
        # ---- tables and classes of the words
        s.tables = [t for t in tabs.values() if t]; pred = collections.defaultdict(list)
        for i in range(m):
            for j in (int(nxb[i]), int(jmp[i])):
                if j >= 0: pred[j].append(i)
        for t in s.tables: t['bound'] = s.bound(t, pred)
        cls = np.zeros(n, np.uint8)
        for a, e in zip(((lead - B) >> 2).tolist(), ((end - B) >> 2).tolist()): cls[a:e] = 1
        for t in s.tables:
            q = (t['table'] - B) >> 2; assert not cls[q:q + t['n']].any(), 'code inside a jump table'; cls[q:q + t['n']] = 2
        cls[(cls == 0) & (W == 0x60000000)] = 3
        s.cls = cls

    # ---- text output ---------------------------------------------------------------------------------------------------------------------
    def show(s, a):
        import importlib; sys.path.insert(0, HERE + 'src'); d = importlib.import_module('d')
        f = s.func(a); k = int(np.searchsorted(s.entry, f)); I = np.flatnonzero(s.owner == k)
        print('function %x, %d blocks%s' % (f, len(I), ', never returns' if f in s.noret else ''))
        for i in I:
            t = ' '.join('%x' % s.start[j] for j in s.succ(int(i))); print('  %x..%x %3d  %-28s -> %s%s   | %s' % (s.start[i], s.end[i], (s.end[i] - s.start[i]) // 4, KIND[s.kind[i]][:28], t, ' calls %x' % s.call[i] if s.call[i] > 1 else '', d.line(int(s.end[i]) - 4)))


def samples():
    """all recorded samples: yields name, thread, array of shape (n, words) with program counter (bit 31 = asleep), return address register, call chain"""
    import json, glob
    D = HERE + 'logs/zm6/'
    for p in sorted(glob.glob(D + '*.prj')):
        name = os.path.basename(p)[:-4]; J = json.load(open(p)); nt = len(J['threads']); pw = J.get('words', 14); a = np.fromfile(D + name + '.prf', '>u4'); r = 4 + pw * nt; a = a[:len(a) // r * r].reshape(-1, r)
        for t, th in enumerate(J['threads']): yield name, th, a[:, 4 + pw * t:4 + pw * t + pw].astype(np.int64)


def check(G):
    """every sampled program counter must lie in a block, every return address of a call chain must be the place behind a call"""
    pcs = collections.Counter(); ras = collections.Counter(); lrs = collections.Counter(); total = 0
    for name, th, T in samples():
        p = T[:, 0] & 0x7fffffff; total += len(p); u, c = np.unique(p, return_counts=True)
        for a, k in zip(u.tolist(), c.tolist()): pcs[a] += k
        u, c = np.unique(T[:, 2:], return_counts=True)
        for a, k in zip(u.tolist(), c.tolist()): ras[a] += k
        u, c = np.unique(T[:, 1], return_counts=True)
        for a, k in zip(u.tolist(), c.tolist()): lrs[a] += k
    intext = lambda a: TEXT[0] <= a < TEXT[1]
    P = {a: k for a, k in pcs.items() if intext(a)}; bad = {a: k for a, k in P.items() if G.block(a) < 0}
    print('samples %d; program counters in the text: %d places, %d samples; outside of every block: %d places, %d samples' % (total, len(P), sum(P.values()), len(bad), sum(bad.values())))
    for a, k in sorted(bad.items())[:60]: print('   %x (%d samples), function %x' % (a, k, G.func(a)))
    after = {int(G.end[i]) for i in np.flatnonzero((G.kind == CALL) | (G.kind == ICALL) | (G.kind == STOP))}
    for t, C in (('return addresses of the call chains', ras), ('return address register', lrs)):
        R = {a: k for a, k in C.items() if intext(a)}; odd = {a: k for a, k in R.items() if a & 3 or not a & 0xffff}; bad = {a: k for a, k in R.items() if a not in after and a not in odd}
        print('%s in the text: %d places, %d values; no code address at all (old content of the stack): %d places, %d values; not behind a call: %d places, %d values' % (t, len(R), sum(R.values()), len(odd), sum(odd.values()), len(bad), sum(bad.values())))
        for a, k in sorted(bad.items(), key=lambda x: -x[1])[:60]: print('   %x (%d times), function %x, in block %s, word in front %08x' % (a, k, G.func(a), G.block(a) >= 0, G.w(a - 4)))
    return P, ras


def summary(G):
    n = len(G.start); L = (G.end - G.start) // 4; T = (G.start >= TEXT[0]) & (G.start < TEXT[1]); tx = slice((TEXT[0] - B) >> 2, (TEXT[1] - B) >> 2); c = np.bincount(G.cls[tx], minlength=4)
    print('%d blocks in the text with %d instructions (%.1f per block), %d in our own code; %d function starts (%d descriptors), %d functions never return' % (T.sum(), L[T].sum(), L[T].mean(), (G.start >= OWN).sum(), len(G.entry), G.opdcount, len(G.noret)))
    print('ends: ' + ', '.join('%s %d' % (KIND[k], x) for k, x in enumerate(np.bincount(G.kind[T], minlength=12)) if x))
    print('words of the text: ' + ', '.join('%s %d' % (CLS[k], x) for k, x in enumerate(c)))
    print('jump tables: %d with %d entries; bound check agrees in %d, not found in %d, differs in %s' % (len(G.tables), sum(t['n'] for t in G.tables), sum(t['bound'] == t['n'] for t in G.tables), sum(t['bound'] is None for t in G.tables), ['%x: %d/%s' % (t['bctr'], t['n'], t['bound']) for t in G.tables if t['bound'] not in (None, t['n'])]))
    print('blocks reached from several functions: %d; blocks behind the start of another function: %d' % (len(G.shared), len(G.foreign)))
    print('places that the way through the code reaches but that hold no instruction (function around them): %d %s' % (len(G.illegal), ' '.join('%x(%x)' % (a, e) for a, e in sorted(G.illegal.items())[:40])))


if __name__ == '__main__':
    import time; sys.stdout.reconfigure(encoding='utf8', errors='replace'); A = sys.argv[1:]
    path = A.pop(0) if A and A[0].endswith('.elf') else BASE; t0 = time.time(); G = CFG(path, verbose=True); print('%s: %.1f s' % (os.path.basename(path), time.time() - t0))
    if A and A[0] == 'at': G.show(int(A[1], 16)); sys.exit()
    summary(G)
    if A and A[0] == 'check': check(G)
