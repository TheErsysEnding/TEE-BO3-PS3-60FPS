#!/bin/sh
# testfin.sh: the job program out of the complete build of chkfinal.py, with the program at its real address; reference = the same build without the part
cd @BO3_SH@/build/wf2/shadow/cut; . ./tests.sh; read PROG HEAD < run/final/where.txt; L=23,24,25,26,27,28,29,30; export SIMDEF="-DHEAD_EA=0x$HEAD"
PYTHONIOENCODING=utf8 python mkrun2.py finref run/final/ref.img 2>&1 | grep -v "^$" | tail -1; PYTHONIOENCODING=utf8 python mkrun2.py fin run/final/depth.img run/final/prog.bin@27000 2>&1 | grep -v "^$" | tail -1
for S in r20 fire; do export SNAP=$S; echo "== $S, program at $PROG, header at $HEAD"
N=finref; r 1 KEEP=0 SNAP=$S; (cd run/out; for f in finref_*.bin; do mv -f $f ref_${f#finref_}; done)
N=fin; r 110 KEEP=30,109 POISON=1 LATE=2 SEED=3 SNAP=$S BLOB=final/prog.bin@0x$PROG; c fin 0 30,109 | awk '/RESULT|WRONG/ || /round 109/'
PYTHONIOENCODING=utf8 python - $HEAD <<'PY'
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow/cut'); H=int(sys.argv[1],16); sys.argv=['x']
from cmpcut import Mem
P='@BO3@/build/wf2/shadow/cut/run/out/'
for t in (29,30):
    a,b=Mem(P+'ref_%d_0.bin'%t),Mem(P+'fin_%d_109.bin'%t); own=lambda x: H<=x<H+128; ka={k:v for k,v in a.P.items() if not own(k)}; kb={k:v for k,v in b.P.items() if not own(k)}; print('  depth pass list %d: %d blocks of 16 bytes written, equal: %s'%(t,len(ka),ka==kb))
PY
done
