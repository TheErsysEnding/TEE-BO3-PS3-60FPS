"""Collects the measuring points (call sites) for BO3 1.07 multiplayer."""
import sys, os, bisect
sys.path.insert(0, os.path.dirname(__file__))
from elfppc import Elf

# parent functions whose direct calls are timed: (address, thread tag)
PARENTS = [
    (0x5c1120, 'M'), (0x5c06f8, 'M'), (0x5c0394, 'M'), (0x430e30, 'M'), (0x430b80, 'M'),
    (0x1ea6c8, 'M'), (0x1ea070, 'M'), (0x1e9b68, 'M'), (0x1dd1e8, 'M'), (0x1e87cc, 'M'),
    (0x5c0068, 'M'), (0x1e8648, 'M'), (0x53ecec, 'M'), (0x17029c, 'M'), (0x1e9960, 'M'),
    (0x3c7f7c, 'R'), (0x3c7dd8, 'R'), (0x3c6a84, 'R'), (0x3c75a0, 'R'), (0x3c6e48, 'R'),
    (0x5f3a3c, 'S'), (0x5f3994, 'S'), (0x32d428, 'S'), (0x5fb6c4, 'S'),
]
# callee functions that wait: every caller is timed
WAITS = [0x192ec, 0x5e1a98]
SLEEPS = [0x5e17d8, 0x5e1884]                             # only in client and renderer code
SLEEP_RANGES = [(0x1c0000, 0x200000), (0x3c0000, 0x440000), (0x5b0000, 0x5d0000)]
NAMES = {
    0x5c06f8: 'Com_Frame', 0x1ea6c8: 'SCR_UpdateScreen', 0x1ea070: 'SCR_DrawScreen',
    0x1e9b68: 'SCR_DrawView', 0x32d428: 'G_RunFrame', 0x5fb6c4: 'SV_SendClientMessages',
    0x3c7dd8: 'RB_ExecuteFrame', 0x3c6a84: 'RB_SwapBuffers', 0x607a08: 'SND_Update',
    0x1e8648: 'CG_DrawDebug', 0x53ecec: 'LUI_Render', 0x192ec: 'jqFlush',
    0x5e1a98: 'Sys_WaitObject', 0x5e1884: 'Sys_Sleep', 0x5e17d8: 'Sys_Sleep2', 0x5fb6c4: 'SV_SendClientMessages',
    0x5b2fbc: 'Cbuf_Execute', 0x1dc648: 'CL_NetEvents?', 0x1dcc54: 'CL_Frame?', 0x5f2a44: 'SV_CheckTimeouts',
}
NEVER = {0x961244, 0x5e2ddc, 0x5bb5e0, 0x59a548, 0x5bb5a8}   # setjmp, jmp buffer, Com_Error, Sys_Quit/Error
MAXCALLERS = 60
MP = dict(P=PARENTS, W=WAITS, SL=SLEEPS, SR=SLEEP_RANGES, N=NAMES, X=NEVER)
# zombies 1.07, from match.py; the four server functions by their position in the server loop
ZM = dict(
 P=[(0x5b5b88, 'M'), (0x5b5160, 'M'), (0x5b4e1c, 'M'), (0x4302e0, 'M'), (0x430030, 'M'), (0x1e4de4, 'M'), (0x1e478c, 'M'), (0x1e4270, 'M'), (0x1d7c58, 'M'), (0x1e2ef4, 'M'), (0x5b4af0, 'M'), (0x1e2d70, 'M'), (0x53deb4, 'M'), (0x16adcc, 'M'), (0x1e4068, 'M'), (0x3c751c, 'R'), (0x3c7378, 'R'), (0x3c6024, 'R'), (0x3c6b40, 'R'), (0x3c63e8, 'R'), (0x5e7db0, 'S'), (0x5e7d08, 'S'), (0x328340, 'S'), (0x5ed9bc, 'S')],
 W=[0x192ec, 0x5d63a0], SL=[0x5d60e0, 0x5d618c],
 SR=[(0x1bb000, 0x1fb000), (0x3bf000, 0x43f000), (0x5a5000, 0x5c5000)],
 N={0x5b5160: 'Com_Frame', 0x1e4de4: 'SCR_UpdateScreen', 0x1e478c: 'SCR_DrawScreen', 0x1e4270: 'SCR_DrawView', 0x328340: 'G_RunFrame', 0x5ed9bc: 'SV_SendClientMessages', 0x3c7378: 'RB_ExecuteFrame', 0x3c6024: 'RB_SwapBuffers', 0x5f99b8: 'SND_Update', 0x1e2d70: 'CG_DrawDebug', 0x53deb4: 'LUI_Render', 0x192ec: 'jqFlush', 0x5d63a0: 'Sys_WaitObject', 0x5d618c: 'Sys_Sleep', 0x5d60e0: 'Sys_Sleep2', 0x5a7abc: 'Cbuf_Execute', 0x1d71a0: 'CL_NetEvents?', 0x1d77ac: 'CL_Frame?', 0x5e6f8c: 'SV_CheckTimeouts'},
 X={0x58f078, 0x5b0030, 0x5b0068, 0x5d76e4, 0x953304})

def collect(e, G=MP):
    sites, why = {}, {}
    def add(c, tag, lim=True):
        t = e.target(c)
        if t is None or t in e.T or t in G['X'] or c in sites: return
        n = len(e.calls.get(t, []))
        if lim and n > MAXCALLERS: return
        if e.fend(t) - t <= 8: return                     # empty functions
        bad = e.uses_scratch(c, t)
        if bad: why[c] = bad; return
        sites[c] = (t, tag)
    for p, tag in G['P']:
        for c in e.callsites(p): add(c, tag)
    for w in G['W']:
        for c in e.calls.get(w, []): add(c, 'W', False)
    for w in G['SL']:
        for c in e.calls.get(w, []):
            if any(a <= c < b for a, b in G['SR']): add(c, 'W', False)
    return sites, why

# second measuring set for zombies: everything below the 19 ms main thread function
KEEP = [0x5b5dec, 0x5b598c, 0x5b570c, 0x5b5978, 0x1e4eec, 0x1e4ae8, 0x1e4d48, 0x3c73b0, 0x3c7730, 0x3c7414, 0x3c6c5c, 0x3c6c80, 0x3c740c, 0x3c75cc,
        0x5e7ea8, 0x5e7f28, 0x5e8168, 0x5e81c0, 0x61e150, 0x5d7704, 0x5d715c]
ROOT, JOBWAIT = 0x1e3cf4, [0x61e640, 0x192ec]
# scene set-up in the renderer: timed first, whatever the budget leaves for the rest
PRIO = [0x16dee0, 0xe48d0, 0x41d668, 0x41f148, 0xd1e70, 0x1ca168, 0x418dec, 0x437ca0, 0x53d948, 0x53deb4]
def detail(e, G=ZM, budget=640):
    """breadth first below ROOT, plus every place that waits for jobs"""
    base, why = collect(e, G); sites = {}
    for a in KEEP:
        if a not in base: assert e.u(a) >> 26 == 18 and not e.u(a) & 1, hex(a); continue      # my patch has put a jump there
        sites[a] = base[a]
    def add(c, tag):
        t = e.target(c)
        if t is None or t in e.T or t in G['X'] or c in sites or len(sites) >= budget: return
        i = bisect.bisect_left(e.starts, t)
        if i == len(e.starts) or e.starts[i] != t: return  # not a real function: the word may be data
        if e.fend(t) - t <= 8: return
        bad = e.uses_scratch(c, t)
        if bad: why[c] = bad; return
        sites[c] = (t, tag)
    for w in JOBWAIT:
        for c in e.calls.get(w, []): add(c, 'W')
    for f in [ROOT] + PRIO:
        for c in e.callsites(f):
            t = e.target(c)
            if t not in e.T and t not in JOBWAIT and (f == ROOT or len(e.calls.get(t, [])) <= 100 and e.fend(t) - t >= 36): add(c, 'M')
    q, seen = [(ROOT, 0)], {ROOT}
    while q:
        f, d = q.pop(0)
        for c in e.callsites(f):
            t = e.target(c)
            if t in e.T or t in JOBWAIT: continue
            n, size = len(e.calls.get(t, [])), e.fend(t) - t
            if d and (n > 24 or size < 48): continue      # small helpers cost more than they tell
            add(c, 'M')
            if t not in seen and n <= 24 and d < 6: seen.add(t); q.append((t, d + 1))
    return sites, why

# third measuring set for zombies: below the server frame, plus the big blocks of the other threads for comparison
KEEP_S = [0x3c73b0, 0x5b5dec, 0x5b598c, 0x1e3d98, 0x16e7d0, 0x16f42c, 0x3c7730, 0x3c7414, 0x3c740c, 0x3c75cc, 0x5e7ea8, 0x5e7f28, 0x5e8168, 0x5e81c0, 0x5d7704, 0x5d715c]
ROOT_S = [(0x328340, 'S')]; PRIO_S = []
ACTOR = 0x6ae684                                           # think function of the zombies (handler 2 in the table at 0xe07c00)
IND_S = {0x3282b4: 'Think', 0x3282e0: 'DObj?', 0x328188: 'Think20', 0x3280e8: 'Think3', 0x6ae848: 'Actor bctrl', **{a: 'Actor2' for a in (0x6ca1c4, 0x6ca228, 0x6ca284, 0x6ca2d4, 0x6ca340, 0x6ca3a0)}}
def server(e, G=ZM, budget=640, depth=7, maxn=24, roots=None, wide=False):
    """breadth first below G_RunFrame, or below other roots (wide: also the common helpers of the first two levels)"""
    base, why = detail(e, G); b2, _ = collect(e, G); base = {**b2, **base}; sites = {}
    for a in KEEP_S:
        if a not in base: assert e.u(a) >> 26 == 18 and not e.u(a) & 1, hex(a); continue      # my patch has put a jump there
        sites[a] = base[a]
    def add(c, tag):
        t = e.target(c)
        if t is None or t in e.T or t in G['X'] or c in sites or len(sites) >= budget: return
        i = bisect.bisect_left(e.starts, t)
        if i == len(e.starts) or e.starts[i] != t or e.fend(t) - t <= 8: return
        bad = e.uses_scratch(c, t)
        if bad: why[c] = bad; return
        sites[c] = (t, tag)
    for f in PRIO_S:
        for c in e.callsites(f):
            t = e.target(c)
            if t not in e.T and len(e.calls.get(t, [])) <= 100 and e.fend(t) - t >= 36: add(c, 'S')
    if roots:                                              # calls through a pointer: the target is taken from ctr
        for c, n in IND_S.items(): assert e.u(c) & 0xfc0007ff == 0x4c000421, hex(c); assert not e.uses_scratch(c, ROOT_S[0][0]), hex(c); sites[c] = (0, 'S')
        for c in e.callsites(ROOT_S[0][0]):
            if e.fend(e.target(c) or 0) - (e.target(c) or 0) >= 300 if e.target(c) in set(e.starts) else False: add(c, 'S')
    RS = roots or [f for f, _ in ROOT_S]
    q, seen, S_LEVEL = [(f, 0) for f in RS], set(RS), {}
    while q:
        f, d = q.pop(0)
        for c in e.callsites(f):
            t = e.target(c)
            if t in e.T: continue
            n, size = len(e.calls.get(t, [])), e.fend(t) - t
            if (n > maxn and not (wide and d < 2 and size >= 200) or size < 80) if (d or wide) else False: continue
            k = len(sites); add(c, 'S'); S_LEVEL[d] = S_LEVEL.get(d, 0) + len(sites) - k
            if t not in seen and n <= maxn and d < depth: seen.add(t); q.append((t, d + 1))
    return sites, why
