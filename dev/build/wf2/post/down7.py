"""down7.py: the program of the first copies (31dbc01), its control word, and where the programs of the other passes of the post-processing lie (own memory of the chip or main memory)"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); import sys; sys.argv=['x']; import pm; sys.path[:0]=['@BO3@/src']; import fpdis, struct
for rec in ('frame2',):
    m=pm.M(rec,None); b=m.rd(0xc31dbc00,256); O,K,R=fpdis.dec(b,300); print(rec,'\n'.join(str(x) for x in O[:12]),K,R); print(b[:96].hex(' ',4))
