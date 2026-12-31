import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_main/an'); from cg import *
L = [(f, g) for f, g in FALL if g < 0xd15580]; print(len(FALL), len(L)); print(' '.join('%x>%x(%08x)' % (f, g, int(W[(g - base) // 4 - 1])) for f, g in L[:60]))
