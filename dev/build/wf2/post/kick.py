"""kick.py: does the game hand the commands to the chip (put register) between the draws of the post-processing?"""
from t_cube import *
m.call(0x3d5ae0, vp); print('control words after one run', [hex(x) for x in m.r32(0x40100000, 32)][:32])
print([ (hex(a), hex(v)) for a, v in ((0x40100000 + 4 * i, m.r32(0x40100000 + 4 * i)) for i in range(0x4000)) if v][:10], 'cur %x' % m.r32(c + 8)); m.close()
