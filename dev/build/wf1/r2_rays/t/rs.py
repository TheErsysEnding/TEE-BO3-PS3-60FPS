import sys; sys.argv = ['x', 'fire', 'client', '1', '5', 'fig']
exec(open('@BO3@/build/wf1/r2_rays/trand.py', encoding='utf8').read().split('stk = lim')[0])
o = 0x2305240; v = lambda: '%x' % m.r32(o + 132)
print('start', v()); m.w32(o + 132, 7); print('written', v()); m.reset(); print('after reset', v())
m.w32(o + 132, 7); x = one(*ray(), 0); print('after a run', v()); m.reset(); print('after reset', v())
m.w32(o + 132, 7); m.reset(); m.w32(o + 132, m.r32(o + 132) ^ 1); print('changed again', v()); x = one(*ray(), 0); m.reset(); print('after reset', v()); m.close()
