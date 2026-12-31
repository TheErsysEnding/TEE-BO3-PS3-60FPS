import sys; from partest import *
s=sys.argv[1]
open(C_ + 'run.cfg', 'w', newline='\n').write('ov 0 reload 0 log 0 par 5 seed 3 yd 8 break 0\n'); open(H + 'fig.log', 'w').close()
m = pic(s, nuge=0); m.post('L', ppcrun.lin(H + 'spu/nuge2.so').encode() + b'\0'); m.hook(0x59347c, c='nuge_job', log=False); m.hook(0xd20100, c='fig_job', log=False); m.hook(0x61e640, c='fig_wait', log=False); m.hook(0x192ec, c='fig_wait', log=False)
for a in TICK: m.hook(a, c='fig_tick', log=False)
b = m.r32(0x2552200 + 0x168) + 0xcb220; T=[]
def note(tag): return lambda m: (T.append((tag, m.r32(b-4), '%x' % (m.regs.lr & 0xffffffff), '%x' % (m.regs.r[3]&0xffffffff))), 'original')[1]
for a in (0x421de4, 0x40f5b0, 0x43878c, 0x4368b8, 0x3edda0, 0xe41f0): m.hook(a, py=note('%x' % a))
m.w32(b-4,1); m.keep(); r=go(m); print(m.where(r)[:80]); print('count at the end', m.r32(b-4), 'pointer now', '%x' % (m.r32(0x2552200 + 0x168) + 0xcb220), '%x' % b)
for t in T[:40]: print(t)
