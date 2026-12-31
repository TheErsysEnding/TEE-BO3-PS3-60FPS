"""lamprec.py: the four lamp records (464 bytes each) as numbers"""
from pr import *
FB = {'r20': 0x1997400, 'fire': 0x1a8ac80}; fl = lambda x: struct.unpack('>f', struct.pack('>I', x))[0]
print('number of lamps', r32('r20', FB['r20'] + 0xf1130), r32('fire', FB['fire'] + 0xf1130))
A = [r32('r20', FB['r20'] + 0xf1140 + 464 * i, 116) for i in range(4)]; B = [r32('fire', FB['fire'] + 0xf1140 + 464 * i, 116) for i in range(4)]
for o in range(116):
    print('+%03x ' % (4 * o) + ' | '.join('%08x %12.6g%s' % (A[i][o], fl(A[i][o]), '' if A[i][o] == B[i][o] else ' (fire %08x)' % B[i][o]) for i in range(4)))
