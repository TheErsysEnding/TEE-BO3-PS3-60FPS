"""ndlib3.py: like ndlib2.py, but post's nd part exactly as it lies in the finished build (talllib.py)"""
import sys; sys.dont_write_bytecode = True
from ndlib2 import *; import ndlib2 as _n, talllib as TL
AT, WK = int(TL.ND['at'], 16), int(TL.ND['work'], 16); code = TL.rd(AT, TL.ND['size']); sym = {k: int(v, 16) for k, v in TL.ND['sym'].items()}; sym.update({'.' + k: v for k, v in sym.items() if not k.startswith('.')}); NW = json.load(open(TL.J['config']))['parts']['fxp_ndz']['zero']
_n.AT, _n.WK, _n.code, _n.sym, _n.NW = AT, WK, code, sym, NW; machine = _n.machine
for a_, o_, n_ in json.load(open(TL.J['config']))['parts']['fxp_ndz']['places']: x_ = int(a_, 16); t_ = sym[n_.split()[1]]; assert TL.u32(x_) == (0x48000001 | (t_ - x_) & 0x3fffffc), ('place of nd', a_)
print('nd out of the build: %x, %d bytes, work %x, %d places right' % (AT, len(code), WK, 3))
