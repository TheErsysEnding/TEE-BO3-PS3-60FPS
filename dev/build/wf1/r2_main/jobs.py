"""which jobs the main thread adds in one picture, by definition and call site"""
import sys, collections; sys.stdout.reconfigure(encoding='utf8', errors='replace'); from base import *
mods = {}
try:
    for l in open('@BO3@/build/agent_main/mods.txt', encoding='utf8', errors='replace'): mods[l.split()[0]] = l.strip()
except Exception as e: print(e)
def cs(m, p): 
    a = p.read(m, 32); return a.split(b'\0')[0].decode('latin1')
for snap in ('r20c', 'fire'):
    m = mk(snap, 'main'); C = collections.Counter(); order = []
    def f(m, k):
        def g(m):
            r = m.regs.r; d = r[3] & 0xffffffff; ty = m.r32(d); sz = m.r32(d + 4); C[(k, d, r[1] and m.regs.lr & 0xffffffff)] += 1; order.append((d, k, m.regs.lr & 0xffffffff)); return 'original'
        return g
    m.hook(0xd20128, py=f(m, 'ja'), args=0, log=False); m.hook(0x61e3a0, py=f(m, 'old'), args=0, log=False)
    r = go(m, 'main', snap); print(snap, r.n, m.where(r)[:60], 'jobs', sum(C.values()))
    for (k, d, lr), n in C.most_common(60):
        ty, sz, q3, q4, q5, q6 = m.r32(d, 6); nm = m.read(m.r32(ty), 40).split(b'\0')[0].decode('latin1') if ty and m.mapped(m.r32(ty), 40) else '?'
        print('%4d  %s def %x type %x args %d queue %x spe %x ppe %x from %x in %s  %s' % (n, k, d, ty, sz, q6, m.r32(ty + 12), m.r32(ty + 8), lr, m.name(lr), nm))
