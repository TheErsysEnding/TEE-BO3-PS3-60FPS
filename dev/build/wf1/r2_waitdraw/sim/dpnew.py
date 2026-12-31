"""clock model with the new program of r_dpvs_static"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); from vari import *
IMG = open(sys.argv[2] if len(sys.argv) > 2 else '@BO3@/build/wf1/r2_waitdraw/dpvs/near.bin', 'rb').read()
def dp(S): S.m.map(0x41200000, 0x10000); S.m.write(0x41200000, IMG); S.m.w32(0x1cc58c4, 0x41200000, len(IMG))
if __name__ == '__main__':
    for sn in sys.argv[1].split(','):
        for n, f in (('mid', [portsize(15, 60)]), ('mid + dpvs new', [portsize(15, 60), dp])): line(sn + ' ' + n, one(sn, f))
