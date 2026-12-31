"""figjobs.py snap: do the figure jobs run in the interpreter?  whole picture with real SPE jobs of the figures (started at once when they are issued)"""
import sys; from pic import *
def pic2(s, **k):
    m = pic(s, **k); m.hook(0xd20100, c='fig_job', log=False); return m
if __name__ == '__main__':
    for s in sys.argv[1:]:
        m = pic2(s); r = go(m); print(s, r.n, m.where(r)[:200]); m.close(); print(open(H + 'fig.log').read()[:6000])
